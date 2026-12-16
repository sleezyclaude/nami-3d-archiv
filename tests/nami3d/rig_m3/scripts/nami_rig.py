"""Nami 3D Phase M1 (Projekt B, 15.12.2026): frei bewegliche Nami als Test.
Kopf = Referenz-Look R20 (unveraendert: Zeichnung + 3/4-Zeichnungen im Kopf-Objektraum, Mimik per Sprite-Wechsel) - der Kopf ist starr,
darum bleibt sein Look in jeder Pose richtig. Koerper NEU: stehend nach view_side_stand (Metaball-Volumen -> Voxel-Remesh = Quads),
Fell/Creme pro Flaeche fest im Netz (geht mit der Verformung mit), Tuschehuelle. Skelett per Skript, automatische Gewichte.
usage: blender -b --python rig/nami_rig.py -- C3 <out_dir> <mode: stills|anim> '<json>'"""
import bpy, sys, os, math, json
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
import nami3d as N, nami3d_c3 as C
from mathutils import Vector, Matrix, Euler, Quaternion
import numpy as np

X = N.X; PX = N.PX; K = X.get("rig_k", 1.12); YHC = X.get("rig_yhc", -0.035); GROUND = 0.01   # Teppich-Oberkante
def S(xs, zs, lat=0.0):
    """Seitenzeichnung view_side_stand (px, Blick nach +x) -> Welt (Nami schaut nach -y)."""
    return Vector((lat * PX * K, -(xs - 610) * PX * K + YHC, (885 - zs) * PX * K))
def inv_S(v): return 610 - (v.y - YHC) / (PX * K), 885 - v.z / (PX * K)

# ------------------------------------------------------------------ Koerper
BODY_ELEMS = [   # (Typ, Sprite-Mitte xs, zs, lat, Radius px, Laengs-Halbachse px, Stiffness)
    ("CAPSULE", 420, 625, 0, 82, 120, 2.0),     # Rumpf
    ("BALL", 292, 624, 0, 90, 0, 2.0),          # Po rund
    ("BALL", 552, 612, 0, 94, 0, 2.0),          # Brust rund
    ("BALL", 575, 560, 0, 62, 0, 2.0),          # Hals-Ansatz (steckt im Kopf)
]
LEGS = {   # Seite, (Schulter/Huefte, Knie, Pfote) in Sprite-px, lat
    "fl": [(540, 650), (540, 770), (546, 858)], "hl": [(268, 655), (292, 765), (262, 858)]}
LEG_LAT = X.get("leg_lat", 50); LEG_R = X.get("leg_r", 34)

def two_tone_mat(name, hex_a, hex_b, attr):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    o = nt.nodes.new("ShaderNodeOutputMaterial"); cols = []
    for h in (hex_a, hex_b):
        rgb = nt.nodes.new("ShaderNodeRGB"); e_ = C.lut_emit([c_ ** (1 / 2.2) for c_ in C.hexc(h)]); rgb.outputs[0].default_value = (e_[0] / 16, e_[1] / 16, e_[2] / 16, 1); cols.append(rgb)
    a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = attr; mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.12; mr.inputs["From Max"].default_value = 0.12
    L(a.outputs["Fac"], mr.inputs["Value"]); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(mr.outputs[0], mx.inputs[0]); L(cols[0].outputs[0], mx.inputs[6]); L(cols[1].outputs[0], mx.inputs[7])
    L(C.cal_surface(nt, mx.outputs[2]), o.inputs[0]); return m

