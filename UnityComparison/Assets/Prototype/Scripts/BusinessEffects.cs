using System;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

// Light and air: mist, the sky picture used in reflections, the sea's mirror, sun beams, rim light and picture looks.
public sealed partial class BusinessGameBridge
{
    ReflectionProbe skyPicture; RenderTexture skyTexture; string skyKey, lookKey; int skyRender = -1;
    Camera seaMirror; RenderTexture seaPicture; CityGodRays sunBeams; CityLightBeams beams; static Material personRim;
    const float SeaLevel = -.05f; float mirrorY = SeaLevel; Transform floorSheet;
    static readonly int GroundMirror = Shader.PropertyToID("_GroundMirror");
    static readonly int MirrorOn = Shader.PropertyToID("_SeaMirrorOn");

    void OnEnable() { RenderPipelineManager.beginCameraRendering += BeforeCamera; RenderPipelineManager.endCameraRendering += AfterCamera; }
    void OnDisable()
    {
        RenderPipelineManager.beginCameraRendering -= BeforeCamera; RenderPipelineManager.endCameraRendering -= AfterCamera;
        if (seaPicture) seaPicture.Release(); if (skyTexture) skyTexture.Release(); sunBeams?.Release(); sunBeams = null;
        Shader.SetGlobalFloat("_CitySkyOn", 0); Shader.SetGlobalFloat(MirrorOn, 0); Shader.SetGlobalVector(GroundMirror, Vector4.zero); ReleaseSky(); beams?.Release(); beams = null; Shader.SetGlobalFloat("_CityMist", 0); ReleaseTrails(); GL.invertCulling = false;
    }
    void BeforeCamera(ScriptableRenderContext context, Camera view)
    {
        if (view == seaMirror) { GL.invertCulling = true; return; }
        if (view != viewCamera || frame == null || frame.fast || IsInteriorView()) return;
        DrawLamps(); DrawDoors(); RunMachines(); beams ??= new CityLightBeams(); if (beams.Aim(view, lighting.sun, frame)) view.GetUniversalAdditionalCameraData().scriptableRenderer.EnqueuePass(beams);
        sunBeams ??= new CityGodRays();
        if (sunBeams.Aim(view, lighting.sun, .5f * (1 - cloudCover))) view.GetUniversalAdditionalCameraData().scriptableRenderer.EnqueuePass(sunBeams);
    }
    void AfterCamera(ScriptableRenderContext context, Camera view) { if (view == seaMirror) GL.invertCulling = false; }

