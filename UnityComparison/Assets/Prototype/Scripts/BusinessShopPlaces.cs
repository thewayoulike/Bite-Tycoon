using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

// Who stands where in a supermarket: one shopper per shelf spot, a line at each till, staff behind the counters.
public sealed class BusinessShopPlaces : MonoBehaviour
{
    public int floor;
    readonly Dictionary<string, int> spots = new(), lines = new();
    // x, z and the way they look. Aisle ends stay free for walking.
    static readonly Vector3[] Shelves = Spots(new[] { (-8.75f, 90f), (-2.7f, 90f), (.3f, 270f), (3.4f, 90f), (6.4f, 270f) }, new[] { -1f, .9f, 2.8f, 4.7f, 6f });
    static readonly Vector3[] Showroom = Spots(new[] { (-7f, 0f), (3.9f, 0f), (-3.9f, 0f), (7.1f, 0f), (-5.4f, 0f), (5.5f, 0f) }, new[] { .7f, -3.7f, 5.1f })
        .Concat(Spots(new[] { (-2.05f, 270f), (2.15f, 90f) }, new[] { 2f, -2.4f, 6.3f })).ToArray();
    static Vector3[] Spots((float x, float look)[] columns, float[] rows) => rows.SelectMany(z => columns.Select(c => new Vector3(c.x, z, c.look))).ToArray();
    public static int SpotCount(int floor) => floor > 0 ? Showroom.Length : Shelves.Length;

    public void Keep(int onFloor, HashSet<string> ids)
    {
        if (floor != onFloor) { floor = onFloor; spots.Clear(); lines.Clear(); }
        foreach (var map in new[] { spots, lines }) foreach (string id in map.Keys.Where(id => !ids.Contains(id)).ToArray()) map.Remove(id);
    }
    public (Vector3 at, float look) Shelf(string id, int seed)
    {
        lines.Remove(id);var all = floor > 0 ? Showroom : Shelves;
        if (!spots.TryGetValue(id, out int spot))
        {
            spot = (seed & 0xffff) * 7 % all.Length;
            for (int n = 0; n < all.Length && spots.ContainsValue(spot); n++) spot = (spot + 1) % all.Length;
            spots[id] = spot;
        }
        return (new(all[spot].x, floor > 0 ? .46f : .44f, all[spot].y), all[spot].z);
    }
    // "earlier" are the shoppers already waiting, in the order they came.
    public (Vector3 at, float look) Till(string id, IReadOnlyList<string> earlier, int open)
    {
        spots.Remove(id); open = floor > 0 ? 1 : Mathf.Clamp(open, 1, 2);
        if (!lines.TryGetValue(id, out int line) || line >= open)
            lines[id] = line = open > 1 && earlier.Count(e => lines.GetValueOrDefault(e) == 1) < earlier.Count(e => lines.GetValueOrDefault(e) == 0) ? 1 : 0;
        int place = earlier.Count(e => lines.GetValueOrDefault(e) == line);
        if (floor > 0) return (new(5.9f - place % 7 * .8f, .46f, -8.35f - place / 7 * .8f), place == 0 ? 0 : 90);
        // The second line starts between the counters, so it leaves elbow room for the cashier of the first.
        return (line == 0 ? new(-10.2f, .44f, -5.2f + place * .85f) : new(-6.05f, .44f, place == 0 ? -6.1f : -3.95f + place * .85f), place == 0 ? 90 : 180);
    }
    public Vector3[] Route(Vector3 from, Vector3 to, bool leaving)
    {
        if (floor > 0)
        {
            if (Mathf.Abs(from.z - to.z) < .3f && from.z < -7) return new[] { from, to };
            float middle = to.x + from.x < 0 ? -1.2f : 1.2f;
            return new[] { from, new(middle, .46f, from.z), new(middle, .46f, to.z), to };
        }
        if (Mathf.Abs(from.x - to.x) < .15f) return new[] { from, to };
        // Past the tills on the way out, otherwise along the free strip between tills and aisles.
        float strip = leaving && from.z < -3.9f && from.x < -2 ? -8.2f : -3.3f;
        return new[] { from, new(from.x, .44f, strip), new(to.x, .44f, strip), to };
    }
    static readonly Dictionary<string, Vector3[]> Ground = new()
    {
        // Between the counters, close to the till; a third cashier serves at the bakery.
        ["service"] = new Vector3[] { new(-6.85f, -4.75f, 270), new(-2.85f, -4.75f, 270), new(9.45f, 2.4f, 270) },
        ["care"] = new Vector3[] { new(2.6f, -4.05f, 180), new(6.4f, -4.05f, 180), new(9.45f, 4.3f, 270) },
        ["cleaner"] = new Vector3[] { new(-4.3f, 1.9f, 180), new(1.9f, 3.7f, 180), new(-9.7f, 6.2f, 180) },
        ["maintenance"] = new Vector3[] { new(9.6f, 6.4f, 0), new(8.2f, 6.4f, 0), new(-10.2f, 6.6f, 90) },
        ["receiving"] = new Vector3[] { new(9.8f, -3.1f, 270), new(10, -7.6f, 0), new(8.4f, -7.8f, 0) },
    }, Upstairs = new()
    {
        ["service"] = new Vector3[] { new(3.9f, -5.75f, 180), new(5.3f, -5.75f, 180), new(6.7f, -5.75f, 180) },
        ["electronics"] = new Vector3[] { new(-1.9f, -.2f, 180), new(2, -.2f, 180), new(-1.9f, 4.3f, 180) },
        ["handling"] = new Vector3[] { new(9.6f, -5.4f, 270), new(9.6f, 4.2f, 270), new(-9.6f, 4.2f, 90) },
        ["cleaner"] = new Vector3[] { new(-9.6f, -.2f, 90), new(9.6f, -.2f, 270), new(0, 8, 180) },
        ["care"] = new Vector3[] { new(-9.6f, -5, 90), new(-8.6f, -5, 90), new(-7.6f, -5, 90) },
        ["maintenance"] = new Vector3[] { new(9.6f, 8.2f, 180), new(-9.6f, 8.2f, 180), new(.9f, 8.6f, 180) },
        ["receiving"] = new Vector3[] { new(9.6f, -7.2f, 270), new(9.6f, -8.2f, 270), new(8.6f, -5, 180) },
    };
    static readonly string[] Roles = { "service", "care", "cleaner", "maintenance", "receiving", "electronics", "handling" };
    static readonly string[,] Names = { { "priya", "mateo", "eva" }, { "ben", "anika", "adam" }, { "hana", "alice", "idris" }, { "lucas", "jack", "elias" }, { "milan", "tessa", "louis" }, { "alex", "clara", "maya" }, { "theo", "tessa", "fatima" } };
    public static bool Staff(string role, int n, int floor, out Vector3 at, out float look, out BusinessPerson who)
    {
        at = default; look = 0; who = null;
        if (n > 2 || !(floor > 0 ? Upstairs : Ground).TryGetValue(role ?? "", out var places)) return false;
        at = new(places[n].x, floor > 0 ? .46f : .44f, places[n].y); look = places[n].z;
        who = BusinessCast.Named(Names[Array.IndexOf(Roles, role), n]); return true;
    }
}

