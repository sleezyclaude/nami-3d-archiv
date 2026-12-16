"""N4: Nami bewegt sich – Skelett per Skript, eigene Gewichte, Fell folgt dem verformten Koerper (pro Frame neu gebunden),
gemuetliches Zimmer, 10-s-Clip mit Lippensync. Alles prozedural pro Frame (statt Keyframes/Treiber).
Aufruf: blender -b --python anim_n4.py -- <out_dir> '{json}'   (json: f0, f1, step, samples, pct, test_frames=[...])"""
import sys, os, json, math, runpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
A = sys.argv[sys.argv.index("--") + 1:]
OUTD = A[0]; Y = json.loads(A[1]) if len(A) > 1 else {}
os.makedirs(OUTD, exist_ok=True)
opts = dict(samples=Y.get("samples", 64), pct=Y.get("pct", 100), rim=Y.get("rim", 60), pose="stand")
for k_ in ("fur_n", "fill_fur_dens", "lid_fur_n"):
    if k_ in Y: opts[k_] = Y[k_]
sys.argv = ["x", "--", OUTD, "none", json.dumps(opts)]
G = runpy.run_path(os.path.join(HERE, "build_nami.py"), run_name="anim")
import bpy
from mathutils import Vector, Matrix, Euler, Quaternion
from mathutils.bvhtree import BVHTree
S = G["S"]; L = G["L"]; PARTS = G["PARTS"]; sstep = G["sstep"]; hexc = G["hexc"]
body = G["build_all"](); cam = G["studio"](); root = G["ROOT"][0]; sc = bpy.context.scene
FPS = 24; NF = Y.get("frames", 240)
sc.render.use_persistent_data = True

# ------------------------------------------------------------------ Zimmer statt Studio
for o in list(bpy.data.objects):
    if o.name == "cyc" or (o.type == "LIGHT"): bpy.data.objects.remove(o, do_unlink=True)
def mat(name, col, rough=0.6, sheen=0.0):
    return G["principled"](name, col, rough=rough, sheen=sheen, spec=0.3)
def box(name, loc, size, m):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.active_object; o.name = name; o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    o.data.materials.append(m); return o
# Holzboden: Dielen aus Wave-Textur + Rauschen
wood = bpy.data.materials.new("wood"); wood.use_nodes = True; nt = wood.node_tree; b = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 7.0, 1.0); nt.links.new(tc.outputs["Object"], mp.inputs[0])
wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 2.0; wv.inputs["Distortion"].default_value = 6; wv.inputs["Detail"].default_value = 3; nt.links.new(mp.outputs[0], wv.inputs[0])
br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1.6; br.inputs["Mortar Size"].default_value = 0.004; br.offset = 0.5
br.inputs["Color1"].default_value = (*hexc("#9a6238"), 1); br.inputs["Color2"].default_value = (*hexc("#7d4c2b"), 1); br.inputs["Mortar"].default_value = (*hexc("#3a2414"), 1)
mpb = nt.nodes.new("ShaderNodeMapping"); mpb.inputs["Scale"].default_value = (0.35, 2.2, 1); nt.links.new(tc.outputs["Object"], mpb.inputs[0]); nt.links.new(mpb.outputs[0], br.inputs[0])
mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 0.35
nt.links.new(br.outputs["Color"], mx.inputs[6]); nt.links.new(wv.outputs["Color"], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = 0.42; b.inputs["Coat Weight"].default_value = 0.25; b.inputs["Coat Roughness"].default_value = 0.2
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0)); fl = bpy.context.active_object; fl.name = "floor"; fl.data.materials.append(wood)
# Teppich (rund, wollig, ruhig): einfarbig mit feinem Wollrauschen + Rand
rug = bpy.data.materials.new("rug"); rug.use_nodes = True; nt = rug.node_tree; b = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18; nt.links.new(tc.outputs["Object"], nz.inputs[0])
cr = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(nz.outputs["Fac"], cr.inputs[0]); cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[1].position = 0.65
cr.color_ramp.elements[0].color = (*hexc("#e3c6b4"), 1); cr.color_ramp.elements[1].color = (*hexc("#ebd2c2"), 1)
nt.links.new(cr.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.95; b.inputs["Sheen Weight"].default_value = 1.0; b.inputs["Specular IOR Level"].default_value = 0.1
nz2 = nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 900; bm_ = nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = 0.35
nt.links.new(tc.outputs["Object"], nz2.inputs[0]); nt.links.new(nz2.outputs["Fac"], bm_.inputs["Height"]); nt.links.new(bm_.outputs["Normal"], b.inputs["Normal"])
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.62, depth=0.008, location=(0.0, 0.05, 0.004)); rg = bpy.context.active_object; rg.name = "rug"; rg.data.materials.append(rug)
bv = rg.modifiers.new("bev", "BEVEL"); bv.width = 0.003; bv.segments = 3
# Wand hinten + Sockelleiste, Wand links
wall = mat("wall", hexc("#e9d3bd"), rough=0.9)
box("wall_back", (0, 1.6, 1.2), (8, 0.05, 2.4), wall); box("wall_left", (-2.2, 0, 1.2), (0.05, 8, 2.4), wall)
box("skirting", (0, 1.57, 0.04), (8, 0.02, 0.08), mat("skirt", hexc("#f4ece2"), 0.5))
# Stehlampe hinten links: Fuss, Stange, Schirm (leuchtet), warmes Punktlicht
lm = mat("lamp_metal", hexc("#3b3330"), 0.35)
bpy.ops.mesh.primitive_cylinder_add(radius=0.13, depth=0.02, location=(-0.85, 1.05, 0.01)); bpy.context.active_object.data.materials.append(lm)
bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=1.3, location=(-0.85, 1.05, 0.66)); bpy.context.active_object.data.materials.append(lm)
bpy.ops.mesh.primitive_cone_add(radius1=0.24, radius2=0.15, depth=0.28, location=(-0.85, 1.05, 1.36)); shade = bpy.context.active_object
sm = bpy.data.materials.new("shade"); sm.use_nodes = True; bs = sm.node_tree.nodes["Principled BSDF"]; bs.inputs["Base Color"].default_value = (*hexc("#f7e3c4"), 1)
bs.inputs["Emission Color"].default_value = (1.0, 0.72, 0.42, 1); bs.inputs["Emission Strength"].default_value = 1.5; bs.inputs["Transmission Weight"].default_value = 0.4; shade.data.materials.append(sm)
def light(name, kind, loc, en, col, size=0.3, tgt=None):
    d = bpy.data.lights.new(name, kind); d.energy = en; d.color = col
    if kind == "AREA": d.size = size
    else: d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d); o.location = loc; sc.collection.objects.link(o)
    if tgt is not None: o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o
