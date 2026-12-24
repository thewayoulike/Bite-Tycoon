using System;
using System.Linq;
using UnityEngine;

// The player's hotels and apartment buildings, stacked from the storeys in tools/build-towers.py.
public sealed partial class BusinessGameBridge
{
    public GameObject[] towerLooks=Array.Empty<GameObject>();
    const float TowerGround=3.3f,TowerStorey=2.9f;

    GameObject TowerLook(BusinessProperty p)
    {
        string kind=p.kind=="hotel"?"Hotel":"Apartments";
        // Town buildings that were never given a design differ from the ones a player builds first.
        string style=p.design=="modern"?"Modern":p.design=="garden"?"Garden":p.design=="heritage"?"Heritage":p.kind=="hotel"?"Garden":"Modern";
        return towerLooks.FirstOrDefault(t=>t&&t.name=="Tower"+kind+style);
    }
    void TowerPart(Transform parent,GameObject look,string part,float y)
    {
        var storey=Group(parent,"Tower "+part);storey.localPosition=new(0,y,0);
        foreach(var source in look.GetComponentsInChildren<MeshRenderer>(true))
            if(source.name.EndsWith("-"+part)){
                var copy=Instantiate(source.gameObject,storey);copy.name=source.name;
                copy.transform.localPosition=Vector3.zero;copy.transform.localRotation=Quaternion.identity;copy.transform.localScale=Vector3.one;
            }
    }
    // Ground floor plus one storey for every open floor; the roof is left off when the player is inside.
    void Tower(Transform parent,BusinessProperty p,int storeys,bool roof)
    {
        var look=TowerLook(p);if(!look){Debug.LogError("Tower models are missing. Run CityLookSetup.");return;}
        TowerPart(parent,look,"base",0);
        for(int n=0;n<storeys;n++)TowerPart(parent,look,new[]{"a","b","c"}[n%3],TowerGround+n*TowerStorey);
        if(roof)TowerPart(parent,look,"roof",TowerGround+storeys*TowerStorey);
    }
}
