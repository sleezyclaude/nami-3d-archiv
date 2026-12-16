# F22-Renderer (13.12.2026): eine Welt (bed | clear), Kamera aus f22_cam.json (Weg A oder B), Nami aus spr/meta.json.
# Aufruf: blender -b --python f22_render.py -- <world> <cam.json> <sprDir|none> <outDir> [params.json]
# params: path (A|B) | frames [a,b] | stills [..] | engine | res_pct | samples | gpu | mblur | look-Grade: sat, wgamma, wcontrast, exposure
import bpy, sys, os, json, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import importlib, nami_actor, world_bedroom, world_clearing
for m_ in (nami_actor, world_bedroom, world_clearing): importlib.reload(m_)
from mathutils import Vector, Matrix

A = sys.argv[sys.argv.index("--") + 1:]
WORLD, SPEC, SPR, OUT = A[0], json.load(open(A[1])), A[2], A[3]
P = json.load(open(A[4])) if len(A) > 4 else {}
P.setdefault("match_rot", SPEC.get("match_map", {}).get("rot", 0)); P.setdefault("emit", 0.30); P.setdefault("rim", 0.4); P.setdefault("nami_sat", 1.2); P.setdefault("nami_sun", 0.55)   # the drawing keeps its own colours (cream stays cream, no peach from warm room light)
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; FPS = SPEC["fps"]; NF = int(round(SPEC["duration"] * FPS))
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = NF
PATH = SPEC["path_" + P.get("path", "A")]
# ---------- camera: ONE continuous curve, arc-length timed, one global tempo (f22_cam.py) ----------
import f22_cam
FULL = bool(P.get("full")); FLIP = bool(P.get("flip"))
if FLIP:
    import bedroom_night; bedroom_night.set_flip()
def side_rot(foot, heading, campos, lift=0.10):
    """card whose drawing has the head on the right (+x): plane contains the body axis, rolled about it towards the camera.
    Camera on the other side -> turn the card 180 deg and mirror it (scale.x -1), so the head still points along heading."""
    cv = campos - (foot + Vector((0, 0, lift))); yaw = heading
    cl = Matrix.Rotation(-yaw, 3, "Z") @ cv; mir = cl.y > 0
    if mir: yaw = heading + math.pi; cl = Matrix.Rotation(-yaw, 3, "Z") @ cv
    phi = max(0.0, min(math.pi / 2, math.atan2(-cl.y, cl.z)))
    return (phi, 0.0, yaw), mir, phi
if P.get("orbit"):   # t25: orbit around Nami, az smoothstep, slight push
    _ob = P["orbit"]
    def cam_at(t):
        u = max(0.0, min(1.0, t / _ob["dur"])); s = u * u * (3 - 2 * u)
        az = math.radians(_ob["az0"] + (_ob["az1"] - _ob["az0"]) * s); r = _ob["r"] * (1 - _ob.get("push", 0.1) * s)
        c = Vector(_ob["center"]); pos = c + Vector((-math.sin(az) * r, -math.cos(az) * r, 0)); pos.z = _ob["h"]
        return pos, c + Vector((0, 0, _ob["look_z"])), _ob["lens"]
elif P.get("cam_override"):
    _co = P["cam_override"]
    def cam_at(t): return Vector(_co[0]), Vector(_co[1]), _co[2]
else:
    if SPEC.get("beats"):   # K1: beat camera (tools/camera_beats.py)
        sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "tools")); import camera_beats; CAMPATH = camera_beats.build(SPEC)
    else: CAMPATH = f22_cam.build(SPEC, P.get("path", "A"))
    def cam_at(t):
        p, l, n = CAMPATH.at(t); return Vector(p), Vector(l), n
# ---------- world + light ----------
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; nt.nodes.clear()
bg = nt.nodes.new("ShaderNodeBackground"); wo = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(bg.outputs[0], wo.inputs[0])
def sun_from(d):
    el, az = math.radians(d["elevation"]), math.radians(d["azimuth"])
    v = Vector((math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el)))
    bpy.ops.object.light_add(type="SUN"); s = bpy.context.active_object; s.data.energy = d["strength"]; s.data.color = d["color"]; s.data.angle = math.radians(P.get("sun_angle", 0.8))
    s.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); return s, v
