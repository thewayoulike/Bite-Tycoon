using System.Collections.Generic;
using System.Linq;
using UnityEngine;

// Bicycles, scooters and motorbikes in the traffic, with somebody in the saddle.
public sealed partial class BusinessGameBridge
{
    public GameObject[] bikePrefabs; public GameObject bikeWheel, bikeCrank; public GameObject[] roadHelmets, cycleHelmets;
    public const int BikesOnRoad = 56;
    sealed class Bike { public Transform root, front, back, crank, person; public PrototypePerson rider; public Riding seat; public bool pedals; public float roll, bank, stand; public Vector3 was, facing; public int seed; }
    readonly Dictionary<Transform, Bike> bikes = new();
    // Saddle, grips, feet and how far the rider leans, measured on the models in tools/props_kit.py.
    static Riding SeatOf(string model) => model.Split('-')[0] switch
    {
        "Bicycle" => new Riding { hips = new(0, .985f, -.235f), hands = new(.29f, 1.03f, .24f), feet = new(.125f, .28f, -.07f), crank = .17f, lean = 17 },
        "Racer" => new Riding { hips = new(0, .985f, -.235f), hands = new(.215f, .91f, .50f), feet = new(.125f, .28f, -.07f), crank = .17f, lean = 47 },
        "Sportbike" => new Riding { hips = new(0, .92f, -.30f), hands = new(.30f, .97f, .40f), feet = new(.2f, .37f, -.22f), lean = 40 },
        "Scooter" => new Riding { hips = new(0, .88f, -.24f), hands = new(.30f, 1.06f, .335f), feet = new(.11f, .30f, .12f), lean = 14 },
        _ => new Riding { hips = new(0, .91f, -.25f), hands = new(.33f, 1.09f, .385f), feet = new(.2f, .37f, -.20f), lean = 20 },
    };
    Transform BikeCopy(GameObject prefab, out Bike bike)
    {
        var root = Instantiate(prefab, sharedCity).transform; string model = prefab.name.Split('-')[0]; bike = new Bike { root = root, seat = SeatOf(model), pedals = model is "Bicycle" or "Racer" };
        if (bike.pedals) { Transform Part(GameObject p, float y, float z) { var t = Instantiate(p, root).transform; t.localPosition = new(0, y, z); return t; } bike.front = Part(bikeWheel, .345f, .53f); bike.back = Part(bikeWheel, .345f, -.50f); bike.crank = Part(bikeCrank, .28f, -.07f); }
        return root;
    }
    void AddBikes()
    {
        if (bikePrefabs == null || bikePrefabs.Length == 0) return;
        for (int n = 0; n < BikesOnRoad; n++) { var root = BikeCopy(bikePrefabs[n % bikePrefabs.Length], out var bike); root.name = (bike.pedals ? "Road traffic bicycle " : "Road traffic motorbike ") + n; bike.seed = 1100 + n * 5; bikes[root] = bike; cars.Add(root); }
    }
    static bool Slim(Transform car) => car.name.StartsWith("Road traffic bicycle") || car.name.StartsWith("Road traffic motorbike");
    // Left standing on its side stand.
    Transform ParkedBike(int n, Vector3 at, float yaw)
    {
        var root = BikeCopy(bikePrefabs[n % bikePrefabs.Length], out _); root.name = "Parked bike"; root.localPosition = at; root.localRotation = Quaternion.Euler(0, yaw, 7); return root;
    }
    void RideBike(int n, bool waiting)
    {
        var car = cars[n]; if (!bikes.TryGetValue(car, out var b)) return; if (!car.gameObject.activeSelf) { b.facing = default; return; }
        var way = flow.heading[n]; car.localPosition += new Vector3(way.z, 0, -way.x) * (b.pedals ? .28f : .1f); var step = car.localPosition - b.was; step.y = 0; b.was = car.localPosition; float gone = step.magnitude; if (gone > 3) gone = 0;
        float turn = b.facing == default || cityStep <= 0 ? 0 : Vector3.SignedAngle(b.facing, way, Vector3.up) / cityStep; b.facing = way; float ease = 1 - Mathf.Exp(-4 * cityStep);
        // Into the bend; and with a foot on the ground while waiting.
        b.bank = Mathf.Lerp(b.bank, Mathf.Clamp(-turn * .2f, -15, 15), ease); b.stand = Mathf.MoveTowards(b.stand, waiting ? 1 : 0, cityStep * 2.4f); float wobble = b.pedals ? Mathf.Sin(b.roll * 1.6f + n) * 1.1f * (1 - b.stand) : 0;
        car.localRotation *= Quaternion.Euler(0, 0, b.bank * (1 - b.stand) + wobble + b.stand * (b.pedals ? 7 : 4));
        b.roll += gone; if (b.pedals) { float angle = b.roll / .345f * Mathf.Rad2Deg; b.front.localRotation = b.back.localRotation = Quaternion.Euler(angle, 0, 0); b.crank.localRotation = Quaternion.Euler(angle * .42f, 0, 0); }
        if (!b.rider)
        {
            ShowingOf(car); b.person = Group(car, "Rider"); var model = WalkerBody(b.person, b.seed); walkerSeeds[b.person] = b.seed; b.rider = b.person.gameObject.AddComponent<PrototypePerson>(); b.rider.model = model; b.rider.phase = b.seed * .8f; b.rider.outdoors = true; b.rider.ride = b.seat;
            var hats = b.pedals ? cycleHelmets : roadHelmets; b.rider.helmet = Instantiate(hats[n % hats.Length], b.person).transform;
        }
        b.rider.pedal = b.roll / .345f * .42f; b.rider.footDown = b.stand;
    }
    // Somebody on a bicycle can be recognised; a full helmet hides who it is.
    IEnumerable<Transform> Cyclists => bikes.Values.Where(b => b.pedals && b.person && b.root.gameObject.activeSelf).Select(b => b.person);
}

