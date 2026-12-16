"""Variante C: stilisiertes 3D-Modell von Nami, per Skript gebaut (Projekt B, 15.12.2026). Gleiche Buehne/Kameras wie nami3d.py.
Proportionen aus view_front (gemessen in px, 840 px = 0,55 m). Toon-Shader mit 3 Toenen, Inverted-Hull-Kontur #241726.
"Rig": Objekt-Hierarchie (Kopf-Gelenk mit Yaw/Neigung/Nicken, Kiefer, Lider, Ohren, Rute). Ausdruecke als Teil-Transformationen.
usage: blender -b --python nami3d_c.py -- C <out_dir> [clips] [extra json]"""
import bpy, sys, os, math
from mathutils import Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nami3d as N

PX = N.PX
def zpx(y): return (882 - y) * PX          # Sprite-y (px) -> Hoehe ueber Boden (m)
def xpx(x): return (x - 450) * PX          # Sprite-x (px) -> Welt-x (m); Bild links = -x (Nami-Blume)
def hexc(h): h = h.lstrip("#"); return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4))
COL = {k: hexc(v) for k, v in dict(fur="#f59a45", furSh="#d9773a", cream="#fff4e2", teal="#1fb0a0", pink="#ff6fa5", petal="#ffd23f",
                                       ink="#241726", eye="#6b3a1e", white="#ffffff", blush="#ffb3c7", mouth="#7a2030", tongue="#ff7a8a", inner="#ffc9a8").items()}
MATS = {}
def toon(name, base, shade=None, emit=0.18):
    """3 Toene: Schatten (shade), Grundfarbe, Licht (+12 %). Diffuse -> Shader-to-RGB -> Konstanten-Rampe, plus Grundleuchten."""
    if name in MATS: return MATS[name]
    shade = shade or tuple(c * 0.72 for c in base); hi = tuple(min(1, c * 1.12) for c in base)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial"); d = nt.nodes.new("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (1, 1, 1, 1)
    s2r = nt.nodes.new("ShaderNodeShaderToRGB"); L(d.outputs[0], s2r.inputs[0])
    bw = nt.nodes.new("ShaderNodeRGBToBW"); L(s2r.outputs[0], bw.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = "CONSTANT"; L(bw.outputs[0], cr.inputs[0])
    e = cr.color_ramp.elements; e[0].position = 0.0; e[0].color = (*shade, 1); e[1].position = 0.10; e[1].color = (*base, 1)
    e3 = e.new(0.55); e3.color = (*hi, 1)
    em = nt.nodes.new("ShaderNodeEmission"); L(cr.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.0
    # Toene leben von der Szene: Rampe skaliert mit der Lichtmenge (sonst wirkt die Figur aufgeklebt): mischen 70 % Toon, 30 % echtes Licht
    d2 = nt.nodes.new("ShaderNodeBsdfDiffuse"); d2.inputs[0].default_value = (*base, 1)
    mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.35; L(em.outputs[0], mx.inputs[1]); L(d2.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs[0]); MATS[name] = m; return m
def ink_mat():
    if "ink" in MATS: return MATS["ink"]
    m = bpy.data.materials.new("ink"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*COL["ink"], 1)
    nt.links.new(e.outputs[0], o.inputs[0]); m.use_backface_culling = True; MATS["ink"] = m; return m

PARTS = []
def part(name, kind, loc, scale, mat, parent=None, rot=(0, 0, 0), outline=0.0045, seg=32):
    if kind == "sphere": bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1)
    elif kind == "cyl": bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=1, depth=2)
    elif kind == "cone": bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=1, radius2=0.0, depth=2)
    elif kind == "torus": bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=scale[3] if len(scale) > 3 else 0.4, major_segments=seg, minor_segments=12)
    o = bpy.context.active_object; o.name = name; o.scale = scale[:3]; o.rotation_euler = rot; o.location = loc
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(mat)
    if outline > 0:
        o.data.materials.append(ink_mat()); so = o.modifiers.new("hull", "SOLIDIFY"); so.thickness = outline; so.offset = 1; so.use_flip_normals = True; so.material_offset = 1
        so.use_rim = False
    if parent:
        mw = o.matrix_world.copy(); o.parent = parent; o.matrix_world = mw
    PARTS.append(o); return o
