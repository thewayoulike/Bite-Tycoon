using System.Collections.Generic;
using UnityEngine;

// Moves a person's body: recorded movement, then feet and hands corrected to what they stand on and touch (inverse kinematics).
public sealed partial class PrototypePerson : MonoBehaviour
{
    public Transform model;
    public bool seated;
    public bool working;
    // Nothing to see yet: the real person is still on the way.
    public bool hidden;
    public bool externallyWalking, sleeping;
    // What the person is busy with: eat, talk, sweep, counter, reach or tray. Empty: just waiting.
    public string activity;
    // Hands of a guest at a table stay on or over it. 0 without a table.
    public float tabletop;
    public float animationSpeed = 1;
    // In the city: moves with the game clock. Grip: where the hands hold a wheel, seen from this person.
    public bool outdoors; public Vector3 grip;
    float poseTime, stride;
    public Vector3 routeA, routeB;
    public float walkingSpeed = .8f;
    public float phase;
    public BusinessWalkSurface walkSurface;
    readonly Dictionary<string, Transform> bones = new();
    readonly Dictionary<string, Quaternion> rotations = new();
    readonly Dictionary<string, Vector3> directions = new();
    readonly List<Renderer> footwear = new();
    // How far the sole is below the ankle, measured once for each person.
    static readonly Dictionary<Mesh,Vector3> soles=new();
    // Length of the shoe behind and in front of the ankle.
    float heelBack=.05f, toeAhead=.2f;
    float modelY, hipY, soleOffset, legLength;
    bool walking;

    // The bones that move, left side (-x) first in each pair.
    sealed class Limb { public Transform bone; public Quaternion rest; public Vector3 along; }
    readonly Limb[] thigh = new Limb[2], calf = new Limb[2], foot = new Limb[2], upper = new Limb[2], lower = new Limb[2]; readonly Transform[] hand = new Transform[2];
    readonly Vector3[] heel = new Vector3[2], toe = new Vector3[2];
    readonly List<Limb> trunk = new(); bool jointed;
    readonly float[] now = new float[PeopleMotion.Size], from = new float[PeopleMotion.Size], shown = new float[PeopleMotion.Size];
    string clipName, upperName; float blend, clipTime, upperTime, sinceSitting = 9; bool posed, wasSeated; Vector3 lastAt; int style; float sincePose, sinceMove;

