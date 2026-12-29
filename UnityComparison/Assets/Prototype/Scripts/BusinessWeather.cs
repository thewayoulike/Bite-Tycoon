using UnityEngine;

public sealed partial class BusinessGameBridge
{
    ParticleSystem rainDrops,snowflakes;
    void CreateWeather()
    {
        rainDrops=Precipitation("City rain",false);snowflakes=Precipitation("City snow",true);
    }
    ParticleSystem Precipitation(string name,bool snow)
    {
        var effect=new GameObject(name).AddComponent<ParticleSystem>();effect.Stop(true,ParticleSystemStopBehavior.StopEmittingAndClear);
        var main=effect.main;main.startLifetime=snow?7:2;main.startSpeed=0;main.startSize=snow?.085f:.025f;main.startColor=snow?new Color(.93f,.95f,1,.85f):new Color(.7f,.83f,.9f,.4f);main.maxParticles=snow?850:1200;main.simulationSpace=ParticleSystemSimulationSpace.World;
        var shape=effect.shape;shape.shapeType=ParticleSystemShapeType.Box;shape.scale=new Vector3(55,1,55);
        var velocity=effect.velocityOverLifetime;velocity.enabled=true;velocity.space=ParticleSystemSimulationSpace.World;velocity.y=snow?-2.2f:-20;velocity.x=snow?.4f:1.4f;
        var emission=effect.emission;emission.rateOverTime=0;
        var renderer=effect.GetComponent<ParticleSystemRenderer>();renderer.sharedMaterial=smokeMaterial;if(!snow){renderer.renderMode=ParticleSystemRenderMode.Stretch;renderer.lengthScale=5;renderer.velocityScale=.025f;}
        effect.Play();return effect;
    }
    void UpdateWeather()
    {
        if(frame==null||!rainDrops)return;
        bool inside=!string.IsNullOrEmpty(frame.focus)&&frame.detail!="exterior"&&frame.detail!="street";
        viewCamera.clearFlags=inside?CameraClearFlags.SolidColor:CameraClearFlags.Skybox;
        viewCamera.backgroundColor=frame.night?new Color(.18f,.23f,.25f):new Color(.64f,.68f,.65f);
        var position=new Vector3(target.x,23,target.z);rainDrops.transform.position=position;snowflakes.transform.position=position;
        var rain=rainDrops.emission;rain.rateOverTime=inside?0:Mathf.Clamp01(frame.rain)*(frame.fast?160:400);
        var snow=snowflakes.emission;snow.rateOverTime=inside?0:Mathf.Clamp01(frame.snow)*(frame.fast?35:100);
        if(inside){rainDrops.Clear();snowflakes.Clear();}
        // Clouds draw over within a few seconds: hardly any direct sun, faint soft shadows and cooler light. Then the sun comes back.
        cloudCover=skyShown==""?WantedCover():Mathf.MoveTowards(cloudCover,WantedCover(),Time.unscaledDeltaTime/3.5f);
        var sun=lighting.sun;if(sunShade<0)sunShade=sun.shadowStrength;
        sun.intensity=(frame.night?.7f:2.5f)*(1-(inside?.45f:frame.night?.6f:.87f)*cloudCover);
        sun.shadowStrength=sunShade*(1-(inside?.4f:.85f)*cloudCover);
        sun.color=Color.Lerp(frame.night?new Color(1,.65f,.36f):new Color(1,.93f,.82f),frame.night?new Color(.62f,.68f,.8f):new Color(.84f,.9f,1),cloudCover);
    }
    // 0 = open sky, 1 = closed grey cloud, as while it rains or snows.
    float cloudCover,sunShade=-1;
    float WantedCover()=>Mathf.Max(Mathf.Clamp01(Mathf.Max(frame.rain,frame.snow)*1.2f),frame.weather=="cloudy"?.6f:frame.weather=="wind"?.2f:0);
}