if WORLD == "bed":
    W = world_bedroom.build(P)
    sky = nt.nodes.new("ShaderNodeTexSky")
    for t_ in ("MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "NISHITA", "HOSEK_WILKIE"):
        try: sky.sky_type = t_; break
        except Exception: pass
    try: sky.sun_elevation = math.radians(SPEC["sun_bed"]["elevation"]); sky.sun_rotation = math.radians(SPEC["sun_bed"]["azimuth"] + 180); sky.sun_disc = False
    except Exception as e: print("sky", e)
    # camera rays see the blue sky through the window; light from the world is warm and weak (Eevee has no room occlusion -> blue walls)
    lp = nt.nodes.new("ShaderNodeLightPath"); bg2 = nt.nodes.new("ShaderNodeBackground"); bg2.inputs[0].default_value = (1.0, 0.88, 0.74, 1); bg2.inputs[1].default_value = P.get("amb", 0.08)
    nt.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = P.get("sky_str", 0.6)
    ms = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lp.outputs["Is Camera Ray"], ms.inputs[0]); nt.links.new(bg2.outputs[0], ms.inputs[1]); nt.links.new(bg.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], wo.inputs[0])
    NIGHT = bool(P.get("night"))
    sun, sun_dir = sun_from(SPEC.get("moon_bed", {"elevation": 26, "azimuth": 100, "strength": 2.4, "color": [0.60, 0.70, 1.0]}) if NIGHT else SPEC["sun_bed"])
    if NIGHT:   # moonlit night: dark blue sky behind the window, cool weak ambient; warm accents only small (hall light through the door gap, alarm clock)
        for l_ in list(bg.inputs[0].links): nt.links.remove(l_)
        gtc = nt.nodes.new("ShaderNodeTexCoord"); gsp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(gtc.outputs["Generated"], gsp.inputs[0])
        grp = nt.nodes.new("ShaderNodeValToRGB"); ge = grp.color_ramp.elements; ge[0].position, ge[0].color = 0.5, (0.035, 0.06, 0.13, 1); ge[1].position, ge[1].color = 0.75, (0.006, 0.011, 0.032, 1)
        nt.links.new(gsp.outputs["Z"], grp.inputs[0]); nt.links.new(grp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0
        bg2.inputs[0].default_value = (0.40, 0.50, 0.85, 1); bg2.inputs[1].default_value = P.get("amb_n", 0.06)
        x0r = world_bedroom.ROOM["x0"]; Dd = world_bedroom.DOOR
        bpy.ops.object.light_add(type="AREA", location=(x0r - 1.1, (Dd["y0"] + Dd["y1"]) / 2, 2.45)); hl = bpy.context.active_object; hl.name = "hall_light"
        hl.data.energy = P.get("hall_w", 90); hl.data.size = 0.5; hl.data.color = (1.0, 0.66, 0.36)
        if P.get("door_glow"):   # K1 r2: the hall light swells when the sight line reaches the door
            for t_, k_ in ((P["door_glow"][0] - 0.05, 1.0), (P["door_glow"][0] + 0.2, 2.6), (P["door_glow"][0] + 0.8, 1.7)):
                hl.data.energy = P.get("hall_w", 90) * k_; hl.data.keyframe_insert("energy", frame=int(round(t_ * FPS)) + 1)
            hl.data.energy = P.get("hall_w", 90)
        if P.get("door_glow") and P.get("door_soft"):   # K1 r3: no glow card - warm light swells softly through the door gap, a light wedge on the floor
            dg0 = P["door_glow"][0]; fA, fB = int(round((dg0 - 0.1) * FPS)) + 1, int(round((dg0 + 0.9) * FPS)) + 1
            ds = P["door_soft"]; hl.data.animation_data_clear()
            for fr_, k_ in ((fA, 1.0), (fB, ds.get("hall_k", 2.0))): hl.data.energy = P.get("hall_w", 90) * k_; hl.data.keyframe_insert("energy", frame=fr_)
            hg = bpy.data.objects.get("hall_glow")
            if hg and hg.active_material:
                em = [n_ for n_ in hg.active_material.node_tree.nodes if n_.type == "EMISSION"]
                if em:
                    s0 = em[0].inputs[1].default_value
                    for fr_, k_ in ((fA, 1.0), (fB, ds.get("glow_k", 1.8))): em[0].inputs[1].default_value = s0 * k_; em[0].inputs[1].keyframe_insert("default_value", frame=fr_)
            bpy.ops.object.light_add(type="SPOT", location=tuple(ds.get("pos", (x0r - 0.35, Dd["y1"] - 0.08, 1.7)))); sp = bpy.context.active_object; sp.name = "door_wedge"
            tgt = Vector(ds.get("aim", (x0r + 1.3, 1.15, 0.0))); sp.rotation_euler = (tgt - sp.location).to_track_quat("-Z", "Y").to_euler()
            sp.data.spot_size = math.radians(ds.get("cone", 75)); sp.data.spot_blend = 0.7; sp.data.color = (1.0, 0.70, 0.40); sp.data.shadow_soft_size = 0.05
            for fr_, e_ in ((fA, ds.get("w0", 0.0)), (fB, ds.get("w1", 250.0))): sp.data.energy = e_; sp.data.keyframe_insert("energy", frame=fr_)
            for fc in [fc for ad in (hl.data.animation_data, sp.data.animation_data) if ad and ad.action for fc in getattr(ad.action, "fcurves", [])]:
                for kp in fc.keyframe_points: kp.interpolation = "BEZIER"; kp.easing = "AUTO"
        W_ = world_bedroom.WIN; wc = Vector((world_bedroom.ROOM["x1"], (W_["y0"] + W_["y1"]) / 2, (W_["z0"] + W_["z1"]) / 2))
        md = Vector((sun_dir.x, sun_dir.y, max(0.12, sun_dir.z))).normalized()
        bpy.ops.mesh.primitive_uv_sphere_add(radius=P.get("moon_r", 1.3), location=wc + md * 45); mn = bpy.context.active_object; mn.name = "outside_moon"
        mm = bpy.data.materials.new("moon_bed"); mm.use_nodes = True; mm.node_tree.nodes.clear(); e_ = mm.node_tree.nodes.new("ShaderNodeEmission"); o_ = mm.node_tree.nodes.new("ShaderNodeOutputMaterial")
        e_.inputs[0].default_value = (0.95, 0.94, 0.88, 1); e_.inputs[1].default_value = 8.0; mm.node_tree.links.new(e_.outputs[0], o_.inputs[0]); mn.data.materials.append(mm); mn.visible_shadow = False
        P.setdefault("nami_sun_col", (0.88, 0.92, 1.0)); P["nami_sun"] = P.get("nami_sun_n", 1.0)
        if FULL:   # D 13.4-18.6: time-lapse - the moon wanders, the window-cross light patch sweeps over bed and wall; G 27.8: a touch warmer/softer
            mb = SPEC["moon_bed"]; E0 = sun.data.energy; R0 = sun.rotation_euler.copy()
            def moon_rot(el, az):
                el, az = math.radians(el), math.radians(az); v = Vector((math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el)))
                return (-v).to_track_quat("-Z", "Y").to_euler("XYZ", R0)
            for t_, el_, az_ in ((13.3, mb["elevation"], mb["azimuth"]), (13.65, mb["elevation"] - 3, mb["azimuth"] + 12), (16.3, mb["elevation"] - 6, mb["azimuth"] + 30), (19.034, mb["elevation"] - 12, mb["azimuth"] + 50)):   # time jump at 13.4: the moon jumps
                sun.rotation_euler = moon_rot(el_, az_); sun.keyframe_insert("rotation_euler", frame=int(t_ * FPS) + 1)
            sun.rotation_euler = moon_rot(mb["elevation"], mb["azimuth"])
            for t_, k_ in ((28.234, 1.0), (29.434, 0.8)): sun.data.energy = E0 * k_; sun.data.keyframe_insert("energy", frame=int(t_ * FPS) + 1)
            for t_, k_ in ((28.234, 1.0), (29.434, 1.35)): hl.data.energy = P.get("hall_w", 90) * k_; hl.data.keyframe_insert("energy", frame=int(t_ * FPS) + 1)
            sun.data.energy = E0; hl.data.energy = P.get("hall_w", 90)
    if P.get("portal"):   # the window shows the NEXT scene (night clearing, rendered separately and put behind): no outside here
        for o in [o for o in sc.objects if o.name.startswith("outside_")]: bpy.data.objects.remove(o, do_unlink=True)
        sc.render.film_transparent = True
    if P.get("dusk"):     # time-lapse: the morning sun sinks and turns orange while the camera drifts to the window
        t0_, t1_ = P["dusk"]; SUN_E0 = sun.data.energy; SUN_C0 = tuple(sun.data.color)
        for f_, e_, c_ in ((int(t0_ * FPS), sun.data.energy, tuple(SPEC["sun_bed"]["color"])), (int(t1_ * FPS), sun.data.energy * 0.15, (1.0, 0.55, 0.3))):
            sun.data.energy = e_; sun.data.color = c_; sun.data.keyframe_insert("energy", frame=f_); sun.data.keyframe_insert("color", frame=f_)
        sun.data.energy = SUN_E0; sun.data.color = SUN_C0   # restore the current values (copies below read them)
    # weak cool bounce from the room (the sun alone leaves the far side pitch black)
    bpy.ops.object.light_add(type="AREA", location=(0.2, -2.4, 2.3)); fl = bpy.context.active_object; fl.data.energy = P.get("fill_w", 60); fl.data.size = 2.5
    fl.data.color = (1.0, 0.96, 0.92); fl.rotation_euler = (math.radians(55), 0, 0)
    if P.get("night"): fl.data.energy = P.get("fill_n", 14); fl.data.color = (0.55, 0.65, 1.0)
