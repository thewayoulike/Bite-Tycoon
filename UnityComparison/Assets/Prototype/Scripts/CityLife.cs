using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;

// The clock of the city outside, and how people and vehicles come and go: never in front of the player's eyes.
// Traffic thins out behind the camera, neighbours walk home and go in through their front doors, and boats have somebody aboard.
public sealed partial class BusinessGameBridge
{
    // Everything outside follows the game's own speed: 0 while paused, 1, 2 or 5.
    public static float CitySpeed { get; private set; } = 1;
    float cityNow, cityStep, nightLevel;
    void RunCityClock()
    {
        float speed = Mathf.Clamp(frame?.citySpeed ?? 1, 0, 5);
        if (speed != CitySpeed) foreach (var smoke in factorySmoke) { var main = smoke.main; main.simulationSpeed = speed; }
        CitySpeed = speed; cityStep = Mathf.Min(Time.deltaTime, .1f) * speed; cityNow += cityStep;
        nightLevel = Mathf.MoveTowards(nightLevel, frame?.night == true ? 1 : 0, Time.unscaledDeltaTime / 1.6f * Mathf.Max(1, speed)); LookAround();
    }

    // ---- what the player can see
    readonly Plane[] sight = new Plane[6]; Vector3 eyeAt; bool jumped = true;
    void LookAround()
    {
        var eye = viewCamera.transform.position; jumped = (eye - eyeAt).magnitude > 90 * Mathf.Max(.001f, Time.unscaledDeltaTime); eyeAt = eye;
        GeometryUtility.CalculateFrustumPlanes(viewCamera, sight); if (jumped) nextCrowdCheck = 0;
    }
    bool InSight(Vector3 at, float room) { for (int n = 0; n < 4; n++) if (sight[n].GetDistanceToPoint(at) < -room) return false; return true; }
    // People may only appear or go while nobody could notice.
    bool Unnoticed(Vector3 at, float far) => jumped || !InSight(at, 4) || (at - eyeAt).sqrMagnitude > far * far;

    // How busy the city is, from 0 to 1, by the hour.
    static float ByHour(float hour, float[] hours, float[] share)
    {
        hour = Mathf.Repeat(hour, 24); for (int n = 1; n < hours.Length; n++) if (hour <= hours[n]) return Mathf.Lerp(share[n - 1], share[n], (hour - hours[n - 1]) / (hours[n] - hours[n - 1])); return share[^1];
    }
    static readonly float[] CarHours = { 0, 4, 6, 8, 10, 16, 17.5f, 20, 22, 24 }, CarShare = { .45f, .35f, .6f, 1, .85f, .9f, 1, .85f, .6f, .45f };
    static readonly float[] WalkHours = { 0, 5, 7, 9, 12, 18, 21, 24 }, WalkShare = { .4f, .35f, .7f, .9f, 1, 1, .8f, .4f };
    static readonly float[] HomeHours = { 0, 5, 7, 9, 16, 18, 22, 24 }, HomeShare = { .3f, .3f, .7f, .6f, .5f, 1, 1, .3f };
    public static float TrafficShare(float hour) => ByHour(hour, CarHours, CarShare);
    public static float PeopleShare(float hour) => ByHour(hour, WalkHours, WalkShare);

    sealed class Showing { public float level = -1, front = 2.4f, back = -2.4f; public Renderer[] parts; }
    readonly Dictionary<Transform, Showing> showing = new(); MaterialPropertyBlock fadeMark; static readonly int AwayId = Shader.PropertyToID("_Away");
    Showing ShowingOf(Transform car)
    {
        if (showing.TryGetValue(car, out var s)) return s; s = new Showing { parts = car.GetComponentsInChildren<Renderer>(true) }; float front = 0, back = 0;
        foreach (var filter in car.GetComponentsInChildren<MeshFilter>(true))
        {
            if (!filter.sharedMesh || filter.name.Contains("shadow")) continue; var b = filter.sharedMesh.bounds; var into = car.worldToLocalMatrix * filter.transform.localToWorldMatrix;
            for (int n = 0; n < 8; n++) { float z = into.MultiplyPoint3x4(b.center + Vector3.Scale(b.extents, new((n & 1) * 2 - 1, (n >> 1 & 1) * 2 - 1, (n >> 2) * 2 - 1))).z * car.lossyScale.z; front = Mathf.Max(front, z); back = Mathf.Min(back, z); }
        }
        if (front > .4f) { s.front = front; s.back = back; } showing[car] = s; return s;
    }
    // Out of the picture a vehicle comes or goes at once, far away it fades, and close by it simply stays.
    void ShowVehicle(Transform car, bool wanted, bool atOnce = false)
    {
        var s = ShowingOf(car); float goal = wanted ? 1 : 0, level = s.level;
        if (level < 0 || atOnce || jumped || !InSight(car.position, 6)) level = goal;
        else if ((car.position - eyeAt).sqrMagnitude > 150 * 150) level = Mathf.MoveTowards(level, goal, Time.unscaledDeltaTime / 1.2f);
        else if (level > 0) level = Mathf.MoveTowards(level, 1, Time.unscaledDeltaTime / 1.2f);
        if (level == s.level) return; s.level = level; if (car.gameObject.activeSelf != level > 0) car.gameObject.SetActive(level > 0);
        var mark = repeatMark; if (level is > 0 and < 1) { mark = fadeMark ??= new MaterialPropertyBlock(); mark.SetFloat(RepeatId, 1); mark.SetFloat(AwayId, 1 - level); }
        foreach (var r in s.parts) if (r) r.SetPropertyBlock(mark);
    }

