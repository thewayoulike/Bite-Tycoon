using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;

// Makes every city business recognisable: its nameboard hangs over the real shopfront,
// and a rooftop board with a symbol says what it sells from the air.
public sealed partial class BusinessGameBridge
{
    public GameObject tradeSymbols;
    // Kit measurements for each building style: nameboard height and depth, then roof board height and depth.
    static readonly (string style,float y,float z,float roof,float back)[] ShopFaces={
        ("CommercialStore",5.05f,-7.42f,13.1f,-5.6f),("CommercialShowroom",4.3f,-5.85f,9.1f,-4.4f),("CommercialArcade",5.25f,-7.4f,10.3f,-4f),
        ("CommercialRowCool",4.35f,-6.95f,11.2f,-5.4f),("CommercialRow",4.35f,-6.95f,14.2f,-5.4f),("CommercialMarket",5.2f,-7.75f,7.6f,-6.2f),
        ("StorefrontDiner",4.6f,-8.42f,7.2f,-7.6f),("StorefrontCafe",4.62f,-8.4f,6.8f,-7.5f),("StorefrontBistro",4.5f,-8.4f,9.3f,1),("StorefrontModern",5.4f,-9.8f,5.9f,-7.6f),("TownGrocer",5.6f,-7.8f,6.4f,-6),
        ("CommercialBank",4.9f,-7.35f,13.6f,-5.4f),("CommercialOffice",5.1f,-7.95f,15.6f,-4.6f),("CommercialGlass",5.1f,-7.95f,32.1f,-4.6f),
        // Lodging only needs its nameboard; it has no rooftop trade board.
        ("CommercialHotel",4.95f,-8.2f,0,0),("CommercialFlats",3.5f,-6.1f,0,0),("CommercialMansard",4.6f,-7.1f,0,0),("CommercialBrick",4.4f,-7.2f,0,0),("CommercialBuff",4.4f,-7.2f,0,0)};
    static readonly Dictionary<string,(string word,string board)> Trades=new(){
        {"barber",("BARBER","8E2F35")},{"pharmacy",("PHARMACY","1F6B43")},{"bakery",("BAKERY","8A4F22")},{"florist",("FLORIST","A33F6B")},
        {"laundry",("LAUNDRY","24669A")},{"hardware",("HARDWARE","9A4A1F")},{"bookshop",("BOOKS","5B3A78")},{"petshop",("PET SHOP","7A5228")},
        {"salon",("HAIR SALON","A33F6B")},{"optician",("OPTICIAN","1F5E73")},{"electronics",("ELECTRONICS","23407A")},{"clothing",("CLOTHING","24669A")},
        {"gym",("GYM","8E2F35")},{"dentist",("DENTIST","1D7A78")},{"repair",("PHONE REPAIRS","23407A")},{"estateagent",("ESTATE AGENT","8E2F35")},
        {"bank",("BANK","1E4B45")},{"garage",("GARAGE","8E2F35")},{"cafe",("CAFE","6B4024")},{"office",("OFFICES","2F4854")},
        {"toys",("TOYS","B0522B")},{"jeweller",("JEWELLER","3B2E5E")},{"furniture",("FURNITURE","1D6E69")},{"music",("RECORDS","5B3A78")},
        {"sports",("SPORTS","1F6B43")},{"clinic",("DOCTORS","A8322F")},{"vet",("VETS","1D7A78")},{"butcher",("BUTCHER","8E2F35")},
        {"greengrocer",("GREENGROCER","2F7A3C")},{"shoes",("SHOES","7A4A26")},{"tailor",("TAILOR","5B3A78")},{"photo",("PHOTO STUDIO","2F4854")},
        {"gallery",("ART GALLERY","6E4A2C")},{"spa",("SPA","1D7A78")},{"icecream",("ICE CREAM","B5476F")},{"nursery",("NURSERY","24669A")},
        {"driving",("DRIVING SCHOOL","24669A")},{"restaurant",("RESTAURANT","8E3B26")},{"shop",("SUPERMARKET","1F6B43")}};