def build_body():
    mb = bpy.data.metaballs.new("nami_body_mb"); mb.resolution = mb.render_resolution = X.get("mb_res", 0.006); mb.threshold = 0.6
    def el(typ, co, r, sx=0.0, rot=None, stiff=2.0):
        e = mb.elements.new(); e.type = typ; e.co = co; e.radius = r; e.stiffness = stiff
        if typ == "CAPSULE": e.size_x = sx
        if typ == "ELLIPSOID": e.size_x, e.size_y, e.size_z = sx
        if rot is not None: e.rotation = rot
        return e
    q_y = Quaternion((0, 0, 1), math.radians(90))   # Kapsel-Achse x -> Welt-y
    for typ, xs, zs, lat, r, hl, st in BODY_ELEMS:
        el(typ, S(xs, zs, lat), r * PX * K * X.get("mb_k", 1.7), hl * PX * K, q_y, st)
    for leg, pts in LEGS.items():
        for s in (-1, 1):
            a, b, c = (S(x, z, s * LEG_LAT) for x, z in pts)
            for p0, p1, r0 in ((a, b, LEG_R), (b, c, LEG_R * 0.95)):
                d = p1 - p0; q = Vector((1, 0, 0)).rotation_difference(d.normalized())
                el("CAPSULE", (p0 + p1) / 2, r0 * PX * K * X.get("mb_kl", 1.6), d.length / 2, q, 3.0)
            # Pfote: flaches Ellipsoid, Zehen nach vorn
            el("ELLIPSOID", S(pts[2][0] + 14, 866, s * LEG_LAT), 1.0, (30 * PX * K, 44 * PX * K, 20 * PX * K), None, 3.0)
    o = bpy.data.objects.new("nami_body_mb", mb); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    body = bpy.data.objects.new("nami_body", me); bpy.context.scene.collection.objects.link(body)
    rm = body.modifiers.new("rm", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = X.get("body_voxel", 0.004)
    sm = body.modifiers.new("sm", "SMOOTH"); sm.factor = 0.6; sm.iterations = 6
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(body.evaluated_get(dg))
    body.modifiers.clear(); old = body.data; body.data = me2; bpy.data.meshes.remove(old); me2.name = "nami_body"
    for p in me2.polygons: p.use_smooth = True
    # Fell/Creme wie view_side_stand (Bauchband steigt zur Brust, Socken unten) als Wert pro Punkt -> im Shader scharfe, aber glatte Grenze
    at = me2.attributes.new("cream", "FLOAT", "POINT"); vals = []
    for v in me2.vertices:
        xs, zs = inv_S(v.co)
        if zs > 712: f = (zs - X.get("sock_z", 805)) / 8.0
        else: f = max((zs - (700 - 0.38 * max(0.0, xs - 300))) / 8.0, ((zs - 560) / 8.0) if xs > 600 else -9)
        vals.append(max(-1.0, min(1.0, f)))
    at.data.foreach_set("value", vals)
    me2.materials.append(two_tone_mat("rig_body", X.get("fur_hex", "#f59a45"), "#fff4e2", "cream"))
    C.hull(body, X.get("hull", 0.005)); return body

# ------------------------------------------------------------------ Skelett
def head_prepare(dz):
    """Kopf verformbar machen (Ohren mit eigenen Gelenken): Modifikatoren anwenden, Ruhe-Koordinaten als Attribut speichern,
    Material liest die Zeichnung aus diesen Koordinaten und den Blickwinkel aus der Kopf-Drehung (pro Bild gesetzt) - so bleibt der R20-Look exakt."""
    h = bpy.data.objects["c2_head"]; hullm = h.modifiers["hull"]; hullm.show_viewport = False; bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(h.evaluated_get(dg)); me.transform(h.matrix_world)
    rc = [tuple(v.co) for v in me.vertices]; me.transform(Matrix.Translation((0, 0, dz)))
    a = me.attributes.new("rest_co", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", [c for v in rc for c in v])
    for mname in [m.name for m in h.modifiers if m.name != "hull"]: h.modifiers.remove(h.modifiers[mname])
    hullm.show_viewport = True; old = h.data; mats = list(old.materials); h.data = me
    h.parent = None; h.matrix_world = Matrix.Identity(4)
    nt = bpy.data.materials["c2_head"].node_tree; rots = []
    for n in list(nt.nodes):
        if n.type == "TEX_COORD":
            at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "rest_co"
            for l in list(n.outputs["Object"].links): nt.links.new(at.outputs["Vector"], l.to_socket)
        if n.type == "VECT_TRANSFORM" and n.convert_to == "OBJECT":
            vr = nt.nodes.new("ShaderNodeVectorRotate"); vr.rotation_type = "EULER_XYZ"; vr.invert = True
            src = n.inputs[0].links[0].from_socket; nt.links.new(src, vr.inputs["Vector"])
            for l in list(n.outputs[0].links): nt.links.new(vr.outputs[0], l.to_socket)
            rots.append(vr)
            if n.vector_type == "VECTOR": h["inc_node"] = vr.name
    h["rot_nodes"] = [r.name for r in rots]
    # Ohren finden: Schaedeldach in der Mitte, Ohren seitlich darueber
    co = np.array([v.co[:] for v in me.vertices]); top = co[np.abs(co[:, 0]) < 0.02][:, 2].max()
    z0, z1 = top - X.get("ear_z0", 0.03), top + X.get("ear_z1", 0.0)
    def sm(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
    w = sm((co[:, 2] - z0) / max(z1 - z0, 1e-4)) * sm((np.abs(co[:, 0]) - 0.025) / 0.03)
    ears = {}
    for sd, sg in (("L", 1), ("R", -1)):
        m_ = (np.sign(co[:, 0]) == sg) & (w > 0.5); tip = co[m_][co[m_][:, 2].argmax()]; base = co[m_ & (co[:, 2] < z1 + 0.01)].mean(0)
        ears[sd] = (Vector(base), Vector(tip))
    return h, w, ears

def build_armature(neck_pivot, ears=None):
    ad = bpy.data.armatures.new("nami_rig"); arm = bpy.data.objects.new("nami_rig", ad); bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm; arm.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); eb = ad.edit_bones
    def B(name, h, t, parent=None, deform=True, roll=0.0, connect=False):
        b = eb.new(name); b.head = h; b.tail = t; b.roll = roll; b.use_deform = deform
        if parent: b.parent = eb[parent]; b.use_connect = connect
        return b
    B("root", Vector((0, 0.08, 0)), Vector((0, -0.04, 0)), deform=False)
    B("torso", S(420, 625), S(470, 625), "root", deform=False)             # Koerper-Steuerung (Position, Neigung, Squash)
    B("hips", S(420, 625), S(290, 622), "torso")
    B("chest", S(420, 625), S(555, 612), "torso")
    B("neck", S(555, 612), neck_pivot, "chest", connect=True)
    B("head", neck_pivot, neck_pivot + Vector((0, 0, 0.12)), "neck", deform=False)
    B("tail", S(240, 565), S(232, 525), "hips", deform=False)
    for sd, (eb_, et_) in (ears or {}).items(): B("ear.%s" % sd, eb_, et_, "head", deform=False)
    for leg, pts in LEGS.items():
        for s, sd in ((-1, "R"), (1, "L")):
            a, b, c = (S(x, z, s * LEG_LAT) for x, z in pts)
            B("%s_up.%s" % (leg, sd), a, b, "chest" if leg == "fl" else "hips")
            B("%s_lo.%s" % (leg, sd), b, c, "%s_up.%s" % (leg, sd), connect=True)
            B("%s_paw.%s" % (leg, sd), c, c + Vector((0, -0.035, -0.012)), "%s_lo.%s" % (leg, sd), connect=True)
            B("ik_%s.%s" % (leg, sd), c, c + Vector((0, -0.04, 0)), "root", deform=False)
            pole = b + Vector((0, 0.15 if leg == "fl" else -0.15, 0))
            B("pole_%s.%s" % (leg, sd), pole, pole + Vector((0, 0, 0.03)), "root", deform=False)
    bpy.ops.object.mode_set(mode="POSE")
    for leg in LEGS:
        for sd in ("R", "L"):
            c = arm.pose.bones["%s_lo.%s" % (leg, sd)].constraints.new("IK"); c.target = arm; c.subtarget = "ik_%s.%s" % (leg, sd)
            c.pole_target = arm; c.pole_subtarget = "pole_%s.%s" % (leg, sd); c.pole_angle = math.radians(-90); c.chain_count = 2
            cr = arm.pose.bones["%s_paw.%s" % (leg, sd)].constraints.new("COPY_ROTATION"); cr.target = arm; cr.subtarget = "ik_%s.%s" % (leg, sd)
    for pb in arm.pose.bones: pb.rotation_mode = "XYZ"
    bpy.ops.object.mode_set(mode="OBJECT"); return arm

def bone_parent(o, arm, bone, shift=Vector()):
    """Objekt starr an Knochen haengen; Welt-Lage = alte Lage + shift (Ruhepose)."""
    bpy.context.view_layer.update(); W = Matrix.Translation(shift) @ o.matrix_world.copy(); Bm = o.matrix_basis.copy()
    o.parent = arm; o.parent_type = "BONE"; o.parent_bone = bone; o.matrix_parent_inverse = Matrix.Identity(4); bpy.context.view_layer.update()
    P = o.matrix_world @ Bm.inverted(); o.matrix_parent_inverse = P.inverted() @ W @ Bm.inverted(); bpy.context.view_layer.update()

def kerchief():
    """Halstuch-Dreieck als echtes Tuch: Oberkante folgt dem Halsband vorn, Spitze haengt vor der Brust, leicht gewoelbt."""
    b = bpy.data.objects["scarf_band"]; bpy.context.view_layer.update(); M = b.matrix_world.copy()
    def ring(phi, k=1.0): return M @ Vector((math.cos(phi) * k, math.sin(phi) * k, 0))
    n_c, n_r = 15, 8; span = math.radians(X.get("ker_span", 62)); verts = []; faces = []
    tip = ring(-math.pi / 2, 1.08) + Vector((0, -0.004, -X.get("ker_len", 0.085)))
    for i in range(n_r + 1):
        t = i / n_r
        for j in range(n_c):
            u = j / (n_c - 1) * 2 - 1; e = ring(-math.pi / 2 + u * span, 1.06)
            pnt = e.lerp(tip, t * (1 - 0.0 * abs(u))) if i < n_r else tip.copy()
            pnt += Vector((0, -X.get("ker_bulge", 0.018) * math.sin(math.pi * t) * (1 - u * u), 0))
            verts.append(pnt)
    for i in range(n_r):
        for j in range(n_c - 1):
            faces.append((i * n_c + j, i * n_c + j + 1, (i + 1) * n_c + j + 1, (i + 1) * n_c + j))
    me = bpy.data.meshes.new("kerchief"); me.from_pydata([tuple(v) for v in verts], [], faces); me.validate()
    ob = bpy.data.objects.new("kerchief", me); bpy.context.scene.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth = True
    so = ob.modifiers.new("th", "SOLIDIFY"); so.thickness = 0.003; so.offset = 0
    ob.data.materials.append(bpy.data.materials["scarf_teal"]); C.hull(ob, 0.003)
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(me); bm.free()
    return ob

def build():
    cam = N.build_stage(); setter = C.actor_C2()
    for n in ("c2_body", "c2_leg0", "c2_leg1"):
        if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
    body = build_body()
    neck = bpy.data.objects["neck"]; dz = X.get("head_dz", -0.01); piv = neck.matrix_world.translation + Vector((0, 0, dz))
    head, ew, ears = head_prepare(dz)
    arm = build_armature(piv, ears)
    body.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    mods = body.modifiers; mods.move(len(mods) - 1, 0)   # Armature vor die Tuschehuelle
    for b in ("head", "ear.L", "ear.R"): arm.data.bones[b].use_deform = True
    co = np.array([v.co[:] for v in head.data.vertices]); vg = {n: head.vertex_groups.new(name=n) for n in ("head", "ear.L", "ear.R")}
    for i in range(len(co)):
        vg["head"].add([i], float(1 - ew[i]), "REPLACE")
        if ew[i] > 0: vg["ear.L" if co[i, 0] > 0 else "ear.R"].add([i], float(ew[i]), "REPLACE")
    head.parent = arm; head.matrix_parent_inverse = arm.matrix_world.inverted()
    am = head.modifiers.new("arm", "ARMATURE"); am.object = arm; head.modifiers.move(len(head.modifiers) - 1, 0)
    bone_parent(neck, arm, "head", Vector((0, 0, dz)))
    bpy.data.objects["c2_scarf"].hide_render = True; kerchief()   # sitzende Tuch-Platte passt nicht zum Stehen -> echtes Dreieckstuch
    bone_parent(bpy.data.objects["kerchief"], arm, X.get("ker_bone", "neck"), Vector((0, 0, dz)))
    for n in ("scarf_band", "knot", "loop_-1", "loop_1", "end_-1", "end_1"):   # Halsband + Knoten folgen dem Kopf (liegen unter dem Kinn, auch im Sitzen)
        bone_parent(bpy.data.objects[n], arm, "head", Vector((0, 0, dz)))
    tr = bpy.data.objects["tail_root"]; tgt = S(240, 560) + Vector(X.get("tail_off", [0, 0, 0]))
    tr.scale = (X.get("tail_scale", 1.0),) * 3; tr.rotation_euler = Euler([math.radians(a) for a in X.get("tail_rot", [0, 0, 0])])
    bone_parent(tr, arm, "tail", tgt - tr.matrix_world.translation)
    if X.get("tail_chain", 0): tail_chain(arm)
    fl = bpy.data.objects.get("flower")
    if fl is not None and X.get("flower_shift"): fl.location = fl.location + Vector(X["flower_shift"])
    if X.get("no_gi", 0):   # M2: Nami strahlt (Emission) nicht als Licht auf den Teppich (oranger Schein unter den Pfoten)
        for o in bpy.data.objects:
            if o.type == "MESH" and o.name not in N.STAGE:
                for k in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
                    if hasattr(o, k): setattr(o, k, False)
    if X.get("no_rt", 0): bpy.context.scene.eevee.use_raytracing = False
    arm.location.z = GROUND
    return cam, setter, arm, body

def tail_chain(arm, NS=90, NR=20, idx=(0, 18, 36, 54, 72, 89)):
    """M2: Ringelrute verformbar - 5 Glieder entlang der Rollen-Mittellinie, Gewichte nach Ringnummer (weich ueberblendet)."""
    tail = bpy.data.objects["tail"]; bpy.context.view_layer.update(); W = tail.matrix_world.copy(); me = tail.data
    co = [W @ v.co for v in me.vertices]; cen = [sum(co[k * NR:(k + 1) * NR], Vector()) / NR for k in range(NS)]
    bpy.context.view_layer.objects.active = arm; arm.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); eb = arm.data.edit_bones
    prev = "tail"
    for j in range(len(idx) - 1):
        b = eb.new("tail.%d" % j); b.head = cen[idx[j]]; b.tail = cen[idx[j + 1]]; b.parent = eb[prev]; b.use_connect = j > 0; prev = b.name
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm.pose.bones:
        if pb.name.startswith("tail."): pb.rotation_mode = "XYZ"
    me.transform(W); tail.parent = arm; tail.parent_type = "OBJECT"; tail.matrix_parent_inverse = Matrix.Identity(4); tail.matrix_basis = Matrix.Identity(4)
    groups = [tail.vertex_groups.new(name="tail.%d" % j) for j in range(len(idx) - 1)]
    nb = len(idx) - 1
    def ring_of(i): return i // NR if i < NS * NR else (0 if i == NS * NR else NS - 1)
    for i in range(len(me.vertices)):
        k = ring_of(i); u = min(nb - 1e-6, max(0.0, (k - idx[0]) / (idx[-1] - idx[0]) * nb)); j = int(u); t = u - j
        groups[j].add([i], 1 - 0.5 * t, "REPLACE")
        if j + 1 < nb: groups[j + 1].add([i], 0.5 * t, "REPLACE")
    am = tail.modifiers.new("arm", "ARMATURE"); am.object = arm; tail.modifiers.move(len(tail.modifiers) - 1, 0)

# ------------------------------------------------------------------ Stills (Pruefung von Form und Gewichten)
def cam_look(cam, pos, look, lens):
    cam.location = pos; cam.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens; cam.data.type = "PERSP"
LEVELS = X.get("levels", [-90, -45, -35, -20, 0, 35, 45, 90])   # Blickwinkel, bei denen genau eine Zeichnung voll sichtbar ist
SWITCH = {(-90, -45): -72, (45, 90): 72}       # 3/4-Zeichnung haelt bis 72 Grad, dann Profil
_HS = {"q": 0.0}
def hard_level(th, hyst):
    """M2: harter Zeichnungswechsel mit Halten + Hysterese statt Ueberblenden (keine Doppelaugen/Geister in Bewegung)."""
    if abs(th) > 100: _HS["q"] = th; return th
    q = _HS["q"] if _HS["q"] in LEVELS else min(LEVELS, key=lambda l: abs(l - th))
    while True:
        i = LEVELS.index(q); moved = False
        for j in (i - 1, i + 1):
            if 0 <= j < len(LEVELS):
                a, b = sorted((LEVELS[i], LEVELS[j])); m = SWITCH.get((a, b), (a + b) / 2.0)
                if (LEVELS[j] > q and th > m + hyst) or (LEVELS[j] < q and th < m - hyst): q = LEVELS[j]; moved = True; break
        if not moved: break
    _HS["q"] = q; return q
def head_theta(cam):
    bpy.context.view_layer.update(); nk = bpy.data.objects["neck"]; v = nk.matrix_world.inverted() @ Vector(cam.location); return math.degrees(math.atan2(v.x, -v.y))
def head_yaw(arm, deg):
    """Kopf um seine eigene Hochachse drehen (Armature-Raum), Pivot = Kopfknochen."""
    pb = arm.pose.bones["head"]; nk = bpy.data.objects["neck"]
    ax = (arm.matrix_world.inverted().to_3x3() @ (nk.matrix_world.to_3x3() @ Vector((0, 0, 1)))).normalized()
    piv = pb.head.copy(); M = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(deg), 4, ax) @ Matrix.Translation(-piv)
    pb.matrix = M @ pb.matrix