    // ---- neighbours
    sealed class House { public Vector3 door, outward, kerb; public float size; public bool tried, open; }
    sealed class Resident { public Transform actor; public PrototypePerson pose; public House from, to; public readonly List<Vector3> way = new(); public readonly List<float> far = new(); public float gone, aside; }
    List<House> houses; readonly List<Resident> residents = new(); float nextTrip; int tripSeed = 11; Material doorway; Mesh doorMesh;
    void FindHouses()
    {
        houses = new(); var baked = sharedCity.GetComponent<CityOccupancy>(); if (!baked) return;
        foreach (var d in baked.doors) houses.Add(new House { door = d.at, outward = Quaternion.Euler(0, d.yaw, 0) * Vector3.forward, size = d.size });
    }
    // From the front steps straight out to the pavement, or nothing when something is in the way.
    bool Reach(House h)
    {
        if (h.tried) return h.open; h.tried = true; var right = new Vector3(h.outward.z, 0, -h.outward.x);
        for (float d = 2.2f; d < 15; d += .4f)
        {
            var p = h.door + h.outward * d; float y = walkSurface.Height(p, -9); if (y < -.5f) continue;
            if (Mathf.Abs(walkSurface.Height(p + right * 2.5f, -9) - y) > .06f || Mathf.Abs(walkSurface.Height(p - right * 2.5f, -9) - y) > .06f) continue;
            var middle = p + h.outward * .7f; float there = walkSurface.Height(middle, -9); if (Mathf.Abs(there - y) > .06f) return false;
            h.kerb = new(middle.x, there, middle.z); return h.open = Clear(h.door + h.outward * 2.1f, h.kerb);
        }
        return false;
    }
    bool Clear(Vector3 a, Vector3 b)
    {
        int steps = Mathf.CeilToInt(Vector3.Distance(a, b) / .4f); var middle = (a + b) / 2; float reach = Vector3.Distance(a, b) / 2 + 3; streetItems ??= sharedCity.GetComponentsInChildren<StreetItems>(true);
        foreach (var o in cityObstacles) if (WalkIntersects(o, a, b, .25f)) return false;
        foreach (var o in fencedLots) if (WalkIntersects(o, a, b, .25f)) return false;
        foreach (var t in trees) if (t.gameObject.activeSelf && Near(t.position, .65f)) return false;
        foreach (var items in streetItems) foreach (var tile in items.tiles)
        {
            var kind = items.kinds[tile.kind]; if (kind.name == "TreePit" || !tile.Shown || tile.bounds.SqrDistance(middle) > reach * reach) continue; var size = kind.parts[0].mesh.bounds; var all = tile.Matrices();
            for (int n = 0; n < all.Length; n++)
            {
                if (tile.kept != null && Array.IndexOf(tile.kept, n) < 0) continue; if (((Vector3)tile.places[n] - middle).sqrMagnitude > (reach + 2) * (reach + 2)) continue; var back = all[n].inverse;
                for (int i = 0; i <= steps; i++) { var p = back.MultiplyPoint3x4(Vector3.Lerp(a, b, i / (float)steps)); if (p.x > size.min.x - .28f && p.x < size.max.x + .28f && p.z > size.min.z - .28f && p.z < size.max.z + .28f) return false; }
            }
        }
        return true;
        bool Near(Vector3 p, float r) { float t = Mathf.Clamp01(Vector3.Dot(p - a, b - a) / Mathf.Max(.01f, (b - a).sqrMagnitude)); var q = Vector3.Lerp(a, b, t) - p; q.y = 0; return q.sqrMagnitude < r * r; }
    }
    StreetItems[] streetItems;
    bool Neighbours(House a, House b)
    {
        float far = Vector3.Distance(a.kerb, b.kerb); if (far < 5 || far > 34 || !Clear(a.kerb, b.kerb)) return false;
        for (float d = .5f; d < far; d += .5f) if (Mathf.Abs(walkSurface.Height(Vector3.Lerp(a.kerb, b.kerb, d / far), -9) - Mathf.Lerp(a.kerb.y, b.kerb.y, d / far)) > .12f) return false; return true;
    }
    void RunResidents()
    {
        if (!sharedCity || !walkSurface || !Application.isPlaying) return; if (houses == null) FindHouses(); bool here = !IsInteriorView() && distance < 150 && frame != null;
        if (here && CitySpeed > 0 && Time.unscaledTime >= nextTrip)
        {
            nextTrip = Time.unscaledTime + .35f / CitySpeed; int wanted = Mathf.RoundToInt((frame.fast ? 4 : 10) * ByHour(frame.hours, HomeHours, HomeShare));
            if (residents.Count(r => r.actor.gameObject.activeSelf) < wanted) StartTrip();
        }
        foreach (var r in residents)
        {
            if (!r.actor.gameObject.activeSelf) continue; int k = 1; while (k < r.far.Count - 1 && r.far[k] < r.gone) k++; var forward = r.way[k] - r.way[k - 1]; forward.y = 0; forward.Normalize();
            // Somebody coming the other way is passed on the right; somebody standing right in front is waited for.
            float room = r.pose.MakeWay(r.actor.position, forward, forward * 1.28f, cityStep, out bool blocked); bool pavement = r.gone > 7 && r.far[^1] - r.gone > 7; r.aside = Mathf.MoveTowards(r.aside, pavement ? room : 0, cityStep * .6f);
            if (!blocked) r.gone += cityStep * 1.28f; float whole = r.far[^1]; if (r.gone >= whole || HorizontalDistance(r.actor.position) > 170 && Unnoticed(r.actor.position, 150)) { r.actor.gameObject.SetActive(false); continue; }
            int n = 1; while (n < r.far.Count - 1 && r.far[n] < r.gone) n++; var before = r.actor.position; var to = Vector3.Lerp(r.way[n - 1], r.way[n], Mathf.InverseLerp(r.far[n - 1], r.far[n], r.gone));
            to += new Vector3(forward.z, 0, -forward.x) * r.aside; r.actor.position = to; var ahead = r.way[n] - r.way[n - 1]; ahead.y = 0; if (ahead.sqrMagnitude > .001f && cityStep > 0) r.actor.rotation = Quaternion.Slerp(r.actor.rotation, Quaternion.LookRotation(ahead), 1 - Mathf.Exp(-6 * cityStep));
        }
    }
    void StartTrip()
    {
        // A few tries each time; a street without a clear way simply has nobody going home.
        var near = houses.Where(h => HorizontalDistance(h.door) < 85 && (!h.tried || h.open)).ToArray(); if (near.Length < 2) return;
        for (int tries = 0; tries < 4; tries++)
        {
            var from = near[tripSeed++ * 7919 % near.Length]; if (!Reach(from) || Busy(from)) continue;
            foreach (var to in near.Where(h => h != from && (h.door - from.door).sqrMagnitude < 34 * 34 && Vector3.Dot(h.outward, from.outward) > .9f).OrderByDescending(h => (h.door - from.door).sqrMagnitude).Take(4))
            {
                if (Busy(to) || !Reach(to) || !Neighbours(from, to)) continue;
                var r = residents.FirstOrDefault(x => !x.actor.gameObject.activeSelf);
                if (r == null)
                {
                    int seed = 500 + residents.Count * 3; var actor = Group(sharedCity, "Neighbour"); WalkerBody(actor, seed); walkerSeeds[actor] = seed; var pose = actor.gameObject.AddComponent<PrototypePerson>(); pose.model = actor.GetChild(0); pose.phase = seed * .8f; pose.outdoors = pose.externallyWalking = true; r = new Resident { actor = actor, pose = pose }; residents.Add(r);
                }
                r.from = from; r.to = to; r.gone = r.aside = 0; r.way.Clear(); r.far.Clear(); var aside = Vector3.Cross(Vector3.up, (to.kerb - from.kerb).normalized) * .3f;
                void Door(House h, bool leaving)
                {
                    float step = h.door.y, ground = h.door.y - .35f * h.size; var points = new[] { h.door - h.outward * .7f, h.door + h.outward * 1.4f * h.size, h.door + h.outward * 2f * h.size }; points[0].y = points[1].y = step; points[2].y = ground;
                    var path = new List<Vector3>(points); float long_ = Vector3.Distance(points[2], h.kerb); for (float d = .6f; d < long_; d += .6f) { var p = Vector3.Lerp(points[2], h.kerb, d / long_); p.y = Mathf.Max(ground, walkSurface.Height(p, ground)); path.Add(p); } path.Add(h.kerb + aside);
                    if (!leaving) path.Reverse(); foreach (var p in path) { r.far.Add(r.way.Count == 0 ? 0 : r.far[^1] + Vector3.Distance(r.way[^1], p)); r.way.Add(p); }
                }
                Door(from, true); Door(to, false); r.actor.SetPositionAndRotation(r.way[0], Quaternion.LookRotation(from.outward)); r.actor.gameObject.SetActive(true); return;
            }
        }
        bool Busy(House h) => residents.Any(r => r.actor.gameObject.activeSelf && (r.from == h && r.gone < 6 || r.to == h));
    }
    // The front door stands open for as long as somebody goes through; after dark the light of the hall falls on the steps.
    void DrawDoors()
    {
        if (residents.Count == 0) return;
        if (!doorway) { doorway = new Material(metal) { name = "Open front door" }; doorway.color = new(.06f, .045f, .035f); doorway.EnableKeyword("_EMISSION"); var cube = GameObject.CreatePrimitive(PrimitiveType.Cube); doorMesh = cube.GetComponent<MeshFilter>().sharedMesh; Destroy(cube); }
        doorway.SetColor("_EmissionColor", Color.Lerp(new(.05f, .038f, .028f), new(1.25f, .82f, .42f), nightLevel));
        foreach (var r in residents)
        {
            if (!r.actor.gameObject.activeSelf) continue; Open(r.from, 1 - Mathf.InverseLerp(1.9f, 3.1f, r.gone)); Open(r.to, Mathf.InverseLerp(3.6f, 2.3f, r.far[^1] - r.gone));
            void Open(House h, float open)
            {
                if (open <= .01f || (h.door - eyeAt).sqrMagnitude > 130 * 130) return; var turn = Quaternion.LookRotation(h.outward); var side = turn * Vector3.right * h.size; float wide = Mathf.SmoothStep(0, 1, open);
                Graphics.RenderMesh(new RenderParams(doorway) { camera = viewCamera, shadowCastingMode = ShadowCastingMode.Off }, doorMesh, 0, Matrix4x4.TRS(h.door + h.outward * .235f * h.size + Vector3.up * 1.05f * h.size + side * (.5f - wide * .5f), turn, new Vector3(wide, 2.08f, .02f) * h.size));
                if (nightLevel > .02f && poolLight) Graphics.RenderMesh(new RenderParams(poolLight) { camera = viewCamera, shadowCastingMode = ShadowCastingMode.Off }, discMesh, 0, Matrix4x4.TRS(h.door + h.outward * 2.2f * h.size + Vector3.up * (.05f - .35f * h.size), turn, new Vector3(1.5f, 1, 2.2f) * wide));
            }
        }
    }

