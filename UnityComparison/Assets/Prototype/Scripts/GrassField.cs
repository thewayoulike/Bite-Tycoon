using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

/// Real blades of grass and wild flowers around the camera.
/// Where they may grow, how tall, and how high the ground lies there is read from two baked maps
/// (Editor/GrassFieldSetup.cs), so one piece of turf serves the whole country.
public sealed class GrassField : MonoBehaviour
{
    public const float Span = 768, Tile = 8, Reach = 95; public const int Cells = 2048, Coarse = 512;
    public Texture2D growth, ground; public Material material;
    public static bool Growing;
    readonly Mesh[] turf = new Mesh[4]; readonly List<Matrix4x4>[] near = { new(), new(), new(), new() };
    Texture2D map, height; byte[] first, now; ushort[] firstHeight, nowHeight; bool[] grown; readonly Plane[] planes = new Plane[6];
    const int Tiles = (int)(Span / Tile);
    public int Drawn { get; private set; }

    void OnEnable() { RenderPipelineManager.beginCameraRendering += Draw; }
    void OnDisable() { RenderPipelineManager.beginCameraRendering -= Draw; Growing = false; }
    void OnDestroy() { foreach (var m in turf) if (m) Destroy(m); if (map) Destroy(map); if (height) Destroy(height); }

