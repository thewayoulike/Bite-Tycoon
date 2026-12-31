using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

/// Looks straight down on the finished city and writes down where grass may grow, how tall, and how high the ground is.
public static class GrassFieldSetup
{
    const string Folder = "Assets/ComparisonPrepared/Grass";
    const int N = GrassField.Cells, C = GrassField.Coarse; const float Span = GrassField.Span, Cell = Span / N;

    // Unity -batchmode -executeMethod GrassFieldSetup.Run : after the city has been prepared.
    public static void Run()
    {
        AssetDatabase.Refresh(); UnityEditor.SceneManagement.EditorSceneManager.OpenScene("Assets/Scenes/BusinessSimulatorWeb.unity"); var bridge = Object.FindFirstObjectByType<BusinessGameBridge>(); var data = JsonUtility.FromJson<SharedCityData>(bridge.sharedCityData.text);
        string path = AssetDatabase.GetAssetPath(bridge.sharedCityPrefab); var city = PrefabUtility.LoadPrefabContents(path);
        try { Apply(city, data); PrefabUtility.SaveAsPrefabAsset(city, path); } finally { PrefabUtility.UnloadPrefabContents(city); }
        AssetDatabase.SaveAssets();
    }
    static readonly string[] Unseen = { "Airliner", "Second airliner", "FishingBoat", "Yacht", "Sailboat", "PassengerTrain", "FreightTrain", "OuterLegacy" };

