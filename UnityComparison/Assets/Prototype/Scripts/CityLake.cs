using System;
using UnityEngine;

// What moves the lake: the waterfall pushes the water out, it turns along the banks and comes back in two wide eddies.
// And what the player hears: how near the camera is to everything in the city that makes a sound.
public sealed partial class BusinessGameBridge
{
    // The flow map: red and green are the current in metres a second, blue is how much foam it still carries.
    void MapLake()
    {
        Shader.SetGlobalVector("_LakeFlowArea", Vector4.zero); if (!LakeSheet) return; var mesh = LakeSheet.GetComponent<MeshFilter>().sharedMesh; if (!mesh || !mesh.isReadable) return;
        var box = LakeSheet.bounds; const int w = 128; float cell = box.size.x / w; int h = Mathf.Clamp(Mathf.CeilToInt(box.size.z / cell), 8, 256); var water = new bool[w * h];
        var points = mesh.vertices; var deep = mesh.uv; var faces = mesh.triangles; var place = LakeSheet.transform.localToWorldMatrix; float left = box.min.x, low = box.min.z;
        for (int f = 0; f < faces.Length; f += 3)
        {
            Vector3 a = place.MultiplyPoint3x4(points[faces[f]]), b = place.MultiplyPoint3x4(points[faces[f + 1]]), c = place.MultiplyPoint3x4(points[faces[f + 2]]); float da = deep[faces[f]].x, db = deep[faces[f + 1]].x, dc = deep[faces[f + 2]].x;
            if (Mathf.Max(da, db, dc) < .08f) continue; float area = (b.x - a.x) * (c.z - a.z) - (c.x - a.x) * (b.z - a.z); if (Mathf.Abs(area) < 1e-6f) continue;
            int x0 = Mathf.Max(0, (int)((Mathf.Min(a.x, b.x, c.x) - left) / cell - .5f)), x1 = Mathf.Min(w - 1, (int)((Mathf.Max(a.x, b.x, c.x) - left) / cell + .5f)), z0 = Mathf.Max(0, (int)((Mathf.Min(a.z, b.z, c.z) - low) / cell - .5f)), z1 = Mathf.Min(h - 1, (int)((Mathf.Max(a.z, b.z, c.z) - low) / cell + .5f));
            for (int z = z0; z <= z1; z++) for (int x = x0; x <= x1; x++)
            {
                float px = left + (x + .5f) * cell, pz = low + (z + .5f) * cell, v = ((px - a.x) * (c.z - a.z) - (c.x - a.x) * (pz - a.z)) / area, u = ((b.x - a.x) * (pz - a.z) - (px - a.x) * (b.z - a.z)) / area;
                if (u >= -.01f && v >= -.01f && u + v <= 1.01f && da + (db - da) * v + (dc - da) * u > .08f) water[z * w + x] = true;
            }
        }
        // Water neither appears nor vanishes, so its paths are the level lines of one height field that is flat along every bank.
        // The falling water sets it turning: one way on the left of the jet, the other way on the right.
        var stream = new float[w * h]; var turning = new float[w * h]; var foot = FallPlace(8, FallMiddle(8), 0); var away = new Vector2(-FallUp.x, -FallUp.y);
        for (int k = 0; k < stream.Length; k++) { float dx = left + (k % w + .5f) * cell - foot.x, dz = low + (k / w + .5f) * cell - foot.z, on = dx * away.x + dz * away.y, off = dx * FallSide.x + dz * FallSide.y, wide = 9 + Mathf.Max(0, on) * .16f; turning[k] = on < -4 ? 0 : off / wide * Mathf.Exp(-off * off / (2 * wide * wide)) * Mathf.Exp(-Mathf.Max(0, on) / 75) * 9 / wide; }
        for (int pass = 0; pass < 260; pass++) for (int z = 1; z < h - 1; z++) for (int x = 1; x < w - 1; x++) { int k = z * w + x; if (water[k]) stream[k] += ((stream[k - 1] + stream[k + 1] + stream[k - w] + stream[k + w] - turning[k] * cell * cell) * .25f - stream[k]) * 1.85f; }
        var current = new Vector2[w * h]; float fastest = .001f, forward = 0;
        for (int z = 1; z < h - 1; z++) for (int x = 1; x < w - 1; x++)
        {
            int k = z * w + x; if (!water[k]) continue; var v = new Vector2(stream[k + w] - stream[k - w], stream[k - 1] - stream[k + 1]) / (2 * cell); current[k] = v; fastest = Mathf.Max(fastest, v.magnitude);
            float dx = left + (x + .5f) * cell - foot.x, dz = low + (z + .5f) * cell - foot.z, on = dx * away.x + dz * away.y; if (on > 5 && on < 40 && Mathf.Abs(dx * FallSide.x + dz * FallSide.y) < 6) forward += Vector2.Dot(v, away);
        }
        float scale = (forward < 0 ? -1.5f : 1.5f) / fastest; for (int k = 0; k < current.Length; k++) current[k] *= scale;
        // Foam starts where the water lands, rides along and slowly dissolves.
        var foam = new float[w * h]; var next = new float[w * h]; float Foam(float x, float z) { int i = Mathf.Clamp((int)x, 0, w - 2), j = Mathf.Clamp((int)z, 0, h - 2), k = j * w + i; float s = Mathf.Clamp01(x - i), t = Mathf.Clamp01(z - j); return Mathf.Lerp(Mathf.Lerp(foam[k], foam[k + 1], s), Mathf.Lerp(foam[k + w], foam[k + w + 1], s), t); }
        for (int pass = 0; pass < 110; pass++)
        {
            for (int z = 0; z < h; z++) for (int x = 0; x < w; x++)
            {
                int k = z * w + x; if (!water[k]) { next[k] = 0; continue; } float dx = left + (x + .5f) * cell - foot.x, dz = low + (z + .5f) * cell - foot.z; var back = current[k] * (1.1f / cell);
                next[k] = Mathf.Max(Foam(x - back.x, z - back.y) * .985f, 1 - Mathf.InverseLerp(8, 19, Mathf.Sqrt(dx * dx + dz * dz)));
            }
            (foam, next) = (next, foam);
        }
        var pixels = new Color32[w * h]; byte Part(float v) => (byte)Mathf.Clamp(Mathf.RoundToInt(v * 63.5f + 127.5f), 0, 255);
        for (int k = 0; k < pixels.Length; k++) pixels[k] = new Color32(Part(current[k].x), Part(current[k].y), (byte)(255 * Mathf.Clamp01(foam[k])), 255);
        var map = new Texture2D(w, h, TextureFormat.RGBA32, false, true) { name = "Lake currents", wrapMode = TextureWrapMode.Clamp }; map.SetPixels32(pixels); map.Apply(false, true);
        Shader.SetGlobalTexture("_LakeFlow", map); Shader.SetGlobalVector("_LakeFlowArea", new(left, low, box.size.x, h * cell));
    }

