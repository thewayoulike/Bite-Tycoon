using UnityEngine;

// Movement for the beach: running, volleyball, swimming and playing in the water. Written as the same 45 numbers as a recorded frame, so it blends with the recordings.
public sealed partial class PrototypePerson
{
    // run, ready, bump, set, spike, serve, cheer, wade, paddle, splash or swim. Empty: the ordinary movements.
    public string sport;
    // Seconds since the hand meets the ball (before it: negative), and the height of the water for a swimmer.
    public float touch = 9, water; public bool breaststroke;
    // How somebody lies in the sun: 0 arms beside, 1 hands behind the head, 2 one knee up, 3 both.
    public int sunbathing;
    float lift; string sportName;
    void Limbs(int at, int side, float x, float y, float z) { var way = new Vector3(side == 0 ? -x : x, y, z).normalized; for (int a = 0; a < 3; a++) now[at + side * 3 + a] = way[a]; }
    void Trunk(int at, float lean, float turn = 0, float roll = 0) { var q = Quaternion.Euler(lean, turn, roll); now[at] = q.x; now[at + 1] = q.y; now[at + 2] = q.z; now[at + 3] = q.w; }
    // Angles in the plane ahead: 0 hangs down, positive swings forward. A knee bends back, an elbow forward.
    void Leg(int side, float swing, float knee, float spread = .06f)
    {
        Limbs(15, side, spread, -Mathf.Cos(swing), Mathf.Sin(swing)); Limbs(21, side, spread * .6f, -Mathf.Cos(swing - knee), Mathf.Sin(swing - knee));
        var sole = Quaternion.Euler(Mathf.Max(0, knee - swing) * 34, 0, 0) * PeopleMotion.Flat[side]; for (int a = 0; a < 3; a++) now[39 + side * 3 + a] = sole[a];
    }
    void Arm(int side, float swing, float elbow, float spread) { Limbs(27, side, spread, -Mathf.Cos(swing), Mathf.Sin(swing)); Limbs(33, side, spread * .4f, -Mathf.Cos(swing + elbow), Mathf.Sin(swing + elbow)); }
    void Play(float dt)
    {
        var step = transform.position - lastAt; lastAt = transform.position; step.y = 0; float moved = step.magnitude; if (moved > .8f * Mathf.Max(1, BusinessGameBridge.CitySpeed)) moved = 0;
        if (sportName != sport) { if (posed) { System.Array.Copy(shown, from, shown.Length); blend = 0; } else blend = 1; sportName = sport; clipName = upperName = null; }
        float beat = poseTime + style * .37f; now[0] = now[2] = 0; now[1] = 1; lift = 0; float hit = Mathf.Exp(-touch * touch / .03f), wind = Mathf.Clamp01(1 + touch / .5f);
        if (touch > 0) wind = Mathf.Clamp01(1 - touch / .35f);
        switch (sport)
        {
            case "run":
                stride += moved / 2.15f; float turn = stride * Mathf.PI * 2; Trunk(3, 9, Mathf.Sin(turn) * 7); Trunk(7, 11, -Mathf.Sin(turn) * 12); Trunk(11, 10); lift = .07f * Mathf.Abs(Mathf.Cos(turn));
                for (int side = 0; side < 2; side++) { float at = turn + side * Mathf.PI; Leg(side, .16f + .72f * Mathf.Sin(at), .28f + 1.15f * Mathf.Max(0, Mathf.Cos(at))); Arm(side, -.1f - .68f * Mathf.Sin(at), 1.45f, .2f); }
                break;
            case "bump":
                Trunk(3, 18 - 8 * hit); Trunk(7, 24 - 12 * hit); Trunk(11, -4); for (int side = 0; side < 2; side++) { Leg(side, .72f - .4f * hit, 1.25f - .7f * hit, .24f); float raise = Mathf.Lerp(.5f, .95f, wind) + .3f * hit; Limbs(27, side, -.12f, -Mathf.Cos(raise), Mathf.Sin(raise)); Limbs(33, side, -.3f, -Mathf.Cos(raise), Mathf.Sin(raise)); }
                break;
            case "set":
                Trunk(3, 2); Trunk(7, -6); Trunk(11, -16); for (int side = 0; side < 2; side++) { Leg(side, .4f * (1 - hit), .7f * (1 - hit) + .05f, .14f); Limbs(27, side, .42f, Mathf.Lerp(-.2f, .75f + .5f * hit, wind), .6f); Limbs(33, side, -.2f - .1f * hit, 1, .12f + .25f * hit); }
                break;
            case "spike": case "serve":
                {
                    if (sport == "spike") lift = .58f * Mathf.Max(0, 1 - touch * touch / .11f); float swing = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(-.16f, .14f, touch)), cock = Mathf.Clamp01(1 + (touch + .16f) / .35f);
                    Trunk(3, Mathf.Lerp(-8, 12, swing), Mathf.Lerp(18, -8, swing)); Trunk(7, Mathf.Lerp(-12, 24, swing), Mathf.Lerp(30, -14, swing)); Trunk(11, Mathf.Lerp(-18, 6, swing));
                    float bent = sport == "spike" && lift > .02f ? 1 : .25f; Leg(0, -.1f * bent, .9f * bent, .1f); Leg(1, .1f + .2f * swing, 1.1f * bent, .1f);
                    var back = Vector3.Slerp(new(.45f, -1, .1f), new(.55f, .55f, -.5f), cock); var up = Vector3.Slerp(new(.1f, -1, .4f), new(.1f, .7f, -.75f), cock); var overhead = Vector3.Slerp(back, new(.15f, touch > .1f ? -.2f : 1, .55f), swing); var fore = Vector3.Slerp(up, new(-.05f, touch > .1f ? -.7f : .85f, .7f), swing);
                    Limbs(27, 1, overhead.x, overhead.y, overhead.z); Limbs(33, 1, fore.x, fore.y, fore.z); float point = 1 - swing; Limbs(27, 0, .2f, Mathf.Lerp(-.7f, .7f * cock, point), .7f); Limbs(33, 0, .02f, Mathf.Lerp(-.4f, .95f * cock, point), .6f);
                }
                break;
            case "cheer":
                lift = .16f * Mathf.Abs(Mathf.Sin(beat * 6)); Trunk(3, 0); Trunk(7, -6); Trunk(11, -8); for (int side = 0; side < 2; side++) { Leg(side, .1f, .3f * (1 - lift * 5), .12f); Limbs(27, side, .5f, .8f, .2f); Limbs(33, side, .1f + .12f * Mathf.Sin(beat * 9), 1, .1f); }
                break;
            case "wade":
                Trunk(3, 4, Mathf.Sin(beat * .8f) * 14); Trunk(7, 6, Mathf.Sin(beat * .8f) * 26); Trunk(11, 2, Mathf.Sin(beat * .5f) * 30); for (int side = 0; side < 2; side++) { Leg(side, .12f, .22f, .16f); float sweep = Mathf.Sin(beat * 1.6f + side * 2.4f); Limbs(27, side, .85f, -.75f, .3f + .4f * sweep); Limbs(33, side, .7f, -.3f, .5f + .5f * sweep); }
                break;
            case "paddle": // Walking through knee-deep water: slow, knees lifted out, arms held away from the wet.
                stride += moved / 1.05f; float pace_ = stride * Mathf.PI * 2, going = Mathf.Clamp01(moved / Mathf.Max(.001f, dt) / .45f); Trunk(3, 5, Mathf.Sin(pace_) * 5, Mathf.Sin(pace_) * 2.5f); Trunk(7, 8, -Mathf.Sin(pace_) * 8); Trunk(11, 9 + 5 * Mathf.Sin(beat * .4f), Mathf.Sin(beat * .33f) * 34);
                for (int side = 0; side < 2; side++) { float at = pace_ + side * Mathf.PI, raise = Mathf.Max(0, Mathf.Cos(at)) * going; Leg(side, .08f + (.30f * Mathf.Sin(at) + .22f * raise) * going, .16f + .92f * raise, .1f); Arm(side, .16f - .26f * Mathf.Sin(at) * going, .55f, .46f); }
                break;
            case "splash":
                {
                    float push = Mathf.Repeat(beat * .8f, 1), sweep = push < .3f ? Mathf.SmoothStep(0, 1, push / .3f) : 1 - Mathf.SmoothStep(0, 1, (push - .3f) / .7f); Trunk(3, 16 + 10 * sweep); Trunk(7, 26 + 12 * sweep); Trunk(11, 6);
                    for (int side = 0; side < 2; side++) { Leg(side, .4f, .75f, .22f); Arm(side, Mathf.Lerp(-.5f, 1.5f, sweep), .25f, .25f); }
                }
                break;
            case "swim": // recorded: most people do the crawl, every third one breaststroke
                PeopleMotion.Read(PeopleMotion.Get(breaststroke ? "breast" : "crawl"), beat * (.92f + style % 5 * .04f), now); now[0] = now[2] = 0; now[1] = 1;
                break;
            default: // ready: knees bent, hands in front, small steps
                Trunk(3, 14); Trunk(7, 22, Mathf.Sin(beat * 1.3f) * 6); Trunk(11, -2); stride += moved / 1.1f; for (int side = 0; side < 2; side++) { float shuffle = Mathf.Sin(stride * Mathf.PI * 2 + side * Mathf.PI) * Mathf.Clamp01(moved / Mathf.Max(.001f, dt)); Leg(side, .5f + .25f * shuffle, .9f + .1f * Mathf.Sin(beat * 3), .24f); Arm(side, .45f + .06f * Mathf.Sin(beat * 2 + side), 1.05f, .26f); }
                break;
        }
        blend = Mathf.Min(1, blend + dt / (sport is "spike" or "bump" or "set" ? .16f : .25f)); float t = Mathf.SmoothStep(0, 1, blend); for (int n = 0; n < now.Length; n++) shown[n] = Mathf.Lerp(from[n], now[n], t); posed = true;
    }
    // The feet leave the ground in a jump; a swimmer lies in the water instead of standing on anything.
    void Afloat() { if (sport == "swim") model.position += Vector3.up * (water - (breaststroke ? .09f : .03f) - trunk[0].bone.position.y); else model.position += Vector3.up * lift; }
    void Sunbathe()
    {
        foreach (string suffix in new[] { "l", "r" })
        {
            float side = bones.TryGetValue("upperarm_" + suffix, out var shoulder) ? Mathf.Sign(transform.InverseTransformPoint(shoulder.position).x) : suffix == "l" ? -1 : 1;
            if ((sunbathing & 1) != 0) { Aim("upperarm_" + suffix, new(side * .85f, .5f, .12f)); Aim("lowerarm_" + suffix, new(-side * .75f, .45f, -.12f)); }
            if ((sunbathing & 2) != 0 && side > 0) { Aim("thigh_" + suffix, new(side * .08f, -.75f, .65f)); Aim("calf_" + suffix, new(0, -.62f, -.78f)); }
        }
    }
}
