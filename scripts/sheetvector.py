"""Confu sheet vectorizer: turns a drawing on the Confu grid template into clean outlines.

Drawings are usually polygons and circles exported from a design app. This module
1. follows the antialiased edge at sub-pixel precision (marching squares at 50 % grey),
2. recovers the drawn vertices (Douglas-Peucker, 0.3 px),
3. restores sharp corners that antialiasing shaved off,
4. refits runs of short facets as true circular arcs,
5. squares up near-horizontal / vertical edges and snaps to baseline and cap height.
Used by scripts/import_sheet.py. All distances here are in sheet pixels.
"""
import math

import numpy as np

DP_TOL = 0.30        # px
CORNER_DEG = 25.0
ARC_RES = 0.65       # px, max radial residual for an arc fit
AXIS_TOL = 1.0       # px, squaring tolerance for near-horizontal / vertical edges
EDGE_SNAP = 1.2      # px, snap to baseline / cap


def turn(a, b, c):
    v1 = b - a; v2 = c - b
    return math.degrees(math.atan2(v1[0] * v2[1] - v1[1] * v2[0], v1 @ v2))


def fit_circle(P):
    x, y = P[:, 0], P[:, 1]
    A = np.c_[2 * x, 2 * y, np.ones(len(P))]
    b = x * x + y * y
    sol, *_ = np.linalg.lstsq(A, b, rcond=None)
    cx, cy = sol[0], sol[1]
    r = math.sqrt(max(sol[2] + cx * cx + cy * cy, 1e-9))
    res = np.abs(np.hypot(x - cx, y - cy) - r).max()
    return cx, cy, r, res


def arc_ok(P, sign_ref=None):
    n = len(P) - 1
    if n < 3:
        return None
    turns = [turn(P[i - 1], P[i], P[i + 1]) for i in range(1, n)]
    if not (all(t > 0.3 for t in turns) or all(t < -0.3 for t in turns)):
        return None
    if max(abs(t) for t in turns) > CORNER_DEG:
        return None
    L = np.hypot(*np.diff(P, axis=0).T)
    med = float(np.median(L))
    if L.max() > 1.6 * med:                 # no long straight edge may join an arc
        return None
    inner = L[1:-1] if n > 3 else L
    if inner.max() / max(inner.min(), 1e-6) > 2.2:
        return None
    at = [abs(t) for t in turns]
    if len(at) >= 3 and max(at[1:-1] or at) / max(min(at[1:-1] or at), 1e-6) > 3.0:
        return None
    cx, cy, r, res = fit_circle(P)
    if res > ARC_RES or r > 2000:
        return None
    # facet angle must agree with the turns (a real arc of this radius)
    exp = math.degrees(med / r)
    if not (0.4 * exp <= float(np.median(at)) <= 2.5 * exp):
        return None
    return cx, cy, r


def arc_beziers(cx, cy, r, p0, p1, ccw):
    a0 = math.atan2(p0[1] - cy, p0[0] - cx)
    a1 = math.atan2(p1[1] - cy, p1[0] - cx)
    if ccw:
        while a1 <= a0: a1 += 2 * math.pi
    else:
        while a1 >= a0: a1 -= 2 * math.pi
    span = a1 - a0
    n = max(1, int(math.ceil(abs(span) / (math.pi / 2) - 1e-6)))
    d = span / n
    k = 4 / 3 * math.tan(d / 4) * r
    out = []
    for i in range(n):
        t0 = a0 + i * d; t1 = t0 + d
        q0 = (cx + r * math.cos(t0), cy + r * math.sin(t0))
        q3 = (cx + r * math.cos(t1), cy + r * math.sin(t1)) if i < n - 1 else (p1[0], p1[1])
        c1 = (q0[0] - k * math.sin(t0), q0[1] + k * math.cos(t0))
        c2 = (q3[0] + k * math.sin(t1), q3[1] - k * math.cos(t1))
        out.append((c1, c2, q3))
    return out


def full_circle(P):
    cx, cy, r, res = fit_circle(P)
    if res > ARC_RES * 1.5:
        return None
    # orientation from polygon area
    area = 0.5 * np.sum(P[:-1, 0] * P[1:, 1] - P[1:, 0] * P[:-1, 1])
    p0 = np.array([cx + r, cy])
    segs = []
    sgn = 1 if area > 0 else -1
    for i in range(4):
        t0 = sgn * i * math.pi / 2; t1 = sgn * (i + 1) * math.pi / 2
        k = 4 / 3 * math.tan((t1 - t0) / 4) * r
        q0 = (cx + r * math.cos(t0), cy + r * math.sin(t0))
        q3 = (cx + r * math.cos(t1), cy + r * math.sin(t1))
        c1 = (q0[0] - k * math.sin(t0), q0[1] + k * math.cos(t0))
        c2 = (q3[0] + k * math.sin(t1), q3[1] - k * math.cos(t1))
        segs.append(("C", c1, c2, q3))
    return [("M", (cx + r, cy))] + segs