def snap_head(cam, arm):
    """M3: Kopf rastet auf den Winkel der gezeigten Zeichnung ein (Pose-zu-Pose wie im Zeichentrick):
    Zeichnung und 3D-Kopfform passen dann exakt zusammen - kein gestauchter/schiefer Kopf in den Wechselbildern."""
    th = head_theta(cam)
    if abs(th) > 100: hard_level(th, X.get("hyst", 5.0)); return
    q = hard_level(th, X.get("hyst", 5.0)); d = th - q
    if abs(d) < 0.3: return
    k = X.get("snap_k", 1.0); head_yaw(arm, d * k); th2 = head_theta(cam)
    if abs(th2 - q) > abs(d): head_yaw(arm, -2 * d * k); th2 = head_theta(cam)
    _HS["q"] = q
def update_head(cam, arm=None):
    arm = arm or bpy.data.objects["nami_rig"]; bpy.context.view_layer.update()
    if X.get("snap_head", 0) and X.get("hard_switch", 0): snap_head(cam, arm); bpy.context.view_layer.update()
    pb = arm.pose.bones["head"]; R = (arm.matrix_world.to_3x3() @ pb.matrix.to_3x3() @ arm.data.bones["head"].matrix_local.to_3x3().inverted()).to_quaternion().to_euler("XYZ")
    h = bpy.data.objects["c2_head"]; nt = bpy.data.materials["c2_head"].node_tree
    for nm in h["rot_nodes"]: nt.nodes[nm].inputs["Rotation"].default_value = R
    if X.get("hard_switch", 0) and "inc_node" in h:
        nk = bpy.data.objects["neck"]; v = nk.matrix_world.inverted() @ Vector(cam.location); th = math.degrees(math.atan2(v.x, -v.y))
        q = math.radians(hard_level(th, X.get("hyst", 5.0))); vr = nt.nodes[h["inc_node"]]
        for l in list(vr.inputs["Vector"].links): nt.links.remove(l)
        vr.inputs["Vector"].default_value = (math.sin(q), -math.cos(q), 0.0); vr.inputs["Rotation"].default_value = (0, 0, 0)
    C._CAM[0] = cam.location.copy(); C.set_neck(0)

