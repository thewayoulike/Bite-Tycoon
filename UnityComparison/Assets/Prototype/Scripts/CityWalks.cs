using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

[Serializable] public class WalkStreet { public float[] line; public float wide; public bool vertical, homes, town; public int from, to; }
[Serializable] public class WalkPlan { public int junctions; public WalkStreet[] streets; }

// People on foot go somewhere: along the pavements, round corners and over the crossings, in the direction they have in mind.
// On the promenade, the beach, the lawns and in the terminal they stroll from one spot to another.
public sealed partial class BusinessGameBridge
{
    enum Leg { Along, Corner, Cross }
    sealed class Walker { public PrototypePerson pose; public int at, before; public Leg leg, last; public Vector3 aim; public bool placed; public float waiting; public readonly Queue<Vector3> bends = new(); }
    readonly Dictionary<Transform, Walker> streetWalkers = new(); readonly System.Random strolls = new(4242);
    float Chance(float from, float to) => from + (float)strolls.NextDouble() * (to - from);

    // ---- the pavements. A place to stand is one end of one side of a street: street * 4 + end * 2 + side.
    WalkStreet[] streets; List<(int to, Leg leg)>[] ways; byte[] sideState; float[] sideOff; readonly Dictionary<int, bool> wayOpen = new();
    static float EndOf(WalkStreet s) => s.town ? 7.4f : s.wide > 6 ? 7.9f : 7.3f;
    Vector3 PavementAt(int street, int side, float d)
    {
        var s = streets[street]; float t = Mathf.Clamp((d + 12.5f) / 6.25f, 0, 3.999f); int i = (int)t; t -= i; float x0 = s.line[i * 2], z0 = s.line[i * 2 + 1], x1 = s.line[i * 2 + 2], z1 = s.line[i * 2 + 3], dx = x1 - x0, dz = z1 - z0, long_ = Mathf.Sqrt(dx * dx + dz * dz), off = sideOff[street * 2 + side] * (side == 0 ? -1 : 1);
        dx /= long_; dz /= long_; return new(x0 + (x1 - x0) * t + (s.vertical ? dz : -dz) * off, 0, z0 + (z1 - z0) * t + (s.vertical ? -dx : dx) * off);
    }
    Vector3 PlaceOf(int node) => PavementAt(node / 4, node & 1, (node & 2) == 0 ? -EndOf(streets[node / 4]) : EndOf(streets[node / 4]));
    void LoadWalkways()
    {
        streets = JsonUtility.FromJson<WalkPlan>(Resources.Load<TextAsset>("Walkways").text).streets; ways = new List<(int, Leg)>[streets.Length * 4]; for (int n = 0; n < ways.Length; n++) ways[n] = new();
        void Join(int a, int b, Leg leg) { ways[a].Add((b, leg)); ways[b].Add((a, leg)); }
        var corners = new Dictionary<(int, int), List<int>>(); var arms = new HashSet<(int, int)>();
        for (int n = 0; n < streets.Length; n++)
        {
            var s = streets[n]; Join(n * 4, n * 4 + 2, Leg.Along); Join(n * 4 + 1, n * 4 + 3, Leg.Along); Join(n * 4, n * 4 + 1, Leg.Cross); Join(n * 4 + 2, n * 4 + 3, Leg.Cross);
            for (int end = 0; end < 2; end++) for (int side = 0; side < 2; side++)
            {
                // Which of the four corners of the junction this is, seen from its middle.
                int junction = end == 0 ? s.from : s.to, away = end == 0 ? 1 : 0, x = s.vertical ? side : away, z = s.vertical ? away : side; arms.Add((junction, s.vertical ? away : 2 + away));
                if (!corners.TryGetValue((junction, x + z * 2), out var list)) corners[(junction, x + z * 2)] = list = new(); foreach (int other in list) Join(other, n * 4 + end * 2 + side, Leg.Corner); list.Add(n * 4 + end * 2 + side);
            }
        }
        // Where no street leaves the junction, the pavement simply goes on.
        foreach (int junction in corners.Keys.Select(k => k.Item1).Distinct().ToArray()) for (int arm = 0; arm < 4; arm++)
        {
            if (arms.Contains((junction, arm))) continue; int half = arm & 1, a = arm < 2 ? half * 2 : half, b = arm < 2 ? 1 + half * 2 : half + 2;
            if (corners.TryGetValue((junction, a), out var one) && corners.TryGetValue((junction, b), out var two)) foreach (int p in one) foreach (int q in two) Join(p, q, Leg.Corner);
        }
        sideOff = new float[streets.Length * 2]; ForgetWalkways();
    }
    void ForgetWalkways() { sideState = new byte[streets.Length * 2]; wayOpen.Clear(); for (int n = 0; n < sideOff.Length; n++) sideOff[n] = streets[n / 2].homes ? 3.45f : 3.8f; }
    bool Paved(Vector3 a, Vector3 b)
    {
        int steps = Mathf.CeilToInt(Vector3.Distance(a, b) / .9f); float before = -9;
        for (int i = 0; i <= steps; i++) { float y = walkSurface.Height(Vector3.Lerp(a, b, i / (float)steps), -9); if (y < .06f || i > 0 && Mathf.Abs(y - before) > .17f) return false; before = y; }
        return true;
    }
    // Trees, lamps, benches and new buildings can stand on a pavement. Then people keep a little further in, or do not walk there at all.
    bool SideOpen(int street, int side)
    {
        int key = street * 2 + side; if (sideState[key] != 0) return sideState[key] == 1; var s = streets[street]; float end = EndOf(s), first = sideOff[key]; bool straight = Mathf.Abs(s.line[4] - (s.line[0] + s.line[8]) / 2) + Mathf.Abs(s.line[5] - (s.line[1] + s.line[9]) / 2) < .05f;
        foreach (float further in s.homes ? new[] { 0, .25f, -.3f } : new[] { 0, .45f, .9f, -.3f })
        {
            sideOff[key] = first + further; bool good = true; int parts = straight ? 1 : 4;
            for (int i = 0; i < parts && good; i++) { Vector3 a = PavementAt(street, side, Mathf.Lerp(-end, end, i / (float)parts)), b = PavementAt(street, side, Mathf.Lerp(-end, end, (i + 1f) / parts)); good = Paved(a, b) && Clear(a, b); }
            if (good) { sideState[key] = 1; return true; }
        }
        sideOff[key] = first; sideState[key] = 2; return false;
    }
    bool WayOpen(int from, int to, Leg leg)
    {
        if (leg == Leg.Along) return SideOpen(from / 4, from & 1); SideOpen(from / 4, from & 1); SideOpen(to / 4, to & 1);
        int key = Mathf.Min(from, to) * 8192 + Mathf.Max(from, to); if (wayOpen.TryGetValue(key, out bool open)) return open; Vector3 a = PlaceOf(from), b = PlaceOf(to);
        return wayOpen[key] = walkSurface.Height(a, -9) > .06f && walkSurface.Height(b, -9) > .06f && (leg == Leg.Cross || Paved(a, b)) && Clear(a, b);
    }