light("lamp", "POINT", (-0.85, 1.05, 1.32), Y.get("lamp_e", 25), (1.0, 0.70, 0.42), 0.12)
light("window", "AREA", (1.6, -1.0, 1.4), Y.get("key_e", 70), (1.0, 0.93, 0.84), 1.6, tgt=(0, 0, 0.2))      # weiches Fensterlicht (Key)
light("fill", "AREA", (-1.4, -1.6, 0.6), Y.get("fill_e", 14), (0.80, 0.86, 1.0), 2.0, tgt=(0, 0, 0.2))
light("rim", "AREA", (0.3, 1.1, 0.7), Y.get("rim_e", 45), (1.0, 0.80, 0.55), 0.5, tgt=(0, 0, 0.22))   # warmes Gegenlicht fuer die Fellkante
w = sc.world; w.node_tree.nodes["Background"].inputs[0].default_value = (0.95, 0.80, 0.65, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.18
sc.view_settings.exposure = Y.get("exp", -1.0)
cam.data.lens = Y.get("lens", 50); cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = Y.get("fstop", 2.2)
foc = bpy.data.objects.new("focus", None); sc.collection.objects.link(foc); cam.data.dof.focus_object = foc

# ------------------------------------------------------------------ Skelett
def tailpts():
    return np.array(L["tail_pts"])
TP = tailpts()
arm_d = bpy.data.armatures.new("nami_rig"); arm = bpy.data.objects.new("nami_rig", arm_d); sc.collection.objects.link(arm); arm.parent = root
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode="EDIT")
EB = arm_d.edit_bones
def bone(name, h, t, parent=None):
    b_ = EB.new(name); b_.head = h; b_.tail = t
    if parent: b_.parent = EB[parent]; b_.use_connect = False
    return b_
bone("root", (0, 0.095, 0.030), (0, 0.095, 0.080))   # Drehpunkt hinten unten am Po   # Drehpunkt an den Hinterpfoten -> Sitzen = Kippen nach hinten
bone("pelvis", (0, 0.070, 0.112), (0, 0.022, 0.115), "root")
bone("spine", (0, 0.022, 0.115), (0, -0.022, 0.120), "pelvis")
bone("chest", (0, -0.022, 0.120), (0, -0.050, 0.150), "spine")
bone("neck", (0, -0.050, 0.150), (0, -0.060, 0.190), "chest")
bone("head", (0, -0.060, 0.190), (0, -0.060, 0.300), "neck")
for k, nm in (("ear_up", "ear_R"), ("ear_fold", "ear_L")):
    E = L[k]; bs_ = Vector(E["base"]); bone(nm, bs_ + Vector((0, 0.004, -0.008)), bs_ + Vector((0.3 * np.sign(bs_.x) * 0.06, 0.0, 0.06)), "head")
idx = np.linspace(0, len(TP) - 1, 6).astype(int)
for i in range(5):
    bone("tail_%d" % i, TP[idx[i]][:3], TP[idx[i + 1]][:3], "pelvis" if i == 0 else "tail_%d" % (i - 1))
LEGS = {}
for lg, pw, par, tag in (("leg_f", "paw_f", "chest", "f"), ("leg_h", "paw_h", "pelvis", "h")):
    g = L[lg]; P = L[pw]
    for sx, side in ((1, "L"), (-1, "R")):
        a = Vector((sx * g["a"][0], g["a"][1], g["a"][2] + 0.01)); m_ = Vector((sx * g["a"][0], (g["a"][1] + g["b"][1]) / 2, 0.055)); e_ = Vector((sx * P["c"][0], P["c"][1], 0.012))
        bone("leg_%s%s_u" % (tag, side), a, m_, par); bone("leg_%s%s_l" % (tag, side), m_, e_, "leg_%s%s_u" % (tag, side))
        LEGS[(tag, side)] = (np.array(a), np.array(m_), np.array(e_), g["r"])
