using System;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;

// Photographed skies for day, evening, rain and night, the light each of them gives, and lamps and headlights after dark.
public sealed partial class BusinessGameBridge
{
    [Serializable] class SkyInfo { public string name; public float sunU, sunHeight; public float[] horizon, light; }
    [Serializable] class SkyBook { public SkyInfo[] skies; }
    SkyBook skyBook; Material skyPhoto; Texture2D skyNow, skyBefore; string skyShown = ""; float skyMix = 1; Material plainSky; bool skyUsed;
    void ReleaseSky() { if (skyUsed && plainSky) RenderSettings.skybox = plainSky; skyUsed = false; if (skyNow) Destroy(skyNow); if (skyBefore) Destroy(skyBefore); if (skyPhoto) Destroy(skyPhoto); skyNow = skyBefore = null; skyPhoto = null; skyShown = ""; skyLightKey = null; }
    string WantedSky() => WantedCover() > .3f && !frame.night ? "rain" : frame.night ? frame.hours is >= 17 and < 20.6f or >= 5 and < 7.5f ? "evening" : "night" : frame.hours >= 17.2f ? "evening" : "day";
    string skyLightKey; float SkyBright(string sky) => sky switch { "day" => .62f, "evening" => frame.night ? .34f : .6f, "rain" => .62f, _ => .055f };
    void UpdateSky()
    {
        if (!skyPhoto)
        {
            skyBook = JsonUtility.FromJson<SkyBook>(Resources.Load<TextAsset>("Skies").text); skyPhoto = new Material(Resources.Load<Shader>("SkyPhoto")) { name = "Photographed sky" };
            plainSky = RenderSettings.skybox; RenderSettings.skybox = skyPhoto; skyUsed = true;
        }
        string wanted = WantedSky();
        if (wanted != skyShown && skyMix >= 1)
        {
            var info = Array.Find(skyBook.skies, s => s.name == wanted); var picture = new Texture2D(2, 2, TextureFormat.RGB24, false, true) { name = "Sky " + wanted };
            picture.LoadImage(Resources.Load<TextAsset>("Sky-" + wanted + ".jpg").bytes, true); picture.wrapModeU = TextureWrapMode.Repeat; picture.wrapModeV = TextureWrapMode.Clamp;
            if (skyBefore) Destroy(skyBefore); skyBefore = skyNow; skyNow = picture; if (skyBefore) { skyPhoto.SetTexture("_From", skyBefore); skyPhoto.SetVector("_FromView", skyPhoto.GetVector("_ToView")); }
            // Turned so that the sun in the photograph stands where the game's sun shines from.
            var sun = -lighting.sun.transform.forward; float turn = info.sunU - Mathf.Atan2(sun.x, sun.z) / (2 * Mathf.PI);
            skyPhoto.SetTexture("_To", skyNow); skyPhoto.SetVector("_ToView", new(turn, SkyBright(wanted))); skyMix = skyShown == "" ? 1 : 0; skyShown = wanted;
        }
        // Evening fades towards night in the same photograph; the light on everything follows each change once.
        var view = skyPhoto.GetVector("_ToView"); view.y = Mathf.MoveTowards(view.y, SkyBright(skyShown), Time.unscaledDeltaTime * .15f); skyPhoto.SetVector("_ToView", view);
        string key = skyShown + frame.night + Mathf.RoundToInt(cloudCover * 8);
        if (key != skyLightKey)
        {
            skyLightKey = key; var info = Array.Find(skyBook.skies, s => s.name == skyShown); float bright = SkyBright(skyShown); SkyLight(info, view.x);
            var rim = new Color(info.horizon[0], info.horizon[1], info.horizon[2]) * bright; RenderSettings.fogColor = Color.Lerp(frame.night ? new Color(.33f, .38f, .45f) * .8f : new Color(.68f, .77f, .8f), new Color(Mathf.Min(rim.r, .9f), Mathf.Min(rim.g, .9f), Mathf.Min(rim.b, .9f)), .35f);
        }
        if (skyMix < 1) skyMix = Mathf.Min(1, skyMix + Time.unscaledDeltaTime / 2.5f); skyPhoto.SetFloat("_SkyMix", Mathf.SmoothStep(0, 1, skyMix));
    }
    // Shade takes its colour from the part of the sky it faces. As strong as the even light used before, so rooms and streets keep their brightness.
    void SkyLight(SkyInfo info, float turn)
    {
        var plain = new SphericalHarmonicsL2(); var even = frame.night ? new Color(.46f, .56f, .74f) : Color.Lerp(new Color(.51f, .57f, .62f), new Color(.62f, .67f, .72f), cloudCover); plain.AddAmbientLight(even);
        var photo = new SphericalHarmonicsL2(); var way = new Vector3[26]; int n = 0; for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) if (x != 0 || y != 0 || z != 0) way[n++] = new Vector3(x, y, z).normalized;
        float c = Mathf.Cos(turn * 2 * Mathf.PI), s = Mathf.Sin(turn * 2 * Mathf.PI);
        foreach (var d in way)
        {
            float x = d.x * c + d.z * s, z = d.z * c - d.x * s, y = d.y; var b = new[] { .282095f, .488603f * y, .488603f * z, .488603f * x, 1.092548f * x * y, 1.092548f * y * z, .315392f * (3 * z * z - 1), 1.092548f * x * z, .546274f * (x * x - y * y) };
            float Sum(int from) { float sum = 0; for (int k = 0; k < 9; k++) sum += info.light[from + k] * b[k]; return Mathf.Max(0, sum); }
            photo.AddDirectionalLight(d, new Color(Sum(0), Sum(9), Sum(18)), 1f / way.Length);
        }
        var side = new[] { Vector3.up, Vector3.forward, Vector3.back, Vector3.left, Vector3.right, Vector3.down }; var seen = new Color[6]; photo.Evaluate(side, seen); var plainSeen = new Color[6]; plain.Evaluate(side, plainSeen);
        float Bright(Color[] all) => all.Take(5).Sum(k => k.r * .25f + k.g * .6f + k.b * .15f); float scale = Bright(plainSeen) / Mathf.Max(.001f, Bright(seen));
        for (int rgb = 0; rgb < 3; rgb++) for (int k = 0; k < 9; k++) plain[rgb, k] = frame.night ? plain[rgb, k] * 1.15f + photo[rgb, k] * scale * .25f : plain[rgb, k] * .4f + photo[rgb, k] * scale * .6f;
        RenderSettings.ambientProbe = plain;
    }

    // ---- lamps and headlights
    Matrix4x4[] lampCones, lampPools, lampHalos; Vector3[] lampAt; System.Collections.Generic.List<StreetItems.Tile> lampOwner; readonly Matrix4x4[] nearCones = new Matrix4x4[160], nearPools = new Matrix4x4[160], nearHalos = new Matrix4x4[160]; Material coneLight, poolLight, haloLight, headLight, tailLight, brakeLight, redPool; readonly Matrix4x4[] nearTails = new Matrix4x4[160], nearBrakes = new Matrix4x4[160], nearReds = new Matrix4x4[80]; Mesh coneMesh, discMesh;
    void FindLamps()
    {
        coneMesh = new Mesh { name = "Cone of light" }; const int sides = 24; var points = new Vector3[(sides + 1) * 2]; var normals = new Vector3[points.Length]; var uv = new Vector2[points.Length]; var faces = new int[sides * 6];
        for (int i = 0; i <= sides; i++) { float a = i * Mathf.PI * 2 / sides; var out_ = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)); points[i * 2] = out_ * .07f; points[i * 2 + 1] = out_ + Vector3.down; normals[i * 2] = normals[i * 2 + 1] = out_; uv[i * 2 + 1] = Vector2.up; }
        for (int i = 0; i < sides; i++) { int a = i * 2, f = i * 6; faces[f] = a; faces[f + 1] = a + 1; faces[f + 2] = a + 2; faces[f + 3] = a + 2; faces[f + 4] = a + 1; faces[f + 5] = a + 3; }
        coneMesh.vertices = points; coneMesh.normals = normals; coneMesh.uv = uv; coneMesh.triangles = faces; coneMesh.RecalculateBounds();
        discMesh = new Mesh { name = "Pool of light", vertices = new Vector3[] { new(-1, 0, -1), new(1, 0, -1), new(1, 0, 1), new(-1, 0, 1) }, uv = new Vector2[] { new(0, 0), new(1, 0), new(1, 1), new(0, 1) }, triangles = new[] { 0, 2, 1, 0, 3, 2 } }; discMesh.RecalculateNormals();
        Material Light(string name, Color colour, int kind) { var m = new Material(Resources.Load<Shader>("LampLight")) { name = name, enableInstancing = true }; m.SetColor("_Colour", colour); m.SetFloat("_Kind", kind); return m; }
        coneLight = Light("Lamp cone", new(.60f, .42f, .22f), 0); poolLight = Light("Lamp pool", new(.50f, .35f, .18f), 1); haloLight = Light("Lamp halo", new(1.5f, 1.05f, .55f), 2); headLight = Light("Headlight cone", new(.42f, .43f, .42f), 0); tailLight = Light("Tail light", Color.red, 2); brakeLight = Light("Brake light", Color.red, 2); redPool = Light("Brake light on the road", Color.red, 1);
        // Every lamp of the street furniture gives its light where its glass is. The seafront lamps have two globes; one glow between them is enough.
        var found = new System.Collections.Generic.List<Vector3>(); lampOwner = new System.Collections.Generic.List<StreetItems.Tile>();
        foreach (var items in sharedCity.GetComponentsInChildren<StreetItems>(true)) foreach (var (name, glass) in new[] { ("RoadLamp", new Vector3(-.89f, 4.55f, 0)), ("TownLamp", new Vector3(0, 3.02f, 0)), ("SeafrontLamp", new Vector3(0, 4.5f, 0)) })
            { int kind = items.KindOf(name); foreach (var tile in items.tiles) if (tile.kind == kind) foreach (var place in tile.Matrices()) { found.Add(place.MultiplyPoint3x4(glass)); lampOwner.Add(tile); } }
        lampAt = found.ToArray();
        lampCones = lampAt.Select(p => Matrix4x4.TRS(p, Quaternion.identity, new(p.y * .5f, p.y - .17f, p.y * .5f))).ToArray(); lampPools = lampAt.Select(p => Matrix4x4.TRS(new(p.x, p.z > 283 && p.z < 289 ? .43f : .22f, p.z), Quaternion.identity, new(p.y * 1.45f, 1, p.y * 1.45f))).ToArray(); lampHalos = lampAt.Select(p => Matrix4x4.TRS(p, Quaternion.identity, Vector3.one * .95f)).ToArray();
    }
    void DrawLamps()
    {
        if (nightLevel < .01f || !sharedCity) return; if (lampAt == null) FindLamps();
        // Lamps come up over a second or two instead of all at once.
        coneLight.SetColor("_Colour", new Color(.60f, .42f, .22f) * nightLevel); poolLight.SetColor("_Colour", new Color(.50f, .35f, .18f) * nightLevel); haloLight.SetColor("_Colour", new Color(1.5f, 1.05f, .55f) * nightLevel); headLight.SetColor("_Colour", new Color(.42f, .43f, .42f) * nightLevel);
        tailLight.SetColor("_Colour", new Color(.75f, .05f, .03f) * nightLevel); brakeLight.SetColor("_Colour", new Color(2.4f, .16f, .08f) * nightLevel); redPool.SetColor("_Colour", new Color(.30f, .02f, .012f) * nightLevel);
        if (lanternGlass) lanternGlass.SetColor("_EmissionColor", new Color(1.9f, 1.2f, .5f) * nightLevel);
        var eye = viewCamera.transform.position; int count = 0; void Send(Material look, Mesh shape, Matrix4x4[] all, int many) { if (many > 0) Graphics.RenderMeshInstanced(new RenderParams(look) { camera = viewCamera, worldBounds = new Bounds(eye, Vector3.one * 400), shadowCastingMode = ShadowCastingMode.Off }, shape, 0, all, many); }
        for (int n = 0; n < lampAt.Length && count < nearCones.Length; n++) { float x = lampAt[n].x - eye.x, z = lampAt[n].z - eye.z, y = eye.y; if (x * x + y * y + z * z > 150 * 150 || !lampOwner[n].Shown || !InFrustum(lampAt[n], 8)) continue; nearCones[count] = lampCones[n]; nearPools[count] = lampPools[n]; nearHalos[count++] = lampHalos[n]; }
        Send(coneLight, coneMesh, nearCones, count); Send(poolLight, discMesh, nearPools, count); Send(haloLight, discMesh, nearHalos, count);
        if (lanternHalos.Length > 0 && (lanternHalos[0].GetColumn(3) - (Vector4)eye).sqrMagnitude < 260 * 260) { Send(poolLight, discMesh, lanternPools, lanternPools.Length); Send(haloLight, discMesh, lanternHalos, lanternHalos.Length); }
        int beams = 0, tails = 0, brakes = 0, reds = 0;
        for (int c = 0; c < cars.Count; c++)
        {
            var car = cars[c];
            if (!car.gameObject.activeInHierarchy || (car.position - eye).sqrMagnitude > 120 * 120 || !InFrustum(car.position, 11)) continue; var size = ShowingOf(car); bool stopping = carBrakes[c], slim = Slim(car); float wide = slim ? 0 : 1;
            for (int side = -1; side <= 1; side += 2) { if (tails >= nearTails.Length || brakes >= nearBrakes.Length) break; var glow = Matrix4x4.TRS(car.position + car.forward * (size.back - .04f) + car.right * side * .66f * wide + Vector3.up * (slim ? .8f : .74f), Quaternion.identity, Vector3.one * (stopping ? .5f : .34f)); if (stopping) nearBrakes[brakes++] = glow; else nearTails[tails++] = glow; if (slim) break; }
            if (stopping && reds < nearReds.Length) nearReds[reds++] = Matrix4x4.TRS(car.position + car.forward * (size.back - 1.3f) + Vector3.up * .06f, car.rotation, new(1.7f, 1, 2.1f));
            for (int side = -1; side <= 1; side += 2) { if (beams >= nearCones.Length) break; nearCones[beams] = Matrix4x4.TRS(car.TransformPoint(new Vector3(side * .62f * wide / car.lossyScale.x, (slim ? .86f : .68f) / car.lossyScale.y, (size.front - .2f) / car.lossyScale.z)), car.rotation * Quaternion.Euler(-93, 0, 0), new(1.1f, 6.5f, .55f)); nearPools[beams] = Matrix4x4.TRS(car.position + car.forward * (size.front + 3.6f) + car.right * side * .5f * wide + Vector3.up * .06f, car.rotation, new(slim ? 1f : 1.5f, 1, 3.6f)); beams++; if (slim) break; }
        }
        Send(headLight, coneMesh, nearCones, beams); Send(poolLight, discMesh, nearPools, beams); Send(tailLight, discMesh, nearTails, tails); Send(brakeLight, discMesh, nearBrakes, brakes); Send(redPool, discMesh, nearReds, reds);
    }
}
