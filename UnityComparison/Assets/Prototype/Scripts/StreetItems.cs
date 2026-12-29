using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

/// Benches, bins, lamps, hedges and other street furniture, drawn from one shared copy of each model.
/// Filled by Editor/StreetFurniture.cs; three detail levels by distance.
[ExecuteAlways]
public sealed class StreetItems : MonoBehaviour
{
    [System.Serializable] public sealed class Part { public int level; public Mesh mesh; public Material material; public bool shadow; }
    [System.Serializable] public sealed class Kind { public string name; public Part[] parts; public float near, middle, far; }
    [System.Serializable] public sealed class Tile
    {
        public int kind; public Vector4[] places; // position and turn in degrees
        public Bounds bounds; public bool owned; public GameObject owner; // shown only while its owner is
        [System.NonSerialized] public Matrix4x4[] matrices; [System.NonSerialized] public int[] kept;
        public Matrix4x4[] Matrices()
        {
            if (matrices != null) return matrices; matrices = new Matrix4x4[places.Length];
            for (int i = 0; i < places.Length; i++) matrices[i] = Matrix4x4.TRS(places[i], Quaternion.Euler(0, places[i].w, 0), Vector3.one);
            return matrices;
        }
        public bool Shown => !owned || owner && owner.activeInHierarchy;
    }
    const int Batch = 250;
    public Kind[] kinds; public Tile[] tiles;
    public int Drawn { get; private set; }
    readonly Plane[] planes = new Plane[6]; Matrix4x4[][] sets; int[] filled;

    void OnEnable() { RenderPipelineManager.beginCameraRendering += Draw; }
    void OnDisable() { RenderPipelineManager.beginCameraRendering -= Draw; }
    public int KindOf(string name) { for (int i = 0; i < kinds.Length; i++) if (kinds[i].name == name) return i; return -1; }

    void Draw(ScriptableRenderContext context, Camera view)
    {
        if (kinds == null || tiles == null || !SystemInfo.supportsInstancing || (view.cullingMask & 1 << gameObject.layer) == 0 || view.cameraType == CameraType.Preview || view.name == "Sea mirror") return;
        int slots = kinds.Length * 3; if (sets == null || sets.Length != slots) { sets = new Matrix4x4[slots][]; for (int i = 0; i < slots; i++) sets[i] = new Matrix4x4[Batch]; filled = new int[slots]; }
        Drawn = 0; GeometryUtility.CalculateFrustumPlanes(view, planes); var eye = view.transform.position; float zoom = Mathf.Tan(view.fieldOfView * .5f * Mathf.Deg2Rad) / .384f;
        foreach (var tile in tiles)
        {
            var kind = kinds[tile.kind];
            if (Mathf.Sqrt(tile.bounds.SqrDistance(eye)) * zoom > kind.far || !GeometryUtility.TestPlanesAABB(planes, tile.bounds) || !tile.Shown) continue;
            var matrices = tile.Matrices(); int count = tile.kept?.Length ?? matrices.Length;
            for (int n = 0; n < count; n++)
            {
                int i = tile.kept == null ? n : tile.kept[n];
                float gap = Vector3.Distance(tile.places[i], eye) * zoom; if (gap > kind.far) continue;
                int slot = tile.kind * 3 + (gap < kind.near ? 0 : gap < kind.middle ? 1 : 2); sets[slot][filled[slot]++] = matrices[i]; Drawn++;
                if (filled[slot] == Batch) Send(slot, view);
            }
        }
        for (int slot = 0; slot < slots; slot++) if (filled[slot] > 0) Send(slot, view);
    }
    // Leaves out what the running game has built over. Items that belong to a shop hide with the shop instead.
    public void Keep(System.Func<string, Vector3, bool> wanted)
    {
        foreach (var tile in tiles) if (!tile.owned || kinds[tile.kind].name is not ("ParkBench" or "FlowerTub" or "BusShelter") || !tile.owner || !tile.owner.name.StartsWith("City look"))
            { var list = new List<int>(); for (int i = 0; i < tile.places.Length; i++) if (wanted(kinds[tile.kind].name, tile.places[i])) list.Add(i); tile.kept = list.ToArray(); }
    }
    void Send(int slot, Camera view)
    {
        foreach (var part in kinds[slot / 3].parts) if (part.level == slot % 3)
                Graphics.DrawMeshInstanced(part.mesh, 0, part.material, sets[slot], filled[slot], null, part.shadow ? ShadowCastingMode.On : ShadowCastingMode.Off, true, gameObject.layer, view, LightProbeUsage.Off);
        filled[slot] = 0;
    }
}
