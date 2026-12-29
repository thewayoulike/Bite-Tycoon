# Map audit

Written by `MapAudit.Batch` from the project files. Complete lists: `artifacts/map-audit/*.csv`.

## What is in the game

| kind | count |
|---|---|
| Mesh | 500 |
| GameObject | 234 |
| Material | 222 |
| Texture2D | 60 |
| Shader | 17 |
| TextAsset | 7 |
| MonoScript | 5 |
| VolumeProfile | 1 |
| SceneAsset | 1 |

## Scenes, lights and volumes

**Assets/Scenes/BusinessSimulatorWeb.unity**: 4 nodes, 0 renderers

- light `Golden daylight`: Directional, 2.5, shadows Soft
- volume `Cinematic color and bloom`: Tonemapping, ColorAdjustments, Bloom, Vignette
- decal projectors: 0, terrains: 0, reflection probes: 0
- grass, flowers, forest, boulders, trails, wakes, footprints, sky, light beams and lamps are made while the game runs (`NaturalGrassPatches`, `ForestTrees`, `CityStones`, `BusinessTrails`, `BusinessSky`, `CityLightBeams`)

## City prefab `Assets/ComparisonPrepared/ComparisonCity.prefab`

| group | nodes | triangles | plain blocks |
|---|---|---|---|
| Parcel | 656 | 579820 | 267 |
| OuterLegacy | 24 | 278626 | 12 |
| OuterMarket | 21 | 42226 | 10 |
| City | 55 | 439506 | 37 |
| Eastport Airport | 577 | 483443 | 69 |
| Named factories | 1433 | 1782241 | 117 |
| Mall campus | 7 | 29124 | 4 |
| Residential neighbourhood | 104 | 557092 | 1 |
| Civic street | 57 | 75567 | 16 |
| Eastgate Railway | 432 | 412358 | 74 |
| Lot | 28 | 36761 | 14 |
| Town services | 6 | 6312 | 3 |
| Relocated civic buildings | 14 | 18650 | 4 |
| Eastgate city petrol station | 31 | 35467 | 4 |
| Comparison airport maintenance | 2 | 998 | 1 |
| PassengerTrain | 13 | 5990 | 5 |
| Airliner | 4 | 7696 | 0 |
| FishingBoat | 14 | 10167 | 0 |
| Yacht | 14 | 12351 | 0 |
| Sailboat | 14 | 10833 | 0 |
| FreightTrain | 24 | 57843 | 0 |
| CITY neighbourhood | 10 | 274474 | 0 |
| City look road markings | 1 | 4102 | 0 |
| Mountains and forest | 3 | 29600 | 0 |
| Mall hall | 5 | 24949 | 0 |
| Mall wing | 4 | 10695 | 0 |

### Plain blocks that show most (right-angled, no bevels)

