using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;

// Things that give way: footprints and tyre marks in snow and sand, grass that bends under people, and boats that ride the swell.
public sealed partial class BusinessGameBridge
{
    // One picture of the ground around the place being looked at, 5 cm to the pixel.
    const int TrailPixels = 2048; const float TrailSize = 102.4f, TrailSnap = 8;
    RenderTexture trail, trailSpare; Material trailMaterial; Mesh trailSheet, trailMarks; CommandBuffer trailWork; Vector2 trailCorner; float trailClock; int trailBeat;
    sealed class Tread { public Vector3 last; public bool left; }
    readonly Dictionary<Transform, Tread> treads = new();
    readonly List<Vector3> markAt = new(); readonly List<Vector2> markUv = new(); readonly List<Color> markKind = new(); readonly List<int> markOrder = new();

    void ReleaseTrails()
    {
        Shader.SetGlobalVector("_CityTrailArea", Vector4.zero); if (trail) trail.Release(); if (trailSpare) trailSpare.Release(); trail = trailSpare = null; trailWork?.Release(); trailWork = null;
    }
    void UpdateTrails(bool inside)
    {
        Shader.SetGlobalFloat("_CityDepth", frame.fast ? 0 : 1); if (!Shader.GetGlobalTexture("_SurfaceHeights")) Shader.SetGlobalTexture("_SurfaceHeights", Resources.Load<Texture2D>("SurfaceHeights"));
        if (inside || frame.fast || distance > 170) { Shader.SetGlobalVector("_CityTrailArea", Vector4.zero); treads.Clear(); return; }
        // Turned a little towards the camera, because the near half of the view shows prints best.
        var focus = Vector3.Lerp(target, viewCamera.transform.position, .25f);
        var corner = new Vector2(Mathf.Round((focus.x - TrailSize / 2) / TrailSnap) * TrailSnap, Mathf.Round((focus.z - TrailSize / 2) / TrailSnap) * TrailSnap);
        if (!trail)
        {
            RenderTexture Sheet(string name) { var t = new RenderTexture(TrailPixels, TrailPixels, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear) { name = name, wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear }; t.Create(); return t; }
            trail = Sheet("Ground marks"); trailSpare = Sheet("Ground marks before"); trailWork = new CommandBuffer { name = "Ground marks" };
            foreach (var t in new[] { trail, trailSpare }) { trailWork.SetRenderTarget(t); trailWork.ClearRenderTarget(false, true, Color.clear); }
            Graphics.ExecuteCommandBuffer(trailWork); trailCorner = corner; treads.Clear();
            if (!trailMaterial) trailMaterial = new Material(Resources.Load<Shader>("CityTrails"));
            if (!trailSheet) trailSheet = new Mesh { name = "Whole sheet", vertices = new Vector3[] { new(-1, -1), new(1, -1), new(1, 1), new(-1, 1) }, uv = new Vector2[] { new(0, 0), new(1, 0), new(1, 1), new(0, 1) }, triangles = new[] { 0, 1, 2, 0, 2, 3 } };
            if (!trailMarks) { trailMarks = new Mesh { name = "New marks" }; trailMarks.MarkDynamic(); }
        }
        trailWork.Clear(); bool work = false; trailClock += Time.deltaTime; bool beat = trailClock > .25f;
        if (corner != trailCorner || beat)
        {
            // Bent grass is up again after some ten seconds. Prints last two minutes, less while it snows.
            float prints = !beat ? 0 : frame.snow > .05f ? 1 : ++trailBeat % 2 == 0 ? 1 : 0; if (beat) trailClock = 0;
            (trail, trailSpare) = (trailSpare, trail); var shift = (corner - trailCorner) / TrailSize; trailCorner = corner;
            trailMaterial.SetTexture("_TrailBefore", trailSpare); trailMaterial.SetVector("_TrailShift", shift); trailMaterial.SetVector("_TrailFade", new Vector4(prints, beat ? 6 : 0) / 255f);
            trailWork.SetRenderTarget(trail); trailWork.DrawMesh(trailSheet, Matrix4x4.identity, trailMaterial, 0, 0); work = true;
        }
        markAt.Clear(); markUv.Clear(); markKind.Clear(); markOrder.Clear();
        foreach (var person in ambientPeople.Concat(residents.Select(r => r.actor)))
        {
            if (!person.gameObject.activeSelf || person.name == "Airport passenger" || !Moved(person, .58f, out var tread, out var step)) continue;
            var ahead = step.normalized; var across = new Vector2(ahead.y, -ahead.x); var at = new Vector2(person.position.x, person.position.z); tread.left = !tread.left;
            Mark(at + across * (tread.left ? -.12f : .12f), ahead, .095f, .20f, new(1, 0, 0)); Mark(at, ahead, .5f, .6f, new(0, 1, 0));
        }
        foreach (var car in cars)
        {
            if (!car.gameObject.activeSelf || !Moved(car, .35f, out _, out var step)) continue;
            var ahead = step.normalized; var across = new Vector2(ahead.y, -ahead.x); var at = new Vector2(car.position.x, car.position.z) - ahead * 1.4f - step / 2;
            if (Slim(car)) { Mark(at + ahead, ahead, .05f, step.magnitude / 2 + .04f, new(0, 0, .7f)); continue; }
            foreach (int side in new[] { -1, 1 }) Mark(at + across * side * .78f, ahead, .13f, step.magnitude / 2 + .04f, new(0, 0, .85f));
        }
        if (markOrder.Count > 0)
        {
            trailMarks.Clear(); trailMarks.SetVertices(markAt); trailMarks.SetUVs(0, markUv); trailMarks.SetColors(markKind); trailMarks.SetTriangles(markOrder, 0, false); trailMarks.bounds = new(Vector3.zero, Vector3.one * 9);
            if (!work) trailWork.SetRenderTarget(trail); trailWork.DrawMesh(trailMarks, Matrix4x4.identity, trailMaterial, 0, 1); work = true;
        }
        if (work) Graphics.ExecuteCommandBuffer(trailWork);
        Shader.SetGlobalTexture("_CityTrail", trail); Shader.SetGlobalVector("_CityTrailArea", new(trailCorner.x, trailCorner.y, 1 / TrailSize, 1));
    }
    // True once something has gone far enough for its next mark.
    bool Moved(Transform thing, float stride, out Tread tread, out Vector2 step)
    {
        var at = thing.position; step = default;
        if (!treads.TryGetValue(thing, out tread)) { treads[thing] = tread = new Tread { last = at }; return false; }
        step = new(at.x - tread.last.x, at.z - tread.last.z); float far = step.sqrMagnitude; if (far < stride * stride) return false;
        tread.last = at; return far < 9;
    }
    void Mark(Vector2 at, Vector2 ahead, float halfWidth, float halfLength, Color kind)
    {
        var middle = (at - trailCorner) / TrailSize * 2 - Vector2.one; if (Mathf.Abs(middle.x) > 1.02f || Mathf.Abs(middle.y) > 1.02f) return;
        var along = ahead * (halfLength * 2 / TrailSize); var across = new Vector2(ahead.y, -ahead.x) * (halfWidth * 2 / TrailSize); int first = markAt.Count;
        for (int n = 0; n < 4; n++) { float u = n is 1 or 2 ? 1 : -1, v = n > 1 ? 1 : -1; markAt.Add(middle + across * u + along * v); markUv.Add(new(u, v)); markKind.Add(kind); }
        markOrder.AddRange(new[] { first, first + 1, first + 2, first, first + 2, first + 3 });
    }

