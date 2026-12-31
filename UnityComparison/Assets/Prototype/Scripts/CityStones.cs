using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

// Loose boulders on the hills around the city: solid shapes with real edges, set out near the place being looked at.
public sealed partial class BusinessGameBridge
{
    const float StoneTile = 16; const int StoneReach = 5; Mesh[] stoneShapes; Material stoneMaterial; bool stonesReady;
    readonly Dictionary<Vector2Int, List<(int shape, Matrix4x4 at)>> stoneTiles = new(); readonly Queue<Vector2Int> stoneQueue = new(); Vector2Int stoneCentre = new(9999, 0);
    readonly List<Matrix4x4>[] stonesNow = { new(), new(), new(), new() };

    void UpdateStones(bool inside)
    {
        if (inside || frame.fast || distance > 260) return;
        if (!stonesReady)
        {
            stonesReady = true; Material land = null; foreach (var r in sharedCity.GetComponentsInChildren<MeshRenderer>(true)) if (r.name == MountainLand) { land = r.sharedMaterial; break; }
            if (!land || !SystemInfo.supportsInstancing) return;
            stoneMaterial = new Material(land) { name = "Boulders", enableInstancing = true }; stoneMaterial.SetFloat("_WildGround", 2); LayBreakwater(); stoneShapes = new Mesh[stonesNow.Length]; for (int n = 0; n < stoneShapes.Length; n++) stoneShapes[n] = Boulder(n * 31 + 5);
        }
        if (!stoneMaterial) return; DrawBreakwater();
        var centre = new Vector2Int(Mathf.FloorToInt(target.x / StoneTile), Mathf.FloorToInt(target.z / StoneTile)); bool changed = false;
        if (centre != stoneCentre)
        {
            stoneCentre = centre; changed = true; stoneQueue.Clear(); if (stoneTiles.Count > 900) stoneTiles.Clear();
            for (int x = -StoneReach; x <= StoneReach; x++) for (int z = -StoneReach; z <= StoneReach; z++) { var key = centre + new Vector2Int(x, z); if (!stoneTiles.ContainsKey(key)) stoneQueue.Enqueue(key); }
        }
        for (int n = 0; n < 8 && stoneQueue.Count > 0; n++) { var key = stoneQueue.Dequeue(); stoneTiles[key] = Scatter(key); changed = true; }
        if (changed || NewSight(ref stoneSight))
        {
            // Only the squares in view, with room to spare for the shadows of stones just outside it.
            foreach (var list in stonesNow) list.Clear();
            for (int x = -StoneReach; x <= StoneReach; x++) for (int z = -StoneReach; z <= StoneReach; z++) if (stoneTiles.TryGetValue(centre + new Vector2Int(x, z), out var found) && found.Count > 0 && GeometryUtility.TestPlanesAABB(sight, new Bounds((Vector3)found[0].at.GetColumn(3), new(2 * StoneTile + 8, 44, 2 * StoneTile + 8)))) foreach (var (shape, at) in found) if (stonesNow[shape].Count < 500) stonesNow[shape].Add(at);
        }
        var look = new RenderParams(stoneMaterial) { shadowCastingMode = ShadowCastingMode.On, receiveShadows = true, lightProbeUsage = LightProbeUsage.Off, worldBounds = new Bounds(new(target.x, 20, target.z), new(200, 160, 200)) };
        for (int n = 0; n < stonesNow.Length; n++) if (stonesNow[n].Count > 0) Graphics.RenderMeshInstanced(look, stoneShapes[n], 0, stonesNow[n]);
    }
    readonly List<Matrix4x4>[] seaStones = { new(), new(), new(), new() }, seaStonesNow = { new(), new(), new(), new() }; Bounds seaStonesAt; Matrix4x4 stoneSight, seaSight;
    // True when the camera has moved or turned since the last time this was asked.
    bool NewSight(ref Matrix4x4 last) { var now = viewCamera.projectionMatrix * viewCamera.worldToCameraMatrix; if (now == last) return false; last = now; return true; }
    bool InFrustum(Vector3 at, float radius) { foreach (var p in sight) if (p.GetDistanceToPoint(at) < -radius) return false; return true; }
    void LayBreakwater()
    {
        var random = new System.Random(5); foreach (var s in sharedCity.GetComponent<CityOccupancy>()?.stones ?? System.Array.Empty<CityStone>())
        {
            // A little bigger than the space it fills, so neighbours wedge together.
            var at = new Vector3(s.x, s.y, s.z); var turn = Quaternion.Euler(random.Next(-25, 25), random.Next(360), random.Next(-25, 25)); seaStones[random.Next(4)].Add(Matrix4x4.TRS(at, turn, new Vector3(s.w, s.h * 1.05f, s.d) * .64f));
            if (seaStonesAt.size == Vector3.zero) seaStonesAt = new Bounds(at, Vector3.one * 4); else seaStonesAt.Encapsulate(new Bounds(at, Vector3.one * 4));
        }
    }
    void DrawBreakwater()
    {
        if (seaStonesAt.size == Vector3.zero || seaStonesAt.SqrDistance(viewCamera.transform.position) > 700 * 700) return;
        var look = new RenderParams(stoneMaterial) { shadowCastingMode = ShadowCastingMode.On, receiveShadows = true, lightProbeUsage = LightProbeUsage.Off, worldBounds = seaStonesAt };
        if (NewSight(ref seaSight)) for (int n = 0; n < 4; n++) { seaStonesNow[n].Clear(); foreach (var at in seaStones[n]) if (InFrustum(at.GetColumn(3), 6)) seaStonesNow[n].Add(at); }
        for (int n = 0; n < 4; n++) if (seaStonesNow[n].Count > 0) Graphics.RenderMeshInstanced(look, stoneShapes[n], 0, seaStonesNow[n]);
    }
    static List<(int, Matrix4x4)> Scatter(Vector2Int tile)
    {
        var made = new List<(int, Matrix4x4)>(); var random = new System.Random(tile.x * 7919 ^ tile.y * 104729); float Next() => (float)random.NextDouble();
        // They lie in loose groups, not evenly.
        int count = Next() < .55f ? 1 + random.Next(6) : 0; Vector2 middle = new(Next(), Next());
        for (int n = 0; n < count; n++)
        {
            float x = (tile.x + Mathf.Lerp(middle.x, Next(), .45f)) * StoneTile, z = (tile.y + Mathf.Lerp(middle.y, Next(), .45f)) * StoneTile, size = Mathf.Lerp(.28f, 1.7f, Mathf.Pow(Next(), 3)); var turn = Quaternion.Euler(Next() * 30 - 15, Next() * 360, Next() * 30 - 15); int shape = random.Next(4);
            if (!Physics.Raycast(new Vector3(x, 500, z), Vector3.down, out var hit, 520, 1 << 2) || hit.collider.name != MountainLand || hit.point.y < .6f || hit.normal.y < .6f) continue;
            made.Add((shape, Matrix4x4.TRS(hit.point + Vector3.up * size * .12f, turn, new Vector3(1, .72f, .85f) * size)));
        }
        return made;
    }
    // A ball with flat pieces broken off it, worn round along the breaks.
    static Mesh Boulder(int seed)
    {
        var random = new System.Random(seed); float Next() => (float)random.NextDouble(); var cuts = new List<Vector4>();
        for (int n = 0; n < 15; n++) { var d = new Vector3(Next() * 2 - 1, Next() * 2 - 1, Next() * 2 - 1).normalized; cuts.Add(new(d.x, d.y, d.z, .60f + Next() * .27f)); }
        const int round = 36, high = 21; var points = new List<Vector3>(); var colors = new List<Color>(); var order = new List<int>();
        for (int b = 0; b <= high; b++) for (int a = 0; a < round; a++)
        {
            float up = Mathf.PI * b / high, across = 2 * Mathf.PI * a / round; var p = new Vector3(Mathf.Sin(up) * Mathf.Cos(across), Mathf.Cos(up), Mathf.Sin(up) * Mathf.Sin(across));
            foreach (var c in cuts) { float over = Vector3.Dot(p, c) - c.w; if (over > 0) p -= (Vector3)c * over; }
            float rough = Mathf.PerlinNoise(p.x * 3.1f + seed + 9, p.z * 3.1f + p.y * 2.3f + 9) - .5f; float chip = Mathf.PerlinNoise(p.x * 8.3f + seed + 40, p.y * 8.3f + p.z * 5.1f + 40) - .5f; p *= 1 + rough * .12f + chip * .055f; float tone = .30f + rough * .07f; points.Add(p); colors.Add(new(tone, tone * .97f, tone * .89f, 1));
        }
        for (int b = 0; b < high; b++) for (int a = 0; a < round; a++) { int p = b * round + a, q = b * round + (a + 1) % round, r = q + round, s = p + round; if (b > 0) order.AddRange(new[] { p, q, r }); if (b < high - 1) order.AddRange(new[] { p, r, s }); }
        var mesh = new Mesh { name = "Boulder" }; mesh.SetVertices(points); mesh.SetColors(colors); mesh.SetTriangles(order, 0); mesh.RecalculateNormals(); mesh.RecalculateBounds(); return mesh;
    }
}