    internal static void Apply(GameObject city, SharedCityData data)
    {
        Directory.CreateDirectory(Folder); AssetDatabase.Refresh();
        var top = new float[N * N]; var kind = new byte[N * N]; Array.Fill(top, -50f); // kind: 1 lawn, 2 open land
        foreach (var filter in city.GetComponentsInChildren<MeshFilter>(true))
        {
            var mesh = filter.sharedMesh; var draw = filter.GetComponent<MeshRenderer>(); if (!mesh || !draw || !draw.enabled) continue;
            var group = filter.transform; while (group.parent && group.parent != city.transform) group = group.parent; if (Unseen.Contains(group.name)) continue;
            bool hidden = false; for (var q = filter.transform; q != city.transform && q; q = q.parent) hidden |= !q.gameObject.activeSelf && q != group; if (hidden || filter.name.Contains("LOD1") || filter.name.Contains("LOD2") || filter.name.Contains("LOD3")) continue;
            var at = filter.transform.localToWorldMatrix; var p = mesh.vertices.Select(v => at.MultiplyPoint3x4(v)).ToArray(); var colors = mesh.colors; var mats = draw.sharedMaterials;
            for (int part = 0; part < mesh.subMeshCount; part++)
            {
                var m = mats.Length > 0 ? mats[Mathf.Min(part, mats.Length - 1)] : null; float grassy = m && m.HasProperty("_GrassSurface") ? m.GetFloat("_GrassSurface") : 0, wild = m && m.HasProperty("_WildGround") ? m.GetFloat("_WildGround") : 0; var ids = mesh.GetTriangles(part);
                for (int k = 0; k < ids.Length; k += 3)
                {
                    Vector3 a = p[ids[k]], b = p[ids[k + 1]], c = p[ids[k + 2]]; float d = (b.x - a.x) * (c.z - a.z) - (c.x - a.x) * (b.z - a.z); if (Mathf.Abs(d) < 1e-7f) continue;
                    float flat = Mathf.Abs(Vector3.Cross(b - a, c - a).normalized.y); bool tinted = colors.Length == p.Length; Color ca = tinted ? colors[ids[k]] : Color.white, cb = tinted ? colors[ids[k + 1]] : Color.white, cc = tinted ? colors[ids[k + 2]] : Color.white;
                    int I(float v) => Mathf.FloorToInt((v + Span / 2) / Cell); int i0 = Mathf.Max(0, I(Mathf.Min(a.x, Mathf.Min(b.x, c.x)))), i1 = Mathf.Min(N - 1, I(Mathf.Max(a.x, Mathf.Max(b.x, c.x))) + 1), j0 = Mathf.Max(0, I(Mathf.Min(a.z, Mathf.Min(b.z, c.z)))), j1 = Mathf.Min(N - 1, I(Mathf.Max(a.z, Mathf.Max(b.z, c.z))) + 1);
                    for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++)
                        {
                            float x = (i + .5f) * Cell - Span / 2, z = (j + .5f) * Cell - Span / 2, u = ((x - a.x) * (c.z - a.z) - (c.x - a.x) * (z - a.z)) / d, v = ((b.x - a.x) * (z - a.z) - (x - a.x) * (b.z - a.z)) / d; if (u < -1e-4f || v < -1e-4f || u + v > 1.0001f) continue;
                            float y = a.y + u * (b.y - a.y) + v * (c.y - a.y); int n = j * N + i; if (y < top[n] - .002f || y > 90) continue;
                            var tint = ca * (1 - u - v) + cb * u + cc * v; bool green = tint.g > tint.r + .015f && tint.g > tint.b + .035f; byte is_ = 0;
                            if (flat > .8f && y > -.2f) { if (grassy > 1.5f || grassy > .5f && green && y < .45f) is_ = 1; else if (wild > .5f && wild < 1.5f && y < 14 && Mathf.Max(tint.r, tint.g) - Mathf.Min(tint.r, Mathf.Min(tint.g, tint.b)) > .06f) is_ = 2; }
                            // Two sheets at the same height: whatever is not grass wins.
                            if (Mathf.Abs(y - top[n]) <= .002f) { if (is_ == 0) kind[n] = 0; top[n] = Mathf.Max(top[n], y); } else { top[n] = y; kind[n] = is_; }
                        }
                }
            }
        }
        void Round(float x, float z, float r) { int I(float v) => Mathf.Clamp(Mathf.FloorToInt((v + Span / 2) / Cell), 0, N - 1); for (int j = I(z - r); j <= I(z + r); j++) for (int i = I(x - r); i <= I(x + r); i++) { float dx = (i + .5f) * Cell - Span / 2 - x, dz = (j + .5f) * Cell - Span / 2 - z; if (dx * dx + dz * dz < r * r) kind[j * N + i] = 0; } }
        foreach (var t in data.trees) Round(t.x, t.z, 1.35f);
        // Near anything built the grass is mown; further out it is let grow.
        var far = new float[N * N]; for (int n = 0; n < far.Length; n++) far[n] = kind[n] == 0 ? 0 : 1e6f;
        for (int j = 1; j < N - 1; j++) for (int i = 1; i < N - 1; i++) { int n = j * N + i; far[n] = Mathf.Min(far[n], Mathf.Min(Mathf.Min(far[n - 1], far[n - N]) + Cell, Mathf.Min(far[n - N - 1], far[n - N + 1]) + Cell * 1.414f)); }
        for (int j = N - 2; j > 0; j--) for (int i = N - 2; i > 0; i--) { int n = j * N + i; far[n] = Mathf.Min(far[n], Mathf.Min(Mathf.Min(far[n + 1], far[n + N]) + Cell, Mathf.Min(far[n + N + 1], far[n + N - 1]) + Cell * 1.414f)); }
        var homes = data.houses.Select(h => new Vector2(h.x, h.z)).Concat(data.parcels.Select(h => new Vector2(h.x, h.z))).Concat(data.lots.Select(h => new Vector2(h.x, h.z))).ToArray(); var close = new float[N / 32 * (N / 32)]; for (int j = 0; j < N / 32; j++) for (int i = 0; i < N / 32; i++) { var q = new Vector2((i + .5f) * 32 * Cell - Span / 2, (j + .5f) * 32 * Cell - Span / 2); close[j * (N / 32) + i] = homes.Min(h => (h - q).magnitude); }
        var grow = new byte[N * N]; int lawns = 0, meadows = 0;
        for (int j = 1; j < N - 1; j++) for (int i = 1; i < N - 1; i++)
            {
                int n = j * N + i; if (kind[n] == 0 || kind[n - 1] == 0 || kind[n + 1] == 0 || kind[n - N] == 0 || kind[n + N] == 0) continue; float x = (i + .5f) * Cell - Span / 2, z = (j + .5f) * Cell - Span / 2;
                bool airfield = x > 262 && z > -245 && z < 145; float town = close[j / 32 * (N / 32) + i / 32];
                float open = airfield ? 0 : Mathf.Clamp01((far[n] - 1.2f) / 4) * Mathf.Clamp01((town - 17) / 9); float tall = Mathf.Lerp(.27f, 1, open); grow[n] = (byte)Mathf.RoundToInt(tall * 255); if (open > .5f) meadows++; else lawns++;
            }
        // The ground under the grass, carried a little past its edge so roots never climb a kerb.
        var sum = new float[C * C]; var count = new int[C * C]; int ratio = N / C; for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) { int n = j * N + i; if (kind[n] == 0) continue; int q = j / ratio * C + i / ratio; sum[q] += top[n]; count[q]++; }
        var level = new float[C * C]; for (int q = 0; q < level.Length; q++) level[q] = count[q] > 0 ? sum[q] / count[q] : float.NaN;
        for (int pass = 0; pass < 3; pass++) { var next = (float[])level.Clone(); for (int j = 1; j < C - 1; j++) for (int i = 1; i < C - 1; i++) { int q = j * C + i; if (!float.IsNaN(level[q])) continue; float s = 0; int m = 0; for (int e = -1; e <= 1; e++) for (int f = -1; f <= 1; f++) { float v = level[q + e * C + f]; if (!float.IsNaN(v)) { s += v; m++; } } if (m > 0) next[q] = s / m; } level = next; }
        var half = level.Select(v => Mathf.FloatToHalf(float.IsNaN(v) ? 0 : v)).ToArray();
        Texture2D Save(string name, TextureFormat format, int size, Action<Texture2D> fill)
        {
            string path = Folder + "/" + name + ".asset"; var made = new Texture2D(size, size, format, false, true) { name = name, wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear }; fill(made); made.Apply(false, false);
            var old = AssetDatabase.LoadAssetAtPath<Texture2D>(path); if (old) { EditorUtility.CopySerialized(made, old); Object.DestroyImmediate(made); EditorUtility.SetDirty(old); return old; } AssetDatabase.CreateAsset(made, path); return made;
        }
        var growth = Save("Grass-growth", TextureFormat.R8, N, t => t.SetPixelData(grow, 0)); var ground = Save("Grass-ground", TextureFormat.RHalf, C, t => t.SetPixelData(half, 0));
        var shader = Shader.Find("Business Simulator/Grass Field"); if (!shader) throw new InvalidOperationException("Grass shader missing."); string skin = Folder + "/Grass-field.mat"; var material = AssetDatabase.LoadAssetAtPath<Material>(skin); if (!material) { material = new Material(shader); AssetDatabase.CreateAsset(material, skin); } material.shader = shader; material.enableInstancing = true; material.SetTexture("_Growth", growth); material.SetTexture("_Ground", ground); EditorUtility.SetDirty(material);
        foreach (var old in city.GetComponentsInChildren<GrassField>(true)) Object.DestroyImmediate(old.gameObject);
        var field = new GameObject("Grass field"); field.transform.SetParent(city.transform, false); var g = field.AddComponent<GrassField>(); g.growth = growth; g.ground = ground; g.material = material;
        var picture = new Texture2D(N, N, TextureFormat.RGB24, false); picture.SetPixels32(grow.Select((v, n) => v > 0 ? new Color32((byte)(v / 3), v, 40, 255) : kind[n] > 0 ? new Color32(90, 60, 40, 255) : new Color32((byte)Mathf.Clamp(60 + top[n] * 6, 0, 255), (byte)Mathf.Clamp(60 + top[n] * 6, 0, 255), 90, 255)).ToArray()); File.WriteAllBytes("../artifacts/city-look/grass-map.png", picture.EncodeToPNG()); Object.DestroyImmediate(picture);
        Debug.Log($"CHECK grass {lawns * Cell * Cell:0} m2 mown, {meadows * Cell * Cell:0} m2 meadow, ground {level.Where(v => !float.IsNaN(v)).DefaultIfEmpty(0).Min():0.00} to {level.Where(v => !float.IsNaN(v)).DefaultIfEmpty(0).Max():0.00}");
        if (lawns * Cell * Cell < 5000 || meadows * Cell * Cell < 5000) throw new InvalidOperationException("Hardly any grass found.");
    }
}
