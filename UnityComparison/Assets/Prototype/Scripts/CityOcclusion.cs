using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.RenderGraphModule;
using UnityEngine.Rendering.Universal;

// Soft contact shade under objects and where walls meet floors. The work is in CityOcclusion.shader.
public class CityOcclusion : ScriptableRendererFeature
{
    // The fast graphics setting turns the whole effect off, including the extra depth drawing it needs.
    public static bool On = true;
    public Shader shader;
    [Range(0, 1)] public float strength = .8f;
    [Tooltip("Metres. Grows with distance between these two.")] public float nearRadius = .9f, farRadius = 2f;
    public float fadeOut = 110;
    Material material; Pass pass;

    public override void Create()
    {
        CoreUtils.Destroy(material); material = shader ? CoreUtils.CreateEngineMaterial(shader) : null;
        pass = new Pass { renderPassEvent = RenderPassEvent.BeforeRenderingTransparents };
    }
    protected override void Dispose(bool disposing) { CoreUtils.Destroy(material); material = null; }
    public override void AddRenderPasses(ScriptableRenderer renderer, ref RenderingData data)
    {
        var camera = data.cameraData.camera;
        if (!On || !material || camera.targetTexture && camera.name == "Sea mirror" || camera.orthographic || data.cameraData.cameraType is CameraType.Preview or CameraType.Reflection) return;
        // From high above, nothing is near enough to show it, so the city overview pays nothing.
        float level = strength * (1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(fadeOut * .45f, fadeOut * .8f, camera.transform.position.y)));
        if (level < .01f) return;
        pass.material = material; pass.shape = new(level, nearRadius, farRadius, fadeOut); renderer.EnqueuePass(pass);
    }

    class Pass : ScriptableRenderPass
    {
        static readonly int View = Shader.PropertyToID("_AoView"), Shape = Shader.PropertyToID("_AoShape"), Size = Shader.PropertyToID("_AoSize"), Step = Shader.PropertyToID("_AoStep"), Full = Shader.PropertyToID("_AoFull"), Depth = Shader.PropertyToID("_AoDepth");
        static readonly ShaderTagId DepthOnly = new("DepthOnly");
        public Material material; public Vector4 shape;
        class Data { public Material material; public TextureHandle source; public int pass; public Vector2 step; }
        class DepthData { public RendererListHandle things; }

        public override void RecordRenderGraph(RenderGraph graph, ContextContainer frame)
        {
            var resources = frame.Get<UniversalResourceData>(); var view = frame.Get<UniversalCameraData>();
            // Only what is near enough to show the shade is drawn again for its depth, not the whole city.
            if (!view.camera.TryGetCullingParameters(out var limits)) return;
            var eye = view.camera.transform; limits.SetCullingPlane(5, new Plane(-eye.forward, eye.position + eye.forward * shape.w)); limits.shadowDistance = 0; limits.maximumVisibleLights = 0; limits.cullingOptions = CullingOptions.None;
            var near = frame.Get<CullContextData>().Cull(ref limits);
            int fullWidth = view.cameraTargetDescriptor.width, fullHeight = view.cameraTargetDescriptor.height, w = Mathf.Max(1, fullWidth / 2), h = Mathf.Max(1, fullHeight / 2);
            material.SetVector(Full, new(1f / fullWidth, 1f / fullHeight, fullWidth, fullHeight));
            var depth = graph.CreateTexture(new TextureDesc(fullWidth, fullHeight) { name = "City occlusion depth", format = UnityEngine.Experimental.Rendering.GraphicsFormat.D32_SFloat, filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp, msaaSamples = MSAASamples.None, clearBuffer = true });
            using (var builder = graph.AddRasterRenderPass<DepthData>("City occlusion depth", out var data))
            {
                var draw = RenderingUtils.CreateDrawingSettings(DepthOnly, frame.Get<UniversalRenderingData>(), view, frame.Get<UniversalLightData>(), SortingCriteria.CommonOpaque); draw.perObjectData = PerObjectData.None;
                data.things = graph.CreateRendererList(new RendererListParams(near, draw, new FilteringSettings(RenderQueueRange.opaque))); builder.UseRendererList(data.things);
                builder.SetRenderAttachmentDepth(depth, AccessFlags.Write); builder.AllowGlobalStateModification(true); builder.SetGlobalTextureAfterPass(depth, Depth);
                builder.SetRenderFunc(static (DepthData d, RasterGraphContext context) => { context.cmd.ClearRenderTarget(RTClearFlags.Depth, Color.clear, 1, 0); context.cmd.DrawRendererList(d.things); });
            }
            float tall = Mathf.Tan(view.camera.fieldOfView * .5f * Mathf.Deg2Rad);
            material.SetVector(View, new(tall * w / h, tall, h / (2 * tall), view.camera.farClipPlane)); material.SetVector(Shape, shape); material.SetVector(Size, new(1f / w, 1f / h, w, h));
            var half = new TextureDesc(w, h) { colorFormat = UnityEngine.Experimental.Rendering.GraphicsFormat.R8G8B8A8_UNorm, filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp, msaaSamples = MSAASamples.None };
            half.name = "City occlusion"; var first = graph.CreateTexture(half); half.name = "City occlusion smoothed"; var second = graph.CreateTexture(half);
            Draw(graph, depth, default, first, 0, default);
            Draw(graph, first, default, second, 1, Vector2.right); Draw(graph, second, default, first, 1, Vector2.up);
            Draw(graph, first, depth, resources.activeColorTexture, 2, default);
        }
        void Draw(RenderGraph graph, TextureHandle from, TextureHandle depth, TextureHandle to, int index, Vector2 step)
        {
            using var builder = graph.AddRasterRenderPass<Data>("City occlusion " + index, out var data);
            data.material = material; data.source = from; data.pass = index; data.step = step;
            builder.UseTexture(from); if (index == 2) builder.UseTexture(depth);
            builder.SetRenderAttachment(to, 0, index == 2 ? AccessFlags.ReadWrite : AccessFlags.WriteAll); builder.AllowGlobalStateModification(true);
            builder.SetRenderFunc(static (Data d, RasterGraphContext context) => { context.cmd.SetGlobalVector(Step, d.step); Blitter.BlitTexture(context.cmd, d.source, new Vector4(1, 1, 0, 0), d.material, d.pass); });
        }
    }
}