def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None); o.location = loc; bpy.context.scene.collection.objects.link(o)
    if parent: mw = o.matrix_world.copy(); o.parent = parent; o.matrix_world = mw
    return o

def build_nami():
    fur = toon("fur", COL["fur"], COL["furSh"]); cream = toon("cream", COL["cream"], tuple(c * 0.85 for c in COL["cream"]))
    teal = toon("teal", COL["teal"]); pink = toon("pink", COL["pink"]); petal = toon("petal", COL["petal"])
    eye = toon("eye", COL["eye"], emit=0.3); white = toon("white", COL["white"], COL["white"]); blush = toon("blush", COL["blush"], COL["blush"])
    mouth = toon("mouth", COL["mouth"]); tongue = toon("tongue", COL["tongue"]); inner = toon("inner", COL["inner"]); inkm = toon("inkface", COL["ink"], COL["ink"])
    R = {}
    root = empty("nami_root", (0, 0, 0)); R["root"] = root
    # Koerper (sitzend), Brust-Creme, Hinterbacken, Vorderbeine, Pfoten
    part("body", "sphere", (0, 0.03, zpx(700)), (xpx(614) * 0.95, 0.13, (zpx(560) - zpx(880)) / 2), fur, root, rot=(math.radians(-8), 0, 0))
    part("chest", "sphere", (0, -0.075, zpx(690)), (0.075, 0.05, 0.10), cream, root, outline=0.0)
    for s in (-1, 1):
        part("haunch_%d" % s, "sphere", (s * 0.095, 0.035, zpx(810)), (0.065, 0.10, 0.068), fur, root)
        part("hindpaw_%d" % s, "sphere", (s * 0.125, -0.055, 0.016), (0.034, 0.05, 0.018), cream, root)
        part("leg_%d" % s, "cyl", (s * 0.036, -0.078, zpx(800)), (0.026, 0.026, (zpx(700) - 0.0) / 2 * 0.95), cream, root)
        part("frontpaw_%d" % s, "sphere", (s * 0.038, -0.088, 0.016), (0.032, 0.040, 0.019), cream, root)
    # Ringelrute rechts hinten (Bild rechts), Creme innen
    tail = empty("tail_root", (0.10, 0.08, zpx(700)), root); R["tail"] = tail
    part("tail", "torus", (0.135, 0.10, zpx(625)), (0.048, 0.048, 0.048, 0.48), fur, tail, rot=(math.radians(80), 0, math.radians(-25)))
    part("tail_in", "sphere", (0.135, 0.095, zpx(625)), (0.025, 0.012, 0.025), cream, tail, rot=(0, 0, math.radians(-25)), outline=0.0)
    # Halstuch: Ring + Dreieck mit weissem Pfotenabdruck
    part("scarf_ring", "torus", (0, 0.0, zpx(550)), (0.085, 0.075, 0.085, 0.16), teal, root, rot=(0, 0, 0))
    part("scarf_tri", "cone", (0, -0.094, zpx(595)), (0.085, 0.018, 0.062), teal, root, rot=(math.radians(180), 0, 0), seg=3)
    for (dx, dz, r) in ((0, -0.006, 0.010), (-0.012, 0.008, 0.005), (0.0, 0.013, 0.005), (0.012, 0.008, 0.005)):
        part("paw_dot", "sphere", (dx, -0.114, zpx(580) + dz), (r, 0.003, r), white, root, outline=0.0, seg=12)
    # Kopf-Gelenk am Hals: Yaw / Neigung / Nicken
    neck = empty("neck", (0, 0.0, zpx(540)), root); R["neck"] = neck
    part("head", "sphere", (0, 0.0, zpx(300)), (0.135, 0.120, 0.115), fur, neck)
    part("cheeks", "sphere", (0, -0.01, zpx(390)), (0.155, 0.105, 0.065), fur, neck)
    part("mask", "sphere", (0, -0.062, zpx(425)), (0.100, 0.070, 0.055), cream, neck, outline=0.0)   # Urajiro: Creme-Maske Wangen/Schnauze
    part("muzzle", "sphere", (0, -0.105, zpx(445)), (0.050, 0.045, 0.035), cream, neck)
    part("nose", "sphere", (0, -0.146, zpx(442)), (0.012, 0.008, 0.008), inkm, neck, outline=0.0, seg=16)
    jaw = empty("jaw", (0, -0.10, zpx(450)), neck); R["jaw"] = jaw
    part("mouth", "sphere", (0, -0.136, zpx(472)), (0.026, 0.012, 0.018), mouth, jaw, outline=0.0, seg=16)
    part("tongue", "sphere", (0, -0.140, zpx(480)), (0.016, 0.009, 0.009), tongue, jaw, outline=0.0, seg=16)
    R["mouth"] = [o for o in PARTS if o.name.startswith(("mouth", "tongue"))]
    for s in (-1, 1):
        ex, ez = s * 0.056, zpx(330)
        e_ = part("eye_%d" % s, "sphere", (ex, -0.100, ez), (0.040, 0.018, 0.046), eye, neck, outline=0.004)
        part("iris_%d" % s, "sphere", (ex, -0.113, ez - 0.010), (0.026, 0.008, 0.026), toon("iris", hexc("#a4612c"), hexc("#8a4f22")), neck, outline=0.0, seg=16)
        part("glint_%d" % s, "sphere", (ex - 0.013, -0.121, ez + 0.016), (0.013, 0.004, 0.013), white, neck, outline=0.0, seg=12)
        lid = empty("lid_%d" % s, (ex, -0.103, ez + 0.034), neck)
        part("lidm_%d" % s, "sphere", (ex, -0.101, ez), (0.033, 0.016, 0.037), fur, lid, outline=0.0)
        R["lid_%d" % s] = lid; R["lidm_%d" % s] = PARTS[-1]; PARTS[-1]["base"] = list(PARTS[-1].location)
        part("brow_%d" % s, "sphere", (s * 0.045, -0.098, zpx(270)), (0.014, 0.006, 0.009), cream, neck, outline=0.0, seg=12)   # Maro-Brauen
        R["brow_%d" % s] = PARTS[-1]
        part("blush_%d" % s, "sphere", (s * 0.092, -0.080, zpx(405)), (0.022, 0.006, 0.012), blush, neck, outline=0.0, seg=16)
    # Ohren: links (Bild links, -x) aufrecht mit Blume, rechts (+x) Knick-Ohr
    earL = empty("ear_L", (xpx(300), 0.01, zpx(165)), neck); R["earL"] = earL
    part("earL", "cone", (xpx(292), 0.01, zpx(110)), (0.042, 0.018, 0.060), fur, earL, rot=(0, math.radians(-12), 0))
    part("earL_in", "cone", (xpx(294), -0.004, zpx(118)), (0.026, 0.006, 0.040), inner, earL, rot=(0, math.radians(-12), 0), outline=0.0)
    earR = empty("ear_R", (xpx(610), 0.01, zpx(165)), neck); R["earR"] = earR
    part("earR", "cone", (xpx(612), 0.01, zpx(130)), (0.044, 0.018, 0.040), fur, earR, rot=(0, math.radians(10), 0))
    part("earR_tip", "cone", (xpx(640), -0.012, zpx(118)), (0.030, 0.014, 0.028), fur, earR, rot=(math.radians(-150), math.radians(-30), 0))   # geknickte Spitze nach vorn
    fl = empty("flower", (xpx(300), -0.03, zpx(170)), neck)
    for k in range(5):
        a = 2 * math.pi * k / 5
        part("petal%d" % k, "sphere", (xpx(300) + 0.019 * math.cos(a), -0.05, zpx(170) + 0.019 * math.sin(a)), (0.016, 0.007, 0.016), pink, fl, outline=0.0025, seg=16)
    part("petal_c", "sphere", (xpx(300), -0.058, zpx(170)), (0.009, 0.005, 0.009), petal, fl, outline=0.002, seg=12)
    return R

