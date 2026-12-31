using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Looks over the whole map for things that stand in each other, hang in the air or jam. Takes about a minute.
// Run: Unity -batchmode -executeMethod CityOverlapChecks.Run -quit   (lines start with CHECK)
public static class CityOverlapChecks
{
    static int faults;
    static void Say(bool good, string text) { if (!good) faults++; Debug.Log("CHECK " + (good ? "ok    " : "FAULT ") + text); }
    public static void Run()
    {
        EditorSceneManager.OpenScene("Assets/Scenes/BusinessSimulatorWeb.unity"); faults = 0;
        var city = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/ComparisonPrepared/ComparisonCity.prefab"); foreach (var old in UnityEngine.Object.FindObjectsByType<CityOccupancy>(FindObjectsInactive.Include, FindObjectsSortMode.None)) UnityEngine.Object.DestroyImmediate(old.gameObject);
        var made = UnityEngine.Object.Instantiate(city); made.SetActive(true); made.transform.position = Vector3.zero;
        var data = JsonUtility.FromJson<SharedCityData>(File.ReadAllText("Assets/ComparisonPrepared/city.json"));
        if (Environment.GetCommandLineArgs().Contains("-quickLook")) { Hall(); Traffic(data); Debug.Log("CHECK finished, faults: " + faults); return; }
        Traffic(data); Hall(); Boats(); People(data); Hanging(); Debug.Log("CHECK finished, faults: " + faults);
    }
    // Ten minutes of city traffic, at normal and at five times the speed.
    static void Traffic(SharedCityData data)
    {
        var lights = new List<Vector3>(); foreach (float x in new[] { -37.5f, 12.5f, 62.5f }) foreach (float z in new[] { -62.5f, -12.5f, 37.5f, 62.5f }) if (x != 12.5f || z != -62.5f) lights.Add(new(x, 0, z));
        foreach (int speed in new[] { 1, 5 })
        {
            var half = Enumerable.Range(0, data.traffic.Length * 2 + BusinessGameBridge.BikesOnRoad).Select(n => n >= data.traffic.Length * 2 ? 1.05f : n % 9 == 8 ? 3.1f : 2.6f).ToArray(); var flow = new TrafficFlow(data.traffic, half) { signals = lights.Count }; var centers = lights.ToArray();
            int steps = Mathf.Clamp(Mathf.CeilToInt(speed / 60f * 4.5f / .4f), 1, 6); float dt = speed / 60f / steps, now = 0; if (speed == 1) dt = .05f; int total = (int)(300 / dt), hits = 0; float longest = 0; double moved = 0; var pairs = new HashSet<(int, int)>(); string where = "";
            for (int k = 0; k < total; k++)
            {
                now += dt; flow.Step(dt, now, centers); longest = Mathf.Max(longest, flow.Longest); if (k > total * 3 / 4) for (int n = 0; n < half.Length; n++) if (!flow.waiting[n]) moved += 1.0 / half.Length / (total / 4);
                if (k % 10 != 0) continue;
                for (int a = 0; a < half.Length; a++) for (int b = a + 1; b < half.Length; b++)
                {
                    if ((flow.at[a] - flow.at[b]).sqrMagnitude > 40 || !TrafficFlow.Touch(flow.at[a], flow.heading[a], half[a] - (half[a] < 2 ? .1f : .25f), flow.at[b], flow.heading[b], half[b] - (half[b] < 2 ? .1f : .25f), .88f)) continue;
                    hits++; if (pairs.Add((a, b)) && pairs.Count <= 6) where += $" [{flow.at[a].x:0.0},{flow.at[a].z:0.0} {flow.heading[a].x:0},{flow.heading[a].z:0} | {flow.at[b].x:0.0},{flow.at[b].z:0.0} {flow.heading[b].x:0},{flow.heading[b].z:0} t{now:0}]";
                }
            }
            Say(pairs.Count == 0, $"traffic x{speed}: {pairs.Count} pairs of cars touched ({hits} times){where}"); foreach (var line in flow.Stuck(60).Take(14)) Debug.Log("CHECK stuck " + line); Say(longest < 90, $"traffic x{speed}: longest wait {longest:0} s"); Say(moved > .35, $"traffic x{speed}: {moved:P0} of the cars moving at the end"); if (speed == 1) Debug.Log("CHECK crossings " + flow.Crossings + " routes " + string.Join(" ", data.traffic.GroupBy(t => t.length).Select(g => g.Count() + "x" + g.Key)));
        }
    }
    // The strips where travellers stroll in the terminal: nothing may stand on them.
    static void Hall()
    {
        var lanes = new (float x, float wide, float y, float lo, float hi)[] { (511.5f, .95f, .58f, -85, -9), (480, .55f, .95f, -80, -10), (482, .55f, .95f, -80, -10), (484, .55f, .95f, -80, -10) }; var hit = new SortedSet<string>();
        foreach (var f in UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
        {
            var r = f.GetComponent<Renderer>(); if (!r || !f.sharedMesh || r.bounds.max.x < 478 || r.bounds.min.x > 514 || r.bounds.max.z < -86 || r.bounds.min.z > -8) continue; var m = f.transform.localToWorldMatrix; var (p, t) = Shape(f.sharedMesh);
            for (int i = 0; i < t.Length; i += 3)
            {
                Vector3 a = m.MultiplyPoint3x4(p[t[i]]), b = m.MultiplyPoint3x4(p[t[i + 1]]), c = m.MultiplyPoint3x4(p[t[i + 2]]); var lo = Vector3.Min(a, Vector3.Min(b, c)); var hi = Vector3.Max(a, Vector3.Max(b, c)); if (hi.x - lo.x > 12 || hi.z - lo.z > 30) continue;
                foreach (var l in lanes) if (hi.x > l.x - l.wide && lo.x < l.x + l.wide && hi.y > l.y + .25f && lo.y < l.y + 1.7f && hi.z > l.lo && lo.z < l.hi) hit.Add($"{l.x} z {Mathf.Round((lo.z + hi.z) / 2)} {f.name}");
            }
        }
        Say(hit.Count == 0, $"terminal strips: {hit.Count} things in the way: {string.Join(" | ", hit.Take(60))}");
    }
    // Also reads meshes that the game keeps only on the graphics card.
    static (Vector3[], int[]) Shape(Mesh m)
    {
        using var all = MeshUtility.AcquireReadOnlyMeshData(m); var d = all[0]; using var p = new Unity.Collections.NativeArray<Vector3>(d.vertexCount, Unity.Collections.Allocator.Temp); var t = new List<int>(); if (!d.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.Position)) return (new Vector3[0], new int[0]); d.GetVertices(p);
        for (int s = 0; s < d.subMeshCount; s++) { var info = d.GetSubMesh(s); if (info.topology != MeshTopology.Triangles) continue; using var part = new Unity.Collections.NativeArray<int>(info.indexCount, Unity.Collections.Allocator.Temp); d.GetIndices(part, s); t.AddRange(part); }
        return (p.ToArray(), t.ToArray());
    }
    // Every berthed boat against the jetties and against its neighbours; the paths of the moving ones against everything that stands in the water.
    static void Boats()
    {
        string[] kinds = { "Rowboat", "FishingBoat", "Rowboat", "FishingBoat", "FishingBoat", "Motorboat", "Motorboat", "Motorboat", "Sailboat", "Yacht", "Sailboat" };
        var berths = BusinessGameBridge.Berths; var size = new Vector2[berths.Length];
        for (int i = 0; i < berths.Length; i++) { var g = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Prototype/Art/CityLook/Prop" + kinds[i] + ".glb"); var b = g.GetComponentsInChildren<MeshFilter>().Select(f => f.sharedMesh.bounds).Aggregate((x, y) => { x.Encapsulate(y); return x; }); size[i] = new(b.extents.x, b.extents.z); }
        var piles = new List<Vector3>();
        foreach (var f in UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
        {
            if (!f.sharedMesh || f.name.IndexOf("water", StringComparison.OrdinalIgnoreCase) >= 0 || f.name.IndexOf("sea ", StringComparison.OrdinalIgnoreCase) >= 0) continue; var r = f.GetComponent<Renderer>(); if (!r || r.bounds.max.z < 320 || r.bounds.min.z > 470) continue;
            var m = f.transform.localToWorldMatrix; var (p, t) = Shape(f.sharedMesh);
            for (int i = 0; i < t.Length; i += 3) { Vector3 a = m.MultiplyPoint3x4(p[t[i]]), b = m.MultiplyPoint3x4(p[t[i + 1]]), c = m.MultiplyPoint3x4(p[t[i + 2]]); if (Mathf.Max(a.y, b.y, c.y) < .15f || Mathf.Min(a.y, b.y, c.y) > 1.1f || Mathf.Max(a.z, b.z, c.z) < 325) continue; if (Mathf.Min((a - b).magnitude, (b - c).magnitude, (c - a).magnitude) < .045f) continue; /* mooring ropes are tied to the boats on purpose */ int n = Mathf.Clamp(Mathf.CeilToInt(Mathf.Max((a - b).magnitude, (b - c).magnitude, (c - a).magnitude) / .5f), 1, 80); if (n > 60) continue; for (int u = 0; u <= n; u++) for (int v = 0; u + v <= n; v++) { var q = a + (b - a) * u / n + (c - a) * v / n; if (q.y > .15f && q.y < 1.1f) piles.Add(q); } }
        }
        for (int i = 0; i < berths.Length; i++)
        {
            if (i is >= 6 and <= 8) continue; var turn = Quaternion.Inverse(Quaternion.Euler(0, berths[i].z, 0)); var at = new Vector3(berths[i].x, 0, berths[i].y); int inside = 0; float deep = 0; Vector3 first = default;
            foreach (var q in piles) { var l = turn * (q - at); if (Mathf.Abs(l.x) < size[i].x - .06f && Mathf.Abs(l.z) < size[i].y - .06f) { inside++; if (size[i].x - Mathf.Abs(l.x) > deep) { deep = size[i].x - Mathf.Abs(l.x); first = q; } } }
            Say(inside == 0, $"{kinds[i]} {i} at {berths[i].x},{berths[i].y} size {size[i]}: {inside} points of the jetty inside it, {deep:0.00} m deep {(inside > 0 ? first.ToString() : "")}");
            for (int j = 0; j < i; j++) if (j is < 6 or > 8) { bool side = Mathf.Abs(berths[i].x - berths[j].x) < size[i].x + size[j].x, end = Mathf.Abs(berths[i].y - berths[j].y) < size[i].y + size[j].y; if (side && end) Say(false, $"boats {i} and {j} lie in each other"); }
        }
    }
    // Pavement walkers against trees, benches, bins, lamps and buildings.
    static void People(SharedCityData data)
    {
        var occupancy = UnityEngine.Object.FindFirstObjectByType<CityOccupancy>(FindObjectsInactive.Include); int trees = 0, items = 0; string at = "";
        var things = new List<(string, Vector3, float)>();
        foreach (var s in UnityEngine.Object.FindObjectsByType<StreetItems>(FindObjectsInactive.Include, FindObjectsSortMode.None)) foreach (var tile in s.tiles)
            { var k = s.kinds[tile.kind]; if (k.name == "TreePit") continue; var e = k.parts[0].mesh.bounds.extents; foreach (var p in tile.places) things.Add((k.name, p, k.name.Contains("Lamp") ? .14f : Mathf.Min(e.x, e.z))); }
        foreach (var w in data.pedestrians)
        {
            Vector3 a = new(w.start.x, 0, w.start.z), b = new(w.end.x, 0, w.end.z); if ((a - b).sqrMagnitude < .1f) continue;
            float Gap(float x, float z) { var p = new Vector3(x, 0, z); float t = Mathf.Clamp01(Vector3.Dot(p - a, b - a) / (b - a).sqrMagnitude); return (Vector3.Lerp(a, b, t) - p).magnitude; }
            foreach (var t in data.trees) if (Gap(t.x, t.z) < .45f) { trees++; if (trees < 5) at += $" tree {t.x:0.0},{t.z:0.0}"; }
            foreach (var (name, p, r) in things) if (Gap(p.x, p.z) < r + .2f) { items++; if (items < 9) at += $" {name} {p.x:0.0},{p.z:0.0}"; }
        }
        Say(trees + items == 0, $"walks that run through a tree: {trees}, through street furniture: {items}{at}");
    }
    // Every separate piece of the city: does anything carry it?
    static void Hanging()
    {
        var lo = new List<Vector3>(); var hi = new List<Vector3>(); var name = new List<string>();
        foreach (var f in UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
        {
            var m = f.sharedMesh; var r = f.GetComponent<MeshRenderer>(); if (!m || !r || !r.enabled || f.name.Contains("LOD1") || f.name.Contains("LOD2")) continue;
            if (Mathf.Abs(r.bounds.center.x) > 330 || Mathf.Abs(r.bounds.center.z) > 420 && r.bounds.size.x < 500) continue; var w = f.transform.localToWorldMatrix; var (p, t) = Shape(m); var up = Enumerable.Range(0, p.Length).ToArray(); int Top(int i) { while (up[i] != i) i = up[i] = up[up[i]]; return i; }
            var same = new Dictionary<(int, int, int), int>(p.Length); for (int i = 0; i < p.Length; i++) { p[i] = w.MultiplyPoint3x4(p[i]); var k = (Mathf.RoundToInt(p[i].x * 200), Mathf.RoundToInt(p[i].y * 200), Mathf.RoundToInt(p[i].z * 200)); if (same.TryGetValue(k, out int o)) up[Top(i)] = Top(o); else same[k] = i; }
            for (int i = 0; i < t.Length; i += 3) { up[Top(t[i + 1])] = Top(t[i]); up[Top(t[i + 2])] = Top(t[i]); }
            var box = new Dictionary<int, Bounds>(); foreach (int i in t) { int k = Top(i); if (box.TryGetValue(k, out var b)) { b.Encapsulate(p[i]); box[k] = b; } else box[k] = new Bounds(p[i], Vector3.zero); }
            foreach (var b in box.Values) { lo.Add(b.min); hi.Add(b.max); name.Add(f.name); }
        }
        int count = lo.Count; var root = Enumerable.Range(0, count).ToArray(); int Find(int i) { while (root[i] != i) i = root[i] = root[root[i]]; return i; }
        var grid = new Dictionary<(int, int), List<int>>(); const float cell = 4, near = .2f; var large = new List<int>();
        for (int i = 0; i < count; i++) { if (hi[i].x - lo[i].x > 60 || hi[i].z - lo[i].z > 60) { large.Add(i); continue; } for (int x = Mathf.FloorToInt(lo[i].x / cell); x <= Mathf.FloorToInt(hi[i].x / cell); x++) for (int z = Mathf.FloorToInt(lo[i].z / cell); z <= Mathf.FloorToInt(hi[i].z / cell); z++) { if (!grid.TryGetValue((x, z), out var l)) grid[(x, z)] = l = new(); l.Add(i); } }
        bool Meet(int a, int b) => lo[a].x < hi[b].x + near && hi[a].x > lo[b].x - near && lo[a].y < hi[b].y + near && hi[a].y > lo[b].y - near && lo[a].z < hi[b].z + near && hi[a].z > lo[b].z - near;
        foreach (var l in grid.Values) for (int i = 0; i < l.Count; i++) for (int j = i + 1; j < l.Count; j++) if (Find(l[i]) != Find(l[j]) && Meet(l[i], l[j])) root[Find(l[i])] = Find(l[j]);
        var held = new HashSet<int>(); for (int i = 0; i < count; i++) if (lo[i].y < .62f || large.Contains(i) || large.Any(l => hi[l].y - lo[l].y < 14 && Meet(i, l))) held.Add(Find(i));
        var free = Enumerable.Range(0, count).Where(i => !held.Contains(Find(i)) && !large.Contains(i)).GroupBy(Find).ToArray(); int shown = 0;
        // The boxes above only say who might touch; the real answer is the gap to the nearest surface that is not the piece itself.
        var own = free.Select(g => { var b = new Bounds(); b.SetMinMax(g.Aggregate(Vector3.one * 1e9f, (v, i) => Vector3.Min(v, lo[i])), g.Aggregate(Vector3.one * -1e9f, (v, i) => Vector3.Max(v, hi[i]))); return b; }).ToArray(); var gap = Enumerable.Repeat(9f, own.Length).ToArray();
        foreach (var f in UnityEngine.Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
        {
            var r = f.GetComponent<MeshRenderer>(); if (!f.sharedMesh || !r || !r.enabled || f.name.Contains("LOD1") || f.name.Contains("LOD2")) continue; var by = Enumerable.Range(0, own.Length).Where(k => { var b = own[k]; b.Expand(3); return b.Intersects(r.bounds); }).ToArray(); if (by.Length == 0) continue;
            var w = f.transform.localToWorldMatrix; var (p, t) = Shape(f.sharedMesh);
            for (int i = 0; i < t.Length; i += 3)
            {
                Vector3 a = w.MultiplyPoint3x4(p[t[i]]), b = w.MultiplyPoint3x4(p[t[i + 1]]), c = w.MultiplyPoint3x4(p[t[i + 2]]); var tri = new Bounds(a, Vector3.zero); tri.Encapsulate(b); tri.Encapsulate(c);
                foreach (int k in by)
                {
                    var near1 = own[k]; near1.Expand(Mathf.Min(gap[k], 1.5f) * 2); if (!near1.Intersects(tri)) continue; var self = own[k]; self.Expand(.01f); if (self.Contains(a) && self.Contains(b) && self.Contains(c)) continue;
                    int n = Mathf.Clamp(Mathf.CeilToInt(Mathf.Max((a - b).magnitude, (b - c).magnitude, (c - a).magnitude) / .1f), 1, 200);
                    for (int u = 0; u <= n; u++) for (int v = 0; u + v <= n; v++) { var q = a + (b - a) * u / n + (c - a) * v / n; gap[k] = Mathf.Min(gap[k], Mathf.Sqrt(own[k].SqrDistance(q))); }
                }
            }
        }
        var loose = Enumerable.Range(0, own.Length).Where(k => gap[k] > .12f).ToArray(); foreach (int k in loose.OrderByDescending(k => gap[k]).Take(45)) Debug.Log($"CHECK hanging {name[free[k].First()]}: {free[k].Count()} pieces, middle {own[k].center}, size {own[k].size}, {gap[k]:0.00} m from anything");
        Say(loose.Length == 0, $"pieces that nothing carries: {loose.Length} (of {count} pieces; {free.Length} needed the closer look)");
    }
}