def sharpen(P, short=4.0, longmin=10.0):
    """Antialiasing shaves square corners into 1-3 px chamfers. Replace runs of short
    edges between two long straight edges by the true corner (their intersection)."""
    P = [np.array(p, float) for p in P]
    changed = True
    while changed and len(P) > 3:
        changed = False
        n = len(P)
        L = [np.hypot(*(P[(i + 1) % n] - P[i])) for i in range(n)]   # edge i: P[i] -> P[i+1]
        for i in range(n):
            if L[i] >= short:
                continue
            # run of short edges starting at edge i
            j = i
            while L[j % n] < short and (j - i) < 3:
                j += 1
            if L[(i - 1) % n] < longmin or L[j % n] < longmin:
                continue
            a0, a1 = P[(i - 1) % n], P[i % n]            # incoming long edge
            b0, b1 = P[j % n], P[(j + 1) % n]            # outgoing long edge
            d1, d2 = a1 - a0, b1 - b0
            den = d1[0] * d2[1] - d1[1] * d2[0]
            if abs(den) < 1e-9 * np.hypot(*d1) * np.hypot(*d2) or abs(den) / (np.hypot(*d1) * np.hypot(*d2)) < 0.17:
                continue                                  # nearly parallel: not a corner
            t = ((b0[0] - a0[0]) * d2[1] - (b0[1] - a0[1]) * d2[0]) / den
            X = a0 + t * d1
            mid = (a1 + b0) / 2
            if np.hypot(*(X - mid)) > 5.0:
                continue
            keep = [k for k in range(n) if not (i <= k <= j or i <= k + n <= j)]
            newP = []
            for k in range(n):
                if k == i % n:
                    newP.append(X)
                elif any(k == (m % n) for m in range(i + 1, j + 1)):
                    continue
                else:
                    newP.append(P[k])
            P = newP
            changed = True
            break
    return np.array(P)

def vectorize_contour(P, base, cap_top):
    """P: closed polygon (first != last) in px, y down. Returns list of commands in px.
    Arcs are found on the raw polygon; snapping touches only straight edges and corners."""
    P = sharpen(P)
    n = len(P)
    if n < 3:
        return None
    turns = [turn(P[i - 1], P[i], P[(i + 1) % n]) for i in range(n)]
    corners = [i for i in range(n) if abs(turns[i]) > CORNER_DEG]
    closed = np.vstack([P, P[:1]])
    if not corners:
        fc = full_circle(closed)
        if fc:
            return fc
        corners = [0]
    s = corners[0]
    Q = np.vstack([P[s:], P[:s], P[s:s + 1]])
    cidx = sorted(((c - s) % n) for c in corners) + [n]
    V = [Q[0].copy()]          # kept vertices
    segs = []                  # segment i joins V[i] -> V[i+1]: ("L",) or ("A", cx, cy, r, ccw)
    for a, b in zip(cidx[:-1], cidx[1:]):
        chain = Q[a:b + 1]
        m = len(chain) - 1
        i = 0
        while i < m:
            best = None
            for e in range(i + 3, m + 1):
                fit = arc_ok(chain[i:e + 1])
                if fit:
                    best = (e, fit)
                elif best:
                    break
            if best:
                e, (cx, cy, r) = best
                sub = chain[i:e + 1]
                ccw = sum(turn(sub[j - 1], sub[j], sub[j + 1]) for j in range(1, len(sub) - 1)) > 0
                segs.append(("A", cx, cy, r, ccw))
                V.append(chain[e].copy())
                i = e
            else:
                segs.append(("L",))
                V.append(chain[i + 1].copy())
                i += 1
    V = V[:-1]                 # last equals first
    k = len(V)
    # square up straight edges, snap their vertices to baseline / cap
    for it in range(2):
        for j in range(k):
            if segs[j][0] != "L":
                continue
            a, b = V[j], V[(j + 1) % k]
            if np.hypot(*(b - a)) > 12:
                if abs(a[1] - b[1]) < AXIS_TOL:
                    a[1] = b[1] = (a[1] + b[1]) / 2
                if abs(a[0] - b[0]) < AXIS_TOL:
                    a[0] = b[0] = (a[0] + b[0]) / 2
    for j in range(k):
        for t in (base, cap_top):
            if abs(V[j][1] - t) < EDGE_SNAP:
                V[j][1] = t
    cmds = [("M", tuple(V[0]))]
    for j in range(k):
        p0, p1 = V[j], V[(j + 1) % k]
        sg = segs[j]
        if sg[0] == "L":
            cmds.append(("L", tuple(p1)))
        else:
            _, cx, cy, r, ccw = sg
            for c1, c2, q3 in arc_beziers(cx, cy, r, p0, p1, ccw):
                cmds.append(("C", c1, c2, q3))
    return cmds
