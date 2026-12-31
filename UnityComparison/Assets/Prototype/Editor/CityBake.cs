using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

// The last two steps after the city was put together (tools: Unity -batchmode -quit -executeMethod CityBake.Run):
// how much open sky every place sees, saved as a picture, and the city's shapes in a smaller form.
public static class CityBake
{
    const string City = "Assets/ComparisonPrepared/ComparisonCity.prefab", Shapes = "Assets/ComparisonPrepared/PackedShapes.asset", Shade = "Assets/Prototype/Resources/CityShade.png";
    public static void Run() { BakeSky(); Pack(); AssetDatabase.SaveAssets(); }

    // Light from the open sky at 1, 5, 12 and 28 metres above the ground (red, green, blue, alpha), from a height map of the city.
    static void BakeSky()
    {
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene); var city = UnityEngine.Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(City)); city.SetActive(true); city.transform.position = Vector3.zero;
        var lots = city.GetComponent<CityOccupancy>().buildings.Select(b => b.bounds).ToArray(); var all = lots[0]; foreach (var b in lots) all.Encapsulate(b); all.Expand(new Vector3(40, 0, 40));
        const int w = 2048; float cell = Mathf.Max(all.size.x, all.size.z) / w; float left = all.center.x - cell * w / 2, low = all.center.z - cell * w / 2;
        foreach (var c in city.GetComponentsInChildren<Collider>(true)) UnityEngine.Object.DestroyImmediate(c);
        foreach (var f in city.GetComponentsInChildren<MeshFilter>()) { var r = f.GetComponent<MeshRenderer>(); if (f.sharedMesh && f.sharedMesh.vertexCount > 0 && r && r.enabled && r.bounds.max.y > 2.5f) f.gameObject.AddComponent<MeshCollider>().sharedMesh = f.sharedMesh; }
        Physics.SyncTransforms(); var high = new float[w * w];
        for (int row = 0; row < w; row += 256)
        {
            var asks = new Unity.Collections.NativeArray<RaycastCommand>(w * 256, Unity.Collections.Allocator.TempJob); var hits = new Unity.Collections.NativeArray<RaycastHit>(w * 256, Unity.Collections.Allocator.TempJob);
            for (int k = 0; k < asks.Length; k++) asks[k] = new RaycastCommand(new Vector3(left + (k % w + .5f) * cell, 300, low + (row + k / w + .5f) * cell), Vector3.down, QueryParameters.Default, 300);
            RaycastCommand.ScheduleBatch(asks, hits, 512).Complete(); for (int k = 0; k < asks.Length; k++) high[row * w + k] = hits[k].colliderEntityId == default ? 0 : Mathf.Max(0, hits[k].point.y); asks.Dispose(); hits.Dispose();
        }
        float[] levels = { 1, 5, 12, 28 }; const int o = 1024; var seen = new Vector4[o * o]; var open = new bool[o * o]; float[] steps = { 1, 2, 3.2f, 5, 7.5f, 11, 16, 23, 33, 48 };
        Parallel.For(0, o, z =>
        {
            for (int x = 0; x < o; x++)
            {
                int cx = x * 2 + 1, cz = z * 2 + 1; var sum = Vector4.zero; float own = Mathf.Max(high[cz * w + cx], high[(cz - 1) * w + cx - 1]);
                for (int d = 0; d < 16; d++)
                {
                    float a = d * Mathf.PI / 8 + .1f, dx = Mathf.Cos(a), dz = Mathf.Sin(a); Vector4 rise = Vector4.zero;
                    foreach (float s in steps) { int px = cx + Mathf.RoundToInt(dx * s / cell), pz = cz + Mathf.RoundToInt(dz * s / cell); if (px < 0 || pz < 0 || px >= w || pz >= w) break; float h = high[pz * w + px]; for (int l = 0; l < 4; l++) rise[l] = Mathf.Max(rise[l], (h - levels[l]) / s); }
                    for (int l = 0; l < 4; l++) sum[l] += 1 / (1 + rise[l] * rise[l]) / 16;   // what is left of the sky above this skyline
                }
                seen[z * o + x] = sum; open[z * o + x] = own < 2.5f;
            }
        });
        // Under a roof the map says nothing useful: walls take the light from just outside them, and further in there is no change at all.
        for (int pass = 0; pass < 5; pass++)
        {
            var next = (Vector4[])seen.Clone(); var known = (bool[])open.Clone();
            Parallel.For(1, o - 1, z => { for (int x = 1; x < o - 1; x++) { int k = z * o + x; if (open[k]) continue; var sum = Vector4.zero; int n = 0; for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) if (open[k + j * o + i]) { sum += seen[k + j * o + i]; n++; } if (n > 0) { next[k] = sum / n; known[k] = true; } } });
            seen = next; open = known;
        }
        var pixels = new Color32[o * o]; double mean = 0; for (int k = 0; k < pixels.Length; k++) { var v = open[k] ? seen[k] : Vector4.one; mean += v.x; pixels[k] = new Color32((byte)(v.x * 255), (byte)(v.y * 255), (byte)(v.z * 255), (byte)(v.w * 255)); }
        var map = new Texture2D(o, o, TextureFormat.RGBA32, false, true); map.SetPixels32(pixels); Directory.CreateDirectory("Assets/Prototype/Resources"); File.WriteAllBytes(Shade, map.EncodeToPNG()); AssetDatabase.ImportAsset(Shade);
        var t = (TextureImporter)AssetImporter.GetAtPath(Shade); t.sRGBTexture = false; t.alphaIsTransparency = false; t.mipmapEnabled = false; t.wrapMode = TextureWrapMode.Clamp; t.maxTextureSize = 1024; t.textureCompression = TextureImporterCompression.Uncompressed; t.SaveAndReimport();
        File.WriteAllText("Assets/Prototype/Resources/CityShadeArea.txt", FormattableString.Invariant($"{left} {low} {cell * w}")); AssetDatabase.ImportAsset("Assets/Prototype/Resources/CityShadeArea.txt");
        Debug.Log($"CHECK sky light: {cell * 2:0.00} m a dot, {left:0} {low:0} size {cell * w:0}, mean {mean / pixels.Length:0.00}, tallest {high.Max():0}");
    }

    // Colours in half size, directions in a quarter. Positions and texture places stay exact.
    static void Pack()
    {
        var store = AssetDatabase.LoadAssetAtPath<PackedShapes>(Shapes); if (!store) { store = ScriptableObject.CreateInstance<PackedShapes>(); AssetDatabase.CreateAsset(store, Shapes); }
        var root = PrefabUtility.LoadPrefabContents(City); double before = 0, after = 0; var made = new Dictionary<Mesh, Mesh>(); var mine = new HashSet<Mesh>(store.packed.Where(m => m)); var used = new HashSet<Mesh>();
        try
        {
            Mesh Small(Mesh m)
            {
                if (!m) return m; if (mine.Contains(m)) { used.Add(m); return m; } if (made.TryGetValue(m, out var done)) return done;
                var kinds = m.GetVertexAttributes(); bool plain = m.vertexCount >= 64 && m.isReadable && m.blendShapeCount == 0 && kinds.All(a => a.attribute is VertexAttribute.Position or VertexAttribute.Normal or VertexAttribute.Color or VertexAttribute.TexCoord0) && kinds.Any(a => a.attribute == VertexAttribute.Color && a.format == VertexAttributeFormat.Float32);
                if (!plain) return made[m] = m;
                var small = UnityEngine.Object.Instantiate(m); small.name = m.name; var p = m.vertices; var n = m.normals; var c = m.colors; var u = m.uv; bool lit = n.Length == p.Length, mapped = u.Length == p.Length; int size = 12 + 4 + 8 + 8; var raw = new byte[p.Length * size];
                for (int k = 0; k < p.Length; k++)
                {
                    int at = k * size; void F(float v) { BitConverter.TryWriteBytes(raw.AsSpan(at, 4), v); at += 4; } void H(float v) { BitConverter.TryWriteBytes(raw.AsSpan(at, 2), Mathf.FloatToHalf(v)); at += 2; } void B(float v) => raw[at++] = (byte)(sbyte)Mathf.RoundToInt(Mathf.Clamp(v, -1, 1) * 127);
                    F(p[k].x); F(p[k].y); F(p[k].z); var d = lit ? n[k] : Vector3.up; B(d.x); B(d.y); B(d.z); B(0); H(c[k].r); H(c[k].g); H(c[k].b); H(c[k].a); F(mapped ? u[k].x : 0); F(mapped ? u[k].y : 0);
                }
                small.SetVertexBufferParams(p.Length, new VertexAttributeDescriptor(VertexAttribute.Position), new VertexAttributeDescriptor(VertexAttribute.Normal, VertexAttributeFormat.SNorm8, 4), new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.Float16, 4), new VertexAttributeDescriptor(VertexAttribute.TexCoord0, VertexAttributeFormat.Float32, 2));
                small.SetVertexBufferData(raw, 0, 0, raw.Length); small.bounds = m.bounds; if (small.subMeshCount != m.subMeshCount || small.GetIndexCount(0) != m.GetIndexCount(0)) throw new InvalidOperationException("Lost faces of " + m.name);
                before += (double)m.vertexCount * m.GetVertexBufferStride(0); after += raw.Length; AssetDatabase.AddObjectToAsset(small, store); store.packed.Add(small); used.Add(small); return made[m] = small;
            }
            foreach (var f in root.GetComponentsInChildren<MeshFilter>(true)) { var s = Small(f.sharedMesh); if (s != f.sharedMesh) f.sharedMesh = s; }
            foreach (var f in root.GetComponentsInChildren<MeshCollider>(true)) { var s = Small(f.sharedMesh); if (s != f.sharedMesh) f.sharedMesh = s; }
            foreach (var m in mine) if (!used.Contains(m)) UnityEngine.Object.DestroyImmediate(m, true);
            store.packed = store.packed.Where(m => m).ToList(); EditorUtility.SetDirty(store); AssetDatabase.SaveAssets(); PrefabUtility.SaveAsPrefabAsset(root, City);
        }
        finally { PrefabUtility.UnloadPrefabContents(root); }
        int empty = AssetDatabase.LoadAssetAtPath<GameObject>(City).GetComponentsInChildren<MeshFilter>(true).Count(f => !f.sharedMesh);
        Debug.Log($"CHECK packed {made.Count(m => m.Key != m.Value)} shapes: {before / 1e6:0} MB became {after / 1e6:0} MB, {store.packed.Count} kept, {empty} without a shape");
    }
}
