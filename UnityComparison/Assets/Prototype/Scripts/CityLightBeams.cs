using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.Universal;

// Shafts of sunlight between buildings, at quarter size. Uses the depth picture the contact shade has already drawn.
public sealed class CityLightBeams : ScriptableRenderPass
{
    static readonly int Colour = Shader.PropertyToID("_BeamColour"), Step = Shader.PropertyToID("_BeamStep"), Depth = Shader.PropertyToID("_AoDepth");
    readonly Material material;
    class Data { public Material material; public TextureHandle source; public int pass; public Vector4 step; }
    public CityLightBeams() { material = CoreUtils.CreateEngineMaterial(Resources.Load<Shader>("LightBeams")); renderPassEvent = RenderPassEvent.AfterRenderingTransparents; }
    public void Release() => CoreUtils.Destroy(material);
    public bool Aim(Camera view, Light sun, BusinessFrame frame)
    {
        // The depth picture only exists this low, and higher up the air is too thin to show anything.
        float level = 1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(44, 80, view.transform.position.y)); if (!CityOcclusion.On || level < .02f) return false;
        float early = 1 - Mathf.InverseLerp(7.5f, 11, frame.hours), late = Mathf.InverseLerp(15.5f, 18.5f, frame.hours);
        level *= Mathf.Lerp(.16f, .34f, Mathf.Max(early, late)) * (1 - Mathf.Max(frame.rain, frame.snow)) * (frame.night ? .55f : 1);
        var c = sun.color; material.SetVector(Colour, new(c.r * level, c.g * level * .93f, c.b * level * .84f, 95)); return true;
    }
    public override void RecordRenderGraph(RenderGraph graph, ContextContainer frame)
    {
        var resources = frame.Get<UniversalResourceData>(); var view = frame.Get<UniversalCameraData>().cameraTargetDescriptor; int w = Mathf.Max(1, view.width / 4), h = Mathf.Max(1, view.height / 4);
        var small = new TextureDesc(w, h) { colorFormat = UnityEngine.Experimental.Rendering.GraphicsFormat.R8G8B8A8_UNorm, filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp, msaaSamples = MSAASamples.None, name = "Light beams" };
        var first = graph.CreateTexture(small); small.name = "Light beams smoothed"; var second = graph.CreateTexture(small);
        Draw(graph, resources.activeColorTexture, first, 0, default); Draw(graph, first, second, 1, new(1.3f / w, 0)); Draw(graph, second, first, 1, new(0, 1.3f / h)); Draw(graph, first, resources.activeColorTexture, 2, default);
    }
    void Draw(RenderGraph graph, TextureHandle from, TextureHandle to, int index, Vector4 step)
    {
        using var builder = graph.AddRasterRenderPass<Data>("City light beams " + index, out var data); data.material = material; data.source = from; data.pass = index; data.step = step;
        if (index != 0) builder.UseTexture(from); else { builder.UseAllGlobalTextures(true); data.source = TextureHandle.nullHandle; }
        builder.SetRenderAttachment(to, 0, index == 2 ? AccessFlags.ReadWrite : AccessFlags.WriteAll); builder.AllowGlobalStateModification(true);
        builder.SetRenderFunc(static (Data d, RasterGraphContext context) =>
        {
            context.cmd.SetGlobalVector(Step, d.step);
            if (d.pass == 0) Blitter.BlitTexture(context.cmd, new Vector4(1, 1, 0, 0), d.material, 0); else Blitter.BlitTexture(context.cmd, d.source, new Vector4(1, 1, 0, 0), d.material, d.pass);
        });
    }
}
