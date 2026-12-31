using System.Collections.Generic;
using UnityEngine;

// Holds the city's shapes in their smaller form, see CityBake.cs.
[PreferBinarySerialization] public sealed class PackedShapes : ScriptableObject { public List<Mesh> packed = new(); }
