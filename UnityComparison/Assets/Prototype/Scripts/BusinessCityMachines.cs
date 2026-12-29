using UnityEngine;
using UnityEngine.Rendering;

// Things in the city that move by themselves: the freight crane and the lighthouse lamp.
public sealed partial class BusinessGameBridge
{
    public GameObject signalModel;
    Transform craneTrolley, craneHook, craneRopes, beacon; bool machinesFound; Material beaconLight;
    void FindMachines()
    {
        machinesFound = true;
        foreach (var t in sharedCity.GetComponentsInChildren<Transform>(true))
            if (t.name == "Crane trolley") craneTrolley = t; else if (t.name == "Crane hook") craneHook = t; else if (t.name == "Crane ropes") craneRopes = t; else if (t.name == "Lighthouse beacon") beacon = t;
    }
    // One round of work in seconds: across to the stack, down, a rest, up, back over the wagons, down, a rest and up.
    public static (float across, float down) CraneStep(float time)
    {
        float t = Mathf.Repeat(time, 64); static float S(float x) => Mathf.SmoothStep(0, 1, Mathf.Clamp01(x));
        float across = t < 32 ? S(t / 14) : 1 - S((t - 32) / 14);
        float h = t < 32 ? t : t - 32; float down = h < 14 ? 0 : h < 20 ? S((h - 14) / 6) : h < 25 ? 1 : 1 - S((h - 25) / 6);
        return (across, down);
    }
    void RunMachines()
    {
        if (!sharedCity) return; if (!machinesFound) FindMachines();
        var eye = viewCamera.transform.position;
        if (craneTrolley && craneHook && craneRopes && (craneTrolley.position - eye).sqrMagnitude < 500 * 500)
        {
            var (across, down) = CraneStep(cityNow); var p = craneTrolley.localPosition; p.x = Mathf.Lerp(-5.3f, 5.8f, across); craneTrolley.localPosition = p;
            float low = Mathf.Lerp(3.2f, across > .5f ? 6.35f : 8.55f, down); craneHook.localPosition = new(0, -low, 0); craneHook.localRotation = Quaternion.Euler(0, Mathf.Sin(cityNow * .7f) * .8f * (1 - down), 0); craneRopes.localScale = new(1, low - .2f, 1);
        }
        if (!beacon || !frame.night) return; if (lampAt == null) FindLamps();
        if (!beaconLight) { beaconLight = new Material(coneLight) { name = "Lighthouse beam" }; beaconLight.SetColor("_Colour", new(1.1f, .95f, .62f)); beaconLight.SetFloat("_Far", 1100); }
        for (int side = 0; side < 2; side++) nearCones[side] = Matrix4x4.TRS(beacon.position, Quaternion.Euler(0, cityNow * 24 + side * 180, 0) * Quaternion.Euler(-88.5f, 0, 0), new(7, 95, 7));
        Graphics.RenderMeshInstanced(new RenderParams(beaconLight) { camera = viewCamera, worldBounds = new Bounds(beacon.position, Vector3.one * 220), shadowCastingMode = ShadowCastingMode.Off }, coneMesh, 0, nearCones, 2);
    }
}