# ---------------------------------------------------------------- Ausdruecke / Zustaende
EXPR = {  # lid: 0 offen .. 1 zu; brow: Winkel (Grad); eye: Skalierung; mouth: Oeffnung 0..1
    "happy": dict(lid=0.0, brow=0, eye=1.0, mouth=0.35), "joy": dict(lid=0.72, brow=8, eye=1.0, mouth=0.8),
    "sneaky": dict(lid=0.45, brow=-18, eye=1.0, mouth=0.15), "shock": dict(lid=0.0, brow=15, eye=1.25, mouth=0.6),
    "sleep": dict(lid=1.0, brow=0, eye=1.0, mouth=0.0), "think": dict(lid=0.25, brow=12, eye=1.0, mouth=0.1),
    "wow": dict(lid=0.0, brow=12, eye=1.15, mouth=0.9), "alert": dict(lid=0.0, brow=6, eye=1.08, mouth=0.2), "guilty": dict(lid=0.35, brow=-14, eye=0.95, mouth=0.05)}
def state_for(spr):
    st = dict(yaw=0.0, tilt=0.0, nod=0.0, **EXPR["happy"])
    if not spr: return st
    m = N.META[N.idx(spr)]["opts"] if spr in N.NAMES else {}
    if spr.startswith("expr_"): st.update(EXPR.get(spr[5:], EXPR["happy"]))
    st["yaw"] = m.get("yaw", 0.0); st["tilt"] = m.get("tilt", 0.0); st["nod"] = m.get("headY", 0.0)
    if spr.startswith("talk_"): st["mouth"] = m.get("mouth", 0.0)
    return st
