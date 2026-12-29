using System.Collections.Generic;
using UnityEngine;

// Movement recorded from real people (CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu), cut and packed by tools/build-motion.py.
// A frame is 45 numbers: hips 0-2, turns of the hips 3-6, chest 7-10 and head 11-14, then the directions of the limbs in pairs, left first:
// thighs 15, shins 21, upper arms 27, forearms 33, feet 39. Left is -x and ahead is +z.
public static class PeopleMotion
{
    public const int Size = 45;
    public sealed class Clip { public string name; public int frames, start; public float speed; public bool once; public float Seconds => frames / 30f; }
    static Dictionary<string, Clip> clips; static short[] data;
    // Feet flat on the ground, taken from somebody standing still.
    public static readonly Vector3[] Flat = new Vector3[2];

    public static Clip Get(string name)
    {
        if (clips == null) Load();
        return clips.TryGetValue(name, out var clip) ? clip : null;
    }
    static void Load()
    {
        clips = new(); var bytes = Resources.Load<TextAsset>("PeopleMotion").bytes; int at = 4, count = System.BitConverter.ToInt32(bytes, at); at += 8; int start = 0;
        for (int n = 0; n < count; n++)
        {
            int length = bytes[at++]; var clip = new Clip { name = System.Text.Encoding.ASCII.GetString(bytes, at, length), start = start }; at += length;
            clip.frames = System.BitConverter.ToInt32(bytes, at); clip.speed = System.BitConverter.ToSingle(bytes, at + 4); clip.once = bytes[at + 8] != 0; at += 9;
            clips[clip.name] = clip; start += clip.frames * Size;
        }
        data = new short[start]; System.Buffer.BlockCopy(bytes, at, data, 0, start * 2);
        var still = clips["idle1"];
        for (int side = 0; side < 2; side++) { var sum = Vector3.zero; for (int f = 0; f < still.frames; f++) for (int a = 0; a < 3; a++) sum[a] += data[still.start + f * Size + 39 + side * 3 + a]; Flat[side] = sum.normalized; }
    }
    public static void Read(Clip clip, float seconds, float[] into, bool upperOnly = false)
    {
        float f = clip.once ? Mathf.Clamp(seconds * 30, 0, clip.frames - 1.001f) : Mathf.Repeat(seconds * 30, clip.frames); int a = Mathf.Min((int)f, clip.frames - 1), b = (a + 1) % clip.frames; float t = f - a;
        a = clip.start + a * Size; b = clip.start + b * Size;
        for (int n = upperOnly ? 7 : 0; n < Size; n++) { if (upperOnly && (n >= 15 && n < 27 || n >= 39)) continue; into[n] = Mathf.Lerp(data[a + n], data[b + n], t) / 8192f; }
    }
    public static Vector3 Vector(float[] pose, int at) => new(pose[at], pose[at + 1], pose[at + 2]);
    public static Quaternion Turn(float[] pose, int at) => new Quaternion(pose[at], pose[at + 1], pose[at + 2], pose[at + 3]).normalized;
}
