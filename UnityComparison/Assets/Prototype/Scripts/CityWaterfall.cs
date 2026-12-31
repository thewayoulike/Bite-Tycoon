using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;

// The waterfall behind the lake: a stream comes down the mountain, crosses three rock ledges and drops into the water.
// Places are measured from the lake shore: "up" is metres up the mountain, "side" is metres across the stream.
public sealed partial class BusinessGameBridge
{
    static readonly Vector2 FallFoot = new(-165, -465), FallUp = new Vector2(-50, -90).normalized, FallSide = new(FallUp.y * -1, FallUp.x);
    // up, height, half the width of the stream, and whether the water falls freely to the next point.
    static readonly (float up, float high, float wide, bool drop)[] FallPath = {
        (104, 0, 1.4f, false), (92, 0, 2.2f, false), (76, 0, 3.4f, false), (68, 99.5f, 4.2f, false), (50, 97, 5, true), (46.2f, 50, 6.4f, false), (34, 47, 7, true), (31, 21.5f, 8, false), (17.5f, 19, 8.6f, true), (13.2f, 3.2f, 9.6f, false), (6, 1, 10, false) };
    const float FallHalf = 46; bool fallReady; Vector3[] fallFeet; Bounds fallBounds; float fallMist; ParticleSystem mist; readonly Plane[] fallPlanes = new Plane[6];

    static Vector3 FallPlace(float up, float side, float y) => new(FallFoot.x + FallUp.x * up + FallSide.x * side, y, FallFoot.y + FallUp.y * up + FallSide.y * side);
    static float FallMiddle(float up) => Mathf.Sin(up * .085f + .6f) * 1.8f;
    static float LandHeight(Vector3 at) => Physics.Raycast(new Vector3(at.x, 500, at.z), Vector3.down, out var hit, 520, 1 << 2) ? hit.point.y : 0;

    void UpdateWaterfall(bool inside)
    {
        if (!fallReady)
        {
            var land = sharedCity ? sharedCity.GetComponentsInChildren<MeshRenderer>(true).FirstOrDefault(r => r.name == MountainLand) : null; if (!land) return;
            fallReady = true; Physics.SyncTransforms(); BuildWaterfall(land.sharedMaterial);
        }
        if (inside || frame.fast || fallFeet == null) return;
        GeometryUtility.CalculateFrustumPlanes(viewCamera, fallPlanes); if (!GeometryUtility.TestPlanesAABB(fallPlanes, fallBounds) || fallBounds.SqrDistance(viewCamera.transform.position) > 800 * 800) return;
        // Spray hangs where the water lands and drifts off with the wind.
        mist ??= Specks("Waterfall mist", 2, 200, 0); fallMist += Mathf.Min(Time.deltaTime, .1f) * 30; var away = new Vector3(-FallUp.x, 0, -FallUp.y);
        for (; fallMist > 1; fallMist--)
        {
            int n = Random.value < .5f ? 0 : Random.value < .5f ? 1 : 2; var foot = fallFeet[n]; float size = n == 0 ? 17 : n == 1 ? 12 : 15, side = Random.Range(-1f, 1f) * (11 + n * 1.5f);
            Puff(mist, foot + new Vector3(FallSide.x, 0, FallSide.y) * side + away * Random.Range(3f, 8f) + Vector3.up * Random.Range(0, 4f), away * Random.Range(.6f, 2.2f) + Vector3.up * Random.Range(.7f, 2f) + new Vector3(.4f, 0, .15f) * Mathf.Clamp01(frame.wind * .05f), size * Random.Range(.7f, 1.25f), Random.Range(3.5f, 5.5f), new(.93f, .96f, .98f, n == 0 ? .13f : .19f));
        }
    }