    // ---- People who leave the pavement --------------------------------------
    void AddStrollers()
    {
        // Along the wet sand, between the pier and the jetties. The water's edge is the one in CoastalWater.shader.
        float Edge(float x) => SeaShore(x) - 5; int seed = 300;
        foreach (float x in new[] { -52f, -34, 12, 40, 66, 96 }) { AmbientPerson(new(x, .05f, Edge(x) - 4 - seed % 3), new(x + 17, .05f, Edge(x + 17) - 4 - seed % 3), seed++, false); Stroll(ambientPeople[^1], t => new(t, .05f, Edge(t) - 5), x < 0 ? -52 : 12, x < 0 ? -17 : 113, 1.4f, false); }
        // Across open lawns. Grass only grows where nothing stands, so a line of unbroken grass is a clear way through.
        const float cell = 1.05f; var taken = new List<Vector3>(); var random = new System.Random(77);
        foreach (var lawn in sharedCity.GetComponentsInChildren<NaturalGrassPatches>(true))
        {
            if (lawn.transform.parent.name != "City") continue;
            foreach (var tile in lawn.tiles)
            {
                if (taken.Count >= 26) return; if (tile.points.Length < 90) continue;
                var grown = new HashSet<(int, int)>(tile.points.Select(p => (Mathf.FloorToInt(p.x / cell), Mathf.FloorToInt(p.z / cell))));
                bool Open(Vector3 a, Vector3 b)
                {
                    var way = b - a; way.y = 0; float length = way.magnitude; way /= length; var side = new Vector3(way.z, 0, -way.x) * .7f;
                    for (float s = 0; s <= length; s += .7f) for (int k = -1; k <= 1; k++) { var q = a + way * s + side * k; if (!grown.Contains((Mathf.FloorToInt(q.x / cell), Mathf.FloorToInt(q.z / cell))) || trees.Any(t => (new Vector2(t.position.x, t.position.z) - new Vector2(q.x, q.z)).sqrMagnitude < 1.7f)) return false; }
                    return true;
                }
                // Up to seven places on this lawn, and which of them can be reached from each other.
                void MoreSpots(Vector3 a, Vector3 b)
                {
                    var spots = new List<Vector3> { a, b }; for (int n = 0; n < 40 && spots.Count < 7; n++) { Vector3 c = tile.points[random.Next(tile.points.Length)]; if (Mathf.Abs(c.y - a.y) < .05f && spots.All(o => (o - c).sqrMagnitude > 16) && spots.Any(o => Open(o, c))) spots.Add(c); }
                    var clear = new bool[spots.Count, spots.Count]; for (int i = 0; i < spots.Count; i++) for (int j = 0; j < i; j++) clear[i, j] = clear[j, i] = Open(spots[i], spots[j]); StrollAmong(ambientPeople[^1], spots.Select(lawn.transform.TransformPoint).ToArray(), clear);
                }
                for (int tries = 0; tries < 30; tries++)
                {
                    Vector3 a = tile.points[random.Next(tile.points.Length)], b = tile.points[random.Next(tile.points.Length)]; var way = b - a; way.y = 0; float length = way.magnitude;
                    if (length < 9 || Mathf.Abs(a.y - b.y) > .05f || taken.Any(t => (t - a).sqrMagnitude < 45 * 45)) continue;
                    way /= length; var side = new Vector3(way.z, 0, -way.x) * .7f; bool clear = true;
                    for (float s = 0; s <= length && clear; s += .7f) for (int k = -1; k <= 1 && clear; k++) { var q = a + way * s + side * k; clear = grown.Contains((Mathf.FloorToInt(q.x / cell), Mathf.FloorToInt(q.z / cell))) && !trees.Any(t => (new Vector2(t.position.x, t.position.z) - new Vector2(q.x, q.z)).sqrMagnitude < 1.7f); }
                    if (!clear) continue;
                    taken.Add(a); AmbientPerson(lawn.transform.TransformPoint(a), lawn.transform.TransformPoint(b), seed++, false); MoreSpots(a, b); break;
                }
            }
        }
    }