    void UpdateEffects()
    {
        if (frame == null) return;
        bool inside = IsInteriorView(); var sun = lighting.sun; float wet = Mathf.Max(frame.rain, frame.snow);
        // Thickest in the early morning, thicker again in bad weather.
        float morning = 1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(7.5f, 10.5f, frame.hours));
        Shader.SetGlobalFloat("_CityMist", inside || frame.fast ? 0 : .0011f + .0011f * morning + .0012f * wet);
        Shader.SetGlobalVector("_CityMistSun", (Vector4)(sun.color * (frame.night ? .62f : 1.05f - .5f * cloudCover))); var toSun = -sun.transform.forward;
        Shader.SetGlobalVector("_CityMistDirection", new(toSun.x, toSun.y, toSun.z, 1 - cloudCover));
        Shader.SetGlobalVector("_CityRim", new(sun.color.r, sun.color.g, sun.color.b, frame.fast ? 0 : (frame.night ? .22f : .34f) * (1 - .8f * cloudCover)));
        UpdateTrails(inside); UpdateStones(inside); UpdateWaterfall(inside); UpdateLook(); UpdateSky(); UpdateParticles(inside); UpdateSkyPicture(); UpdateSeaMirror(inside); UpdateRims(); HearCity();
    }
    // One picture of the sky and skyline per change of light, not one per frame.
    void UpdateSkyPicture()
    {
        if (!skyPicture)
        {
            skyPicture = new GameObject("Sky picture for reflections").AddComponent<ReflectionProbe>(); skyPicture.transform.position = new(12.5f, 16, 12.5f);
            skyPicture.mode = ReflectionProbeMode.Realtime; skyPicture.refreshMode = ReflectionProbeRefreshMode.ViaScripting; skyPicture.timeSlicingMode = ReflectionProbeTimeSlicingMode.IndividualFaces;
            skyPicture.resolution = 128; skyPicture.hdr = true; skyPicture.size = Vector3.one * .1f; skyPicture.nearClipPlane = 1; skyPicture.farClipPlane = 500; skyPicture.shadowDistance = 0; skyPicture.importance = 0;
            skyTexture = new RenderTexture(128, 128, 16, RenderTextureFormat.DefaultHDR) { name = "Sky picture", dimension = TextureDimension.Cube, useMipMap = true, autoGenerateMips = false }; skyTexture.Create();
        }
        string key = frame.night + ":" + frame.weather + ":" + skyShown + (skyMix < 1 ? "~" : "");
        if (skyMix < 1 && skyReady) key = skyKey;
        if (key != skyKey) { skyKey = key; skyPicture.enabled = true; skyRender = skyPicture.RenderProbe(skyTexture); }
        // A probe left switched on makes Unity sort every object by it, so it only lives while it takes its picture.
        if (skyRender >= 0 && skyPicture.IsFinishedRendering(skyRender)) { skyRender = -1; skyTexture.GenerateMips(); skyPicture.enabled = false; Shader.SetGlobalTexture("_CitySky", skyTexture); skyReady = true; }
        Shader.SetGlobalFloat("_CitySkyOn", skyReady && !frame.fast ? 1 : 0);
    }
    bool skyReady;
    // The city drawn upside down at half size, only while the camera is low and close to the water.
    void UpdateSeaMirror(bool inside)
    {
        var eye = viewCamera.transform; float level = inside || frame.fast ? 0 : (1 - Mathf.InverseLerp(38, 60, eye.position.y)) * Mathf.InverseLerp(170, 235, eye.position.z);
        if (level > 0 && !SeaInView()) level = 0;
        float lake = inside || frame.fast || level > 0 ? 0 : LakeInView(eye.position); ForestTrees.Mirrored = lake > 0; Shader.SetGlobalFloat(LakeMirrorOn, lake);
        // Only one mirror at a time: the sea when it is in view, else a polished floor indoors, else the wet streets.
        mirrorY = SeaLevel; float ground = 0; bool sea = level > 0;
        if (lake > 0) mirrorY = 4; else if (!sea && !frame.fast) ground = inside ? PolishedFloor(out mirrorY) : (1 - Mathf.InverseLerp(28, 46, eye.position.y)) * Mathf.InverseLerp(.15f, .4f, frame.rain); if (!inside && !sea && lake <= 0) mirrorY = .1f;
        if (floorSheet) floorSheet.gameObject.SetActive(inside && ground > 0);
        Shader.SetGlobalFloat(MirrorOn, level); Shader.SetGlobalVector(GroundMirror, new(ground, mirrorY)); if (!sea) level = lake > 0 ? lake : ground;
        if (level <= 0) { if (seaMirror) seaMirror.enabled = false; return; }
        if (!seaMirror)
        {
            seaMirror = new GameObject("Sea mirror").AddComponent<Camera>(); seaMirror.clearFlags = CameraClearFlags.SolidColor; seaMirror.backgroundColor = Color.clear; seaMirror.allowHDR = false; seaMirror.allowMSAA = false; seaMirror.useOcclusionCulling = false;
            var extra = seaMirror.GetUniversalAdditionalCameraData(); extra.renderPostProcessing = false; extra.renderShadows = false; extra.requiresColorOption = CameraOverrideOption.Off; extra.requiresDepthOption = CameraOverrideOption.On; // browsers draw nothing into this picture without it
           
            // The sea must not see itself.
            sharedCity.Find("Animated coastal water").gameObject.layer = 4; if (LakeSheet) LakeSheet.gameObject.layer = 4;
        }
        int w = Mathf.Max(64, viewCamera.pixelWidth / 2), h = Mathf.Max(64, viewCamera.pixelHeight / 2);
        if (!seaPicture || seaPicture.width != w || seaPicture.height != h)
        {
            if (seaPicture) { seaMirror.targetTexture = null; seaPicture.Release(); Destroy(seaPicture); }
            seaPicture = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { name = "Sea mirror picture", wrapMode = TextureWrapMode.Clamp }; seaMirror.targetTexture = seaPicture; Shader.SetGlobalTexture("_SeaMirror", seaPicture);
        }
        var flip = Matrix4x4.identity; flip.m11 = -1; flip.m13 = 2 * mirrorY;
        seaMirror.enabled = true; seaMirror.depth = viewCamera.depth - 1; seaMirror.cullingMask = viewCamera.cullingMask & ~(1 << 4); seaMirror.fieldOfView = viewCamera.fieldOfView; seaMirror.aspect = viewCamera.aspect; seaMirror.nearClipPlane = viewCamera.nearClipPlane; seaMirror.farClipPlane = lake > 0 ? 900 : 320;
        var p = eye.position; var f = eye.forward; seaMirror.transform.SetPositionAndRotation(new(p.x, 2 * mirrorY - p.y, p.z), Quaternion.LookRotation(new(f.x, -f.y, f.z)));
        seaMirror.worldToCameraMatrix = viewCamera.worldToCameraMatrix * flip; seaMirror.ResetProjectionMatrix();
        // Only what stands near enough to be seen in it is drawn a second time, and only every other frame: ripples and puddles hide the difference.
        float reach = lake > 0 ? 520 : sea ? 150 : inside ? 60 : 55 + distance * .4f; seaMirror.cullingMatrix = Matrix4x4.Perspective(viewCamera.fieldOfView, viewCamera.aspect, viewCamera.nearClipPlane, reach) * seaMirror.worldToCameraMatrix;
        if (!inside) seaMirror.enabled = Time.frameCount % 2 == 0;
        // Nothing below the water may show in it.
        var m = seaMirror.worldToCameraMatrix; Vector3 at = m.MultiplyPoint(new(0, mirrorY + (sea ? .05f : .02f), 0)), up = m.MultiplyVector(Vector3.up).normalized;
        seaMirror.projectionMatrix = seaMirror.CalculateObliqueMatrix(new(up.x, up.y, up.z, -Vector3.Dot(at, up)));
    }
    // The largest level surface at the floor of the open room, with a sheet laid over it that shows the mirror picture.
    string floorKey; float floorHeight;
    float PolishedFloor(out float y)
    {
        y = floorHeight; string key = frame.focus + ":" + frame.floor + ":" + frame.detail; var p = frame.properties.FirstOrDefault(p => p.id == frame.focus);
        if (p == null || p.kind is not ("shop" or "hotel" or "restaurant" or "cafe" or "plaza")) return 0;
        if (key != floorKey || !interior)
        {
            floorKey = interior ? key : null; if (floorSheet) Destroy(floorSheet.gameObject); floorSheet = null; if (!interior) return 0;
            Bounds? best = null; float wanted = SelectedFloorHeight(p);
            foreach (var r in interior.GetComponentsInChildren<Renderer>()) { var b = r.bounds; if (b.size.y > .5f || b.max.y < wanted || b.max.y > wanted + .8f || b.size.x * b.size.z < 30) continue; if (best == null || b.size.x * b.size.z > best.Value.size.x * best.Value.size.z * 1.02f || b.size.x * b.size.z > best.Value.size.x * best.Value.size.z * .9f && b.max.y > best.Value.max.y) best = b; }
            if (best == null) return 0; var area = best.Value; floorHeight = area.max.y;
            floorSheet = GameObject.CreatePrimitive(PrimitiveType.Quad).transform; floorSheet.name = "Polished floor"; Destroy(floorSheet.GetComponent<Collider>()); floorSheet.gameObject.layer = 4; floorSheet.SetPositionAndRotation(new(area.center.x, floorHeight + .012f, area.center.z), Quaternion.Euler(90, 0, 0)); floorSheet.localScale = new(area.size.x, area.size.z, 1);
            var look = floorSheet.GetComponent<MeshRenderer>(); look.sharedMaterial = floorPolish ??= new Material(Resources.Load<Shader>("PolishedFloor")); look.shadowCastingMode = ShadowCastingMode.Off; look.receiveShadows = false; y = floorHeight;
        }
        // Tiles shine more than boards.
        return p.kind is "shop" or "plaza" ? .8f : p.kind == "hotel" ? .7f : .4f;
    }
    static Material floorPolish;
    readonly Plane[] seaPlanes = new Plane[6];
    static readonly int LakeMirrorOn = Shader.PropertyToID("_LakeMirrorOn"); Renderer lakeSheet; bool lakeSought;
    Renderer LakeSheet { get { if (!lakeSought) { lakeSought = true; lakeSheet = sharedCity.GetComponentsInChildren<MeshRenderer>(true).FirstOrDefault(r => r.name == "Lake water"); } return lakeSheet; } }
    // How strongly the lake mirrors: fully from nearby, not at all from across the city, where the simple tree line does.
    float LakeInView(Vector3 eye)
    {
        if (!LakeSheet) return 0; var b = LakeSheet.bounds; GeometryUtility.CalculateFrustumPlanes(viewCamera, seaPlanes); if (!GeometryUtility.TestPlanesAABB(seaPlanes, b)) return 0;
        return 1 - Mathf.InverseLerp(240, 330, Vector3.Distance(eye, b.ClosestPoint(eye)));
    }
    bool SeaInView() { GeometryUtility.CalculateFrustumPlanes(viewCamera, seaPlanes); return GeometryUtility.TestPlanesAABB(seaPlanes, new Bounds(new(20, 0, 480), new(1200, 1, 340))); }

    // The colour recipe for the whole picture. Unity bakes these values into one lookup table (LUT).
    void UpdateLook()
    {
        string key = frame.look + ":" + frame.night + ":" + frame.fast; if (key == lookKey || !lighting.grading) return; lookKey = key; var profile = lighting.grading.profile;
        T Part<T>() where T : VolumeComponent => profile.TryGet<T>(out var found) ? found : profile.Add<T>();
        var color = Part<ColorAdjustments>(); var balance = Part<WhiteBalance>(); var tone = Part<SplitToning>(); var glow = Part<Bloom>();
        // After dark whatever gives light glows softly; by day only hard glints do.
        bool dark_ = frame.night && !frame.fast; glow.intensity.Override(dark_ ? .6f : .22f); glow.threshold.Override(dark_ ? .95f : 1.2f); glow.scatter.Override(dark_ ? .66f : .55f); glow.clamp.Override(6); float lift = frame.night ? .2f : .1f;
        void Set(float exposure, float contrast, float saturation, float warmth, float tint, Color dark, Color light, float lean)
        {
            color.postExposure.Override(lift + exposure); color.contrast.Override(contrast); color.saturation.Override(saturation);
            balance.temperature.Override(warmth); balance.tint.Override(tint); tone.shadows.Override(dark); tone.highlights.Override(light); tone.balance.Override(lean);
        }
        Color grey = new(.5f, .5f, .5f);
        switch (frame.look)
        {
            case "sunset": Set(0, 14, 6, 26, 6, new(.44f, .40f, .56f), new(.62f, .52f, .38f), 10); break;
            case "night": Set(-.55f, 16, -22, -34, -4, new(.36f, .46f, .62f), new(.46f, .52f, .58f), -10); break;
            case "film": Set(.08f, -14, -30, 9, -7, new(.44f, .52f, .50f), new(.57f, .53f, .43f), 0); break;
            default: Set(0, 12, -5, 0, 0, grey, grey, 0); break;
        }
    }
    // Laid over a person's own skin and clothes; models made of several parts are left as they are.
    // Only people near the camera carry it: further off nobody could see it, and it draws them twice.
    static readonly System.Collections.Generic.List<(SkinnedMeshRenderer skin, Material[] plain, Material[] rimmed)> rims = new(); float rimTime;
    public static void RimLight(Transform model)
    {
        if (!personRim) personRim = new Material(Resources.Load<Shader>("PersonRim")) { name = "Person rim light" };
        foreach (var skin in model.GetComponentsInChildren<SkinnedMeshRenderer>())
            if (skin.sharedMesh && skin.sharedMesh.subMeshCount == 1 && skin.sharedMaterials.Length == 1) rims.Add((skin, skin.sharedMaterials, new[] { skin.sharedMaterial, personRim }));
    }
    void UpdateRims()
    {
        if (Time.unscaledTime < rimTime) return; rimTime = Time.unscaledTime + .25f; var eye = viewCamera.transform.position;
        for (int n = rims.Count - 1; n >= 0; n--)
        {
            var (skin, plain, rimmed) = rims[n]; if (!skin) { rims.RemoveAt(n); continue; }
            var now = skin.sharedMaterials; bool has = now.Length == 2 && now[1] == personRim, wants = !frame.fast && (skin.transform.position - eye).sqrMagnitude < 70 * 70;
            if (has == wants) continue;
            // Someone may have changed clothes since.
            if (wants) { if (now.Length == 1) { rimmed[0] = now[0]; skin.sharedMaterials = rimmed; } } else { plain[0] = now[0]; skin.sharedMaterials = plain; }
        }
    }
}