else:
    W = world_clearing.build(P)
    gr = nt.nodes.new("ShaderNodeTexGradient"); tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    rp = nt.nodes.new("ShaderNodeValToRGB"); el = rp.color_ramp.elements
    el[0].position, el[0].color = 0.5, (*P.get("sky_c0", (0.030, 0.055, 0.120)), 1); el[1].position, el[1].color = 0.8, (*P.get("sky_c1", (0.006, 0.012, 0.035)), 1)
    nt.links.new(sep.outputs["Z"], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = P.get("sky_str", 1.0)
    if P.get("stars"):   # V03c: Sternenhimmel (Voronoi-Punkte, nur ueber dem Horizont), additiv zum Verlauf
        vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE" if False else "F1"; vo.inputs["Scale"].default_value = P.get("star_scale", 260)
        nt.links.new(tc.outputs["Generated"], vo.inputs["Vector"])
        th = nt.nodes.new("ShaderNodeMath"); th.operation = "LESS_THAN"; th.inputs[1].default_value = P.get("star_size", 0.05); nt.links.new(vo.outputs["Distance"], th.inputs[0])
        rnd = nt.nodes.new("ShaderNodeMath"); rnd.operation = "GREATER_THAN"; rnd.inputs[1].default_value = P.get("star_keep", 0.6)
        sepc = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(vo.outputs["Color"], sepc.inputs[0]); nt.links.new(sepc.outputs[0], rnd.inputs[0])
        hz = nt.nodes.new("ShaderNodeMapRange"); hz.inputs["From Min"].default_value = 0.52; hz.inputs["From Max"].default_value = 0.60; nt.links.new(sep.outputs["Z"], hz.inputs["Value"])
        m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; nt.links.new(th.outputs[0], m1.inputs[0]); nt.links.new(rnd.outputs[0], m1.inputs[1])
        m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; nt.links.new(m1.outputs[0], m2.inputs[0]); nt.links.new(hz.outputs[0], m2.inputs[1])
        sc_ = nt.nodes.new("ShaderNodeMath"); sc_.operation = "MULTIPLY"; sc_.inputs[1].default_value = P["stars"]; nt.links.new(m2.outputs[0], sc_.inputs[0])
        ad_ = nt.nodes.new("ShaderNodeMix"); ad_.data_type = "RGBA"; ad_.blend_type = "ADD"; ad_.inputs[0].default_value = 1.0
        nt.links.new(rp.outputs[0], ad_.inputs[6]); nt.links.new(sc_.outputs[0], ad_.inputs[7]); nt.links.new(ad_.outputs[2], bg.inputs[0])
    if P.get("moon_pool"):   # V03c: Mondlicht-Insel - weicher Spot von oben auf die Lichtungsmitte (Helligkeit nur dort, nicht der Himmel)
        mp = P["moon_pool"]; bpy.ops.object.light_add(type="SPOT", location=tuple(mp.get("loc", [6.0, 0.0, 12.0]))); pl_ = bpy.context.active_object
        pl_.data.energy = mp.get("energy", 4000); pl_.data.spot_size = math.radians(mp.get("cone", 30)); pl_.data.spot_blend = 0.8; pl_.data.color = tuple(mp.get("color", [0.75, 0.82, 1.0]))
        tgt = Vector(mp.get("aim", [6.0, 0.0, 0.0])); pl_.rotation_euler = (tgt - pl_.location).to_track_quat("-Z", "Y").to_euler()
    sun, sun_dir = sun_from(dict(SPEC["moon"], **P.get("moon_over", {})))   # V03: Mondfarbe/-staerke der Lichtung ueberschreibbar
    # cool rim from behind the pack so the silhouettes separate from the dark trees
    bpy.ops.object.light_add(type="AREA", location=(10.5, 0.9, 2.5)); rl_ = bpy.context.active_object; rl_.data.energy = P.get("rim_w", 900); rl_.data.size = 4
    rl_.data.color = (0.55, 0.68, 1.0); rl_.rotation_euler = (0, math.radians(-70), 0)

for o_ in [o_ for o_ in sc.objects if any(o_.name.startswith(p_) for p_ in P.get("hide_prefix", []))]: o_.hide_render = True; o_.hide_viewport = True
# ---------- Nami (bedroom only) ----------
NA = None
if WORLD == "bed" and SPR != "none":
    META = json.load(open(os.path.join(SPR, "meta.json")))
    if SPEC.get("beats"): META = META[:NF]   # K1: the sprite switch right after the end would smear into the last frame
    # camera into the meta (card yaw faces the camera); frames outside this path keep the nearest camera
    for m in META:
        t = m["f"] / FPS; pos, look, lens = cam_at(t)
        m["cam"] = {"pos": list(pos), "look": list(look), "lens": lens}
        fz = m["foot"][2]
        if not FULL or abs(fz - 0.55) < 0.02: fz = P.get("foot_z", 0.557)     # stands ON the throw (top 0.556), not in it
        elif fz < 0.02 and -0.8 <= m["foot"][0] <= 1.1 and -1.55 <= m["foot"][1] <= -0.25: fz = 0.013   # on the rug
        elif 0.05 < fz < 0.12: fz = 0.085                                  # in the basket (cushion top)
        m["foot"] = [m["foot"][0], m["foot"][1], fz]; m["gz"] = fz - 0.004
        if P.get("foot_override"): m["foot"] = list(P["foot_override"]); m["gz"] = P["foot_override"][2] - 0.004
        m.setdefault("shot", "f22"); m.setdefault("anch", {}); m.setdefault("anchor", [0.5, 0.91]); m.setdefault("card_m", [0.992, 0.8494])
        if m.get("view") not in ("side", "lie_top", "lie_side"): m["view"] = "front"
    NA = nami_actor.build(META, SPR, SPEC, sun_dir, {"gain": P.get("gain", 1.0), "emit": P.get("emit", 0.12), "rim": P.get("rim", 1.6), "nstr": P.get("nstr", 0.35),
                                                    "contact": P.get("contact", 0.9), "belly": P.get("belly", 0.5), "contact_w": 0.11, "contact_h": 0.06, "card_lift": P.get("card_lift", 0.004), **{k: P[k] for k in ("nami_sat", "dbg", "flat", "gain", "fixed_yaw") if k in P}},
                          ground_z=0.552)
    card, caster = NA["card"], NA["caster"]
    if P.get("vol"):   # t25 B/C: volume card - dense grid displaced along its normal by the depth_ sequence, casts and receives real shadows
        V_ = P["vol"]; cw_, ch_ = META[0]["card_m"]; au_, av_ = META[0]["anchor"]
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=V_.get("nx", 300), y_subdivisions=V_.get("ny", 330), size=1, calc_uvs=True); g_ = bpy.context.active_object
        for v in g_.data.vertices: v.co.x = v.co.x * cw_ - (au_ - 0.5) * cw_; v.co.y = v.co.y * ch_ + (av_ - 0.5) * ch_
        old = card.data; card.data = g_.data; bpy.data.objects.remove(g_, do_unlink=True)
        for mt in old.materials: card.data.materials.append(mt)
        dimg = bpy.data.images.load(os.path.join(V_.get("depth_dir", SPR), "depth_0001.png")); dimg.source = "SEQUENCE"; dimg.colorspace_settings.name = "Non-Color"
        tx_ = bpy.data.textures.new("depth_tex", "IMAGE"); tx_.image = dimg; tx_.extension = "CLIP"
        tx_.image_user.frame_start = 1; tx_.image_user.frame_duration = len(META); tx_.image_user.frame_offset = 0; tx_.image_user.use_auto_refresh = True
        md_ = card.modifiers.new("vol", "DISPLACE"); md_.texture = tx_; md_.texture_coords = "UV"; md_.direction = "NORMAL"; md_.strength = V_.get("strength", 0.07); md_.mid_level = 0.0
        for p_ in card.data.polygons: p_.use_smooth = True
        card.visible_shadow = True; caster.hide_render = True; caster.keyframe_insert("hide_render", frame=1)
        for ob_ in [card] + [o_ for o_ in sc.objects if o_.name.startswith("nami_ghost")]:   # displace sequence smears under motion blur: Nami sharp, world blurred
            try: ob_.cycles.use_motion_blur = False
            except Exception as e: print("mb obj", e)
        print("VOL card", len(card.data.vertices), "verts strength", md_.strength)
    if FULL:   # whole episode: front = billboard (actor) + tilt; side = roll about the body axis, head along "heading", mirrored from the other side
        NOFLIP = []
        for m in META:
            fr = m["f"] + 1; vis = m.get("visible", True); cp_ = Vector(m["cam"]["pos"]); ft = Vector(m["foot"])
            for o in [card, caster, NA["belly"]] + list(NA["paws"].values()):
                o.hide_render = not vis; o.keyframe_insert("hide_render", frame=fr)
            mir = False
            if m["view"] == "side":
                rot, mir, phi = side_rot(ft, m["heading"], cp_, 0.12)
                card.rotation_euler = rot; card.location = ft + Vector((0, 0, 0.012 * math.cos(phi) + 0.002))
                card.keyframe_insert("rotation_euler", frame=fr); card.keyframe_insert("location", frame=fr)
                NA["belly"].rotation_euler = (0, 0, m["heading"]); NA["belly"].keyframe_insert("rotation_euler", frame=fr)
                if m["opts"].get("pose") == "lie":
                    caster.hide_render = True; caster.keyframe_insert("hide_render", frame=fr)
                    for o in list(NA["paws"].values()): o.hide_render = True; o.keyframe_insert("hide_render", frame=fr)
            else:
                hz = (Vector((cp_.x, cp_.y, 0)) - Vector((ft.x, ft.y, 0))).length
                pitch = math.atan2(cp_.z - (ft.z + 0.3), max(hz, 1e-3)); tilt = max(0.0, pitch - 0.2) * P.get("tilt_k", 0.85)
                if FLIP:   # final picture is mirrored -> show the drawing mirrored here: turn 180 deg + scale.x -1 (keeps the lit front side), lean inverted
                    dv_ = cp_ - ft; fm = P.get("front_mode", 1); yb = math.atan2(dv_.y, dv_.x) + math.pi / 2
                    card.rotation_euler = ((math.pi / 2 + tilt, 0, yb + math.pi) if fm in (0, 2) else (math.pi / 2 - tilt, 0, yb)); card.keyframe_insert("rotation_euler", frame=fr); mir = fm in (0, 1)
                else:
                    card.rotation_euler.x = math.pi / 2 - tilt; card.keyframe_insert("rotation_euler", index=0, frame=fr)
            if FLIP and not mir and m["view"] == "side": NOFLIP.append(fr)   # side drawing would end up facing away from heading after the mirror -> report
            card.scale = (-1.0 if mir else 1.0, 1.0, 1.0); card.keyframe_insert("scale", frame=fr)
        # drawing changes (lying <-> sitting/standing, front <-> side): cross-dissolve - a ghost card holds the old drawing and fades out
        def place(m_, cp):
            ft = Vector(m_["foot"])
            if m_["view"] == "side":
                rot, mir, phi = side_rot(ft, m_["heading"], cp, 0.12); loc = ft + Vector((0, 0, 0.012 * math.cos(phi) + 0.002))
            else:
                hz = (Vector((cp.x, cp.y, 0)) - Vector((ft.x, ft.y, 0))).length
                tilt = max(0.0, math.atan2(cp.z - (ft.z + 0.3), max(hz, 1e-3)) - 0.2) * P.get("tilt_k", 0.85); dv_ = cp - ft
                rot = (math.pi / 2 - tilt, 0, math.atan2(dv_.y, dv_.x) + math.pi / 2); mir = FLIP; loc = ft + Vector((0, 0, P.get("card_lift", 0.004)))
            return loc + (cp - ft).normalized() * 0.006, rot, (-1.0 if mir else 1.0, 1.0, 1.0)
        def kind(m_): return (m_["view"] == "side", m_["opts"].get("pose") == "lie")
        cut_fr = [int(round(tc * FPS)) + 1 for tc in SPEC.get("cuts_B", [])]
        SW = [i for i in range(1, len(META)) if META[i].get("visible", True) and META[i - 1].get("visible", True) and kind(META[i]) != kind(META[i - 1])
              and not any(abs(i + 1 - cf) <= 1 for cf in cut_fr)]
        for gi, sw in enumerate([] if P.get("noghost") else SW):
            n_ = P.get("dissolve_long", 10) if abs(sw / FPS - P.get("timejump", 13.4)) < 0.3 else P.get("dissolve", 5)
            gh = card.copy(); gh.data = card.data.copy(); bpy.context.scene.collection.objects.link(gh); gh.name = "nami_ghost%d" % gi
            gh.animation_data_clear()   # own keys only (a copied action kept the ghost visible, coplanar with the card -> black card)
            mL = META[sw - 1]
            for k in range(n_ + 2):
                loc, rot, scl = place(mL, Vector(META[min(len(META) - 1, sw - 1 + k)]["cam"]["pos"]))
                gh.location, gh.rotation_euler, gh.scale = loc, rot, scl
                for pth in ("rotation_euler", "location", "scale"): gh.keyframe_insert(pth, frame=sw + k)
            gm = card.active_material.copy(); gh.data.materials.clear(); gh.data.materials.append(gm); nt = gm.node_tree
            for n in nt.nodes:
                if n.type == "TEX_IMAGE" and n.image and n.image.source == "SEQUENCE":
                    # own still image (sharing the sequence datablock with a fixed frame turned the main card black)
                    fp = bpy.path.abspath(n.image.filepath); d_, b_ = os.path.split(fp); pre = b_.split("_")[0]; ext = os.path.splitext(b_)[1]
                    im2 = bpy.data.images.load(os.path.join(d_, "%s_%04d%s" % (pre, sw, ext)), check_existing=False); im2.colorspace_settings.name = n.image.colorspace_settings.name; n.image = im2
            mx = next(n for n in nt.nodes if n.type == "MIX_SHADER" and n.outputs[0].links and n.outputs[0].links[0].to_node.type == "OUTPUT_MATERIAL")
            src = mx.inputs[0].links[0].from_socket; at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_type = "OBJECT"; at.attribute_name = "op"
            mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; nt.links.new(src, mu.inputs[0]); nt.links.new(at.outputs["Fac"], mu.inputs[1]); nt.links.new(mu.outputs[0], mx.inputs[0])
            gh.hide_render = True; gh.keyframe_insert("hide_render", frame=1)
            for k in range(n_ + 2):
                op = 0.0 if k == 0 or k == n_ + 1 else 1.0 - k / (n_ + 1); u = 1 - op; op = 1 - u * u * (3 - 2 * u) if 0 < k <= n_ else op
                gh["op"] = op; gh.keyframe_insert('["op"]', frame=sw + k); gh.hide_render = op <= 0; gh.keyframe_insert("hide_render", frame=sw + k)
            print("DISSOLVE at", sw, "frames", n_)
        # overlay drawings on Nami's card (x-ray head, thought bubble ...): same transform (child), a hair in front, unlit, only where a file exists
        for pre in [x_ for x_ in ("xray", "bubble") if x_ not in P.get("no_overlay", [])]:
            fs = sorted(x for x in os.listdir(SPR) if x.startswith(pre + "_") and x.endswith(".png"))
            if not fs: continue
            ov = bpy.data.objects.new("ov_" + pre, card.data.copy()); bpy.context.scene.collection.objects.link(ov); ov.parent = card; ov.location = (0, 0, 0.003 if pre == "xray" else 0.004)
            if card.modifiers.get("vol"):   # K2: the volume card bulges towards the camera - the overlay must follow the same bulge, else it hides behind it
                mv_ = card.modifiers["vol"]; m2_ = ov.modifiers.new("vol", "DISPLACE"); m2_.texture = mv_.texture; m2_.texture_coords = "UV"; m2_.direction = "NORMAL"; m2_.strength = mv_.strength; m2_.mid_level = mv_.mid_level; ov.cycles.use_motion_blur = False
            om = bpy.data.materials.new("ov_" + pre); om.use_nodes = True; nt = om.node_tree; nt.nodes.clear(); L_ = nt.links.new
            ti = nt.nodes.new("ShaderNodeTexImage"); im = bpy.data.images.load(os.path.join(SPR, fs[0])); im.source = "SEQUENCE"; ti.image = im
            first = int(fs[0][len(pre) + 1:-4]); ti.image_user.frame_start = 1; ti.image_user.frame_offset = 0;   # file number = render frame (like nami_XXXX)
            ti.image_user.frame_duration = NF; ti.image_user.use_auto_refresh = True
            em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = P.get("ov_" + pre, 1.0); L_(ti.outputs["Color"], em.inputs["Color"])
            tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); oo = nt.nodes.new("ShaderNodeOutputMaterial")
            oa = nt.nodes.new("ShaderNodeAttribute"); oa.attribute_type = "OBJECT"; oa.attribute_name = "ovop"; am = nt.nodes.new("ShaderNodeMath"); am.operation = "MULTIPLY"
            L_(ti.outputs["Alpha"], am.inputs[0]); L_(oa.outputs["Fac"], am.inputs[1])   # soft pop in / out (no hard cut of the bubble)
            if pre == "xray" and P.get("xray_see"):   # K2 r2: a look INTO the head - shell ~45 %, brain (pink) clear, only inside Nami's own silhouette
                xs_ = P["xray_see"]; sep_ = nt.nodes.new("ShaderNodeSeparateColor"); L_(ti.outputs["Color"], sep_.inputs[0])
                rb_ = nt.nodes.new("ShaderNodeMath"); rb_.operation = "SUBTRACT"; L_(sep_.outputs[0], rb_.inputs[0]); L_(sep_.outputs[2], rb_.inputs[1])
                bm_ = nt.nodes.new("ShaderNodeMapRange"); bm_.clamp = True; L_(rb_.outputs[0], bm_.inputs["Value"]); bm_.inputs["From Min"].default_value = -0.15; bm_.inputs["From Max"].default_value = 0.15
                bm_.inputs["To Min"].default_value = xs_.get("shell", 0.45); bm_.inputs["To Max"].default_value = xs_.get("brain", 0.95)
                m1_ = nt.nodes.new("ShaderNodeMath"); m1_.operation = "MULTIPLY"; L_(am.outputs[0], m1_.inputs[0]); L_(bm_.outputs["Result"], m1_.inputs[1])
                src_ = next((n_ for n_ in card.active_material.node_tree.nodes if n_.type == "TEX_IMAGE" and n_.image and "nami_" in os.path.basename(n_.image.filepath)), None)
                if src_:
                    tn_ = nt.nodes.new("ShaderNodeTexImage"); tn_.image = src_.image; iu_ = tn_.image_user; su_ = src_.image_user
                    iu_.frame_start, iu_.frame_offset, iu_.frame_duration, iu_.use_auto_refresh = su_.frame_start, su_.frame_offset, su_.frame_duration, True
                    m2x_ = nt.nodes.new("ShaderNodeMath"); m2x_.operation = "MULTIPLY"; L_(m1_.outputs[0], m2x_.inputs[0]); L_(tn_.outputs["Alpha"], m2x_.inputs[1]); m1_ = m2x_
                L_(m1_.outputs[0], mx.inputs[0]); L_(tr.outputs[0], mx.inputs[1]); L_(em.outputs[0], mx.inputs[2]); L_(mx.outputs[0], oo.inputs[0]); print("XRAY see-through", xs_, "silhouette", bool(src_))
            else:
                L_(am.outputs[0], mx.inputs[0]); L_(tr.outputs[0], mx.inputs[1]); L_(em.outputs[0], mx.inputs[2]); L_(mx.outputs[0], oo.inputs[0])
            ov.data.materials.clear(); ov.data.materials.append(om); ov.visible_shadow = False
            have = set(int(x[len(pre) + 1:-4]) for x in fs); last_ = None
            for m in META:
                fr = m["f"] + 1; vis = m.get("visible", True) and fr in have
                if vis != last_: ov.hide_render = not vis; ov.keyframe_insert("hide_render", frame=fr); last_ = vis
            hv = sorted(have); runs = []
            for x in hv:
                if runs and x == runs[-1][1] + 1: runs[-1][1] = x
                else: runs.append([x, x])
            ov["ovop"] = 0.0; ov.keyframe_insert('["ovop"]', frame=1)
            for a_, b_ in runs:
                for fr_, v_ in ((a_, 0.0), (a_ + 4, 1.0), (b_ - 5, 1.0), (b_, 0.0)):
                    ov["ovop"] = v_; ov.keyframe_insert('["ovop"]', frame=fr_)
            print("OVERLAY", pre, len(fs), "frames from", first, "runs", runs)
        if FLIP: print("NOFLIP frames", len(NOFLIP), NOFLIP[:5], NOFLIP[-5:])
    for m in ([] if FULL else META):
        fr = m["f"] + 1; vis = m.get("visible", True); lie = m.get("view") in ("lie_top", "lie_side")
        for o in [card, caster, NA["belly"]] + list(NA["paws"].values()):
            o.hide_render = not vis; o.keyframe_insert("hide_render", frame=fr)
        if not lie:   # camera above her: tilt the card back towards the camera (no squashed drawing when looking down)
            cp_ = Vector(m["cam"]["pos"]); ft = Vector(m["foot"]); hz = (Vector((cp_.x, cp_.y, 0)) - Vector((ft.x, ft.y, 0))).length
            pitch = math.atan2(cp_.z - (ft.z + 0.3), max(hz, 1e-3)); tilt = max(0.0, pitch - 0.2) * P.get("tilt_k", 0.85)
            card.rotation_euler.x = math.pi / 2 - tilt; card.keyframe_insert("rotation_euler", index=0, frame=fr)
        if lie:   # flat on the blanket, head towards the door (-x, +y)
            yaw_ = math.radians(P.get("lie_yaw", 62)); phi = 0.0
            if True:   # lie_top and lie_side alike (no jump at the switch): roll about her body axis so the drawing always faces the camera (flat from above -> upright at eye level)
                cv = Vector(m["cam"]["pos"]) - (Vector(m["foot"]) + Vector((0, 0, 0.12)))
                cl = Matrix.Rotation(-yaw_, 3, "Z") @ cv; phi = max(0.0, min(math.pi / 2, math.atan2(-cl.y, cl.z)))
            card.rotation_euler = (phi, 0, yaw_); card.location = Vector(m["foot"]) + Vector((0, 0, 0.012 * math.cos(phi) + 0.002))
            card.keyframe_insert("rotation_euler", frame=fr); card.keyframe_insert("location", frame=fr)
            caster.hide_render = True; caster.keyframe_insert("hide_render", frame=fr)
            for o in list(NA["paws"].values()): o.hide_render = True; o.keyframe_insert("hide_render", frame=fr)
    for o in [card, caster]:
        ad = o.animation_data
        if ad and ad.action:
            try:
                for fc in ad.action.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
            except Exception:
                pass
    # sun split as in the garden: the shadow card must not shadow Nami herself
    world_rx = bpy.data.collections.new("sunA_receivers"); blockB = bpy.data.collections.new("sunB_blockers")
    for o in list(sc.objects):
        if o.type != "MESH": continue
        if o is not card: world_rx.objects.link(o)
        if o not in (card, caster): blockB.objects.link(o)
    sunB = sun.copy(); sunB.data = sun.data.copy(); sc.collection.objects.link(sunB); sunB.data.animation_data_clear()   # own keys, no shared action
    sunB.data.color = P.get("nami_sun_col", (1.0, 0.97, 0.93)); sunB.data.energy = sun.data.energy * P.get("nami_sun", 0.8)
    if P.get("dusk"):
        for f_, e_ in ((int(P["dusk"][0] * FPS), sunB.data.energy), (int(P["dusk"][1] * FPS), sunB.data.energy * 0.15)): sunB.data.energy = e_; sunB.data.keyframe_insert("energy", frame=f_)
    try:
        sun.light_linking.receiver_collection = world_rx; sunB.light_linking.receiver_collection = NA["collection"]; sunB.light_linking.blocker_collection = blockB; print("SUN_SPLIT ok")
    except Exception as e: print("SUN_SPLIT_FAIL", e)

