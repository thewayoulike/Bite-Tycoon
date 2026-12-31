using System.Collections.Generic;
using System.Linq;
using UnityEngine;

// Small things in the air near the camera: kitchen steam, steam over hot food, leaves on the wind, dust and spray behind cars, and rain hitting the ground.
public sealed partial class BusinessGameBridge
{
    ParticleSystem steam, leaves, fallen, dust, splashes; float steamDue, leafDue, dustDue, plateDue; readonly List<Transform> leafTrees = new(); float leafScan;
    ParticleSystem Specks(string name, int shape, int most, float gravity, bool flat = false)
    {
        var effect = new GameObject(name).AddComponent<ParticleSystem>(); effect.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
        var main = effect.main; main.loop = true; main.playOnAwake = false; main.maxParticles = most; main.simulationSpace = ParticleSystemSimulationSpace.World; main.gravityModifier = gravity; main.startSpeed = 0; var emission = effect.emission; emission.enabled = false; var form = effect.shape; form.enabled = false;
        var fade = effect.colorOverLifetime; fade.enabled = true; var line = new Gradient(); line.SetKeys(new[] { new GradientColorKey(Color.white, 0), new GradientColorKey(Color.white, 1) }, new[] { new GradientAlphaKey(shape == 0 ? 1 : 0, 0), new GradientAlphaKey(1, shape is 1 or 3 ? .05f : .18f), new GradientAlphaKey(shape == 0 ? 1 : .55f, .7f), new GradientAlphaKey(0, 1) }); fade.color = line;
        if (shape is > 0 and not 3) { var grow = effect.sizeOverLifetime; grow.enabled = true; grow.size = new ParticleSystem.MinMaxCurve(1, AnimationCurve.EaseInOut(0, shape == 1 ? .15f : .35f, 1, 1)); }
        else if (shape == 0) { if (!flat) { var spin = effect.rotationOverLifetime; spin.enabled = true; spin.z = new ParticleSystem.MinMaxCurve(-2.5f, 2.5f); var sway = effect.noise; sway.enabled = true; sway.strength = .12f; sway.frequency = .35f; } }
        var look = effect.GetComponent<ParticleSystemRenderer>(); var material = new Material(Resources.Load<Shader>("SmallThings")) { name = name }; material.SetFloat("_Shape", shape); material.SetFloat("_Lift", flat ? .3f : 0); look.sharedMaterial = material; look.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; look.renderMode = flat ? ParticleSystemRenderMode.HorizontalBillboard : ParticleSystemRenderMode.Billboard; if (shape == 0) look.maxParticleSize = .05f;
        if (shape == 3) { look.renderMode = ParticleSystemRenderMode.Stretch; look.lengthScale = 1; look.velocityScale = .022f; look.minParticleSize = .0008f; }
        effect.Play(); return effect;
    }
    static void Puff(ParticleSystem into, Vector3 at, Vector3 going, float size, float life, Color colour) => into.Emit(new ParticleSystem.EmitParams { position = at, velocity = going, startSize = size, startLifetime = life, startColor = colour, rotation = Random.value * 360 }, 1);
    void UpdateParticles(bool inside)
    {
        steam ??= Specks("Steam", 2, 260, -.004f); leaves ??= Specks("Leaves on the wind", 0, 90, 0); fallen ??= Specks("Fallen leaves", 0, 520, 0, true); dust ??= Specks("Dust and spray", 2, 160, 0); splashes ??= Specks("Raindrops landing", 1, 420, 0, true);
        if (frame.fast) { if (steam.particleCount + leaves.particleCount + fallen.particleCount + dust.particleCount + splashes.particleCount > 0) foreach (var p in new[] { steam, leaves, fallen, dust, splashes }) p.Clear(); return; }
        float dt = Mathf.Min(Time.deltaTime, .1f), wind = .25f + frame.wind * .9f; var blow = new Vector3(wind, 0, wind * .35f);
        HotFood(dt); if (inside) { leaves.Clear(); fallen.Clear(); dust.Clear(); splashes.Clear(); return; } if (distance > 170) return;
        float wet = frame.rain;
        // Kitchens let their steam out over the roof.
        if ((steamDue -= dt) <= 0)
        {
            steamDue = .16f;
            foreach (var p in frame.properties)
            {
                if (!p.owned || p.kind is not ("restaurant" or "cafe") || (p.id == frame.focus && IsInteriorView())) continue; var site = RoofSite(p); if (!site || (site.position - target).sqrMagnitude > 85 * 85) continue;
                Puff(steam, Flue(p.id, site) + Random.insideUnitSphere * .12f, new Vector3(0, .75f, 0) + blow * .55f, Random.Range(.9f, 1.7f), Random.Range(2.2f, 3.6f), new(.95f, .96f, .97f, .26f));
            }
        }
        Leaves(dt, wind);
        if ((dustDue -= dt) <= 0)
        {
            dustDue = .08f;
            foreach (var car in cars)
            {
                if (Slim(car) || !car.gameObject.activeInHierarchy || (car.position - target).sqrMagnitude > 60 * 60) continue; var going = Moving(car); if (going < 1.5f || Random.value > Mathf.Clamp01(going / 9)) continue;
                var at = car.position - car.forward * 2.1f + car.right * Random.Range(-.7f, .7f) + Vector3.up * .15f; bool spray = wet > .1f;
                Puff(dust, at, car.forward * going * .12f + Vector3.up * (spray ? .7f : .28f) + blow * .3f, spray ? Random.Range(.5f, .9f) : Random.Range(.6f, 1.2f), spray ? .6f : 1.3f, spray ? new(.8f, .86f, .9f, .24f) : new(.67f, .62f, .53f, .11f));
            }
        }
        if (wet > .05f && distance < 90)
        {
            int many = Mathf.Min(14, Mathf.RoundToInt(wet * 480 * dt + Random.value)); var centre = Vector3.Lerp(target, new(viewCamera.transform.position.x, 0, viewCamera.transform.position.z), .3f); float reach = Mathf.Min(26, 8 + distance * .5f);
            for (int n = 0; n < many; n++) { var at = centre + new Vector3(Random.Range(-reach, reach), 0, Random.Range(-reach, reach)); at.y = walkSurface ? walkSurface.Height(at, .13f) + .015f : .15f; Puff(splashes, at, Vector3.zero, Random.Range(.16f, .34f), .38f, new(.82f, .9f, .95f, .5f)); }
        }
    }
    // A leaf lets go somewhere in a real crown, sways down close to its tree, and then lies on the ground until it slowly fades.
    readonly ParticleSystem.Particle[] leafNow = new ParticleSystem.Particle[90];
    void Leaves(float dt, float wind)
    {
        if ((leafScan -= dt) <= 0) { leafScan = 2; leafTrees.Clear(); foreach (var t in trees) if (t.gameObject.activeSelf && !t.name.Contains("Pine") && !t.name.Contains("Spruce") && (t.position - target).sqrMagnitude < 45 * 45) { leafTrees.Add(t); if (!littered.TryGetValue(t, out var last) || Time.time - last > 70) { littered[t] = Time.time; Litter(t, 9); } } }
        if (leafTrees.Count > 0 && frame.snow < .1f && (leafDue -= dt) <= 0)
        {
            leafDue = Mathf.Lerp(1.1f, .25f, Mathf.Clamp01(frame.wind)) * Mathf.Clamp(6f / leafTrees.Count, .6f, 3); var tree = leafTrees[Random.Range(0, leafTrees.Count)]; if (!Crown(tree, out var crown)) return;
            var at = Under(tree, crown, .5f); at.y = crown.min.y + crown.size.y * Random.Range(.38f, .52f);
            Puff(leaves, at, new(wind * Random.Range(-.02f, .1f), -Random.Range(.75f, 1.1f), wind * Random.Range(-.05f, .05f)), Random.Range(.09f, .15f), 20, Color.Lerp(new(.32f, .45f, .12f, 1), new(.74f, .47f, .13f, 1), Random.value));
        }
        int many = leaves.GetParticles(leafNow); bool landed = false;
        for (int n = 0; n < many; n++)
        {
            var p = leafNow[n].position; float ground = LeafGround(p); if (p.y > ground + .03f) continue;
            fallen.Emit(new ParticleSystem.EmitParams { position = new(p.x, ground + .02f, p.z), velocity = Vector3.zero, startSize = leafNow[n].startSize, startLifetime = Random.Range(60f, 100f), startColor = leafNow[n].startColor, rotation = leafNow[n].rotation }, 1); leafNow[n].remainingLifetime = -1; landed = true;
        }
        if (landed) leaves.SetParticles(leafNow, many);
    }
    readonly Dictionary<Transform, float> littered = new();
    static bool Crown(Transform tree, out Bounds crown)
    {
        crown = default; bool any = false; foreach (var r in tree.GetComponentsInChildren<Renderer>()) { if (any) crown.Encapsulate(r.bounds); else { crown = r.bounds; any = true; } } return any;
    }
    // A place below the branches: around the trunk, never further out than the leaves reach.
    static Vector3 Under(Transform tree, Bounds crown, float reach)
    {
        float round = Random.value * Mathf.PI * 2, out_ = Mathf.Sqrt(Random.value) * reach * Mathf.Min(crown.extents.x, crown.extents.z); return new(tree.position.x + Mathf.Cos(round) * out_, 0, tree.position.z + Mathf.Sin(round) * out_);
    }
    // Lawns are not part of the walking surface, so without a pavement a leaf lies as high as the foot of the nearest tree.
    float LeafGround(Vector3 at)
    {
        float near = 36, foot = .13f; foreach (var t in leafTrees) if (t) { float dx = t.position.x - at.x, dz = t.position.z - at.z, away = dx * dx + dz * dz; if (away < near) { near = away; foot = Mathf.Max(.13f, t.position.y); } }
        return walkSurface ? Mathf.Max(foot, walkSurface.Height(at, foot)) : foot;
    }
    // Leaves that came down earlier, so the ground under a tree is never bare when somebody arrives.
    void Litter(Transform tree, int many)
    {
        if (frame.snow > .1f || !Crown(tree, out var crown)) return;
        for (int n = 0; n < many; n++) { var at = Under(tree, crown, .85f); at.y = LeafGround(at) + .02f; Puff(fallen, at, Vector3.zero, Random.Range(.09f, .15f), Random.Range(45f, 110f), Color.Lerp(new(.36f, .42f, .12f, 1), new(.70f, .42f, .12f, 1), Random.value)); }
    }
    readonly Dictionary<Transform, (Vector3 at, float time)> lastSeen = new();
    float Moving(Transform car) { var before = lastSeen.TryGetValue(car, out var b) ? b : (car.position, Time.time - 1); lastSeen[car] = (car.position, Time.time); return (car.position - before.Item1).magnitude / Mathf.Max(.02f, Time.time - before.Item2); }
    readonly Dictionary<string, (Transform site, Vector3 at)> flues = new();
    // The highest solid point of the back half of the roof is the extractor or chimney.
    Vector3 Flue(string id, Transform site)
    {
        if (flues.TryGetValue(id, out var known) && known.site == site) return known.at; var best = site.position + Vector3.up * 7; float high = 0;
        foreach (var filter in site.GetComponentsInChildren<MeshFilter>())
        {
            if (!filter.sharedMesh || !filter.sharedMesh.isReadable || filter.name.Contains("Parasol") || filter.name.ToLowerInvariant().Contains("sign")) continue;
            foreach (var v in filter.sharedMesh.vertices) { var local = site.InverseTransformPoint(filter.transform.TransformPoint(v)); if (local.z > 3 && local.y > high) { high = local.y; best = site.TransformPoint(local); } }
        }
        flues[id] = (site, best); return best;
    }
    // A thin curl of steam over plates that were just served.
    void HotFood(float dt)
    {
        if ((plateDue -= dt) > 0) return; plateDue = .22f; var eye = viewCamera.transform.position;
        void Serve(BusinessCustomer[] guests, Dictionary<string, GameObject> sets)
        {
            foreach (var guest in guests ?? System.Array.Empty<BusinessCustomer>()) if (guest.state == "eating" && guest.table != null && sets.TryGetValue(guest.table, out var set) && set && (set.transform.position - eye).sqrMagnitude < 38 * 38)
                Puff(steam, set.transform.TransformPoint(new(Random.Range(-.32f, .32f), 1.4f, Random.Range(-.4f, .4f))), new(Random.Range(-.03f, .03f), .26f, 0), Random.Range(.1f, .22f), Random.Range(1, 1.8f), new(1, 1, 1, .3f));
        }
        if (IsInteriorView()) Serve(frame.customers, tables); else foreach (var state in frame.frontages ?? System.Array.Empty<BusinessContents>()) if (roofs.TryGetValue(state.id, out var roof)) Serve(state.roof?.customers, roof.tables);
    }
    // Which way the sea runs: along the coast, squeezed between and curling round everything that stands in it.
    void MapCurrents()
    {
        const int w = 160, h = 80; const float left = -260, low = 290, wide = 480, deep = 200; float cell = wide / w; var stream = new float[w * h]; var solid = new int[w * h]; var values = new List<float> { 0 };
        for (int z = 0; z < h; z++) for (int x = 0; x < w; x++) { float px = left + (x + .5f) * cell, pz = low + (z + .5f) * deep / h, shore = SeaShore(px); stream[z * w + x] = Mathf.Max(0, pz - shore); if (pz <= shore) solid[z * w + x] = 1; }
        values.Add(0); int id = 2;
        foreach (var r in sharedCity.GetComponentsInChildren<Renderer>(true))
        {
            var b = r.bounds; if (b.center.z < 300 || b.center.z > low + deep || b.size.x > 120 || b.size.z > 120 || b.size.x * b.size.z < 3 || b.min.y > .6f || b.max.y < -.1f || r.transform.parent && boats.Any(t => r.transform.IsChildOf(t)) || r.name.Contains("water")) continue;
            float sum = 0; int many = 0; int x0 = Mathf.Max(0, (int)((b.min.x - left) / cell)), x1 = Mathf.Min(w - 1, (int)((b.max.x - left) / cell)), z0 = Mathf.Max(0, (int)((b.min.z - low) / deep * h)), z1 = Mathf.Min(h - 1, (int)((b.max.z - low) / deep * h));
            for (int z = z0; z <= z1; z++) for (int x = x0; x <= x1; x++) { int k = z * w + x; if (solid[k] == 1) { sum = 0; many = 0; z = z1 + 1; break; } if (solid[k] == 0) { sum += stream[k]; many++; } }
            float level = many > 0 ? sum / many : 0; for (int z = z0; z <= z1; z++) for (int x = x0; x <= x1; x++) { int k = z * w + x; if (solid[k] == 0) { solid[k] = id; stream[k] = level; } } if (++id > 400) break;
        }
        for (int pass = 0; pass < 260; pass++) for (int z = 1; z < h - 1; z++) for (int x = 1; x < w - 1; x++) { int k = z * w + x; if (solid[k] != 0) continue; stream[k] += ((stream[k - 1] + stream[k + 1] + stream[k - w] + stream[k + w]) * .25f - stream[k]) * 1.6f; }
        var pixels = new Color32[w * h]; float unit = cell; for (int z = 0; z < h; z++) for (int x = 0; x < w; x++)
        {
            int a = z * w + Mathf.Max(0, x - 1), b = z * w + Mathf.Min(w - 1, x + 1), c = Mathf.Max(0, z - 1) * w + x, d = Mathf.Min(h - 1, z + 1) * w + x; float vx = (stream[d] - stream[c]) / (2 * deep / h), vz = -(stream[b] - stream[a]) / (2 * unit);
            float slow = solid[z * w + x] != 0 ? .1f : 1; pixels[z * w + x] = new Color32((byte)Mathf.Clamp((vx * slow * .55f + 2) * 63.75f, 0, 255), (byte)Mathf.Clamp((vz * slow * .55f + 2) * 63.75f, 0, 255), 0, 255);
        }
        var map = new Texture2D(w, h, TextureFormat.RGBA32, false, true) { name = "Sea currents", wrapMode = TextureWrapMode.Clamp }; map.SetPixels32(pixels); map.Apply(false, true); Shader.SetGlobalTexture("_SeaFlow", map); Shader.SetGlobalVector("_SeaFlowArea", new(left, low, wide, deep));
    }
}