    // ---- boats
    // Alongside their jetties (x 8, 25, 42, 59 and 76 in tools/build-beach.py), clear of the piles. x, z and heading.
    public static readonly Vector3[] Berths = { new(10.75f, 341, 0), new(20.9f, 350, 0), new(27.75f, 342, 180), new(46.1f, 351, 180), new(54.9f, 350, 0), new(62.4f, 343, 0), new(-13, 410, 0), new(83, 426, 0), new(-122, 431, 0), new(71.45f, 354, 0), new(4.05f, 350, 0) };
    readonly List<(Transform actor, int boat)> crew = new();
    void AddCrew()
    {
        void Aboard(int boat, float x, float y, float z, bool seated, Vector3 wheel = default, string activity = null, float yaw = 0)
        {
            int seed = 700 + crew.Count * 5; var actor = Group(boats[boat], "Boat crew"); actor.localPosition = new(x, y, z); actor.localRotation = Quaternion.identity; WalkerBody(actor, seed); walkerSeeds[actor] = seed; actor.localRotation = Quaternion.Euler(0, yaw, 0);
            var pose = actor.gameObject.AddComponent<PrototypePerson>(); pose.model = actor.GetChild(0); pose.phase = seed * .8f; pose.seated = seated; pose.grip = wheel; pose.activity = activity; pose.outdoors = true; crew.Add((actor, boat));
        }
        foreach (int boat in new[] { 5, 6, 7 }) Aboard(boat, .5f, .2f, -.24f, true, new(0, .74f, .66f)); // At the wheel of a motor boat.
        Aboard(7, -.5f, .2f, -.3f, true, default, "talk"); Aboard(6, -.5f, .2f, -.3f, true);
        foreach (int boat in new[] { 8, 10 }) Aboard(boat, 0, .4f, -4.56f, false, new(0, .88f, .36f)); Aboard(8, .92f, .42f, -3.0f, true, default, "talk", -90);
        Aboard(9, .5f, 3.14f, -.34f, true, new(0, .74f, .66f)); Aboard(9, -.6f, .86f, -6.3f, true, default, "talk", 0);
        foreach (int boat in new[] { 1, 3, 4 }) Aboard(boat, boat == 3 ? -.2f : .15f, .4f, -2.55f, false, default, boat == 4 ? "talk" : null, boat * 70);
        foreach (int boat in new[] { 0, 2 }) Aboard(boat, 0, -.12f, -.2f, true, default, boat == 0 ? "talk" : null, 180);
        // Clerks behind the airport's check-in desks (check_in in tools/build-transport.py), facing the travellers.
        for (int n = 0; n < 6; n++) for (int i = 0; i < 3; i++)
        {
            if ((n + i) % 3 == 2) continue; int seed = 900 + crew.Count * 5; var actor = Group(sharedCity, "Airport staff"); actor.SetPositionAndRotation(new(489.82f - (i - 1) * 2, .96f, -82 + n * 8 + .72f), Quaternion.identity); WalkerBody(actor, seed); walkerSeeds[actor] = seed; actor.rotation = Quaternion.Euler(0, 180, 0);
            var pose = actor.gameObject.AddComponent<PrototypePerson>(); pose.model = actor.GetChild(0); pose.phase = seed * .8f; pose.activity = n % 2 == 0 ? "talk" : null; pose.outdoors = true; crew.Add((actor, -1));
        }
    }
    void ShowCrew() { foreach (var (actor, boat) in crew) { bool near = (actor.position - eyeAt).sqrMagnitude < (boat < 0 ? 95 * 95 : 260 * 260) && !IsInteriorView(); if (actor.gameObject.activeSelf != near) actor.gameObject.SetActive(near); } }

