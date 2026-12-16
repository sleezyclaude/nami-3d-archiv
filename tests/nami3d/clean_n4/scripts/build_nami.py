"""N1: sauber modellierte 3D-Nami (keine projizierten Zeichnungen, keine gemalten Texturen). Aufbau per Skript, Render in Cycles.
Aufruf: blender -b --python build_nami.py -- <out_dir> <mode> [json]
mode: shape | views | expr | turn
Alles im Meter-Massstab, Figur steht auf z=0 und schaut nach -y."""
import bpy, bmesh, sys, os, math, json
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sdf_mesh as S
ARGV0 = None
ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = ARGV[0] if ARGV else os.path.join(HERE, "out"); MODE = ARGV[1] if len(ARGV) > 1 else "shape"
X = json.loads(ARGV[2]) if len(ARGV) > 2 else {}
L = json.load(open(os.path.join(HERE, "nami_layout.json")))
POSE = X.get("pose", "stand"); LP = L["sit"] if POSE == "sit" else L   # posenabhaengige Teile (Beine, Rute)
os.makedirs(OUT, exist_ok=True)

def hexc(h, g=2.2):
    h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255.0) ** g for i in (0, 2, 4))
ORANGE = hexc(X.get("orange", "#f59a45")); ORANGE_D = hexc(X.get("orange_d", "#e57f2e")); CREAM = hexc(X.get("cream", "#fff4e2"))
FUR_R = X.get("fur_rough", 0.68); FUR_SH = X.get("fur_sheen", 0.35); FUR_SP = X.get("fur_spec", 0.22)
BLUSH = hexc("#ff7088"); EARIN = hexc("#f6b9a2"); INK = hexc("#2a1a1e")

def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)

def mesh_from(name, verts, faces):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces]); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def activate(o):
    for x in bpy.context.selected_objects: x.select_set(False)
    bpy.context.view_layer.objects.active = o; o.select_set(True)

def smooth(o):
    for p in o.data.polygons: p.use_smooth = True

def sstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ------------------------------------------------------------------ Materialien
def principled(name, col, rough=0.5, sss=0.0, sheen=0.0, coat=0.0, spec=0.5, emis=None, es=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    if sss: b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (1.0, 0.45, 0.25); b.inputs["Subsurface Scale"].default_value = 0.006
    if sheen: b.inputs["Sheen Weight"].default_value = sheen; b.inputs["Sheen Roughness"].default_value = 0.4
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.05
    b.inputs["Specular IOR Level"].default_value = spec
    if emis: b.inputs["Emission Color"].default_value = (*emis, 1); b.inputs["Emission Strength"].default_value = es
    return m

def attr_material(name, attr="col", rough=None, sss=0.10, sheen=None):
    """Fellmaterial: Farbe aus Punkt-Attribut (saubere Zonen mit weichen Uebergaengen, kein Rauschen), matt mit weichem Sheen."""
    m = principled(name, (1, 1, 1), rough=FUR_R if rough is None else rough, sss=sss, sheen=FUR_SH if sheen is None else sheen, spec=FUR_SP); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = attr; nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
    return m

# ------------------------------------------------------------------ Grundkoerper (aus sdf_mesh.py) + Farbzonen
def base_body():
    d = np.load(os.path.join(HERE, "nami_base_%s.npz" % POSE)); o = mesh_from("nami_body", d["verts"], d["quads"])
    activate(o); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=1e-5)
    bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.quadriflow_remesh(target_faces=X.get("faces", 20000), use_mesh_symmetry=False, use_preserve_sharp=False, use_preserve_boundary=False, smooth_normals=False, seed=0)
    sm = o.modifiers.new("relax", "CORRECTIVE_SMOOTH"); sm.factor = 0.5; sm.iterations = 3
    activate(o); bpy.ops.object.modifier_apply(modifier="relax")
    smooth(o); return o

def surf_point(bvh, origin, direction, off=0.0, inside=False):
    """inside=True: Strahl startet im Koerper -> Normale zeigt in Strahlrichtung (nach aussen)."""
    o_ = Vector(origin) + Vector((1.3e-5, 0, 0.7e-5))   # nie exakt auf der Symmetrienaht (Strahl rutscht sonst zwischen Dreiecken durch)
    hit = bvh.ray_cast(o_, Vector(direction).normalized())
    if hit[0] is None: return None, None
    n = hit[1]
    if (n.dot(Vector(direction)) > 0) == (not inside): n = -n
    return hit[0] + n * off, n

def color_zones(o, bvh):
    """Orange/Creme/Blush/Ohr-innen/Shiba-Punkte als Farbattribut je Ecke (berechnet aus Formen, nicht gemalt)."""
    V = np.array([v.co[:] for v in o.data.vertices]); N_ = np.array([v.normal[:] for v in o.data.vertices])
    x, y, z = V[:, 0], V[:, 1], V[:, 2]; ax = np.abs(x)
    def ell(c, r):
        q = (V - np.array(c)) / np.array(r); return np.sqrt((q ** 2).sum(1))
    fc = X.get("face_ell", [[0, -0.150, 0.176], [0.150, 0.098, 0.064]])
    face = 1 - sstep(ell(*fc), 0.92, 1.04)                            # Gesichtsmaske: Schnauze + Pausbacken
    face *= sstep(-y, 0.045, 0.075)
    chest = 1 - sstep(ell([0, -0.098, 0.118], [0.050, 0.060, 0.062]), 0.85, 1.05)
    belly = 1 - sstep(ell([0, 0.000, 0.040], [0.046, 0.085, 0.045]), 0.85, 1.05)
    legs = sstep(-N_[:, 1], 0.25, 0.55) * (1 - sstep(z, 0.085, 0.105)) * (1 - sstep(np.abs(y - LP["leg_f"]["b"][1]), 0.028, 0.036)) * sstep(ax, 0.02, 0.025)
    paws = 1 - sstep(z, 0.034, 0.044)
    # Rute: innere Haelfte der Spirale creme (von der Seite liest sich der Ringel wie im 2D)
    TS = LP["tail_sp"]; TP = np.array(LP["tail_pts"]); tc_ = np.array(TS["c"]); e1 = np.array(TS["e1"]); e2 = np.array(TS["e2"])
    dd = np.linalg.norm(V[:, None, :] - TP[None, :, :3], axis=2); ii = np.argmin(dd, 1); seg_d = dd[np.arange(len(V)), ii] - TP[ii, 3]
    rel = V - tc_; rho = np.sqrt((rel @ e1) ** 2 + (rel @ e2) ** 2); off = rho - TP[ii, 4]
    on_tail = (1 - sstep(seg_d, 0.002, 0.006)) * sstep(np.linalg.norm(V - np.array(LP["body"]["c"]), axis=1) - 0.0, 0.07, 0.085) if POSE == "stand" else (1 - sstep(seg_d, 0.002, 0.006))
    tail_c = on_tail * (1 - sstep(off, -0.004, 0.006)) * (TP[ii, 3] > 0) * sstep(np.arange(len(V)) * 0 + ii, 6, 10)
    cream = np.clip(np.maximum.reduce([face, chest, belly, legs * 0.95, paws, tail_c]), 0, 1)
    col = np.array(ORANGE)[None] * (1 - cream[:, None]) + np.array(CREAM)[None] * cream[:, None]
    dark = sstep(z, 0.12, 0.20) * sstep(y, -0.02, 0.06) * (1 - cream) * 0.30 + sstep(N_[:, 2], 0.6, 1.0) * (1 - cream) * 0.12
    col = col * (1 - dark[:, None]) + np.array(ORANGE_D)[None] * dark[:, None]
    for sx in (1, -1):   # Shiba-Augenpunkte (Creme) ueber den Augen
        p, n = surf_point(bvh, (sx * 0.040, -0.30, 0.298), (0, 1, 0))
        if p is not None:
            dd = np.linalg.norm((V - np.array(p[:])) * np.array([0.75, 1, 1.25]), axis=1); dot = 1 - sstep(dd, 0.0075, 0.0105)
            col = col * (1 - dot[:, None]) + np.array(CREAM)[None] * dot[:, None]
    for sx in (1, -1):   # Blush: weicher rosa Verlauf
        p, n = surf_point(bvh, (sx * 0.075, -0.30, 0.205), (-sx * 0.25, 1, 0))
        if p is not None:
            dd = np.linalg.norm((V - np.array(p[:])) * np.array([1, 1, 1.4]), axis=1); bl = (1 - sstep(dd, 0.005, 0.021)) * 0.9
            col = col * (1 - bl[:, None]) + np.array(BLUSH)[None] * bl[:, None]
    for k in ("ear_up", "ear_fold"):   # Ohr innen
        inner, w, out = S.ear_sdf(V, L[k], want_cav=True)
        ei = (1 - sstep(inner, -0.002, 0.004)) * (w < 0) * (out < 0.004)
        col = col * (1 - ei[:, None]) + np.array(EARIN)[None] * ei[:, None]
    at = o.data.color_attributes.new("col", "FLOAT_COLOR", "POINT")
    for i, c in enumerate(col): at.data[i].color = (*c, 1)
    # ---- Fell-Karten: Laenge und Dichte je Ecke
    e = L["eye"]; ln = np.ones(len(V)); dn = np.ones(len(V))
    for sx in (1, -1):
        de = np.linalg.norm(V - np.array([sx * e["c"][0], e["c"][1], e["c"][2]]), axis=1)
        ln = np.minimum(ln, 0.18 + 0.82 * sstep(de, e["r"] * 1.15, e["r"] * 1.9)); dn = np.minimum(dn, sstep(de, e["r"] * 1.06, e["r"] * 1.25))
    sn_ = L["snout"]; nz = np.array((0, sn_["c"][1] - sn_["r"][1] * 0.95, sn_["c"][2] + sn_["r"][2] * 0.55)); dno = np.linalg.norm(V - nz, axis=1)
    ln = np.minimum(ln, 0.15 + 0.85 * sstep(dno, 0.018, 0.040)); dn = np.minimum(dn, sstep(dno, 0.012, 0.018))
    muz = 1 - sstep(ell([0, -0.180, 0.198], [0.036, 0.030, 0.028]), 0.9, 1.2); ln = np.minimum(ln, 1 - 0.80 * muz)
    mth = 1 - sstep(ell([0, -0.192, 0.186], [0.026, 0.024, 0.011]), 0.9, 1.25); dn = np.minimum(dn, 1 - mth)   # Mund + Lippen frei
    cheek = sstep(ax, 0.060, 0.085) * (1 - sstep(np.abs(z - 0.185), 0.03, 0.05)) * sstep(-y, 0.04, 0.07)
    ln = np.maximum(ln, 1 + 1.8 * cheek)
    ln = np.maximum(ln, 1 + 1.1 * chest)
    ln = np.maximum(ln, 1 + 2.0 * (1 - sstep(seg_d, 0.002, 0.008)) * (1 - sstep(np.linalg.norm(V - np.array(LP["body"]["c"]), axis=1), 0.05, 0.07) * 0))
    ln *= 1 - 0.5 * paws
    for k in ("ear_up", "ear_fold"):
        inner, w, out = S.ear_sdf(V, L[k], want_cav=True); near = out < 0.006
        ln = np.where(near, np.where((w < 0) & (inner < 0.004), 0.35, 0.55), ln)
    ln = np.clip(ln, 0.0, 3.0)
    PARTS["fur_maps"] = (V.copy(), ln.copy(), dn.copy(), col.copy())
    for nm_, arr in (("fur_len", ln / 3.0), ("fur_dens", dn)):
        vg = o.vertex_groups.new(name=nm_); 
        for val in np.unique(np.round(arr, 2)):
            idx = np.where(np.round(arr, 2) == val)[0].tolist()
            if idx: vg.add(idx, float(val), "REPLACE")