    // ---- Boats --------------------------------------------------------------
    readonly Vector4[] boatAt = new Vector4[11], boatMove = new Vector4[11];
    // The same swell as CoastalWater.shader, so hulls rise with the water they sit in.
    float Swell(float x, float z)
    {
        float t = Time.timeSinceLevelLoad;
        return (Mathf.Sin(x * .15f + z * .08f - t * .78f) * .16f + Mathf.Sin(-x * .07f + z * .21f - t * 1.05f) * .10f + Mathf.Sin(x * .29f + z * .035f - t * 1.18f) * .055f) * Mathf.Lerp(.65f, 1.3f, Mathf.Clamp01(frame?.wind ?? 0));
    }
    void PlaceBoat(int i, float x, float z, float heading, bool moving, float t)
    {
        var turn = Quaternion.Euler(0, heading, 0); Vector3 f = turn * Vector3.forward, r = turn * Vector3.right; float here = Swell(x, z);
        float pitchUp = (Swell(x + f.x * 2, z + f.z * 2) - here) / 2 * Mathf.Rad2Deg, roll = (Swell(x + r.x * 1.5f, z + r.z * 1.5f) - here) / 1.5f * Mathf.Rad2Deg;
        boats[i].SetPositionAndRotation(new(x, .08f + here, z), turn * Quaternion.Euler(-pitchUp - (moving ? 1.6f : 0) + Mathf.Sin(t * .9f) * .5f, 0, roll + Mathf.Sin(t * .8f + i) * .9f));
        boatAt[i] = new(x, z, f.x, f.z); boatMove[i] = new(moving ? 1 : 0, 3.2f);
    }
}
