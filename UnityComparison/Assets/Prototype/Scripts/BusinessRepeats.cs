using System.Linq;
using UnityEngine;

// The same shape drawn many times costs the browser a call each. Copies of a model go out together as instances;
// small boxes of one sign or fence become a single mesh.
public sealed partial class BusinessGameBridge
{
    MaterialPropertyBlock repeatMark; static readonly int RepeatId = Shader.PropertyToID("_Repeated");
    // A property block takes a renderer out of the per-object path, which leaves instancing free to gather equal ones. Detail levels and culling stay as they are.
    void DrawTogether(Transform root)
    {
        if (!SystemInfo.supportsInstancing) return; repeatMark ??= new MaterialPropertyBlock(); repeatMark.SetFloat(RepeatId, 1);
        foreach (var r in root.GetComponentsInChildren<MeshRenderer>(true)) { var m = r.sharedMaterial; if (!m || r.sharedMaterials.Length != 1) continue; if (!m.enableInstancing) m.enableInstancing = true; r.SetPropertyBlock(repeatMark); }
    }
    // The airport, the factory yards and the railway repeat the same seats, cases, containers and cars hundreds of times.
    void DrawRepeats(Transform city)
    {
        if (!SystemInfo.supportsInstancing) return; repeatMark ??= new MaterialPropertyBlock(); repeatMark.SetFloat(RepeatId, 1);
        var same = city.GetComponentsInChildren<MeshRenderer>(true).Where(r => r.sharedMaterials.Length == 1 && r.sharedMaterial && r.sharedMaterial.shader.name == "Business Simulator/Shared City" && !r.HasPropertyBlock() && r.TryGetComponent<MeshFilter>(out var f) && f.sharedMesh);
        foreach (var set in same.GroupBy(r => (r.GetComponent<MeshFilter>().sharedMesh, r.sharedMaterial))) { var parts = set.ToArray(); if (parts.Length < 4) continue; parts[0].sharedMaterial.enableInstancing = true; foreach (var r in parts) r.SetPropertyBlock(repeatMark); }
    }
    static void MergeBoxes(Transform group)
    {
        var boxes = group.GetComponentsInChildren<MeshFilter>().Where(f => f.sharedMesh && f.sharedMesh.name == "Cube" && f.sharedMesh.isReadable && f.TryGetComponent<MeshRenderer>(out var r) && r.enabled && !f.GetComponent<Collider>());
        foreach (var set in boxes.GroupBy(f => { var r = f.GetComponent<MeshRenderer>(); return (r.sharedMaterial, r.shadowCastingMode, r.receiveShadows); }).ToArray())
        {
            var parts = set.ToArray(); if (parts.Length < 2) continue; var mesh = new Mesh { name = parts[0].name + " merged" }; mesh.CombineMeshes(parts.Select(f => new CombineInstance { mesh = f.sharedMesh, transform = group.worldToLocalMatrix * f.transform.localToWorldMatrix }).ToArray(), true, true);
            var whole = new GameObject(parts[0].name); whole.layer = parts[0].gameObject.layer; whole.transform.SetParent(group, false); whole.AddComponent<MeshFilter>().sharedMesh = mesh; whole.AddComponent<OwnedMesh>().mesh = mesh; var draw = whole.AddComponent<MeshRenderer>(); draw.sharedMaterial = set.Key.sharedMaterial; draw.shadowCastingMode = set.Key.shadowCastingMode; draw.receiveShadows = set.Key.receiveShadows;
            foreach (var part in parts) { part.gameObject.SetActive(false); Destroy(part.gameObject); }
        }
    }
}
// Frees a mesh made at runtime together with the object that shows it.
public sealed class OwnedMesh : MonoBehaviour { public Mesh mesh; void OnDestroy() { if (mesh) Destroy(mesh); } }