# ---------- camera ----------
bpy.ops.object.camera_add(); cam = bpy.context.active_object; sc.camera = cam
cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24; cam.data.clip_start = 0.03; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = P.get("fstop", 4.0)
if FULL:   # partner snore close-up: deep focus while it holds (no foreground mush), shallow again for the pull back
    for t_, k_ in ((31.55, 4.0), (31.85, 11.0), (32.45, 11.0), (32.75, 4.0)):
        cam.data.dof.aperture_fstop = P.get("fstop", 4.0) * k_ / 4.0; cam.data.dof.keyframe_insert("aperture_fstop", frame=int(round(t_ * FPS)) + 1)
    cam.data.dof.aperture_fstop = P.get("fstop", 4.0)
if P.get("fig_vol"):   # K1 r2: wolves + sleepers as volume cards too - the drawing's own depth map pushes a dense grid towards the camera
    FV = P["fig_vol"]; fdir = FV["dir"]; done_ = {}
    for ob in [o_ for o_ in sc.objects if o_.type == "MESH" and len(o_.data.vertices) == 4 and o_.active_material and o_.active_material.use_nodes]:
        ims = [n.image for n in ob.active_material.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
        stem = None
        for im in ims:
            s_ = os.path.splitext(os.path.basename(bpy.path.abspath(im.filepath)))[0]
            if s_.endswith("_glow") or s_.endswith("_norm"): continue
            if os.path.exists(os.path.join(fdir, s_ + "_depth.png")): stem = s_; break
        if not stem: continue
        me = ob.data; uvl = me.uv_layers.active.data
        cor = {}
        for poly in me.polygons:
            for li in poly.loop_indices:
                u, v = uvl[li].uv; cor[(round(u), round(v))] = me.vertices[me.loops[li].vertex_index].co.copy()
        if len(cor) < 4: continue
        w_ = (cor[(1, 0)] - cor[(0, 0)]).length; h_ = (cor[(0, 1)] - cor[(0, 0)]).length; n_ = FV.get("n", 160)
        nx_, ny_ = (n_, max(8, int(n_ * h_ / max(w_, 1e-6)))) if w_ >= h_ else (max(8, int(n_ * w_ / max(h_, 1e-6))), n_)
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=nx_, y_subdivisions=ny_, size=1, calc_uvs=True); g_ = bpy.context.active_object; gm_ = g_.data
        guv = gm_.uv_layers.active.data; vuv = {}
        for li, lp in enumerate(gm_.loops): vuv[lp.vertex_index] = guv[li].uv.copy()
        for vi, vx in enumerate(gm_.vertices):
            u, v = vuv[vi]; vx.co = cor[(0, 0)] * (1 - u) * (1 - v) + cor[(1, 0)] * u * (1 - v) + cor[(0, 1)] * (1 - u) * v + cor[(1, 1)] * u * v
        for mt in me.materials: gm_.materials.append(mt)
        ob.data = gm_; bpy.data.objects.remove(g_, do_unlink=True)
        for p_ in gm_.polygons: p_.use_smooth = True
        if stem not in done_:
            di = bpy.data.images.load(os.path.join(fdir, stem + "_depth.png")); di.colorspace_settings.name = "Non-Color"
            tx_ = bpy.data.textures.new("dep_" + stem, "IMAGE"); tx_.image = di; tx_.extension = "CLIP"; done_[stem] = tx_
        md_ = ob.modifiers.new("vol", "DISPLACE"); md_.texture = done_[stem]; md_.texture_coords = "UV"; md_.direction = "NORMAL"; md_.mid_level = 0.0
        md_.strength = FV.get("strength", 0.06) * max(w_, h_) / 0.99 * (-1 if FV.get("invert") else 1)
        print("FIGVOL", ob.name, stem, nx_, ny_, round(md_.strength, 4))
