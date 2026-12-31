using System;
using System.Collections.Generic;
using System.Linq;
using System.Runtime.InteropServices;
using UnityEngine;
using UnityEngine.InputSystem;

[Serializable] public class BusinessContents
{
    public string id, restaurantType, interiorStyle; public float speed; public string[] facilities;
    public BusinessStock[] stock; public BusinessCrew[] crew; public BusinessTable[] tables; public BusinessCustomer[] customers; public BusinessStaff[] staff; public BusinessUnit[] units; public BusinessVisitor[] visitors; public BusinessRoof roof;
}
[Serializable] public class BusinessFrame : BusinessContents
{
    public BusinessContents[] frontages;
    public int version, layoutVersion, floor, week, day, revision; public string focus, selected, detail, area, weather, look; public bool night, cutaway, fast, meter, market;
    public float hours, wind, snow, rain, simTime, citySpeed = 1; public BusinessProperty[] properties;
}
[Serializable] public class BusinessProperty { public string id, name, kind, offer, accent, wall, design, tenure, siteId, cityCategory; public float x, z, stock; public int floors,exteriorFloors; public bool owned,existing,preserveExterior,terrace; }
[Serializable] public class BusinessTable { public string id, customer; public float x, z; public bool dirty; public BusinessMeal[] meals; }
[Serializable] public class BusinessRoof { public BusinessTable[] tables; public BusinessCustomer[] customers; public BusinessStaff[] staff; }
[Serializable] public class BusinessMeal { public string id, name, kind; public string[] ingredients; }
[Serializable] public class BusinessCustomer { public string id, table, state; public int party; public float patience; public BusinessRoute[] routes; public BusinessPerson[] cast; }
[Serializable] public class BusinessPoint { public float x, z; }
[Serializable] public class BusinessRoute { public BusinessPoint[] points; }
[Serializable] public class BusinessStock { public string id, category, name, form, color; public float quantity, capacity; public int floor; }
[Serializable] public class BusinessCrew { public string role; public int count; }
[Serializable] public class BusinessStaff { public string id, role, state; public float x, z; public BusinessPerson cast; }
[Serializable] public class BusinessUnit { public int index, floor, slot; public string type, tenant; public bool occupied, dirty; public float condition, cleanliness; public BusinessPerson cast; }
[Serializable] public class BusinessVisitor { public string id, state; public int unit, seed; public bool basket; public BusinessPerson cast; }