    // The light of the open sky, worked out beforehand by Editor/CityBake.cs. An opened mall hall is lit by its own lamps.
    void LoadShade()
    {
        var map = Resources.Load<Texture2D>("CityShade"); var area = Resources.Load<TextAsset>("CityShadeArea"); Shader.SetGlobalVector("_CityShadeArea", Vector4.zero); if (!map || !area) return;
        var part = area.text.Split(' '); float Read(int n) => float.Parse(part[n], System.Globalization.CultureInfo.InvariantCulture); Shader.SetGlobalTexture("_CityShade", map); Shader.SetGlobalVector("_CityShadeArea", new Vector4(Read(0), Read(1), Read(2), 1));
    }

    [Serializable] sealed class CitySound { public string type = "sound"; public float sea, surf, fall, road, green, wind, rain, night, inside, motor; }
    readonly CitySound heard = new(); float hearDue;
    static float Near(float away, float reach) => 1 / (1 + away * away / (reach * reach));
    // The browser makes the sounds; the city only says what is near the camera, five times a second.
    void HearCity()
    {
        if ((hearDue -= Time.unscaledDeltaTime) > 0) return; hearDue = .2f; var ear = viewCamera.transform.position; bool inside = IsInteriorView(); var h = heard;
        h.inside = inside ? 1 : 0; h.night = frame.night ? 1 : 0; h.rain = Mathf.Clamp01(frame.rain); h.wind = Mathf.Clamp01(frame.wind * .5f + Mathf.InverseLerp(25, 220, ear.y) * .6f);
        float shore = Mathf.Max(0, SeaShore(ear.x) - ear.z); h.sea = Near(Mathf.Sqrt(shore * shore + ear.y * ear.y), 38);
        // The same clock as the waves on the sand (Shoreline.hlsl), so each one is heard as it runs up.
        float turn = Time.timeSinceLevelLoad / 8 + .17f * Mathf.Sin(ear.x * .031f) + .06f * Mathf.Sin(ear.x * .13f + 1.7f), f = turn - Mathf.Floor(turn); h.surf = f < .32f ? Mathf.Sin(f / .32f * 1.5708f) : 1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.36f, 1, f));
        h.fall = 0; if (fallFeet != null) foreach (var foot in fallFeet) h.fall = Mathf.Max(h.fall, Near(Vector3.Distance(ear, foot), 48));
        float road = 0, motor = 0; foreach (var car in cars) if (car.gameObject.activeInHierarchy) { float d = (car.position - ear).sqrMagnitude; if (d > 8100) continue; d = Mathf.Sqrt(d); if (car.name.StartsWith("Road traffic bicycle")) continue; if (car.name.StartsWith("Road traffic motorbike")) motor = Mathf.Max(motor, Near(d, 8)); else road += Near(d, 15); }
        h.road = Mathf.Clamp01(road * .4f); h.motor = motor;
        float leaves = 0; if (ear.y < 90) foreach (var t in trees) if (t.gameObject.activeSelf) leaves += Near((t.position - ear).magnitude, 13); float wild = LakeSheet ? Near(Mathf.Sqrt(LakeSheet.bounds.SqrDistance(ear)), 45) : 0; h.green = Mathf.Clamp01(Mathf.Max(leaves * .3f, wild));
#if UNITY_WEBGL && !UNITY_EDITOR
        BusinessUnityEvent(JsonUtility.ToJson(h));
#endif
    }
}