bone("scarf", (0, -0.075, 0.150), (0, -0.095, 0.110), "chest")
bpy.ops.object.mode_set(mode="OBJECT")
for pb in arm.pose.bones: pb.rotation_mode = "XYZ"

# ------------------------------------------------------------------ Gewichte (aus der Form berechnet)
V = np.array([v.co[:] for v in body.data.vertices]); nV = len(V); x, y, z = V.T
W = {}
def add(nm, wv):
    W[nm] = W.get(nm, 0) + wv
H = L["head"]
def ell(P_, c, r): return S.ell(P_, c, r)
hd = ell(V, H["c"], H["r"])
w_ear = sstep(hd, 0.003, 0.012) * sstep(z, 0.262, 0.285)
# Rute
dd = np.linalg.norm(V[:, None, :] - TP[None, :, :3], axis=2); ii = np.argmin(dd, 1); seg_d = dd[np.arange(nV), ii] - TP[ii, 3]
bd = ell(V, L["body"]["c"], L["body"]["r"])
w_tail = (1 - sstep(seg_d, 0.002, 0.008)) * sstep(bd, -0.002, 0.012) * (1 - w_ear)
# Beine
w_leg_tot = np.zeros(nV)
for (tag, side), (a, m_, e_, r) in LEGS.items():
    ab = e_ - a; t = np.clip(((V - a) @ ab) / (ab @ ab), 0, 1); dseg = np.linalg.norm(V - (a + t[:, None] * ab), axis=1)
    wl = (1 - sstep(dseg - r, 0.006, 0.016)) * (1 - sstep(z, 0.070, 0.098)) * ((x * (1 if side == "L" else -1)) > 0.004)
    wl = wl * (1 - w_tail); low = 1 - sstep(z, 0.040, 0.062)
    add("leg_%s%s_l" % (tag, side), wl * low); add("leg_%s%s_u" % (tag, side), wl * (1 - low)); w_leg_tot += wl
# Kopf / Hals / Rumpf
nrm_ = np.array([0, -0.30, 1.0]); nrm_ /= np.linalg.norm(nrm_); p0 = np.array([0, -0.062, 0.178])
sd = (V - p0) @ nrm_
w_head = sstep(sd, -0.010, 0.016) * (1 - w_tail) * (1 - w_leg_tot)
w_neck = sstep(sd, -0.040, -0.008) * (1 - w_head) * (1 - w_tail) * (1 - w_leg_tot)
add("head", w_head * (1 - w_ear))
for sx, nm in ((1, "ear_L"), (-1, "ear_R")): add(nm, w_head * w_ear * ((x * sx) > 0))
add("neck", w_neck)
rest = np.clip(1 - w_head - w_neck - w_tail - w_leg_tot, 0, 1)
wp = sstep(y, 0.020, 0.060); wc = 1 - sstep(y, -0.040, 0.000)
add("pelvis", rest * wp); add("chest", rest * wc); add("spine", rest * np.clip(1 - wp - wc, 0, 1))
fi = TP.shape[0]
seg = np.clip(ii / (fi - 1) * 5, 0, 4.999); k0 = np.floor(seg).astype(int); fr_ = seg - k0
for k in range(5):
    add("tail_%d" % k, w_tail * ((k0 == k) * (1 - fr_ * 0.5) + (k0 == k - 1) * fr_ * 0.5))
tot = sum(W.values()) + 1e-9
for nm, wv in W.items():
    vg = body.vertex_groups.new(name=nm); wv = wv / tot; q = np.round(wv, 2)
    for val in np.unique(q):
        if val <= 0: continue
        vg.add(np.where(q == val)[0].tolist(), float(val), "REPLACE")
am = body.modifiers.new("arm", "ARMATURE"); am.object = arm
while body.modifiers.find("arm") > 0:
    with bpy.context.temp_override(object=body): bpy.ops.object.modifier_move_up(modifier="arm")
print("ANIM Gewichte", {k: round(float((v / tot).sum()), 1) for k, v in W.items()})

# Gesichtsteile, Blume, Halstuch an Knochen haengen
bpy.context.view_layer.update()
def to_bone(o, bn):
    mw = o.matrix_world.copy(); o.parent = arm; o.parent_type = "BONE"; o.parent_bone = bn; o.matrix_world = mw
tanc = bpy.data.objects.new("tongue_anchor", None); sc.collection.objects.link(tanc); tanc.parent = root; bpy.context.view_layer.update()
to_bone(tanc, "head"); tg_ = PARTS["mouth"]["tongue"]; tg_.parent = tanc; tg_.matrix_parent_inverse.identity()   # Zungen-Posen bleiben in Koerperkoordinaten
for o in list(root.children):
    if o.name.startswith(("eye_L", "eye_R", "eyefill", "nose", "mouth", "petal", "fl_", "flower")) and o.parent == root: to_bone(o, "head")
