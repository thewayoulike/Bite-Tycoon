using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

// The player's own restaurants, cafes and supermarkets, from tools/build-storefronts.py.
public sealed partial class BusinessGameBridge
{
    public GameObject[] storefrontLooks=Array.Empty<GameObject>();
    const float MarketBase=5.55f,MarketStorey=4.5f;
    // Where the nameboard and the rooftop word go, and the colour of the walls seen from inside.
    sealed class StorefrontPlan{public Vector3 name,roof;public Vector3? terrace;public string word,wall;public bool brick;}
    static readonly Dictionary<string,StorefrontPlan> StorefrontPlans=new(){
        {"Diner",new(){name=new(0,4.6f,-8.42f),roof=new(0,7.2f,-7.6f),word="DINER",wall="F1ECE0"}},
        {"Cafe",new(){name=new(0,4.62f,-8.4f),roof=new(0,6.8f,-7.5f),word="CAFE",wall="B4735A",brick=true}},
        {"Bistro",new(){name=new(0,4.5f,-8.4f),roof=new(0,9.3f,1),terrace=new(0,6.2f,-7.4f),word="BISTRO",wall="EFE2C6"}},
        {"Modern",new(){name=new(0,5.4f,-9.8f),roof=new(0,5.9f,-7.6f),word="RESTAURANT",wall="8B9496"}},
        {"Market",new(){name=new(0,4.75f,-8.4f),roof=new(0,2.2f,-7.8f),word="SUPERMARKET",wall="E9E0CB"}},
        {"MarketHall",new(){name=new(0,4.75f,-8.4f),roof=new(0,4.75f,-4.6f),word="SUPERMARKET",wall="B9785C",brick=true}}};

    static bool HasStorefront(BusinessProperty p)=>!p.preserveExterior&&(p.kind is "restaurant" or "cafe" or "shop");
    // Stable per address, so a building never changes between visits.
    static string StorefrontStyle(BusinessProperty p)
    {
        uint hash=2166136261;foreach(char c in p.id)hash=unchecked((hash^c)*16777619);
        if(p.kind=="shop")return p.id=="shop"||p.design=="modern"||p.design!="heritage"&&hash%2==0?"Market":"MarketHall";
        if(p.id is "diner")return "Diner";if(p.id is "bistro")return "Bistro";if(p.id is "cafe")return "Cafe";
        if(p.design=="modern")return "Modern";if(p.design=="garden")return "Bistro";if(p.design=="heritage")return "Cafe";
        if(p.kind=="cafe")return new[]{"Cafe","Bistro","Modern"}[hash%3];
        return new[]{"Diner","Bistro","Modern","Cafe"}[hash%4];
    }
    static int SalesFloors(BusinessProperty p)=>p.kind=="shop"?Mathf.Clamp(p.floors,1,4):1;
    void Storefront(Transform parent,BusinessProperty p)
    {
        string style=StorefrontStyle(p);var look=storefrontLooks.FirstOrDefault(s=>s&&s.name=="Storefront"+style);
        if(!look){Debug.LogError("Storefront models are missing. Run CityLookSetup.");return;}
        int floors=SalesFloors(p);TowerPart(parent,look,"base",0);
        // Restaurants are one floor. The terrace opens with its career milestone, and from the start in Sandbox.
        if(p.kind!="shop")TowerPart(parent,look,p.terrace?"terrace":"closed",0);
        if(p.kind=="shop"){
            for(int n=1;n<floors;n++)TowerPart(parent,look,"upper",MarketBase+(n-1)*MarketStorey);
            TowerPart(parent,look,"roof",MarketBase+(floors-1)*MarketStorey);
        }
        // Awnings, doors and trim follow the colour the owner picked.
        foreach(var r in parent.GetComponentsInChildren<MeshRenderer>())
            if(r.sharedMaterial&&r.sharedMaterial.name=="City-paint")r.sharedMaterial=TintedCopy(r.sharedMaterial,p.accent,false);
    }
    // Restaurants in existing city buildings open their own roof when the owner unlocks it.
    void SyncRoofTerraces()
    {
        foreach(var p in frame.properties)if(p.preserveExterior&&p.kind is "restaurant" or "cafe"&&ShopModel(p) is {} shop&&shop.name.StartsWith("City look / Storefront"))
            foreach(var r in shop.GetComponentsInChildren<MeshRenderer>(true)){
                if(r.name.EndsWith("-terrace"))r.enabled=p.terrace;else if(r.name.EndsWith("-closed"))r.enabled=!p.terrace;
            }
    }
    Material TintedCopy(Material source,string hex,bool plain)
    {
        if(string.IsNullOrEmpty(hex)||!ColorUtility.TryParseHtmlString(hex[0]=='#'?hex:"#"+hex,out var color))return source;
        string key="Storefront "+source.name+hex;
        if(!colorCache.TryGetValue(key,out var material)){
            material=new Material(source){name=key,enableInstancing=true};material.SetColor("_BaseColor",color);
            if(plain)material.SetTexture("_BaseMap",Texture2D.whiteTexture);
            colorCache[key]=material;
        }
        return material;
    }
    // Going inside keeps the same walls the building shows from the street.
    void MatchStorefrontWalls(Transform room,BusinessProperty p)
    {
        if(!HasStorefront(p))return;var plan=StorefrontPlans[StorefrontStyle(p)];
        foreach(var r in room.GetComponentsInChildren<MeshRenderer>())
            if(r.sharedMaterial&&r.sharedMaterial.name.IndexOf("buff brick",StringComparison.OrdinalIgnoreCase)>=0)r.sharedMaterial=TintedCopy(r.sharedMaterial,plan.wall,!plan.brick);
    }
    Vector3? StorefrontPoint(Transform root,BusinessProperty p,bool roof)
    {
        if(!HasStorefront(p))return null;var site=root.Find("Building and site");if(!site)return null;
        var plan=StorefrontPlans[StorefrontStyle(p)];var at=roof?p.terrace&&plan.terrace is {} open?open:plan.roof:plan.name;
        if(roof&&p.kind=="shop")at.y+=MarketBase+(SalesFloors(p)-1)*MarketStorey;
        return site.TransformPoint(at);
    }
}