    // ---- choosing the way
    float Worth(Walker w, int to) { var way = PlaceOf(to) - PlaceOf(w.at); return Mathf.Exp(2.3f * Vector3.Dot(way.normalized, w.aim)); }
    void Onward(Walker w)
    {
        if (w.bends.Count > 0) { w.pose.Go(w.bends.Dequeue()); return; }
        w.last = w.leg; if (w.last == Leg.Along && Chance(0, 1) < .16f) w.aim = Quaternion.Euler(0, Chance(-100, 100), 0) * w.aim;
        float total = 0; (int to, Leg leg) pick = (-1, Leg.Along);
        foreach (var (to, leg) in ways[w.at])
        {
            if (to == w.before || leg == Leg.Corner && w.last == Leg.Corner || leg == Leg.Cross && w.last == Leg.Cross || !WayOpen(w.at, to, leg)) continue; float worth;
            if (leg == Leg.Corner)
            {
                // A few steps round the corner are worth what they lead to.
                worth = 0; foreach (var (next, then) in ways[to]) if (then != Leg.Corner && next != w.at && WayOpen(to, next, then)) worth = Mathf.Max(worth, Mathf.Exp(2.3f * Vector3.Dot((PlaceOf(next) - PlaceOf(to)).normalized, w.aim)) * (then == Leg.Cross ? .8f : 1)); if (worth == 0) continue;
            }
            else worth = Worth(w, to) * (leg == Leg.Cross ? .8f : 1);
            total += worth; if (Chance(0, total) < worth) pick = (to, leg);
        }
        // The end of the pavement: stand a moment, then go another way.
        if (pick.to < 0) { w.aim = -w.aim; pick = (w.before, w.leg); w.pose.Wait(Chance(1, 3)); if (pick.to < 0 || ways[w.at].All(x => x.to != pick.to)) { w.placed = false; return; } }
        Take(w, pick.to, pick.leg);
        if (pick.leg == Leg.Along && Chance(0, 1) < .10f) w.pose.Wait(Chance(2, 7));
    }
    void Take(Walker w, int to, Leg leg)
    {
        int from = w.at; w.before = from; w.at = to; w.leg = leg; w.waiting = 0; w.pose.hold = null;
        if (leg == Leg.Along) { float a = (from & 2) == 0 ? -1 : 1, end = EndOf(streets[to / 4]); foreach (float t in new[] { .5f, 0, -.5f }) w.bends.Enqueue(PavementAt(to / 4, to & 1, a * end * t)); w.bends.Enqueue(PlaceOf(to)); w.pose.Go(w.bends.Dequeue()); }
        else { w.pose.Go(PlaceOf(to)); if (leg == Leg.Cross) w.pose.hold = () => !MayCross(w, to / 4, (to & 2) != 0); }
    }
    // Over the road with the lights where there are any; elsewhere when nothing is coming.
    bool MayCross(Walker w, int street, bool far)
    {
        w.waiting += cityStep; var s = streets[street]; float d = far ? EndOf(s) : -EndOf(s); Vector3 middle = (PavementAt(street, 0, d) + PavementAt(street, 1, d)) / 2, junction = far ? new(s.line[8], 0, s.line[9]) : new(s.line[0], 0, s.line[1]);
        foreach (var signal in junctionSignals) if ((signal.center - junction).sqrMagnitude < 4) { float t = Mathf.Repeat(cityNow, 28); if (s.vertical ? t > 8.5f && t < 26.3f : t < 12.3f || t > 22.5f) return false; break; }
        for (int n = 0; n < cars.Count; n++)
        {
            if (flow.away[n]) continue; var gap = middle - flow.at[n]; if (Mathf.Abs(gap.x) > 16 || Mathf.Abs(gap.z) > 16) continue; var way = flow.heading[n]; float ahead = gap.x * way.x + gap.z * way.z, side = Mathf.Abs(gap.x * way.z - gap.z * way.x); if (side > s.wide / 2 + .4f) continue;
            if (Mathf.Abs(ahead) < halfLengths[n] + .7f || ahead > 0 && !flow.waiting[n] && ahead < halfLengths[n] + (w.waiting > 7 ? 3.5f : 8)) return false;
        }
        return true;
    }