# ------------------------------------------------------------------ Augen
def sphere_mesh(name, r, sz=1.0, seg=48, rings=32):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    for v in bm.verts: v.co.z *= sz
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); smooth(o); return o

def cap_mesh(name, r, half_deg, n_az=64, n_el=24):
    """Kugelkappe um +Z mit Halbwinkel (Lid); Kante = letzter Ring."""
    verts, faces = [], []; h = math.radians(half_deg)
    verts.append((0, 0, r))
    for i in range(1, n_el + 1):
        th = h * i / n_el
        for j in range(n_az):
            ph = 2 * math.pi * j / n_az; verts.append((r * math.sin(th) * math.cos(ph), r * math.sin(th) * math.sin(ph), r * math.cos(th)))
    def vid(i, j): return 0 if i == 0 else 1 + (i - 1) * n_az + (j % n_az)
    for j in range(n_az): faces.append((0, vid(1, j), vid(1, j + 1)))
    for i in range(1, n_el):
        for j in range(n_az): faces.append((vid(i, j), vid(i + 1, j), vid(i + 1, j + 1), vid(i, j + 1)))
    o = mesh_from(name, verts, faces); smooth(o); return o, [vid(n_el, j) for j in range(n_az)]

def eye_material():
    m = bpy.data.materials.new("eye_iris"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.35; b.inputs["Specular IOR Level"].default_value = 0.3
    tc = nt.nodes.new("ShaderNodeTexCoord"); nrm = nt.nodes.new("ShaderNodeVectorMath"); nrm.operation = "NORMALIZE"; nt.links.new(tc.outputs["Object"], nrm.inputs[0])
    sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(nrm.outputs[0], sp.inputs[0])
    neg = nt.nodes.new("ShaderNodeMath"); neg.operation = "MULTIPLY"; neg.inputs[1].default_value = -1; nt.links.new(sp.outputs["Y"], neg.inputs[0])
    ac = nt.nodes.new("ShaderNodeMath"); ac.operation = "ARCCOSINE"; nt.links.new(neg.outputs[0], ac.inputs[0])
    deg = nt.nodes.new("ShaderNodeMath"); deg.operation = "MULTIPLY"; deg.inputs[1].default_value = 180 / math.pi; nt.links.new(ac.outputs[0], deg.inputs[0])
    def mr(a, b_, inp, inv=False):
        n = nt.nodes.new("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"; n.inputs["From Min"].default_value = a; n.inputs["From Max"].default_value = b_
        if inv: n.inputs["To Min"].default_value = 1; n.inputs["To Max"].default_value = 0
        nt.links.new(inp, n.inputs["Value"]); return n.outputs[0]
    IR = X.get("iris_deg", 58); PU = X.get("pupil_deg", 26)
    iris_m = mr(IR - 1.5, IR + 1.0, deg.outputs[0], inv=True); pup_m = mr(PU - 1.5, PU + 1.5, deg.outputs[0], inv=True)
    ring = mr(IR - 9, IR - 1, deg.outputs[0]); zgr = mr(-0.55, 0.65, sp.outputs["Z"])
    def mix(fac, a, b_):
        n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; nt.links.new(fac, n.inputs[0])
        for k, v in ((6, a), (7, b_)):
            if isinstance(v, tuple): n.inputs[k].default_value = (*v, 1)
            else: nt.links.new(v, n.inputs[k])
        return n.outputs[2]
    iris = mix(zgr, hexc("#c47a32"), hexc("#5a2810"))            # Iris: unten bernstein, oben dunkelbraun
    iris = mix(ring, iris, hexc("#2c1408"))                       # dunkler Rand
    c = mix(pup_m, iris, hexc("#120806"))
    c = mix(iris_m, hexc("#fbf6f0"), c)
    nt.links.new(c, b.inputs["Base Color"]); return m

def cornea_material():
    m = bpy.data.materials.new("cornea"); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
    out = nt.nodes["Material Output"]; tr = nt.nodes.new("ShaderNodeBsdfTransparent"); gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.02
    fr = nt.nodes.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.45; mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m

def eye_axes(sx):
    """Augenachse aus dem Lidrand (wo der Augapfel aus dem Kopf tritt), etwas zur Blickrichtung hin gezogen."""
    e = L["eye"]; c = Vector((sx * e["c"][0], e["c"][1], e["c"][2])); ring = L["eye_ring"][0 if sx > 0 else 1]
    f = Vector((0, 0, 0))
    for p in ring: f += (Vector(p[:3]) - c).normalized()
    f = f.normalized(); f = (f + Vector((0, -1, 0)) * X.get("eye_front_bias", 1.0)).normalized()
    fwd = f; up0 = Vector((0, 0, 1)); right = fwd.cross(up0).normalized() * -1   # rechts = +x-artig
    if right.x < 0: right = -right
    up = right.cross(fwd).normalized() * -1
    if up.z < 0: up = -up
    # lokale Achsen: X = right, Y = -fwd (vorn ist -Y), Z = up
    M = Matrix(((right.x, -fwd.x, up.x), (right.y, -fwd.y, up.y), (right.z, -fwd.z, up.z)))
    return c, M

EYES = {}
def tube_mesh(name, pts, rad, closed=False, nr=8, taper=None):
    verts, faces = [], []; n = len(pts)
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        a = t.orthogonal().normalized(); b = t.cross(a).normalized(); rr = rad * (taper[i] if taper else 1.0)
        for k in range(nr):
            ph = 2 * math.pi * k / nr; verts.append(p + (a * math.cos(ph) + b * math.sin(ph)) * rr)
    for i in range(n - 1):
        for k in range(nr): faces.append((i * nr + k, i * nr + (k + 1) % nr, (i + 1) * nr + (k + 1) % nr, (i + 1) * nr + k))
    o = mesh_from(name, verts, faces); smooth(o); return o

def lash_mesh(name, length, curl):
    pts = [Vector((curl * length * (i / 6) ** 2, 0, length * i / 6)) for i in range(7)]
    return tube_mesh(name, pts, 0.0010, taper=[1 - 0.85 * i / 6 for i in range(7)], nr=6)

LID_H = {"up": 100, "lo": 70}
def build_eye(sx, mats):
    e = L["eye"]; r = e["r"]; sz = e["sz"]; c, M = eye_axes(sx); tag = "L" if sx > 0 else "R"
    root = bpy.data.objects.new("eye_%s" % tag, None); bpy.context.scene.collection.objects.link(root)
    root.matrix_world = Matrix.Translation(c) @ M.to_4x4()
    look = bpy.data.objects.new("eye_look_%s" % tag, None); bpy.context.scene.collection.objects.link(look); look.parent = root
    ball = sphere_mesh("eye_ball_%s" % tag, r, sz); ball.data.materials.append(mats["iris"]); ball.parent = look
    cor = sphere_mesh("eye_cornea_%s" % tag, r * 1.012, sz); cor.data.materials.append(mats["cornea"]); cor.parent = look
    for k, (el, az, rad) in enumerate(((22, 22, 0.0070), (-24, -22, 0.0034))):   # Glanzpunkte: Geometrie mit Emission
        h = sphere_mesh("eye_hl%d_%s" % (k, tag), 1.0, 1.0, seg=24, rings=12); h.data.materials.append(mats["hl"]); h.parent = look
        a = math.radians(az); b_ = math.radians(el)
        d = Vector((math.sin(a) * math.cos(b_), -math.cos(a) * math.cos(b_), math.sin(b_) * sz)).normalized()
        h.location = d * r * 1.014; h.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); h.scale = (rad, rad * 0.85, 0.0004)
    lids = {}
    for which in ("up", "lo"):
        R_ = r * (1.036 if which == "up" else 1.044)
        lid, edge = cap_mesh("eye_lid%s_%s" % (which, tag), R_, LID_H[which])
        if which == "lo":
            for v in lid.data.vertices: v.co.z *= -1
            lid.data.flip_normals()
        for v in lid.data.vertices: v.co.z *= sz
        sol = lid.modifiers.new("thick", "SOLIDIFY"); sol.thickness = 0.0012; sol.offset = 1
        lid.data.materials.append(mats["lid_up"] if which == "up" else mats["lid_lo"])
        piv = bpy.data.objects.new("eye_lidpiv%s_%s" % (which, tag), None); bpy.context.scene.collection.objects.link(piv); piv.parent = root; lid.parent = piv
        pts = [lid.data.vertices[i].co.copy() for i in edge]
        pts = [p_ * (1 + 0.0012 / R_) for p_ in pts]   # Linie sitzt auf der Lid-Aussenseite
        ln = tube_mesh("eye_line%s_%s" % (which, tag), pts + [pts[0]], 0.0012 if which == "up" else 0.0006); ln.data.materials.append(mats["ink"]); ln.parent = piv
        if which == "lo":   # Lachaugen-Linie (^^): Bogen auf dem geschlossenen Oberlid, dick, zu den Enden duenner
            Rh = r * 1.036 + 0.0040; fr = []
            for i in range(25):
                u = -1 + 2 * i / 24; az = math.radians(60 * u); el = math.radians(-16 + 24 * (1 - u * u) ** 0.8)
                fr.append(Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el) * sz)) * Rh)
            hl_ = tube_mesh("eye_hihi_%s" % tag, fr, 0.0026, taper=[0.3 + 0.7 * math.sin(math.pi * i / 24) for i in range(25)]); hl_.data.materials.append(mats["ink"]); hl_.parent = root; hl_.hide_render = True
        lids[which] = (piv, lid, ln, edge)
        if which == "up":   # Wimpern: drei kleine geschwungene Straehnen am aeusseren Lidende
            H = math.radians(LID_H["up"])
            for k, (azd, ln_) in enumerate(((60, 0.0070), (74, 0.0088), (88, 0.0072))):
                # Kante liegt bei Polarwinkel H; Azimut 90 = vorn (-Y)
                ph = math.radians(-90 + (azd - 90) * 0 + 0)
                ang = math.radians(90 - azd)   # 0 = vorn-Mitte, +/- zur Seite
                side = 1 if sx > 0 else -1
                p = Vector((math.sin(H) * math.sin(ang) * side, -math.sin(H) * math.cos(ang), math.cos(H) * sz)) * R_
                lash = lash_mesh("eye_lash%d_%s" % (k, tag), ln_, 0.35 * side); lash.data.materials.append(mats["ink"]); lash.parent = piv
                outv = Vector((p.x, p.y, p.z)).normalized(); dirv = (outv * 0.55 + Vector((side * 0.55, 0, 0.6))).normalized()
                lash.location = p; lash.rotation_euler = dirv.to_track_quat("Z", "Y").to_euler()
    EYES[tag] = dict(root=root, look=look, lids=lids, sx=sx, r=r, sz=sz)

