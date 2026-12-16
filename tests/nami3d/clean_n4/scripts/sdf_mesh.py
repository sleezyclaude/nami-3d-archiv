"""N1: Nami als glatte Grundform aus einer Distanzfunktion (weiche Vereinigungen), Oberflaeche per Surface Nets (Quads).
Ausgabe: nami_base.npz (verts, quads) + nami_layout.json (Augen, Nase, Ohren ... fuer den Blender-Aufbau).
Einheiten: Meter, steht auf z=0, schaut nach -y. Chibi: Kopf ca. 45 % der Hoehe."""
import numpy as np, json, sys, os
OUT = os.path.dirname(os.path.abspath(__file__))
RES = 0.002

# ---------------- Layout (alle Masse hier, damit Blender dieselben Werte nutzt)
L = dict(
    head=dict(c=[0, -0.068, 0.238], r=[0.100, 0.084, 0.078]),
    cheek=dict(c=[0.060, -0.082, 0.192], r=0.046),
    snout=dict(c=[0, -0.166, 0.199], r=[0.033, 0.036, 0.023]),     # N4: echte kurze Hundeschnauze (Keil nach vorn)
    bridge=dict(c=[0, -0.146, 0.216], r=[0.025, 0.042, 0.019]),    # Nasenruecken mit sanftem Stop
    jaw=dict(c=[0, -0.154, 0.181], r=[0.021, 0.028, 0.011]),       # kleiner, zurueckgesetzter Unterkiefer
    eye=dict(c=[0.041, -0.119, 0.244], r=0.0305, sz=1.16),          # N3: tiefer in der Augenhoehle          # Augapfel (x gespiegelt), leicht hoch-oval
    nose=dict(c=[0, -0.170, 0.222], r=[0.019, 0.012, 0.013]),
    body=dict(c=[0, 0.024, 0.110], r=[0.074, 0.086, 0.068]),
    chest=dict(c=[0, -0.038, 0.126], r=0.064),
    leg_f=dict(a=[0.043, -0.045, 0.095], b=[0.045, -0.052, 0.026], r=0.028),
    leg_h=dict(a=[0.049, 0.068, 0.095], b=[0.050, 0.074, 0.026], r=0.029),
    paw_f=dict(c=[0.045, -0.060, 0.019], r=[0.031, 0.035, 0.020]),
    paw_h=dict(c=[0.050, 0.070, 0.019], r=[0.032, 0.035, 0.020]),
    ear_up=dict(base=[-0.058, -0.058, 0.282], ang=-22, yaw=14, w=0.096, h=0.106, t=0.019, rnd=0.012, fold=None),
    ear_fold=dict(base=[0.058, -0.058, 0.282], ang=22, yaw=-14, w=0.096, h=0.102, t=0.019, rnd=0.012, fold=[0.050, 125, 0.014]),
    tufts=[[[0.074, -0.086, 0.196], [0.113, -0.078, 0.180], 0.017, 0.003], [[0.068, -0.094, 0.180], [0.102, -0.090, 0.156], 0.015, 0.003]],
    tail_sp=dict(c=[0, 0.090, 0.208], e1=[0, 1, 0], e2=[0, 0, 1], R0=0.050, Rk=0.58, a0=-76, span=320, r0=0.025, r1=0.011),
    sit=dict(body=dict(c=[0, 0.030, 0.092], r=[0.072, 0.068, 0.082]), chest=dict(c=[0, -0.036, 0.132], r=0.062),
             thigh=dict(c=[0.050, 0.040, 0.052], r=0.047), paw_h=dict(c=[0.062, -0.018, 0.017], r=[0.028, 0.038, 0.017]),
             leg_f=dict(a=[0.036, -0.050, 0.115], b=[0.038, -0.064, 0.026], r=0.026), paw_f=dict(c=[0.038, -0.074, 0.017], r=[0.028, 0.033, 0.017]),
             tail_sp=dict(c=[0.074, 0.104, 0.100], e1=[1, 0, 0], e2=[0, 0, 1], R0=0.044, Rk=0.58, a0=205, span=320, r0=0.023, r1=0.010)),
)