| where | copies | triangles | material |
|---|---|---|---|
| Parcel / solid.# | 51 | 1748 | City-solid |
| OuterLegacy / Original district # land | 4 | 2508 | Shared land |
| OuterMarket / Market district # land | 4 | 2508 | Shared land |
| Parcel / lit.# | 47 | 34 | City-lit |
| OuterLegacy / Original district # lit | 2 | 6360 | Shared lit |
| OuterMarket / Market district # solid | 2 | 4164 | Shared solid |
| Parcel / masonry.# | 28 | 10 | City-masonry |
| OuterLegacy / Original district # masonry | 2 | 12 | Shared masonry |
| OuterLegacy / Original district # solid | 1 | 27408 | Shared solid |
| OuterLegacy / Original district # glass | 1 | 21228 | Shared glass |
| City / Seabright Waterfront wood | 1 | 2064 | Shared wood |
| Residential neighbourhood / Houses - shared material | 1 | 1014 | cedar |
| Eastport Airport / Eastport Airport lit | 1 | 5361 | City-lit |
| Parcel / lit-base | 15 | 130 | City-lit |
| Named factories / Factory / EASTPORT STEEL lit | 1 | 1084 | City-lit |
| Parcel / glass-base | 13 | 12 | City-glass |
| Mall campus / Mall campus lit | 1 | 312 | City-lit |
| Eastgate Railway / Railway line slabs | 1 | 24 | Shared paving |
| Parcel / masonry-base | 6 | 290 | City-masonry |
| Parcel / paint-base | 9 | 62 | City-paint-2F6B43 |
| Eastport Airport / Eastport Airport slabs | 1 | 30 | Shared paving |
| Eastgate Railway / Scenery Container # tint | 49 | 156 | City-tint-c0503f |
| Named factories / Factory / SEABRIGHT BREWERY lit | 1 | 1950 | City-lit |
| Named factories / Factory / CITY RECYCLING lit | 1 | 1487 | City-lit |
| Named factories / Factory / OAK GLASSWORKS lit | 1 | 1640 | City-lit |
| Named factories / Factory / GREENFIELD DAIRY lit | 1 | 1194 | City-lit |
| Parcel / glass.# | 27 | 10 | City-glass |
| Named factories / Factory / OAK GLASSWORKS windows | 1 | 200 | City-glass |
| Civic street / City look / CivicCollege masonry | 2 | 64 | City-masonry |
| Civic street / City look / CivicTheatre lit | 2 | 873 | City-lit |
| Parcel / solid | 1 | 1448 | City-solid |
| Civic street / City look / CivicLeisure lit | 2 | 274 | City-lit |
| Town services / City look / TownFire solid | 1 | 5274 | City-solid |
| Parcel / masonry | 1 | 30 | City-masonry |
| Town services / City look / TownFire masonry | 1 | 60 | City-masonry |
| Relocated civic buildings / City look / TownSchool masonry | 1 | 64 | City-masonry |
| Civic street / City look / CivicArts lit | 1 | 231 | City-lit |
| Civic street / City look / CivicCommunity lit | 1 | 202 | City-lit |
| Parcel / lit-closed | 4 | 8 | City-lit |
| Eastgate city petrol station / City look / TownPetrol lit | 1 | 1724 | City-lit |
| Lot / City look / TownBakery lit | 1 | 291 | City-lit |
| City / school facade | 1 | 12 | Shared facade |
| City / clinic facade | 1 | 12 | Shared facade |
| City / library facade | 1 | 12 | Shared facade |
| Lot / barber-pharmacy facade | 1 | 12 | Shared facade |
| Lot / gym-hardware facade | 1 | 12 | Shared facade |
| Lot / barber-pharmacy glass | 1 | 252 | Shared glass |
| Lot / gym-hardware glass | 1 | 252 | Shared glass |
| City / clinic glass | 1 | 264 | Shared glass |
| City / library glass | 1 | 264 | Shared glass |

## Models (234)

Flagged (61):