focus = Vector(P.get("focus", [0.0, 0.25, 0.85] if WORLD == "bed" else [6.3, 0.9, 0.4]))
for f in range(1, NF + 1):
    pos, look, lens = cam_at((f - 1) / FPS)
    cam.location = pos; cam.data.lens = lens
    cam.rotation_euler = (look - pos).to_track_quat("-Z", "Y").to_euler("XYZ", cam.rotation_euler)   # euler-compatible: no 360 flips between frames
    tt = (f - 1) / FPS; kf = 1.0 if WORLD == "clear" else max(0.0, min(1.0, (tt - 2.8) / 1.2)); kf = kf * kf * (3 - 2 * kf)
    fd = (focus - pos).length * (1 - kf) + (look - pos).length * kf     # focus glides from Nami to the look point (no jump)
    if P.get("path", "A") == "B" and not FULL: fd = (Vector((0.0, 0.3, 0.66)) - pos).length
    if FULL:   # focus on Nami (projected along the view), from the woman's face at the start; clearing: the look point (guard)
        vd = (look - pos).normalized(); fd = (look - pos).length
        if WORLD == "bed" and NA:
            mi = min(len(META) - 1, max(0, f - 1)); ntg = Vector(META[mi]["foot"]) + Vector((0, 0, 0.40 if META[mi]["view"] == "front" else 0.18))
            import bedroom_night as BN_
            def ss_(a, b): u = max(0.0, min(1.0, (tt - a) / (b - a))); return u * u * (3 - 2 * u)
            def head_(w): h = BN_.HEADS[w]; return Vector((h["x"], BN_.HEAD_Y, BN_.HEAD_Z + 0.08))
            dN = max(0.25, (ntg - pos).dot(vd)); dW = max(0.25, (head_("du") - pos).dot(vd)); dP = max(0.25, (head_("er") - pos).dot(vd))
            # focus script: Nami (hook) -> the woman at "du merkst es nicht mal" -> look point (window flight) -> Nami ... partner at "Schnarcht" -> Nami
            wW = ss_(2.3, 3.1) * (1 - ss_(3.6, 4.2)); wL = ss_(3.6, 4.2) * (1 - ss_(7.6, 8.2)); wP = ss_(31.334, 31.834) * (1 - ss_(32.434, 32.934))
            fd = dN * (1 - wW - wL - wP) + dW * wW + fd * wL + dP * wP
    cam.data.dof.focus_distance = max(0.2, fd)
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f); cam.data.keyframe_insert("lens", frame=f); cam.data.dof.keyframe_insert("focus_distance", frame=f)
    if WORLD == "clear":   # every wolf card rolls about its body axis towards the camera (upright when low, flat from above) - like Nami
        for sd, tp in W["wolves"]:
            if "yaw" not in tp: continue
            if tp.get("front"):   # sitting guard: billboard towards the camera, leaning back a little when seen from above
                dv_ = pos - tp.location; hz = Vector((dv_.x, dv_.y)).length; tilt = max(0.0, math.atan2(dv_.z - 0.4, max(hz, 1e-3)) - 0.2) * 0.85
                tp.rotation_euler = (math.pi / 2 - tilt, 0, math.atan2(dv_.y, dv_.x) + math.pi / 2); tp.keyframe_insert("rotation_euler", frame=f); continue
            rot, mir, phi = side_rot(Vector((tp.location.x, tp.location.y, 0.0)), tp["yaw"], pos, 0.10)
            if not FULL: mir = False; rot = (phi, 0, tp["yaw"])
            sx = abs(tp.scale.y)
            tp.rotation_euler = rot; tp.location.z = 0.012 * math.cos(phi) + 0.002; tp.scale.x = -sx if mir else sx
            tp.keyframe_insert("rotation_euler", frame=f); tp.keyframe_insert("location", index=2, frame=f); tp.keyframe_insert("scale", index=0, frame=f)