def stills(cam, setter, arm):
    sc = bpy.context.scene; d = os.path.join(N.OUT, "stills"); os.makedirs(d, exist_ok=True)
    sc.render.resolution_x, sc.render.resolution_y = 900, 900; sc.render.resolution_percentage = 100
    tex = lambda nm: C.tex(nm)
    th = [n for n in bpy.data.materials["c2_head"].node_tree.nodes if n.type == "TEX_IMAGE" and n.image and n.image.name.startswith("view_front")][0]
    if X.get("ortho_side"):   # Seitenansicht orthografisch, deckungsgleich mit view_side_stand (Blumenseite)
        for n in N.STAGE: bpy.data.objects[n].hide_render = True
        sc.render.film_transparent = True; c0 = S(450, 450) + Vector((0, 0, GROUND)); cam.data.type = "ORTHO"; cam.data.ortho_scale = 900 * PX * K
        cam.location = c0 + Vector((-3, 0, 0)); cam.rotation_euler = (Vector((1, 0, 0))).to_track_quat("-Z", "Y").to_euler(); update_head(cam)
        sc.render.filepath = os.path.join(d, "ortho_side.png"); bpy.ops.render.render(write_still=True); return
    poses = X.get("poses", ["rest"])
    for pose in poses:
        apply_pose(arm, pose)
        for nm, az in (("front", 0), ("q34", 40), ("side", 90), ("back", 160), ("q34l", -45)):
            a = math.radians(az); look = Vector((0, 0.08, 0.2)); pos = look + Vector((1.25 * math.sin(a), -1.25 * math.cos(a), 0.12))
            cam_look(cam, pos, look, 40); update_head(cam); sc.render.filepath = os.path.join(d, "%s_%s.png" % (pose, nm)); bpy.ops.render.render(write_still=True)