def ell(p, c, r):
    q = (p - np.array(c)) / np.array(r); k = np.sqrt((q ** 2).sum(-1)); return (k - 1.0) * min(r)
def sph(p, c, r): return np.sqrt(((p - np.array(c)) ** 2).sum(-1)) - r
def cone(p, a, b, ra, rb):
    a, b = np.array(a, float), np.array(b, float); ba = b - a; pa = p - a
    t = np.clip((pa @ ba) / (ba @ ba), 0, 1); d = np.sqrt(((pa - t[..., None] * ba) ** 2).sum(-1)); return d - (ra + (rb - ra) * t)
def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def mirror(p): q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return q

def tri2d(u, v, w, h):
    """Abstand zu gleichschenkligem Dreieck: Basis auf v=0 (Breite w), Spitze bei (0,h). Innen negativ."""
    au = np.abs(u); n1 = np.array([h, w / 2]); n1 = n1 / np.linalg.norm(n1)
    d1 = (au * n1[0] + v * n1[1]) - (w / 2) * n1[0]; d2 = -v
    return np.maximum(d1, d2)
def tri_round(u, v, w, h, rr):
    """Echter 2D-Abstand zu einem Dreieck mit abgerundeten Ecken (Radius rr)."""
    A = np.array([-w / 2, 0.0]); B = np.array([w / 2, 0.0]); C = np.array([0.0, h])
    a_, b_, c_ = np.linalg.norm(B - C), np.linalg.norm(A - C), np.linalg.norm(A - B); I = (a_ * A + b_ * B + c_ * C) / (a_ + b_ + c_)
    ar = 0.5 * w * h; inr = ar / ((a_ + b_ + c_) / 2); k = max(1 - rr / inr, 0.2)
    A, B, C = I + (A - I) * k, I + (B - I) * k, I + (C - I) * k
    P = np.stack([u, v], -1); d = None; sgn = np.ones(u.shape)
    for p0, p1 in ((A, B), (B, C), (C, A)):
        e = p1 - p0; wv = P - p0; t = np.clip((wv @ e) / (e @ e), 0, 1); q = wv - t[..., None] * e; dd = (q ** 2).sum(-1)
        d = dd if d is None else np.minimum(d, dd)
        cr = e[0] * wv[..., 1] - e[1] * wv[..., 0]; sgn = np.where(cr < 0, -1.0, sgn) if False else sgn
    inside = np.ones(u.shape, bool)
    for p0, p1 in ((A, B), (B, C), (C, A)):
        e = p1 - p0; wv = P - p0; inside &= (e[0] * wv[..., 1] - e[1] * wv[..., 0]) >= 0
    return np.where(inside, -np.sqrt(d), np.sqrt(d)) - rr