| model | triangles | flat to an axis | flags |
|---|---|---|---|
| Free Food-BreakfastTime/Models/Free_CheeseSlice.fbx | 12 | 100% | blocky very-few-triangles |
| Free Food-BreakfastTime/Models/Free_Note.fbx | 12 | 100% | blocky very-few-triangles |
| Free Food-BreakfastTime/Models/Free_SugarCubes.fbx | 12 | 100% | blocky very-few-triangles |
| Prototype/Art/Kenney/Furniture/tableCoffee.glb | 252 | 100% | blocky |
| Prototype/Art/CityLook/CommercialHotel.glb | 2398 | 100% | blocky |
| Prototype/Art/CityLook/CommercialHotelRose.glb | 2126 | 100% | blocky |
| Prototype/Art/CityLook/CommercialRow.glb | 1972 | 100% | blocky |
| Prototype/Art/CityLook/CommercialRowCool.glb | 1376 | 100% | blocky |
| Prototype/Art/CityLook/CommercialShowroom.glb | 826 | 99% | blocky |
| Prototype/Art/CityLook/CommercialShowroomTeal.glb | 826 | 99% | blocky |
| Prototype/Art/CityLook/CommercialBank.glb | 1394 | 99% | blocky |
| Prototype/Art/CityLook/CommercialBrick.glb | 1614 | 99% | blocky |
| Prototype/Art/CityLook/CommercialMarket.glb | 654 | 98% | blocky |
| Prototype/Art/Kenney/Furniture/televisionModern.glb | 72 | 97% | blocky |
| Prototype/Art/CityLook/CommercialStore.glb | 1892 | 96% | blocky |
| Prototype/Art/CityLook/CommercialStoreGrey.glb | 1892 | 96% | blocky |
| Prototype/Art/CityLook/CommercialStoreSage.glb | 1892 | 96% | blocky |
| Prototype/Art/CityLook/CommercialMansard.glb | 1420 | 94% | blocky |
| Prototype/Art/CityLook/CivicTheatre.glb | 6867 | 92% | blocky |
| Prototype/Art/house.glb | 3978 | 91% | blocky |
| Prototype/Migration/Residence.prefab | 3978 | 91% | blocky |
| Prototype/Art/CityLook/Prepared/TradeSymbols.prefab | 21648 | 85% | one-material |
| Prototype/Art/CityLook/TradeSymbols.glb | 21648 | 85% | one-material |
| Brick Project Studio/Apartment Kit/Common/Models/Apt_Furniture_01.fbx | 29032 | 64% | one-material flat-uv |
| Brick Project Studio/Apartment Kit/Common/Models/Apt_Furniture_02.fbx | 15822 | 57% | one-material |
| Brick Project Studio/Fast Food Restaurant Kit/Common/Models/FFK_FurnitureProps_01.fbx | 49532 | 51% | one-material flat-uv |
| Brick Project Studio/Apartment Kit/Common/Models/Apt_Props_01.fbx | 43710 | 35% | one-material flat-uv |
| ComparisonPrepared/ItemSteak.prefab | 944 | 29% | one-material |
| ComparisonPrepared/ServedMeal.prefab | 944 | 29% | one-material |
| RPG Food & Drinks Pack/Models/Steak.fbx | 944 | 29% | one-material |
| ComparisonPrepared/ItemPie.prefab | 927 | 26% | one-material |
| RPG Food & Drinks Pack/Models/Pie.fbx | 927 | 26% | one-material |
| ComparisonPrepared/ItemBread.prefab | 404 | 13% | one-material |
| RPG Food & Drinks Pack/Models/Bread.fbx | 404 | 13% | one-material |
| ComparisonPrepared/Watermelon.prefab | 866 | 6% | one-material |
| RPG Food & Drinks Pack/Models/Watermelon.fbx | 866 | 6% | one-material |
| Prototype/Art/CityLook/ForestGiantA.glb | 19460 | 1% | one-material |
| Prototype/Art/CityLook/ForestGiantB.glb | 21716 | 1% | one-material |
| Prototype/Art/CityLook/Prepared/TreeBirch.prefab | 14888 | 0% | one-material |
| Prototype/Art/CityLook/TreeBirch.glb | 14888 | 0% | one-material |
| Prototype/Art/CityLook/Prepared/TreeLinden.prefab | 15862 | 0% | one-material |
| Prototype/Art/CityLook/TreeLinden.glb | 15862 | 0% | one-material |
| Prototype/Art/CityLook/Prepared/TreeMaple.prefab | 15288 | 0% | one-material |
| Prototype/Art/CityLook/TreeMaple.glb | 15288 | 0% | one-material |
| Prototype/Art/CityLook/ForestPalm.glb | 3466 | 0% | one-material |
| Prototype/Art/CityLook/Prepared/TreePlane.prefab | 15378 | 0% | one-material |
| Prototype/Art/CityLook/TreePlane.glb | 15378 | 0% | one-material |
| Prototype/Art/CityLook/Prepared/TreeOak.prefab | 15460 | 0% | one-material |
| Prototype/Art/CityLook/TreeOak.glb | 15460 | 0% | one-material |
| Prototype/Art/CityLook/Prepared/TreeSpruce.prefab | 5129 | 0% | one-material |
| Prototype/Art/CityLook/TreeSpruce.glb | 5129 | 0% | one-material |
| Prototype/Art/CityLook/Prepared/TreePine.prefab | 5129 | 0% | one-material |
| Prototype/Art/CityLook/TreePine.glb | 5129 | 0% | one-material |
| Prototype/Art/CityLook/ForestKapok.glb | 13894 | 0% | one-material |
| Prototype/Art/CityLook/Prepared/TreeCherry.prefab | 15196 | 0% | one-material |
| Prototype/Art/CityLook/TreeCherry.glb | 15196 | 0% | one-material |
| Prototype/Art/CityLook/ForestBush.glb | 3076 | 0% | one-material |
| Prototype/Art/CityLook/ForestBanana.glb | 1138 | 0% | one-material |
| Prototype/Art/CityLook/ForestFern.glb | 760 | 0% | one-material |
| Prototype/Art/CityLook/ForestPalmLow.glb | 3074 | 0% | one-material |

