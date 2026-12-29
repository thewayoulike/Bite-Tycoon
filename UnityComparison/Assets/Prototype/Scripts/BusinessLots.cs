using System.Collections.Generic;
using UnityEngine;

// Empty lots: mown grass, a clipped hedge with real leaves and a post-and-rail fence.
public sealed partial class BusinessGameBridge
{
    static Mesh hedgeMesh;
    // One side of a lot. Every lot uses the same mesh, so they are drawn together.
    static Mesh HedgeMesh(float length, float height, float width)
    {
        if (hedgeMesh) return hedgeMesh; var dice = new System.Random(17); float R(float a, float b) => a + (float)dice.NextDouble() * (b - a);
        var points = new List<Vector3>(); var normals = new List<Vector3>(); var parts = new[] { new List<int>(), new List<int>(), new List<int>() }; float l = length / 2, w = width / 2;
        // The twigs inside: an uneven rounded body the leaves sit on.
        const int along = 46, round = 7; for (int i = 0; i <= along; i++) for (int j = 0; j <= round; j++)
            {
                float t = Mathf.PI * j / round, x = -l + length * i / along, bump = .9f + .1f * Mathf.PerlinNoise(x * 2.1f, j * .7f); float side = Mathf.Clamp(Mathf.Cos(t) * 1.45f, -1, 1), up = Mathf.Clamp01(Mathf.Sin(t) * 1.6f);
                points.Add(new(x, up * height * bump, side * w * bump)); normals.Add(new Vector3(0, .3f + up, side).normalized);
                if (i < along && j < round) { int a = i * (round + 1) + j; parts[0].AddRange(new[] { a, a + 1, a + round + 1, a + 1, a + round + 2, a + round + 1 }); }
            }
        for (int n = 0; n < 2300; n++)
        {
            float x = R(-l, l), pick = R(0, 2 * height + width); Vector3 at, outward; if (pick < width) { at = new(x, height, pick - w); outward = Vector3.up; } else { float s = pick < width + height ? 1 : -1; at = new(x, R(.02f, height), s * w); outward = new(0, 0, s); }
            outward = (outward + new Vector3(R(-.6f, .6f), R(-.2f, .7f), R(-.6f, .6f))).normalized; at += outward * R(-.03f, .04f); var a = Vector3.Cross(outward, new(R(-1, 1), R(-1, 1), R(-1, 1))).normalized; var b = Vector3.Cross(outward, a); float size = R(.055f, .095f); int first = points.Count;
            points.Add(at - a * size); points.Add(at + b * size * .5f + outward * .015f); points.Add(at + a * size); points.Add(at - b * size * .5f + outward * .015f); for (int k = 0; k < 4; k++) normals.Add(outward);
            var part = parts[n % 5 < 3 ? 1 : 2]; part.AddRange(new[] { first, first + 1, first + 2, first, first + 2, first + 3, first, first + 2, first + 1, first, first + 3, first + 2 });
        }
        hedgeMesh = new Mesh { name = "Clipped hedge" }; hedgeMesh.SetVertices(points); hedgeMesh.SetNormals(normals); hedgeMesh.subMeshCount = 3; for (int n = 0; n < 3; n++) hedgeMesh.SetTriangles(parts[n], n); hedgeMesh.RecalculateBounds(); return hedgeMesh;
    }
    void EmptyLot(Transform parent)
    {
        Box(parent, "Land parcel", new(0, .08f, 0), new(19, .13f, 19), ColorMat("8E9277")); Box(parent, "Site lawn", new(0, .175f, 0), new(18.6f, .13f, 18.6f), greenery);
        for (int i = -1; i <= 1; i += 2)
        {
            for (int n = 0; n <= 8; n++) { float t = -9.4f + n * 2.35f; Box(parent, "Site fence post", new(i * 9.4f, .5f, t), new(.1f, .8f, .1f), wood); Box(parent, "Site fence post", new(t, .5f, i * 9.4f), new(.1f, .8f, .1f), wood); }
            foreach (float y in new[] { .45f, .74f }) { Box(parent, "Site fence rail", new(i * 9.4f, y, 0), new(.045f, .1f, 18.8f), wood); Box(parent, "Site fence rail", new(0, y, i * 9.4f), new(18.8f, .1f, .045f), wood); }
        }
        MergeBoxes(parent);
        for (int n = 0; n < 4; n++)
        {
            var hedge = new GameObject("Site hedge").transform; hedge.SetParent(parent, false); hedge.localPosition = Quaternion.Euler(0, n * 90, 0) * new Vector3(0, .17f, 8.95f); hedge.localRotation = Quaternion.Euler(0, n * 90, 0);
            hedge.gameObject.AddComponent<MeshFilter>().sharedMesh = HedgeMesh(18.3f, .7f, .55f); hedge.gameObject.AddComponent<MeshRenderer>().sharedMaterials = new[] { ColorMat("2F4A2A"), ColorMat("4C7238"), ColorMat("6A8F45") };
        }
        foreach (int i in new[] { -1, 1 }) Plant(parent, new(i * 7.2f, .2f, -7.2f), 1.35f);
    }
}