def set_lid(tag, which, edge_elev, tilt=0.0):
    """Lidkante auf der vorderen Mittellinie bei edge_elev Grad ueber (+) / unter (-) der Augenachse.
    Oberlid: Kappe um +Z (Halbwinkel H); Kippen um X um a bringt die Vorderkante auf 90-H+a."""
    piv = EYES[tag]["lids"][which][0]; H = LID_H[which]
    if which == "up": a = edge_elev - (90 - H)
    else: a = edge_elev + (90 - H)
    piv.rotation_euler = (math.radians(-a), math.radians(tilt), 0)

def eye_look(tag, yaw=0, pitch=0):
    EYES[tag]["look"].rotation_euler = (math.radians(pitch), 0, math.radians(yaw))

# ------------------------------------------------------------------ Nase, Mund
def build_nose(bvh, mats):
    p, n = surf_point(bvh, (0, -0.4, L["snout"]["c"][2] + L["snout"]["r"][2] * 0.55), (0, 1, 0))
    o = sphere_mesh("nose", 1.0, 1.0, seg=40, rings=24)
    for v in o.data.vertices:   # weiches Dreieck: oben breit, unten schmal
        x, y, z = v.co; w = 1.0 + 0.28 * z; v.co = Vector((x * 0.0175 * w, y * 0.0105, z * 0.0118))
    o.location = p + n * 0.001 - Vector((0, 0, 0.001)); o.rotation_euler = (math.radians(-12), 0, 0)
    o.data.materials.append(mats["nose"]); return o, p

MOUTH_SHAPES = {   # (Breite, Hoehe offen, Laecheln (Mundwinkel hoch), Rundheit, -)
    "zu": (0.046, 0.0, 0.007, 0.0, 0.0), "laecheln": (0.052, 0.0, 0.011, 0.0, 0.0),   # N4: breit -> Mundwinkel weit hinten an der Schnauzenseite
    "offen": (0.032, 0.011, 0.004, 0.55, 0.45), "freude": (0.038, 0.010, 0.008, 0.25, 0.5),
    "o": (0.016, 0.010, 0.0, 1.0, 0.25), "grinsen": (0.044, 0.0, 0.008, 0.0, 0.0),
}
def mouth_outline(sh, nseg=40, asym=0.0):
    W, Hh, sm, rnd, tg = sh; pts = []
    for i in range(nseg):
        t = i / nseg * 2 * math.pi; u = math.cos(t)
        if math.sin(t) >= 0:
            v = 0.0006 * math.cos(3 * math.pi * u) + sm * u * u + 0.002 * (1 - abs(u)) * (1 if Hh > 0 else 0) + asym * u * 0.006
        else:
            v = sm * u * u - Hh * (math.sin(-t) ** (0.6 + 0.6 * (1 - rnd))) + asym * u * 0.006
        pts.append((W * 0.5 * u, v))
    return pts