public sealed class Riding { public Vector3 hips, hands, feet; public float crank, lean; }

public sealed partial class PrototypePerson
{
    // In the saddle: where hips, hands and feet belong, seen from the rider. Pedal is the turn of the cranks, in radians.
    public Riding ride; public Transform helmet; public float pedal, footDown; Transform bareHead;
    void Ride()
    {
        var body = transform.rotation; if (fingersOf != model) leanMore = 0; float lean = ride.lean, reachMore = leanMore, sway = ride.crank > 0 ? Mathf.Sin(pedal) * 2 * (1 - footDown) : 0; model.localRotation = Quaternion.identity; model.localPosition = new(0, modelY, 0);
        Quaternion hips, chest, head; FindFingers();
        // Where a closed hand sits on the grip: the wrist a little behind and above the bar.
        Vector3 Along(float out_) => new Vector3(-out_ * .12f, -.42f, 1).normalized;
        Vector3 Wrist(float out_) => transform.TransformPoint(new Vector3(out_ * ride.hands.x, ride.hands.y + .03f, ride.hands.z) - Along(out_) * .085f);
        // Long arms sit up, short arms lean further: everybody bends until both hands reach.
        while (true)
        {
            lean = ride.lean + reachMore; hips = Quaternion.Euler(lean * .6f, 0, sway); chest = Quaternion.Euler(lean, 0, -sway * .6f); head = Quaternion.Euler(lean * .18f, 0, 0); Sit();
            float worst = 0; for (int side = 0; side < 2; side++) worst = Mathf.Max(worst, Vector3.Distance(upper[side].bone.position, Wrist(side == 0 ? -1 : 1)) / (Vector3.Distance(upper[side].bone.position, lower[side].bone.position) + Vector3.Distance(lower[side].bone.position, hand[side].position)));
            if (worst < .95f || reachMore >= 40) break; reachMore += 4;
        }
        leanMore = reachMore;
        void Sit()
        {
        void Twist(int n, Quaternion turn) => trunk[n].bone.rotation = body * turn * trunk[n].rest;
        Twist(0, hips); Twist(1, Quaternion.Slerp(hips, chest, .33f)); Twist(2, Quaternion.Slerp(hips, chest, .67f)); Twist(3, chest); Twist(4, Quaternion.Slerp(chest, head, .5f)); Twist(5, head);
        model.position += transform.TransformPoint(ride.hips) - trunk[0].bone.position;
        }
        float road = transform.position.y;
        for (int side = 0; side < 2; side++)
        {
            float out_ = side == 0 ? -1 : 1, angle = pedal + (1 - side) * Mathf.PI; void Hang(Limb limb, Vector3 way) => limb.bone.rotation = body * Quaternion.FromToRotation(limb.along, way.normalized) * limb.rest;
            Hang(thigh[side], new(out_ * .1f, -.5f, .9f)); Hang(calf[side], new(0, -1, -.1f)); Hang(upper[side], new(out_ * .2f, -.7f, .7f)); Hang(lower[side], new(0, -.3f, 1));
            var at = new Vector3(out_ * ride.feet.x, ride.feet.y + soleOffset + .015f, ride.feet.z - .09f); float tip = 0;
            if (ride.crank > 0) { at += new Vector3(0, Mathf.Cos(angle), Mathf.Sin(angle)) * ride.crank; tip = 10 - 12 * Mathf.Cos(angle); }
            var foot_ = transform.TransformPoint(at); var sole = body * Quaternion.Euler(tip, 0, 0) * foot[side].rest;
            // Waiting: the left foot stands on the road.
            if (side == 0 && footDown > 0) { var down = transform.TransformPoint(new(-.27f, 0, ride.hips.z + .13f)); down.y = road + soleOffset; float t = Mathf.SmoothStep(0, 1, footDown); foot_ = Vector3.Lerp(foot_, down, t) + Vector3.up * (.05f * Mathf.Sin(t * Mathf.PI)); sole = Quaternion.Slerp(sole, body * foot[side].rest, t); }
            Reach(thigh[side].bone, calf[side].bone, foot[side].bone, foot_, transform.TransformDirection(new(out_ * .22f, .35f, 1))); foot[side].bone.rotation = sole;
            Reach(upper[side].bone, lower[side].bone, hand[side], Wrist(out_), transform.TransformDirection(new(out_ * .7f, -.8f, -.3f))); Hold(side, body * Along(out_), body * new Vector3(-out_, 0, 0));
        }
        posed = true;
        if (!helmet) return; var turned = body * head; helmet.SetPositionAndRotation(trunk[5].bone.position + turned * (ride.crank > 0 ? new Vector3(0, .058f, .02f) : new Vector3(0, .085f, .025f)), turned);
        // Hair would come through the shell.
        if (bareHead != model) { bareHead = model; foreach (var r in model.GetComponentsInChildren<Renderer>()) { string n = r.name.ToLowerInvariant(); if (n.Contains("short0") || n.Contains("long0") || n.Contains("bob") || n.Contains("afro") || n.Contains("braid") || n.Contains("ponytail") || n.Contains("hair")) r.forceRenderingOff = true; } }
    }
    float leanMore; Transform fingersOf; readonly Transform[][] fingers = new Transform[2][]; Quaternion[][] fingersOpen = new Quaternion[2][];
    static readonly string[] FingerNames = { "index", "middle", "ring", "pinky" }; static readonly float[] Curl = { 48, 72, 45 };
    void FindFingers()
    {
        if (fingersOf == model) return; fingersOf = model; var all = new Dictionary<string, Transform>(); foreach (var t in model.GetComponentsInChildren<Transform>(true)) all[t.name] = t;
        for (int side = 0; side < 2; side++)
        {
            string end = side == 0 ? "_l" : "_r"; var found = new List<Transform>(); foreach (string finger in FingerNames) for (int n = 1; n <= 3; n++) if (all.TryGetValue(finger + "_0" + n + end, out var t)) found.Add(t);
            fingers[side] = found.Count == 12 ? found.ToArray() : null; fingersOpen[side] = found.Select(t => t.localRotation).ToArray();
        }
    }
    // Knuckles across the bar and the fingers closed round it.
    void Hold(int side, Vector3 along, Vector3 across)
    {
        var f = fingers[side]; if (f == null) return; for (int n = 0; n < 12; n++) f[n].localRotation = fingersOpen[side][n]; var wrist = hand[side];
        wrist.rotation = Quaternion.LookRotation(along, across) * Quaternion.Inverse(Quaternion.LookRotation(f[3].position - wrist.position, f[0].position - f[9].position)) * wrist.rotation;
        var palm = Vector3.Cross(along, across) * (side == 0 ? -1 : 1); var axis = Vector3.Cross(along, palm).normalized;
        for (int n = 0; n < 12; n++) f[n].rotation = Quaternion.AngleAxis(Curl[n % 3], axis) * f[n].rotation;
    }
}