for o in list(root.children):
    if o.name.startswith("scarf_band"): to_bone(o, "neck")
    if o.name.startswith("scarf_flap"): to_bone(o, "scarf")
print("ANIM am Kopf:", sorted(o.name for o in arm.children if o.parent_bone == "head")[:40])
print("ANIM root-Kinder:", sorted(o.name for o in root.children))

# ------------------------------------------------------------------ Fell an den verformten Koerper binden
fur = PARTS["fur"]; hc = fur.data; NC = len(hc.curves); K = len(hc.points) // NC
PTS = np.empty(len(hc.points) * 3, np.float32); hc.attributes["position"].data.foreach_get("vector", PTS); PTS = PTS.reshape(NC, K, 3).astype(np.float64)
body.data.calc_loop_triangles(); TRI = np.array([t.vertices[:] for t in body.data.loop_triangles])
bvh = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(t) for t in TRI])
tid = np.array([bvh.find_nearest(Vector(p))[2] for p in PTS[:, 0]])
def frames(Vx):
    a_, b_, c_ = Vx[TRI[tid, 0]], Vx[TRI[tid, 1]], Vx[TRI[tid, 2]]
    t_ = b_ - a_; t_ /= np.linalg.norm(t_, axis=1, keepdims=True); n_ = np.cross(b_ - a_, c_ - a_); n_ /= np.linalg.norm(n_, axis=1, keepdims=True)
    bb = np.cross(n_, t_); o_ = (a_ + b_ + c_) / 3
    return o_, np.stack([t_, bb, n_], 2)   # Spalten = Achsen
O0, R0 = frames(V)
LOC = np.einsum("nji,nkj->nki", R0, PTS - O0[:, None, :])   # R^T (p - o)
def update_fur():
    keep = []
    for md in body.modifiers:
        keep.append(md.show_viewport); md.show_viewport = md.name == "arm" or md.type == "COLLISION"
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh()
    Vd = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", Vd); Vd = Vd.reshape(-1, 3); ev.to_mesh_clear()
    for md, k_ in zip(body.modifiers, keep): md.show_viewport = k_
    O1, R1 = frames(Vd); P1 = O1[:, None, :] + np.einsum("nij,nkj->nki", R1, LOC)
    hc.attributes["position"].data.foreach_set("vector", P1.reshape(-1).astype(np.float32)); hc.update_tag()

# ------------------------------------------------------------------ Phase B: Bewegung aus Kurven (statt Einzelformeln)
# Prinzip: Hauptposen als Schluesselwerte -> monotone kubische Kurven (weiches Ein-/Ausfedern, kein Ueberschwingen),
# Nachschwingen/Ueberlappung ueber gedaempfte Federn, Gang aus der tatsaechlich gelaufenen Strecke (keine rutschenden Pfoten).
def curve(keys, t):
    ts = [k[0] for k in keys]; vs = [float(k[1]) for k in keys]; n = len(ts)
    if t <= ts[0]: return vs[0]
    if t >= ts[-1]: return vs[-1]
    d = [(vs[i + 1] - vs[i]) / (ts[i + 1] - ts[i]) for i in range(n - 1)]
    m = [0.0] * n
    for i in range(1, n - 1):
        m[i] = 0.0 if d[i - 1] * d[i] <= 0 else 2.0 / (1.0 / d[i - 1] + 1.0 / d[i])
    i = max(j for j in range(n - 1) if ts[j] <= t); h = ts[i + 1] - ts[i]; s = (t - ts[i]) / h
    h00 = 2 * s ** 3 - 3 * s ** 2 + 1; h10 = s ** 3 - 2 * s ** 2 + s; h01 = -2 * s ** 3 + 3 * s ** 2; h11 = s ** 3 - s ** 2
    return h00 * vs[i] + h10 * h * m[i] + h01 * vs[i + 1] + h11 * h * m[i + 1]
class Follow:   # gedaempfte Feder 2. Ordnung (Frequenz f Hz, Daempfung z)
    def __init__(s, f=3.0, z=0.6, x0=0.0): s.w = 2 * math.pi * f; s.z = z; s.x = x0; s.v = 0.0
    def step(s, target, dt):
        for _ in range(4):
            h = dt / 4; a = s.w * s.w * (target - s.x) - 2 * s.z * s.w * s.v; s.v += a * h; s.x += s.v * h
        return s.x