def ear_sdf(p, E, want_cav=False):
    b = np.array(E["base"], float); q = p - b
    ya = np.radians(E["yaw"]); ca, sa = np.cos(ya), np.sin(ya)   # Drehung um z (Ohr schaut leicht nach aussen)
    x = q[..., 0] * ca - q[..., 1] * sa; y = q[..., 0] * sa + q[..., 1] * ca; z = q[..., 2]
    an = np.radians(E["ang"]); c2, s2 = np.cos(an), np.sin(an)  # Neigung nach aussen (in x-z)
    u = x * c2 - z * s2; v = x * s2 + z * c2; w = y
    if E.get("fold"):   # weiche Biegung statt Knick: Spitze rollt nach vorn (-w) ueber einen Radius R
        vf, fa, R = E["fold"]; fa = np.radians(fa)
        qv = v - vf; qw = w + R; th = np.arctan2(qv, qw); rho = np.sqrt(qv ** 2 + qw ** 2)
        inb = (qv > 0) & (th > 0) & (th <= fa)
        cf, sf = np.cos(fa), np.sin(fa); rv = qv * cf - qw * sf; rw = qv * sf + qw * cf   # um -fa zurueckdrehen
        beyond = (qv > 0) & (th > fa) | ((th < -np.pi + 0.3) & (qv > 0))
        v_b = np.where(inb, vf + R * th, np.where(beyond, vf + R * fa + rv, v))
        w_b = np.where(inb, rho - R, np.where(beyond, rw - R, w))
        v, w = v_b, w_b
    d2 = tri_round(u, v, E["w"], E["h"], E.get("rnd", 0.01))
    th_ = E["t"] * (1.0 - 0.40 * np.clip(v / E["h"], 0, 1)) * np.clip(-d2 / 0.026, 0.0, 1.0) ** 0.5   # Linsenquerschnitt: runde Kanten
    out = np.maximum(d2, np.abs(w) - th_)
    cav = np.maximum(tri_round(u, v - 0.018, E["w"] * 0.50, E["h"] * 0.60, 0.008), w + th_ * 0.40)   # Ohrmuschel (Vorderseite)
    if want_cav: return tri_round(u, v - 0.018, E["w"] * 0.50, E["h"] * 0.60, 0.008), w, out
    return smax(out, -cav, 0.010)
def tail_curve(T, n=60):
    """Ringelrute als Spirale in einer Ebene: Punkte (x,y,z,Roehrenradius) und Spiralradius je Punkt."""
    c = np.array(T["c"], float); e1 = np.array(T["e1"], float); e2 = np.array(T["e2"], float); out = []
    for i in range(n):
        u = i / (n - 1); a = np.radians(T["a0"] + T["span"] * u); R = T["R0"] * (1 - T["Rk"] * u)
        out.append(list(c + R * (np.cos(a) * e1 + np.sin(a) * e2)) + [T["r0"] + (T["r1"] - T["r0"]) * u ** 0.8, R])
    return out
def flat_ear(p, pts, rads, flat):
    """Ohr: Kegelstuecke, quer zur Blickrichtung flach gedrueckt (Dicke entlang y)."""
    q = p.copy(); c0 = np.array(pts[0]); q[..., 1] = c0[1] + (q[..., 1] - c0[1]) / flat
    pts2 = [np.array(x, float) for x in pts]
    for x in pts2[1:]: x[1] = c0[1] + (x[1] - c0[1]) / flat
    d = None
    for i in range(len(pts2) - 1):
        di = cone(q, pts2[i], pts2[i + 1], rads[i], rads[i + 1]); d = di if d is None else smin(d, di, 0.006)
    return d * flat