# ------------------------------------------------------------------ Posen (Steuerknochen in Armature-Raum)
def set_mat(arm, name, M):
    pb = arm.pose.bones[name]; pb.matrix = M; bpy.context.view_layer.update()
def rest(arm, name): return arm.data.bones[name].matrix_local.copy()
def pivot_rot(M, piv, R): return Matrix.Translation(piv) @ R.to_4x4() @ Matrix.Translation(-piv) @ M
def apply_pose(arm, pose, P=None):
    """Statische Testposen; die Animation setzt dieselben Groessen pro Bild (P)."""
    P = P or {}
    if pose == "sit": P = dict(pitch=-34, drop=0.105, piv=(290, 640), fl_dy=0.02)
    if pose == "ears": P = dict(ear_L=(30, 0, 0), ear_R=(-25, 0, 15), look=35, tilt=15)
    if pose == "lie": P = dict(pitch=-4, drop=0.118, piv=(420, 625), fl_dy=-0.085, hl_dy=-0.04, hl_lat=0.015)
    if pose in X.get("pose_defs", {}): P = dict(X["pose_defs"][pose]); P["piv"] = tuple(P.get("piv", (420, 625)))
    pose_from(arm, P)
def pose_from(arm, P):
    for pb in arm.pose.bones: pb.location = (0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()
    piv = S(*P.get("piv", (420, 625))); R = Euler((math.radians(P.get("pitch", 0)), math.radians(P.get("roll", 0)), math.radians(P.get("yaw", 0)))).to_matrix()
    M = pivot_rot(rest(arm, "torso"), piv, R); M = Matrix.Translation((0, P.get("fwd", 0), -P.get("drop", 0) + P.get("bob", 0))) @ M
    set_mat(arm, "torso", M)
    sq = P.get("squash", 0.0)   # Squash & Stretch: Volumen bleibt (y laengs = Knochenachse)
    if sq: arm.pose.bones["torso"].scale = (1 + sq * 0.5, 1 + sq * 0.5, 1 - sq)
    # M2: pummeliges Sitzen - Brust und Hinterbacken breiter (Dreieck-Silhouette wie die sitzende 2D-Nami)
    for b_, kx, kz in (("chest", "chest_sx", "chest_sz"), ("hips", "hips_sx", "hips_sz")):
        if P.get(kx, 1) != 1 or P.get(kz, 1) != 1: arm.pose.bones[b_].scale = (P.get(kx, 1), 1, P.get(kz, 1))
    # M3: Vorderbeine pummeliger (dicker, etwas kuerzer) - Skalierung der Beinknochen, Pfote erbt
    if P.get("fl_sx", 1) != 1 or P.get("fl_sy", 1) != 1:
        for sd in ("L", "R"):
            for seg_ in ("up", "lo"): arm.pose.bones["fl_%s.%s" % (seg_, sd)].scale = (P.get("fl_sx", 1), P.get("fl_sy", 1), P.get("fl_sx", 1))
    for leg in ("fl", "hl"):
        for s, sd in ((-1, "R"), (1, "L")):
            nm = "ik_%s.%s" % (leg, sd); M0 = rest(arm, nm)
            off = Vector((s * P.get(leg + "_lat", 0), P.get(leg + "_dy", 0), 0)) + Vector(P.get("foot_" + nm, (0, 0, 0)))
            set_mat(arm, nm, Matrix.Translation(off) @ M0)
            pn = "pole_%s.%s" % (leg, sd); set_mat(arm, pn, Matrix.Translation(Vector((s * P.get(leg + "_pole_lat", 0), 0, 0))) @ rest(arm, pn))
    # Kopf: Lage aus der Kette, Ausrichtung im Armature-Raum (bleibt waagerecht, auch wenn der Koerper kippt)
    pb = arm.pose.bones["head"]; cur = pb.matrix.copy()
    Rh = Euler((math.radians(P.get("nod", 0)), math.radians(P.get("tilt", 0)), math.radians(P.get("look", 0))), "XYZ").to_matrix().to_4x4()
    Mh = Matrix.Translation(cur.translation) @ Rh @ rest(arm, "head").to_3x3().to_4x4()
    hs = P.get("hsquash", 0.0); Mh = Mh @ Matrix.Diagonal((1 + hs * 0.5, 1 - hs, 1 + hs * 0.5, 1))
    pb.matrix = Mh; bpy.context.view_layer.update()
    for sd in ("L", "R"):
        e = P.get("ear_" + sd)
        if e: arm.pose.bones["ear." + sd].rotation_euler = [math.radians(v) for v in e]
    for j in range(5):
        k_ = "tail%d" % j
        if k_ in P and ("tail.%d" % j) in arm.pose.bones: arm.pose.bones["tail.%d" % j].rotation_euler = [math.radians(v) for v in P[k_]]
    pt = arm.pose.bones["tail"]; pt.rotation_euler = (math.radians(P.get("tail_x", 0)), 0, math.radians(P.get("wag", 0))); bpy.context.view_layer.update()

# ---------------- M3: Kontakttest Blume <-> Ohr ----------------
_FC = {}
def flower_contact(max_steps=10, step=0.003):
    """Blume darf das Ohr nie schneiden: BVH-Ueberlappung Blumen-Plaettchen vs. Ohr-Flaechen des Kopfes (ausgewertet, verformt).
    Bei Treffer wird die Blume schrittweise vom Ohr weg geschoben (im Kopfraum). Rueckgabe: Anzahl Schritte (0 = kein Kontakt)."""
    from mathutils.bvhtree import BVHTree
    fl = bpy.data.objects.get("flower"); fp = bpy.data.objects.get("c2_flowerplate"); head = bpy.data.objects["c2_head"]
    if fl is None or fp is None: return 0
    if "base" not in _FC:
        _FC["base"] = fl.location.copy(); gi = [head.vertex_groups[n].index for n in ("ear.L", "ear.R")]
        w = np.zeros(len(head.data.vertices))
        for v in head.data.vertices:
            for g in v.groups:
                if g.group in gi: w[v.index] = max(w[v.index], g.weight)
        _FC["earw"] = w
    fl.location = _FC["base"].copy(); dg = bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update()
    he = head.evaluated_get(dg); hm = he.to_mesh(); W = head.matrix_world
    hv = [W @ v.co for v in hm.vertices]; w = _FC["earw"]
    nW = len(w); ear_polys = [list(p.vertices) for p in hm.polygons if max(p.vertices) < nW and w[list(p.vertices)].mean() > 0.3]
    he.to_mesh_clear()
    if not ear_polys: return 0
    used = sorted({i for p in ear_polys for i in p}); remap = {i: k for k, i in enumerate(used)}
    ear_tree = BVHTree.FromPolygons([hv[i] for i in used], [[remap[i] for i in p] for p in ear_polys])
    ear_c = sum((hv[i] for i in used), Vector()) / len(used)
    n = 0
    for n in range(max_steps + 1):
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); fe = fp.evaluated_get(dg); fm = fe.to_mesh(); FW = fp.matrix_world
        fv = [FW @ v.co for v in fm.vertices]; fpol = [list(p.vertices) for p in fm.polygons]; fe.to_mesh_clear()
        if n == 0: _FC["dmin"] = min(ear_tree.find_nearest(v)[3] for v in fv[::7])   # kleinster Abstand Blume-Ohr (Protokoll)
        if not ear_tree.overlap(BVHTree.FromPolygons(fv, fpol)): return n
        if n == max_steps: return -1
        fc = sum(fv, Vector()) / len(fv); d_w = (fc - ear_c); d_w.z = 0 if abs(d_w.z) < 1e-6 else d_w.z
        d_l = (fl.parent.matrix_world.inverted().to_3x3() @ d_w).normalized() if fl.parent else d_w.normalized()
        fl.location = fl.location + d_l * step
    return n


if __name__ == "__main__":
    os.makedirs(N.OUT, exist_ok=True); mode = N.CLIPS[0]
    cam, setter, arm, body = build()
    if X.get("blend"): bpy.ops.wm.save_as_mainfile(filepath=X["blend"], copy=True)
    if mode == "stills": stills(cam, setter, arm)
    elif mode == "anim":
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import rig_anim; rig_anim.run(cam, setter, arm, body, sys.modules[__name__])
    elif mode == "jump":
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import rig_jump; rig_jump.run(cam, setter, arm, body, sys.modules[__name__])
    print("RIG_DONE")