if FULL and WORLD == "clear" and W.get("sleepers"):   # the pack sleeps (Zzz), the guard breathes visible puffs into the cold night air
    import f22_fx
    f22_fx.zzz([(x, y, 0.28) for x, y in W["sleepers"]], FPS, NF, size=0.09, name="wzzz")
    g_ = W["guard"][1]
    GS = W.get("guard_states") or {}
    if g_.get("front"): f22_fx.breath_puffs(g_, [0.0, (521.5 - g_["foot_row"]) / g_["ppm"]], FPS, NF)
    if GS:   # guard watches: calm watch (half-closed eyes), blinks, a sound -> eyes wide + ears up, a look to the side, alert again into the match
        SCHED = P.get("guard_sched", [[3.5, 3.62, "sit_blink"], [5.4, 5.52, "sit_blink"], [6.5, 7.1, "sit_alert"], [7.1, 7.6, "sit_look"], [7.6, 9.0, "sit_alert"]])
        last_ = {}
        for f in range(1, NF + 1):
            t = (f - 1) / FPS; st = next((s for a, b, s in SCHED if a <= t < b and s in GS), "sit")
            for k_, o_ in GS.items():
                v_ = (k_ == st)
                if last_.get(k_) != v_: o_.hide_render = not v_; o_.keyframe_insert("hide_render", frame=f); last_[k_] = v_
