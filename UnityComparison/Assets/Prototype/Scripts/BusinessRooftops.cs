using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

// The rooftop is a working dining floor: the tables the owner has placed, their guests, and its own waiters and cleaners.
// The room below supplies the plan, so the same points and models are used one storey up.
public sealed partial class BusinessGameBridge
{
    const float RoofDeck = 5.4f;
    sealed class RoofFloor { public Transform root; public string look; public readonly Dictionary<string, GameObject> tables = new(), people = new(); }
    readonly Dictionary<string, RoofFloor> roofs = new();
    // Where guests come out of the stair house.
    static readonly Vector3 RoofDoor = RestaurantPoint(-10.5f, -4);
    bool RoofView(BusinessProperty p) => p != null && p.owned && p.kind is "restaurant" or "cafe" && frame.detail == "exterior" && frame.floor > 0;
    Transform RoofSite(BusinessProperty p) => p.preserveExterior ? ShopModel(p) : properties.TryGetValue(p.id, out var root) && root ? root.transform.Find("Building and site") : null;
    void RoofCamera(BusinessProperty p)
    {
        var site = RoofSite(p); if (!site) return;
        target = site.TransformPoint(new(0, RoofDeck + .8f, -1.6f)); distance = 19; pitch = 42;
        // Look in from the side: the big sign stands along the street.
        yaw = site.eulerAngles.y - 72;
    }
    void UpdateRoofs()
    {
        var live = new HashSet<string>();
        foreach (var state in frame.frontages ?? Array.Empty<BusinessContents>())
        {
            var p = frame.properties.FirstOrDefault(p => p.id == state.id);
            if (p == null || !p.owned || !p.terrace || p.kind is not ("restaurant" or "cafe") || (state.roof?.tables?.Length ?? 0) + (state.roof?.staff?.Length ?? 0) == 0) continue;
            // Inside the dining room the building above it is hidden.
            bool inside = p.id == frame.focus && IsInteriorView(); var site = inside ? null : RoofSite(p); if (!site) { if (inside && roofs.ContainsKey(p.id)) live.Add(p.id); continue; }
            if (p.id != frame.focus && Vector3.Distance(viewCamera.transform.position, site.position) > 130) continue;
            live.Add(p.id); string look = RestaurantInteriorLook(state, p);
            if (roofs.TryGetValue(p.id, out var roof) && (!roof.root || roof.look != look)) { if (roof.root) Destroy(roof.root.gameObject); roofs.Remove(p.id); roof = null; }
            if (roof == null) { roof = new RoofFloor { root = Group(site, "Rooftop dining"), look = look }; roof.root.localPosition = Vector3.up * (RoofDeck - .44f); roofs[p.id] = roof; }
            bool close = Vector3.Distance(viewCamera.transform.position, site.position) < 75;
            var floor = new BusinessContents { id = state.id, restaurantType = state.restaurantType, interiorStyle = state.interiorStyle, speed = state.speed, tables = state.roof.tables, customers = close ? state.roof.customers : null, staff = close ? state.roof.staff : null };
            RestaurantState(p, floor, roof.root.gameObject, roof.tables, roof.people, RoofDoor);
            foreach (var set in roof.tables.Values) if (!set.transform.Find("Sunshade")) Sunshade(set.transform, p.accent);
        }
        foreach (string id in roofs.Keys.Where(id => !live.Contains(id)).ToArray()) { if (roofs[id].root) Destroy(roofs[id].root.gameObject); roofs.Remove(id); }
    }
    Mesh sunshadeCloth, sunshadeTrim;
    // A parasol over each table: panels in the owner's colour and cream, with a pole through the tabletop.
    void Sunshade(Transform table, string accent)
    {
        sunshadeCloth ??= SunshadePanels(0); sunshadeTrim ??= SunshadePanels(1);
        var shade = Group(table, "Sunshade"); shade.localPosition = Vector3.up * .44f;
        DiningRod(shade, "Parasol pole", new(0, .8f, 0), new(0, 2.52f, 0), .045f, wood);
        void Cloth(Mesh mesh, Material material) { var part = Group(shade, "Parasol cloth").gameObject; part.AddComponent<MeshFilter>().sharedMesh = mesh; part.AddComponent<MeshRenderer>().sharedMaterial = material; }
        Cloth(sunshadeCloth, ColorMat(accent?.TrimStart('#') is { Length: 6 } hex ? hex : "8C3B34")); Cloth(sunshadeTrim, ColorMat("F6EFDD"));
    }
    static Mesh SunshadePanels(int odd)
    {
        const int sides = 8; const float radius = 1.32f; var points = new List<Vector3>(); var faces = new List<int>();
        void Face(params Vector3[] ring)
        {
            // Both sides, each with its own corners, so the cloth is lit correctly from above and below.
            for (int side = 0; side < 2; side++) { int at = points.Count; points.AddRange(side == 0 ? ring : ring.Reverse()); for (int i = 2; i < ring.Length; i++) { faces.Add(at); faces.Add(at + i - 1); faces.Add(at + i); } }
        }
        for (int i = odd; i < sides; i += 2)
        {
            Vector3 P(float turn, float r, float y) => new(Mathf.Cos(turn * Mathf.PI * 2 / sides) * r, y, Mathf.Sin(turn * Mathf.PI * 2 / sides) * r);
            // The cloth sags a little between the ribs and hangs in a short valance.
            Face(new Vector3(0, 2.5f, 0), P(i + 1, radius * .55f, 2.24f), P(i, radius * .55f, 2.24f));
            Face(P(i, radius * .55f, 2.24f), P(i + 1, radius * .55f, 2.24f), P(i + 1, radius, 2f), P(i + .5f, radius * .96f, 1.98f), P(i, radius, 2f));
            Face(P(i, radius, 2f), P(i + .5f, radius * .96f, 1.98f), P(i + 1, radius, 2f), P(i + 1, radius, 1.86f), P(i + .5f, radius * .96f, 1.8f), P(i, radius, 1.86f));
        }
        var mesh = new Mesh { name = "Parasol cloth " + odd }; mesh.SetVertices(points); mesh.SetTriangles(faces, 0); mesh.RecalculateNormals(); mesh.RecalculateBounds(); return mesh;
    }
}
