using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using GLTFast;
using UnityEngine;

[Serializable] public class BusinessPerson { public string id; public float height; }

// The same 100 covered-outfit characters used by the original browser game.
// Load only the people currently needed, with shared assets and a bounded idle cache.
public sealed class BusinessCast : MonoBehaviour
{
    sealed class Entry { public Task<GltfImport> task; public int users; public float used; }
    static readonly Dictionary<string, Entry> cache = new();
    // Two downloads at a time. A plain counter, because a semaphore's waiters never wake up in a browser (it has no threads).
    static int downloading;
    // The adult customers of the cast and their heights, for walkers and for whoever would otherwise be somebody's double.
    static readonly (string id, float height)[] Adults = { ("amira", 1.62f), ("noah", 1.82f), ("sofia", 1.6f), ("daniel", 1.84f), ("mei", 1.75f), ("marcus", 1.83f), ("elena", 1.71f), ("ravi", 1.73f), ("rose", 1.61f), ("tom", 1.88f), ("nina", 1.72f), ("leo", 1.79f), ("iris", 1.61f), ("omar", 1.79f), ("grace", 1.65f), ("aisha", 1.78f), ("ethan", 1.78f), ("leila", 1.64f), ("victor", 1.85f), ("chloe", 1.74f), ("samir", 1.78f), ("lucia", 1.73f), ("henry", 1.79f), ("yuna", 1.61f), ("isaac", 1.79f), ("freya", 1.66f), ("dev", 1.82f), ("zara", 1.63f), ("felix", 1.75f), ("amal", 1.72f), ("oscar", 1.72f), ("julia", 1.73f), ("kenji", 1.79f), ("ada", 1.67f), ("leon", 1.87f), ("helen", 1.63f), ("peter", 1.77f), ("farah", 1.68f), ("andre", 1.88f), ("lina", 1.65f), ("hugo", 1.74f), ("maria", 1.64f), ("yusuf", 1.72f), ("olivia", 1.68f), ("nathan", 1.84f), ("bea", 1.7f), ("arjun", 1.86f), ("sara", 1.67f), ("george", 1.82f), ("layla", 1.62f) };
    static readonly (string id, float height)[] Team = { ("theo", 1.85f), ("maya", 1.78f), ("lucas", 1.85f), ("hana", 1.74f), ("ben", 1.86f), ("eva", 1.6f), ("adam", 1.79f), ("fatima", 1.68f), ("louis", 1.85f), ("alice", 1.63f), ("idris", 1.82f), ("milan", 1.87f), ("anika", 1.6f), ("jack", 1.86f), ("clara", 1.71f), ("alex", 1.83f), ("priya", 1.63f), ("mateo", 1.72f), ("tessa", 1.76f), ("elias", 1.84f) };
    public static BusinessPerson Named(string id) { foreach (var p in Team) if (p.id == id) return new BusinessPerson { id = p.id, height = p.height }; return null; }
    public static BusinessPerson Staffer(int seed) { var p = Team[(seed & 0xffff) * 3 % Team.Length]; return new BusinessPerson { id = p.id, height = p.height }; }
    static readonly Dictionary<string, int> present = new();
    static BusinessPerson Unique(BusinessPerson person)
    {
        if (!present.ContainsKey(person.id)) return person;
        var pool = Adults; int from = Array.FindIndex(pool, a => a.id == person.id); if (from < 0) { pool = Team; from = Array.FindIndex(pool, a => a.id == person.id); } if (from < 0) return person;
        for (int n = 1; n < pool.Length; n++) { var other = pool[(from + n * 7) % pool.Length]; if (!present.ContainsKey(other.id)) return new BusinessPerson { id = other.id, height = other.height }; }
        return person;
    }
    // With plenty of people already loaded and out of sight, one of them comes back in. Loading somebody new for every guest would stall a busy room.
    static BusinessPerson AtHand(BusinessPerson person)
    {
        if (cache.ContainsKey(person.id)) return person; var pool = Array.Exists(Adults, a => a.id == person.id) ? Adults : Array.Exists(Team, a => a.id == person.id) ? Team : null; if (pool == null) return person;
        var idle = cache.Where(c => c.Value.users == 0 && c.Value.task.Status == TaskStatus.RanToCompletion && c.Value.task.Result != null && !present.ContainsKey(c.Key) && Array.Exists(pool, a => a.id == c.Key)).OrderBy(c => c.Value.used).ToArray(); if (idle.Length < 6) return person;
        var found = Array.Find(pool, a => a.id == idle[0].Key); return new BusinessPerson { id = found.id, height = found.height };
    }
    public static BusinessPerson Walker(int seed) { var a = Adults[seed * 7 % Adults.Length]; return new BusinessPerson { id = a.id, height = a.height }; }
    bool here; Renderer[] standIn;
    void ShowStandIn() { var pose = GetComponent<PrototypePerson>(); if (pose) pose.hidden = false; if (standIn != null) foreach (var r in standIn) if (r) r.enabled = true; standIn = null; }
    Entry entry; bool released, loading; public string identity;
    public async void LoadPerson(BusinessPerson person, PrototypePerson pose, string folder = "unity-cast", bool keepStandIn = false)
    {
        if (person == null || string.IsNullOrEmpty(person.id) || identity != null) return;
        if (!System.Text.RegularExpressions.Regex.IsMatch(person.id, "^[a-z0-9-]{1,40}$")) return;
        // On the beach the same body may be there twice, in another suit.
        bool own = folder == "unity-cast"; if (own) person = AtHand(Unique(person)); identity = person.id; loading = true; string key = own ? identity : folder + "/" + identity; if (own) { here = true; present[identity] = present.GetValueOrDefault(identity) + 1; }
        // Nobody sees the stand-in body unless the real person is slow to arrive or never does.
        // A walker in the street keeps the stand-in until then: vanishing for a moment looks worse.
        if (pose.model && !keepStandIn) { pose.Appear(); standIn = pose.model.GetComponentsInChildren<Renderer>(); foreach (var r in standIn) r.enabled = false; pose.hidden = true; Invoke(nameof(ShowStandIn), 8); }
        try
        {
            GltfImport source = null;
            // A file that does not arrive is asked for again: one bad answer must not empty a place for the rest of the game.
            for (int attempt = 0; source == null && attempt < 5; attempt++)
            {
                if (attempt > 0) { float until = Time.realtimeSinceStartup + 3 * attempt; while (Time.realtimeSinceStartup < until) await Task.Yield(); if (!this || released) return; }
                if (!cache.TryGetValue(key, out entry)) { entry = new Entry(); cache[key] = entry; entry.task = Fetch(folder, identity); }
                entry.users++; entry.used = Time.realtimeSinceStartup; source = await entry.task;
                if (source == null) { if (cache.TryGetValue(key, out var bad) && bad == entry) cache.Remove(key); entry.users--; entry = null; }
            }
            if (!this || released || source == null) return;
            var root = new GameObject("Cast " + identity).transform; root.SetParent(transform, false);
            if (!await source.InstantiateMainSceneAsync(root)) { Destroy(root.gameObject); return; }
            if (!this || !pose) { if (root) Destroy(root.gameObject); return; }
            var renderers = root.GetComponentsInChildren<Renderer>();
            if (renderers.Length == 0) { Destroy(root.gameObject); return; }
            // Mobile's default two-bone skinning deforms fitted clothing differently
            // from the body underneath. Match the four glTF influences on every platform.
            foreach(var skin in root.GetComponentsInChildren<SkinnedMeshRenderer>())
                skin.quality=SkinQuality.Bone4;
            var bounds = renderers[0].bounds; foreach (var r in renderers) bounds.Encapsulate(r.bounds);
            float scale = Mathf.Clamp(person.height, .7f, 2.1f) / Mathf.Max(.1f, bounds.size.y);
            root.localScale = Vector3.one * scale;
            root.localPosition = new(0, -(bounds.min.y - transform.position.y) * scale, 0);
            standIn = null; pose.hidden = false; var old = pose.model; pose.SetModel(root); if (old) Destroy(old.gameObject);
        }
        catch (Exception) when (!this || released) { /* They left before their picture arrived. */ }
        catch (Exception error) { Debug.LogWarning("Character remains on fallback: " + identity + ". " + error.Message); }
        finally { loading=false;if(this)ShowStandIn();if(released)Release();Trim(); }
    }
    static async Task<GltfImport> Fetch(string folder, string id)
    {
        while (downloading >= 2) await Task.Yield(); downloading++; var source = new GltfImport();
        try
        {
            string origin = string.IsNullOrEmpty(Application.absoluteURL) ? "http://127.0.0.1:4189/" : Application.absoluteURL;
            var url = new Uri(new Uri(origin), "/models/" + folder + "/" + id + ".glb?v=individual-v5");
            if (await source.Load(url, new ImportSettings { GenerateMipMaps = true, AnisotropicFilterLevel = 3 })) return source;
            source.Dispose(); return null;
        }
        catch { source.Dispose(); return null; }
        finally { downloading--; }
    }
    static void Trim()
    {
        var idle = cache.Where(pair => pair.Value.users == 0 && pair.Value.task.IsCompleted).OrderByDescending(pair => pair.Value.used).Skip(16).ToArray();
        foreach (var pair in idle) { if (pair.Value.task.Status == TaskStatus.RanToCompletion) pair.Value.task.Result?.Dispose(); cache.Remove(pair.Key); }
    }
    void Release(){if(entry==null)return;entry.users=Math.Max(0,entry.users-1);entry.used=Time.realtimeSinceStartup;entry=null;Trim();}
    void OnDestroy() { if (here) { if (--present[identity] <= 0) present.Remove(identity); } released = true; if (!loading) Release(); }
}
