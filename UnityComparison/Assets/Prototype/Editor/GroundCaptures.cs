using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Object = UnityEngine.Object;

// Pictures of the bare ground, for judging repetition: Unity.exe -batchmode -executeMethod GroundCaptures.RunBatch -groundTag name
public static class GroundCaptures
{
    public static void RunBatch()
    {
        try { var args = Environment.GetCommandLineArgs(); int at = Array.IndexOf(args, "-groundTag"); Capture(at < 0 ? "now" : args[at + 1]); EditorApplication.Exit(0); }
        catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(1); }
    }
    // Close, street and overhead pictures of the vehicles: -executeMethod GroundCaptures.VehicleBatch -groundTag name
    public static void VehicleBatch()
    {
        try
        {
            var args = Environment.GetCommandLineArgs(); string tag = args[Array.IndexOf(args, "-groundTag") + 1];
            EditorSceneManager.OpenScene("Assets/Scenes/BusinessSimulatorWeb.unity"); var bridge = Object.FindFirstObjectByType<BusinessGameBridge>(); var city = Object.Instantiate(bridge.sharedCityPrefab);
            foreach (var name in new[] { "OuterLegacy", "Airliner", "FishingBoat", "Yacht", "Sailboat", "PassengerTrain", "FreightTrain" }) { var t = city.transform.Find(name); if (t) t.gameObject.SetActive(false); }
            Shader.SetGlobalFloat("_CityGrassDetail", 1); var at = new Vector3(560, .3f, 60); int n = 0;
            foreach (var (model, tint) in new[] { ("CarSedan", "9c2f2b"), ("CarHatch", "2f6fa8"), ("CarVan", "e6e3da"), ("CarSedan", "2b3338"), ("Lorry", "2f6f8a"), ("Tanker", "4f7a5a"), ("FireEngine", "b3261e"), ("Bus", "2f6fb0") })
            { var v = Object.Instantiate(CityDistricts.Vehicle(model, tint)); v.transform.SetPositionAndRotation(at + new Vector3(n * 3.6f, 0, n > 3 ? 3 : 0), Quaternion.Euler(0, 200, 0)); n++; }
            var camera = bridge.viewCamera; camera.aspect = 16 / 9f; camera.fieldOfView = 36; var target = new RenderTexture(1600, 900, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
            void Shot(string file, Vector3 from, Vector3 look)
            {
                camera.orthographic = false; camera.transform.position = at + from; camera.transform.LookAt(at + look); camera.targetTexture = target; camera.Render(); RenderTexture.active = target;
                var image = new Texture2D(1600, 900, TextureFormat.RGB24, false); image.ReadPixels(new Rect(0, 0, 1600, 900), 0, 0); image.Apply(); File.WriteAllBytes("../artifacts/city-look/vehicle-" + tag + "-" + file + ".png", image.EncodeToPNG());
                camera.targetTexture = null; RenderTexture.active = null; Object.DestroyImmediate(image);
            }
            Shot("cars", new(0, 3, -9), new(5.4f, .6f, 0)); // The first picture only warms the shaders up.
            Shot("cars", new(1.5f, 2.6f, -11), new(5.4f, .6f, 0)); Shot("close", new(-3.4f, 1.5f, -4.6f), new(.2f, .7f, -.4f)); Shot("trucks", new(15, 4, -15), new(20, 1.5f, 1)); Shot("play", new(-8, 22, -30), new(11, 0, 1));
            Debug.Log("GROUND_CAPTURED"); EditorApplication.Exit(0);
        }
        catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(1); }
    }
    static void Capture(string tag)
    {
        SurfaceRelief.Apply();
        EditorSceneManager.OpenScene("Assets/Scenes/BusinessSimulatorWeb.unity"); var bridge = Object.FindFirstObjectByType<BusinessGameBridge>();
        var city = Object.Instantiate(bridge.sharedCityPrefab);
        foreach (var name in new[] { "OuterLegacy", "Airliner", "FishingBoat", "Yacht", "Sailboat", "PassengerTrain", "FreightTrain" }) { var t = city.transform.Find(name); if (t) t.gameObject.SetActive(false); }
        foreach (var r in city.GetComponentsInChildren<MeshRenderer>(true)) if (r.name == BusinessGameBridge.MountainLand && tag != "before") r.sharedMaterial = CityDistricts.WildLand();
        Shader.SetGlobalFloat("_CityGrassDetail", 1);
        var camera = bridge.viewCamera; camera.aspect = 16 / 9f; camera.fieldOfView = 42; var target = new RenderTexture(1600, 900, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
        void Shot(string file, Vector3 from, Vector3 look, float flat = 0)
        {
            camera.orthographic = flat > 0; camera.orthographicSize = Mathf.Max(1, flat); camera.transform.position = from; camera.transform.LookAt(look, flat > 0 ? Vector3.forward : Vector3.up); camera.targetTexture = target; camera.Render(); RenderTexture.active = target;
            var image = new Texture2D(1600, 900, TextureFormat.RGB24, false); image.ReadPixels(new Rect(0, 0, 1600, 900), 0, 0); image.Apply(); File.WriteAllBytes("../artifacts/city-look/ground-" + tag + "-" + file + ".png", image.EncodeToPNG());
            camera.targetTexture = null; RenderTexture.active = null; Object.DestroyImmediate(image);
        }
        Shot("map", new(470, 330, 130), new(430, 0, 10)); // The first picture only warms the shaders up.
        Shot("map", new(470, 330, 130), new(430, 0, 10));
        Shot("wild", new(640, 45, 60), new(700, 0, 20));
        Shot("field", new(560, 60, 60), new(560, 0, 60), 45);
        Shot("airport", new(575, 90, 95), new(440, 3, -50));
        Shot("homes", new(-92, 48, 92), new(-142, 2, 20));
        Shot("lawn", new(-12.5f, 9, -116), new(8, 2, -150));
        Shot("close", new(560, 1.8f, 60), new(552, 0, 52));
        Shot("road", new(162.5f, 12, 170), new(155, 0, 140));
        Shot("paving", new(204, 30, 144), new(170, 0, 90));
        Shot("wall-near", new(-116, 4, 66), new(-128, 3, 80));
        Shot("wall-play", new(170, 26, 150), new(146, 6, 112));
        Shot("civic", new(6, 32, 130), new(-25, 3, 95));
        Shot("rock-near", new(300, 30, -400), new(278, 12, -470));
        Shot("rock-far", new(330, 60, -260), new(270, 40, -560));
        Shot("tower", new(172, 9, 112), new(152, 7, 92));
        Debug.Log("GROUND_CAPTURED");
    }
}
