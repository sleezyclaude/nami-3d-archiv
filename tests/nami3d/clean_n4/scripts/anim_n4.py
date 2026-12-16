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
# Teppich (rund, wollig): Ringmuster + Rauschen, Sheen
rug = bpy.data.materials.new("rug"); rug.use_nodes = True; nt = rug.node_tree; b = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord"); wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "RINGS"; wv.rings_direction = "SPHERICAL"; wv.inputs["Scale"].default_value = 3.0; wv.inputs["Distortion"].default_value = 1.5
nt.links.new(tc.outputs["Object"], wv.inputs[0]); cr = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(wv.outputs["Fac"], cr.inputs[0])
cr.color_ramp.elements[0].color = (*hexc("#e8c9b0"), 1); cr.color_ramp.elements[1].color = (*hexc("#c98d86"), 1)
nt.links.new(cr.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.95; b.inputs["Sheen Weight"].default_value = 1.0; b.inputs["Specular IOR Level"].default_value = 0.1
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 600; bm_ = nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = 0.5
nt.links.new(tc.outputs["Object"], nz.inputs[0]); nt.links.new(nz.outputs["Fac"], bm_.inputs["Height"]); nt.links.new(bm_.outputs["Normal"], b.inputs["Normal"])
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
bone("root", (0, 0.075, 0.015), (0, 0.075, 0.065))   # Drehpunkt an den Hinterpfoten -> Sitzen = Kippen nach hinten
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
    if o.name.startswith(("eye_L", "eye_R", "nose", "mouth", "petal", "fl_", "flower")) and o.parent == root: to_bone(o, "head")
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
        keep.append(md.show_viewport); md.show_viewport = md.name == "arm"
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh()
    Vd = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", Vd); Vd = Vd.reshape(-1, 3); ev.to_mesh_clear()
    for md, k_ in zip(body.modifiers, keep): md.show_viewport = k_
    O1, R1 = frames(Vd); P1 = O1[:, None, :] + np.einsum("nij,nkj->nki", R1, LOC)
    hc.attributes["position"].data.foreach_set("vector", P1.reshape(-1).astype(np.float32)); hc.update_tag()

# ------------------------------------------------------------------ Choreografie (Sekunden)
def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def seg_(t, a, b): return ease((t - a) / (b - a))
WJ = json.load(open(os.path.join(HERE, "..", "..", "..", "..", "nami-transfer", "to-pc", "stimme_m3", "words.json"), encoding="utf8")) if False else None
WORDS = json.load(open(Y.get("words", r"C:/Users/mauri/Desktop/Claude/nami-transfer/to-pc/stimme_m3/words.json"), encoding="utf8"))["words"]
T_AUDIO = Y.get("t_audio", 5.0)
class Spring:
    def __init__(s, k=90.0, d=9.0): s.x = 0.0; s.v = 0.0; s.k = k; s.d = d
    def step(s, target, dt):
        a = s.k * (target - s.x) - s.d * s.v; s.v += a * dt; s.x += s.v * dt; return s.x
spr = {n: Spring(*kd) for n, kd in dict(ear=(160, 7), tail=(70, 5), scarf=(110, 6), head=(120, 12)).items()}
prev = dict(z=0.0, x=0.0)

def pose_at(t, dt):
    P = {}
    # Weg: von rechts hereinhuepfen (0-3.0 s), abbremsen, zur Kamera drehen
    u = seg_(t, 0.0, 3.0); X0 = 0.60; xpos = X0 * (1 - u) ** 1.0
    hop_on = t < 3.0
    ph = (t * 2.6) % 1.0 if hop_on else 0
    hop = 0.026 * math.sin(math.pi * ph) * (1 - seg_(t, 2.6, 3.0)) if hop_on else 0
    yaw = -58 * (1 - seg_(t, 2.4, 3.4))
    # Plumpsen ins Sitzen 3.5-3.9 s (Heck runter, Brust hoch), Squash beim Aufsetzen
    sit = seg_(t, 3.45, 3.85); land = math.exp(-((t - 3.9) / 0.10) ** 2)
    sq = 1 - 0.07 * land + 0.05 * math.exp(-((t - 4.1) / 0.09) ** 2) * (t > 3.95)
    # Hopser-Squash: gestreckt in der Luft, gestaucht bei Landung
    if hop_on: sq *= 1 + 0.06 * math.sin(math.pi * ph) - 0.07 * math.exp(-(min(ph, 1 - ph) / 0.08) ** 2) * (1 - seg_(t, 2.6, 3.0))
    P["root_loc"] = (xpos, 0.03 * (1 - u), hop + 0.0); P["root_rot"] = (0, 0, math.radians(yaw)); P["root_scale"] = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq)
    # Beine: Hopsgang (vorn/hinten gegenphasig)
    sw = math.sin(2 * math.pi * ph) * (1 - seg_(t, 2.6, 3.0)) if hop_on else 0
    P["leg_f"] = 28 * sw; P["leg_h"] = -28 * sw
    P["pelvis"] = (0, 0, 0); P["sit"] = sit
    P["chest"] = (6 * sw, 0, 0)
    P["hind_fold"] = sit
    # Kopf: Neugier-Tilt 4.3-5.0 s, beim Reden leichtes Nicken, am Ende andere Seite
    tilt = 16 * seg_(t, 4.2, 4.7) * (1 - seg_(t, 4.9, 5.3)) - 10 * seg_(t, 7.8, 8.3)
    talk = T_AUDIO <= t <= T_AUDIO + 2.6
    nod = 4 * math.sin(2 * math.pi * 3.0 * (t - T_AUDIO)) if talk else 0
    P["head"] = (-6 + nod - 8 * sit * 0 + 4 * math.sin(2 * math.pi * 2.6 * t) * hop_on, math.radians(0) * 0, 0); P["head_roll"] = tilt
    P["head_yaw"] = 20 * (1 - seg_(t, 2.4, 3.6))   # waehrend sie hereinkommt, schaut sie schon zur Kamera
    # Ohren/Rute/Tuch: Federn hinter der Koerperbewegung
    acc = (hop - prev["z"]) / dt; prev["z"] = hop
    P["ear"] = max(-25, min(25, spr["ear"].step(-0.9 * acc * 0.6, dt) * 12)) + 6 * math.sin(2 * math.pi * 1.1 * t) * 0.3
    wag_amp = 14 + 22 * seg_(t, 7.5, 8.0)
    P["tail"] = wag_amp * math.sin(2 * math.pi * (2.2 + 1.5 * seg_(t, 7.5, 8.0)) * t) + spr["tail"].step(acc * 0.5, dt) * 30
    P["scarf"] = spr["scarf"].step(-acc * 0.7 + (sw * 0.0), dt) * 30
    # Mimik
    if t < 3.9: ex = "freudig"
    elif t < 4.2: ex = "wow"
    elif t < T_AUDIO: ex = "neutral"
    elif t < T_AUDIO + 2.7: ex = "redend"
    elif t < 7.6: ex = "freudig"
    else: ex = "hihi"
    if 6.35 < t < 6.47 or 1.6 < t < 1.72: ex = "zu"   # Blinzeln
    P["expr"] = ex
    # Lippensync
    mouth = None
    if talk:
        ta = t - T_AUDIO; mouth = "laecheln"
        for w_ in WORDS:
            if w_["s"] - 0.03 <= ta <= w_["e"]:
                ws = w_["w"].strip("?!.,").lower(); nsyl = max(1, sum(ws.count(v) for v in "aeiou"))
                a_ = abs(math.sin(math.pi * nsyl * (ta - w_["s"] + 0.03) / (w_["e"] - w_["s"] + 0.03)))
                if a_ > 0.55: mouth = "o" if ws in ("du",) else "offen"
                elif a_ > 0.2: mouth = "freude"
                else: mouth = "laecheln"
    P["mouth"] = mouth
    return P