if FULL and WORLD == "bed":
    import f22_fx; f22_fx.add_all(P, W, META if NA else None, cam_at, FPS, NF, side_rot)
if WORLD == "bed" and P.get("path", "A") == "B" and not FULL:
    ce = W["ceiling"]                        # top view from just under the ceiling: hide it only while the camera is up there
    for f_, hid in ((1, True), (int(9.9 * FPS), True), (int(9.9 * FPS) + 1, False)): ce.hide_render = hid; ce.keyframe_insert("hide_render", frame=f_)

# ---------- render settings ----------
r = sc.render; r.engine = P.get("engine", "BLENDER_EEVEE"); r.resolution_x, r.resolution_y = SPEC["res"]; r.resolution_percentage = P.get("res_pct", 50)
r.use_motion_blur = P.get("mblur", True); r.motion_blur_shutter = 0.4
if P.get("nami_mblur_off"):   # final: Nami card + overlays sharp, world keeps its motion blur
    for ob_ in [o_ for o_ in sc.objects if o_.name.startswith(("nami", "ov_"))]:
        try: ob_.cycles.use_motion_blur = False
        except Exception as e: print("mb obj", e)
    print("NAMI_MBLUR_OFF", sum(1 for o_ in sc.objects if o_.name.startswith(("nami", "ov_"))))
if SPEC.get("beats"):   # K1 hard cuts: shutter opens at the frame and the key before the cut holds -> no smear across the cut
    try: r.motion_blur_position = "START"
    except Exception as e: print("mb pos", e)
    cfr = [int(round(b_["t0"] * FPS)) + 1 for b_ in SPEC["beats"] if b_["type"] == "cut"]
    for ob_ in [o_ for o_ in list(bpy.data.objects) + list(bpy.data.cameras) + list(bpy.data.lights) if o_.animation_data and o_.animation_data.action]:
        ad_ = ob_.animation_data
        try: fcs_ = ad_.action.fcurves
        except Exception: fcs_ = [fc for l_ in ad_.action.layers for s_ in l_.strips for cb_ in s_.channelbags for fc in cb_.fcurves]
        for fc in fcs_:
            for kp in fc.keyframe_points:
                if int(round(kp.co.x)) + 1 in cfr: kp.interpolation = "CONSTANT"
    print("CUT hold", cfr)
if P.get("gpu", True):
    cp = bpy.context.preferences.addons["cycles"].preferences
    for be in ("OPTIX", "CUDA"):
        try: cp.compute_device_type = be; cp.get_devices(); break
        except Exception: pass
    for d in cp.devices: d.use = (d.type != "CPU")
    sc.cycles.device = "GPU"