// Unity is the renderer; the browser remains the sole authority for the existing simulation.
public sealed partial class BusinessGameBridge : MonoBehaviour
{
    public Camera viewCamera;
    public GameObject restaurantExterior, restaurantInterior, marketExterior, marketInterior, tablePrefab, housePrefab;
    public GameObject[] restaurantExteriors=Array.Empty<GameObject>(),marketExteriors=Array.Empty<GameObject>();
    public GameObject[] peoplePrefabs;
    public GameObject treePrefab; public GameObject[] vehiclePrefabs;
    public Material plaster, brick, wood, metal, glass, paving, road, greenery, fontMaterial;
    public DetailedCityTour lighting;
    readonly Dictionary<string, GameObject> properties = new(), tables = new(), people = new();
    readonly Dictionary<string, string> propertyKeys = new();
    readonly List<Transform> labels = new();
    readonly List<GameObject> residential = new();
    readonly Dictionary<string, Material> colorCache = new();
    Transform[] stockProducts = Array.Empty<Transform>(), freshProducts = Array.Empty<Transform>();
    readonly List<float> metricFrames = new(); float metricTime;
    GameObject interior; BusinessFrame frame; string viewKey = "", roomKey = ""; Vector3 target, mouseDown; float distance = 115, yaw = -25, pitch = 48; bool inputFocus;
    Transform train; float frameTime, markerTime; bool sceneReady, overviewRequested; string pendingFrame;
#if UNITY_WEBGL && !UNITY_EDITOR
    [DllImport("__Internal")] static extern void BusinessUnityEvent(string json);
#endif
    void Start()
    {
        Application.targetFrameRate = 60;
#if UNITY_WEBGL && !UNITY_EDITOR && ENABLE_LEGACY_INPUT_MANAGER
        WebGLInput.captureAllKeyboardInput = false;
#endif
        BuildScenery(); target = new Vector3(5, 0, 0); CameraPose(true);sceneReady=true;
        if(pendingFrame!=null){var json=pendingFrame;pendingFrame=null;ApplyFrame(json);}
    }
    public void SetInputFocus(string value) { inputFocus = value == "1"; }
    // Browser wheel input is delivered even after a management control takes focus.
    public void ZoomBy(string value)
    {
        if(float.TryParse(value,System.Globalization.NumberStyles.Float,System.Globalization.CultureInfo.InvariantCulture,out var amount)&&float.IsFinite(amount))
            Zoom(amount);
    }
    void Zoom(float amount)
    {
        if (amount == 0 || overviewRequested) return;
        var p=frame?.properties?.FirstOrDefault(p=>p.id==frame.focus);
        bool inside=p?.owned==true&&frame.detail!="exterior"&&frame.detail!="street";
        float next=distance*Mathf.Exp(Mathf.Clamp(amount,-3,3)*.1f),limit=p!=null&&GalleriaSite(p)?125:p?.kind=="plaza"?58:48;
        if(inside&&amount>0&&next>limit){
            distance=limit;overviewRequested=true;EmitJson("{\"type\":\"overview\"}");return;
        }
        distance=Mathf.Clamp(next,8,620);
    }
    public void ApplyFrame(string json)
    {
        if(!sceneReady){pendingFrame=json;return;}
        var next = JsonUtility.FromJson<BusinessFrame>(json);
        if (next == null || next.version != 1 || next.properties == null || next.properties.Length > 1000) return;
        frame = next;
        if (lighting.evening != frame.night) lighting.SetEvening(frame.night);
        var alive = new HashSet<string>();
        foreach (var p in frame.properties)
        {
            alive.Add(p.id); string key = p.kind + p.name + p.floors + p.owned + p.offer + p.design+p.wall+p.accent+p.tenure+p.preserveExterior+p.exteriorFloors+p.terrace;
            if (!propertyKeys.TryGetValue(p.id, out var old) || old != key)
            {
                if (properties.TryGetValue(p.id, out var previous)) Destroy(previous);
                properties[p.id] = CreateProperty(p); propertyKeys[p.id] = key;
            }
        }
        foreach (string id in properties.Keys.Where(id => !alive.Contains(id)).ToArray()) { Destroy(properties[id]); properties.Remove(id); propertyKeys.Remove(id); }
        QualitySettings.shadows = frame.fast ? ShadowQuality.Disable : ShadowQuality.All; CityOcclusion.On = !frame.fast;
        var focused=frame.properties.FirstOrDefault(p=>p.id==frame.focus);
        string desiredView = frame.focus + ":" + frame.floor + ":" + frame.detail + ":" + frame.area + ":" + frame.selected + ":" + frame.revision + ":" + frame.cutaway+":"+focused?.wall+":"+focused?.accent;
        if (desiredView != viewKey) { viewKey = desiredView; ChangeView(); }
        UpdateInterior();
        UpdateRoofs();
        RefreshStreetInteriors();
        SyncSharedLots();
    }
    // For finding out what is drawn most: the shapes that repeat, with how many of each are showing.
    public void CountShapes()
    {
        var all = FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None).Where(r => r.isVisible && r.GetComponent<MeshFilter>()?.sharedMesh).ToArray();
        Debug.LogWarning("SHAPES " + all.Length + " drawn, " + all.Sum(r => r.sharedMaterials.Length) + " parts\n" + string.Join("\n", all.GroupBy(r => (r.GetComponent<MeshFilter>().sharedMesh.name is "Cube" or "Sphere" or "Quad" ? r.name + " " : "") + r.GetComponent<MeshFilter>().sharedMesh.name + "/" + r.sharedMaterials.Length).OrderByDescending(g => g.Sum(r => r.sharedMaterials.Length)).Take(26).Select(g => g.Sum(r => r.sharedMaterials.Length) + " " + g.Key + " in " + g.First().transform.parent?.name + " " + g.First().sharedMaterial?.name + " " + g.First().isPartOfStaticBatch)));
    }
    // For comparing pictures and speed with only the ambient shade switched: the page sends "0" or "1".
    public void AmbientShade(string on) { CityOcclusion.On = on == "1"; }
    void ChangeView()
    {
        overviewRequested=false;
        var p = frame.properties.FirstOrDefault(p => p.id == frame.focus);
        if (p != null)
        {
            target = SiteCenter(p)+Vector3.up*(.7f+SelectedFloorHeight(p));
            bool outside = frame.detail == "exterior" || frame.detail == "street";
            distance = outside ? (GalleriaSite(p)?112:p.kind=="plaza"?52:43) : GalleriaSite(p)?97:p.kind == "plaza" ? 39 : p.kind is "restaurant" or "cafe" ? 27 : 32;
            pitch = outside ? (GalleriaSite(p)?38:p.kind=="plaza"?30:24) : 48; yaw = GalleriaSite(p)?204:p.kind=="plaza"?155:outside ? -28 : -10;
            if (frame.detail == "person") { distance = 10; pitch = 9; target.y = 1.6f + SelectedFloorHeight(p); }
            if (outside) target.y = p.kind=="plaza"?Mathf.Max(p.floors,p.exteriorFloors)*MallFloorHeight*.4f:Mathf.Min(7, p.floors * 1.5f);
            // Show the wing and car park beside the hall, not the hall alone.
            if (outside && GalleriaSite(p)) target += new Vector3(13,-5,24);
            else if (GalleriaSite(p)) target += new Vector3(13.5f,0,9.5f); // Hall and east wing together.
            if (RoofView(p)) RoofCamera(p);
        }
        else
        {
            var located = frame.properties.FirstOrDefault(p => p.id == frame.selected);
            if (located != null) { target = SiteCenter(located); distance = GalleriaSite(located)?125:65; pitch = 48; }
            else
            {
                var savedView=frame.area=="lake"?new SharedView{target=new[]{-166f,50f,-470f},position=new[]{-54f,98f,-262f}}:cityData.views?.FirstOrDefault(v=>v.id==frame.area)??new SharedView{target=new[]{0f,2f,0f},position=new[]{82f,64f,116f}};
                target=new Vector3(savedView.target[0],savedView.target[1],savedView.target[2]);var offset=new Vector3(savedView.position[0],savedView.position[1],savedView.position[2])-target;
                distance=offset.magnitude;pitch=Mathf.Asin(offset.y/distance)*Mathf.Rad2Deg;yaw=Mathf.Atan2(-offset.x,-offset.z)*Mathf.Rad2Deg;
                if(frame.detail=="street"){
                    distance=55;pitch=12;
                    // Dense blocks have no clear diagonal: look along the middle of the nearest avenue.
                    if(frame.area is "town" or "commercial" or "industrial"){target.x=Mathf.Round((target.x-12.5f)/25)*25+12.5f;yaw=180;}
                }

            }
        }
        if (interior) Destroy(interior); interior = null; tables.Clear(); people.Clear(); stockProducts = Array.Empty<Transform>(); freshProducts = Array.Empty<Transform>(); roomKey = "";
        CameraPose(true);
    }
    GameObject CreateProperty(BusinessProperty p)
    {
        var root = new GameObject(p.id); root.transform.position = new(p.x, 0, p.z);
        if(p.offer=="internal")return root;
        var architecture=Group(root.transform,"Building and site");
        bool renderExterior=!p.preserveExterior&&(!p.existing||StreetApplicable(p));
        if(!renderExterior) { /* Non-business sites retain their shared city model. */ }
        else if (p.kind is "restaurant" or "cafe" or "shop")
            Storefront(architecture,p);
        else if (p.kind == "land")
        {
            EmptyLot(architecture);
        }
        else if (p.kind == "park") Park(architecture);
        else if (p.kind == "plaza") MallExterior(architecture,p);
        else Tower(architecture,p,Mathf.Clamp(Mathf.Max(p.floors,p.exteriorFloors),1,10),true);
        if(p.kind is not ("park" or "plaza"))FitArchitecture(architecture,root.transform.position);
        if(p.preserveExterior)architecture.localScale=new Vector3(.74f,1,.74f);
        architecture.gameObject.SetActive(renderExterior);
        if(p.preserveExterior&&p.kind=="shop"&&p.floors>p.exteriorFloors)RetailExistingStoreys(root.transform,p);
        HighlightProperty(root.transform,p);
        CreateBusinessSign(root.transform,p);
        if (p.kind != "park"&&p.offer!="scenery")
        {
            var hit = root.AddComponent<BoxCollider>(); hit.center = SiteOffset(p)+Vector3.up*(p.kind=="plaza"?Mathf.Max(p.floors,p.exteriorFloors)*MallFloorHeight/2:3); hit.size = p.kind=="plaza"?new(SiteExtent(p).x,Mathf.Max(p.floors,p.exteriorFloors)*MallFloorHeight,SiteExtent(p).z):new(21, 6, 21);
            var click = root.AddComponent<BusinessClickTarget>(); click.id = p.id; click.type = "select";
            if(GalleriaSite(p)){float top=Mathf.Clamp(Mathf.Max(p.floors,p.exteriorFloors),1,5)*MallFloorHeight;var wing=root.AddComponent<BoxCollider>();wing.center=new(21.8f-p.x,top/2,-75.5f-p.z);wing.size=new(22,top,29);}
            if(p.kind=="plaza")return root; // Architectural mall nameboards replace the floating panel.
            var sign = Group(root.transform, "Property sign"); sign.localPosition = new(0, p.kind is "hotel" or "apartments" ? Mathf.Max(p.floors,p.exteriorFloors) * 2.9f + 11 : 10, 0);
            Box(sign, "Sign panel", Vector3.zero, new(13, 1.25f, .08f), ColorMat(p.owned ? "163F33" : p.offer == "lease" ? "41687E" : p.kind == "land" ? "52725B" : "795F37"));
            Label(sign, p.name.Length > 34 ? p.name.Substring(0, 31) + "…" : p.name, new(0, .16f, -.07f), .38f);
            Label(sign, p.owned ? "YOUR BUSINESS" : p.kind == "land" ? "LAND · BUILD" : p.offer == "lease" ? "EMPTY SHOP · LEASE" : "BUSINESS · BUY", new(0, -.32f, -.07f), .2f);
            labels.Add(sign);
        }
        return root;
    }
    void UpdateInterior()
    {
        if (frame == null) return;
        var p = frame.properties.FirstOrDefault(p => p.id == frame.focus);
        bool inside = p != null && frame.detail != "exterior" && frame.detail != "street" && p.owned;
        UpdateCityVisibility();
        if (!inside) { if (interior) interior.SetActive(false); return; }
        if (interior && (p.kind is "restaurant" or "cafe") && roomKey != RestaurantInteriorLook(frame,p))
        {
            interior.SetActive(false); Destroy(interior); interior=null; tables.Clear(); people.Clear();
        }
        if (!interior)
        {
            if(p.kind is "restaurant" or "cafe")roomKey=RestaurantInteriorLook(frame,p);
            interior = new GameObject("Active business interior"); interior.transform.position = new(p.x, 0, p.z);
            // The cutaway occupies the same site as its exterior. Keep streets and
            // neighbors in place, hiding only the shell of the business being entered.
            if(properties.TryGetValue(p.id,out var property)){
                var architecture=property.transform.Find("Building and site");
                if(architecture){
                    interior.transform.position=architecture.position;
                    interior.transform.rotation=architecture.rotation;
                    interior.transform.localScale=GalleriaSite(p)?Vector3.one:architecture.lossyScale;
                    // Generic upper floors are wider than some exterior templates.
                    // Their slabs must still leave the same clear pavement outside.
                    if(p.kind is "hotel" or "apartments" || p.kind=="shop"&&frame.floor>0){
                        var scale=interior.transform.localScale;
                        scale.x=Mathf.Min(scale.x,16.8f/22.1f);
                        scale.z=Mathf.Min(scale.z,16.8f/20.2f);
                        interior.transform.localScale=scale;
                    }
                }
            }
            float floorHeight=SelectedFloorHeight(p);
            interior.transform.position+=Vector3.up*floorHeight;
            LowerStoreys(interior.transform,p,floorHeight);
            if (p.kind is "restaurant" or "cafe") {
                var model=Instantiate(restaurantInterior, interior.transform);
                var fitout=model.GetComponentsInChildren<Transform>(true).First(t=>t.name=="Restaurant interior");
                TrimSampleTerrace(fitout,interior.transform,false,true);
            }
            else if (p.kind == "shop" && frame.floor == 0) Instantiate(marketInterior, interior.transform);
            else if(GalleriaSite(p)){} // GalleriaInterior lays its own floor inside the real walls.
            else { Box(interior.transform, "Interior floor", new(0, p.kind is "hotel" or "apartments"&&frame.floor>0?.29f:.35f, 0), MallPoint(p,new(p.kind == "plaza" ? 24 : 22, .22f, p.kind=="plaza"?28.8f:20)), paving); Box(interior.transform, "Rear wall", MallPoint(p,new(0, 2.1f, p.kind=="plaza"?14.4f:10)), MallPoint(p,new(p.kind == "plaza" ? 24 : 22, p.kind=="plaza"?3.5f:4.5f, .2f)), plaster); }
            var fill = Group(interior.transform, "Interior fill light").gameObject.AddComponent<Light>(); fill.type = LightType.Point; fill.transform.localPosition = new Vector3(0, 6, 0); fill.range = 26; fill.intensity = GalleriaSite(p) ? 0 : 46; fill.color = new Color(1, .89f, .74f); fill.shadows = LightShadows.None;
            foreach (var lamp in interior.GetComponentsInChildren<Light>()) if (lamp != fill) lamp.intensity = 22;
            ApplyRestaurantPaint(interior.transform,p);MatchStorefrontWalls(interior.transform,p);
            if(p.kind=="shop"&&frame.floor==0)AddFoodDisplays(interior.transform);
            ComparisonFitout(interior.transform,p);
            // Only the static fit-out is combined; live people and movable tables are added afterwards.
            BatchFixed(interior);
            if (!frame.cutaway && p.kind is "restaurant" or "cafe") { Box(interior.transform, "Full room front glazing", new(0, 2, -8), new(17, 3.4f, .08f), glass); }
            Interaction(interior.transform, new(0, 1, 8.5f), new(3, 2, 1), "inventory");
        }
        interior.SetActive(true);
        if(p.kind=="shop"&&frame.floor>0&&roomKey!="electronics"){Electronics(interior.transform);roomKey="electronics";}
        if (stockProducts.Length == 0 && p.kind == "shop") { var parts=interior.GetComponentsInChildren<Transform>(true);stockProducts=parts.Where(t=>t.name=="Stock product").ToArray();freshProducts=parts.Where(t=>t.name=="Fresh produce").ToArray(); }
        if (p.kind is "restaurant" or "cafe") RestaurantState(p);
        else if (p.kind is "hotel" or "apartments" or "plaza") Rooms(p);
        else if (p.kind == "shop")
        {
            var live = new HashSet<string>();
            var crew = frame.crew ?? Array.Empty<BusinessCrew>();
            Shoppers((frame.visitors ?? Array.Empty<BusinessVisitor>()).Take(24).ToArray(), crew.FirstOrDefault(c => c.role == "service")?.count ?? 1, frame.floor, live);
            ShopStaff(crew, frame.floor, live);
            RemovePeople(live);
            var available = (frame.stock ?? Array.Empty<BusinessStock>()).Where(item => item.floor == frame.floor).ToArray();
            ShowShelfStock(stockProducts,available.Where(item=>item.category!="Produce").ToArray());
            ShowShelfStock(freshProducts,available.Where(item=>item.category=="Produce").ToArray());
            if(frame.floor>0)UpdateElectronicsStock(interior.transform,available);
        }
    }
    Renderer[] mallHall; bool mallOpen; float mallCutFloor;
    void UpdateCityVisibility()
    {
        bool inside=IsInteriorView();
        foreach(var item in properties)item.Value.SetActive(!inside||item.Key!=frame.focus);
        if(!sharedCity)return;
        sharedCity.gameObject.SetActive(true);
        // The Galleria's hall is part of the city model: it stays up and opens at the chosen floor.
        var mall=inside?frame.properties.FirstOrDefault(p=>p.id==frame.focus&&GalleriaSite(p)):null;
        mallHall??=new[]{"Mall hall","Mall wing"}.Select(n=>sharedCity.Find(n)).Where(t=>t).SelectMany(t=>t.GetComponentsInChildren<Renderer>()).ToArray();
        if(mallOpen!=(mall!=null))foreach(var r in mallHall)r.shadowCastingMode=mall!=null||r.name.EndsWith("clear")?UnityEngine.Rendering.ShadowCastingMode.Off:UnityEngine.Rendering.ShadowCastingMode.On;
        if(mallSigns)mallSigns.gameObject.SetActive(mall==null);
        mallOpen=mall!=null;mallCutFloor=mallOpen?SelectedFloorHeight(mall)+.46f:0;
    }
    // Goods stand where the aisle signs say: pantry and bakery, home, drinks and snacks, then the fridges.
    static int ShelfZone(string category)=>category switch{"Chilled" or "Frozen" or "Meat & Fish"=>3,"Pantry" or "Bakery"=>0,"Drinks" or "Snacks"=>2,_=>1};
    void ShowShelfStock(Transform[] models,BusinessStock[] available)
    {
        if(models.Length==0)return;
        var spots=models.Select(m=>(model:m,at:PrepareFacing(m).basePosition)).ToArray();
        if(models==freshProducts||models[0].name=="Fresh produce"){ShowShelfRun(models,available);return;}
        float offset=spots.Max(s=>s.at.x)>12.5f?12:0;
        int Zone(Vector3 at)=>at.z>7?3:Mathf.Clamp(Mathf.RoundToInt((at.x-offset+7.3f)/6.1f),0,2);
        foreach(var zone in spots.GroupBy(s=>Zone(s.at))){
            var goods=available.Where(i=>ShelfZone(i.category)==zone.Key).ToArray();
            if(zone.Key==3&&goods.Length<3)goods=goods.Concat(available.Where(i=>i.category=="Drinks")).ToArray();
            else if(goods.Length==0)goods=available.Where(i=>ShelfZone(i.category)!=3).ToArray();
            ShowShelfRun(zone.Select(s=>s.model).ToArray(),goods);
        }
    }
    void ShowShelfRun(Transform[] models,BusinessStock[] available)
    {
        for(int i=0;i<models.Length;i++){
            if(available.Length==0){models[i].gameObject.SetActive(false);continue;}
            int index=Math.Min(available.Length-1,i*available.Length/models.Length);var item=available[index];
            int start=Mathf.CeilToInt(index*models.Length/(float)available.Length),end=Mathf.CeilToInt((index+1)*models.Length/(float)available.Length),count=Math.Max(1,end-start),n=i-start;
            // Gaps appear along the whole shelf as stock runs down; it is bare only when the product has sold out.
            int visible=item.quantity<=0?0:Mathf.CeilToInt(Mathf.Sqrt(Mathf.Clamp01(item.quantity/Mathf.Max(1,item.capacity)))*count);
            models[i].gameObject.SetActive((n+1)*visible/count>n*visible/count);
            ShelfItem(models[i],item);
        }
    }
    static Vector3 RestaurantPoint(float x, float z) => new(x * .42f, .44f, 2 - z * .4f);
    void RestaurantState(BusinessProperty p, BusinessContents state=null, GameObject root=null, Dictionary<string,GameObject> tableModels=null, Dictionary<string,GameObject> personModels=null, Vector3? door=null)
    {
        var way=door??RestaurantPoint(0,27);
        state??=frame;root??=interior;tableModels??=tables;personModels??=people;
        var liveTables = new HashSet<string>(); var livePeople = new HashSet<string>();
        foreach (var t in state.tables ?? Array.Empty<BusinessTable>())
        {
            liveTables.Add(t.id); var point = RestaurantPoint(t.x, t.z); point.y = 0;
            if (!tableModels.TryGetValue(t.id, out var table))
            {
                table = RestaurantDiningSet(root.transform,RestaurantInteriorLook(state,p)); table.name = "Dining table " + t.id; tableModels[t.id] = table;
                var hit = table.AddComponent<BoxCollider>(); hit.center = new(0, 1, 0); hit.size = new(2, 1.4f, 2.6f);
                var click = table.AddComponent<BusinessClickTarget>(); click.type = "table"; click.id = t.id;
            }
            table.transform.localPosition = point;
            ComparisonMeal(table,state,t);
            var dishes = table.transform.Find("Dirty dishes");
            if (t.dirty && !dishes) { var debris = Group(table.transform, "Dirty dishes"); Real(debris,"product_plates",new(-.3f,1.31f,.05f),0,Even(1.1f));Real(debris,"wineglass",new(.05f,1.31f,-.2f),0,Even(1.2f));Real(debris,"dish_coffee",new(.35f,1.31f,.15f),40,Even(1.2f));Real(debris,"product_tea_towels",new(.1f,1.31f,.3f),25,Even(.6f)); }
            // The same plates come and go: they are put away, not made anew for every guest.
            if (dishes && dishes.gameObject.activeSelf != t.dirty) dishes.gameObject.SetActive(t.dirty);
        }
        foreach (string id in tableModels.Keys.Where(id => !liveTables.Contains(id)).ToArray()) { Destroy(tableModels[id]); tableModels.Remove(id); }
        foreach(var customer in state.customers??Array.Empty<BusinessCustomer>()){
            var t=state.tables?.FirstOrDefault(t=>t.id==customer.table);if(t==null)continue;
            for(int seat=0;seat<Math.Min(customer.party,4);seat++){
                string id=customer.id+":"+seat;livePeople.Add(id);
                var route=customer.routes?.ElementAtOrDefault(seat)?.points?.Select(v=>RestaurantPoint(v.x,v.z)).ToArray()??new[]{way};
                bool exists=personModels.ContainsKey(id),leaving=customer.state=="leaving",seated=customer.state!="entering"&&!leaving;
                var spawn=route.Length>1&&(seated||leaving)?route[^1]:way;
                var actor=Actor(id,exists?personModels[id].transform.localPosition:spawn,seated,new[]{90f,270f,180f,0f}[seat],seat+Math.Abs(customer.id.GetHashCode()%4),customer.cast?.ElementAtOrDefault(seat),root.transform,personModels,state.speed);
                if(!exists&&!seated)actor.startDelay=seat*.35f;
                actor.seatAtEnd=!leaving;actor.tabletop=.9f;actor.activity=customer.state=="eating"?"eat":"talk";
                // Ordering/eating changes do not restart the arrival path.
                actor.Follow((leaving?"depart:":"arrive:")+t.x+":"+t.z,route,leaving,seated&&!exists);
            }
        }
        foreach (var staff in state.staff ?? Array.Empty<BusinessStaff>()) {
            livePeople.Add(staff.id);var worker=Actor(staff.id,RestaurantPoint(staff.x,staff.z),false,180,Math.Abs(staff.id.GetHashCode()%4),staff.cast,root.transform,personModels,state.speed);
            worker.working=staff.role=="chef"||staff.state is "taking_order" or "serving" or "cleaning";
            worker.activity=staff.state=="cleaning"?"sweep":staff.state=="taking_order"?"talk":staff.state=="walking_to_serve"||staff.role=="cleaner"&&staff.state=="walking_to_counter"?"tray":null; // The cleaner carries the empty plates back.
            CarriedPlates(worker,worker.activity=="tray");
            var outfit=worker.GetComponent<BusinessOutfit>();if(!outfit)outfit=worker.gameObject.AddComponent<BusinessOutfit>();outfit.Assign(staff.role);
        }
        RemovePeople(livePeople,personModels);
    }
    BusinessActor Actor(string id, Vector3 position, bool seated, float angle, int variant, BusinessPerson person = null, Transform parent=null, Dictionary<string,GameObject> models=null, float? speed=null)
    {
        models??=people;parent??=interior.transform;
        if (!models.TryGetValue(id, out var actor))
        {
            actor = new GameObject(id); actor.transform.SetParent(parent, false); actor.transform.localPosition = position;
            var model = Instantiate(peoplePrefabs[Math.Abs(variant) % peoplePrefabs.Length], actor.transform).transform;
            var renderers = model.GetComponentsInChildren<Renderer>(); var bounds = renderers[0].bounds; foreach (var r in renderers) bounds.Encapsulate(r.bounds);
            float scale = 1.76f / Mathf.Max(.1f, bounds.size.y); model.localScale *= scale; model.localPosition = new Vector3(0, -(bounds.min.y - actor.transform.position.y) * scale, 0);
            var pose = actor.AddComponent<PrototypePerson>(); pose.model = model; pose.seated = seated; var mover = actor.AddComponent<BusinessActor>(); mover.pose = pose; actor.transform.localRotation = Quaternion.Euler(0, angle, 0); models[id] = actor;
            if (person != null) actor.AddComponent<BusinessCast>().LoadPerson(person, pose);
        }
        var motion = actor.GetComponent<BusinessActor>(); motion.speed = speed??frame.speed; motion.seatAtEnd = seated; motion.finalAngle = angle; if (!id.Contains(":") && !id.StartsWith("visitor-")) motion.Direct(position); return motion;
    }
    // A waiter on the way to a table carries the order in both hands.
    void CarriedPlates(BusinessActor waiter,bool on)
    {
        var plates=waiter.transform.Find("Carried plates");if(plates){if(plates.gameObject.activeSelf!=on)plates.gameObject.SetActive(on);return;}if(!on)return;
        plates=Group(waiter.transform,"Carried plates");plates.localPosition=new(0,1.08f,.42f);
        Real(plates,"product_plates",Vector3.zero,0,Even(1));
    }
    void RemovePeople(HashSet<string> live, Dictionary<string,GameObject> models=null) { models??=people;foreach (string id in models.Keys.Where(id => !live.Contains(id)).ToArray()) { Destroy(models[id]); models.Remove(id); } }
    void Rooms(BusinessProperty p)
    {
        if (GalleriaSite(p)) { GalleriaInterior(p); return; }
        if (p.kind == "plaza") { MallInterior(p); return; }
        if(frame.floor>p.floors){AmenitiesInterior(p);return;}
        var units = frame.units ?? Array.Empty<BusinessUnit>();
        string key = frame.floor + ":" + string.Join(";", units.Select(u => u.index + u.type + u.occupied + u.dirty + u.tenant)); bool rebuild = roomKey != key; roomKey = key;
        var liveResidents = new HashSet<string>();
        if(frame.floor==0){LobbyPeople(p,liveResidents);RemovePeople(liveResidents);}
        if (!rebuild){if(frame.floor>0)UpdateRoomResidents(p);return;}
        var old = interior.transform.Find("Rooms"); if (old){old.name="Retired rooms";Destroy(old.gameObject);}
        var rooms = Group(interior.transform, "Rooms");
        if (frame.floor == 0 && p.kind != "plaza")
        {
            Real(rooms,"reception",new(0,.46f,4.9f),0,new(1.4f,1.05f,1.2f),null,"Reception desk");
            Label(rooms, p.name, new(0, 3.5f, 9.55f), .6f);
            foreach (int side in new[] { -1, 1 }) { Sofa(rooms, new(side * 6, .4f, 2), 0); Box(rooms, "Lift doors", new(side * 7.5f, 1.9f, 9.8f), new(2, 2.9f, .1f), metal); }
            DecorateLobby(rooms, p); Interaction(rooms, new(0, 1.2f, 4), new(7, 2, 2), "run"); return;
        }
        int perFloor = p.kind == "hotel" ? 4 : p.kind == "plaza" ? 4 : 3;
        if (p.kind != "plaza")
        {
            // Hallway runner & subtle rear cornice anchor upper cutaway floors cleanly.
            Box(rooms, "Hallway stone floor", new(0, .44f, -7), new(21.9f, .04f, 5.9f), ColorMat("A39A8B"));
            Box(rooms, "Hallway carpet runner", new(0, .47f, -6.5f), new(21.2f, .025f, 2.5f), ColorMat(p.kind == "hotel" ? "355046" : "6E6254"));
            Box(rooms, "Hallway brass edge", new(0, .48f, -5.32f), new(21.2f, .016f, .09f), ColorMat("B89C68"));
            Box(rooms, "Hallway brass edge", new(0, .48f, -7.68f), new(21.2f, .016f, .09f), ColorMat("B89C68"));
            Box(rooms, "Upper elevator core", new(-9.4f, 1.85f, -6.5f), new(1.8f, 2.8f, 1.6f), ColorMat("4D5659"));
        }
        for (int n = 0; n < perFloor; n++)
        {
            int index = (frame.floor - 1) * perFloor + n; if (p.kind == "plaza") index = frame.floor * 4 + n;
            var u = units.FirstOrDefault(u => u.index == index); if (u == null) continue;
            float width = p.kind == "apartments" ? 7 : p.kind == "plaza" ? 7 : 5.4f;
            float x = (n - (perFloor - 1) / 2f) * width;
            var room = Group(rooms, "Unit " + index); room.localPosition = new(x, .44f, 2);
            Box(room, "Timber floor", new(0, -.02f, 0), new(width - .12f, .04f, 12), wood);
            Box(room, "Room partition", new(-width / 2, 1.5f, 0), new(.12f, 3, 12), plaster);
            Box(room, "Cutaway cap", new(-width / 2, 3.02f, 0), new(.18f, .06f, 12.06f), ColorMat("F1EBE0"));
            if (n == perFloor - 1) Box(room, "Room end partition", new(width / 2, 1.5f, 0), new(.12f, 3, 12), plaster);
            Box(room, "Bathroom partition", new(width / 2 - 1.2f, 1.25f, 3.5f), new(2.3f, 2.5f, .1f), plaster);
            Box(room, "Bathroom tile floor", new(width / 2 - 1.25f, .02f, 4.7f), new(2.2f, .035f, 2.3f), ColorMat("A9B7B4"));
            if (p.kind == "plaza")
            {
                Box(room, "Shop fascia plaque", new(0, 2.55f, -5.85f), new(width - .4f, .62f, .1f), ColorMat("243B34"));
                Label(room, string.IsNullOrEmpty(u.tenant) ? "AVAILABLE TO RENT" : u.tenant, new(0, 2.55f, -5.92f), .28f);
                Box(room, "Shop glass", new(0, 1.4f, -5.9f), new(width - .3f, 2.8f, .05f), glass);
                Box(room, "Shop display counter", new(0, .65f, -3), new(width - 1.5f, 1.3f, 1), wood);
            }
            else
            {
                // Half-height cutaway front wall with doorway gap so rooms read as enclosed interiors.
                float wing = Mathf.Max(.6f, (width - 1.55f) * .5f);
                foreach (int side in new[] { -1, 1 }) {
                    Box(room, "Cutaway front wall", new(side * (width * .5f - wing * .5f), .45f, -5.95f), new(wing, .9f, .12f), plaster);
                    Box(room, "Cutaway front cap", new(side * (width * .5f - wing * .5f), .92f, -5.95f), new(wing + .04f, .05f, .16f), ColorMat("F1EBE0"));
                    Box(room, "Door jamb", new(side * .75f, .52f, -5.95f), new(.09f, 1.04f, .16f), wood);
                }
                FurnishGuestRoom(room,p.kind,u.type,width,u.dirty);
                if(p.kind=="hotel"&&u.occupied)Real(room,"suitcase",new(-width/2+.45f,0,3.35f),-70,null,new[]{"405B6A","B5734F","3F6F5A","8E6F7B"}[index%4],"Guest suitcase");
                // Framed Forest & Gold status plaque replaces raw floating white text.
                string status = u.dirty ? "CLEAN" : u.occupied ? "OCCUPIED" : "READY";
                string badgeBg = u.dirty ? "7C4A22" : u.occupied ? "1B4336" : "2B4854";
                float plaqueW = Mathf.Min(width - .9f, 3.2f);
                Box(room, "Room plaque trim", new(0, 1.24f, -5.96f), new(plaqueW + .08f, .44f, .06f), ColorMat("C2A466"));
                Box(room, "Room plaque", new(0, 1.24f, -5.99f), new(plaqueW, .36f, .06f), ColorMat(badgeBg));
                Label(room, (p.kind == "hotel" ? "RM " : "APT ") + (frame.floor * 100 + n + 1) + " · " + status, new(0, 1.24f, -6.04f), .16f);
            }
            Interaction(room, new(0, 1, 0), new(width - .3f, 2, 11), "prices", index);
        }
        UpdateRoomResidents(p);
    }

    // Seats face local -Z.
    void Sofa(Transform parent, Vector3 at, float rotation) => Real(parent,"sofa",at,rotation,new(1.18f,1.05f,1.05f),"6F8A7C","Lounge sofa");

    void Park(Transform parent)
    {
        Box(parent, "Garden lawn", new(0, .05f, 0), new(20, .1f, 20), greenery); Box(parent, "Garden path", new(0, .15f, 0), new(3, .1f, 20), paving); Box(parent, "Garden path", new(0, .15f, 0), new(20, .1f, 3), paving);
        var fountain = Sphere(parent, "Fountain basin", new(0, .45f, 0), new(5, .65f, 5), plaster); Sphere(parent, "Fountain water", new(0, .7f, 0), new(4.5f, .12f, 4.5f), ColorMat("609FA9"));
    }
    void BuildScenery() { BuildSharedCity(); }
    void Interaction(Transform parent, Vector3 center, Vector3 size, string action, int unit = -1)
    {
        var root = Group(parent, "Interaction " + action).gameObject; var collider = root.AddComponent<BoxCollider>(); collider.center = center; collider.size = size;
        var click = root.AddComponent<BusinessClickTarget>(); click.type = "interact"; click.action = action; click.unit = unit;
    }
    Material ColorMat(string hex)
    {
        if (colorCache.TryGetValue(hex, out var value)) return value;
        var m = new Material(plaster); if (ColorUtility.TryParseHtmlString("#" + hex, out var color)) m.color = color; m.mainTexture = null; m.enableInstancing = true; colorCache[hex] = m; return m;
    }
    Transform Group(Transform parent, string name) { var go = new GameObject(name).transform; go.SetParent(parent, false); return go; }
    GameObject Box(Transform parent, string name, Vector3 position, Vector3 size, Material material)
    {
        var go = GameObject.CreatePrimitive(PrimitiveType.Cube); go.name = name; go.transform.SetParent(parent, false); go.transform.localPosition = position; go.transform.localScale = size; go.GetComponent<Renderer>().sharedMaterial = material; Destroy(go.GetComponent<Collider>()); return go;
    }
    GameObject Sphere(Transform parent, string name, Vector3 position, Vector3 size, Material material)
    {
        var go = GameObject.CreatePrimitive(PrimitiveType.Sphere); go.name = name; go.transform.SetParent(parent, false); go.transform.localPosition = position; go.transform.localScale = size; go.GetComponent<Renderer>().sharedMaterial = material; Destroy(go.GetComponent<Collider>()); return go;
    }
    void Label(Transform parent, string words, Vector3 at, float size)
    {
        var go = Group(parent, words).gameObject; go.transform.localPosition = at;
        var text = go.AddComponent<TextMesh>(); text.text = words; text.font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf"); text.fontSize = 80; text.characterSize = size / 10; text.anchor = TextAnchor.MiddleCenter; text.alignment = TextAlignment.Center; text.color = Color.white;
        fontMaterial.mainTexture = text.font.material.mainTexture; go.GetComponent<Renderer>().sharedMaterial = fontMaterial;
    }
    // The shadow map covers just the ground in view: finer shadows close up, and houses keep theirs from further away.
    UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset pipeline; float shadowReach;
    void ReachShadows()
    {
        if (!pipeline) pipeline = UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline as UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset; if (!pipeline) return;
        Shader.SetGlobalFloat("_CityPlainShadows", frame != null && frame.fast ? 1 : 0);
        var eye = viewCamera.transform; float down = -Mathf.Asin(Mathf.Clamp(eye.forward.y, -1, 1)) * Mathf.Rad2Deg - viewCamera.fieldOfView * .5f, high = Mathf.Max(eye.position.y, 1);
        float ground = down > 4 ? high / Mathf.Sin(down * Mathf.Deg2Rad) : 1000, want = Mathf.Clamp(Mathf.Min(ground * 1.12f, 90 + high * 1.6f), 45, 420);
        if (Mathf.Abs(want - shadowReach) < shadowReach * .04f) return; shadowReach = want; pipeline.shadowDistance = want;
    }
    void Update()
    {
        frameTime = Mathf.Lerp(frameTime, Time.unscaledDeltaTime, .05f);
        if (frame?.meter == true)
        {
            metricFrames.Add(Time.unscaledDeltaTime * 1000); metricTime += Time.unscaledDeltaTime;
            if (metricTime >= 2 && metricFrames.Count > 0)
            {
                metricFrames.Sort(); var sample = new BusinessMetrics { type = "performance", fps = metricFrames.Count / metricTime, p95 = metricFrames[(int)((metricFrames.Count - 1) * .95f)], samples = metricFrames.Count };
#if UNITY_WEBGL && !UNITY_EDITOR
                BusinessUnityEvent(JsonUtility.ToJson(sample));
#endif
                metricFrames.Clear(); metricTime = 0;
            }
        }
        var mouse = Mouse.current;
#if UNITY_EDITOR
        inputFocus = UnityEditor.EditorWindow.focusedWindow != null && UnityEditor.EditorWindow.focusedWindow.GetType().Name == "GameView";
#endif
        if (inputFocus && mouse != null)
        {
            Vector2 delta = mouse.delta.ReadValue(); var flat = Quaternion.Euler(0, yaw, 0);
            if (mouse.leftButton.wasPressedThisFrame) mouseDown = mouse.position.ReadValue();
            if (mouse.leftButton.isPressed) target += flat * new Vector3(-delta.x, 0, -delta.y) * distance * .0011f;
            if (mouse.rightButton.isPressed) { yaw += delta.x * .18f; pitch = Mathf.Clamp(pitch - delta.y * .15f, 8, 78); }
#if !UNITY_WEBGL || UNITY_EDITOR
            Zoom(-mouse.scroll.ReadValue().y / 120);
#endif
            if (mouse.leftButton.wasReleasedThisFrame && Vector2.Distance(mouseDown, mouse.position.ReadValue()) < 6)
            {
                if (Physics.Raycast(viewCamera.ScreenPointToRay(mouse.position.ReadValue()), out var hit))
                {
                    var click = hit.collider.GetComponentInParent<BusinessClickTarget>();
                    if (click) Emit(click);
                }
            }
        }
        target.x = Mathf.Clamp(target.x, -320, 610); target.z = Mathf.Clamp(target.z, target.x < -40 && target.x > -290 ? -480 : -320, 450); CameraPose(false);
        streetTimer+=Time.unscaledDeltaTime;if(streetTimer>.35f){streetTimer=0;UpdateStreetInteriors();}
        foreach (var label in labels) if (label) label.gameObject.SetActive(false);
        markerTime += Time.unscaledDeltaTime;
        if(markerTime>.2f&&frame!=null)
        {
            markerTime=0;var markers=MapMarkers();
#if UNITY_WEBGL && !UNITY_EDITOR
            BusinessUnityEvent(JsonUtility.ToJson(new BusinessMarkers{type="markers",items=markers.ToArray()}));
#endif
        }
        

        RunCityClock();
        AnimateScenery();
        UpdateWeather();
        UpdateSharedCity();
        RunResidents(); ShowCrew();
        UpdateEffects();
    }
    public const string MountainLand = "Mountain land";
    void CameraPose(bool instant)
    {
        viewCamera.nearClipPlane = Mathf.Clamp(distance*.002f,.08f,1.2f);
        FollowBike();
        var position = target + Quaternion.Euler(pitch, yaw, 0) * new Vector3(0, 0, -distance); position.y = Mathf.Max(1.8f, position.y);
        // Stay above the hills around the city when the view swings out over them.
        if (Physics.Raycast(new Vector3(position.x, 500, position.z), Vector3.down, out var hill, 520, 1 << 2) && hill.collider.name == MountainLand) position.y = Mathf.Max(position.y, hill.point.y + 14);
        viewCamera.transform.position = instant ? position : Vector3.Lerp(viewCamera.transform.position, position, 1 - Mathf.Exp(-10 * Time.unscaledDeltaTime)); viewCamera.transform.LookAt(target); ReachShadows();
        var look=viewCamera.transform.forward;var across=new Vector2(look.x,look.z).normalized;
        Shader.SetGlobalVector("_MallCut",new Vector4(mallCutFloor,mallOpen?1:0,across.x,across.y));
        // Neighbouring buildings open where they would hide the room the player is running.
        var room=!mallOpen&&IsInteriorView()?frame.properties.FirstOrDefault(p=>p.id==frame.focus):null;
        Shader.SetGlobalVector("_RoomView",room==null?Vector4.zero:new Vector4(room.x,room.z,SelectedFloorHeight(room)+.46f,12.5f));
    }
    void Emit(BusinessClickTarget target)
    {
        string json = target.type == "interact" ? "{\"type\":\"interact\",\"action\":\"" + target.action + "\"" + (target.unit >= 0 ? ",\"id\":" + target.unit : "") + "}" : "{\"type\":\"" + target.type + "\",\"id\":\"" + target.id + "\"}";
        EmitJson(json);
    }
    static void EmitJson(string json)
    {
#if UNITY_WEBGL && !UNITY_EDITOR
        BusinessUnityEvent(json);
#else
        Debug.Log("Unity interaction: " + json);
#endif
    }
}
public sealed class BusinessClickTarget : MonoBehaviour { public string type, id, action; public int unit = -1; }

[Serializable] public class BusinessMetrics { public string type; public float fps, p95; public int samples; }
[Serializable] public class BusinessMarker { public string id; public float x,y; public bool compact; }
[Serializable] public class BusinessMarkers { public string type; public BusinessMarker[] items; }