PB = arm.pose.bones
def apply(P):
    root.location = P["root_loc"]; root.rotation_euler = P["root_rot"]; root.scale = P["root_scale"]
    for side in "LR":
        PB["leg_f%s_u" % side].rotation_euler = (math.radians(P["leg_f"]), 0, 0); PB["leg_f%s_l" % side].rotation_euler = (math.radians(-0.4 * P["leg_f"]), 0, 0)
        hf = P["hind_fold"]
        PB["leg_h%s_u" % side].rotation_euler = (math.radians(P["leg_h"] - 0 * hf), 0, 0)
        PB["leg_h%s_l" % side].rotation_euler = (math.radians(-0.4 * P["leg_h"] + 24 * hf), 0, 0)
    PB["pelvis"].rotation_euler = tuple(math.radians(a) for a in P["pelvis"]); PB["pelvis"].location = (0, 0, 0)
    PB["root"].location = (0, 0, 0); SA = Y.get("sit_deg", 28) * P["sit"]
    PB["root"].rotation_euler = (math.radians(-SA), 0, 0)
    for side in "LR":
        PB["leg_f%s_u" % side].rotation_euler = (math.radians(P["leg_f"] + SA), 0, 0); PB["leg_f%s_u" % side].scale = (1, 1 + 0.18 * P["sit"], 1)
    PB["chest"].rotation_euler = (math.radians(P["chest"][0]), 0, 0)
    sit_comp = -SA   # Kopf gleicht die Rumpfneigung aus -> bleibt zur Kamera
    PB["neck"].rotation_euler = (math.radians(-0.4 * sit_comp), 0, 0)
    PB["head"].rotation_euler = (math.radians(P["head"][0] - 0.6 * sit_comp), math.radians(P["head_roll"]), math.radians(P["head_yaw"]))
    for side, sg in (("L", 1), ("R", -1)): PB["ear_%s" % side].rotation_euler = (math.radians(P["ear"]), math.radians(sg * 0.3 * P["ear"]), 0)
    for i in range(5): PB["tail_%d" % i].rotation_euler = (0, 0, math.radians(P["tail"] * (0.35 + 0.15 * i)))
    PB["scarf"].rotation_euler = (math.radians(P["scarf"]), 0, 0)
    G["set_expr"](P["expr"])
    if P["mouth"]: G["set_mouth"](PARTS["mouth"], P["mouth"])