def build_mouth(bvh, nose_p, mats, body):
    """Mund als echte Oeffnung: ein Schneidekoerper (Shape Keys je Mundform) schneidet per Boolean eine Tasche in die Schnauze.
    Die Taschenwaende bekommen das Mundraum-Material, dazu Zunge, weiche dunkle Lippenkante, Philtrum und Laechel-Linie."""
    NS = 48; c0 = nose_p + Vector((0, 0, -X.get("mouth_drop", 0.019))); DEPTH = X.get("mouth_depth", 0.010)
    def proj(u, v, off):
        p, n = surf_point(bvh, (c0.x + u, -0.4, c0.z + v), (0, 1, 0)); return p + n * off if p is not None else Vector((c0.x + u, c0.y, c0.z + v))
    def cutter(sh, asym=0.0, scale=1.0):
        ol = mouth_outline(sh, NS, asym); cv = sum(q[1] for q in ol) / NS
        ol = [(u * scale, cv + (v - cv) * scale) for (u, v) in ol]
        return [proj(u, v, 0.012) for (u, v) in ol] + [proj(u, v, -DEPTH * (0.6 + 0.4 * (1 - (2 * u / max(sh[0], 1e-3)) ** 2))) for (u, v) in ol]
    def ring(sh, asym=0.0):
        ol = mouth_outline(sh, NS, asym); return [proj(u, v, 0.0003) for (u, v) in ol]
    def lip(sh, asym=0.0):
        W, Hh, sm, rnd, tg = sh; pts = []
        for i in range(25):
            u = -1 + 2 * i / 24
            v = sm * u * u + asym * u * 0.006 + (0.002 * (1 - abs(u)) if Hh > 0 else (-0.0034 * math.sin(math.pi * min(abs(u) / 0.55, 1)) * (abs(u) < 0.55) + 0.0012 * (1 - abs(u))))
            pts.append(proj(W * 0.5 * u, v, 0.0009))
        return pts
    sh0 = MOUTH_SHAPES["offen"]; v0 = cutter(sh0)
    faces = [tuple(range(NS)), tuple(range(2 * NS - 1, NS - 1, -1))] + [(j, (j + 1) % NS, NS + (j + 1) % NS, NS + j) for j in range(NS)]
    cut = mesh_from("mouth_cutter", v0, faces); cut.data.materials.append(mats["mouth"]); cut.hide_render = True; cut.display_type = "WIRE"
    bo = body.modifiers.new("mouth", "BOOLEAN"); bo.operation = "DIFFERENCE"; bo.object = cut; bo.solver = "EXACT"
    try: bo.material_mode = "TRANSFER"
    except Exception as e: print("material_mode?", e)
    if mats["mouth"].name not in [m.name for m in body.data.materials]: body.data.materials.append(mats["mouth"])
    rg = tube_mesh("mouth_ring", ring(sh0) + [ring(sh0)[0]], 0.0007); rg.data.materials.append(mats["lipedge"])
    taper = [0.35 + 0.65 * math.sin(math.pi * i / 24) for i in range(25)]
    lipo = tube_mesh("mouth_lip", lip(MOUTH_SHAPES["zu"]), 0.00085, taper=taper); lipo.data.materials.append(mats["ink"])
    ph = tube_mesh("mouth_philtrum", [proj(0, v, 0.0009) for v in np.linspace(0.0125, 0.0005, 6)], 0.0008); ph.data.materials.append(mats["ink"])
    sl = [proj(0.036 * u, -0.026 + 0.016 * u ** 2, 0.0006) for u in np.linspace(-1, 1, 25)]   # Laechel-Linie unter dem Mund (wie 2D)
    sml = tube_mesh("mouth_smile", sl, 0.00055, taper=[0.2 + 0.8 * math.sin(math.pi * i / 24) for i in range(25)]); sml.data.materials.append(mats["smile"])
    tg = sphere_mesh("mouth_tongue", 1.0, 1.0, seg=32, rings=16); tg.data.materials.append(mats["tongue"])
    for ob in (cut, rg, lipo): ob.shape_key_add(name="Basis")
    TONGUE = {}
    for nm, sh in MOUTH_SHAPES.items():
        for asym, suf in (((0.0, ""), (0.9, "_schief")) if nm == "grinsen" else ((0.0, ""),)):
            k = nm + suf; open_ = sh[1] > 0
            vc = cutter(sh, asym) if open_ else cutter(MOUTH_SHAPES["offen"], 0, 0.02)
            kb = cut.shape_key_add(name=k, from_mix=False)
            for i, q in enumerate(vc): kb.data[i].co = q
            rr = ring(sh, asym) if open_ else ring(MOUTH_SHAPES["offen"])
            tmp = tube_mesh("_tmp", rr + [rr[0]], 0.0007); kb = rg.shape_key_add(name=k, from_mix=False)
            for i, v in enumerate(tmp.data.vertices): kb.data[i].co = v.co
            bpy.data.objects.remove(tmp, do_unlink=True)
            tmp = tube_mesh("_tmp", lip(sh, asym), 0.00085, taper=taper); kb = lipo.shape_key_add(name=k, from_mix=False)
            for i, v in enumerate(tmp.data.vertices): kb.data[i].co = v.co
            bpy.data.objects.remove(tmp, do_unlink=True)
            if open_:
                ol = mouth_outline(sh, NS, asym); vb = min(q[1] for q in ol)
                TONGUE[k] = (proj(0, vb + sh[1] * 0.28, -DEPTH * 0.45), (sh[0] * 0.30, 0.0075, sh[1] * 0.28))
    PARTS["tongue_pose"] = TONGUE
    sml.hide_render = True   # N4: keine Menschen-Laechelfalte unterm Mund (las sich als Kinn)
    # Zaehne: zwei kleine Fangspitzen oben, feine Schneidezahnreihe oben/unten (nur bei offenem Mund), alles weich-weiss
    tm = PARTS["mats"].get("tooth") or principled("tooth", hexc("#fffaf0"), rough=0.35, sss=0.1, spec=0.4); PARTS["mats"]["tooth"] = tm
    TEETH = {}
    def fang(name, base, tip, r):
        o = tube_mesh(name, [base, base.lerp(tip, 0.6), tip], r, nr=10, taper=[1.0, 0.7, 0.08]); o.data.materials.append(tm); o.hide_render = True; return o
    for nm, sh in MOUTH_SHAPES.items():
        for asym, suf in (((0.0, ""), (0.9, "_schief")) if nm == "grinsen" else ((0.0, ""),)):
            k = nm + suf; W_, Hh, sm, rnd, tg_ = sh; objs = []
            for sgn in (-1, 1):
                u = sgn * W_ * 0.5 * (0.42 if Hh > 0 else 0.30); un = u / (W_ * 0.5)
                if Hh > 0: vt = sm * un * un + 0.002 * (1 - abs(un)) + asym * un * 0.006; base = proj(u, vt + 0.0012, -0.0012); tip = proj(u * 0.97, vt - 0.0042, -0.0010)
                else:
                    vt = sm * un * un + asym * un * 0.006 - 0.0034 * math.sin(math.pi * min(abs(un) / 0.55, 1)) + 0.0012 * (1 - abs(un))
                    base = proj(u, vt + 0.0012, -0.0004); tip = proj(u * 0.97, vt - 0.0020, 0.0003)   # beim Laecheln knapp sichtbar
                objs.append(fang("mouth_fang_%s_%d" % (k, sgn), base, tip, 0.0012 if Hh > 0 else 0.0009))
            if Hh > 0:
                ol = mouth_outline(sh, NS, asym); vt0 = max(q[1] for q in ol if abs(q[0]) < 1e-9 or True); vb0 = min(q[1] for q in ol)
                up = [proj(W_ * 0.5 * u, sm * u * u + 0.002 * (1 - abs(u)) - 0.0008 + asym * u * 0.006, -0.0016) for u in np.linspace(-0.36, 0.36, 9)]
                lo = [proj(W_ * 0.5 * u, vb0 * (1 - 0.35 * u * u) + 0.0010, -0.0018) for u in np.linspace(-0.34, 0.34, 9)]
                for nm2, pts in (("up", up), ("lo", lo)):
                    o = tube_mesh("mouth_incisor_%s_%s" % (nm2, k), pts, 0.0011, nr=10); o.data.materials.append(tm); o.hide_render = True; objs.append(o)
            TEETH[k] = objs
    PARTS["teeth"] = TEETH
    return dict(cut=cut, ring=rg, lip=lipo, ph=ph, smile=sml, tongue=tg, bool=bo)

def set_mouth(M, name):
    for ob in (M["cut"], M["ring"], M["lip"]):
        for kb in ob.data.shape_keys.key_blocks[1:]: kb.value = 1.0 if kb.name == name else 0.0
    open_ = MOUTH_SHAPES[name.replace("_schief", "")][1] > 0
    M["bool"].show_render = open_; M["bool"].show_viewport = open_; M["ring"].hide_render = not open_
    M["lip"].hide_render = open_; M["tongue"].hide_render = not open_
    for k, objs in PARTS.get("teeth", {}).items():
        for o in objs: o.hide_render = k != name
    if open_:
        loc, sc = PARTS["tongue_pose"][name]; M["tongue"].location = loc; M["tongue"].scale = sc

def mouth_material():
    return principled("mouth_m", hexc("#5c1622"), rough=0.55, spec=0.3)

