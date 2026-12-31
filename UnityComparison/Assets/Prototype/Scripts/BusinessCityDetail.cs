using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

public sealed partial class BusinessGameBridge
{
    public Shader seaShader, hazeShader;
    public Texture2D seaNormals;
    Material seaMaterial, smokeMaterial;
    readonly List<Transform> cars = new(), boats = new(), trees = new();
    void PrepareWorldMaterials()
    {
        seaMaterial = new Material(seaShader);
        if(seaNormals)seaMaterial.SetTexture("_RippleMap",seaNormals);
        smokeMaterial = new Material(hazeShader);
    }
    void CreateWater(Transform city)
    {
        var sea = Group(city, "Animated coastal water").gameObject;
        const int nx = 192, nz = 128;
        var vertices = new Vector3[(nx + 1) * (nz + 1)]; var triangles = new int[nx * nz * 6];
        int t = 0;
        for (int z = 0; z <= nz; z++) for (int x = 0; x <= nx; x++) vertices[z * (nx + 1) + x] = new(-580 + x * 1200f / nx, -.2f, 288 + z * 640f / nz);
        for (int z = 0; z < nz; z++) for (int x = 0; x < nx; x++) { int a = z * (nx + 1) + x; triangles[t++] = a; triangles[t++] = a + nx + 1; triangles[t++] = a + 1; triangles[t++] = a + 1; triangles[t++] = a + nx + 1; triangles[t++] = a + nx + 2; }
        var mesh = new Mesh { name = "Coastal water grid", vertices = vertices, triangles = triangles }; mesh.RecalculateNormals(); mesh.RecalculateBounds();
        sea.AddComponent<MeshFilter>().sharedMesh = mesh; sea.AddComponent<MeshRenderer>().sharedMaterial = seaMaterial;
        CreateSwash(sea.transform);
    }
    // The thin sheet of water that waves push up the beach. It lies on the slope of the sand (ground() in tools/build-beach.py); CoastalWater.shader shows only the part under water.
    void CreateSwash(Transform sea)
    {
        const int nx = 800, nz = 13; const float up = 5.2f; var vertices = new Vector3[(nx + 1) * (nz + 1)]; var triangles = new int[nx * nz * 6]; int t = 0;
        for (int x = 0; x <= nx; x++)
        {
            float at = -580 + x * 1.5f, shore = SeaShore(at);
            for (int z = 0; z <= nz; z++) { float inland = up * (1 - z / (float)nz); vertices[x * (nz + 1) + z] = new(at, -.2f + .36f * Mathf.SmoothStep(0, 1, inland / 8) + .035f * Mathf.Clamp01(inland / .4f), shore - inland); }
        }
        for (int x = 0; x < nx; x++) for (int z = 0; z < nz; z++) { int a = x * (nz + 1) + z, b = a + nz + 1; triangles[t++] = a; triangles[t++] = a + 1; triangles[t++] = b; triangles[t++] = b; triangles[t++] = a + 1; triangles[t++] = b + 1; }
        var mesh = new Mesh { name = "Waves on the sand", vertices = vertices, triangles = triangles }; mesh.RecalculateNormals(); mesh.RecalculateBounds();
        var film = Group(sea, "Waves on the sand").gameObject; film.AddComponent<MeshFilter>().sharedMesh = mesh; var look = film.AddComponent<MeshRenderer>(); look.sharedMaterial = seaMaterial; look.shadowCastingMode = ShadowCastingMode.Off;
    }
    void AnimateScenery()
    {
        AnimateRoadTraffic();
        for (int n = 0; n < trees.Count; n++) { var tree = trees[n]; tree.gameObject.SetActive(!obstructedTrees.Contains(tree)&&HorizontalDistance(tree.position) < (distance>250?450:frame?.fast == true ? 130 : 200)); }
        if (seaMaterial) {
            seaMaterial.SetFloat("_Wind", frame?.wind ?? 0);seaMaterial.SetFloat("_Night", frame?.night == true ? 1 : 0);
        }
    }
}