    void Prepare()
    {
        if (map) return;
        first = growth.GetRawTextureData(); firstHeight = ground.GetRawTextureData<ushort>().ToArray(); now = (byte[])first.Clone(); nowHeight = (ushort[])firstHeight.Clone();
        map = new Texture2D(Cells, Cells, TextureFormat.R8, false, true) { name = "Grass now", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
        height = new Texture2D(Coarse, Coarse, TextureFormat.RHalf, false, true) { name = "Grass ground now", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
        for (int level = 0; level < 4; level++) turf[level] = Turf(level);
        Upload();
    }
    void Upload()
    {
        map.LoadRawTextureData(now); map.Apply(false); height.SetPixelData(nowHeight, 0); height.Apply(false);
        material.SetTexture("_Growth", map); material.SetTexture("_Ground", height); material.SetVector("_FieldArea", new(-Span / 2, -Span / 2, 1 / Span, Reach));
        grown = new bool[Tiles * Tiles]; float cell = Span / Cells;
        for (int j = 0; j < Cells; j++) for (int i = 0; i < Cells; i++) if (now[j * Cells + i] > 20) grown[(int)((j + .5f) * cell / Tile) * Tiles + (int)((i + .5f) * cell / Tile)] = true;
    }
    /// Plots that are built on lose their grass; empty lots get a mown lawn inside their hedge.
    public void Plots(IEnumerable<(Vector2 at, float half, float lawn)> plots)
    {
        Prepare(); System.Array.Copy(first, now, first.Length); System.Array.Copy(firstHeight, nowHeight, firstHeight.Length);
        foreach (var (at, half, lawn) in plots)
        {
            Fill(Cells, at, half, (n) => now[n] = 0);
            if (lawn <= 0) continue;
            Fill(Cells, at, 8.3f, (n) => now[n] = 70); ushort up = Mathf.FloatToHalf(lawn); Fill(Coarse, at, 10, (n) => nowHeight[n] = up);
        }
        Upload();
    }
    static void Fill(int size, Vector2 at, float half, System.Action<int> put)
    {
        int Put(float v) => Mathf.Clamp(Mathf.RoundToInt((v + Span / 2) / Span * size - .5f), 0, size - 1);
        for (int j = Put(at.y - half); j <= Put(at.y + half); j++) for (int i = Put(at.x - half); i <= Put(at.x + half); i++) put(j * size + i);
    }

    void Draw(ScriptableRenderContext context, Camera view)
    {
        if (!growth || !ground || !material || !SystemInfo.supportsInstancing || view != Camera.main) return;
        Growing = Shader.GetGlobalFloat("_CityGrassDetail") > .5f && Shader.GetGlobalFloat("_CitySnow") < .65f; Drawn = 0; if (!Growing) return;
        Prepare(); foreach (var list in near) list.Clear();
        GeometryUtility.CalculateFrustumPlanes(view, planes); var eye = view.transform.position; int reach = Mathf.CeilToInt(Reach / Tile), x0 = Mathf.FloorToInt((eye.x + Span / 2) / Tile), z0 = Mathf.FloorToInt((eye.z + Span / 2) / Tile);
        for (int z = Mathf.Max(0, z0 - reach); z <= Mathf.Min(Tiles - 1, z0 + reach); z++) for (int x = Mathf.Max(0, x0 - reach); x <= Mathf.Min(Tiles - 1, x0 + reach); x++)
            {
                if (!grown[z * Tiles + x]) continue;
                float px = (x + .5f) * Tile, pz = (z + .5f) * Tile, y = Mathf.HalfToFloat(nowHeight[(int)(pz / Span * Coarse) * Coarse + (int)(px / Span * Coarse)]);
                var box = new Bounds(new(px - Span / 2, y + .3f, pz - Span / 2), new(Tile + 1, 5, Tile + 1)); float gap = Mathf.Sqrt(box.SqrDistance(eye)); if (gap > Reach || !GeometryUtility.TestPlanesAABB(planes, box)) continue;
                near[gap < 19 ? 0 : gap < 44 ? 1 : gap < 70 ? 2 : 3].Add(Matrix4x4.Translate(new(px - Span / 2, 0, pz - Span / 2)));
            }
        for (int level = 0; level < 4; level++)
        {
            Drawn += near[level].Count; if (near[level].Count == 0) continue;
            Graphics.DrawMeshInstanced(turf[level], 0, material, near[level], null, ShadowCastingMode.Off, true, gameObject.layer, view, LightProbeUsage.Off);
        }
    }

    // One square of turf. The lighter ones hold the first part of the same blades, so nothing jumps as you come closer.
    // position: from the root. uv: place of the root in the square. uv2: height on the plant, order. color: kind, chance, bend.
    static Mesh Turf(int level)
    {
        const int all = 7200, flowers = 340; int blades = new[] { all, 2600, 900, 320 }[level], detail = new[] { 3, 2, 1, 1 }[level], count = level; level = Mathf.Min(level, 2); var dice = new System.Random(41); float R(float a = 0, float b = 1) => a + (float)dice.NextDouble() * (b - a);
        var p = new List<Vector3>(); var n = new List<Vector3>(); var root = new List<Vector2>(); var up = new List<Vector2>(); var c = new List<Color32>(); var t = new List<int>();
        int Joints(int blade) => detail == 3 && blade >= 2600 ? 2 : detail;
        void Add(Vector3 at, Vector3 normal, Vector2 from, float high, float order, float kind, float chance, float extra) { p.Add(at); n.Add(normal); root.Add(from); up.Add(new(high, order)); c.Add(new Color(kind, chance, extra, 1)); }
        for (int b = 0; b < blades; b++)
        {
            // Blades stand in loose tufts, not evenly.
            dice = new System.Random(b * 7919 + 5); float turn = R(0, 6.283f), tall = R(.55f, 1.15f), lean = R(.10f, .55f), wide = R(.75f, 1.25f), chance = R(); int tuft = b / 5; var home = new System.Random(tuft * 104729 + 11); var at = new Vector2((float)home.NextDouble() - .5f, (float)home.NextDouble() - .5f) * Tile + new Vector2(R(-.13f, .13f), R(-.13f, .13f));
            at.x = Mathf.Repeat(at.x + Tile / 2, Tile) - Tile / 2; at.y = Mathf.Repeat(at.y + Tile / 2, Tile) - Tile / 2; float order = b / (float)all;
            Vector3 side = new(Mathf.Cos(turn), 0, Mathf.Sin(turn)), ahead = new(-side.z, 0, side.x); int start = p.Count, joints = Joints(b);
            for (int k = 0; k <= joints; k++)
            {
                float h = k / (float)joints, half = .5f * wide * (level == 2 ? 1 - h : (1 - h * h) * (h == 0 ? .8f : 1)); var middle = ahead * (lean * h * h) + Vector3.up * (tall * h * (1 - lean * .25f * h)); var face = (ahead * -.35f + Vector3.up * .9f).normalized;
                // x and z of the side are kept apart by the shader: width stays width however tall the grass is.
                if (k == joints) Add(middle, face, at, h, order, 0, chance, 0); else { Add(middle, (face - side * .45f).normalized, at, h, order, 0, chance, half); Add(middle, (face + side * .45f).normalized, at, h, order, 0, chance, -half); }
            }
            for (int k = 0; k < joints - 1; k++) t.AddRange(new[] { start + k * 2, start + k * 2 + 2, start + k * 2 + 1, start + k * 2 + 1, start + k * 2 + 2, start + k * 2 + 3 }); t.AddRange(new[] { start + joints * 2 - 2, start + joints * 2, start + joints * 2 - 1 });
        }
        // Flowers, by kind: .25 stalk, .5 purple spike, .75 white petal, 1 yellow heart.
        for (int f = 0; f < (count == 3 ? flowers / 5 : level == 2 ? flowers / 2 : flowers); f++)
        {
            dice = new System.Random(f * 6151 + 77); bool spike = f % 5 < 3; float turn = R(0, 6.283f), chance = R(), tall = spike ? R(1.05f, 1.6f) : R(.85f, 1.2f); var at = new Vector2(R(-.5f, .5f), R(-.5f, .5f)) * Tile; float order = f / (float)flowers, tag = spike ? .2f : .8f; var lean = new Vector3(Mathf.Cos(turn), 0, Mathf.Sin(turn)) * R(.02f, .16f);
            Vector3 Up(float h) => lean * h * h + Vector3.up * tall * h; void Face(Vector3 a, Vector3 b2, Vector3 d, Vector3 normal, float h, float kind) { int s = p.Count; foreach (var q in new[] { a, b2, d }) Add(q, normal, at, h, order, kind, chance, tag); t.AddRange(new[] { s, s + 1, s + 2 }); }
            if (level < 2) for (int k = 0; k < 2; k++) { var side = new Vector3(Mathf.Cos(turn + k * 1.57f), 0, Mathf.Sin(turn + k * 1.57f)) * .009f; Face(-side, side, Up(1), Vector3.up, .5f, .25f); }
            if (spike)
            {
                int rings = new[] { 7, 4, 1 }[level], around = new[] { 5, 3, 2 }[level];
                for (int k = 0; k < rings; k++) for (int a = 0; a < around; a++)
                    {
                        float h = Mathf.Lerp(.50f, 1f, k / (float)rings), next = Mathf.Lerp(.50f, 1.04f, (k + (level == 2 ? 1f : 1.5f)) / rings), r = Mathf.Lerp(.052f, .016f, k / (float)rings) * (level == 2 ? .8f : 1), angle = turn + (a + k * .5f) * 6.283f / around, wide = 3.6f / around;
                        Vector3 o = new(Mathf.Cos(angle), 0, Mathf.Sin(angle)), s = new(-o.z, 0, o.x); Face(Up(h) + (o * .5f - s * wide * .5f) * r, Up(h) + (o * .5f + s * wide * .5f) * r, Up(next) + o * r * (level == 2 ? 0 : 1.25f), (o + Vector3.up * .6f).normalized, h, .5f);
                    }
            }
            else
            {
                int petals = new[] { 8, 5, 3 }[level]; var top = Up(1); var tilt = Quaternion.Euler(R(-28, 28), 0, R(-28, 28)); float size = R(.034f, .05f) * (level == 2 ? 1.3f : 1);
                for (int k = 0; k < petals; k++) { float a = k * 6.283f / petals, w = 2.7f / petals; Vector3 D(float q, float r, float y) => top + tilt * new Vector3(Mathf.Cos(q) * r, y, Mathf.Sin(q) * r); Face(D(a, size * .12f, 0), D(a - w * .5f, size, .008f), D(a + w * .5f, size, .008f), tilt * Vector3.up, 1, .75f); }
                if (level < 2) for (int k = 0; k < 4; k++) { float a = k * 1.571f; Face(top + tilt * new Vector3(0, .017f, 0), top + tilt * new Vector3(Mathf.Cos(a) * size * .36f, .006f, Mathf.Sin(a) * size * .36f), top + tilt * new Vector3(Mathf.Cos(a + 1.571f) * size * .36f, .006f, Mathf.Sin(a + 1.571f) * size * .36f), tilt * Vector3.up, 1, 1); }
            }
        }
        // The width of a blade goes along its own side, which the shader finds again from this turn.
        var tangents = new List<Vector4>(p.Count); { int v = 0; for (int b = 0; b < blades; b++) { dice = new System.Random(b * 7919 + 5); float turn = R(0, 6.283f); R(); R(); float wide = R(.75f, 1.25f); int joints = Joints(b); for (int k = 0; k <= joints; k++) for (int s = 0; s < (k == joints ? 1 : 2); s++, v++) { float h = k / (float)joints, half = k == joints ? 0 : .5f * wide * (level == 2 ? 1 - h : (1 - h * h) * (h == 0 ? .8f : 1)); half *= s == 0 ? 1 : -1; tangents.Add(new(Mathf.Cos(turn) * half, 0, Mathf.Sin(turn) * half, 1)); } } while (v++ < p.Count) tangents.Add(new(0, 0, 0, 1)); }
        var mesh = new Mesh { name = "Turf " + count, indexFormat = p.Count > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16 }; mesh.SetVertices(p); mesh.SetNormals(n); mesh.SetTangents(tangents); mesh.SetUVs(0, root); mesh.SetUVs(1, up); mesh.SetColors(c); mesh.SetTriangles(t, 0); mesh.bounds = new Bounds(new(0, 1, 0), new(Tile + 2, 60, Tile + 2)); mesh.UploadMeshData(true); return mesh;
    }
}