# ------------------------------------------------------------------ Blume, Halstuch
def build_flower(bvh, mats):
    fp = X.get("flower_pos", [-0.070, 0.300]); FS = X.get("flower_scale", 1.9); p, n = surf_point(bvh, (fp[0], -0.4, fp[1]), (0.10, 1, 0))
    root = bpy.data.objects.new("flower", None); bpy.context.scene.collection.objects.link(root)
    for k in range(5):
        pe = sphere_mesh("flower_petal%d" % k, 1.0, 1.0, seg=32, rings=16)
        for v in pe.data.vertices:
            x, y, z = v.co; t = (y + 1) / 2
            v.co = Vector((x * 0.0108 * (0.7 + 0.4 * math.sin(math.pi * min(t * 1.05, 1))), t * 0.0235, z * 0.0034 * (1.2 - 0.5 * t) + 0.0050 * t * t)) * FS
        pe.data.materials.append(mats["petal"]); pe.parent = root; pe.rotation_euler = (0, 0, math.radians(72 * k))
    c = sphere_mesh("flower_center", 1.0, 1.0, seg=32, rings=16)
    for v in c.data.vertices: v.co = Vector((v.co.x * 0.0066, v.co.y * 0.0066, v.co.z * 0.0042 + 0.0036)) * FS
    c.data.materials.append(mats["center"]); c.parent = root
    root.location = p + n * 0.004; q = n.to_track_quat("Z", "Y"); root.rotation_euler = (q @ Quaternion((0, 0, 1), math.radians(18))).to_euler()
    return root

def build_scarf(bvh, mats):
    """Halstuch: Band um den Hals + Dreieckszipfel ueber der Brust, mit weichen Stofffalten."""
    sc_ = X.get("scarf", [-0.040, 0.160, 24]); C = Vector((0, sc_[0], sc_[1])); ta = math.radians(sc_[2])
    nrm = Vector((0, -math.sin(ta), math.cos(ta)))          # Bandebene: vorn tief, hinten hoch
    e1 = Vector((1, 0, 0)); e2 = nrm.cross(e1).normalized()  # e2 zeigt nach vorn-unten
    if e2.y > 0: e2 = -e2
    NA = 72; rows = []; cy = C.y
    for dz in (-0.007, -0.0023, 0.0023, 0.007):
        hits = []
        for j in range(NA):
            ph = 2 * math.pi * j / NA; dirv = (e1 * math.sin(ph) + e2 * math.cos(ph)).normalized()
            p, n = surf_point(bvh, C + nrm * dz, dirv, inside=True); hits.append((dirv, (p - (C + nrm * dz)).length, n))
        rad = np.array([h[1] for h in hits]); rs = rad.copy()
        for _ in range(6): rs = np.minimum(rs, 0.25 * np.roll(rs, 1) + 0.5 * rs + 0.25 * np.roll(rs, -1))   # glatter Verlauf, nie ueber der Haut
        rs = 0.25 * np.roll(rs, 1) + 0.5 * rs + 0.25 * np.roll(rs, -1)
        row = [C + nrm * dz + hits[j][0] * (rs[j] + 0.0030 + 0.0014 * (1 - abs(dz) / 0.007) + X.get("band_wr", 0.0011) * max(0.0, math.sin(2 * math.pi * j / NA * 9 + 1.7 * dz / 0.007)) * (1 - abs(dz) / 0.007)) for j in range(NA)]
        rows.append(row)
    front_z = min(rows[0][0].z, rows[0][1].z, rows[0][-1].z); front_y = rows[0][0].y
    verts = [v for r in rows for v in r]; faces = []
    for i in range(3):
        for j in range(NA): faces.append((i * NA + j, (i + 1) * NA + j, (i + 1) * NA + (j + 1) % NA, i * NA + (j + 1) % NA))
    band = mesh_from("scarf_band", verts, faces); smooth(band)
    s1 = band.modifiers.new("thick", "SOLIDIFY"); s1.thickness = 0.0025; s1.offset = -1; s2 = band.modifiers.new("sub", "SUBSURF"); s2.levels = 1; s2.render_levels = 2
    band.data.materials.append(mats["scarf"])
    NU, NV = 17, 14; fv = []; top_z = front_z + 0.006
    for i in range(NV + 1):
        t = i / NV
        for j in range(NU):
            s = -1 + 2 * j / (NU - 1); hw = 0.052 * (1 - t) + 0.011 * t
            x = s * hw; z = top_z - 0.052 * t * (1 - 0.42 * (s * s) * t ** 3)   # runde Spitze
            p, n = surf_point(bvh, (x, cy, z), (0, -1, 0), inside=True)
            fold = 0.0016 * math.sin(3 * math.pi * s + 0.6) * (4 * t * (1 - t)) + 0.0012 * math.cos(2 * math.pi * s) * t
            # N4: echte Stofffalten - vom Knoten (oben Mitte) zur Spitze auslaufend, unregelmaessig
            fold += X.get("fold_amp", 0.0032) * (math.sin(5.2 * s + 1.3 + 2.0 * t) * (1 - t) ** 0.7 * (0.3 + 0.7 * t ** 0.5) + 0.45 * math.sin(9.1 * s - 0.7) * t * (1 - t))
            q = p + n * (0.0055 + 0.004 * t + fold) if p is not None else Vector((x, front_y, z))
            fv.append(q)
    ff = []
    for i in range(NV):
        for j in range(NU - 1): ff.append((i * NU + j, (i + 1) * NU + j, (i + 1) * NU + j + 1, i * NU + j + 1))
    flap = mesh_from("scarf_flap", fv, ff); smooth(flap)
    s1 = flap.modifiers.new("thick", "SOLIDIFY"); s1.thickness = 0.0025; s1.offset = -1; s2 = flap.modifiers.new("sub", "SUBSURF"); s2.levels = 2; s2.render_levels = 2
    flap.data.materials.append(mats["scarf"])
    # Saum: weiche Wulst entlang der beiden freien Kanten des Zipfels und oben/unten am Band
    hem = []
    for j in (0, NU - 1):
        hem.append([fv[i * NU + j] for i in range(NV + 1)])
    tip = [fv[NV * NU + j] for j in range(NU)]
    hpts = hem[0] + tip[1:-1] + hem[1][::-1]
    hm = tube_mesh("scarf_hem", hpts, 0.0014, nr=10); hm.data.materials.append(mats["scarf"]); hm.parent = flap
    for i in (0, 3):
        hb = tube_mesh("scarf_bandhem%d" % i, rows[i] + [rows[i][0]], 0.0011, nr=8); hb.data.materials.append(mats["scarf"]); hb.parent = band
    return band, flap