TESTS = {
    # Gehen: anlaufen, gehen, abbremsen, stehen (Seitenansicht)
    "gehen": dict(T=5.0, x=[(0, -0.55), (0.6, -0.52), (3.6, 0.30), (4.3, 0.36)], y=[(0, 0.0)], yaw=[(0, -90)],
                  head_yaw=[(0, 0), (3.9, 0), (4.5, 25)], look_yaw=[(0, 0), (3.8, 0), (4.1, 22)], expr=[(0, "neutral"), (2.2, "zu"), (2.32, "neutral"), (4.4, "freudig")],
                  cam=dict(mode="side", dist=1.10, h=0.19, track=0.95)),
    # Hinsetzen + Aufstehen (vorn/3/4)
    "sitzen": dict(T=5.0, x=[(0, 0.0)], y=[(0, 0.0)], yaw=[(0, 0)],
                   sit=[(0, 0), (0.6, 0), (0.8, -0.10), (1.35, 1.0), (3.0, 1.0), (3.25, 1.06), (3.9, 0.0)],
                   head_pitch=[(0, 0), (0.7, 3), (1.3, -6), (1.6, 0), (3.1, 4), (3.6, -3), (4.0, 0)], head_roll=[(0, 0), (1.9, 0), (2.3, 12), (2.8, 12), (3.1, 0)],
                   expr=[(0, "neutral"), (1.45, "freudig"), (2.6, "zu"), (2.72, "freudig"), (3.9, "neutral")], tail_wag=[(0, 0.3), (1.5, 1.0), (3.0, 0.4)],
                   cam=dict(mode="fix", pos=(0.55, -1.05, 0.26), tgt=(0.0, -0.03, 0.15))),
    # Drehen auf der Stelle: Blick fuehrt, Kopf folgt, Koerper zuletzt (Tippelschritte aus der Drehung)
    "drehen": dict(T=5.0, x=[(0, 0.0)], y=[(0, 0.0)], yaw=[(0, 0), (0.9, 0), (2.1, 75), (3.2, 75), (4.4, 0)],
                   look_yaw=[(0, 0), (0.5, 0), (0.7, 30), (2.0, 10), (2.2, 0), (2.7, 0), (2.85, -30), (4.2, -6), (4.5, 0)],
                   head_yaw=[(0, 0), (0.6, 0), (1.0, 28), (2.1, 8), (2.5, 0), (2.8, 0), (3.1, -28), (4.3, -6), (4.7, 0)],
                   expr=[(0, "neutral"), (0.62, "zu"), (0.72, "neutral"), (2.75, "zu"), (2.85, "neutral")],
                   cam=dict(mode="fix", pos=(0.0, -1.20, 0.24), tgt=(0.0, -0.02, 0.15))),
    # Kopf und Blick: Augen zuerst, Kopf folgt mit Nachschwingen, Blinzeln bei grossen Blickspruengen
    "kopf": dict(T=5.0, x=[(0, 0.0)], y=[(0, 0.0)], yaw=[(0, 0)],
                 look_yaw=[(0, 0), (0.5, 0), (0.62, -26), (1.8, -26), (1.92, 24), (3.0, 24), (3.12, 0), (4.2, 0)], look_pitch=[(0, 0), (3.1, 0), (3.25, 14), (4.0, 14), (4.3, 0)],
                 head_yaw=[(0, 0), (0.6, 0), (1.0, -24), (1.9, -24), (2.35, 22), (3.1, 22), (3.5, 0)], head_pitch=[(0, 0), (3.2, 0), (3.6, 12), (4.1, 12), (4.6, 0)], head_roll=[(0, 0), (3.3, 0), (3.7, -9), (4.2, -9), (4.6, 0)],
                 expr=[(0, "neutral"), (1.86, "zu"), (1.98, "neutral"), (3.4, "freudig")], tail_wag=[(0, 0.4)],
                 cam=dict(mode="fix", pos=(0.20, -0.95, 0.27), tgt=(0.0, -0.06, 0.20))),
    # Stofftest Halstuch: Hopser + Kopfdrehung (Nahaufnahme)
    "stoff": dict(T=3.5, x=[(0, 0.0)], y=[(0, 0.0)], yaw=[(0, 0)], hops=[0.7, 1.15], head_yaw=[(0, 0), (1.9, 0), (2.3, 35), (2.9, -10), (3.3, 0)],
                  expr=[(0, "freudig")], tail_wag=[(0, 0.6)], cam=dict(mode="fix", pos=(0.38, -0.95, 0.27), tgt=(0.0, -0.05, 0.19))),
    # Laengere Sequenz: herein, anhalten, zur Kamera schauen, hinsetzen, Kopf schief, aufstehen, umdrehen, hinaus
    "sequenz": dict(T=11.0, x=[(0, -0.62), (0.5, -0.60), (3.0, -0.04), (3.6, 0.0), (9.4, 0.0), (9.9, 0.03), (11.0, 0.36)], y=[(0, 0.0)],
                    yaw=[(0, -90), (3.3, -90), (4.3, -8), (8.6, -8), (9.5, -90)],
                    look_yaw=[(0, 0), (2.9, 0), (3.05, 32), (3.9, 8), (4.4, 0), (8.3, 0), (8.45, -30), (9.3, -5), (9.6, 0)],
                    head_yaw=[(0, 0), (3.0, 0), (3.4, 38), (4.3, 6), (4.7, 0), (8.35, 0), (8.7, -30), (9.5, 0)],
                    head_pitch=[(0, 0), (4.4, 0), (4.7, 4), (5.25, -6), (5.6, 0), (7.6, 3), (8.1, -3), (8.4, 0)],
                    head_roll=[(0, 0), (5.9, 0), (6.35, 14), (7.0, 14), (7.4, 0)],
                    sit=[(0, 0), (4.5, 0), (4.68, -0.10), (5.25, 1.0), (7.55, 1.0), (7.75, 1.06), (8.35, 0.0)],
                    expr=[(0, "neutral"), (1.4, "zu"), (1.52, "neutral"), (3.0, "zu"), (3.1, "neutral"), (5.3, "freudig"), (6.3, "hihi"), (7.1, "freudig"), (8.4, "zu"), (8.5, "neutral")],
                    tail_wag=[(0, 0.4), (5.2, 0.4), (5.6, 1.0), (7.4, 1.0), (8.0, 0.4)],
                    cam=dict(mode="track", pos=(0.30, -1.20, 0.27), push=0.22, tgt=(0.0, -0.02, 0.16), track=0.55)),
}
TN = Y.get("test", "gehen"); TD = TESTS[TN]; NF = int(TD["T"] * FPS)
def tr(name, t, dflt=0.0):
    return curve(TD[name], t) if name in TD else dflt
