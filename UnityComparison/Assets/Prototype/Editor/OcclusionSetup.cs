using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using Object = UnityEngine.Object;

// Adds the ambient shade to the browser renderer. Safe to run again at any time.
public static class OcclusionSetup
{
    public static void Apply()
    {
        const string path = "Assets/Settings/Mobile_Renderer.asset"; var renderer = AssetDatabase.LoadAssetAtPath<UniversalRendererData>(path); if (!renderer) throw new InvalidOperationException("Renderer missing: " + path);
        var feature = (CityOcclusion)renderer.rendererFeatures.Find(f => f is CityOcclusion);
        if (!feature)
        {
            feature = ScriptableObject.CreateInstance<CityOcclusion>(); feature.name = "City occlusion"; AssetDatabase.AddObjectToAsset(feature, renderer); AssetDatabase.TryGetGUIDAndLocalFileIdentifier(feature, out _, out long id);
            var data = new SerializedObject(renderer); var list = data.FindProperty("m_RendererFeatures"); var map = data.FindProperty("m_RendererFeatureMap");
            list.arraySize++; list.GetArrayElementAtIndex(list.arraySize - 1).objectReferenceValue = feature; map.arraySize++; map.GetArrayElementAtIndex(map.arraySize - 1).longValue = id; data.ApplyModifiedPropertiesWithoutUndo();
        }
        feature.shader = AssetDatabase.LoadAssetAtPath<Shader>("Assets/Prototype/Scripts/CityOcclusion.shader"); if (!feature.shader) throw new InvalidOperationException("Occlusion shader missing.");
        feature.strength = .8f; feature.nearRadius = .9f; feature.farRadius = 2; feature.fadeOut = 110;
        feature.Create(); EditorUtility.SetDirty(feature); EditorUtility.SetDirty(renderer); AssetDatabase.SaveAssets();
    }
    // Each view with the shade off and on: -executeMethod OcclusionSetup.CaptureBatch
    public static void CaptureBatch()
    {
        try
        {
            Apply(); QualitySettings.SetQualityLevel(0, true); EditorSceneManager.OpenScene("Assets/Scenes/BusinessSimulatorWeb.unity"); var bridge = Object.FindFirstObjectByType<BusinessGameBridge>(); var city = Object.Instantiate(bridge.sharedCityPrefab);
            foreach (var name in new[] { "OuterLegacy", "Airliner", "FishingBoat", "Yacht", "Sailboat", "PassengerTrain", "FreightTrain" }) { var t = city.transform.Find(name); if (t) t.gameObject.SetActive(false); }
            Shader.SetGlobalFloat("_CityGrassDetail", 1);
            Vector3 room = new(560, .2f, 60), road = new(155, .16f, 128); var inside = Object.Instantiate(bridge.restaurantInterior, room, Quaternion.identity); var size = new Bounds(room, Vector3.zero); foreach (var r in inside.GetComponentsInChildren<Renderer>()) size.Encapsulate(r.bounds); Debug.Log("ROOM " + size);
            GameObject Stand(Vector3 at, float turn, int n) { var p = Object.Instantiate(bridge.peoplePrefabs[n % bridge.peoplePrefabs.Length], at, Quaternion.Euler(0, turn, 0)); Debug.Log("PERSON " + n + " " + p.GetComponentInChildren<Renderer>().bounds); return p; }
            for (int n = 0; n < 6; n++) Stand(room + new Vector3(-3 + n * 1.25f, .05f, 1.2f + n % 2 * 1.4f), n * 50, n);
            for (int n = 0; n < 5; n++) Stand(road + new Vector3(-1 + n * 1.3f, 0, n % 2 * 2), n * 70, n);
            Object.Instantiate(bridge.vehiclePrefabs[3], road + new Vector3(-4, 0, 1), Quaternion.Euler(0, 25, 0)); Object.Instantiate(bridge.vehiclePrefabs[1], road + new Vector3(7.5f, 0, 0), Quaternion.Euler(0, -20, 0));
            var camera = bridge.viewCamera; camera.aspect = 16 / 9f; camera.fieldOfView = 42; var target = new RenderTexture(1600, 900, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 2 };
            void Shot(string file, Vector3 from, Vector3 look)
            {
                camera.orthographic = false; camera.transform.position = from; camera.transform.LookAt(look); camera.targetTexture = target;
                foreach (bool on in new[] { false, true })
                {
                    CityOcclusion.On = on; camera.Render(); camera.Render(); RenderTexture.active = target; var image = new Texture2D(1600, 900, TextureFormat.RGB24, false); image.ReadPixels(new Rect(0, 0, 1600, 900), 0, 0); image.Apply();
                    File.WriteAllBytes("../artifacts/city-look/shade-" + file + (on ? "-on" : "-off") + ".png", image.EncodeToPNG()); RenderTexture.active = null; Object.DestroyImmediate(image);
                }
                camera.targetTexture = null;
            }
            Shot("warm", room + new Vector3(0, 9, 12), room);
            Shot("room", room + new Vector3(3, 8, 11), room + new Vector3(0, .5f, 0)); Shot("people", room + new Vector3(1, 2.6f, 7), room + new Vector3(0, .9f, 1)); Shot("street", road + new Vector3(5, 7, 13), road + new Vector3(1, .6f, 0)); Shot("play", new(170, 40, 175), new(150, 4, 118)); Shot("homes", new(-92, 48, 92), new(-142, 2, 20));
            Debug.Log("GROUND_CAPTURED"); EditorApplication.Exit(0);
        }
        catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(1); }
    }
}