    void Start()
    {
        SetModel(model);
    }
    public void SetModel(Transform source)
    {
        if(!source)return;
        Appear(); model = source; skins = null; detail = 0; shaded = true; bones.Clear(); rotations.Clear(); directions.Clear();footwear.Clear();
        foreach(var renderer in model.GetComponentsInChildren<Renderer>())if(renderer.name.ToLowerInvariant().Contains("shoe"))footwear.Add(renderer);
        foreach(var skin in source.GetComponentsInChildren<SkinnedMeshRenderer>())skin.quality=SkinQuality.Bone4;
        if(Application.isPlaying)BusinessGameBridge.RimLight(source);
        foreach (var t in model.GetComponentsInChildren<Transform>()) bones[t.name] = t;
        foreach (var item in bones)
        {
            var t = item.Value;
            rotations[item.Key] = Quaternion.Inverse(transform.rotation) * t.rotation;
            if (t.childCount > 0) directions[item.Key] = transform.InverseTransformDirection(t.GetChild(0).position - t.position).normalized;
        }
        modelY = model.localPosition.y;
        float footY=float.PositiveInfinity;
        foreach(string name in new[]{"foot_l","foot_r"})if(bones.TryGetValue(name,out var f))footY=Mathf.Min(footY,f.position.y);
        // Imported renderer bounds include animation padding beneath the shoes.
        // Measure the visible sole once; using the actor pivot leaves an 8–9 cm gap.
        float soleY=transform.position.y;
        var shape=model.GetComponentInChildren<SkinnedMeshRenderer>()?.sharedMesh;
        if(shape&&!float.IsPositiveInfinity(footY)&&soles.TryGetValue(shape,out var kept)){kept*=model.lossyScale.y;soleY=footY-kept.x;heelBack=kept.y;toeAhead=kept.z;}
        else if(!float.IsPositiveInfinity(footY)){
            float visibleBottom=float.PositiveInfinity;var mesh=new Mesh();var points=new List<Vector3>();
            foreach(var skin in model.GetComponentsInChildren<SkinnedMeshRenderer>()){
                if(!skin.sharedMesh)continue;skin.BakeMesh(mesh,true);
                foreach(var vertex in mesh.vertices){var p=skin.transform.TransformPoint(vertex);visibleBottom=Mathf.Min(visibleBottom,p.y);if(p.y<footY+.02f)points.Add(p);}
            }
            if(!float.IsPositiveInfinity(visibleBottom)){soleY=visibleBottom;float back=0,front=0;var ankle=Vector3.Lerp(bones["foot_l"].position,bones["foot_r"].position,.5f);
                foreach(var p in points)if(p.y<soleY+.006f){float z=Vector3.Dot(p-ankle,transform.forward);back=Mathf.Max(back,-z);front=Mathf.Max(front,z);}
                heelBack=Mathf.Clamp(back,.02f,.12f);toeAhead=Mathf.Clamp(front,.1f,.3f);if(shape&&soles.Count<400)soles[shape]=new Vector3(footY-soleY,heelBack,toeAhead)/Mathf.Max(.001f,model.lossyScale.y);}
            if(Application.isPlaying)Destroy(mesh);else DestroyImmediate(mesh);
        }
        soleOffset=float.IsPositiveInfinity(footY)?0:Mathf.Max(0,footY-soleY);
        if (bones.TryGetValue("pelvis", out var hip)) hipY = hip.position.y-soleY;
        walking = !seated && ride == null && (next != null || Vector3.Distance(routeA, routeB) > .1f);
        FindJoints(soleY);
        style = Mathf.Abs(name.GetHashCode() * 31 + Mathf.RoundToInt(phase * 10) * 17) % 9973; posed = false; lastAt = transform.position;
    }
    void FindJoints(float soleY)
    {
        Limb Find(string bone) => bones.TryGetValue(bone, out var t) ? new Limb { bone = t, rest = rotations[bone], along = directions.TryGetValue(bone, out var d) ? d : Vector3.down } : null;
        trunk.Clear(); jointed = true;
        foreach (string bone in new[] { "pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "head" }) { var part = Find(bone); trunk.Add(part); jointed &= part != null; }
        foreach (string suffix in new[] { "l", "r" })
        {
            if (!bones.TryGetValue("upperarm_" + suffix, out var shoulder)) { jointed = false; continue; }
            // Imported rigs can use either left/right axis convention, so sides go by where the arm is.
            int side = transform.InverseTransformPoint(shoulder.position).x < 0 ? 0 : 1;
            thigh[side] = Find("thigh_" + suffix); calf[side] = Find("calf_" + suffix); foot[side] = Find("foot_" + suffix); upper[side] = Find("upperarm_" + suffix); lower[side] = Find("lowerarm_" + suffix);
            bones.TryGetValue("hand_" + suffix, out hand[side]);
            if (thigh[side] == null || calf[side] == null || foot[side] == null || lower[side] == null || !hand[side]) { jointed = false; continue; }
            var ankle = foot[side].bone;
            var ahead = transform.forward; Vector3 At(Vector3 p, float further) { p += ahead * further; p.y = soleY; return ankle.InverseTransformPoint(p); }
            heel[side] = At(ankle.position, -heelBack); toe[side] = At(ankle.position, toeAhead);
        }
        if (jointed) legLength = Vector3.Distance(thigh[0].bone.position, calf[0].bone.position) + Vector3.Distance(calf[0].bone.position, foot[0].bone.position);
    }

    void Aim(string name, Vector3 direction)
    {
        if (!bones.TryGetValue(name, out var bone) || !directions.TryGetValue(name, out var rest)) return;
        bone.rotation = transform.rotation * Quaternion.FromToRotation(rest, direction.normalized) * rotations[name];
    }
    static int eyeFrame = -1; static Vector3 eye;
    // Far away nobody sees every frame of a step.
    bool Due(out float away)
    {
        away = 0; if (!Application.isPlaying) return true;
        if (eyeFrame != Time.frameCount) { eyeFrame = Time.frameCount; var view = Camera.main; if (view) eye = view.transform.position; }
        away = Vector3.Distance(eye, transform.position); int every = away < 45 ? seated && away > 17 ? 2 : 1 : away < 90 ? 2 : 4;
        return !posed || (Time.frameCount + style) % every == 0;
    }

    // Bending a body costs a browser far more than drawing it, so nobody out of the picture is worked out.
    static readonly Plane[] frameSides = new Plane[6]; static int sidesFrame = -1; static bool sidesKnown;
    readonly List<SkinnedMeshRenderer> resting = new(); bool unseen;
    bool InPicture()
    {
        if (!Application.isPlaying) return true;
        if (sidesFrame != Time.frameCount) { sidesFrame = Time.frameCount; var view = Camera.main; sidesKnown = view; if (view) GeometryUtility.CalculateFrustumPlanes(view, frameSides); }
        if (!sidesKnown) return true;
        // Room for the shadow and for a turn of the camera.
        var middle = transform.position + Vector3.up; for (int n = 0; n < 4; n++) if (frameSides[n].GetDistanceToPoint(middle) < -5) return false;
        return true;
    }
    // The full body up close, a lighter one across the room (PeopleDetail).
    SkinnedMeshRenderer[] skins; Mesh[] bodies; int[] small; int detail; bool shaded = true; float bodyHeight;
    void Lighten(float away)
    {
        // Out in the city there are many more people than in a room, and the street around them is what is looked at.
        int wanted = PeopleDetail.Level(outdoors ? away * 1.4f : away, detail);
        if (outdoors && skins != null && shaded != away < (shaded ? 58 : 52)) { shaded = !shaded; for (int n = 0; n < skins.Length; n++) if (skins[n] && small[n] == 0) skins[n].shadowCastingMode = shaded ? UnityEngine.Rendering.ShadowCastingMode.On : UnityEngine.Rendering.ShadowCastingMode.Off; }
        if (wanted == detail && skins != null) return;
        if (skins == null)
        {
            skins = model.GetComponentsInChildren<SkinnedMeshRenderer>(true); bodies = System.Array.ConvertAll(skins, s => s.sharedMesh); var all = new Bounds(); bool any = false;
            foreach (var body in bodies) if (body) { if (any) all.Encapsulate(body.bounds); else { all = body.bounds; any = true; } }
            bodyHeight = Mathf.Max(all.size.x, all.size.y, all.size.z);
            // Eyes and eyebrows throw no shadow anyone could see, and an eyebrow across the room is less than a pixel.
            small = System.Array.ConvertAll(skins, s => s.name.Contains("eyebrow") ? 1 : s.name.Contains("low-poly") ? 2 : 0);
            for (int n = 0; n < skins.Length; n++) if (small[n] > 0) skins[n].shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }
        for (int n = 0; n < skins.Length; n++) if (!PeopleDetail.Get(bodies[n], wanted, bodyHeight) && bodies[n]) return; // Still being made.
        for (int n = 0; n < skins.Length; n++) if (skins[n] && bodies[n]) { var room = skins[n].localBounds; skins[n].sharedMesh = PeopleDetail.Get(bodies[n], wanted, bodyHeight); skins[n].localBounds = room; if (small[n] > 0) skins[n].forceRenderingOff = wanted >= small[n]; }
        detail = wanted;
    }
    // Shows the body again, for anyone who needs its renderers as they are.
    public void Appear() { unseen = false; foreach (var skin in resting) if (skin) skin.enabled = true; resting.Clear(); }
    void Vanish()
    {
        unseen = true;
        foreach (var skin in model.GetComponentsInChildren<SkinnedMeshRenderer>()) if (skin.enabled) { skin.enabled = false; resting.Add(skin); }
    }

    void LateUpdate()
    {
        if (!model) return;
        bool seen = InPicture(); if (seen && unseen) Appear();
        foreach(var shoe in footwear)if(shoe)shoe.enabled=!sleeping&&!hidden&&(seen||!posed);
        float passed = Time.deltaTime * (outdoors ? BusinessGameBridge.CitySpeed : animationSpeed); poseTime += passed; sincePose += passed;
        if (walking) Stroll(outdoors ? passed : Time.deltaTime);
        if (!seen && posed) { if (!unseen || (Time.frameCount + style) % 30 == 0) Vanish(); return; }
        if (hidden && posed || !Due(out float away)) return;
        if (ride != null) { sincePose = 0; if (jointed) Ride(); if (Application.isPlaying) Lighten(away); return; }
        if(walkSurface&&!seated&&!sleeping){var at=transform.position;at.y=walkSurface.Height(at,at.y);transform.position=at;}
        float dt = sincePose; sincePose = 0;
        if (sleeping || !jointed) { Lie(); return; }
        if (!string.IsNullOrEmpty(sport)) Play(dt); else Recorded(dt); Show(away); if (Application.isPlaying) Lighten(away);
    }
    void Lie()
    {
        posed = true; wasSeated = seated;
        model.localPosition = new Vector3(0, modelY + (seated ? .46f - hipY : 0), 0);
        model.localRotation = Quaternion.identity;
        foreach(var item in bones)item.Value.rotation=transform.rotation*rotations[item.Key];
        if(!sleeping)return;
        foreach(string suffix in new[]{"l","r"}){
            float side=bones.TryGetValue("upperarm_"+suffix,out var shoulder)?Mathf.Sign(transform.InverseTransformPoint(shoulder.position).x):suffix=="l"?-1:1;
            Aim("upperarm_"+suffix,new(side*.08f,-1,.05f));
            Aim("lowerarm_"+suffix,new(side*.04f,-1,.12f));
            Aim("thigh_"+suffix,new(side*.025f,-1,.035f));
            Aim("calf_"+suffix,new(0,-1,-.025f));
        }
        if (sunbathing > 0) Sunbathe();
        // Face upward on the mattress. The resident's final yaw points the head at the pillows.
        model.localRotation=Quaternion.Euler(-90,0,0); posed = false;
    }

    // Chooses the recording and works out this moment of it.
    void Recorded(float dt)
    {
        var step = transform.position - lastAt; lastAt = transform.position; step.y = 0; float moved = step.magnitude; if (moved > .8f * Mathf.Max(1, outdoors ? BusinessGameBridge.CitySpeed : 1)) moved = 0;
        sinceMove = moved > .0004f ? 0 : sinceMove + dt; bool moving = (walking && rest <= 0 || externallyWalking) && sinceMove < .15f && !seated;
        if (seated && !wasSeated && posed) sinceSitting = 0; else sinceSitting += dt; wasSeated = seated;
        // What people do alternates every few seconds, each at their own moment.
        int turn = Mathf.FloorToInt((poseTime + style * .37f) / 7.3f), pick = Mathf.Abs(turn * 7 + style * 3) % 5;
        string clip, top = null; var sitting = PeopleMotion.Get("sitdown");
        if (moving) clip = activity == "tray" ? "carry" : "walk" + style % 3;
        else if (seated && sinceSitting < sitting.Seconds) clip = "sitdown";
        else if (seated) { clip = "sit"; top = activity == "eat" ? pick < 3 ? "eat" : pick == 3 ? "drink" : "talk" : activity == "talk" && pick < 3 ? "talk" : null; }
        else clip = activity switch { "sweep" => "sweep", "talk" => "talk", "reach" => pick < 2 ? "reach" : "idle" + style % 2, _ => working ? "idle1" : "idle" + style % 2 };
        if (clip != clipName || top != upperName)
        {
            // Carry on from the pose shown now, so nobody jumps from one movement to the next.
            if (posed) { System.Array.Copy(shown, from, shown.Length); blend = 0; } else blend = 1;
            if (clip != clipName) clipTime = clip == "sitdown" ? 0 : style * .13f; if (top != upperName) upperTime = 0; clipName = clip; upperName = top;
        }
        var recording = PeopleMotion.Get(clip);
        // Steps follow the ground covered, so feet do not slide.
        if (moving) { stride += moved / (recording.speed * legLength); clipTime = stride; } else clipTime += dt;
        upperTime += dt;
        PeopleMotion.Read(recording, clipTime, now); if (top != null) PeopleMotion.Read(PeopleMotion.Get(top), upperTime, now, true);
        blend = Mathf.Min(1, blend + dt / .35f); float t = Mathf.SmoothStep(0, 1, blend);
        for (int n = 0; n < now.Length; n++) shown[n] = Mathf.Lerp(from[n], now[n], t);
        posed = true;
    }

    // Lays the pose over this body, then puts feet on the ground and hands on the table.
    void Show(float away)
    {
        var body = transform.rotation; float ground = transform.position.y; model.localRotation = Quaternion.identity;
        var sitting = PeopleMotion.Get("sitdown"); bool lowering = seated && sinceSitting < sitting.Seconds;
        model.localPosition = new(seated ? 0 : shown[0] * legLength * .5f, modelY, lowering ? shown[2] * legLength : 0);
        Quaternion hips = PeopleMotion.Turn(shown, 3), chest = PeopleMotion.Turn(shown, 7), head = PeopleMotion.Turn(shown, 11) * Quaternion.Euler(-14, 0, 0); // The recorded heads carried a cap with markers that tips them down.
        void Twist(int n, Quaternion turn) => trunk[n].bone.rotation = body * turn * trunk[n].rest;
        Twist(0, hips); Twist(1, Quaternion.Slerp(hips, chest, .33f)); Twist(2, Quaternion.Slerp(hips, chest, .67f)); Twist(3, chest); Twist(4, Quaternion.Slerp(chest, head, .5f)); Twist(5, head);
        void Point(Limb limb, Vector3 way) => limb.bone.rotation = body * Quaternion.FromToRotation(limb.along, way.normalized) * limb.rest;
        for (int side = 0; side < 2; side++)
        {
            float out_ = side == 0 ? -1 : 1; Point(thigh[side], PeopleMotion.Vector(shown, 15 + side * 3)); Point(calf[side], PeopleMotion.Vector(shown, 21 + side * 3));
            foot[side].bone.rotation = body * Quaternion.FromToRotation(PeopleMotion.Flat[side], PeopleMotion.Vector(shown, 39 + side * 3)) * foot[side].rest;
            // Dressed people are wider than the suits these were recorded in: keep sleeves clear of the body.
            var arm = PeopleMotion.Vector(shown, 27 + side * 3); arm.x += out_ * .13f * Mathf.Max(0, -arm.y); Point(upper[side], arm);
            var fore = PeopleMotion.Vector(shown, 33 + side * 3); fore.x += out_ * .07f * Mathf.Max(0, -fore.y); Point(lower[side], fore);
        }
        if (seated)
        {
            float high = 0; if (lowering) { var pose = shown[1]; PeopleMotion.Read(sitting, 0, now); float top = now[1]; PeopleMotion.Read(sitting, 99, now); high = Mathf.Clamp01((pose - now[1]) / Mathf.Max(.1f, top - now[1])); }
            model.position += Vector3.up * (ground + Mathf.Lerp(.46f, hipY, high) - trunk[0].bone.position.y);
            for (int side = 0; side < 2; side++) { var at = foot[side].bone.position; at.y = ground + soleOffset; Reach(thigh[side].bone, calf[side].bone, foot[side].bone, at, transform.forward); foot[side].bone.rotation = body * foot[side].rest; }
        }
        else
        {
            float lowest = Mathf.Min(Sole(0), Sole(1)); model.position += Vector3.up * (ground - lowest);
            // On kerbs, steps and slopes each foot finds its own height, and the hips give way to the lower one.
            if (!string.IsNullOrEmpty(sport)) Afloat();
            else if (walkSurface && away < 40)
            {
                float left = Rise(0, ground), right = Rise(1, ground);
                if (Mathf.Abs(left) > .008f || Mathf.Abs(right) > .008f)
                {
                    var a = foot[0].bone.position + Vector3.up * left; var b = foot[1].bone.position + Vector3.up * right; model.position += Vector3.up * Mathf.Min(0, Mathf.Min(left, right));
                    Plant(0, a); Plant(1, b);
                }
            }
        }
        Hands();
    }
    float Sole(int side) { var f = foot[side].bone; return Mathf.Min(f.TransformPoint(heel[side]).y, f.TransformPoint(toe[side]).y); }
    float Rise(int side, float ground) { var at = foot[side].bone.position; float rise = walkSurface.Height(at, ground) - ground; return Mathf.Abs(rise) > .3f ? 0 : rise; }
    void Plant(int side, Vector3 at) { var turn = foot[side].bone.rotation; Reach(thigh[side].bone, calf[side].bone, foot[side].bone, at, transform.forward); foot[side].bone.rotation = turn; }
    void Hands()
    {
        if (grip != Vector3.zero) { for (int side = 0; side < 2; side++) { float out_ = side == 0 ? -1 : 1; Reach(upper[side].bone, lower[side].bone, hand[side], transform.TransformPoint(grip + new Vector3(out_ * .15f, 0, 0)), transform.TransformDirection(new Vector3(out_ * .5f, -1, -.35f))); } return; }
        bool counter = !seated && working && activity != "sweep", tray = activity == "tray" && !seated;
        if (!counter && !tray && tabletop <= 0) return;
        for (int side = 0; side < 2; side++)
        {
            float out_ = side == 0 ? -1 : 1; var at = transform.InverseTransformPoint(hand[side].position); var goal = at;
            if (tray) goal = new(out_ * .15f, hipY + .16f, .36f);
            else if (counter) { float beat = poseTime * 2.1f + style + side * 1.7f; goal = new(out_ * (.17f + .05f * Mathf.Sin(beat * .7f)), .99f + .035f * Mathf.Max(0, Mathf.Sin(beat)), .38f + .06f * Mathf.Cos(beat)); }
            else if (at.z > .12f && at.y < tabletop) goal.y = tabletop;
            if (goal != at) Reach(upper[side].bone, lower[side].bone, hand[side], transform.TransformPoint(goal), transform.TransformDirection(new Vector3(out_ * .5f, -1, -.35f)));
        }
    }
    // Two bones that end at a wanted place, with the joint between them bending towards the hint.
    public static void Reach(Transform a, Transform b, Transform end, Vector3 goal, Vector3 hint)
    {
        float first = Vector3.Distance(a.position, b.position), second = Vector3.Distance(b.position, end.position); var way = goal - a.position; float far = way.magnitude; if (far < .001f) return;
        way /= far; far = Mathf.Clamp(far, Mathf.Abs(first - second) + .002f, first + second - .002f);
        var bend = Vector3.ProjectOnPlane(hint, way); if (bend.sqrMagnitude < 1e-6f) return; bend.Normalize();
        float along = (first * first - second * second + far * far) / (2 * far), across = Mathf.Sqrt(Mathf.Max(0, first * first - along * along));
        var joint = a.position + way * along + bend * across;
        a.rotation = Quaternion.FromToRotation(b.position - a.position, joint - a.position) * a.rotation;
        b.rotation = Quaternion.FromToRotation(end.position - b.position, a.position + way * far - b.position) * b.rotation;
    }
}