    // ---- lanterns on the beach after dark
    Matrix4x4[] lanternPools = Array.Empty<Matrix4x4>(), lanternHalos = Array.Empty<Matrix4x4>(); Material lanternGlass;
    void AddLanterns()
    {
        lanternGlass = new Material(metal) { name = "Lantern glass" }; lanternGlass.color = new(.86f, .8f, .66f); lanternGlass.EnableKeyword("_EMISSION"); var pools = new List<Matrix4x4>(); var halos = new List<Matrix4x4>(); var stand = ColorMat("2B3230");
        foreach (var g in beachGoers.Where(g => g.role is "lie" or "sit" && g.home.z < 330).Select(g => g.home).OrderBy(h => h.x))
        {
            if (halos.Count >= 14) break; var at = g + new Vector3(1.15f, 0, .3f); at.y = walkSurface.Height(at, -9); if (at.y < -5 || at.y > 1.4f || halos.Any(m => ((Vector3)m.GetColumn(3) - at).sqrMagnitude < 30) || cityObstacles.Any(o => FootprintContains(o, at, .3f))) continue;
            var body = Group(sharedCity, "Beach lantern"); body.position = at; Box(body, "Lantern foot", new(0, .02f, 0), new(.2f, .04f, .2f), stand); Box(body, "Lantern cap", new(0, .33f, 0), new(.22f, .04f, .22f), stand); Box(body, "Lantern glass", new(0, .175f, 0), new(.14f, .27f, .14f), lanternGlass);
            float H(float x, float z) => walkSurface.Height(at + new Vector3(x, 0, z), at.y); var up = new Vector3(H(-1, 0) - H(1, 0), 2, H(0, -1) - H(0, 1)).normalized;
            pools.Add(Matrix4x4.TRS(at + up * .09f, Quaternion.FromToRotation(Vector3.up, up), new(2.6f, 1, 2.6f))); halos.Add(Matrix4x4.TRS(at + Vector3.up * .19f, Quaternion.identity, Vector3.one * .5f));
        }
        lanternPools = pools.ToArray(); lanternHalos = halos.ToArray();
    }
}