def camera(t):
    u = ease(t / (NF / FPS)); tx = 0.60 * (1 - seg_(t, 0.0, 3.0))
    tgt = Vector((0.75 * tx, -0.03, 0.17 + 0.03 * u)); pos = Vector((0.12 - 0.08 * u + 0.55 * tx, -1.40 + 0.50 * u, 0.30 - 0.03 * u))
    if Y.get("cam_side"): pos = Vector((root.location.x + 1.3, -0.05, 0.22)); tgt = Vector((root.location.x, -0.0, 0.15))
    G["look_at"](cam, pos, tgt); foc.location = (root.location.x, -0.08, 0.22)

frames_ = Y.get("test_frames") or list(range(Y.get("f0", 0), Y.get("f1", NF), Y.get("step", 1)))
dt = 1.0 / FPS
# Federn brauchen die Vorgeschichte: von Frame 0 an durchrechnen, nur gewuenschte Frames rendern
want = set(frames_); last = max(frames_)
import time
for f in range(0, last + 1):
    t = f / FPS; P = pose_at(t, dt)
    if f not in want: continue
    apply(P); camera(t); bpy.context.view_layer.update(); update_fur()
    sc.render.filepath = os.path.join(OUTD, "f_%04d.png" % f); t0 = time.time(); bpy.ops.render.render(write_still=True)
    print("ANIM frame", f, "%.1fs" % (time.time() - t0), flush=True)
if Y.get("blend_out"): bpy.ops.wm.save_as_mainfile(filepath=Y["blend_out"], copy=True)
print("ANIM_DONE")