# ------------------------------------------------------------------ Studio
def studio():
    sc = bpy.context.scene; sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    try:
        prefs.compute_device_type = "OPTIX"; prefs.get_devices()
        for dv in prefs.devices: dv.use = True
        sc.cycles.device = "GPU"
    except Exception as e: print("GPU?", e)
    sc.cycles.samples = X.get("samples", 128); sc.cycles.use_denoising = True
    sc.render.hair_type = "STRIP" if X.get("strip", 0) else "STRAND"
    try: sc.cycles_curves.shape = "THICK"
    except Exception: pass
    try: sc.cycles.denoiser = "OPTIX"
    except Exception: pass
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = X.get("pct", 50)
    sc.view_settings.view_transform = X.get("vt", "Standard")
    try: sc.view_settings.look = X.get("look", "None")
    except Exception as e: print("look?", e)
    sc.view_settings.exposure = X.get("exp", -1.0)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.78, 0.85, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.25
    bm = bmesh.new()
    prof = [(0, -2.0, 0)] + [(0, 0.9 + 0.6 * math.sin(i / 23 * math.pi / 2), 0.6 - 0.6 * math.cos(i / 23 * math.pi / 2)) for i in range(24)] + [(0, 1.5, 2.5)]
    rows = []
    for x in (-3.0, 3.0): rows.append([bm.verts.new((x, y, z)) for _, y, z in prof])
    for i in range(len(prof) - 1): bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
    me = bpy.data.meshes.new("cyc"); bm.to_mesh(me); cyc = bpy.data.objects.new("cyc", me); sc.collection.objects.link(cyc); smooth(cyc)
    m = bpy.data.materials.new("cyc_m"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 1.2; nt.links.new(sp.outputs["Z"], mr.inputs["Value"])
    cr = nt.nodes.new("ShaderNodeMix"); cr.data_type = "RGBA"; nt.links.new(mr.outputs[0], cr.inputs[0])
    cr.inputs[6].default_value = (*hexc(X.get("bg_lo", "#b9ab9e")), 1); cr.inputs[7].default_value = (*hexc(X.get("bg_hi", "#6f7b92")), 1)
    nt.links.new(cr.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.9; cyc.data.materials.append(m)
    def area(name, loc, tgt, en, size, col):
        d = bpy.data.lights.new(name, "AREA"); d.energy = en; d.size = size; d.color = col
        o = bpy.data.objects.new(name, d); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); return o
    tgt = (0, 0, 0.2)
    if X.get("light", "film") == "film":   # filmisches 3-Punkt-Licht: warmes Key ~45 Grad, kuehles Fill 1:3, kraeftiges Rim von hinten
        area("key", (-0.85, -0.85, 1.0), tgt, X.get("key", 55), 0.8, (1.0, 0.88, 0.74))
        area("fill", (1.1, -0.9, 0.35), tgt, X.get("fill", 14), 2.0, (0.78, 0.86, 1.0))
        area("rim_r", (0.75, 0.75, 0.6), (0, -0.02, 0.22), X.get("rim", 90), 0.35, (1.0, 0.92, 0.80))
        area("rim_l", (-0.75, 0.8, 0.55), (0, -0.02, 0.22), X.get("rim", 90) * 0.8, 0.35, (0.92, 0.95, 1.0))
        area("top", (0, 0.2, 1.4), tgt, X.get("top", 8), 1.2, (1, 0.97, 0.93))
        cam = None
        cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
        cd.lens = X.get("lens", 85); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 24
        return cam
    area("key", (-0.9, -1.2, 1.2), tgt, X.get("key", 70), 1.4, (1.0, 0.95, 0.88))
    area("fill", (1.2, -0.9, 0.45), tgt, X.get("fill", 22), 1.6, (0.85, 0.9, 1.0))
    area("rim_r", (0.7, 0.8, 0.75), (0, 0, 0.24), X.get("rim", 40), 0.5, (1.0, 0.96, 0.9))
    area("rim_l", (-0.8, 0.7, 0.6), (0, 0, 0.22), X.get("rim", 40) * 0.7, 0.5, (0.9, 0.94, 1.0))
    area("top", (0, -0.2, 1.6), tgt, 18, 2.0, (1, 1, 1))
    cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    cd.lens = X.get("lens", 85); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 24
    return cam

def look_at(cam, pos, tgt):
    cam.location = pos; cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()

ROOT = [None]
def orbit(cam, deg, dist=2.0, h=0.30, tgt=(0, -0.01, 0.20)):
    """Kamera fest vorn, die Figur dreht sich (Drehteller) - Hohlkehle bleibt hinter ihr."""
    look_at(cam, (tgt[0], tgt[1] - dist, h), tgt)
    if ROOT[0] is not None: ROOT[0].rotation_euler = (0, 0, math.radians(-deg))

def render(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)

# ------------------------------------------------------------------ Ausdruecke
EXPR = {   # Ober-/Unterlid-Kante (Grad ueber/unter Augenachse), Blick (yaw, pitch), Mund
    "neutral":  dict(up=46, lo=-60, look=(0, 0), mouth="laecheln"),
    "freudig":  dict(up=48, lo=-40, look=(0, 0), mouth="freude"),
    "redend":   dict(up=48, lo=-58, look=(0, 0), mouth="offen"),
    "hihi":     dict(up=-66, lo=-52, look=(0, 0), mouth="freude", hihi=True),
    "sneaky":   dict(up=10, lo=-38, look=(-26, -2), mouth="grinsen_schief"),
    "wow":      dict(up=64, lo=-64, look=(0, 3), mouth="o"),
    "zu":       dict(up=-66, lo=-52, look=(0, 0), mouth="laecheln"),   # Blinzeln
}
FLAT = dict(hihi=X.get("flat_hihi", 0.42), zu=X.get("flat_hihi", 0.42), sneaky=X.get("flat_sneaky", 0.72))   # N4: Augapfel beim Schliessen flach in die Hoehle
def set_expr(nm):
    E = EXPR[nm]
    for tag in ("L", "R"):
        bpy.data.objects["eye_%s" % tag].scale = (1, FLAT.get(nm, 1.0), 1)
        set_lid(tag, "up", E["up"]); set_lid(tag, "lo", E["lo"]); eye_look(tag, *E["look"])
        bpy.data.objects["eye_hihi_%s" % tag].hide_render = not E.get("hihi")   # Lachaugen: dicke Bogenlinie
        EYES[tag]["lids"]["up"][2].hide_render = bool(E.get("hihi"))
        for ch in EYES[tag]["lids"]["up"][0].children:
            if ch.name.startswith("eye_lash"): ch.hide_render = bool(E.get("hihi"))
        for k in (0, 1): bpy.data.objects["eye_hl%d_%s" % (k, tag)].hide_render = bool(E.get("hihi"))
    set_mouth(PARTS["mouth"], E["mouth"])

def outline_material():
    """Inverted Hull: aufgeblasene Kopie; nur ihre Rueckseiten (hinter der Figur) sind sichtbar -> duenne Kontur."""
    m = bpy.data.materials.new("outline"); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"]); out = nt.nodes["Material Output"]
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*INK, 1); em.inputs[1].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); g = nt.nodes.new("ShaderNodeNewGeometry"); mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(g.outputs["Backfacing"], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m

def outline_variant(objs, on):
    if not on: return
    for o in objs:
        h = o.copy(); h.data = o.data; h.name = o.name + "_outline"; bpy.context.scene.collection.objects.link(h)
        h.parent = o.parent; h.matrix_world = o.matrix_world.copy()
        for md in list(h.modifiers):
            if md.type == "SOLIDIFY": h.modifiers.remove(md)
        d = h.modifiers.new("inflate", "DISPLACE"); d.strength = X.get("ol", 0.0016); d.mid_level = 0.0; d.direction = "NORMAL"
        for sl in h.material_slots: sl.link = "OBJECT"; sl.material = PARTS["mats"]["ol"]
        h.visible_shadow = False; h.visible_diffuse = False; h.visible_glossy = False; h.visible_transmission = False; h.visible_volume_scatter = False

def fur_material():
    m = bpy.data.materials.new("fur_hair"); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"]); out = nt.nodes["Material Output"]
    if X.get("hair_bsdf", "principled") == "principled":   # stilisiert: weich-diffuses Haar, hell und warm statt physikalisch dunkel
        h = nt.nodes.new("ShaderNodeBsdfPrincipled"); h.inputs["Roughness"].default_value = 0.7; h.inputs["Specular IOR Level"].default_value = 0.15
        h.inputs["Sheen Weight"].default_value = 0.4; h.inputs["Subsurface Weight"].default_value = 0.0
    else:
        h = nt.nodes.new("ShaderNodeBsdfHairPrincipled"); h.parametrization = "COLOR"
    a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "col"
    hi = nt.nodes.new("ShaderNodeHairInfo"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.88; mr.inputs["To Max"].default_value = 1.12
    nt.links.new(hi.outputs["Intercept"], mr.inputs["Value"])   # Spitzen etwas heller, Wurzel dunkler -> Tiefe im Fell
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1.0
    nt.links.new(a.outputs["Color"], mul.inputs[6]); cm = nt.nodes.new("ShaderNodeCombineColor"); nt.links.new(mr.outputs[0], cm.inputs[0]); nt.links.new(mr.outputs[0], cm.inputs[1]); nt.links.new(mr.outputs[0], cm.inputs[2])
    nt.links.new(cm.outputs[0], mul.inputs[7]); nt.links.new(mul.outputs[2], h.inputs["Base Color" if "Base Color" in h.inputs else "Color"])
    if "Radial Roughness" in h.inputs: h.inputs["Roughness"].default_value = X.get("hair_rough", 0.45); h.inputs["Radial Roughness"].default_value = 0.6
    nt.links.new(h.outputs[0], out.inputs["Surface"]); return m

def add_fur(body):
    """Kurzes, weiches, geklumptes Cartoon-Fell (Partikelhaar) mit Laengen-/Dichtekarte; Farbe aus der Hautzone."""
    activate(body); n0 = len(body.modifiers)
    ps_mod = body.modifiers.new("fur", "PARTICLE_SYSTEM"); ps = ps_mod.particle_system; st = ps.settings
    st.type = "HAIR"; st.count = X.get("fur_count", 40000); st.hair_length = X.get("fur_len", 0.0065); st.use_advanced_hair = True
    st.emit_from = "FACE"; st.use_even_distribution = True; st.distribution = "JIT"
    st.normal_factor = 1.0; st.object_align_factor = tuple(X.get("fur_comb", (0.0, 0.010, -0.006)))   # leicht nach hinten/unten gekaemmt
    st.child_type = "INTERPOLATED"; st.child_percent = 6; st.rendered_child_count = X.get("fur_children", 12)
    st.clump_factor = X.get("fur_clump", 0.55); st.clump_shape = -0.2; st.child_length = 1.0
    st.roughness_1 = 0.0012; st.roughness_endpoint = 0.0008; st.roughness_2 = 0.0004
    st.kink = "CURL"; st.kink_amplitude = 0.0006; st.kink_frequency = 2.0
    st.root_radius = 1.0; st.tip_radius = 0.0; st.radius_scale = X.get("fur_radius", 0.00028); st.shape = 0.2; st.display_step = 3; st.render_step = 4
    ps.vertex_group_density = "fur_dens"; ps.vertex_group_length = "fur_len"
    st.hair_length = X.get("fur_len", 0.0065) * 2.4
    body.data.materials.append(PARTS["mats"]["hair"]); st.material = len(body.data.materials)
    # Fell vor Subdivision/Boolean auswerten
    while body.modifiers.find("fur") > 0: bpy.ops.object.modifier_move_up(modifier="fur")
    return ps

def add_fur_curves(body):
    """Stilisiertes Fell als Haarkurven (Curves-Objekt): Wurzeln flaechengewichtet auf der Haut verteilt,
    Farbe/Laenge/Dichte je Haar aus den Hautzonen, gekaemmt nach hinten-unten, in Bueschel geklumpt, leicht gelockt."""
    from mathutils.kdtree import KDTree
    rng = np.random.default_rng(7)
    V0, LN, DN, COL = PARTS["fur_maps"]
    for md in body.modifiers: md.show_viewport = md.type == "SUBSURF"
    ss = body.modifiers["subd"]; lv = ss.levels; ss.levels = 2
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh(); me.calc_loop_triangles()
    P = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", P); P = P.reshape(-1, 3)
    Nn = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("normal", Nn); Nn = Nn.reshape(-1, 3)
    T = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get("vertices", T); T = T.reshape(-1, 3)
    ev.to_mesh_clear(); ss.levels = lv
    for md in body.modifiers: md.show_viewport = True
    kd = KDTree(len(V0))
    for i, v in enumerate(V0): kd.insert(v, i)
    kd.balance(); near = np.array([kd.find(p)[1] for p in P])
    ln_v, dn_v, col_v = LN[near], DN[near], COL[near]
    A = 0.5 * np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) * dn_v[T].mean(1)
    NC = X.get("fur_n", 380000); tri = rng.choice(len(T), NC, p=A / A.sum())
    r1 = np.sqrt(rng.random(NC)); r2 = rng.random(NC); w = np.stack([1 - r1, r1 * (1 - r2), r1 * r2], 1)
    root = (P[T[tri]] * w[..., None]).sum(1); nrm = (Nn[T[tri]] * w[..., None]).sum(1); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    L_ = (ln_v[T[tri]] * w).sum(1) * X.get("fur_len", 0.0030) * (0.75 + 0.5 * rng.random(NC)); C_ = (col_v[T[tri]] * w[..., None]).sum(1)
    # Fellfluss: vom Schnauzenspitz weg (Gesicht -> nach hinten/aussen), am Koerper nach hinten-unten; flach angelegt
    src = np.array([0, -0.205, 0.205]); fl = root - src; fl += np.array([0, 0.02, -0.03]) * (root[:, 2:3] < 0.17)
    fl -= nrm * (fl * nrm).sum(1, keepdims=True); fl /= np.linalg.norm(fl, axis=1, keepdims=True) + 1e-9
    # N3: Wirbel (Brust, Schultern, Hueften) drehen den Fluss lokal
    WH = [([0, -0.085, 0.120], 0.9, 0.030)] + [([sx * 0.070, -0.035, 0.125], 0.7 * sx, 0.028) for sx in (1, -1)] + [([sx * 0.075, 0.062, 0.115], -0.7 * sx, 0.032) for sx in (1, -1)]
    for c_, st_, rr in WH:
        dv = root - np.array(c_); dist = np.linalg.norm(dv, axis=1); wgt = st_ * np.exp(-(dist / rr) ** 2)
        fl = fl + np.cross(nrm, dv / (dist[:, None] + 1e-9)) * wgt[:, None]
    fl -= nrm * (fl * nrm).sum(1, keepdims=True); fl /= np.linalg.norm(fl, axis=1, keepdims=True) + 1e-9
    def lfn(P_, f):   # weiches Rauschen aus Sinus-Summen
        return sum(np.sin(P_ @ np.array(k_) * f + ph_) for k_, ph_ in (((1.0, 0.7, 0.3), 0.3), ((-0.4, 1.0, 0.8), 1.7), ((0.6, -0.5, 1.0), 4.1))) / 3
    L_ = L_ * (1 + 0.28 * lfn(root, 90) + 0.12 * lfn(root, 260))
    orange_w = np.clip((C_[:, 0] - C_[:, 2]) / 0.6, 0, 1)   # wie orange ist die Zone
    back = np.clip(nrm[:, 2], 0, 1) * sstep(root[:, 1], -0.03, 0.05) * orange_w
    C_ = C_ * (1 - 0.16 * back[:, None]) * (1 + 0.05 * lfn(root, 140))[:, None]
    d = nrm * X.get("fur_lift", 0.55) + fl; d /= np.linalg.norm(d, axis=1, keepdims=True)
    C_ = C_ + (1 - C_) * X.get("fur_lighten", 0.10)
    # Bueschel: jedes Haar zieht seine Spitze zu einem Bueschel-Zentrum
    NCL = max(NC // X.get("fur_per_clump", 14), 1); cl_idx = rng.choice(NC, NCL, replace=False)
    kc = KDTree(NCL)
    for i, ci in enumerate(cl_idx): kc.insert(root[ci], i)
    kc.balance(); cid = np.array([kc.find(r)[1] for r in root]); cr = root[cl_idx[cid]]; cd = d[cl_idx[cid]]; cL = L_[cl_idx[cid]]
    K = 5; t = np.linspace(0, 1, K)
    pts = np.zeros((NC, K, 3)); CL = X.get("fur_clump", 0.75)
    gdir = np.array([0, 0.3, -1.0]); gdir /= np.linalg.norm(gdir)
    curl = rng.normal(0, 1, (NC, 3)) * X.get("fur_noise", 0.07)
    for k, tk in enumerate(t):
        own = root + d * L_[:, None] * tk + gdir[None] * L_[:, None] * 0.12 * tk ** 2 + curl * L_[:, None] * tk ** 2
        clp = cr + cd * cL[:, None] * tk + gdir[None] * cL[:, None] * 0.25 * tk ** 2
        f = CL * tk ** 1.5; pts[:, k] = own * (1 - f) + (clp + (root - cr) * 0.25) * f
    hc = bpy.data.hair_curves.new("nami_fur"); hc.add_curves([K] * NC)
    hc.attributes["position"].data.foreach_set("vector", pts.reshape(-1).astype(np.float32))
    ra = hc.attributes.new("radius", "FLOAT", "POINT"); rad = np.tile(X.get("fur_r", 0.00022) * (1 - 0.85 * t), NC)
    ra.data.foreach_set("value", rad.astype(np.float32))
    ca = hc.attributes.new("col", "FLOAT_COLOR", "CURVE"); ca.data.foreach_set("color", np.concatenate([C_, np.ones((NC, 1))], 1).reshape(-1).astype(np.float32))
    ob = bpy.data.objects.new("nami_fur", hc); bpy.context.scene.collection.objects.link(ob); hc.materials.append(PARTS["mats"]["hair"])
    print("FELL Haare", NC, "Laenge mm min/max", round(L_.min() * 1000, 2), round(L_.max() * 1000, 2))
    return ob

def hair_object(name, pts, C_, rad0, parent=None):
    NC, K = pts.shape[:2]; t = np.linspace(0, 1, K)
    hc = bpy.data.hair_curves.new(name); hc.add_curves([K] * NC)
    hc.attributes["position"].data.foreach_set("vector", pts.reshape(-1).astype(np.float32))
    ra = hc.attributes.new("radius", "FLOAT", "POINT"); ra.data.foreach_set("value", np.tile(rad0 * (1 - 0.85 * t), NC).astype(np.float32))
    ca = hc.attributes.new("col", "FLOAT_COLOR", "CURVE"); ca.data.foreach_set("color", np.concatenate([C_, np.ones((NC, 1))], 1).reshape(-1).astype(np.float32))
    ob = bpy.data.objects.new(name, hc); bpy.context.scene.collection.objects.link(ob); hc.materials.append(PARTS["mats"]["hair"])
    if parent is not None: ob.parent = parent
    return ob

def lid_fur(lid, col, up):
    """Kurzes Fell auf der Lidkappe; Haare liegen flach Richtung Lidkante, an der Kante ganz kurz."""
    rng = np.random.default_rng(11 if up else 12); me = lid.data; me.calc_loop_triangles()
    P = np.array([v.co[:] for v in me.vertices]); Nn = np.array([v.normal[:] for v in me.vertices])
    T = np.array([t.vertices[:] for t in me.loop_triangles])
    A = 0.5 * np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1)
    NC = X.get("lid_fur_n", 9000); tri = rng.choice(len(T), NC, p=A / A.sum())
    r1 = np.sqrt(rng.random(NC)); r2 = rng.random(NC); w = np.stack([1 - r1, r1 * (1 - r2), r1 * r2], 1)
    root = (P[T[tri]] * w[..., None]).sum(1); nrm = (Nn[T[tri]] * w[..., None]).sum(1); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    root = root + nrm * 0.0013
    zs = root[:, 2]; zmin, zmax = (zs.min(), zs.max())
    edge_w = sstep(zs, zmin, zmin + 0.35 * (zmax - zmin)) if up else 1 - sstep(zs, zmax - 0.35 * (zmax - zmin), zmax)   # Kantennaehe -> kurz
    tow = np.array([0, 0, -1.0 if up else 1.0]); fl = tow - nrm * (nrm @ tow)[:, None]; fl /= np.linalg.norm(fl, axis=1, keepdims=True) + 1e-9
    d = nrm * 0.35 + fl; d /= np.linalg.norm(d, axis=1, keepdims=True)
    Ln = X.get("lid_fur_len", 0.0016) * (0.35 + 0.65 * edge_w) * (0.7 + 0.6 * rng.random(NC))
    K = 4; t = np.linspace(0, 1, K); pts = root[:, None] + d[:, None] * (Ln[:, None, None] * t[None, :, None]) - nrm[:, None] * (Ln[:, None, None] * 0.25 * t[None, :, None] ** 2)
    C_ = np.tile(np.array(col)[None], (NC, 1)) * (0.92 + 0.12 * rng.random((NC, 1)))
    return hair_object(lid.name + "_fur", pts, C_, X.get("fur_r", 0.00022) * 0.8, parent=lid)

def fabric(m, rough, sheen, sss, spec, kind):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Sheen Weight"].default_value = sheen; b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Coat Weight"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord"); bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Distance"].default_value = 0.0004
    if kind == "weave":
        w1 = nt.nodes.new("ShaderNodeTexWave"); w1.inputs["Scale"].default_value = 900; w1.wave_profile = "SIN"; w1.bands_direction = "X"
        w2 = nt.nodes.new("ShaderNodeTexWave"); w2.inputs["Scale"].default_value = 900; w2.wave_profile = "SIN"; w2.bands_direction = "Z"
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 120
        for n_ in (w1, w2, nz): nt.links.new(tc.outputs["Object"], n_.inputs["Vector"])
        mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MULTIPLY"; nt.links.new(w1.outputs["Fac"], mx.inputs[0]); nt.links.new(w2.outputs["Fac"], mx.inputs[1])
        ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; nt.links.new(nz.outputs["Fac"], ad.inputs[0]); ad.inputs[1].default_value = 0.6; nt.links.new(mx.outputs[0], ad.inputs[2])
        nt.links.new(ad.outputs[0], bump.inputs["Height"]); bump.inputs["Strength"].default_value = 0.35
    elif kind == "petal":
        w1 = nt.nodes.new("ShaderNodeTexWave"); w1.inputs["Scale"].default_value = 140; w1.wave_type = "RINGS"; w1.rings_direction = "SPHERICAL"; w1.inputs["Distortion"].default_value = 3
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60
        for n_ in (w1, nz): nt.links.new(tc.outputs["Generated"] if n_ is nz else tc.outputs["Object"], n_.inputs["Vector"])
        ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; nt.links.new(nz.outputs["Fac"], ad.inputs[0]); ad.inputs[1].default_value = 0.5; nt.links.new(w1.outputs["Fac"], ad.inputs[2])
        nt.links.new(ad.outputs[0], bump.inputs["Height"]); bump.inputs["Strength"].default_value = 0.25
        # Bluetenrand leicht heller (Saum), Mitte satter
        lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
        mixc = nt.nodes.new("ShaderNodeMix"); mixc.data_type = "RGBA"; base = tuple(b.inputs["Base Color"].default_value)
        mixc.inputs[6].default_value = base; mixc.inputs[7].default_value = (min(base[0] * 1.05, 1), min(base[1] * 1.6 + 0.08, 1), min(base[2] * 1.3 + 0.08, 1), 1)
        nt.links.new(lw.outputs["Facing"], mixc.inputs[0]); nt.links.new(mixc.outputs[2], b.inputs["Base Color"])
    else:
        nz = nt.nodes.new("ShaderNodeTexVoronoi"); nz.inputs["Scale"].default_value = 900; nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(nz.outputs["Distance"], bump.inputs["Height"]); bump.inputs["Strength"].default_value = 0.6
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])