def expr_at(t):
    e = TD.get("expr", [(0, "neutral")]); cur = e[0][1]
    for t_, nm in e:
        if t >= t_: cur = nm
    return cur
FW = dict(head_y=Follow(2.6, 0.55), head_p=Follow(2.8, 0.55), head_r=Follow(2.2, 0.5), ear=Follow(3.2, 0.18), ear_s=Follow(2.6, 0.2),
          tail=Follow(2.0, 0.25), tail_s=Follow(1.6, 0.3), body_r=Follow(2.4, 0.45), sq=Follow(4.0, 0.28, 1.0), sitv=Follow(5.0, 0.7))
ST = dict(dist=0.0, px=None, py=None, pyaw=None, pvx=0.0, phead=0.0)
STRIDE = Y.get("stride", 0.075)
def hop_at(t):
    z = 0.0; sq = 0.0
    for h0 in TD.get("hops", []):
        u = (t - h0) / 0.34
        if -0.35 < u < 0: sq += 0.10 * math.sin(math.pi * (-u / 0.35))        # Ausholen: in die Knie
        if 0 <= u <= 1: z += 0.040 * math.sin(math.pi * u); sq -= 0.10 * math.sin(math.pi * u)   # Flug: gestreckt
        if 1 < u < 1.5: sq += 0.14 * math.sin(math.pi * (u - 1) / 0.5)          # Landung: Squash
    return z, sq
def pose_at(t, dt):
    P = {}
    x = tr("x", t); y = tr("y", t); yaw = tr("yaw", t)
    if ST["px"] is None: ST.update(px=x, py=y, pyaw=yaw)
    vx = (x - ST["px"]) / dt; vy = (y - ST["py"]) / dt; vyaw = (yaw - ST["pyaw"]) / dt; spd = math.hypot(vx, vy)
    acc = (vx - ST["pvx"]) / dt
    ST["dist"] += spd * dt + abs(math.radians(vyaw)) * 0.045 * dt   # Drehung auf der Stelle erzeugt Tippelschritte
    ST.update(px=x, py=y, pyaw=yaw, pvx=vx)
    gait = min(1.0, (spd + abs(math.radians(vyaw)) * 0.045) / 0.16)   # Gangamplitude aus Tempo (Stehen = 0, weich)
    ph = 2 * math.pi * ST["dist"] / STRIDE
    hz, hsq = hop_at(t)
    bob = 0.0065 * gait * (0.5 - 0.5 * math.cos(2 * ph))
    P["root_loc"] = (x, y, bob + hz); P["yaw"] = yaw
    P["body_roll"] = FW["body_r"].step(3.5 * gait * math.sin(ph) - 0.04 * vyaw * 0.0, dt)
    P["body_pitch"] = -2.0 * gait * math.cos(2 * ph) - 0.012 * acc   # beim Anlaufen nach vorn, beim Bremsen zurueck
    # Beine: Trab, diagonale Paare (vL+hR, vR+hL); Unterschenkel hebt im Vorschwung
    def leg(phase):
        sw = math.sin(phase); lift = max(0.0, math.cos(phase)); return Y.get("swing", 40) * gait * sw, -Y.get("lift", 55) * gait * lift
    P["fL"] = leg(ph); P["hR"] = leg(ph); P["fR"] = leg(ph + math.pi); P["hL"] = leg(ph + math.pi)
    if hz > 0.002: P["fL"] = P["fR"] = (-18, -30); P["hL"] = P["hR"] = (24, 20)   # Flug: Vorderbeine nach vorn, Hinterbeine gestreckt nach hinten
    sit_t = tr("sit", t) if "sit" in TD else 0.0; P["sit"] = sit_t
    sitv = (sit_t - FW["sitv"].x) / dt; FW["sitv"].step(sit_t, dt)
    # Squash/Stretch: Landung beim Hinsetzen, Hopser, Feder
    land = max(0.0, -sitv) * 0.0 + (0.08 if (0.98 < sit_t < 1.02 and abs(sitv) < 0.6 and t < 2.0 and sit_t > 0.99) else 0.0)
    P["sq"] = FW["sq"].step(1.0 - hsq - land, dt)
    # Kopf: Zielwerte + Feder (Kopf kommt nach dem Blick, schwingt leicht nach); beim Gehen Gegennicken
    hy = tr("head_yaw", t); hp = tr("head_pitch", t) + 2.5 * gait * math.cos(2 * ph - 0.6); hr = tr("head_roll", t)
    P["head"] = (FW["head_p"].step(hp, dt), FW["head_y"].step(hy, dt), FW["head_r"].step(hr - 0.5 * P["body_roll"], dt))
    # Augen: Blick fuehrt; was der Kopf schon dreht, muessen die Augen nicht mehr
    ly = tr("look_yaw", t, hy); lp = tr("look_pitch", t, 0.0)
    P["look"] = (max(-28, min(28, ly - P["head"][1] * 0.85)), max(-15, min(15, lp - P["head"][0] * 0.5)))
    # Ohren/Rute: Ueberlappung aus Koerper- und Kopfbewegung
    hvel = (P["head"][1] - ST["phead"]) / dt; ST["phead"] = P["head"][1]
    P["ear"] = FW["ear"].step(-0.35 * (bob + hz) * 600 - 0.02 * hvel + 6 * (1 - gait) * 0, dt)
    P["ear_s"] = FW["ear_s"].step(-0.06 * hvel, dt)
    wag = tr("tail_wag", t, 0.35)
    P["tail"] = 16 * wag * math.sin(2 * math.pi * 2.4 * t) + FW["tail"].step(-0.05 * vyaw - 0.004 * acc * 30, dt)
    P["tail_up"] = FW["tail_s"].step(-(bob + hz) * 500, dt)
    P["expr"] = expr_at(t); P["mouth"] = Y.get("mouth_force", "laecheln")   # Phase B: Mund zu (offener Mund wird in Phase C neu gebaut)
    return P

