using System.IO;
using UnityEditor;
using UnityEngine;

// The height picture is data for the shader: no colour conversion, and full quality so depth has no steps.
public sealed class SurfaceHeightsImport : AssetPostprocessor
{
    void OnPreprocessTexture()
    {
        if (!assetPath.EndsWith("/SurfaceHeights.png")) return; var import = (TextureImporter)assetImporter;
        import.sRGBTexture = false; import.alphaIsTransparency = false; import.mipmapEnabled = true; import.wrapMode = TextureWrapMode.Repeat; import.filterMode = FilterMode.Trilinear; import.maxTextureSize = 1024; import.textureCompression = TextureImporterCompression.CompressedHQ;
    }
}
// Gives the city's walls and rocks their crack and chip maps. Safe to run again at any time.
public static class SurfaceRelief
{
    const string Art = "Assets/Prototype/Art/Textures/";
    internal static Texture2D Map(string file)
    {
        string path = Art + file; var import = (TextureImporter)AssetImporter.GetAtPath(path);
        if (import.sRGBTexture || import.wrapMode != TextureWrapMode.Repeat || import.anisoLevel != 4)
        {
            // Plain data, not colour. High quality compression keeps the thin cracks clean.
            import.sRGBTexture = false; import.mipmapEnabled = true; import.wrapMode = TextureWrapMode.Repeat; import.filterMode = FilterMode.Trilinear;
            import.anisoLevel = 4; import.maxTextureSize = 1024; import.textureCompression = TextureImporterCompression.CompressedHQ; import.SaveAndReimport();
        }
        return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
    }
    public static void Apply()
    {
        var wall = Map("WallCracks.png"); var rock = Map("RockCracks.png"); var brick = AssetDatabase.LoadAssetAtPath<Texture2D>(Art + "brick_wall_003_nor_gl.jpg");
        void Set(string path, float relief)
        {
            var m = AssetDatabase.LoadAssetAtPath<Material>(path); if (!m) throw new System.InvalidOperationException("Wall material missing: " + path);
            m.SetTexture("_WallCracks", wall); m.SetTexture("_RockCracks", rock); m.SetTexture("_BrickNormal", brick); m.SetFloat("_WallRelief", relief); EditorUtility.SetDirty(m); AssetDatabase.SaveAssetIfDirty(m);
            // A dropped value would leave the walls flat without any warning.
            if (!File.ReadAllText(path).Contains("_WallRelief: " + relief)) throw new System.InvalidOperationException("Wall relief was not saved: " + path);
        }
        const string look = "Assets/Prototype/Art/CityLook/Prepared/City-", shared = "Assets/Prototype/SharedCity/Material-";
        Set(look + "solid.mat", 1); Set(look + "masonry.mat", 2); Set(shared + "solid.mat", 1); Set(shared + "masonry.mat", 2); Set(shared + "stone.mat", 1);
        var land = CityDistricts.WildLand(); Set("Assets/ComparisonPrepared/Districts/City-wildland.mat", 0);
        AssetDatabase.SaveAssets();
        const string city = "Assets/ComparisonPrepared/ComparisonCity.prefab"; var root = PrefabUtility.LoadPrefabContents(city); int found = 0; bool changed = false;
        foreach (var r in root.GetComponentsInChildren<MeshRenderer>(true)) if (r.name == BusinessGameBridge.MountainLand) { found++; if (r.sharedMaterial != land) { r.sharedMaterial = land; changed = true; } }
        if (changed) PrefabUtility.SaveAsPrefabAsset(root, city);
        PrefabUtility.UnloadPrefabContents(root); if (found == 0) throw new System.InvalidOperationException("Mountain land missing from the city.");
    }
}
