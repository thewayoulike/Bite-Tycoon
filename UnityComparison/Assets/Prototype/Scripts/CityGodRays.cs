using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.Universal;

// Beams from the evening sun, at quarter size. Only drawn while the sun is in or near the picture.
public sealed class CityGodRays : ScriptableRenderPass
{
    static readonly int Sun = Shader.PropertyToID("_RaySun"), Colour = Shader.PropertyToID("_RayColour");
    readonly Material material;
    class Data { public Material material; public TextureHandle source; public int pass; }
    public CityGodRays() { material = CoreUtils.CreateEngineMaterial(Resources.Load<Shader>("CityGodRays")); renderPassEvent = RenderPassEvent.AfterRenderingTransparents; }
    public void Release() => CoreUtils.Destroy(material);

    // Returns false when there is nothing to draw from here.
    public bool Aim(Camera view, Light sun, float strength)
    {
        var toSun = -sun.transform.forward; float facing = Vector3.Dot(view.transform.forward, toSun);
        if (facing < .5f || strength <= 0) return false;
        var at = view.WorldToViewportPoint(view.transform.position + toSun * 100);
        float outside = Mathf.Max(Mathf.Abs(at.x - .5f), Mathf.Abs(at.y - .5f)) - .5f, level = strength * (1 - Mathf.SmoothStep(0, 1, outside / .35f));
        if (level < .01f) return false;
        material.SetVector(Sun, new(at.x, at.y, view.aspect, level));
        material.SetVector(Colour, new(sun.color.r, sun.color.g * .85f, sun.color.b * .7f, .14f)); return true;
    }
    public override void RecordRenderGraph(RenderGraph graph, ContextContainer frame)
    {
        var resources = frame.Get<UniversalResourceData>(); var view = frame.Get<UniversalCameraData>().cameraTargetDescriptor;
        var small = new TextureDesc(Mathf.Max(1, view.width / 4), Mathf.Max(1, view.height / 4)) { colorFormat = UnityEngine.Experimental.Rendering.GraphicsFormat.R8G8B8A8_UNorm, filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp, msaaSamples = MSAASamples.None, name = "Sky by the sun" };
        var sky = graph.CreateTexture(small); small.name = "Sun beams"; var beams = graph.CreateTexture(small);
        Draw(graph, resources.activeColorTexture, sky, 0); Draw(graph, sky, beams, 1); Draw(graph, beams, resources.activeColorTexture, 2);
    }
    void Draw(RenderGraph graph, TextureHandle from, TextureHandle to, int index)
    {
        using var builder = graph.AddRasterRenderPass<Data>("City god rays " + index, out var data); data.material = material; data.source = from; data.pass = index;
        builder.UseTexture(from); builder.SetRenderAttachment(to, 0, index == 2 ? AccessFlags.ReadWrite : AccessFlags.WriteAll);
        builder.SetRenderFunc(static (Data d, RasterGraphContext context) => Blitter.BlitTexture(context.cmd, d.source, new Vector4(1, 1, 0, 0), d.material, d.pass));
    }
}
