# NAMI-BLENDER-PIPELINE: eine Szene aus Szenen-Datei + Nami-Sprites rendern (13.12.2026)
# Aufruf (PC):    blender.exe -b --python render_shot.py -- <spec.json> <spriteDir> <outDir> [params.json]
# Aufruf (Cloud): ~/bvenv/bin/python render_shot.py <spec.json> <spriteDir> <outDir> [params.json]
# params: frames [a,b] (1-basiert) | stills [f,...] | res_pct | samples | gpu | engine | fstop | look | video | haze | grass | glen
import bpy, sys, os, json, math, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import importlib, world_garden, nami_actor
importlib.reload(world_garden); importlib.reload(nami_actor)
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
SPEC = json.load(open(ARGS[0])); SPR = ARGS[1]; OUT = ARGS[2]
P = json.load(open(ARGS[3])) if len(ARGS) > 3 else {}
os.makedirs(OUT, exist_ok=True)
META = json.load(open(os.path.join(SPR, "meta.json")))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; FPS = SPEC["fps"]; NF = len(META)
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = NF

# ---------- world ----------
W = world_garden.build({"grass": P.get("grass", 140000), "glen": P.get("glen", 0.06), "grad": 0.4, "grand": 0.0})
sun_el, sun_az = SPEC["sun"]["elevation"], SPEC["sun"]["azimuth"]
sun_dir = Vector((math.cos(math.radians(sun_el)) * math.sin(math.radians(sun_az)), math.cos(math.radians(sun_el)) * math.cos(math.radians(sun_az)), math.sin(math.radians(sun_el))))
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; nt.nodes.clear()
sky = nt.nodes.new("ShaderNodeTexSky")
for t in ("MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "NISHITA", "HOSEK_WILKIE"):
    try: sky.sky_type = t; break
    except Exception: pass
try: sky.sun_elevation = math.radians(sun_el); sky.sun_rotation = math.radians(sun_az + 180); sky.air_density = 1.4; sky.dust_density = 3.0
except Exception as e: print("sky", e)
try: sky.sun_disc = False   # the sun lamp is the only sun; a sky-texture sun disc is shadowed by Nami's shadow card -> seam on her
except Exception as e: print("sun_disc", e)
bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs[1].default_value = P.get("sky_str", 0.35); wo = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(sky.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], wo.inputs[0])
bpy.ops.object.light_add(type="SUN"); sun = bpy.context.active_object; sun.data.energy = SPEC["sun"]["strength"]; sun.data.angle = math.radians(1.5); sun.data.color = (1.0, 0.76, 0.52)
sun.rotation_euler = (-sun_dir).to_track_quat("-Z", "Y").to_euler()
if P.get("haze", 0.004 if "EEVEE" in P.get("engine", "CYCLES") else 0.010) > 0:   # thin volume: atmospheric perspective + sun shafts through the trees
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 8, 5)); hz = bpy.context.active_object; hz.name = "haze"; hz.scale = (60, 60, 10)
    hm = bpy.data.materials.new("haze"); hm.use_nodes = True; n2 = hm.node_tree; n2.nodes.remove(n2.nodes["Principled BSDF"])
    pv = n2.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = P.get("haze", 0.004 if "EEVEE" in P.get("engine", "CYCLES") else 0.010); pv.inputs["Color"].default_value = (0.9, 0.85, 0.95, 1)
    n2.links.new(pv.outputs[0], n2.nodes["Material Output"].inputs["Volume"]); hz.data.materials.append(hm)

# ---------- Nami ----------
# variants (directive 12:28): A0 original unlit | A flat card lit | B subtle normal map | C 2.5D layers | D layers + normal map
VAR = {"A0": {"flat": 1, "nstr": 0.0}, "A": {"nstr": 0.0, "rim": 0.8}, "B": {"nstr": 0.35}, "C": {"layers": 1, "nstr": 0.0, "rim": 0.8}, "D": {"layers": 1, "nstr": 0.35}}
for k_, v_ in VAR.get(P.get("variant", ""), {}).items(): P.setdefault(k_, v_)
NA = nami_actor.build(META, SPR, SPEC, sun_dir, {"gain": P.get("gain", 1.0), "emit": P.get("emit", 0.12), "rim": P.get("rim", 1.6), "nstr": P.get("nstr", 0.55),
                                                "contact": P.get("contact", 0.85), "belly": P.get("belly", 0.45), "fill": P.get("fill", 0.0), "dbg": P.get("dbg"), "flat": P.get("flat"), "layers": P.get("layers"), "ldepth": P.get("ldepth", 0.055), "lift": P.get("lift", 0.003), "contact_w": P.get("contact_w", 0.13), "contact_h": P.get("contact_h", 0.07)})

