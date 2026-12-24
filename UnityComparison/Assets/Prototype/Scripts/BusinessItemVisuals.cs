using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

public sealed partial class BusinessGameBridge
{
    public GameObject[] itemAssets=Array.Empty<GameObject>();



    Transform CreateDish(Transform parent,BusinessMeal meal)
    {
        // Served a little over life size so an order can be recognised from the camera.
        string key=DishModel(meal);var size=RealSize(key);
        return Real(parent,key,Vector3.zero,0,Even(Mathf.Min(1.9f,.45f/size.x,.45f/size.z,.45f/size.y)),null,meal.name,false);
    }

    void ShelfItem(Transform facing,BusinessStock item)
    {
        var marker=PrepareFacing(facing);
        if(marker.product==item.id)return;marker.product=item.id;
        foreach(Transform child in facing){child.gameObject.SetActive(false);Destroy(child.gameObject);}
        var renderer=facing.GetComponent<Renderer>();if(renderer)renderer.enabled=false;
        facing.localScale=Vector3.one;facing.localRotation=Quaternion.identity;
        facing.localPosition=marker.basePosition;
        ShelfModel(facing,item,marker.basePosition);
    }
    BusinessShelfItem PrepareFacing(Transform facing)
    {
        var marker=facing.GetComponent<BusinessShelfItem>();if(marker)return marker;
        marker=facing.gameObject.AddComponent<BusinessShelfItem>();marker.basePosition=facing.localPosition;
        // Stock-product groups have a zero pivot and offset children. Produce
        // spheres have a centre pivot. Measure the support plane before replacing either.
        var renderers=facing.GetComponentsInChildren<Renderer>(true);
        if(renderers.Length>0){var b=renderers[0].bounds;foreach(var r in renderers)b.Encapsulate(r.bounds);marker.basePosition=facing.parent.InverseTransformPoint(new Vector3(b.center.x,b.min.y,b.center.z));}
        return marker;
    }
    Transform CreateProduct(Transform parent,string id,string form="",string color="B8A279",string category="")
        {string key=RealSource("product_"+id)?"product_"+id:"product_cereal";var size=RealSize(key);return Real(parent,key,Vector3.zero,0,Even(Mathf.Min(1.25f,.34f/size.x,.34f/size.z,.38f/size.y)),null,"Product "+id,false);}


}
public sealed class BusinessShelfItem:MonoBehaviour {public string product;public Vector3 basePosition;}
