using System;
using System.Linq;
using UnityEngine;

public sealed partial class BusinessGameBridge
{
    public GameObject[] comparisonTrees=Array.Empty<GameObject>(), comparisonProps=Array.Empty<GameObject>(), comparisonBoats=Array.Empty<GameObject>();
    public GameObject comparisonPlane,secondPlane,comparisonTruck;
    GameObject ComparisonProp(Transform parent,string key,Vector3 at,float width,float angle=0)
    {
        var prefab=comparisonProps.FirstOrDefault(p=>p&&p.name==key);
        if(!prefab)return null;
        var root=Group(parent,"Comparison "+key);
        var model=Instantiate(prefab,root);
        var b=LocalModelBounds(model.transform);
        float scale=width/Mathf.Max(.001f,b.size.x);
        model.transform.localScale=Vector3.one*scale;
        model.transform.localPosition=-new Vector3(b.center.x,b.min.y,b.center.z)*scale;
        root.localPosition=at;root.localRotation=Quaternion.Euler(0,angle,0);
        return root.gameObject;
    }
    void ComparisonFitout(Transform root,BusinessProperty property)
    {
        if(comparisonProps.Length==0)return;
        if(property.kind is "restaurant" or "cafe"){
            RestaurantCharacter(root,property);
        }else if(property.kind=="shop"&&(frame.floor==0||property.id!=frame.focus)){
            foreach(var r in root.GetComponentsInChildren<MeshRenderer>())switch(r.name){
                case "Retail shelf":case "Chiller shelf":r.sharedMaterial=ColorMat("7C776C");break;
                case "Gondola back":case "Chiller white lining":r.sharedMaterial=ColorMat("6B7370");break;
                case "POS screen body":case "POS lit screen":case "Screen support":r.enabled=false;r.gameObject.SetActive(false);break;
            }
            for(int n=0;n<2;n++){Real(root,"till",new(-7.8f+n*4,1.49f,-4.9f),0,Even(1.2f));Real(root,"paperbag",new(-8.1f+n*4,1.49f,-4.1f),15,Even(1.15f));}
            // Bakery counter, bread wall, flowers, trolleys and baskets are fixtures, not counted stock.
            foreach(float z in new[]{2.4f,4.3f})Real(root,"cakecase",new(8.4f,.44f,z),90,null,"3E6A56","Bakery counter");
            Real(root,"breadrack",new(10.55f,.44f,3.4f),90,new(1.3f,1.1f,1));Real(root,"florist",new(9.9f,.44f,-1.2f),90);
            for(int n=0;n<5;n++)Real(root,"trolley_shop",new(-2.1f,.44f,-7.3f+n*.32f),180);for(int n=0;n<5;n++)Real(root,"basket",new(1,.44f+n*.085f,-7.2f),n*3,Even(1.1f));
        }
    }
    void ComparisonMeal(GameObject table,BusinessContents state,BusinessTable t)
    {
        var meals=t.dirty?Array.Empty<BusinessMeal>():t.meals??Array.Empty<BusinessMeal>();
        var marker=table.GetComponent<BusinessMealDisplay>();if(!marker)marker=table.AddComponent<BusinessMealDisplay>();
        string key=string.Join("|",meals.Select(m=>m.id));if(marker.signature==key)return;marker.signature=key;
        var old=table.transform.Find("Ordered dishes");if(old){old.gameObject.SetActive(false);Destroy(old.gameObject);}
        if(meals.Length==0)return;
        var group=Group(table.transform,"Ordered dishes");
        // Use the actual dining surface, including the imported cafe table.
        var surfaces=table.GetComponentsInChildren<Renderer>().Where(r=>r.name=="Dining tabletop"||r.name.Contains("CoffeeTable")||r.name.Contains("Table_8")).ToArray();
        float height=surfaces.Length>0?surfaces.Max(r=>table.transform.InverseTransformPoint(new Vector3(r.bounds.center.x,r.bounds.max.y,r.bounds.center.z)).y):1.31f;
        for(int n=0;n<Math.Min(6,meals.Length);n++){
            var at=meals.Length<=4?new Vector3(new[]{-.49f,.49f,0f,0f}[n],height+.008f,new[]{0f,0f,.39f,-.39f}[n]):new Vector3((n%3-1)*.47f,height+.008f,(n/3-.5f)*.48f);
            var dish=CreateDish(group,meals[n]);dish.localPosition=at;
        }
    }
}
public sealed class BusinessMealDisplay:MonoBehaviour {public string signature;}
