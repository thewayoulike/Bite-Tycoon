using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

// Reads the project itself: scenes, prefabs, meshes, materials, textures, lights and volumes that end up in the game, and flags what is still a plain block.
// Unity.exe -batchmode -executeMethod MapAudit.Batch writes docs/MAP_AUDIT.md and artifacts/map-audit/*.csv
public static class MapAudit
{
    const string Out = "../artifacts/map-audit/";
    sealed class Shape { public int triangles, vertices, parts; public bool blocky, flatUv, noUv, noTangents; public float box, sharp; }
    static readonly Dictionary<Mesh, Shape> seen = new();
    static string Q(object s) => "\"" + (s?.ToString() ?? "").Replace("\"", "'") + "\"";
    static Shape Look(Mesh m)
    {
        if (seen.TryGetValue(m, out var s)) return s; s = new Shape { triangles = (int)Enumerable.Range(0, m.subMeshCount).Sum(n => (long)m.GetIndexCount(n)) / 3, vertices = m.vertexCount, parts = m.subMeshCount }; seen[m] = s; if (!m.isReadable && !AssetDatabase.Contains(m)) return s;
        var v = m.vertices; var n = m.normals; var uv = m.uv; var tri = m.triangles; if (tri.Length == 0) return s;
        s.noUv = uv.Length == 0; s.noTangents = m.tangents.Length == 0;
        // Share of the surface that faces exactly along an axis, share of it with a stretched or missing picture position, and how many edges are bare right angles.
        double all = 0, axis = 0, flat = 0; int step = Mathf.Max(1, tri.Length / 3 / 20000) * 3; var edges = new Dictionary<(Vector3Int, Vector3Int), Vector3>(); int right = 0, soft = 0;
        Vector3Int Key(Vector3 p) => Vector3Int.RoundToInt(p * 500);
        for (int i = 0; i + 2 < tri.Length; i += step)
        {
            Vector3 a = v[tri[i]], b = v[tri[i + 1]], c = v[tri[i + 2]], f = Vector3.Cross(b - a, c - a); float area = f.magnitude; if (area < 1e-9f) continue; f /= area; all += area; if (Mathf.Max(Mathf.Abs(f.x), Mathf.Abs(f.y), Mathf.Abs(f.z)) > .9995f) axis += area;
            if (!s.noUv) { Vector2 p = uv[tri[i]], q = uv[tri[i + 1]], r = uv[tri[i + 2]]; if (Mathf.Abs((q.x - p.x) * (r.y - p.y) - (q.y - p.y) * (r.x - p.x)) < 1e-7f) flat += area; }
            if (step == 3) for (int e = 0; e < 3; e++) { Vector3Int k = Key(v[tri[i + e]]), l = Key(v[tri[i + (e + 1) % 3]]); var key = k.GetHashCode() < l.GetHashCode() ? (k, l) : (l, k); if (edges.TryGetValue(key, out var other)) { float d = Vector3.Dot(other, f); if (d < .2f) right++; else if (d < .985f) soft++; } else edges[key] = f; }
        }
        s.box = (float)(axis / Math.Max(1e-9, all)); s.flatUv = !s.noUv && flat / Math.Max(1e-9, all) > .5; s.sharp = right + soft == 0 ? 0 : right / (float)(right + soft); s.blocky = s.box > .97f && s.sharp > .9f || s.triangles <= 12 && s.box > .9f; return s;
    }
    public static void Batch()
    {
        try { Run(); EditorApplication.Exit(0); } catch (Exception e) { Debug.LogError("CHECK FAILED " + e); EditorApplication.Exit(1); }
    }
    static void Run()
    {
        Directory.CreateDirectory(Out); var doc = new StringBuilder("# Map audit\n\nWritten by `MapAudit.Batch` from the project files. Complete lists: `artifacts/map-audit/*.csv`.\n"); var scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).Append("Assets/Scenes/BusinessSimulatorWeb.unity").Distinct().Where(File.Exists).ToArray();
        // ---- everything the game's scenes and runtime folders reach
        var roots = scenes.Concat(AssetDatabase.FindAssets("", new[] { "Assets" }).Select(AssetDatabase.GUIDToAssetPath).Where(p => p.Contains("/Resources/") && !AssetDatabase.IsValidFolder(p) && !p.Contains("/Editor/"))).Distinct().ToArray();
        var used = AssetDatabase.GetDependencies(roots, true).Where(p => p.StartsWith("Assets/")).OrderBy(p => p).ToArray();
        File.WriteAllLines(Out + "assets.csv", used.Select(p => Q(p) + "," + Q(AssetDatabase.GetMainAssetTypeAtPath(p)?.Name) + "," + new FileInfo(p).Length).Prepend("path,type,bytes"));
        doc.Append("\n## What is in the game\n\n| kind | count |\n|---|---|\n"); foreach (var g in used.GroupBy(p => AssetDatabase.GetMainAssetTypeAtPath(p)?.Name ?? "?").OrderByDescending(g => g.Count())) doc.Append("| " + g.Key + " | " + g.Count() + " |\n");
        // ---- scenes: nodes, lights, volumes
        doc.Append("\n## Scenes, lights and volumes\n"); BusinessGameBridge bridge = null;
        foreach (var path in scenes)
        {
            var scene = EditorSceneManager.OpenScene(path); var all = scene.GetRootGameObjects().SelectMany(g => g.GetComponentsInChildren<Transform>(true)).ToArray(); doc.Append("\n**" + path + "**: " + all.Length + " nodes, " + all.Count(t => t.GetComponent<Renderer>()) + " renderers\n\n"); bridge = Object.FindFirstObjectByType<BusinessGameBridge>(FindObjectsInactive.Include) ?? bridge;
            foreach (var l in all.Select(t => t.GetComponent<Light>()).Where(l => l)) doc.Append("- light `" + l.name + "`: " + l.type + ", " + l.intensity.ToString("0.##") + ", shadows " + l.shadows + "\n");
            foreach (var o in all.Select(t => t.GetComponent<Volume>()).Where(o => o)) doc.Append("- volume `" + o.name + "`: " + (o.sharedProfile ? string.Join(", ", o.sharedProfile.components.Where(c => c.active).Select(c => c.GetType().Name)) : "no profile") + "\n");
            doc.Append("- decal projectors: " + all.Count(t => t.GetComponents<Component>().Any(c => c && c.GetType().Name == "DecalProjector")) + ", terrains: " + all.Count(t => t.GetComponent<Terrain>()) + ", reflection probes: " + all.Count(t => t.GetComponent<ReflectionProbe>()) + "\n");
        }
        doc.Append("- grass, flowers, forest, boulders, trails, wakes, footprints, sky, light beams and lamps are made while the game runs (`NaturalGrassPatches`, `ForestTrees`, `CityStones`, `BusinessTrails`, `BusinessSky`, `CityLightBeams`)\n");
        // ---- the city, node by node, gathered under its main groups
        var city = bridge.sharedCityPrefab; var nodes = new List<string> { "group,node,mesh,triangles,materials,width,height,depth,axisShare,rightEdges,flags" }; var groups = new Dictionary<string, (int nodes, long triangles, int blocky, double area, double blockyArea)>(); var shapes = new Dictionary<string, (int uses, Mesh mesh, double area, string material)>();
        foreach (var filter in city.GetComponentsInChildren<MeshFilter>(true))
        {
            var r = filter.GetComponent<MeshRenderer>(); var mesh = filter.sharedMesh; if (!mesh || !r || !r.enabled) continue; var top = filter.transform; while (top.parent && top.parent != city.transform) top = top.parent; var s = Look(mesh); var size = r.bounds.size; var flags = Flags(s, r.sharedMaterials);
            nodes.Add(string.Join(",", Q(top.name), Q(filter.name), Q(mesh.name), s.triangles, r.sharedMaterials.Length, size.x.ToString("0.0"), size.y.ToString("0.0"), size.z.ToString("0.0"), s.box.ToString("0.00"), s.sharp.ToString("0.00"), Q(flags)));
            double area = Math.Min(4000, size.x * size.y + size.z * size.y + size.x * size.z * .5); string family = Regex.Replace(top.name, @"[\d:\-_].*$", "").Trim(); if (family == "") family = top.name; groups.TryGetValue(family, out var g); groups[family] = (g.nodes + 1, g.triangles + s.triangles, g.blocky + (s.blocky ? 1 : 0), g.area + area, g.blockyArea + (s.blocky ? area : 0));
            if (s.blocky && size.y > .25f) { string k = family + " / " + Regex.Replace(filter.name, @"\d+", "#"); shapes.TryGetValue(k, out var h); shapes[k] = (h.uses + 1, mesh, h.area + area, r.sharedMaterial ? r.sharedMaterial.name : "none"); }
        }
        File.WriteAllLines(Out + "city-nodes.csv", nodes);
        doc.Append("\n## City prefab `" + AssetDatabase.GetAssetPath(city) + "`\n\n| group | nodes | triangles | plain blocks |\n|---|---|---|---|\n"); foreach (var g in groups.OrderByDescending(g => g.Value.blockyArea).Take(70)) doc.Append("| " + g.Key + " | " + g.Value.nodes + " | " + g.Value.triangles + " | " + g.Value.blocky + " |\n");
        doc.Append("\n### Plain blocks that show most (right-angled, no bevels)\n\n| where | copies | triangles | material |\n|---|---|---|---|\n"); foreach (var s in shapes.OrderByDescending(s => s.Value.area).Take(50)) doc.Append("| " + s.Key + " | " + s.Value.uses + " | " + Look(s.Value.mesh).triangles + " | " + s.Value.material + " |\n");
        // ---- every prefab and model
        var models = new List<string> { "path,meshes,triangles,materials,axisShare,rightEdges,noUv,flatUv,flags" }; var poor = new List<(string path, float box, int triangles, string flags)>();
        foreach (var p in used.Where(p => AssetDatabase.GetMainAssetTypeAtPath(p) == typeof(GameObject)))
        {
            var g = AssetDatabase.LoadAssetAtPath<GameObject>(p); if (!g) continue; var fs = g.GetComponentsInChildren<MeshFilter>(true).Where(f => f.sharedMesh).ToArray(); var skins = g.GetComponentsInChildren<SkinnedMeshRenderer>(true).Where(k => k.sharedMesh).ToArray(); if (fs.Length + skins.Length == 0) continue; var ls = fs.Select(f => Look(f.sharedMesh)).ToArray(); int tris = ls.Sum(l => l.triangles) + skins.Sum(k => (int)k.sharedMesh.GetIndexCount(0) / 3); var mats = g.GetComponentsInChildren<Renderer>(true).SelectMany(r => r.sharedMaterials).Where(m => m).Distinct().ToArray();
            float box = ls.Length == 0 ? 0 : ls.Sum(l => l.box * l.triangles) / Mathf.Max(1, ls.Sum(l => l.triangles)), sharp = ls.Length == 0 ? 0 : ls.Sum(l => l.sharp * l.triangles) / Mathf.Max(1, ls.Sum(l => l.triangles)); string flags = (box > .9f && sharp > .8f ? "blocky " : "") + (mats.Length == 1 && fs.Length > 2 ? "one-material " : "") + (ls.Any(l => l.noUv) ? "no-uv " : "") + (ls.Any(l => l.flatUv) ? "flat-uv " : "") + (tris < 60 && fs.Length > 0 ? "very-few-triangles " : "");
            models.Add(string.Join(",", Q(p), fs.Length + skins.Length, tris, mats.Length, box.ToString("0.00"), sharp.ToString("0.00"), ls.Count(l => l.noUv), ls.Count(l => l.flatUv), Q(flags.Trim()))); if (flags.Contains("blocky") || flags.Contains("one-material")) poor.Add((p, box, tris, flags.Trim()));
        }
        File.WriteAllLines(Out + "models.csv", models); doc.Append("\n## Models (" + (models.Count - 1) + ")\n\nFlagged (" + poor.Count + "):\n\n| model | triangles | flat to an axis | flags |\n|---|---|---|---|\n"); foreach (var m in poor.OrderByDescending(m => m.box).Take(60)) doc.Append("| " + m.path.Replace("Assets/", "") + " | " + m.triangles + " | " + (m.box * 100).ToString("0") + "% | " + m.flags + " |\n");
        // ---- materials and textures
        var materials = new List<string> { "path,shader,baseMap,normalMap,occlusionMap,smoothness,metallic,notes" }; int bare = 0; var bareList = new List<string>();
        foreach (var p in used.Where(p => AssetDatabase.GetMainAssetTypeAtPath(p) == typeof(Material)))
        {
            var m = AssetDatabase.LoadAssetAtPath<Material>(p); string T(string id) => m.HasProperty(id) && m.GetTexture(id) ? m.GetTexture(id).name : ""; float F(string id) => m.HasProperty(id) ? m.GetFloat(id) : 0; bool own = m.shader.name.StartsWith("Business"); string note = own ? "relief, dirt, AO and wetness come from the shader" : T("_BaseMap") == "" && T("_BumpMap") == "" ? "plain colour" : ""; if (note == "plain colour") { bare++; bareList.Add(p); }
            materials.Add(string.Join(",", Q(p), Q(m.shader.name), Q(T("_BaseMap")), Q(T("_BumpMap")), Q(T("_OcclusionMap")), F("_Smoothness").ToString("0.00"), F("_Metallic").ToString("0.00"), Q(note)));
        }
        File.WriteAllLines(Out + "materials.csv", materials); doc.Append("\n## Materials (" + (materials.Count - 1) + ")\n\n" + bare + " are one plain colour without any texture or relief:\n\n"); foreach (var b in bareList.Take(40)) doc.Append("- " + b.Replace("Assets/", "") + "\n");
        var textures = new List<string> { "path,width,height,format,sRGB,mips,type" }; foreach (var p in used) if (AssetImporter.GetAtPath(p) is TextureImporter t) { var x = AssetDatabase.LoadAssetAtPath<Texture>(p); if (x) textures.Add(string.Join(",", Q(p), x.width, x.height, x is Texture2D d ? d.format.ToString() : "", t.sRGBTexture, t.mipmapEnabled, t.textureType)); }
        File.WriteAllLines(Out + "textures.csv", textures); doc.Append("\n## Textures: " + (textures.Count - 1) + " (see textures.csv)\n");
        // ---- blocks that only exist in code
        doc.Append("\n## Boxes and balls made by code while the game runs\n\n| script | places in code |\n|---|---|\n"); foreach (var f in Directory.GetFiles("Assets/Prototype/Scripts", "*.cs").Select(f => (f, n: Regex.Matches(File.ReadAllText(f), @"(?<![A-Za-z])(Box|Sphere|Cylinder)\((?!Transform)|CreatePrimitive\(").Count)).Where(x => x.n > 0).OrderByDescending(x => x.n)) doc.Append("| " + Path.GetFileName(f.f) + " | " + f.n + " |\n");
        File.WriteAllText("../docs/MAP_AUDIT.md", doc.ToString()); Debug.LogError("CHECK audit written: " + used.Length + " assets, " + (nodes.Count - 1) + " city nodes, " + (models.Count - 1) + " models, " + (materials.Count - 1) + " materials, " + (textures.Count - 1) + " textures");
    }
    static string Flags(Shape s, Material[] m) => (s.blocky ? "blocky " : "") + (s.noUv ? "no-uv " : "") + (s.flatUv ? "flat-uv " : "") + (m.Any(x => !x) ? "missing-material" : "");
}