SOCKET = True
POSE = "stand"
def sdf(p):
    H = L["head"]; d = ell(p, H["c"], H["r"])
    pm = mirror(p)
    d = smin(d, sph(pm, L["cheek"]["c"], L["cheek"]["r"]), 0.030)                      # Pausbacken
    for a_, b_, ra, rb in L["tufts"]: d = smin(d, cone(pm, a_, b_, ra, rb), 0.010)   # seitliche Wangenbueschel (gezackte Wangenkontur)
    d = smin(d, ell(p, L["bridge"]["c"], L["bridge"]["r"]), 0.016)
    d = smin(d, ell(p, L["snout"]["c"], L["snout"]["r"]), 0.016)                       # Schnauze ragt vor
    d = smin(d, ell(p, L["jaw"]["c"], L["jaw"]["r"]), 0.008)
    e = L["eye"]
    d = smin(d, ell(pm, [e["c"][0] + 0.002, e["c"][1] + 0.004, e["c"][2] + e["r"] * 1.12], [e["r"] * 1.05, e["r"] * 0.55, e["r"] * 0.40]), 0.014)   # Stirnwulst ueber dem Auge
    d = smin(d, ell(pm, [e["c"][0] + 0.004, e["c"][1] + 0.002, e["c"][2] - e["r"] * 1.18], [e["r"] * 1.0, e["r"] * 0.55, e["r"] * 0.35]), 0.014)    # Wangenpolster unter dem Auge
    if SOCKET: d = smax(d, -ell(pm, e["c"], [e["r"] * 1.03, e["r"] * 1.03, e["r"] * 1.03 * e["sz"]]), 0.006)   # Augenhoehlen
    d = smin(d, ear_sdf(p, L["ear_up"]), 0.016); d = smin(d, ear_sdf(p, L["ear_fold"]), 0.016)
    if POSE == "sit":
        Q = L["sit"]; b = ell(p, Q["body"]["c"], Q["body"]["r"]); b = smin(b, sph(p, Q["chest"]["c"], Q["chest"]["r"]), 0.03)
        b = smin(b, ell(p, [0, -0.020, 0.045], [0.058, 0.050, 0.040]), 0.02)
        b = smin(b, sph(pm, [0.044, -0.034, 0.120], 0.030), 0.025); b = smin(b, ell(p, [0, -0.080, 0.128], [0.040, 0.022, 0.034]), 0.02)   # Schulter + Brust-Bausch   # Bauch fuellt die Luecke zwischen Vorderbeinen und Keulen
        b = smin(b, sph(pm, Q["thigh"]["c"], Q["thigh"]["r"]), 0.025); b = smin(b, ell(pm, Q["paw_h"]["c"], Q["paw_h"]["r"]), 0.018)
        g = Q["leg_f"]; leg = smin(cone(pm, g["a"], g["b"], g["r"], g["r"] * 0.95), ell(pm, Q["paw_f"]["c"], Q["paw_f"]["r"]), 0.012); b = smin(b, leg, 0.024)
        TS = Q["tail_sp"]
    else:
        b = ell(p, L["body"]["c"], L["body"]["r"]); b = smin(b, sph(p, L["chest"]["c"], L["chest"]["r"]), 0.03)
        b = smin(b, sph(pm, [0.050, -0.036, 0.112], 0.032), 0.025); b = smin(b, sph(pm, [0.052, 0.064, 0.112], 0.035), 0.025)   # Schulter- und Hueftbausch
        b = smin(b, ell(p, [0, -0.080, 0.118], [0.042, 0.022, 0.034]), 0.02)   # Brust-Bausch
        for lg, pw in (("leg_f", "paw_f"), ("leg_h", "paw_h")):
            g = L[lg]; leg = cone(pm, g["a"], g["b"], g["r"], g["r"] * 0.95); leg = smin(leg, ell(pm, L[pw]["c"], L[pw]["r"]), 0.014)
            b = smin(b, leg, 0.028)
        TS = L["tail_sp"]
    tp = tail_curve(TS); t = None
    for i in range(len(tp) - 1):
        ti = cone(p, tp[i][:3], tp[i + 1][:3], tp[i][3], tp[i + 1][3]); t = ti if t is None else np.minimum(t, ti)
    b = smin(b, t, 0.010)
    d = smin(d, b, 0.035)                                                               # Hals: weicher Uebergang Kopf-Koerper
    d = np.maximum(d, -p[..., 2])                                                       # flache Sohlen
    return d

