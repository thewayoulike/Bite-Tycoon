using System.Collections.Generic;
using UnityEngine;

// A person has about 25,000 points and the browser bends every one of them each frame. From across a room most of
// them share a pixel, so people far from the camera wear a lighter copy of the same body: same shape, clothes and bones.
public static class PeopleDetail
{
    // Cell size as a part of the body's height: about 1.4 cm, then 3.2 cm.
    static readonly float[] Cells = { .008f, .019f };
    static readonly Dictionary<(Mesh, int), Mesh> light = new(); static int madeFrame = -1;

    /// 0 is the full body. A little slack on the way back keeps a person near the limit from changing to and fro.
    public static int Level(float away, int now) => away > (now == 2 ? 36 : 40) ? 2 : away > (now >= 1 ? 14 : 17) ? 1 : 0;

    /// The lighter mesh, or null while it is still to be made (one a frame, so nobody notices).
    public static Mesh Get(Mesh full, int level, float height)
    {
        if (level == 0 || !full) return full;
        if (light.TryGetValue((full, level), out var mesh) && mesh) return mesh;
        if (!full.isReadable || full.blendShapeCount > 0 || full.vertexCount < 600) return full;
        if (madeFrame == Time.frameCount) return null; madeFrame = Time.frameCount;
        Forget(); return light[(full, level)] = Simplify(full, Cells[level - 1] * height);
    }
    // The bodies of people who left are unloaded; their lighter copies go with them.
    static void Forget()
    {
        List<(Mesh, int)> gone = null;
        foreach (var pair in light) if (!pair.Key.Item1) (gone ??= new()).Add(pair.Key);
        if (gone != null) foreach (var key in gone) { if (light[key]) Object.Destroy(light[key]); light.Remove(key); }
    }
    // Points in one small cell become one. Points on two sides of a texture seam stay apart but share a place, so no crack opens.
    static Mesh Simplify(Mesh full, float cell)
    {
        var points = full.vertices; var normals = full.normals; var tangents = full.tangents; var uv = full.uv; var uv2 = full.uv2; var colors = full.colors32; var weights = full.boneWeights;
        var first = new Dictionary<Vector3Int, int>(points.Length / 3); var kept = new Dictionary<(int, int, int), int>(points.Length / 3); var source = new List<int>(points.Length / 3); var place = new List<int>(points.Length / 3); var to = new int[points.Length];
        for (int n = 0; n < points.Length; n++)
        {
            var p = points[n] / cell; var at = new Vector3Int(Mathf.FloorToInt(p.x), Mathf.FloorToInt(p.y), Mathf.FloorToInt(p.z));
            if (!first.TryGetValue(at, out int owner)) first[at] = owner = n;
            // Back to back surfaces (a sleeve and its lining) keep their own side.
            if (normals.Length > 0 && Vector3.Dot(normals[owner], normals[n]) < -.2f) { at.x += 1 << 20; if (!first.TryGetValue(at, out owner)) first[at] = owner = n; }
            var key = uv.Length > 0 ? (owner, Mathf.FloorToInt(uv[n].x * 12), Mathf.FloorToInt(uv[n].y * 12)) : (owner, 0, 0);
            if (!kept.TryGetValue(key, out int index)) { kept[key] = index = source.Count; source.Add(n); place.Add(owner); }
            to[n] = index;
        }
        T[] Take<T>(T[] all, List<int> which) { if (all.Length == 0) return null; var some = new T[which.Count]; for (int n = 0; n < some.Length; n++) some[n] = all[which[n]]; return some; }
        var mesh = new Mesh { name = full.name + " light", indexFormat = source.Count > 65000 ? UnityEngine.Rendering.IndexFormat.UInt32 : UnityEngine.Rendering.IndexFormat.UInt16, vertices = Take(points, place) };
        if (normals.Length > 0) mesh.normals = Take(normals, place); if (tangents.Length > 0) mesh.tangents = Take(tangents, source);
        if (uv.Length > 0) mesh.uv = Take(uv, source); if (uv2.Length > 0) mesh.uv2 = Take(uv2, source); if (colors.Length > 0) mesh.colors32 = Take(colors, source);
        if (weights.Length > 0) mesh.boneWeights = Take(weights, place); mesh.bindposes = full.bindposes; mesh.subMeshCount = full.subMeshCount;
        var seen = new HashSet<(int, int, int)>();
        for (int part = 0; part < full.subMeshCount; part++)
        {
            var old = full.GetTriangles(part); var next = new List<int>(old.Length / 3); seen.Clear();
            for (int n = 0; n < old.Length; n += 3)
            {
                int a = to[old[n]], b = to[old[n + 1]], c = to[old[n + 2]], pa = place[a], pb = place[b], pc = place[c];
                if (pa == pb || pb == pc || pc == pa) continue;
                var same = pa < pb && pa < pc ? (pa, pb, pc) : pb < pc ? (pb, pc, pa) : (pc, pa, pb); if (!seen.Add(same)) continue;
                next.Add(a); next.Add(b); next.Add(c);
            }
            mesh.SetTriangles(next, part, false);
        }
        mesh.bounds = full.bounds; mesh.UploadMeshData(true); return mesh;
    }
}