# ---------- shadow fix: the sun's shadow card must not shadow Nami herself ----------
# Sun A lights the world (incl. the shadow card's shadow on the ground), Sun B lights ONLY Nami and is blocked by
# everything except the shadow card. Without this the shadow card darkens half of her (vertical seam, test 13.12.).
def split_sun():
    card, caster = NA["card"], NA["caster"]
    world_rx = bpy.data.collections.new("sunA_receivers"); blockB = bpy.data.collections.new("sunB_blockers")
    for o in list(sc.objects):
        if o.type != "MESH": continue
        NAMI = [card] + list(NA["layers"].values())
        if o not in NAMI: world_rx.objects.link(o)
        if o not in NAMI + [caster]: blockB.objects.link(o)
    sunB = sun.copy(); sunB.data = sun.data.copy(); sunB.name = "sun_nami"; sc.collection.objects.link(sunB)
    try:
        sun.light_linking.receiver_collection = world_rx
        sunB.light_linking.receiver_collection = NA["collection"]; sunB.light_linking.blocker_collection = blockB
        print("SUN_SPLIT ok")
    except Exception as e: print("SUN_SPLIT_FAIL", e)
    return sunB
# (called after the foreground objects exist, so they block Sun B too)

# ---------- foreground + atmosphere (fx) ----------
def tuft(x, y, h, n=26, seed=0, col=(0.11, 0.24, 0.07)):
    """tall grass clump as real geometry (thin curved blades) for foreground wipes"""
    import bmesh
    rnd = random.Random(seed); me = bpy.data.meshes.new("tuft"); bm = bmesh.new()
    for i in range(n):
        a = rnd.random() * 6.283; r = rnd.random() * 0.06; bx, by = x + math.cos(a) * r, y + math.sin(a) * r
        L = h * (0.6 + 0.4 * rnd.random()); lean = (rnd.random() - 0.5) * 0.5; w = 0.006 + 0.004 * rnd.random(); d = rnd.random() * 6.283
        prev = None
        for k in range(6):
            u = k / 5; cx = bx + math.cos(d) * lean * u * u * L; cy = by + math.sin(d) * lean * u * u * L; z = L * u; ww = w * (1 - u * 0.9)
            v1 = bm.verts.new((cx - ww * math.sin(d), cy + ww * math.cos(d), z)); v2 = bm.verts.new((cx + ww * math.sin(d), cy - ww * math.cos(d), z))
            if prev: bm.faces.new((prev[0], prev[1], v2, v1))
            prev = (v1, v2)
    bm.to_mesh(me); bm.free()
    me.transform(__import__("mathutils").Matrix.Translation((-x, -y, 0)))
    o = bpy.data.objects.new("tuft", me); o.location = (x, y, 0); o["cx"], o["cy"] = x, y; sc.collection.objects.link(o)
    m = bpy.data.materials.get("tuftmat")
    if not m:
        m = bpy.data.materials.new("tuftmat"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = 0.6
    o.data.materials.append(m); return o
FG = P.get("fg", [])
if not FG:   # default foreground for garden_test: shot 1 wipes (between the tracking camera and the path), shot 3 clump
    rnd = random.Random(11)
    for i in range(16):
        y = -0.6 + i * 0.24 + rnd.random() * 0.1; x = world_garden.path_x(y) + 0.95 + rnd.random() * 0.35
        tuft(x, y, 0.12 + rnd.random() * 0.10, seed=i)   # low: overlaps legs/body, never wipes across her face (test 13.12.: frames 56-66)
    for (dx, dy, h) in ((-0.35, 1.9, 0.5), (0.5, 2.6, 0.35)):
        f = META[-1]["foot"]; tuft(f[0] + dx, f[1] + dy, h, n=40, seed=99 + int(h * 100))
# pollen: tiny warm specks around Nami, in front of and behind her, drifting
if P.get("pollen", 1):
    f = META[len(META) // 2]["foot"]
    bpy.ops.mesh.primitive_cube_add(size=1, location=(f[0], f[1] + 0.6, 0.6)); em = bpy.context.active_object; em.name = "pollen_emitter"; em.scale = (2.4, 3.6, 1.0)
    em.show_instancer_for_render = False
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1, location=(0, 0, -30)); sp = bpy.context.active_object; sp.name = "pollen"
    pm = bpy.data.materials.new("pollen"); pm.use_nodes = True; pn = pm.node_tree; pn.nodes.clear(); e = pn.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (1.0, 0.85, 0.55, 1); e.inputs[1].default_value = 2.0
    o_ = pn.nodes.new("ShaderNodeOutputMaterial"); pn.links.new(e.outputs[0], o_.inputs[0]); sp.data.materials.append(pm)
    ps = em.modifiers.new("pollen", "PARTICLE_SYSTEM").particle_system; s = ps.settings
    s.count = P.get("pollen_n", 220); s.frame_start = -200; s.frame_end = 1; s.lifetime = 1000; s.emit_from = "VOLUME"; s.physics_type = "NEWTON"; s.normal_factor = 0
    s.effector_weights.gravity = 0; s.brownian_factor = 0.08; s.render_type = "OBJECT"; s.instance_object = sp; s.particle_size = 0.0022; s.size_random = 0.6
    s.drag_factor = 0.4

# ---------- the world reacts to Nami (directive 12:28) ----------
DUST = []
# 1) path-edge tufts she brushes past: they lean away while a paw is close and spring back (damped)
REACT = []
if P.get("react", 1):
    rnd = random.Random(5)
    for i in range(22):
        y = META[0]["foot"][1] + i * 0.12; side = -1 if i % 2 else 1
        x = world_garden.path_x(y) + side * (0.20 + rnd.random() * 0.08)
        REACT.append(tuft(x, y, 0.10 + rnd.random() * 0.08, n=14, seed=300 + i))
    bend = {id(o): 0.0 for o in REACT}; vel = {id(o): 0.0 for o in REACT}
    for m in META:
        fr = m["f"] + 1; foot = Vector(m["foot"])
        for o in REACT:
            # tuft verts are in world space around (x,y); rotate around its own base via origin at the clump centre
            d = (Vector((o["cx"], o["cy"], 0)) - Vector((foot.x, foot.y, 0)))
            push = max(0.0, 1.0 - d.length / 0.30) if d.length > 1e-6 else 0.0
            target = 0.45 * push
            v = vel[id(o)] + (target - bend[id(o)]) * 0.35; v *= 0.72; vel[id(o)] = v; bend[id(o)] += v
            ax = Vector((-d.y, d.x, 0)).normalized() if d.length > 1e-6 else Vector((1, 0, 0))
            o.rotation_mode = "AXIS_ANGLE"; o.rotation_axis_angle = (bend[id(o)], ax.x, ax.y, 0.0)
            o.keyframe_insert("rotation_axis_angle", frame=fr)
# 2) dust puffs where a paw touches down (lift > 1.5 cm in the previous frames -> 0 now)
if P.get("dust", 1):
    dm = bpy.data.materials.new("dust"); dm.use_nodes = True; dn = dm.node_tree; dn.nodes.clear(); DL = dn.links.new
    tc = dn.nodes.new("ShaderNodeTexCoord"); s2 = dn.nodes.new("ShaderNodeVectorMath"); s2.operation = "SCALE"; s2.inputs["Scale"].default_value = 2.0; DL(tc.outputs["Object"], s2.inputs[0])
    gr = dn.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"; DL(s2.outputs[0], gr.inputs["Vector"])
    nz = dn.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0; DL(tc.outputs["Object"], nz.inputs["Vector"])
    mm = dn.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; DL(gr.outputs["Fac"], mm.inputs[0]); DL(nz.outputs["Fac"], mm.inputs[1])
    at = dn.nodes.new("ShaderNodeAttribute"); at.attribute_type = "OBJECT"; at.attribute_name = "op"
    m2 = dn.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = P.get("dust", 1) * 0.9; DL(mm.outputs[0], m2.inputs[0])
    m3 = dn.nodes.new("ShaderNodeMath"); m3.operation = "MULTIPLY"; DL(m2.outputs[0], m3.inputs[0]); DL(at.outputs["Fac"], m3.inputs[1])
    df = dn.nodes.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (0.42, 0.33, 0.24, 1)
    tr = dn.nodes.new("ShaderNodeBsdfTransparent"); mx = dn.nodes.new("ShaderNodeMixShader"); oo = dn.nodes.new("ShaderNodeOutputMaterial")
    DL(m3.outputs[0], mx.inputs[0]); DL(tr.outputs[0], mx.inputs[1]); DL(df.outputs[0], mx.inputs[2]); DL(mx.outputs[0], oo.inputs["Surface"])
    prev = {}; puffs = 0
    for m in META:
        fr = m["f"] + 1; foot = Vector(m["foot"])
        for name in ("fF", "fH", "nF", "nH"):
            a = m["anch"].get(name)
            if a is None or m["view"] != "side": prev[name] = 0; continue
            if prev.get(name, 0) > 0.012 and a[2] < 0.002 and puffs < 40:
                # world position of the paw on the ground (same mapping as the contact decals)
                cam = Vector(m["cam"]["pos"]); dv = cam - foot; yaw = math.atan2(dv.y, dv.x) + math.pi / 2
                right = Vector((math.cos(yaw), math.sin(yaw), 0)); cw = m["card_m"][0]; au = m["anchor"][0]
                p = foot + right * ((a[0] - au) * cw)
                bpy.ops.mesh.primitive_plane_add(size=1, location=(p.x, p.y, 0.025)); o = bpy.context.active_object; o.name = "dust"; o.data.materials.append(dm)
                o.visible_shadow = False; DUST.append(o)
                o["op"] = 0.0; o.scale = (0.02, 0.02, 1); o.keyframe_insert('["op"]', frame=fr - 1); o.keyframe_insert("scale", frame=fr - 1)
                o["op"] = 1.0; o.keyframe_insert('["op"]', frame=fr + 1)
                o["op"] = 0.0; o.scale = (0.16, 0.09, 1); o.location.z = 0.045; o.keyframe_insert('["op"]', frame=fr + 14); o.keyframe_insert("scale", frame=fr + 14); o.keyframe_insert("location", frame=fr + 14)
                o.location.z = 0.025; o.keyframe_insert("location", frame=fr - 1)
                puffs += 1
            prev[name] = a[2]
    print("DUST puffs", puffs)

SUN_B = split_sun() if not P.get("nosplit") else None
if P.get("nocaster"): NA["caster"].hide_render = True
if P.get("nocard"): NA["card"].hide_render = True
if P.get("showcaster"):
    for k in ("visible_camera", "visible_diffuse"): setattr(NA["caster"], k, True)

# ---------- camera from the sprite meta (same numbers the sprites were drawn for) ----------
bpy.ops.object.camera_add(); cam = bpy.context.active_object; sc.camera = cam
cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = P.get("fstop", 4.0)
for m in META:
    fr = m["f"] + 1; pos = Vector(m["cam"]["pos"]); look = Vector(m["cam"]["look"]); foot = Vector(m["foot"])
    cam.location = pos; cam.rotation_euler = (look - pos).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = m["cam"]["lens"]
    cam.data.dof.focus_distance = (foot + Vector((0, 0, 0.22)) - pos).length
    cam.keyframe_insert("location", frame=fr); cam.keyframe_insert("rotation_euler", frame=fr); cam.data.keyframe_insert("lens", frame=fr); cam.data.dof.keyframe_insert("focus_distance", frame=fr)
for o in DUST:   # dust cards face the camera
    c_ = o.constraints.new("TRACK_TO"); c_.target = cam; c_.track_axis = "TRACK_Z"; c_.up_axis = "UP_Y"
if NA["fill"]:   # bounce board beside the camera, aimed at Nami (lights only her)
    NA["fill"].parent = cam; NA["fill"].location = (-0.6, 0.5, 0.2)

# ---------- render settings ----------
r = sc.render; r.engine = P.get("engine", "CYCLES"); r.resolution_x, r.resolution_y = SPEC["res"]; r.resolution_percentage = P.get("res_pct", 100)
r.use_motion_blur = P.get("mblur", True); r.motion_blur_shutter = 0.4
sc.cycles.device = "CPU"
if P.get("gpu"):
    cp = bpy.context.preferences.addons["cycles"].preferences
    for be in ("OPTIX", "CUDA", "HIP", "METAL"):
        try: cp.compute_device_type = be; cp.get_devices(); break
        except Exception: pass
    for d in cp.devices: d.use = (d.type != "CPU")
    sc.cycles.device = "GPU"; print("GPU backend", cp.compute_device_type)
sc.cycles.samples = P.get("samples", 48); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 32
sc.view_layers[0].use_pass_object_index = True
EEV = "EEVEE" in r.engine
if EEV:   # fast iteration engine (directive 12:28); settings as tested on the PC (garden R3: 8 s/frame)
    ee = sc.eevee
    for k_, v_ in (("taa_render_samples", P.get("samples", 64)), ("use_raytracing", True), ("use_shadows", True), ("shadow_ray_count", 2), ("shadow_step_count", 8),
                   ("use_volumetric_shadows", True), ("volumetric_tile_size", "4"), ("fast_gi_method", "GLOBAL_ILLUMINATION")):
        try: setattr(ee, k_, v_)
        except Exception as e: print("eevee", k_, e)
    sc.view_layers[0].use_pass_cryptomatte_object = True
    if hasattr(sun.data, "shadow_maximum_resolution"): sun.data.shadow_maximum_resolution = 0.002
look = P.get("look", "AgX")
try:
    if look == "neutral": sc.view_settings.view_transform = "Khronos PBR Neutral"
    else: sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
except Exception as e: print("view", e); sc.view_settings.view_transform = "Standard"
sc.view_settings.exposure = P.get("exposure", 0.0)
r.threads_mode = "FIXED"; r.threads = os.cpu_count()

# ---------- compositing: light wrap on Nami's edge, gentle glare, grain (mask keeps Nami's colours exact) ----------
if P.get("comp", True):
    try:
        ng = bpy.data.node_groups.new("NamiComp", "CompositorNodeTree"); ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        sc.compositing_node_group = ng; N, L = ng.nodes, ng.links
        rl = N.new("CompositorNodeRLayers"); out = N.new("NodeGroupOutput")
        if not EEV:
            idm = N.new("CompositorNodeIDMask"); idm.inputs["Index"].default_value = 7; idm.inputs["Anti-Alias"].default_value = True; L.new(rl.outputs["Object Index"], idm.inputs["ID value"])
        else:   # Eevee has no object index pass -> Cryptomatte on Nami's cards
            idm = N.new("CompositorNodeCryptomatteV2"); idm.matte_id = ",".join(o.name for o in [NA["card"]] + list(NA["layers"].values()))
            try: L.new(rl.outputs["Image"], idm.inputs["Image"])
            except Exception: pass
            class _W: pass
            _w = _W(); _w.outputs = [idm.outputs["Matte"]]; idm = _w
        er = N.new("CompositorNodeDilateErode"); er.inputs["Size"].default_value = -max(2, int(4 * r.resolution_percentage / 100)); L.new(idm.outputs[0], er.inputs["Mask"])
        sub = N.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; sub.use_clamp = True; L.new(idm.outputs[0], sub.inputs[0]); L.new(er.outputs[0], sub.inputs[1])
        eb = N.new("CompositorNodeBlur"); eb.inputs["Size"].default_value = (3, 3); L.new(sub.outputs[0], eb.inputs["Image"])
        bgb = N.new("CompositorNodeBlur"); bgb.inputs["Size"].default_value = (25, 25); L.new(rl.outputs["Image"], bgb.inputs["Image"])
        k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = P.get("wrap", 0.18); L.new(eb.outputs[0], k.inputs[0])
        lw = N.new("ShaderNodeMix"); lw.data_type = "RGBA"; lw.blend_type = "SCREEN"; L.new(k.outputs[0], lw.inputs["Factor"]); L.new(rl.outputs["Image"], lw.inputs[6]); L.new(bgb.outputs[0], lw.inputs[7])
        gl = N.new("CompositorNodeGlare"); gl.inputs["Type"].default_value = "Bloom"; gl.inputs["Threshold"].default_value = 0.9; gl.inputs["Strength"].default_value = 0.25; L.new(lw.outputs[2], gl.inputs["Image"])
        co = N.new("CompositorNodeImageCoordinates"); L.new(rl.outputs["Image"], co.inputs[0]); tm = N.new("CompositorNodeSceneTime")
        wn = N.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "4D"; L.new(co.outputs["Pixel"], wn.inputs["Vector"]); L.new(tm.outputs["Frame"], wn.inputs["W"])
        gm = N.new("ShaderNodeMix"); gm.data_type = "RGBA"; gm.blend_type = "OVERLAY"
        # grain only on the world: Nami's ink lines stay clean (bl3: speckled lines)
        inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; inv.use_clamp = True; L.new(idm.outputs[0], inv.inputs[1])
        gk = N.new("ShaderNodeMath"); gk.operation = "MULTIPLY"; gk.inputs[1].default_value = P.get("grain", 0.018); L.new(inv.outputs[0], gk.inputs[0]); L.new(gk.outputs[0], gm.inputs["Factor"])
        L.new(gl.outputs[0], gm.inputs[6]); L.new(wn.outputs["Color"], gm.inputs[7]); L.new(gm.outputs[2], out.inputs[0])
    except Exception as e: print("COMP_FAIL", e)

# ---------- render ----------
r.image_settings.file_format = "PNG"
frames = P.get("stills") or list(range(P.get("frames", [1, NF])[0], P.get("frames", [1, NF])[1] + 1))
CUT_FRAMES = {m["f"] + 1 + k for i, m in enumerate(META) if i > 0 and m["shot"] != META[i - 1]["shot"] for k in (-1, 0)}   # last frame before AND first after a cut (shutter reaches across the jump)
print("CUT_FRAMES", sorted(CUT_FRAMES))
t0 = time.time()
for f in frames:
    sc.frame_set(f); r.filepath = os.path.join(OUT, "f_%04d.png" % f)
    if os.path.exists(r.filepath) and not P.get("overwrite"): continue
    # no motion blur on the first frame of a shot: the camera jumps at the cut (test 13.12.: frame 127 smeared)
    if P.get("mblur", True): r.use_motion_blur = not (f in CUT_FRAMES)
    t1 = time.time(); bpy.ops.render.render(write_still=True); print("FRAME", f, round(time.time() - t1, 1), "s", flush=True)
print("RENDER_TOTAL", round(time.time() - t0, 1))
if P.get("video"):
    files = sorted(fp for fp in os.listdir(OUT) if fp.startswith("f_") and fp.endswith(".png"))
    sc2 = bpy.data.scenes.new("enc"); se = sc2.sequence_editor_create()
    st = se.strips.new_image("frames", os.path.join(OUT, files[0]), channel=1, frame_start=1)
    for fp in files[1:]: st.elements.append(fp)
    sc2.frame_start, sc2.frame_end = 1, len(files); sc2.render.fps = FPS; sc2.render.resolution_x, sc2.render.resolution_y = SPEC["res"]; sc2.render.resolution_percentage = r.resolution_percentage
    try: sc2.view_settings.view_transform = "Standard"; sc2.view_settings.look = "None"   # frames are already graded
    except Exception as e: print("enc view", e)
    rr = sc2.render; rr.image_settings.media_type = "VIDEO"; rr.image_settings.file_format = "FFMPEG"
    rr.ffmpeg.format = "MPEG4"; rr.ffmpeg.codec = "H264"; rr.ffmpeg.constant_rate_factor = "HIGH"; rr.filepath = os.path.join(OUT, P.get("video_name", "video_"))
    bpy.ops.render.render(animation=True, scene=sc2.name); print("VIDEO_DONE")
