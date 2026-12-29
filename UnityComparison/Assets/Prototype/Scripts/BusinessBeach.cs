using System.Collections.Generic;
using System.Linq;
using UnityEngine;

// The bay beside the pier: people in the sun, a game of volleyball, a ball going round in the shallows, runners along the water's edge and swimmers.
// Resting places come from tools/build-beach.py as empty children named "Beach place lie", "sit" and "stand". Everybody here is an adult of the cast in beach clothes (tools/build-beach-cast.py).
public sealed partial class BusinessGameBridge
{
    // The same curve as Shoreline.hlsl.
    static float SeaShore(float x) => 307 + Mathf.Sin(x / 84) * 8 + Mathf.Cos(x / 39) * 3 + 26 * Mathf.SmoothStep(0, 1, Mathf.InverseLerp(-238, -195, x)) * (1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(-122, -84, x)));
    // The sheet of water lies at -0.2; the mirror picture uses a slightly higher level.
    float SeaSurface(float x, float z) => -.2f + Swell(x, z) * Mathf.SmoothStep(0, 1, (z - SeaShore(x)) / 14);
    // Rain clears the towels but not the umbrellas, the games or the sea. After dark the lanterns are lit and people stay on. Snow keeps everybody away.
    bool OnBeach(BeachGoer g)
    {
        if (frame == null) return true; if (frame.snow >= .05f) return false; bool towel = g.pose.walkSurface == null && (g.role is "lie" or "sit") && g.home.y < .5f && g.home.z > 310;
        return frame.rain < .25f || !towel;
    }

    sealed class BeachGoer { public Transform actor; public PrototypePerson pose; public BusinessCast cast; public Transform dressed; public string role; public int seed, side; public Vector3 home; public float splash; public int settle; public readonly List<Mesh> still = new(); }
    readonly List<BeachGoer> beachGoers = new(); float beachCheck; ParticleSystem spray, drops, foam;
    static readonly (string id, float height)[] Swimmers = { ("sofia", 1.6f), ("noah", 1.82f), ("chloe", 0), ("marcus", 1.83f), ("nina", 0), ("leo", 0), ("mei", 1.75f), ("daniel", 1.84f), ("leila", 0), ("ethan", 0), ("julia", 0), ("omar", 0), ("freya", 0), ("ravi", 1.73f), ("zara", 0), ("samir", 0), ("amira", 1.62f), ("lucia", 0), ("elena", 1.71f) };
    static readonly string[] SwimColours = { "2F7F98", "D9604A", "E8B53C", "3F6FA8", "F0EADC", "3F8F78", "8A4A72", "22304A" };
    BeachGoer Visitor(string role, Vector3 at, float yaw)
    {
        int seed = beachGoers.Count; var actor = Group(sharedCity, "Beach visitor"); actor.SetPositionAndRotation(at, Quaternion.Euler(0, yaw, 0));
        var pose = actor.gameObject.AddComponent<PrototypePerson>(); pose.phase = seed * .83f; pose.outdoors = true; pose.routeA = pose.routeB = at; pose.hidden = true; actor.gameObject.SetActive(false);
        var goer = new BeachGoer { actor = actor, pose = pose, role = role, seed = seed, home = at }; beachGoers.Add(goer); return goer;
    }
    void AddBeachPeople()
    {
        Vector3 net = new(-188, .27f, 303.6f);
        for (int n = 0; n < 4; n++) { int side = n < 2 ? -1 : 1; var p = Visitor("volley", net + new Vector3(side * (n % 2 == 0 ? 4.6f : 3.4f), 0, n % 2 == 0 ? -1.9f : 1.9f), -90 * side); p.side = side; p.pose.walkSurface = walkSurface; }
        for (int n = 0; n < 3; n++) { float x = -168 + Mathf.Sin(n * 2.09f) * 2.3f, z = SeaShore(-168) + 5.6f + Mathf.Cos(n * 2.09f) * 2.1f; Visitor("circle", new(x, -.5f, z), 0).pose.walkSurface = walkSurface; }
        for (int n = 0; n < 2; n++) Visitor("chase", new(-150, -.3f, SeaShore(-150) + 1.8f), 90).pose.walkSurface = walkSurface;
        for (int n = 0; n < 5; n++) Visitor("swim", new(-190 + n * 15, SeaLevel, SeaShore(-190 + n * 15) + 11), 90);
        for (int n = 0; n < 4; n++) { float x = new[] { -181f, -179.2f, -139, -137.3f }[n]; Visitor("splash", new(x, -.5f, SeaShore(x) + 5.2f), n % 2 == 0 ? 90 : 270).pose.walkSurface = walkSurface; }
        for (int n = 0; n < 3; n++) { float x = -158 + n * 17; Visitor("wade", new(x, -.6f, SeaShore(x) + 7.4f), 150 + n * 40).pose.walkSurface = walkSurface; }
        int spotNumber = 0;
        foreach (var spot in sharedCity.GetComponentsInChildren<Transform>(true).Where(t => t.name.StartsWith("Beach place ")).ToArray())
        {
            string kind = spot.name.Substring(12); var at = spot.position; spotNumber++;
            if (kind == "stand" && Mathf.Abs(at.x + 188) < 9 && at.z < 310) continue; // The court has its players.
            if (kind == "walk") { var walker = Visitor("walk", at, 0); walker.pose.routeB = at + spot.forward * 14; walker.pose.walkSurface = walkSurface; continue; }
            // Some sit up on the end of their lounger, in the shade.
            bool lounger = kind == "lie" && at.y > .55f, up = lounger && spotNumber % 3 == 0; if (up) at += new Vector3(0, -.41f, -.12f);
            var goer = Visitor(up ? "sit" : kind, at, spot.eulerAngles.y); goer.pose.walkSurface = kind == "stand" ? walkSurface : null; goer.pose.sleeping = kind == "lie" && !up; goer.pose.sunbathing = goer.seed % 4; goer.pose.seated = kind == "sit" || up;
            goer.pose.activity = goer.pose.seated ? goer.seed % 3 == 0 ? "eat" : "talk" : kind == "stand" ? "talk" : null;
        }
        // After the games come the towels by the water, then the loungers: the crowd is limited from the end.
        var order = beachGoers.Take(21).Concat(beachGoers.Skip(21).OrderBy(g => g.pose.sleeping && g.home.y > .55f ? 1 : 0)).ToArray(); beachGoers.Clear(); beachGoers.AddRange(order);
        court = new BeachBall { size = .24f, ball = Sphere(sharedCity, "Volleyball", net, Vector3.one * .24f, ColorMat("F4EBD2")).transform }; Stripes(court.ball, "3F6FA8", "E8B53C");
        ring = new BeachBall { size = .42f, ball = Sphere(sharedCity, "Beach ball", net, Vector3.one * .42f, ColorMat("F7F1E2")).transform }; Stripes(ring.ball, "D8483C", "2F7F98");
    }
    void Stripes(Transform ball, string one, string two) { for (int n = 0; n < 2; n++) { var band = Sphere(ball, "Stripe", Vector3.zero, n == 0 ? new(1.012f, 1.012f, .42f) : new(.42f, 1.012f, 1.012f), ColorMat(n == 0 ? one : two)); band.transform.localRotation = Quaternion.Euler(20, 30, 0); } }

    // A ball in flight: real gravity between two touches.
    sealed class BeachBall
    {
        public Transform ball; public float size, start = -99, time = 1; public Vector3 from, to; public string move = "serve"; public int next, touches, last = -1; public bool dead = true; public int winner = -1;
        public float Left(float now) => start + time - now;
        public Vector3 At(float now) { float t = Mathf.Clamp(now - start, 0, time), up = (to.y - from.y) / time + 4.905f * time; var p = Vector3.Lerp(from, to, t / time); p.y = from.y + up * t - 4.905f * t * t; return p; }
        public void Send(float now, Vector3 target, float seconds, int who, string how) { from = now - start > 5 ? to : At(now); to = target; start = now; time = seconds; last = next; next = who; move = how; }
    }
    BeachBall court, ring;

    void UpdateBeach()
    {
        if (beachGoers.Count == 0) return; var eye = viewCamera.transform.position; float dt = Mathf.Min(Time.deltaTime, .05f) * CitySpeed, now = cityNow;
        if (Time.unscaledTime >= beachCheck)
        {
            beachCheck = Time.unscaledTime + .5f; bool open = !IsInteriorView(); int most = frame?.fast == true ? 24 : 58, awake = 0;
            // The games come first in the list, so a court is never short of a player.
            foreach (var g in beachGoers)
            {
                float away = (g.actor.position - eye).magnitude; bool here = g.actor.gameObject.activeSelf, shown = open && away < 460 && awake < most && OnBeach(g); if (here && !shown && open && !Unnoticed(g.actor.position, 200)) shown = true; if (shown) awake++;
                if (g.actor.gameObject.activeSelf != shown) g.actor.gameObject.SetActive(shown);
                if (shown && !g.cast) { var (id, tall) = Swimmers[g.seed % Swimmers.Length]; g.cast = g.actor.gameObject.AddComponent<BusinessCast>(); g.cast.LoadPerson(new BusinessPerson { id = id, height = tall > 0 ? tall : 1.64f + g.seed % 7 * .03f }, g.pose, "unity-beach"); }
                else if (!shown && g.cast && (away > 560 || !open)) { Wake(g); Destroy(g.cast); g.cast = null; if (g.pose.model) Destroy(g.pose.model.gameObject); g.pose.model = null; g.dressed = null; }
            }
            // A ball is in play only when everybody in the game has arrived.
            bool Ready(int from, int many) { for (int n = from; n < from + many; n++) if (!beachGoers[n].actor.gameObject.activeSelf || !beachGoers[n].pose.model) return false; return true; }
            court.ball.gameObject.SetActive(Ready(0, 4)); ring.ball.gameObject.SetActive(Ready(4, 3));
        }
        foreach (var g in beachGoers) if (g.pose.model && g.dressed != g.pose.model) { Wake(g); g.dressed = g.pose.model; g.settle = 0; Recolour(g); } else if (g.dressed && g.pose.sleeping && g.settle < 4 && g.actor.gameObject.activeSelf && ++g.settle == 4) Settle(g);
        if (dt <= 0) return; spray ??= Specks("Sea spray", 2, 160, .35f); drops ??= Specks("Drops of water", 3, 900, 1); foam ??= Specks("Foam on the water", 4, 90, 0, true);
        if (beachGoers[0].actor.gameObject.activeSelf) { Volleyball(now, dt); Circle(now, dt); }
        foreach (var g in beachGoers) if (g.actor.gameObject.activeSelf) Bathe(g, now, dt);
    }
    // The same person can turn up twice on a long beach, but never in the same suit.
    void Recolour(BeachGoer g)
    {
        int round = g.seed / Swimmers.Length; if (round == 0) return; ColorUtility.TryParseHtmlString("#" + SwimColours[(g.seed * 3 + round) % SwimColours.Length], out var colour); var block = new MaterialPropertyBlock();
        foreach (var r in g.pose.model.GetComponentsInChildren<Renderer>())
        {
            var all = r.sharedMaterials;
            for (int n = 0; n < all.Length; n++) if (all[n] && all[n].name.Contains(" swim ") && !all[n].name.Contains("trim")) { r.GetPropertyBlock(block, n); block.SetColor("baseColorFactor", colour.linear); block.SetColor("_BaseColor", colour); r.SetPropertyBlock(block, n); }
        }
    }
    // Somebody asleep in the sun does not move, so their body need not be worked out again every frame.
    void Settle(BeachGoer g)
    {
        g.pose.Appear();
        foreach (var skin in g.pose.model.GetComponentsInChildren<SkinnedMeshRenderer>())
        {
            if (!skin.sharedMesh || !skin.enabled) continue; var mesh = new Mesh { name = "Sunbather" }; skin.BakeMesh(mesh, true); g.still.Add(mesh); var copy = new GameObject(skin.name + " at rest"); copy.transform.SetParent(skin.transform, false);
            copy.AddComponent<MeshFilter>().sharedMesh = mesh; var show = copy.AddComponent<MeshRenderer>(); show.sharedMaterials = skin.sharedMaterials; var block = new MaterialPropertyBlock();
            for (int n = 0; n < show.sharedMaterials.Length; n++) { skin.GetPropertyBlock(block, n); if (!block.isEmpty) show.SetPropertyBlock(block, n); } skin.enabled = false;
        }
        g.pose.enabled = false;
    }
    void Wake(BeachGoer g) { foreach (var mesh in g.still) Destroy(mesh); g.still.Clear(); g.pose.enabled = true; }
    void Face(Transform who, Vector3 at, float dt, float speed = 9) { var way = at - who.position; way.y = 0; if (way.sqrMagnitude > .01f) who.rotation = Quaternion.Slerp(who.rotation, Quaternion.LookRotation(way), 1 - Mathf.Exp(-speed * dt)); }

    void Volleyball(float now, float dt)
    {
        var b = court; Vector3 net = new(-188, 0, 303.6f); const float sand = .27f; BeachGoer P(int n) => beachGoers[n];
        if (b.dead)
        {
            // The point is over: the ball rolls to the server, who tosses it up.
            if (b.start < 0) { b.next = 0; b.start = now; b.to = P(0).home; }
            float since = now - b.start; var server = P(b.next); var hand = server.actor.position + Vector3.up * 1.1f + server.actor.forward * .3f;
            if (since < 2.2f) { float t = Mathf.Clamp01(since / 2.2f), hop = Mathf.Abs(Mathf.Cos(since * 7)) * .5f * Mathf.Exp(-since * 2.4f); var roll = Vector3.Lerp(b.to, server.actor.position, Mathf.SmoothStep(0, 1, t)); roll.y = sand + b.size / 2 + hop; b.ball.position = roll; b.ball.Rotate(260 * dt * (1 - t), 90 * dt, 0); }
            else if (since < 3.3f) b.ball.position = Vector3.Lerp(b.ball.position, hand, 1 - Mathf.Exp(-9 * dt));
            else { b.dead = false; b.winner = -1; b.touches = 0; b.from = hand; b.to = server.actor.position + server.actor.forward * .3f + Vector3.up * 2.35f; b.start = now; b.time = 1.05f; b.move = "serve"; }
        }
        else
        {
            if (b.Left(now) <= 0)
            {
                var hitter = P(b.next); int side = hitter.side, mate = b.next ^ 1; float Any(float a) => Random.Range(-a, a);
                if (b.move == "miss") { b.dead = true; b.winner = -side; b.start = now; b.next = side > 0 ? Random.Range(0, 2) : Random.Range(2, 4); }
                else if (b.touches is 1) { b.touches = 2; b.Send(now, net + new Vector3(side * 1.5f, 2.15f, Any(1.3f)), 1.3f, mate, "set"); }
                else if (b.touches is 2) { b.touches = 3; b.Send(now, net + new Vector3(side * 1.15f, 2.72f, Mathf.Clamp(hitter.actor.position.z - net.z + (Random.value < .5f ? -1.9f : 1.9f), -3, 3)), 1.35f, mate, "spike"); }
                else
                {
                    bool serve = b.touches == 0; int taker = side > 0 ? Random.Range(0, 2) : Random.Range(2, 4); bool drop = Random.value < (serve ? .08f : .24f); var at = P(taker).home + new Vector3(Any(1.1f), 0, Any(1.2f)); if (drop) at += new Vector3(-side * 1.6f, 0, Any(1.4f));
                    at.y = drop ? sand + .13f : 1.02f; b.touches = 1; b.Send(now, at, serve ? 1.5f : drop ? .8f : 1, taker, drop ? "miss" : "bump");
                }
            }
            b.ball.position = b.At(now); b.ball.Rotate(420 * dt, 130 * dt, 0);
        }
        for (int n = 0; n < 4; n++)
        {
            var g = P(n); var goal = g.home; bool mine = n == b.next && (!b.dead || now - b.start > .9f); string sport = "ready"; float touch = 9; var look = b.ball.position; var hop = new Vector3(g.side, 0, 0);
            if (b.dead) { if (b.winner == g.side && now - b.start < 1.5f) sport = "cheer"; else if (mine) { goal = net + new Vector3(g.side * 7.7f, 0, Mathf.Clamp(g.home.z - net.z, -2, 2)); look = net; } }
            else if (mine)
            {
                touch = -b.Left(now); var toward = b.from - b.to; toward.y = 0; toward.Normalize();
                if (b.move == "serve") { goal = g.actor.position; look = net + new Vector3(0, 0, g.actor.position.z - net.z); }
                else goal = b.to - (b.move == "bump" ? toward * .55f : b.move == "set" ? toward * .12f : b.move == "spike" ? new Vector3(-g.side * .42f, 0, .2f * g.side) : toward * .9f);
                if (b.move == "spike") { look = net + new Vector3(-g.side * 3, 0, 0); if (b.Left(now) > .55f) goal.x += g.side * 1.4f; }
                if (touch > -.5f) sport = b.move == "miss" ? "bump" : b.move;
            }
            else if (n == b.last && now - b.start < .4f) { touch = now - b.start; sport = lastMove[n]; goal = g.actor.position; }
            if (mine && !b.dead) lastMove[n] = b.move == "miss" ? "bump" : b.move;
            goal.y = g.actor.position.y; var way = goal - g.actor.position; float far = way.magnitude, pace = Mathf.Min(far / .18f, b.dead ? 2.2f : mine ? 5.6f : 3.2f); if (far > .02f) g.actor.position += way / far * Mathf.Min(far, pace * dt);
            if (sport == "ready" && far > .7f) { sport = "run"; Face(g.actor, goal, dt, 12); } else Face(g.actor, look, dt);
            g.pose.sport = sport; g.pose.touch = touch;
        }
    }
    readonly string[] lastMove = { "ready", "ready", "ready", "ready" };

    // Three people waist deep keep a beach ball in the air.
    void Circle(float now, float dt)
    {
        var b = ring; if (b.dead) { b.dead = false; b.next = 0; b.from = b.to = beachGoers[4].actor.position + Vector3.up * 2; b.start = now; b.time = 1; }
        if (b.Left(now) <= 0) { int who = (b.next + Random.Range(1, 3)) % 3; var goer = beachGoers[4 + who]; var spot = goer.home + new Vector3(Random.Range(-.6f, .6f), 0, Random.Range(-.6f, .6f)); b.Send(now, new(spot.x, goer.actor.position.y + 2.05f, spot.z), Random.Range(1.35f, 1.7f), who, "set"); }
        b.ball.position = b.At(now); b.ball.Rotate(150 * dt, 70 * dt, 0);
        for (int n = 0; n < 3; n++)
        {
            var g = beachGoers[4 + n]; bool mine = n == b.next, just = n == b.last && now - b.start < .4f; var goal = mine ? b.to : g.home; goal.y = g.actor.position.y; g.actor.position = Vector3.MoveTowards(g.actor.position, goal, 1.1f * dt); Face(g.actor, b.ball.position, dt, 6);
            g.pose.sport = mine && b.Left(now) < .6f || just ? "set" : "wade"; g.pose.touch = just ? now - b.start : mine ? -b.Left(now) : 9;
        }
    }

    void Bathe(BeachGoer g, float now, float dt)
    {
        var at = g.actor.position; float wet = SeaSurface(at.x, at.z);
        // Water thrown up: a crown of drops that falls back, a breath of mist, and foam that spreads where it came from.
        void Spray(int many, Vector3 from, float up, float out_, float ring, Vector3 along = default)
        {
            if (frame?.fast == true || !g.pose.model || (from - eyeAt).sqrMagnitude > 90 * 90) return; // Nobody splashes before they can be seen.
            for (int n = 0; n < many; n++)
            {
                float a = Random.value * Mathf.PI * 2, far = Mathf.Sqrt(Random.value); var side = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); float rise = up * Random.Range(.35f, 1.15f), size = Mathf.Lerp(.045f, .012f, Mathf.Sqrt(Random.value));
                Puff(drops, from + side * (ring * .35f * far), side * (out_ * Random.Range(.4f, 1.1f)) + along * Random.Range(.6f, 1.15f) + Vector3.up * rise, size, Mathf.Clamp(rise * .204f + .12f, .15f, .95f), new(.90f, .96f, 1, .85f));
            }
            if (many > 4) Puff(spray, from + Vector3.up * .06f, along * .4f + Vector3.up * up * .3f, ring * .9f, .4f, new(.95f, .98f, 1, .16f)); Puff(foam, new(from.x, wet + .02f, from.z), Vector3.zero, ring * Random.Range(1.6f, 2.2f), Random.Range(.9f, 1.4f), new(.96f, .99f, 1, .6f));
        }
        g.splash -= dt;
        switch (g.role)
        {
            case "chase":
                {
                    // Two friends wade along the shore side by side, one a little deeper, and slowly turn round at the ends.
                    bool deeper = g.seed % 2 == 1; float x = -159 + Mathf.Sin(now * .041f) * 18 + (deeper ? .35f : 0), z = SeaShore(x) + (deeper ? 3.1f : 1.75f); var to = new Vector3(x, at.y, z); var step = to - at; step.y = 0; float pace = step.magnitude / Mathf.Max(dt, .001f);
                    if (pace is > .06f and < 6) Face(g.actor, at + step.normalized * 5, dt, 2.2f); else if (pace <= .06f) Face(g.actor, at + new Vector3(0, 0, 5), dt, 1); g.actor.position = to; g.pose.sport = "paddle";
                    if (g.splash <= 0 && pace is > .2f and < 6) { g.splash = .69f; Spray(6, new Vector3(x, wet + .02f, z) + g.actor.forward * .28f, .95f, .35f, .3f, g.actor.forward * .5f); }
                    break;
                }
            case "swim":
                {
                    float turn = now * .11f + g.seed * 1.7f, x = Mathf.Clamp(g.home.x + Mathf.Sin(turn) * 7, -200, -118), z = SeaShore(x) + 11.2f + Mathf.Cos(turn) * 2.1f; var to = new Vector3(x, 0, z); to.y = SeaSurface(x, z); g.pose.water = to.y; to.y -= .1f;
                    Face(g.actor, to + (to - at) * 20, dt, 3); g.actor.position = to; g.pose.sport = "swim"; g.pose.breaststroke = g.seed % 3 == 1; if (g.splash <= 0) { g.splash = g.pose.breaststroke ? 1.9f : .24f; Spray(g.pose.breaststroke ? 4 : 7, to - g.actor.forward * .95f + Vector3.up * .1f, 1.5f, .5f, .32f); }
                    break;
                }
            case "splash":
                {
                    g.pose.sport = "splash"; var other = beachGoers[g.seed % 2 == 0 ? g.seed + 1 : g.seed - 1]; if (other.role == "splash") Face(g.actor, other.actor.position, dt);
                    if (g.splash <= 0) { g.splash = 1.25f; var ahead = g.actor.forward; Spray(46, new Vector3(at.x, wet + .05f, at.z) + ahead * .5f, 3.1f, .55f, .5f, ahead * 1.7f); }
                    break;
                }
            case "wade": g.pose.sport = "wade"; break;
        }
    }
}