def surface_nets(F, origin, h):
    nx, ny, nz = F.shape; s = F < 0
    cell_sum = {}; acc = np.zeros((nx - 1, ny - 1, nz - 1, 3), np.float32); cnt = np.zeros((nx - 1, ny - 1, nz - 1), np.int32)
    def edges(axis):
        a = [slice(None)] * 3; b = [slice(None)] * 3; a[axis] = slice(0, -1); b[axis] = slice(1, None)
        Fa, Fb = F[tuple(a)], F[tuple(b)]; m = (Fa < 0) != (Fb < 0); idx = np.argwhere(m)
        t = Fa[m] / (Fa[m] - Fb[m]); pos = idx.astype(np.float32); pos[:, axis] += t
        return idx, pos, (Fa[m] < 0)
    E = [edges(ax) for ax in range(3)]
    for ax, (idx, pos, inside) in enumerate(E):
        o = [(0, 0), (-1, 0), (0, -1), (-1, -1)]
        for d1, d2 in o:
            c = idx.copy(); others = [k for k in range(3) if k != ax]; c[:, others[0]] += d1; c[:, others[1]] += d2
            ok = (c >= 0).all(1) & (c[:, 0] < nx - 1) & (c[:, 1] < ny - 1) & (c[:, 2] < nz - 1)
            np.add.at(acc, tuple(c[ok].T), pos[ok]); np.add.at(cnt, tuple(c[ok].T), 1)
    vid = -np.ones(cnt.shape, np.int64); has = cnt > 0; vid[has] = np.arange(has.sum())
    verts = (acc[has] / cnt[has][:, None]) * h + origin
    quads = []
    for ax, (idx, pos, inside) in enumerate(E):
        others = [k for k in range(3) if k != ax]
        good = (idx[:, others[0]] >= 1) & (idx[:, others[1]] >= 1) & (idx[:, others[0]] < F.shape[others[0]] - 1) & (idx[:, others[1]] < F.shape[others[1]] - 1)
        idx2, ins = idx[good], inside[good]
        def cell(d1, d2):
            c = idx2.copy(); c[:, others[0]] -= d1; c[:, others[1]] -= d2; return vid[tuple(c.T)]
        q = np.stack([cell(1, 1), cell(0, 1), cell(0, 0), cell(1, 0)], 1)
        flip = ins if ax != 1 else ~ins
        q[flip] = q[flip][:, ::-1]; quads.append(q)
    return verts, np.concatenate(quads)

if __name__ == "__main__":
    RES = float(sys.argv[1]) if len(sys.argv) > 1 else 0.002
    POSE = sys.argv[2] if len(sys.argv) > 2 else "stand"
    lo = np.array([-0.16, -0.24, -0.004]); hi = np.array([0.16, 0.19, 0.42]); h = RES
    xs, ys, zs = (np.arange(lo[i], hi[i] + h, h) for i in range(3))
    F = np.empty((len(xs), len(ys), len(zs)), np.float32)
    for i, x in enumerate(xs):   # schichtweise (Speicher)
        Y, Z = np.meshgrid(ys, zs, indexing="ij"); P = np.stack([np.full_like(Y, x), Y, Z], -1); F[i] = sdf(P)
    v, q = surface_nets(F, lo, h)
    np.savez(os.path.join(OUT, "nami_base_%s.npz" % POSE), verts=v.astype(np.float32), quads=q.astype(np.int32))
    # Lidrand: wo der Augapfel aus dem Kopf tritt (ohne Augenhoehle gerechnet) -> Ring fuer Lidstrich, Lider, Wimpern
    SOCKET = False; e = L["eye"]; rings = []
    for sx in (1, -1):
        c = np.array(e["c"], float); c[0] *= sx; ring = []
        for k in range(64):
            ph = 2 * np.pi * k / 64; al = np.linspace(0.05, 2.2, 400)
            dvec = np.stack([np.sin(al) * np.cos(ph), -np.cos(al), np.sin(al) * np.sin(ph) * e["sz"]], -1)
            P = c + e["r"] * dvec; sv = sdf(P); i = int(np.argmax(sv < 0)) if (sv < 0).any() else len(al) - 1
            ring.append([float(x) for x in P[i]] + [float(al[i])])
        rings.append(ring)
    L["eye_ring"] = rings; L["tail_pts"] = tail_curve(L["tail_sp"]); L["sit"]["tail_pts"] = tail_curve(L["sit"]["tail_sp"])
    json.dump(L, open(os.path.join(OUT, "nami_layout.json"), "w"), indent=1)
    print("Lidrand Winkel (Grad) min/max", round(np.degrees(min(r[3] for r in rings[0])), 1), round(np.degrees(max(r[3] for r in rings[0])), 1))
    print("Gitter", F.shape, "Ecken", len(v), "Quads", len(q), "Hoehe %.3f" % v[:, 2].max())
