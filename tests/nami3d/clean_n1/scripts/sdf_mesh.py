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
    snout=dict(c=[0, -0.138, 0.197], r=[0.046, 0.040, 0.032]),
    eye=dict(c=[0.041, -0.128, 0.244], r=0.029, sz=1.16),          # Augapfel (x gespiegelt), leicht hoch-oval
    nose=dict(c=[0, -0.170, 0.222], r=[0.019, 0.012, 0.013]),
    body=dict(c=[0, 0.030, 0.112], r=[0.066, 0.100, 0.064]),
    chest=dict(c=[0, -0.040, 0.122], r=0.064),
    leg_f=dict(a=[0.041, -0.048, 0.10], b=[0.043, -0.056, 0.024], r=0.023),
    leg_h=dict(a=[0.046, 0.085, 0.10], b=[0.047, 0.092, 0.024], r=0.025),
    paw_f=dict(c=[0.043, -0.062, 0.017], r=[0.027, 0.032, 0.018]),
    paw_h=dict(c=[0.047, 0.086, 0.017], r=[0.028, 0.032, 0.018]),
    ear_up=dict(base=[-0.058, -0.058, 0.282], ang=-22, yaw=14, w=0.094, h=0.108, t=0.015, rnd=0.010, fold=None),
    ear_fold=dict(base=[0.058, -0.058, 0.282], ang=22, yaw=-14, w=0.094, h=0.104, t=0.015, rnd=0.010, fold=[0.056, 130]),
    tail=[[0, 0.112, 0.142, 0.030], [0, 0.128, 0.180, 0.030], [0, 0.116, 0.214, 0.028], [0, 0.088, 0.226, 0.025], [0.006, 0.066, 0.210, 0.021], [0.012, 0.074, 0.186, 0.017], [0.016, 0.094, 0.184, 0.013]],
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
def ear_sdf(p, E, want_cav=False):
    b = np.array(E["base"], float); q = p - b
    ya = np.radians(E["yaw"]); ca, sa = np.cos(ya), np.sin(ya)   # Drehung um z (Ohr schaut leicht nach aussen)
    x = q[..., 0] * ca - q[..., 1] * sa; y = q[..., 0] * sa + q[..., 1] * ca; z = q[..., 2]
    an = np.radians(E["ang"]); c2, s2 = np.cos(an), np.sin(an)  # Neigung nach aussen (in x-z)
    u = x * c2 - z * s2; v = x * s2 + z * c2; w = y
    lim = None
    if E.get("fold"):
        vf, fa = E["fold"]; fa = np.radians(fa)
        dv = v - vf; cf, sf = np.cos(fa), np.sin(fa)               # Knick: Spitze klappt nach vorn (-y) und unten
        v2 = vf + dv * cf - w * sf; w2 = dv * sf + w * cf
        m = (dv * cf - w * sf) > -dv                               # Seite der Knick-Winkelhalbierenden
        lim = np.where(m, vf - v2, v - vf)                         # jede Haelfte nur bis zur Knicklinie
        v = np.where(m, v2, v); w = np.where(m, w2, w)
    d2 = tri2d(u, v, E["w"], E["h"])
    th = E["t"] * (1.0 - 0.45 * np.clip(v / E["h"], 0, 1)) * np.clip(-d2 / 0.022, 0.0, 1.0) ** 0.4   # Linsenquerschnitt: weiche Kanten
    out = np.maximum(d2, np.abs(w) - th)
    if lim is not None: out = smax(out, lim - 0.003, 0.005)
    cav = np.maximum(tri2d(u, v - 0.016, E["w"] * 0.52, E["h"] * 0.62) + 0.006, w + th * 0.45)   # Ohrmuschel (Vorderseite)
    if want_cav: return tri2d(u, v - 0.016, E["w"] * 0.52, E["h"] * 0.62) + 0.006, w, out
    return smax(out, -cav, 0.009)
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
def sdf(p):
    H = L["head"]; d = ell(p, H["c"], H["r"])
    pm = mirror(p)
    d = smin(d, sph(pm, L["cheek"]["c"], L["cheek"]["r"]), 0.030)                      # Pausbacken
    d = smin(d, ell(p, L["snout"]["c"], L["snout"]["r"]), 0.022)                       # kurze pummelige Schnauze
    e = L["eye"]
    if SOCKET: d = smax(d, -ell(pm, e["c"], [e["r"] * 1.02, e["r"] * 1.02, e["r"] * 1.02 * e["sz"]]), 0.004)   # Augenhoehlen
    d = smin(d, ear_sdf(p, L["ear_up"]), 0.014); d = smin(d, ear_sdf(p, L["ear_fold"]), 0.014)
    b = ell(p, L["body"]["c"], L["body"]["r"]); b = smin(b, sph(p, L["chest"]["c"], L["chest"]["r"]), 0.03)
    for lg, pw in (("leg_f", "paw_f"), ("leg_h", "paw_h")):
        g = L[lg]; leg = cone(pm, g["a"], g["b"], g["r"], g["r"] * 0.95); leg = smin(leg, ell(pm, L[pw]["c"], L[pw]["r"]), 0.012)
        b = smin(b, leg, 0.018)
    tp = L["tail"]; t = None
    for i in range(len(tp) - 1):
        ti = cone(p, tp[i][:3], tp[i + 1][:3], tp[i][3], tp[i + 1][3]); t = ti if t is None else smin(t, ti, 0.008)
    b = smin(b, t, 0.014)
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
    lo = np.array([-0.16, -0.20, -0.004]); hi = np.array([0.16, 0.19, 0.42]); h = RES
    xs, ys, zs = (np.arange(lo[i], hi[i] + h, h) for i in range(3))
    F = np.empty((len(xs), len(ys), len(zs)), np.float32)
    for i, x in enumerate(xs):   # schichtweise (Speicher)
        Y, Z = np.meshgrid(ys, zs, indexing="ij"); P = np.stack([np.full_like(Y, x), Y, Z], -1); F[i] = sdf(P)
    v, q = surface_nets(F, lo, h)
    np.savez(os.path.join(OUT, "nami_base.npz"), verts=v.astype(np.float32), quads=q.astype(np.int32))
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
    L["eye_ring"] = rings
    json.dump(L, open(os.path.join(OUT, "nami_layout.json"), "w"), indent=1)
    print("Lidrand Winkel (Grad) min/max", round(np.degrees(min(r[3] for r in rings[0])), 1), round(np.degrees(max(r[3] for r in rings[0])), 1))
    print("Gitter", F.shape, "Ecken", len(v), "Quads", len(q), "Hoehe %.3f" % v[:, 2].max())