PB = arm.pose.bones
SITP = dict(tilt=26, drop=0.06, fl_fwd=-8, fl_scale=0.04, hu=-80, hl=85, splay=-45, tx=-70, ty=45); SITP.update(Y.get("sitp", {}))
def R(a): return math.radians(a)
def apply(P):
    root.location = P["root_loc"]; root.rotation_euler = (0, 0, R(P["yaw"])); s = P["sq"]; root.scale = (1 / math.sqrt(s), 1 / math.sqrt(s), s)
    st = P["sit"]; SP = SITP; SA = SP["tilt"] * st
    PB["root"].location = (0, -SP["drop"] * st, 0); PB["root"].rotation_euler = (R(-SA + P["body_pitch"]), R(P["body_roll"]), 0)
    for side, sg in (("L", 1), ("R", -1)):
        fu, fl_ = P["f" + side]; hu, hl_ = P["h" + side]
        PB["leg_f%s_u" % side].rotation_euler = (R(fu + SA + SP["fl_fwd"] * st), 0, 0); PB["leg_f%s_u" % side].scale = (1, 1 + SP["fl_scale"] * st, 1)
        PB["leg_f%s_l" % side].rotation_euler = (R(fl_ - SP["fl_fwd"] * st * 0.5), 0, 0)
        PB["leg_h%s_u" % side].rotation_euler = (R(hu + SP["hu"] * st), 0, R(sg * SP["splay"] * st))
        PB["leg_h%s_l" % side].rotation_euler = (R(-hl_ * 0.6 + SP["hl"] * st), 0, 0)
    for i in range(5):
        PB["tail_%d" % i].rotation_euler = (R(SP["tx"] * st * (1.0 if i < 2 else 0.4) + P["tail_up"] * (0.2 if i < 2 else 0.5)), R(SP["ty"] * st * (1.0 if i < 2 else 0.3)), R(P["tail"] * (0.35 + 0.15 * i) * (1 - 0.6 * st)))
    PB["chest"].rotation_euler = (0, R(-0.6 * P["body_roll"]), 0)
    hp, hy, hr = P["head"]; sit_comp = -SA
    PB["neck"].rotation_euler = (R(-0.4 * sit_comp + 0.35 * hp), R(0.35 * hr), R(0.35 * hy))
    PB["head"].rotation_euler = (R(-0.6 * sit_comp + 0.65 * hp), R(0.65 * hr), R(0.65 * hy))
    for side, sg in (("L", 1), ("R", -1)): PB["ear_%s" % side].rotation_euler = (R(P["ear"]), R(sg * 0.3 * P["ear"]), R(sg * P["ear_s"]))
    G["set_expr"](P["expr"])
    for tag in ("L", "R"): G["eye_look"](tag, P["look"][0], P["look"][1])
    if P["mouth"]: G["set_mouth"](PARTS["mouth"], P["mouth"])

CS = dict(x=None)
def camera(t):
    C = TD["cam"]
    if C["mode"] == "side":
        tx = root.location.x * C.get("track", 1.0); CS["x"] = tx if CS["x"] is None else CS["x"] + (tx - CS["x"]) * 0.18
        pos = Vector((CS["x"], -C["dist"], C["h"])); tgt = Vector((CS["x"], 0.0, 0.15))
    elif C["mode"] == "track":
        tx = root.location.x * C["track"]; CS["x"] = tx if CS["x"] is None else CS["x"] + (tx - CS["x"]) * 0.06
        u = curve([(0, 0), (TD["T"], 1)], t); u = u * u * (3 - 2 * u)
        pos = Vector(C["pos"]) + Vector((CS["x"], C["push"] * u, -0.02 * u)); tgt = Vector(C["tgt"]) + Vector((CS["x"], 0, 0.01 * u))
    else:
        pos = Vector(C["pos"]); tgt = Vector(C["tgt"])
    G["look_at"](cam, pos, tgt); foc.location = (root.location.x, root.location.y - 0.08, 0.20)

