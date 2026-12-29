using System;
using System.Collections.Generic;
using UnityEngine;

// Movement is visual only. The existing browser simulation decides service and money.
public sealed class BusinessActor : MonoBehaviour
{
    public PrototypePerson pose;
    public float speed;
    public bool seatAtEnd, sleeping, working;
    public float startDelay;
    // Leaves the room for good at the end of the route, instead of standing in the doorway.
    public bool vanishAtEnd;
    public float? lookAtEnd;
    // Seen by the body: what this person is busy with, and how high the table in front of them is.
    public string activity; public float tabletop;
    public float finalAngle;
    public Vector3 destination;
    Vector3[] route = Array.Empty<Vector3>();
    int next;
    string routeKey;
    public void Follow(string key, Vector3[] points, bool reverse, bool startSeated)
    {
        if (routeKey == key) return;
        routeKey = key;
        if (!gameObject.activeSelf) gameObject.SetActive(true);
        route = (Vector3[])points.Clone();
        if (reverse) Array.Reverse(route);
        next = 0;
        if (startSeated && route.Length > 1) { transform.localPosition = route[^1]; next = route.Length; startDelay=0; }
        else if (route.Length > 1)
        {
            float nearest = float.MaxValue;
            // Resume on the current segment; nearest vertices can send a turn through furniture.
            for (int n=0;n<route.Length-1;n++){
                var leg=route[n+1]-route[n];float t=leg.sqrMagnitude>0?Mathf.Clamp01(Vector3.Dot(transform.localPosition-route[n],leg)/leg.sqrMagnitude):0;
                float d=(transform.localPosition-(route[n]+leg*t)).sqrMagnitude;
                if(d<nearest){nearest=d;next=n+1;}
            }
        }
    }
    public void Direct(Vector3 point) { destination = point; route = Array.Empty<Vector3>(); next = 0; }
    void Update()=>Step(Time.deltaTime);
    public void Step(float deltaTime)
    {
        var before = transform.localPosition;
        float elapsed=Mathf.Min(deltaTime,.25f)*Mathf.Max(0,speed);
        if(startDelay>0){float wait=Mathf.Min(startDelay,elapsed);startDelay-=wait;elapsed-=wait;}
        // Looking ahead: somebody close in front, standing or slower, makes this person ease off instead of walking into them.
        ahead = Mathf.MoveTowards(ahead, clear, deltaTime * 3); float remaining = elapsed * 1.65f * ahead;
        if (route.Length > 0)
        {
            while (next < route.Length && remaining > 0)
            {
                var point = route[next]; float d = Vector3.Distance(transform.localPosition, point);
                if (d <= remaining) { transform.localPosition = point; remaining -= d; next++; }
                else { transform.localPosition = Vector3.MoveTowards(transform.localPosition, point, remaining); remaining = 0; }
            }
        }
        else transform.localPosition = Vector3.MoveTowards(transform.localPosition, destination, remaining * 2);
        var movement = transform.localPosition - before; movement.y = 0;
        bool moving = movement.sqrMagnitude > .000001f;
        pose.externallyWalking = moving; pose.animationSpeed = speed; pose.sleeping = sleeping;pose.working=working&&!moving;pose.activity=activity;
        pose.seated = seatAtEnd && (route.Length == 0 || route.Length>1&&next >= route.Length);
        pose.tabletop=pose.seated?tabletop:0;
        if (moving) transform.localRotation = Quaternion.Slerp(transform.localRotation,Quaternion.LookRotation(movement),1-Mathf.Exp(-12*deltaTime*Mathf.Max(1,speed)));
        else if (pose.seated || sleeping) transform.localRotation = Quaternion.Euler(0, finalAngle, 0);
        else if (lookAtEnd is float look && startDelay <= 0) transform.localRotation = Quaternion.Slerp(transform.localRotation, Quaternion.Euler(0, look, 0), 1 - Mathf.Exp(-8 * deltaTime));
        if (vanishAtEnd && route.Length > 1 && next >= route.Length && startDelay <= 0) gameObject.SetActive(false);
    }

    // People keep an arm's length apart. Whoever walks steps aside; seated people and staff at work stay put.
    const float Apart = .52f;
    static readonly List<BusinessActor> present = new();
    static int spacedFrame = -1;
    Vector3 at; bool yields, walking; float clear = 1, ahead = 1;
    void OnEnable() => present.Add(this);
    void OnDisable() => present.Remove(this);
    void LateUpdate()
    {
        if (spacedFrame == Time.frameCount) return;
        spacedFrame = Time.frameCount; MakeRoom(present, Time.deltaTime);
    }
    static void Ahead(BusinessActor who, BusinessActor other, float x, float z)
    {
        if (!who.walking || !who.yields) return; var face = who.transform.forward; float front = x * face.x + z * face.z, side = Mathf.Abs(x * face.z - z * face.x);
        if (front < .2f || front > 1.25f || side > .34f || other.walking && Vector3.Dot(face, other.transform.forward) < -.3f) return;
        // Never quite to a stop, or two people in a doorway would wait for each other for ever.
        who.clear = Mathf.Min(who.clear, Mathf.Lerp(.3f, .9f, front - .25f));
    }
    public static void MakeRoom(List<BusinessActor> crowd, float deltaTime)
    {
        foreach (var one in crowd) { one.at = one.transform.position; one.clear = 1; one.walking = one.pose && one.pose.externallyWalking; one.yields = one.route.Length > 1 && !one.sleeping && one.pose && !one.pose.seated; }
        float step = Mathf.Min(deltaTime, .1f) * 2.6f;
        for (int a = 0; a < crowd.Count; a++) for (int b = a + 1; b < crowd.Count; b++)
        {
            var one = crowd[a]; var other = crowd[b]; if (!one.yields && !other.yields) continue;
            float x = one.at.x - other.at.x, z = one.at.z - other.at.z; if (x > 1.3f || x < -1.3f || z > 1.3f || z < -1.3f) continue;
            Ahead(one, other, -x, -z); Ahead(other, one, x, z);
            float distance = Mathf.Sqrt(x * x + z * z); if (distance >= Apart || Mathf.Abs(one.at.y - other.at.y) > .6f) continue;
            if (distance < .02f) { x = Mathf.Cos(a * 2.4f); z = Mathf.Sin(a * 2.4f); } else { x /= distance; z /= distance; }
            // A walker goes around a standing person rather than pushing against them.
            bool oneMoves = one.yields && (one.walking || !other.walking || !other.yields), otherMoves = other.yields && (other.walking || !one.walking || !one.yields);
            float side = one.walking || other.walking ? .9f : 0, push = Mathf.Min(step, Apart - distance) * (oneMoves && otherMoves ? .5f : 1);
            var away = new Vector3(x - z * side, 0, z + x * side) * push;
            if (oneMoves) { one.at += away; one.transform.position = one.at; }
            if (otherMoves) { other.at -= away; other.transform.position = other.at; }
        }
    }
}