    void BuildWaterfall(Material rock)
    {
        var root = Group(sharedCity, "Waterfall");
        // Walk down the path in small steps. Where no height is given the stream runs over the mountain itself.
        var steps = new List<(float up, float high, float wide, bool drop, float lip, float foot)>(); float lipHigh = 0, footUp = 104;
        for (int n = 0; n < FallPath.Length - 1; n++)
        {
            var a = FallPath[n]; var b = FallPath[n + 1]; if (a.drop) lipHigh = a.high; else if (n > 0 && FallPath[n - 1].drop) footUp = a.up;
            int count = Mathf.CeilToInt(Mathf.Max(Mathf.Abs(a.up - b.up), a.high > 0 && b.high > 0 ? Mathf.Abs(a.high - b.high) : 0) / 1.35f);
            for (int k = 0; k < count; k++) { float g = k / (float)count; steps.Add((Mathf.Lerp(a.up, b.up, g), a.high > 0 && b.high > 0 ? Mathf.Lerp(a.high, b.high, g) : 0, Mathf.Lerp(a.wide, b.wide, g), a.drop, lipHigh, footUp)); }
        }
        var end = FallPath[^1]; steps.Add((end.up, end.high, end.wide, false, lipHigh, footUp));
        int rows = steps.Count; const int columns = 65; var points = new Vector3[rows * columns]; var colours = new Color[rows * columns];
        for (int r = 0; r < rows; r++) for (int c = 0; c < columns; c++)
        {
            var s = steps[r]; float side = Mathf.Lerp(-FallHalf, FallHalf, c / (columns - 1f)), middle = FallMiddle(s.up), off = Mathf.Abs(side - middle), open = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(s.wide * .95f, s.wide + 4, off));
            // The rock stands in columns and blocks, more broken away from the water.
            float broad = Mathf.PerlinNoise(side * .11f + 40, s.high * .035f + 7), block = Mathf.Floor(Mathf.PerlinNoise(side * .23f + 80, s.high * .09f + s.lip) * 6) / 6, chip = Mathf.PerlinNoise(side * .62f + 15, s.high * .42f + 31);
            float up = s.up; if (s.high > 0) up += (1.4f - (broad * 3.6f + block * 3.2f + chip * 1.1f - 2.6f)) * open * (s.drop ? 1 : .55f);
            var at = FallPlace(up, side, 0); float land = LandHeight(at), high;
            if (s.high <= 0) high = land - 2;
            else
            {
                // Out to the sides the ledges sink back into the mountain, each at its own place.
                float hold = 1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(12 + broad * 9, 27 + block * 15, off)); high = s.high + (s.drop ? 0 : open * (1.1f + chip * 1.9f + broad * 1.6f)) + (s.drop ? open * 2.4f * Mathf.InverseLerp(s.lip - 6, s.lip, s.high) : 0);
                high = Mathf.Lerp(land - 2.5f, high, hold);
            }
            points[r * columns + c] = new(at.x, high, at.z);
            float tone = .19f + broad * .06f + chip * .05f; tone *= Mathf.Lerp(.42f, 1, Mathf.InverseLerp(s.wide - 1, s.wide + 7, off)); colours[r * columns + c] = new(tone, tone * .985f, tone * .94f, 1);
        }
        // Moss and grass where the ledges lie flat and stay out of the stream.
        for (int r = 1; r < rows - 1; r++) for (int c = 1; c < columns - 1; c++)
        {
            int i = r * columns + c; var s = steps[r]; if (s.high <= 0) continue; var normal = Vector3.Cross(points[i + 1] - points[i - 1], points[i + columns] - points[i - columns]).normalized; float side = Mathf.Lerp(-FallHalf, FallHalf, c / (columns - 1f));
            if (Mathf.Abs(normal.y) > .72f && Mathf.Abs(side - FallMiddle(s.up)) > s.wide + 2.5f) colours[i] = new(.085f, .135f, .042f, 1);
        }
        var faces = new List<int>(); for (int r = 0; r < rows - 1; r++) for (int c = 0; c < columns - 1; c++) { int a = r * columns + c; faces.AddRange(new[] { a, a + 1, a + columns, a + 1, a + columns + 1, a + columns }); }
        FaceOut(points, faces); var spots = points.ToList(); var tints = colours.ToList(); Boulders(steps.Select(s => (s.up, s.high, s.wide, s.drop)).ToList(), spots, tints, faces);
        var cliff = new Mesh { name = "Waterfall cliff", indexFormat = IndexFormat.UInt32 }; cliff.SetVertices(spots); cliff.SetColors(tints); cliff.SetTriangles(faces, 0); cliff.RecalculateNormals(); cliff.RecalculateBounds();
        var wall = Group(root, "Waterfall cliff").gameObject; wall.AddComponent<MeshFilter>().sharedMesh = cliff; wall.AddComponent<MeshRenderer>().sharedMaterial = rock; fallBounds = cliff.bounds; ClearTrees(points, columns, steps.Select(s => (s.up, s.high, s.wide, s.drop)).ToList());

        // The water: one sheet from top to bottom, a loose veil in front of each fall, and foam on the lake.
        var wet = new List<Vector3>(); var flow = new List<Vector2>(); var kinds = new List<Vector4>(); var sheet = new List<int>(); fallFeet = new Vector3[3]; int feet = 0; const int across = 15;
        for (int layer = 0; layer < 2; layer++)
        {
            float time = 0, speed = 2.6f; Vector3 before = default; int last = -1;
            for (int r = 0; r < rows; r++)
            {
                var s = steps[r]; float middle = FallMiddle(s.up), fallen = Mathf.Max(0, s.lip - s.high), whole = s.drop ? Mathf.Max(1, fallen) : 1; bool over = s.drop;
                float thrown = over ? .9f + 1.5f * Mathf.Sqrt(Mathf.Clamp01(fallen / 26)) : .0f; if (layer == 1) { if (!over || fallen < 1.2f) { last = -1; if (!over) continue; } thrown += .9f + fallen * .03f; }
                var centre = FallPlace(s.up - thrown, middle, s.high); if (s.high <= 0) centre.y = LandHeight(centre);
                if (r > 0 && before != default) time += Vector3.Distance(centre, before) / Mathf.Max(speed, 1); before = centre; speed = over ? Mathf.Sqrt(9 + 2 * 9.8f * fallen) : s.high <= 0 ? 7 : 3; if (r > 0 && !over && steps[r - 1].drop && layer == 0 && feet < 3) fallFeet[feet++] = centre;
                float boil = over ? 0 : s.high > 0 && s.up <= s.foot && s.foot < 100 ? Mathf.Clamp01(1 - (s.foot - s.up) / 7) : 0; int row = wet.Count;
                for (int c = 0; c < across; c++)
                {
                    float g = c / (across - 1f) * 2 - 1, side = middle + g * s.wide * (layer == 1 ? 1.08f : 1); var p = FallPlace(s.up - thrown + (over ? g * g * .8f : 0), side, s.high);
                    p.y = s.high <= 0 ? LandHeight(p) + .7f : over ? s.high + .5f : Mathf.Max(s.high + .55f, s.up < 13.5f ? 0 : LandHeight(p) + .3f); wet.Add(p); flow.Add(new(g, time)); kinds.Add(new(over ? layer == 1 ? 3 : 1 : s.high <= 0 ? .75f : 0, g * s.wide, boil, Mathf.Clamp01((104 - s.up) / 9)));
                }
                if (last >= 0) for (int c = 0; c < across - 1; c++) { int a = last + c, b = row + c; sheet.AddRange(new[] { a, a + 1, b, a + 1, b + 1, b }); }
                last = row; if (r == rows - 1 || s.high > 0 && s.up < 11) break;
            }
        }
        // Foam: half a disc and a bit, open towards the lake.
        var land0 = FallPlace(13.5f, FallMiddle(13.5f), 4.22f); const int spokes = 40, rings = 12; int first = wet.Count;
        for (int a = 0; a <= spokes; a++) for (int b = 0; b <= rings; b++)
        {
            float turn = Mathf.Lerp(-1.75f, 1.75f, a / (float)spokes), far = b / (float)rings; var way = new Vector2(-FallUp.x, -FallUp.y) * Mathf.Cos(turn) + FallSide * Mathf.Sin(turn); var p = land0 + new Vector3(way.x, 0, way.y) * far * 21 + new Vector3(FallSide.x, 0, FallSide.y) * Mathf.Sin(turn) * 7;
            wet.Add(p); flow.Add(new(far, 0)); kinds.Add(new(2, way.x, way.y, turn));
        }
        for (int a = 0; a < spokes; a++) for (int b = 0; b < rings; b++) { int i = first + a * (rings + 1) + b, j = i + rings + 1; sheet.AddRange(new[] { i, i + 1, j, i + 1, j + 1, j }); }
        var water = new Mesh { name = "Waterfall water" }; water.SetVertices(wet); water.SetUVs(0, flow); water.SetUVs(1, kinds); water.SetTriangles(sheet, 0); water.RecalculateBounds();
        var stream = Group(root, "Waterfall water").gameObject; stream.AddComponent<MeshFilter>().sharedMesh = water; var look = stream.AddComponent<MeshRenderer>(); look.sharedMaterial = new Material(Resources.Load<Shader>("Waterfall")) { name = "Waterfall water" }; look.shadowCastingMode = ShadowCastingMode.Off;
    }
    // Every face looks out of the mountain, whichever way round the grid was laid.
    static void FaceOut(Vector3[] points, List<int> faces)
    {
        var sum = Vector3.zero; for (int n = 0; n < faces.Count; n += 3) sum += Vector3.Cross(points[faces[n + 1]] - points[faces[n]], points[faces[n + 2]] - points[faces[n]]); if (sum.y > 0) return;
        for (int n = 0; n < faces.Count; n += 3) (faces[n + 1], faces[n + 2]) = (faces[n + 2], faces[n + 1]);
    }
    // Rocks along the banks, at the lips and where the water lands.
    static void Boulders(List<(float up, float high, float wide, bool drop)> steps, List<Vector3> spots, List<Color> tints, List<int> faces)
    {
        var random = new System.Random(11); float Next() => (float)random.NextDouble(); var shapes = new[] { Boulder(5), Boulder(36), Boulder(67) }; var flat = steps.Where(s => !s.drop && s.high > 0 && s.up < 70).ToList();
        for (int n = 0; n < 54; n++)
        {
            var s = n < 16 ? flat.Where(f => f.up < 15 && f.up > 8).ElementAt(random.Next(flat.Count(f => f.up < 15 && f.up > 8))) : flat[random.Next(flat.Count)]; int hand = random.Next(2) * 2 - 1;
            float side = FallMiddle(s.up) + hand * (n % 6 == 0 ? Next() * s.wide * .7f : s.wide + Next() * (n < 16 ? 9 : 4)), size = Mathf.Lerp(.7f, 2.6f, Next() * Next()); var at = FallPlace(s.up, side, 0); at.y = Mathf.Max(s.high + (n % 6 == 0 ? .1f : .5f), s.up < 15 ? Mathf.Max(LandHeight(at), 3.4f) : 0);
            var place = Matrix4x4.TRS(at, Quaternion.Euler(Next() * 40 - 20, Next() * 360, Next() * 40 - 20), new Vector3(1.15f, .85f, 1) * size); var shape = shapes[n % 3]; int first = spots.Count; float tone = .115f + Next() * .06f;
            foreach (var v in shape.vertices) { spots.Add(place.MultiplyPoint3x4(v)); tints.Add(new(tone, tone * .98f, tone * .93f, 1)); } foreach (int i in shape.triangles) faces.Add(first + i);
        }
        foreach (var shape in shapes) Destroy(shape);
    }
    // Trees that stood where the rock and the water are now. Those over a ledge stand on the ledge instead.
    void ClearTrees(Vector3[] rock, int columns, List<(float up, float high, float wide, bool drop)> steps)
    {
        var forest = sharedCity.GetComponentInChildren<ForestTrees>(true); if (!forest) return;
        foreach (var tile in forest.tiles)
        {
            if (tile.bounds.SqrDistance(fallBounds.ClosestPoint(tile.bounds.center)) > 0) continue; var keep = new List<Vector4>(); bool changed = false;
            foreach (var tree in tile.trees)
            {
                var from = new Vector2(tree.x, tree.z) - FallFoot; float up = Vector2.Dot(from, FallUp), side = Vector2.Dot(from, FallSide); if (up < 4 || up > 108 || Mathf.Abs(side) > FallHalf - 2) { keep.Add(tree); continue; }
                float top = -99; int at = -1; for (int i = 0; i < rock.Length; i++) { float dx = rock[i].x - tree.x, dz = rock[i].z - tree.z; if (dx * dx + dz * dz < 4 && rock[i].y > top) { top = rock[i].y; at = i; } }
                float room = Mathf.Abs(side - FallMiddle(up)); var s = at < 0 ? default : steps[at / columns]; float wide = at < 0 ? 5 : s.wide; if (room < wide + 5) { changed = true; continue; }
                if (at < 0 || top < tree.y + .4f) { keep.Add(tree); continue; }
                changed = true; if (s.drop || s.high <= 0 || at < columns || Mathf.Abs(rock[at].y - rock[at - columns].y) > .9f || room > 20) continue; keep.Add(new(tree.x, top - .4f, tree.z, tree.w * .8f));
            }
            if (!changed) continue; tile.trees = keep.ToArray(); tile.matrices = null; foreach (var tree in keep) tile.bounds.Encapsulate(new Bounds((Vector3)tree + Vector3.up * 10 * tree.w, new Vector3(18, 21, 18) * tree.w));
        }
    }
}