## Materials (222)

67 are one plain colour without any texture or relief:

- ComparisonPrepared/Materials/266fb6016862b8b4ba1eec482c572c21-2100000.mat
- ComparisonPrepared/Materials/33ecdea59ca45c24b9402b2278ad7161-2100000.mat
- ComparisonPrepared/Materials/3bded00981e95504a8e47f996835ca9a-2100000.mat
- ComparisonPrepared/Materials/4cd790ac0d37bdc46970f6688c6b5070-2100000.mat
- ComparisonPrepared/Materials/6147ae41bc501ae42a2d353507d28e81-2100000.mat
- ComparisonPrepared/Materials/70aaaf953109828498457c073881e075-2100000.mat
- ComparisonPrepared/Materials/7a6ea77746828b94ab099afff5a6965b-2100000.mat
- ComparisonPrepared/Materials/8026647eecafaeb43b476f1c17ce6e8c-2100000.mat
- ComparisonPrepared/Materials/fc572b7f1f43b3a42810a51f8c8ee969-2100000.mat
- Prototype/Art/Original/City/Prepared/Brass-hardware.mat
- Prototype/Art/Original/City/Prepared/Dark-metal.mat
- Prototype/Art/Original/City/Prepared/Solar-panels.mat
- Prototype/Art/Original/City/Prepared/Window-glass.mat
- Prototype/Detailed/Materials/Aged brass.mat
- Prototype/Detailed/Materials/Belt rubber.mat
- Prototype/Detailed/Materials/Blackened steel.mat
- Prototype/Detailed/Materials/Clear architectural glass.mat
- Prototype/Detailed/Materials/Ivory terrazzo.mat
- Prototype/Detailed/Materials/Juniper green enamel.mat
- Prototype/Detailed/Materials/Leaf accents.mat
- Prototype/Detailed/Materials/Natural canvas.mat
- Prototype/Detailed/Materials/Package 0.mat
- Prototype/Detailed/Materials/Package 1.mat
- Prototype/Detailed/Materials/Package 2.mat
- Prototype/Detailed/Materials/Package 3.mat
- Prototype/Detailed/Materials/Package 4.mat
- Prototype/Detailed/Materials/Package 5.mat
- Prototype/Detailed/Materials/Package 6.mat
- Prototype/Detailed/Materials/Planting soil.mat
- Prototype/Detailed/Materials/POS screen.mat
- Prototype/Detailed/Materials/Produce 0.mat
- Prototype/Detailed/Materials/Produce 1.mat
- Prototype/Detailed/Materials/Produce 2.mat
- Prototype/Detailed/Materials/Produce 3.mat
- Prototype/Detailed/Materials/Saddle leather.mat
- Prototype/Detailed/Materials/Sage tiles.mat
- Prototype/Detailed/Materials/Stainless steel.mat
- Prototype/Detailed/Materials/Terracotta pottery.mat
- Prototype/Detailed/Materials/Warm luminous glass.mat
- Prototype/Detailed/Materials/Warm mineral plaster.mat

## Textures: 60 (see textures.csv)

## Boxes and balls made by code while the game runs

| script | places in code |
|---|---|
| BusinessMallInterior.cs | 65 |
| BusinessGameBridge.cs | 37 |
| BusinessMallArchitecture.cs | 33 |
| BusinessVenueDetail.cs | 26 |
| BusinessSignage.cs | 17 |
| BusinessElectronicsInterior.cs | 15 |
| BusinessDiningFurniture.cs | 11 |
| BusinessRestaurantCharacter.cs | 10 |
| BusinessRetailStoreys.cs | 10 |
| BusinessRealItems.cs | 7 |
| BusinessSharedCity.cs | 6 |
| BusinessApartmentCharacter.cs | 5 |
| BusinessRoomDesigns.cs | 5 |
| CityOccupancy.cs | 4 |
| BusinessOwnershipHighlights.cs | 3 |
| BusinessTradeSigns.cs | 3 |
| CityTrafficSignals.cs | 3 |
| BusinessStreetInteriors.cs | 2 |
| BusinessEffects.cs | 1 |
| BusinessOutfit.cs | 1 |
