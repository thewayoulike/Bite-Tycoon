using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

/// Draws the forest around the city from one shared copy of each tree.
/// Trees step down through four detail levels with distance, so thousands stay cheap.
[ExecuteAlways]
public sealed class ForestTrees : MonoBehaviour
{
    [System.Serializable] public sealed class Kind { public Mesh[] levels; public float far; }
    [System.Serializable] public sealed class Tile {
        public int kind;
        public Vector4[] trees; // position and size
        public Bounds bounds;
        [System.NonSerialized] public Matrix4x4[] matrices;
    }
    public const int Batch = 500;
    public Material material;
    public Kind[] kinds;
    public Tile[] tiles;
    public int Drawn { get; private set; }
    static readonly float[] Reach = { 45, 120, 330 };
    readonly List<(int kind, int level, Matrix4x4[] matrices, int count)> batches = new();
    readonly Stack<Matrix4x4[]> spare = new();
    readonly Plane[] planes = new Plane[6];
    Matrix4x4[][] open;
    int[] filled;

    void OnEnable() { RenderPipelineManager.beginCameraRendering += Draw; }
    void OnDisable() { RenderPipelineManager.beginCameraRendering -= Draw; }

    void Draw(ScriptableRenderContext context, Camera view)
    {
        if (!material || kinds == null || tiles == null || !SystemInfo.supportsInstancing) return;
        if ((view.cullingMask & 1 << gameObject.layer) == 0 || view.cameraType == CameraType.Preview || view.name == "Sea mirror" && !Mirrored) return;
        Collect(view);
        foreach (var (kind, level, matrices, count) in batches)
            if (kinds[kind].levels[level]) // a missing shape must not stop the whole picture
            Graphics.DrawMeshInstanced(kinds[kind].levels[level], 0, material, matrices, count, null, ShadowCastingMode.Off, true, gameObject.layer, view, LightProbeUsage.Off);
    }

    // Set while the lake is in view: only then do the woods show in the mirror picture, in their light shapes and only around the lake.
    public static bool Mirrored;
    void Collect(Camera view)
    {
        foreach (var batch in batches) spare.Push(batch.matrices);
        batches.Clear(); Drawn = 0;
        int slots = kinds.Length * 4;
        if (open == null || open.Length != slots) { open = new Matrix4x4[slots][]; filled = new int[slots]; }
        GeometryUtility.CalculateFrustumPlanes(view, planes);
        var eye = view.transform.position; float zoom = Mathf.Tan(view.fieldOfView * .5f * Mathf.Deg2Rad) / .384f;
        bool mirror = view.name == "Sea mirror";
        foreach (var tile in tiles)
        {
            float far = kinds[tile.kind].far; if (mirror) { if (far > 0 || (tile.bounds.ClosestPoint(new(-135, 8, -425)) - new Vector3(-135, 8, -425)).sqrMagnitude > 150 * 150) continue; }
            else if (!GeometryUtility.TestPlanesAABB(planes, tile.bounds)) continue;
            if (far > 0 && Mathf.Sqrt(tile.bounds.SqrDistance(eye)) * zoom > far) continue;
            tile.matrices ??= Matrices(tile);
            for (int i = 0; i < tile.trees.Length; i++)
            {
                var tree = tile.trees[i]; float dx = tree.x - eye.x, dy = tree.y - eye.y, dz = tree.z - eye.z, gap = Mathf.Sqrt(dx * dx + dy * dy + dz * dz) * zoom;
                if (far > 0 && gap > far) continue;
                if (mirror) gap = Mathf.Max(gap, Reach[1]);
                int level = gap < Reach[0] ? 0 : gap < Reach[1] ? 1 : gap < Reach[2] ? 2 : 3, slot = tile.kind * 4 + level;
                var into = open[slot] ??= spare.Count > 0 ? spare.Pop() : new Matrix4x4[Batch];
                into[filled[slot]++] = tile.matrices[i]; Drawn++;
                if (filled[slot] == Batch) Close(slot);
            }
        }
        for (int slot = 0; slot < slots; slot++) if (filled[slot] > 0) Close(slot);
    }

    void Close(int slot) { batches.Add((slot / 4, slot % 4, open[slot], filled[slot])); open[slot] = null; filled[slot] = 0; }

    static Matrix4x4[] Matrices(Tile tile)
    {
        var made = new Matrix4x4[tile.trees.Length];
        for (int i = 0; i < made.Length; i++)
        {
            var t = tile.trees[i]; float turn = Mathf.Repeat(t.x * 13.37f + t.z * 7.91f, 360);
            made[i] = Matrix4x4.TRS(t, Quaternion.Euler(0, turn, 0), new Vector3(t.w * 1.28f, t.w, t.w * 1.28f));
        }
        return made;
    }
}
