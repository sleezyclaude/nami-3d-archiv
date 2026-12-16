"""Nami-Vergleichstest A/B/C (Projekt B, 15.12.2026). Isoliert: liest nur die Test-Sprites (to-pc/namitest/spr), schreibt nur nach <out>.
A = 2D-Volumen-Karte (Tiefenkarte als Displace, Sprite-Wahl nach Kamerawinkel, kurze Ueberblendung)
B = 2,5D: aufgeblasenes Volumen aus der Front-Silhouette (echte Dicke, Kopf eigenes Volumen, verbunden), Front/Rueck-Projektion
C = stilisiertes 3D-Modell (eigene Datei nami3d_c.py, gleiche Buehne ueber build_stage())
Gleiches Set, gleiches Licht, gleiche Kameras fuer alle Varianten.
usage: blender -b --python nami3d.py -- <A|B> <out_dir> [clips=orbit,push,crane,static] [extra json]"""
import bpy, sys, os, math, json, time
import numpy as np
from mathutils import Vector, Matrix

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
VAR = ARGV[0] if ARGV else "A"; OUT = os.path.abspath(ARGV[1] if len(ARGV) > 1 else "out")
CLIPS = (ARGV[2] if len(ARGV) > 2 else "orbit,push,crane,static").split(",")
X = json.loads(ARGV[3]) if len(ARGV) > 3 else {}
SPR = X.get("spr", "C:/Users/mauri/Desktop/Claude/nami-transfer/to-pc/namitest/spr")
FPS = 30; H_NAMI = 0.55                        # Nami sitzend 0,55 m hoch (Sprite 840 px von 900)
PX = H_NAMI / 840.0; CARD = 900 * PX           # Karten-Kantenlaenge in m
ANCH = (0.5, 0.9124)                           # Fusspunkt im Sprite (aus F22-Meta, gleiches Rig)
META = json.load(open(os.path.join(SPR, "meta.json"))); NAMES = [m["name"] for m in META]
def idx(name): return NAMES.index(name) + 1