PARTS = {}
def build_all():
    clear(); body = base_body()
    dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(body, dg)
    color_zones(body, bvh)
    mats = dict(fur=attr_material("fur"), iris=eye_material(), cornea=cornea_material(),
                hl=principled("eye_hl", (1, 1, 1), emis=(1, 1, 1), es=X.get("hl_es", 6.0)),
                lid_up=principled("lid_up", ORANGE, rough=FUR_R, sss=0.08, sheen=FUR_SH, spec=FUR_SP), lid_lo=principled("lid_lo", CREAM, rough=FUR_R, sss=0.08, sheen=FUR_SH, spec=FUR_SP),
                ink=principled("ink", INK, rough=0.5, spec=0.2), nose=principled("nose_m", hexc("#241517"), rough=0.22, coat=0.6, spec=0.6),
                mouth=mouth_material(), petal=principled("petal", hexc(X.get("petal", "#ff4f8b")), rough=0.45, sss=0.2, sheen=0.15),
                center=principled("fl_center", hexc("#ffd23f"), rough=0.6, sss=0.1), scarf=principled("scarf_m", hexc("#178c80"), rough=0.8, sheen=0.6),
                ol=outline_material(), lipedge=principled("lipedge", hexc("#3b1219"), rough=0.5, spec=0.2),
                smile=principled("smile", hexc(X.get("smile_hex", "#b98e7c")), rough=0.6, spec=0.2), tongue=principled("tongue", hexc("#ee6c84"), rough=0.35, sss=0.2, spec=0.4))
    PARTS["mats"] = mats
    body.data.materials.append(mats["fur"])
    ss = body.modifiers.new("subd", "SUBSURF"); ss.levels = 1; ss.render_levels = X.get("subd", 2)
    if X.get("fur", 1):
        mats["hair"] = fur_material()
        if X.get("fur_mode", "curves") == "particles": add_fur(body)
        fb = mats["fur"].node_tree.nodes["Principled BSDF"]; fb.inputs["Roughness"].default_value = 0.9; fb.inputs["Specular IOR Level"].default_value = 0.05
        for k in ("lid_up", "lid_lo"):
            b_ = mats[k].node_tree.nodes["Principled BSDF"]; b_.inputs["Roughness"].default_value = 0.85; b_.inputs["Specular IOR Level"].default_value = 0.08
    for sx in (1, -1): build_eye(sx, mats)
    nose, np_ = build_nose(bvh, mats); mouth = build_mouth(bvh, np_, mats, body); lip = mouth["lip"]
    fl = build_flower(bvh, mats); band, flap = build_scarf(bvh, mats)
    if X.get("fur", 1) and X.get("fur_mode", "curves") == "curves":
        PARTS["fur"] = add_fur_curves(body)
        for o in list(bpy.data.objects):
            if o.name.startswith("eye_lidup_") or o.name.startswith("eye_lidlo_"):
                lid_fur(o, ORANGE if "lidup" in o.name else CREAM, "lidup" in o.name)
    # N3 Stoffe: Bluete weich (Sheen, SSS, Adern, gewellt), Halstuch Baumwolle (Webstruktur)
    fabric(mats["petal"], rough=0.62, sheen=0.7, sss=0.35, spec=0.18, kind="petal"); fabric(mats["scarf"], rough=0.9, sheen=0.9, sss=0.0, spec=0.08, kind="weave")
    fabric(mats["center"], rough=0.8, sheen=0.5, sss=0.1, spec=0.1, kind="pollen")
    PARTS.update(body=body, mouth=mouth, lip=lip, flower=fl, band=band, flap=flap, nose=nose)
    root = bpy.data.objects.new("nami_root", None); bpy.context.scene.collection.objects.link(root); ROOT[0] = root
    bpy.context.view_layer.update()
    for o in list(bpy.data.objects):
        if o.parent is None and o.name != "nami_root" and o.type in ("MESH", "EMPTY", "CURVES"):
            mw = o.matrix_world.copy(); o.parent = root; o.matrix_world = mw
    return body