    // The baked building on this property's plot, if it is one of the city kit's shops.
    Transform ShopModel(BusinessProperty p)
    {
        if(!p.preserveExterior||!sharedCity)return null;
        var parcel=sharedCity.Find("Parcel:"+p.siteId)??(p.siteId?.StartsWith("site-")==true?sharedCity.Find("Lot:"+p.siteId.Substring(5)):null);
        return parcel?parcel.Cast<Transform>().FirstOrDefault(t=>t.name.StartsWith("City look / Commercial")||t.name.StartsWith("City look / Storefront")||t.name.StartsWith("City look / Town")):null;
    }
    static (float y,float z,float roof,float back)? ShopFace(Transform shop)
    {
        if(shop)foreach(var f in ShopFaces)if(shop.name.StartsWith("City look / "+f.style))return (f.y,f.z,f.roof,f.back);
        return null;
    }
    // Hang a board over the shop's own entrance, whichever street it faces.
    void FaceShopfront(Transform sign,BusinessProperty p)
    {
        if(StorefrontPoint(sign.parent,p,false) is {} own){sign.position=own;return;}
        var shop=ShopModel(p);if(!(ShopFace(shop) is {} face))return;
        sign.position=shop.TransformPoint(new(0,face.y,face.z));sign.rotation=shop.rotation;
    }
    void RooftopTradeSign(Transform root,BusinessProperty p,Bounds building)
    {
        if(!tradeSymbols||p.offer=="lease"&&!p.owned)return;
        string trade=p.kind=="cityshop"?p.cityCategory??"":p.kind;if(!Trades.TryGetValue(trade,out var look))return;
        var shop=ShopModel(p);var face=ShopFace(shop);
        var own=StorefrontPoint(root,p,true);if(own!=null)look.word=StorefrontPlans[StorefrontStyle(p)].word;
        if(face==null&&own==null&&p.kind!="cityshop")return;
        var sign=Group(root,"Rooftop trade sign");
        if(own is {} spot)sign.position=spot;
        else if(face is {} f){if(p.terrace&&shop.name.EndsWith("Bistro")){f.roof=6.2f;f.back=-7.4f;}sign.position=shop.TransformPoint(new(0,f.roof,f.back));sign.rotation=shop.rotation;}
        else sign.position=new(building.center.x,building.max.y+.1f,building.center.z-building.extents.z*.45f);
        sign.localScale=Vector3.one*1.3f;
        float width=Mathf.Clamp(look.word.Length*.86f+1.2f,5.4f,10.4f);
        var board=ColorMat(look.board);var edge=ColorMat("F0D9A2");illuminatedSigns[edge]=edge.color;signsAtNight=null;
        Box(sign,"Trade board",new(0,.95f,0),new(width,1.7f,.2f),board);
        foreach(int side in new[]{-1,1}){
            Box(sign,"Trade board edge",new(0,.95f+side*.88f,0),new(width+.14f,.09f,.28f),edge);
            Box(sign,"Trade board post",new(side*width*.36f,-.35f,.12f),new(.14f,1.5f,.14f),metal);
            // Readable from the street in front and from the air behind.
            var words=Group(sign,"Trade words");words.localPosition=new(0,.95f,0);words.localRotation=Quaternion.Euler(0,side<0?0:180,0);
            NeonWords(words,look.word,new(0,0,-.13f),width-.8f,1.16f,"FFF3D6");
            words.GetComponentInChildren<TextMesh>().fontStyle=FontStyle.Bold;
        }
        foreach(var source in tradeSymbols.GetComponentsInChildren<MeshRenderer>(true))if(source.name.EndsWith("-"+trade)){
            var icon=Instantiate(source.gameObject,sign);icon.name="Trade symbol";
            icon.transform.localPosition=new(0,2.35f,0);icon.transform.localRotation=Quaternion.identity;icon.transform.localScale=Vector3.one;
        }
        foreach(var renderer in sign.GetComponentsInChildren<Renderer>())renderer.shadowCastingMode=ShadowCastingMode.Off;
        MergeBoxes(sign);
    }
}
