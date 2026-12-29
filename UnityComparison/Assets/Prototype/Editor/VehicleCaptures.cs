using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using Object = UnityEngine.Object;

// Close pictures of every vehicle with the game's own materials, for a look without a browser build.
// Unity.exe -batchmode -executeMethod VehicleCaptures.Batch writes artifacts/vehicles-*.png
public static class VehicleCaptures
{
    public static void Batch()
    {
        try
        {
            EditorSceneManager.OpenScene("Assets/Scenes/BusinessSimulatorWeb.unity"); var bridge = Object.FindFirstObjectByType<BusinessGameBridge>(); var city = bridge.sharedCityPrefab.transform;
            var root = new GameObject("Vehicle pictures").transform; root.position = new(0, 500, 0);
            var ground = GameObject.CreatePrimitive(PrimitiveType.Plane); ground.transform.SetParent(root, false); ground.transform.localScale = Vector3.one * 20; ground.GetComponent<Renderer>().sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>("Assets/Prototype/SharedCity/Material-road.mat");
            Transform Put(GameObject source, float x, float z, float yaw, float y = .02f) { var o = Object.Instantiate(source, root).transform; o.gameObject.SetActive(true); o.localPosition = new(x, y, z); o.localRotation = Quaternion.Euler(0, yaw, 0); foreach (var g in o.GetComponentsInChildren<LODGroup>()) g.ForceLOD(0); return o; }
            for (int n = 0; n < 5; n++) Put(bridge.vehiclePrefabs[n], n * 3.4f, 0, 205);
            Put(CityDistricts.Vehicle("Bus", "c0392b"), 24, 2, 205); Put(CityDistricts.Vehicle("Lorry", "2f6f9a"), 30, 2, 205); Put(CityDistricts.Vehicle("FireEngine", "b8322a"), 36, 2, 205);
            Put(city.Find("PassengerTrain").gameObject, 60, 0, 205); Put(city.Find("FreightTrain").gameObject, 80, 0, 205); Put(bridge.comparisonPlane, 120, 0, 205, 2);
            float x = 0; foreach (var name in new[] { "FishingBoat", "Yacht", "Sailboat" }) { Put(city.Find(name).gameObject, x, 60, 215, 1.2f); x += 12; }
            foreach (var b in bridge.comparisonBoats) { Put(b, x, 58, 215, .6f); x += 5; }
            RenderSettings.fog = false; RenderSettings.ambientMode = AmbientMode.Custom; var probe = new SphericalHarmonicsL2(); probe.AddAmbientLight(new(.51f, .57f, .62f)); RenderSettings.ambientProbe = probe;
            var sun = Object.FindObjectsByType<Light>(FindObjectsSortMode.None).First(l => l.type == LightType.Directional); sun.transform.rotation = Quaternion.Euler(43, -28, 0); sun.intensity = 1.6f;
            var camera = new GameObject("Eye").AddComponent<Camera>(); camera.fieldOfView = 32; camera.nearClipPlane = .1f; camera.GetUniversalAdditionalCameraData().renderPostProcessing = true; var picture = new RenderTexture(1600, 900, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); camera.targetTexture = picture;
            void Shot(string name, Vector3 from, Vector3 to, float night = 0)
            {
                Shader.SetGlobalFloat("_CityNight", night); camera.transform.position = root.position + from; camera.transform.LookAt(root.position + to); camera.Render(); camera.Render(); RenderTexture.active = picture;
                var copy = new Texture2D(1600, 900, TextureFormat.RGB24, false); copy.ReadPixels(new(0, 0, 1600, 900), 0, 0); File.WriteAllBytes("../artifacts/vehicles-" + name + ".png", copy.EncodeToPNG());
            }
            Shot("cars", new(-2.5f, 2.1f, -9), new(4, .7f, 0)); Shot("close", new(-1.9f, 1.25f, -5.2f), new(.2f, .75f, 0)); Shot("side", new(-7, 1.5f, 1.6f), new(0, .8f, .2f)); Shot("big", new(20, 3.6f, -15), new(29.5f, 1.5f, 1)); Shot("train", new(50, 3.2f, -14), new(59, 1.9f, 1)); Shot("freight", new(71, 3.4f, -14), new(79, 2.2f, 1)); Shot("plane", new(100, 6, -26), new(119, 3, 0));
            Shot("boats", new(-6, 6, 38), new(9, 2, 60)); Shot("small", new(32, 3.2f, 48), new(40, .9f, 58)); Shot("night", new(20, 3.6f, -15), new(29.5f, 1.5f, 1), 1);
            Debug.Log("CHECK vehicle pictures written"); EditorApplication.Exit(0);
        }
        catch (Exception e) { Debug.LogError("CHECK FAILED " + e); EditorApplication.Exit(1); }
    }
}