public sealed partial class BusinessGameBridge
{
    void Shoppers(BusinessVisitor[] visitors, int tills, int floor, HashSet<string> live, Transform parent = null, Dictionary<string, GameObject> models = null, float? speed = null)
    {
        parent ??= interior.transform; models ??= people;
        var places = parent.GetComponent<BusinessShopPlaces>(); if (!places) places = parent.gameObject.AddComponent<BusinessShopPlaces>();
        places.Keep(floor, new(visitors.Select(v => "visitor-" + v.id)));
        bool opening = !models.Keys.Any(id => id.StartsWith("visitor-")); var waiting = new List<string>(); int arrivals = 0;
        var door = new Vector3(0, floor > 0 ? .46f : .44f, -8.7f);
        foreach (var v in visitors)
        {
            string id = "visitor-" + v.id; live.Add(id); bool leaving = v.state is "leaving" or "using", known = models.ContainsKey(id);
            var (at, look) = leaving ? (door, 180f) : v.basket ? places.Till(id, waiting, tills) : places.Shelf(id, Mathf.Abs(v.seed)); if (v.basket && !leaving) waiting.Add(id);
            // Whoever was here before the room came into view is already standing in place.
            var actor = Actor(id, opening ? at : door, false, look, Mathf.Abs(v.seed) % 9, v.cast, parent, models, speed);
            if (!known && !opening) actor.startDelay = arrivals++ * .8f;
            actor.activity = leaving ? null : v.basket ? "talk" : "reach"; actor.vanishAtEnd = leaving; actor.lookAtEnd = look;
            var from = actor.transform.localPosition;
            actor.Follow(v.state + ":" + at.x + ":" + at.z, known || !opening ? places.Route(from, at, leaving) : new[] { at, at }, false, false);
            if (models != people) continue;
            var click = actor.GetComponent<BusinessClickTarget>(); if (!click) { click = actor.gameObject.AddComponent<BusinessClickTarget>(); var collider = actor.gameObject.AddComponent<CapsuleCollider>(); collider.center = new(0, .85f, 0); collider.height = 1.7f; collider.radius = .3f; }
            click.type = "interact"; click.action = v.basket ? "serve" : "run"; click.unit = int.TryParse(v.id, out var number) ? number : -1;
        }
    }
    void ShopStaff(BusinessCrew[] crew, int floor, HashSet<string> live)
    {
        foreach (var member in crew) for (int n = 0; n < Mathf.Min(3, member.count); n++)
        {
            if (!BusinessShopPlaces.Staff(member.role, n, floor, out var at, out float look, out var who)) continue;
            string id = "crew-" + member.role + n; live.Add(id); var worker = Actor(id, at, false, look, 1 + n, who); worker.lookAtEnd = look; worker.working = member.role is "service"; worker.activity = member.role == "cleaner" ? "sweep" : member.role is "handling" or "receiving" ? "reach" : null;
        }
    }
}