sc.cycles.samples = P.get("samples", 64); sc.cycles.use_denoising = True; sc.cycles.denoising_input_passes = P.get("dn_pass", "RGB_ALBEDO_NORMAL"); sc.cycles.denoising_prefilter = P.get("dn_pre", "ACCURATE"); sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 32
sc.view_layers[0].use_pass_object_index = True; sc.view_layers[0].use_pass_cryptomatte_object = True
EEV = "EEVEE" in r.engine
if EEV:
    ee = sc.eevee
    for k_, v_ in (("taa_render_samples", P.get("samples", 32)), ("use_raytracing", True), ("use_shadows", True), ("shadow_ray_count", 2), ("shadow_step_count", 8),
                   ("use_volumetric_shadows", True), ("volumetric_tile_size", "4"), ("fast_gi_method", "GLOBAL_ILLUMINATION")):
        try: setattr(ee, k_, v_)
        except Exception as e: print("eevee", k_, e)
    sc.view_layers[0].use_pass_cryptomatte_object = True
    if hasattr(sun.data, "shadow_maximum_resolution"): sun.data.shadow_maximum_resolution = 0.002
try: sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
except Exception as e: print("view", e)
sc.view_settings.exposure = P.get("exposure", 0.0)
for t_, v_ in P.get("exp_keys", []): sc.view_settings.exposure = P.get("exposure", 0.0) + v_; sc.view_settings.keyframe_insert("exposure", frame=int(round(t_ * FPS)) + 1)
r.threads_mode = "FIXED"; r.threads = os.cpu_count()

# ---------- compositing: world grade (look targets), light wrap + clean ink on Nami ----------
try:
    ng = bpy.data.node_groups.new("F22Comp", "CompositorNodeTree"); ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    sc.compositing_node_group = ng; N, L = ng.nodes, ng.links
    rl = N.new("CompositorNodeRLayers"); out = N.new("NodeGroupOutput")
    if NA:
        if not EEV and P.get("idmask"):   # ID mask is noisy on the transparent card in Cycles -> Cryptomatte for both engines
            idm = N.new("CompositorNodeIDMask"); idm.inputs["Index"].default_value = 7; idm.inputs["Anti-Alias"].default_value = True; L.new(rl.outputs["Object Index"], idm.inputs["ID value"]); mask = idm.outputs[0]
        else:
            cm = N.new("CompositorNodeCryptomatteV2"); cm.scene = sc; cm.matte_id = ",".join([NA["card"].name] + [o_.name for o_ in sc.objects if o_.name.startswith("ov_")])
            try: L.new(rl.outputs["Image"], cm.inputs["Image"])
            except Exception: pass
            mask = cm.outputs["Matte"]
    else:
        zero = N.new("ShaderNodeValue"); zero.outputs[0].default_value = 0.0; mask = zero.outputs[0]
    gl = N.new("CompositorNodeGlare"); gl.inputs["Type"].default_value = "Bloom"; gl.inputs["Threshold"].default_value = P.get("bloom_thr", 0.85); gl.inputs["Strength"].default_value = P.get("bloom", 0.3)
    L.new(rl.outputs["Image"], gl.inputs["Image"])
    hs = N.new("CompositorNodeHueSat"); hs.inputs["Saturation"].default_value = P.get("sat", 1.35); L.new(gl.outputs[0], hs.inputs["Image"])
    bc = N.new("CompositorNodeBrightContrast"); bc.inputs["Contrast"].default_value = P.get("wcontrast", 0.0); L.new(hs.outputs[0], bc.inputs["Image"])
    gam = N.new("ShaderNodeGamma"); gam.inputs["Gamma"].default_value = P.get("wgamma", 1.1); L.new(bc.outputs[0], gam.inputs["Color"])
    wg = N.new("ShaderNodeMix"); wg.data_type = "RGBA"; L.new(mask, wg.inputs["Factor"]); L.new(gam.outputs[0], wg.inputs[6]); L.new(rl.outputs["Image"], wg.inputs[7])   # Nami: no bloom haze from the white duvet behind her
    co = N.new("CompositorNodeImageCoordinates"); L.new(rl.outputs["Image"], co.inputs[0]); tm = N.new("CompositorNodeSceneTime")
    wn = N.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "4D"; L.new(co.outputs["Pixel"], wn.inputs["Vector"]); L.new(tm.outputs["Frame"], wn.inputs["W"])
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; inv.use_clamp = True; L.new(mask, inv.inputs[1])
    gk = N.new("ShaderNodeMath"); gk.operation = "MULTIPLY"; gk.inputs[1].default_value = P.get("grain", 0.018); L.new(inv.outputs[0], gk.inputs[0])
    gm = N.new("ShaderNodeMix"); gm.data_type = "RGBA"; gm.blend_type = "OVERLAY"; L.new(gk.outputs[0], gm.inputs["Factor"]); L.new(wg.outputs[2], gm.inputs[6]); L.new(wn.outputs["Color"], gm.inputs[7])
    if P.get("portal"):
        sa = N.new("CompositorNodeSetAlpha"); L.new(gm.outputs[2], sa.inputs["Image"]); L.new(rl.outputs["Alpha"], sa.inputs["Alpha"]); L.new(sa.outputs[0], out.inputs[0])
    else: L.new(gm.outputs[2], out.inputs[0])
    if P.get("mask_pass"):   # v2 r2: measured Nami mask (card + overlays, occlusion included) instead of projected corners
        for l_ in list(out.inputs[0].links): ng.links.remove(l_)
        L.new(mask, out.inputs[0]); print("MASK_PASS", cm.matte_id if NA else "-")
except Exception as e: print("COMP_FAIL", e)

# ---------- render ----------
r.image_settings.file_format = "PNG"
if P.get("portal"): r.image_settings.color_mode = "RGBA"
fr_ = P.get("frames", [1, NF]); frames = P.get("stills") or list(range(fr_[0], fr_[1] + 1))
CORN = {}; CAMS = {}
def card_corners():
    """Nami card corners in full-res pixels of the RENDER (not yet mirrored), keyed by uv corner; None when hidden"""
    from bpy_extras.object_utils import world_to_camera_view
    if card.hide_render: return None
    me = card.data; uvl = me.uv_layers.active.data; out = {}
    for lp in me.loops:
        u, v = uvl[lp.index].uv; k = "%d%d" % (round(u), round(v))
        if k in out: continue
        p = world_to_camera_view(sc, cam, card.matrix_world @ me.vertices[lp.vertex_index].co)
        out[k] = [round(p.x * 1080, 1), round((1 - p.y) * 1920, 1), round(p.z, 3)]
    return out
t0 = time.time()
for f in frames:
    sc.frame_set(f); r.filepath = os.path.join(OUT, "f_%04d.png" % f)
    if NA and WORLD == "bed": CORN[f] = card_corners()
    if P.get("corners_only"):
        cm_ = sc.camera.matrix_world; CAMS[f] = [list(cm_.translation), list(cm_.to_3x3().col[2]), sc.camera.data.lens]; continue
    if os.path.exists(r.filepath) and not P.get("overwrite"): continue
    t1 = time.time(); bpy.ops.render.render(write_still=True); print("FRAME", f, round(time.time() - t1, 1), "s", flush=True)
print("RENDER_TOTAL", round(time.time() - t0, 1))
if CORN: json.dump(CORN, open(os.path.join(OUT, "nami_corners.json"), "w"))
if CAMS: json.dump(CAMS, open(os.path.join(OUT, "cams.json"), "w"))