if __name__ == "__main__":
    body = build_all(); cam = studio()
    tgt = tuple(X.get("tgt", (0, -0.01, 0.20))); ch = X.get("ch", 0.30)
    outline_variant([PARTS["body"], PARTS["band"], PARTS["flap"]], bool(X.get("outline", 0)))
    if MODE in ("shape", "views"):
        set_expr(X.get("expr", "neutral"))
        for deg in X.get("views", [0, 35, 90, 180]):
            orbit(cam, deg, h=ch, tgt=tgt); render(os.path.join(OUT, "view_%03d.png" % deg))
    elif MODE == "expr":
        for nm in X.get("exprs", list(EXPR)):
            set_expr(nm); orbit(cam, X.get("deg", 18), h=ch, tgt=tgt); render(os.path.join(OUT, "expr_%s.png" % nm))
    elif MODE == "turn":
        set_expr("neutral"); n = X.get("frames", 144); f0 = X.get("f0", 0); f1 = X.get("f1", n)
        for f in range(f0, f1):
            orbit(cam, 360.0 * f / n, h=ch, tgt=tgt); render(os.path.join(OUT, "t_%04d.png" % f))
    if X.get("blend_out"): bpy.ops.wm.save_as_mainfile(filepath=X["blend_out"], copy=True)
    print("NAMI_DONE")