    // ---- people turn up on streets near the player, never in front of their eyes
    List<int> nearSides = new(); float arrived;
    void PlaceWalkers()
    {
        if (streets == null || frame == null || flow == null) return; if (jumped) arrived = Time.unscaledTime; bool fresh = Time.unscaledTime - arrived < 1.2f; float reach = distance > 250 ? 215 : 112; int tries = fresh ? 26 : 5; bool counted = false;
        foreach (var (actor, w) in streetWalkers)
        {
            bool shown = actor.gameObject.activeSelf; if (w.placed && (shown || HorizontalDistance(actor.position) < reach)) continue; if (shown && !Unnoticed(actor.position, 140)) continue;
            if (!counted) { counted = true; nearSides.Clear(); for (int n = 0; n < sideState.Length; n++) { if (sideState[n] == 2) continue; var line = streets[n / 2].line; float x = line[4] - target.x, z = line[5] - target.z; if (x * x + z * z < reach * reach * .9f) { nearSides.Add(n); if (!streets[n / 2].homes) { nearSides.Add(n); nearSides.Add(n); } if (x * x + z * z < 48 * 48) for (int k = 0; k < 7; k++) nearSides.Add(n); } } }
            if (nearSides.Count == 0) return;
            while (tries-- > 0)
            {
                int key = nearSides[strolls.Next(nearSides.Count)], street = key / 2, side = key & 1; if (!SideOpen(street, side)) continue; float end = EndOf(streets[street]), d = Chance(-end * .9f, end * .9f); var at = PavementAt(street, side, d);
                if (!fresh && !Unnoticed(at, 120) || streetWalkers.Any(o => o.Key != actor && o.Value.placed && (o.Key.position - at).sqrMagnitude < 5)) continue;
                bool on = strolls.Next(2) == 0; w.at = street * 4 + (on ? 2 : 0) + side; w.before = street * 4 + (on ? 0 : 2) + side; w.leg = Leg.Along; w.bends.Clear(); w.pose.hold = null; at.y = walkSurface.Height(at, .2f);
                var way = (PlaceOf(w.at) - at).normalized; w.aim = Quaternion.Euler(0, Chance(-35, 35), 0) * way; actor.SetPositionAndRotation(at, Quaternion.LookRotation(new(way.x, 0, way.z)));
                foreach (float t in on ? new[] { -.5f, 0, .5f } : new[] { .5f, 0, -.5f }) if (on ? t * end > d + 1 : t * end < d - 1) w.bends.Enqueue(PavementAt(street, side, t * end)); w.bends.Enqueue(PlaceOf(w.at)); w.pose.Go(w.bends.Dequeue()); w.placed = true; obstructedWalkers.Remove(actor); break;
            }
            if (tries <= 0) return;
        }
    }
    void StreetWalker(int seed)
    {
        AmbientPerson(new(0, .2f, -400), new(0, .2f, -390), seed, false); var actor = ambientPeople[^1]; var w = new Walker { pose = actor.GetComponent<PrototypePerson>() }; w.pose.next = () => Onward(w); streetWalkers[actor] = w; actor.gameObject.SetActive(false); obstructedWalkers.Add(actor);
    }
    int followBike = -1;
    void FollowBike() { if (followBike < 0) return; var all = bikes.Values.Where(b => !b.root.name.StartsWith("Parked")).ToArray(); if (followBike < all.Length) target = all[followBike].root.position + Vector3.up; }
    // For the checks: where everybody is, and how many pavements can be used.
    public void WalkReport(string value)
    {
        if (value.Length > 0) { var part = value.Split(' '); if (part[0][0] == 't') { followBike = -1; if (part[0].Contains(',')) { var at = part[0][1..].Split(','); target = new Vector3(float.Parse(at[0]), float.Parse(at[1]) + float.Parse(part[4]), float.Parse(at[2])); } else target = trees[int.Parse(part[0][1..])].position + Vector3.up * float.Parse(part[4]); } else followBike = int.Parse(part[0]); distance = float.Parse(part[1]); yaw = float.Parse(part[2]); pitch = float.Parse(part[3]); return; }
        string P(Vector3 v) => $"{v.x:0.0},{v.z:0.0}"; var on = streetWalkers.Where(w => w.Key.gameObject.activeSelf).ToArray();
        Debug.LogWarning($"WALKS {on.Length} shown of {streetWalkers.Count}, {streetWalkers.Values.Count(w => w.placed)} placed, pavements open {sideState.Count(s => s == 1)} shut {sideState.Count(s => s == 2)}, bikes {bikes.Values.Count(b => b.root.gameObject.activeSelf)} | " + string.Join(" ", on.Select(w => $"{w.Value.pose.phase / .8f:0}:{P(w.Key.position)}:{w.Value.leg}{(w.Value.pose.hold != null ? "-hold" : "")}")) + " | " + string.Join(" ", bikes.Values.Where(b => b.root.gameObject.activeSelf).Take(12).Select(b => $"{(b.pedals ? "b" : "m")}{P(b.root.position)}")));
    }
    // After building work: whoever would now walk into a wall starts again somewhere else.
    bool WalkBlocked(Transform actor)
    {
        if (!streetWalkers.TryGetValue(actor, out var w)) return false; if (w.placed && cityObstacles.Any(o => WalkIntersects(o, w.pose.routeA, w.pose.routeB, .1f))) { w.placed = false; actor.gameObject.SetActive(false); }
        if (!w.placed) obstructedWalkers.Add(actor); return true;
    }
    // Drivers wait for whoever is on the road.
    void PeopleOnRoads()
    {
        flow.people.Clear(); foreach (var (actor, w) in streetWalkers) if (w.leg == Leg.Cross && w.pose.hold == null && actor.gameObject.activeSelf) flow.people.Add(actor.position);
    }