# ------------------------------------------------------------------ Halstuch-Zipfel: echte Stoffsimulation (an Brust gepinnt, Kollision mit dem Koerper)
flap = PARTS["flap"]; CLOTH = None
if Y.get("cloth", 1):
    to_bone(flap, "chest"); NU, NV = 17, 14
    vg = flap.vertex_groups.new(name="pin")
    for i in range(NV + 1):
        w = max(0.0, 1.0 - i / Y.get("pin_rows", 2.6))
        if w > 0: vg.add([i * NU + j for j in range(NU)], w, "REPLACE")
    CLOTH = flap.modifiers.new("cloth", "CLOTH")
    while flap.modifiers.find("cloth") > 0:
        with bpy.context.temp_override(object=flap): bpy.ops.object.modifier_move_up(modifier="cloth")
    cs = CLOTH.settings; cs.quality = Y.get("cq", 10); cs.mass = Y.get("cmass", 0.006); cs.air_damping = Y.get("cair", 2.0)
    cs.tension_stiffness = cs.compression_stiffness = Y.get("cstiff", 8.0); cs.shear_stiffness = 4.0; cs.bending_stiffness = Y.get("cbend", 0.02)
    cs.vertex_group_mass = "pin"; cs.pin_stiffness = 1.0
    cc = CLOTH.collision_settings; cc.use_collision = True; cc.distance_min = 0.0012; cc.collision_quality = 3; cc.use_self_collision = False
    CLOTH.point_cache.frame_start = 0; CLOTH.point_cache.frame_end = NF
    colm = body.modifiers.new("collision", "COLLISION"); body.collision.thickness_outer = 0.0015; body.collision.cloth_friction = 5.0
    bpy.context.view_layer.update()
    for ch in list(flap.children):   # Schriftzug + Saum folgen dem Stoff
        if ch.type != "MESH": continue
        sd = ch.modifiers.new("sd", "SURFACE_DEFORM"); sd.target = flap
        while ch.modifiers.find("sd") > 0:
            with bpy.context.temp_override(object=ch): bpy.ops.object.modifier_move_up(modifier="sd")
        bpy.context.view_layer.objects.active = ch
        with bpy.context.temp_override(object=ch, active_object=ch): bpy.ops.object.surfacedeform_bind(modifier="sd")
        print("ANIM SD gebunden", ch.name, sd.is_bound)

# ------------------------------------------------------------------ Ablauf: 1) Posen als Keyframes, 2) Stoff backen, 3) rendern
dt = 1.0 / FPS; sc.frame_start = 0; sc.frame_end = NF - 1; sc.render.fps = FPS
POSES = []
bone_keys = [pb for pb in arm.pose.bones]
import time
t0 = time.time()
for f in range(NF):
    t = f / FPS; P = pose_at(t, dt); POSES.append(P); apply(P)
    for prop in ("location", "rotation_euler", "scale"): root.keyframe_insert(prop, frame=f)
    for pb in bone_keys:
        for prop in ("location", "rotation_euler", "scale"): pb.keyframe_insert(prop, frame=f)
print("ANIM Keyframes", NF, "%.1fs" % (time.time() - t0), flush=True)
if CLOTH:
    t0 = time.time()
    for f in range(NF): sc.frame_set(f)
    try:
        with bpy.context.temp_override(scene=sc, active_object=flap, object=flap, point_cache=CLOTH.point_cache): bpy.ops.ptcache.bake_from_cache()
        print("ANIM Stoff gebacken (aus Cache)", flush=True)
    except Exception as e: print("ANIM bake_from_cache?", e, flush=True)
    print("ANIM Stoffsimulation %.1fs" % (time.time() - t0), flush=True)
def apply_face(P):
    G["set_expr"](P["expr"])
    for tag in ("L", "R"): G["eye_look"](tag, P["look"][0], P["look"][1])
    if P["mouth"]: G["set_mouth"](PARTS["mouth"], P["mouth"])
frames_ = Y.get("test_frames") or list(range(Y.get("f0", 0), Y.get("f1", NF), Y.get("step", 1)))
TT = []
for f in frames_:
    t = f / FPS; sc.frame_set(f); apply_face(POSES[f]); camera(t); bpy.context.view_layer.update(); update_fur()
    sc.render.filepath = os.path.join(OUTD, "f_%04d.png" % f); t0 = time.time(); bpy.ops.render.render(write_still=True); TT.append(time.time() - t0)
    print("ANIM frame", f, "%.1fs" % TT[-1], flush=True)
json.dump(dict(test=TN, frames=len(TT), mean_s=sum(TT) / max(1, len(TT))), open(os.path.join(OUTD, "zeit.json"), "w"))
if Y.get("blend_out"): bpy.ops.wm.save_as_mainfile(filepath=Y["blend_out"], copy=True)
print("ANIM_DONE")