def apply(R, st):
    R["neck"].rotation_euler = Euler((math.radians(-8 * st["nod"]), math.radians(st["tilt"]), st["yaw"] * 0.9))
    R["jaw"].rotation_euler = Euler((math.radians(-14 * st["mouth"]), 0, 0))
    for o in R["mouth"]: o.scale = (1, 1, 0.25 + 1.6 * st["mouth"])
    for s in (-1, 1):
        lm = R["lidm_%d" % s]; lm.hide_render = st["lid"] <= 0.02
        b_ = lm["base"]; lm.location = (b_[0], b_[1], b_[2] + (1 - st["lid"]) * 0.068)   # Lid (Fellkugel) schiebt sich von oben uebers Auge
        R["brow_%d" % s].rotation_euler = Euler((0, math.radians(-s * st["brow"]), 0))
        for n in ("eye_%d" % s, "iris_%d" % s, "glint_%d" % s):
            o = bpy.data.objects[n]; o.scale = (st["eye"],) * 3
    R["earL"].rotation_euler = Euler((0, math.radians(-6 * st["nod"]), 0))

def actor_C():
    R = build_nami()
    def setter(f, campos, spr):
        st = state_for(spr)
        if spr is None: R["tail"].rotation_euler = Euler((0, 0, 0.25 * math.sin(f / N.FPS * 2 * math.pi * 1.5)))   # Rute wedelt
        apply(R, st)
    return setter

if __name__ == "__main__":
    os.makedirs(N.OUT, exist_ok=True); N.run(actor_C); print("NAMI3D_DONE C")
