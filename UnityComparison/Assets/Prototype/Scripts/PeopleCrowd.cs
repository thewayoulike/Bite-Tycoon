using System.Collections.Generic;
using UnityEngine;

// People in the streets: each has a pace of their own, keeps right, looks ahead, goes round others or slows down behind them, and stops for a moment before turning back.
public sealed partial class PrototypePerson
{
    static readonly List<PrototypePerson> street = new();
    bool onStreet; float along, aside, pace, rest; int heading = 1; Vector3 velocity;
    void OnDisable() { if (onStreet) { street.Remove(this); onStreet = false; } }
    // Somebody with a way of their own: asked for the next stretch at the end of each one. Hold: waits at the kerb for as long as it says so.
    public System.Action next; public System.Func<bool> hold;
    public void Go(Vector3 to) { routeA = transform.position; to.y = routeA.y; routeB = to; along = aside = 0; heading = 1; walking = !seated; }
    public void Wait(float seconds) => rest = seconds;
    // For somebody who follows a path of their own (a neighbour going home): how far to step to the right for people coming the other way.
    float waited;
    public float MakeWay(Vector3 at, Vector3 ahead, Vector3 speed, float dt, out bool blocked)
    {
        if (!onStreet) { street.Add(this); onStreet = true; waited = 0; } velocity = speed; blocked = false; float aside_ = 0; var right = new Vector3(ahead.z, 0, -ahead.x);
        foreach (var other in street)
        {
            if (!other || other == this) continue; var gap = other.transform.position - at; if (Mathf.Abs(gap.x) > 2.6f || Mathf.Abs(gap.z) > 2.6f || Mathf.Abs(gap.y) > 1) continue;
            float front = Vector3.Dot(gap, ahead), side = Vector3.Dot(gap, right); if (front < -.3f || Mathf.Abs(side) > .75f) continue;
            aside_ = .42f; if (front is > 0 and < .75f && Mathf.Abs(side) < .4f) blocked = true;
        }
        waited = blocked ? waited + dt : 0; if (waited > 2.5f) blocked = false; return aside_;
    }
    void Stroll(float dt)
    {
        var line = routeB - routeA; float length = line.magnitude; if (next != null && length < .05f) { next(); return; } line /= length; var right = new Vector3(line.z, 0, -line.x).normalized;
        if (!onStreet) { street.Add(this); onStreet = true; if (pace == 0 && next == null) { along = Mathf.Repeat(style * 1.37f, length); heading = style % 2 == 0 ? 1 : -1; aside = heading * .3f; } }
        if (length < 1 && next == null) return; dt = Mathf.Min(dt, .1f * Mathf.Max(1, BusinessGameBridge.CitySpeed));
        float want = 1.02f + style % 41 * .011f, steer = 0, room = 1; var ahead = line * heading; var across = right * heading; var at = transform.position;
        if (rest > 0) { rest -= dt; want = 0; if (rest <= 0 && next == null) heading = -heading; }
        else if (hold != null && hold()) { want = 0; pace = Mathf.MoveTowards(pace, 0, dt * 3); transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(new(line.x, 0, line.z)), 1 - Mathf.Exp(-4 * dt)); }
        else foreach (var other in street)
        {
            if (!other || other == this) continue; var gap = other.transform.position - at; if (gap.x > 2.6f || gap.x < -2.6f || gap.z > 2.6f || gap.z < -2.6f || Mathf.Abs(gap.y) > 1) continue;
            float front = Vector3.Dot(gap, ahead), side = Vector3.Dot(gap, across); if (front < -.25f || front > 2.6f || Mathf.Abs(side) > .72f) continue;
            float theirs = Vector3.Dot(other.velocity, ahead); if (theirs > pace - .05f && front > .6f) continue;
            // Two people meeting both step to their own right; someone slower is passed on the freer side.
            float near = 1 - Mathf.Max(0, front) / 2.6f; steer += (theirs < -.1f || Mathf.Abs(side) < .06f ? 1 : side > 0 ? -1 : 1) * near;
            if (front > 0 && front < 1 && Mathf.Abs(side) < .42f) room = Mathf.Min(room, Mathf.Lerp(.15f, .8f, front));
        }
        if (want > 0) hold = null;
        pace = Mathf.MoveTowards(pace, want * room, dt * 1.6f); along += heading * pace * dt;
        aside = Mathf.MoveTowards(aside, Mathf.Clamp(heading * (.3f + steer * .8f), -.62f, .62f), dt * .55f * Mathf.Clamp01(pace + .2f));
        if (next == null && rest <= 0 && (along >= length && heading > 0 || along <= 0 && heading < 0)) { along = Mathf.Clamp(along, 0, length); rest = 1.2f + style % 17 * (length < 9 ? .55f : .2f); }
        var place = Vector3.Lerp(routeA, routeB, along / length) + right * aside; if (walkSurface) place.y = at.y;
        velocity = dt > 0 ? (place - at) / dt : Vector3.zero; velocity.y = 0; transform.position = place;
        if (next != null && along >= length) next();
        if (velocity.sqrMagnitude > .04f) transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(velocity), 1 - Mathf.Exp(-7 * dt));
    }
}