    // ---- strolling: a strip with room to either side, and a new spot on it every time
    void Stroll(Transform actor, Func<float, Vector3> strip, float lo, float hi, float wide, bool paved)
    {
        var pose = actor.GetComponent<PrototypePerson>(); float now = Mathf.Clamp(Chance(lo, hi), lo, hi);
        pose.next = () =>
        {
            var here = actor.position; if (Chance(0, 1) < .4f) pose.Wait(Chance(1.5f, 7));
            for (int tries = 0; tries < 6; tries++)
            {
                float t = Mathf.Clamp(now + Chance(5, 24) * (strolls.Next(2) == 0 ? -1 : 1), lo, hi); if (Mathf.Abs(t - now) < 3) continue; Vector3 a = strip(t), ahead = strip(t + .1f) - a; var to = a + new Vector3(ahead.z, 0, -ahead.x).normalized * Chance(-wide, wide); to.y = here.y;
                if (paved && !(Paved(here, to) && Clear(here, to))) continue; now = t; pose.Go(to); return;
            }
            pose.Go(pose.routeA); // Nothing free: back to where this one came from.
        };
    }
    void StrollAmong(Transform actor, Vector3[] spots, bool[,] clear)
    {
        var pose = actor.GetComponent<PrototypePerson>(); int at = 1, before = 0;
        pose.next = () =>
        {
            if (Chance(0, 1) < .5f) pose.Wait(Chance(2, 9)); int pick = before, found = 0; for (int n = 0; n < spots.Length; n++) if (n != at && n != before && clear[at, n] && strolls.Next(++found) == 0) pick = n;
            before = at; at = pick; pose.Go(spots[at]);
        };
    }
}
