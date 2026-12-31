#ifndef BUSINESS_CITY_LIGHTING
#define BUSINESS_CITY_LIGHTING
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

#if defined(MAIN_LIGHT_CALCULATE_SHADOWS) && defined(_SHADOWS_SOFT) && !defined(_MAIN_LIGHT_SHADOWS_SCREEN)
#define CITY_SOFT_SHADOWS
// Real shadows are crisp where a thing meets the ground and blur the further they fall, because the
// sun is a disc. First find how far away the thing in the light is, then blur by that much.
// WebGL cannot read the depth in a shadow map, only ask "is anything between here and the sun?", so
// the distance comes from asking that question again from points higher and higher up the sunbeam.
#define SUN_WIDTH .045   // metres of blur for every metre the shadow falls (a slightly hazy sun)
#define SUN_REACH 18.0   // metres after which a shadow gets no softer
// The same spread of points everywhere: turning it from pixel to pixel leaves dots in the shadow edge.
float2 SunDisc(int i, int count)
{
    float angle = i * 2.39996323, s, c; sincos(angle, s, c);
    return float2(c, s) * sqrt((i + .5) / count);
}
float _CityPlainShadows;
half CitySunlight(float4 at, half3 normal)
{
    float4x4 map = _MainLightWorldToShadow[0];
    float3 across = map[0].xyz, up = map[1].xyz, sun = _MainLightPosition.xyz;
    float2 metre = float2(length(across), length(up)); float rise = dot(map[2].xyz, sun), texel = _MainLightShadowmapSize.x / metre.x;
    // The surface itself tilts away under a wide blur; follow it so it does not shade itself.
    float facing = max(dot(normal, sun), .12); float2 tilt = -float2(dot(normal, across) / metre.x, dot(normal, up) / metre.y) / facing;
    float skin = texel * (.5 / facing - .4); // slanting cloth and roofs need more room before they count as shading themselves
    float search = max(SUN_WIDTH * SUN_REACH * .6, texel * 1.5); float hits = 0, high = 0;
    [loop] for (int i = 0; i < 12; i++)
    {
        float2 o = SunDisc(i, 12); o *= length(o) * search; /* closer together in the middle, to catch thin posts */ float lift = clamp(dot(o, tilt), -search, search * 8) + .03 + skin;
        float step_ = (i * 5 % 12 + .5) / 12; float3 c = float3(at.xy + o * metre, at.z + lift * rise);
        hits += 1 - SAMPLE_TEXTURE2D_SHADOW(_MainLightShadowmapTexture, sampler_LinearClampCompare, c);
        high += 1 - SAMPLE_TEXTURE2D_SHADOW(_MainLightShadowmapTexture, sampler_LinearClampCompare, float3(c.xy, c.z + step_ * step_ * SUN_REACH * rise));
    }
    if (hits < .01) return 1;
    float far_ = high / hits; float blur = clamp(far_ * far_ * SUN_REACH * SUN_WIDTH, texel * 1.5, max(search, texel * 1.5)); half open_ = 0;
    [loop] for (int k = 0; k < 26; k++)
    {
        float2 o = SunDisc(k, 26) * blur; float lift = clamp(dot(o, tilt), -blur, blur * 8) + .01 + skin;
        open_ += SAMPLE_TEXTURE2D_SHADOW(_MainLightShadowmapTexture, sampler_LinearClampCompare, float3(at.xy + o * metre, at.z + lift * rise));
    }
    return lerp(1, open_ / 26, GetMainLightShadowParams().x);
}
#endif

Light CityMainLight(float3 positionWS, half3 normal)
{
    Light light = GetMainLight();
#if defined(MAIN_LIGHT_CALCULATE_SHADOWS)
    // The city ground extends well beyond the shadow camera. Sampling the
    // clamped edge of its atlas there stretches one texel into a horizon stripe,
    // particularly at the low evening sun angle.
    half fade = GetMainLightShadowFade(positionWS);
    if (fade >= 1) return light;
    float4 shadowCoord = TransformWorldToShadowCoord(positionWS);
#if !defined(_MAIN_LIGHT_SHADOWS_SCREEN)
    if (any(shadowCoord.xy < 0) || any(shadowCoord.xy > 1)
        || shadowCoord.z <= 0 || shadowCoord.z >= 1) return light;
#endif
#if defined(CITY_SOFT_SHADOWS)
    // A face turned from the sun is dark already.
    if (dot(normal, normal) > .5 && _CityPlainShadows < .5) light.shadowAttenuation = lerp(dot(normal, light.direction) > 0 ? CitySunlight(shadowCoord, normal) : 0, 1, fade);
    else
#endif
    light.shadowAttenuation = lerp(MainLightRealtimeShadow(shadowCoord), 1, fade);
#endif
    return light;
}
// For blades of grass and the like: too small to show the difference.
Light CityMainLight(float3 positionWS) { return CityMainLight(positionWS, 0); }
#endif