# ---------------------------------------------------------------- Buehne (fuer alle Varianten identisch)
def build_stage():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = X.get("res_pct", 50); sc.render.fps = FPS
    try: sc.eevee.taa_render_samples = X.get("samples", 24); sc.eevee.use_raytracing = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 8
    except Exception as e: print("eevee", e)
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = X.get("exposure", 0.5)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.40, 0.50, 0.85, 1); bg.inputs[1].default_value = 0.16
    def mat(name, col, rough=0.7, noise=None):
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
        if noise:   # leichte Struktur (Holzmaserung / Stoff), keine Bild-Texturen
            nt = m.node_tree; n = nt.nodes.new("ShaderNodeTexWave" if noise == "wood" else "ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 6 if noise == "wood" else 40
            cr = nt.nodes.new("ShaderNodeMix"); cr.data_type = "RGBA"; cr.inputs[0].default_value = 0.0
            nt.links.new(n.outputs["Fac"], cr.inputs[0]); cr.inputs[6].default_value = (*col, 1); cr.inputs[7].default_value = (col[0] * 0.75, col[1] * 0.75, col[2] * 0.75, 1)
            nt.links.new(cr.outputs[2], b.inputs["Base Color"])
        return m
    def box(name, loc, size, m):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name; o.scale = size
        bpy.ops.object.transform_apply(scale=True); bev = o.modifiers.new("b", "BEVEL"); bev.width = 0.01; bev.segments = 2; o.data.materials.append(m); return o
    box("floor", (0, 0.6, -0.01), (5, 5, 0.02), mat("floor_m", (0.32, 0.19, 0.11), 0.45, "wood"))
    box("wall_back", (0, 2.5, 1.2), (5, 0.05, 2.4), mat("wall_m", (0.42, 0.48, 0.62), 0.9))
    box("wall_left", (-1.6, 0.6, 1.2), (0.05, 4.0, 2.4), mat("wall2_m", (0.42, 0.48, 0.62), 0.9))
    box("bed_frame", (1.0, 1.95, 0.22), (1.5, 1.1, 0.44), mat("bed_m", (0.30, 0.17, 0.10), 0.5, "wood"))
    box("bed_blanket", (1.0, 1.92, 0.50), (1.52, 1.12, 0.14), mat("blanket_m", (0.42, 0.52, 0.78), 0.95, "cloth"))
    box("rug", (0.0, 0.1, 0.005), (1.4, 1.0, 0.01), mat("rug_m", (0.55, 0.24, 0.25), 0.95, "cloth"))
    box("nightstand", (-1.15, 2.1, 0.28), (0.45, 0.40, 0.56), mat("ns_m", (0.30, 0.17, 0.10), 0.5, "wood"))
    bpy.ops.mesh.primitive_cone_add(radius1=0.16, radius2=0.10, depth=0.18, location=(-1.15, 2.1, 0.80)); sh = bpy.context.active_object; sh.name = "lampshade"
    ms = bpy.data.materials.new("shade_m"); ms.use_nodes = True; e = ms.node_tree.nodes["Principled BSDF"]; e.inputs["Base Color"].default_value = (1.0, 0.85, 0.6, 1)
    e.inputs["Emission Color"].default_value = (1.0, 0.62, 0.30, 1); e.inputs["Emission Strength"].default_value = 3.0; sh.data.materials.append(ms)
    # Licht: Mond-Key (kalt), warme Praktikal-Lampe, blaue Fuellung, Rand von hinten
    def light(name, typ, loc, rot, en, col, **kw):
        d = bpy.data.lights.new(name, typ); d.energy = en; d.color = col
        for k, v in kw.items(): setattr(d, k, v)
        o = bpy.data.objects.new(name, d); o.location = loc; o.rotation_euler = rot; bpy.context.scene.collection.objects.link(o); return o
    light("moon", "SUN", (0, 0, 3), (math.radians(64), 0, math.radians(-140)), 2.4, (0.60, 0.70, 1.0), angle=math.radians(2))
    light("lamp", "POINT", (-1.15, 2.1, 0.80), (0, 0, 0), 60, (1.0, 0.62, 0.32), shadow_soft_size=0.08)
    light("fill", "AREA", (0.2, -2.2, 1.3), (math.radians(70), 0, 0), 80, (0.55, 0.65, 1.0), size=1.5)
    rim = light("rim", "SPOT", (0.7, 1.3, 1.1), (0, 0, 0), 300, (0.8, 0.85, 1.0), spot_size=math.radians(30), spot_blend=0.6)
    rim.rotation_euler = (Vector((0, 0, 0.3)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    cd = bpy.data.cameras.new("cam"); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36; cd.dof.use_dof = False
    cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    return cam

# ---------------------------------------------------------------- Kameras (identisch fuer alle Varianten)
FACE = Vector((0, 0, 0.40)); BODY = Vector((0, 0, 0.27))
def smooth(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def orbit(f):   # 6 s, 360 Grad auf Augenhoehe, beginnt frontal
    u = f / (6 * FPS); a = 2 * math.pi * u; r = 1.25
    return Vector((r * math.sin(a), -r * math.cos(a), 0.42)), BODY + Vector((0, 0, 0.03)), 35
def push(f):    # 2 s, Push-in aufs Gesicht, leicht 3/4
    s = smooth(f / (2 * FPS)); r = 1.9 - 1.1 * s; a = math.radians(18)
    return Vector((r * math.sin(a), -r * math.cos(a), 0.40 + 0.04 * s)), BODY.lerp(FACE, s), 35 + 10 * s
def crane(f):   # 3 s, Kran von oben herab auf Augenhoehe
    s = smooth(f / (3 * FPS)); a = math.radians(-12)
    r = 1.25 + 0.2 * s; z = 1.70 - 1.30 * s
    return Vector((r * math.sin(a), -r * math.cos(a), z)), BODY.lerp(FACE, s * 0.6), 30
STATIC_CAM = (Vector((0.0, -1.05, 0.40)), Vector((0, 0, 0.33)), 42)
def static_seq():   # Halbnahe: Kopfbewegung, Mimik, Sprechen (Sprite-Namen pro Bild)
    seq = []
    for i in range(15): seq += ["head_yaw_%02d" % i] * 3
    for n in ("head_tilt_10", "head_tilt_-10", "head_y_1", "head_y_-1"): seq += [n] * 8
    for n in ("expr_happy", "expr_joy", "expr_sneaky", "expr_shock", "expr_sleep", "expr_think", "expr_wow", "expr_alert", "expr_guilty"): seq += [n] * 10
    seq += ["talk_front_%02d" % i for i in range(60)] + ["talk_q34_%02d" % i for i in range(60)]
    return [s for s in seq if s in NAMES]
CLIPDEF = {"orbit": (orbit, 6 * FPS), "push": (push, 2 * FPS), "crane": (crane, 3 * FPS)}

def az_of(campos):   # Kamerawinkel um Nami, 0 = frontal (Nami schaut nach -y), + = Kamera auf +x-Seite
    return math.degrees(math.atan2(campos.x, -campos.y))
def sprite_for_az(az):   # A: Zeichnung nach Kamerawinkel. Keine sitzende Seitenansicht im Rig -> 3/4 0,7 bis 115 Grad, dann Rueckansicht
    a = abs(az); sd = X.get("q34_sign", "r") if az >= 0 else ("l" if X.get("q34_sign", "r") == "r" else "r")
    if a < 15: return "view_front"
    if a < 35: return "view_q34_%s0.3" % sd
    if a < 60: return "view_q34_%s0.5" % sd
    if a < 115: return "view_q34_%s0.7" % sd
    return "view_back"

def render_clip(name, frames, setter, cam):
    d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True); sc = bpy.context.scene; t0 = time.time()
    for f, (pos, look, lens, spr) in enumerate(frames):
        cam.location = pos; cam.rotation_euler = (look - pos).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
        setter(f, pos, spr); sc.frame_set(1)
        sc.render.filepath = os.path.join(d, "f_%04d.png" % (f + 1)); bpy.ops.render.render(write_still=True)
    dt = (time.time() - t0) / max(1, len(frames)); print("CLIP", name, len(frames), "s/Bild %.2f" % dt)
    return dt

def frames_for(clip):
    if clip == "static":
        pos, look, lens = STATIC_CAM; return [(pos, look, lens, s) for s in static_seq()]
    fn, n = CLIPDEF[clip]; return [(*fn(f), None) for f in range(n)]

STAGE = ("floor", "wall_back", "wall_left", "bed_frame", "bed_blanket", "rug", "nightstand", "lampshade")
def ortho_clip(setter, cam):
    """Silhouetten fuer die IoU-Messung: orthografisch, 900x900 wie die Sprites, ohne Set, transparenter Hintergrund."""
    sc = bpy.context.scene; d = os.path.join(OUT, "ortho"); os.makedirs(d, exist_ok=True)
    sc.render.resolution_x = sc.render.resolution_y = 900; sc.render.resolution_percentage = 100; sc.render.film_transparent = True
    for n in STAGE: bpy.data.objects[n].hide_render = True
    cam.data.type = "ORTHO"; cam.data.ortho_scale = CARD; zc = (ANCH[1] - 0.5) * CARD
    for name, az in (("front", 0), ("side", 90), ("back", 180), ("q34", 35)):
        a = math.radians(az); pos = Vector((3 * math.sin(a), -3 * math.cos(a), zc))
        cam.location = pos; cam.rotation_euler = (Vector((0, 0, zc)) - pos).to_track_quat("-Z", "Y").to_euler()
        setter(0, pos, None); sc.render.filepath = os.path.join(d, name + ".png"); bpy.ops.render.render(write_still=True)

def run(make_actor):
    cam = build_stage(); setter = make_actor(); times = {}
    for c in CLIPS:
        if c == "ortho": ortho_clip(setter, cam); continue
        times[c] = render_clip(c, frames_for(c), setter, cam)
    json.dump({"variant": VAR, "s_per_frame": times}, open(os.path.join(OUT, "times.json"), "w"), indent=1)

# ---------------------------------------------------------------- gemeinsames Nami-Material (Diffuse + Emission, wie F22)
def lit_material(name, use_normalmap):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    texA = nt.nodes.new("ShaderNodeTexImage"); texA.name = "albA"; texB = nt.nodes.new("ShaderNodeTexImage"); texB.name = "albB"
    nrm = nt.nodes.new("ShaderNodeTexImage"); nrm.name = "nrm"
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.name = "xfade"; mix.inputs[0].default_value = 0.0
    L(texA.outputs["Color"], mix.inputs[6]); L(texB.outputs["Color"], mix.inputs[7])
    amix = nt.nodes.new("ShaderNodeMix"); amix.data_type = "FLOAT"; amix.name = "afade"
    L(texA.outputs["Alpha"], amix.inputs[2]); L(texB.outputs["Alpha"], amix.inputs[3])
    hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.2; L(mix.outputs[2], hs.inputs["Color"])
    key = nt.nodes.new("ShaderNodeBsdfDiffuse"); L(hs.outputs["Color"], key.inputs["Color"])
    if use_normalmap:
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.space = "TANGENT"; nm.inputs["Strength"].default_value = X.get("nstr", 0.6)
        L(nrm.outputs["Color"], nm.inputs["Color"]); L(nm.outputs[0], key.inputs["Normal"])
    em = nt.nodes.new("ShaderNodeEmission"); L(hs.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = X.get("emit", 0.22)
    add = nt.nodes.new("ShaderNodeAddShader"); L(key.outputs[0], add.inputs[0]); L(em.outputs[0], add.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    L(amix.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(add.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs["Surface"])
    try: m.surface_render_method = "DITHERED"
    except Exception: pass
    return m

_IMG = {}
def img(kind, name, colorspace="sRGB"):
    ext = "png" if kind in ("nami", "depth") else "jpg"; p = os.path.join(SPR, "%s_%04d.%s" % (kind, idx(name), ext))
    if p not in _IMG:
        im = bpy.data.images.load(p, check_existing=True); im.colorspace_settings.name = colorspace; _IMG[p] = im
    return _IMG[p]

# ---------------------------------------------------------------- Variante A: Volumen-Karte, Sprite nach Winkel
def actor_A():
    n = X.get("grid", 260); bpy.ops.mesh.primitive_grid_add(x_subdivisions=n, y_subdivisions=n, size=CARD)
    card = bpy.context.active_object; card.name = "nami_card"
    # Fusspunkt in den Ursprung: Grid liegt in XY -> aufrichten (XZ), Anker nach unten
    for v in card.data.vertices: x, y, _ = v.co; v.co = Vector((x - (ANCH[0] - 0.5) * CARD, 0, y + (ANCH[1] - 0.5) * CARD))
    tex = bpy.data.textures.new("depthA", "IMAGE"); dsp = card.modifiers.new("vol", "DISPLACE"); dsp.texture = tex; dsp.texture_coords = "UV"
    dsp.direction = "Y"; dsp.strength = -X.get("depth", 0.06) * CARD / 0.589; dsp.mid_level = 0.0
    m = lit_material("nami_A", True); card.data.materials.append(m); nt = m.node_tree
    tA, tB, nrm, mix, amix = (nt.nodes[k] for k in ("albA", "albB", "nrm", "xfade", "afade"))
    state = {"cur": None, "prev": None, "since": 99}
    XF = X.get("xfade", 4)
    def setter(f, campos, spr):
        az = az_of(campos); want = spr or sprite_for_az(az)
        if f == 0: state.update(cur=want, prev=want, since=99)
        if want != state["cur"]: state.update(prev=state["cur"], cur=want, since=0)
        else: state["since"] += 1
        k = min(1.0, (state["since"] + 1) / (XF + 1)) if spr is None else 1.0
        tA.image = img("nami", state["prev"]); tB.image = img("nami", state["cur"]); mix.inputs[0].default_value = k; amix.inputs[0].default_value = k
        nrm.image = img("norm", state["cur"], "Non-Color"); tex.image = img("depth", state["cur"], "Non-Color")
        # Karte dreht nur um die Hochachse zur Kamera (Billboard), Rueckseite zeigt die Rueck-Zeichnung
        d = campos - Vector((0, 0, 0)); card.rotation_euler = (0, 0, math.atan2(d.x, -d.y))
    return setter

# ---------------------------------------------------------------- Variante B: aufgeblasenes Volumen aus der Silhouette
def load_b_mesh(npz):
    """Volumen aus prep_b.py (Pixelkoordinaten) -> Meter, Fusspunkt im Ursprung, Vorderseite nach -y."""
    D = np.load(npz); v = D["verts"]; q = D["quads"]; uv = D["uvs"]
    co = np.stack([(v[:, 0] / 900.0 - ANCH[0]) * CARD, v[:, 1] * PX, (ANCH[1] - v[:, 2] / 900.0) * CARD], 1)
    me = bpy.data.meshes.new("nami_vol"); me.from_pydata(co.tolist(), [], q.tolist()); me.validate(); me.update()
    uvl = me.uv_layers.new(name="UV"); li = np.zeros(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li)
    uvl.data.foreach_set("uv", uv[li].ravel())
    return me

def actor_B():
    me = load_b_mesh(X.get("b_npz", os.path.join(os.path.dirname(os.path.abspath(__file__)), "nami_b.npz"))); ob = bpy.data.objects.new("nami_vol", me); bpy.context.scene.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth = True
    sm = ob.modifiers.new("sm", "SMOOTH"); sm.factor = 0.5; sm.iterations = 4
    try: ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    except Exception: pass
    # Textur: Front-Zeichnung auf Flaechen, die nach vorn zeigen, Rueck-Zeichnung (gespiegelte UV) hinten, Ueberblendung nach Normale
    m = lit_material("nami_B", False); nt = m.node_tree; L = nt.links.new
    tA, tB, mix, amix = (nt.nodes[k] for k in ("albA", "albB", "xfade", "afade"))
    uvn = nt.nodes.new("ShaderNodeUVMap"); uvn.uv_map = "UV"; L(uvn.outputs[0], tA.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(uvn.outputs[0], sep.inputs[0])
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; L(sep.outputs[0], inv.inputs[1])
    com = nt.nodes.new("ShaderNodeCombineXYZ"); L(inv.outputs[0], com.inputs[0]); L(sep.outputs[1], com.inputs[1]); L(com.outputs[0], tB.inputs[0])
    geo = nt.nodes.new("ShaderNodeNewGeometry"); vt = nt.nodes.new("ShaderNodeVectorTransform"); vt.convert_from = "WORLD"; vt.convert_to = "OBJECT"; vt.vector_type = "NORMAL"
    L(geo.outputs["Normal"], vt.inputs[0]); sn = nt.nodes.new("ShaderNodeSeparateXYZ"); L(vt.outputs[0], sn.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.25; mr.inputs["From Max"].default_value = 0.25
    mr.interpolation_type = "SMOOTHSTEP"; L(sn.outputs["Y"], mr.inputs["Value"]); L(mr.outputs[0], mix.inputs[0])
    # Flanken: Zeichnung nur, wo die Flaeche zur Projektionsrichtung zeigt; sonst Fuell-Textur ohne Kontur
    here = os.path.dirname(os.path.abspath(__file__))
    def fillnode(nm_, uvsock):
        t_ = nt.nodes.new("ShaderNodeTexImage"); t_.image = bpy.data.images.load(os.path.join(here, "fill_%s.png" % nm_)); L(uvsock, t_.inputs[0]); return t_
    fF = fillnode("view_front", uvn.outputs[0]); fB = fillnode("view_back", com.outputs[0])
    def gate(lo, hi):
        g = nt.nodes.new("ShaderNodeMapRange"); g.inputs["From Min"].default_value = lo; g.inputs["From Max"].default_value = hi; g.interpolation_type = "SMOOTHSTEP"
        L(sn.outputs["Y"], g.inputs["Value"]); return g
    gF = gate(-0.30, -0.60); gB = gate(0.30, 0.60)
    def times(a_, b_):
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; L(a_, mm.inputs[0]); L(b_, mm.inputs[1]); return mm.outputs[0]
    gFa = times(gF.outputs[0], tA.outputs["Alpha"]); gBa = times(gB.outputs[0], tB.outputs["Alpha"])   # Zeichnung nur, wo sie existiert
    mF = nt.nodes.new("ShaderNodeMix"); mF.data_type = "RGBA"; L(gFa, mF.inputs[0]); L(fF.outputs["Color"], mF.inputs[6]); L(tA.outputs["Color"], mF.inputs[7])
    mB = nt.nodes.new("ShaderNodeMix"); mB.data_type = "RGBA"; L(gBa, mB.inputs[0]); L(fB.outputs["Color"], mB.inputs[6]); L(tB.outputs["Color"], mB.inputs[7])
    L(mF.outputs[2], mix.inputs[6]); L(mB.outputs[2], mix.inputs[7])
    for s in list(amix.inputs[0].links): nt.links.remove(s)
    amix.inputs[0].default_value = 0.0; amix.inputs[2].default_value = 1.0; amix.inputs[3].default_value = 1.0
    for l in list(amix.inputs[2].links) + list(amix.inputs[3].links): nt.links.remove(l)
    ob.data.materials.append(m); tB.image = img("nami", "view_back"); tA.image = img("nami", "view_front")
    # Kontur auf dem Volumen: invertierte Huelle in Tusche (#241726), nur sichtbar an der echten Silhouette
    ink = bpy.data.materials.new("ink"); ink.use_nodes = True; nt2 = ink.node_tree; nt2.nodes.clear()
    o2 = nt2.nodes.new("ShaderNodeOutputMaterial"); e2 = nt2.nodes.new("ShaderNodeEmission"); e2.inputs[0].default_value = (0.018, 0.009, 0.020, 1)
    nt2.links.new(e2.outputs[0], o2.inputs[0]); ink.use_backface_culling = True
    ob.data.materials.append(ink); so = ob.modifiers.new("hull", "SOLIDIFY"); so.thickness = X.get("hull", 0.006); so.offset = 1; so.use_flip_normals = True; so.material_offset = 1
    def setter(f, campos, spr):
        tA.image = img("nami", spr or "view_front")
    return setter

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    run({"A": actor_A, "B": actor_B}[VAR])
    print("NAMI3D_DONE", VAR)
