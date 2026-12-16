# F22 whole episode: per-frame extras in the bedroom (13.12.2026 night)
# - sleeper head cards: turn to the camera (yaw + limited lean back), swap a/b/c (breathing/snoring) on the story beats
# - alarm clock: 7-segment time 22:58 -> 23:00 -> (time-lapse D) 05:40, wake counter 1..23 during D
# - glowing sight lines (Nami's eyes -> door) in C and G, three sound rings (door -> her ear) in E
import bpy, math
from mathutils import Vector
import bedroom_night as BN

def _key_vis(o, f, vis, last):
    if last.get(o.name) != vis:
        o.hide_render = not vis; o.keyframe_insert("hide_render", frame=f); last[o.name] = vis

TL_SLEEP = []   # [(t, who, state, dx, dyaw_deg)] steps during the time-lapse (set by add_all from P["tl_sleep"])
def tl_offset(who, t):
    s, dx, dy = None, 0.0, 0.0
    if t >= 19.034: return s, dx, dy   # time-lapse over
    for ts, w, st, x_, y_ in TL_SLEEP:
        if w == who and t >= ts: s, dx, dy = st, x_, y_
    return s, dx, dy
def head_state(who, t):
    s_, _, _ = tl_offset(who, t)
    if s_ is not None: return s_
    if who == "du" and 3.1 <= t < 4.6: return (0, 1, 2, 1)[int((t - 3.1) / 0.2) % 4]
    if who == "er" and 31.834 <= t < 34.034: return 1 if ((t - 31.834) % 0.8) < 0.45 else 2
    return 0

def clock_text(t):
    if t < 13.4: m = 22 * 60 + 58 + int(2 * t / 13.4 + 1e-6)
    elif t < 19.034: m = 23 * 60 + int((5 * 60 + 40 + 60) * (t - 13.4) / 5.634)
    else: m = 29 * 60 + 40 + int((t - 19.034) / 6.0)
    m %= 24 * 60; return "%02d%02d" % (m // 60, m % 60)

def counter_text(t):
    if t < 13.6: return "  "
    n = min(23, 1 + int((t - 13.6) / (5.23 / 22))); return "%2d" % n

def eye_world(m, side_rot, campos, up=0.0):
    """approximate eye/face position of Nami's drawing in the world (side view: along heading, front: towards the camera)"""
    cw, ch = m["card_m"]; au, av = m["anchor"]; fa = m["anch"].get("face") or m["anch"].get("nose") or [0.75, 0.55, 0]
    ft = Vector(m["foot"])
    if m["view"] == "side":
        rot, mir, phi = side_rot(ft, m["heading"], campos, 0.12)
        ax = Vector((math.cos(m["heading"]), math.sin(m["heading"]), 0))
        upv = Vector((0, 0, 1)) * math.sin(phi) + Vector((-math.sin(rot[2]), math.cos(rot[2]), 0)) * (math.cos(phi))
        return ft + ax * ((fa[0] - au) * cw) + upv * ((av - fa[1]) * ch) + Vector((0, 0, up))
    return ft + Vector((0, 0, (av - fa[1]) * ch + up))

def glow_mat(name, col, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_type = "OBJECT"; at.attribute_name = "op"
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(at.outputs["Fac"], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    return m

def sightline(name, p0, p1, fps, t_on, t_full, t_off0, t_off1, col=(1.0, 0.86, 0.55)):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("BEZIER"); sp.bezier_points.add(1)
    mid = (p0 + p1) / 2 + Vector((0, 0, 0.10))                   # a soft arc, like a gaze
    for bp, p, h in ((sp.bezier_points[0], p0, (mid - p0) * 0.5), (sp.bezier_points[1], p1, (mid - p1) * 0.5)):
        bp.co = p; bp.handle_right = p + h; bp.handle_left = p - h
    cu.bevel_depth = 0.0035; cu.bevel_resolution = 3; cu.use_fill_caps = True
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False
    o.data.materials.append(glow_mat(name + "_m", col, 7.0)); o["op"] = 0.0
    for t, fe, op in ((t_on - 0.01, 0.0, 0.0), (t_on, 0.0, 1.0), (t_full, 1.0, 1.0), (t_off0, 1.0, 1.0), (t_off1, 1.0, 0.0)):
        f = int(round(t * fps)) + 1; cu.bevel_factor_end = fe; cu.keyframe_insert("bevel_factor_end", frame=f); o["op"] = op; o.keyframe_insert('["op"]', frame=f)
    # travelling spark at the tip while it grows
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.012, location=p0); sk = bpy.context.active_object; sk.name = name + "_spark"; sk.visible_shadow = False
    sk.data.materials.append(glow_mat(name + "_sk", (1.0, 0.95, 0.8), 14.0)); sk["op"] = 0.0
    n = max(2, int((t_full - t_on) * fps))
    for i in range(n + 1):
        u = i / n; u2 = u * u * (3 - 2 * u); f = int(round(t_on * fps)) + 1 + i
        q = (1 - u2) ** 2 * p0 + 2 * (1 - u2) * u2 * (mid + Vector((0, 0, 0.0))) + u2 ** 2 * p1
        sk.location = q; sk.keyframe_insert("location", frame=f); sk["op"] = 1.0 if i < n else 0.0; sk.keyframe_insert('["op"]', frame=f)
    f0 = int(round(t_on * fps)); sk["op"] = 0.0; sk.keyframe_insert('["op"]', frame=f0)
    return o

def rings(p_from, p_to, times, fps, travel=0.75):
    M = glow_mat("soundring", (0.62, 0.85, 1.0), 9.0); out = []
    for k, ta in enumerate(times):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.12, minor_radius=0.006, major_segments=64, minor_segments=8, location=p_from)
        r = bpy.context.active_object; r.name = "ring%d" % k; r.data.materials.append(M); r.visible_shadow = False; r["op"] = 0.0
        d = (p_to - p_from).normalized(); r.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        f0 = int(round((ta - travel) * fps)) + 1; f1 = int(round(ta * fps)) + 1
        for f in range(f0 - 1, f1 + 4):
            u = max(0.0, min(1.0, (f - f0) / max(1, f1 - f0))); ue = 1 - (1 - u) ** 1.6
            r.location = p_from.lerp(p_to, ue); s = 1.7 - 1.25 * ue; r.scale = (s, s, s)
            op = 0.0 if f < f0 else (min(1.0, (f - f0) / 4.0) if f <= f1 else max(0.0, 1 - (f - f1) / 3.0))
            r["op"] = op; r.keyframe_insert("location", frame=f); r.keyframe_insert("scale", frame=f); r.keyframe_insert('["op"]', frame=f)
        out.append(r)
    return out

def add_all(P, W, META, cam_at, FPS, NF, side_rot):
    last = {}
    heads = W.get("heads", {}); ct, cc = W.get("clock_time"), W.get("clock_count")
    TL_SLEEP[:] = [tuple(x) for x in P.get("tl_sleep", [])]; base_loc = {c.name: c.location.copy() for cards in heads.values() for c in cards}
    for f in range(1, NF + 1):
        t = (f - 1) / FPS; pos, look, lens = cam_at(t)
        for who, cards in heads.items():
            st = head_state(who, t)
            for k, c in enumerate(cards):
                _key_vis(c, f, k == min(st, len(cards) - 1), last)
                if k == 0 or True:
                    hp = Vector((c.location.x, c.location.y, c.location.z)); dv = pos - hp
                    yaw = math.atan2(dv.y, dv.x) + math.pi / 2; hz = Vector((dv.x, dv.y)).length
                    el = math.atan2(dv.z, max(hz, 1e-3)); lean = max(math.radians(18), min(math.radians(55), el * 0.9 + math.radians(10)))
                    if W.get("body_mode"): lean = math.radians(P.get("body_lean", 56)) + max(0.0, el - math.radians(25)) * 0.4   # reclined on the pillow
                    _, dx_, dyaw_ = tl_offset(who, t)
                    if TL_SLEEP: c.location = base_loc[c.name] + Vector((dx_, 0, 0)); c.keyframe_insert("location", frame=f)
                    c.rotation_euler = (math.pi / 2 - lean, 0, yaw + math.radians(dyaw_)); c.keyframe_insert("rotation_euler", frame=f)
        if ct:
            tx = clock_text(t)
            for dg, ch in zip(ct, tx):
                for sname, o in dg.items(): _key_vis(o, f, sname in BN.DIG[ch], last)
        if cc:
            tx = counter_text(t)
            for dg, ch in zip(cc, tx):
                for sname, o in dg.items(): _key_vis(o, f, sname in BN.DIG[ch], last)
    door = Vector((-2.17, 1.62, 1.02))
    if META:
        def m_at(t): return META[min(len(META) - 1, int(round(t * FPS)))]
        sc_ = P.get("sight_c", [10.6, 11.15, 12.9, 13.4]); e1 = eye_world(m_at(sc_[0]), side_rot, cam_at(sc_[0])[0], 0.0)
        if not P.get("sight_c_off"): sightline("sight_C", e1, door, FPS, *sc_)   # V03: aus, Tuerlicht + Blick erzaehlen
        if P.get("door_glow") and not P.get("door_soft"):   # the door lights up when the line arrives: a warm glow card in the opening, keyed
            dg = P["door_glow"]; bpy.ops.mesh.primitive_plane_add(size=1, location=(-2.16, 1.40, 1.02)); gq = bpy.context.active_object; gq.name = "door_glow"
            gq.scale = (2.0, 0.9, 1); gq.rotation_euler = (0, math.radians(90), 0); gq.visible_shadow = False; gm = glow_mat("door_glow_m", (1.0, 0.78, 0.45), 1.0); gq.data.materials.append(gm)
            for t_, op_ in ((dg[0] - 0.05, 0.0), (dg[0] + 0.15, 0.7), (dg[0] + 0.6, 0.35), (dg[1], 0.35)): gq["op"] = op_; gq.keyframe_insert('["op"]', frame=int(round(t_ * FPS)) + 1)
        e2 = eye_world(m_at(26.834), side_rot, cam_at(26.834)[0], 0.0)
        if P.get("sight_g", True): sightline("sight_G", e2, door, FPS, 26.834, 27.384, 29.034, 29.634)   # V03: off (read as a laser), door light on her face instead
        ear = eye_world(m_at(19.934), side_rot, cam_at(19.934)[0], 0.06)
        rings(Vector((-2.05, 1.55, 1.05)), ear, (19.784, 20.484, 20.984), FPS)
        if P.get("ear_waves"): ear_waves(ear + Vector(P["ear_waves"]), (19.784, 20.484, 20.984), FPS, cam_at)
        print("FX eyes", [round(x, 2) for x in e1], [round(x, 2) for x in e2], "ear", [round(x, 2) for x in ear])
    breathing(FPS)
    zzz([(h["x"] + 0.10, BN.HEAD_Y, BN.HEAD_Z + 0.12) for h in BN.HEADS.values()], FPS, NF)
    dust(P.get("dust_n", 90), (-1.0, -2.4, 0.35), (1.2, 1.9, 1.9), FPS, NF, cam_at=cam_at)
    curtain_sway(FPS)
    for tc in P.get("wipe_cuts", []): wipe_post(cam_at, FPS, tc)
    for cp_ in P.get("check_pings", []): ping(Vector(cp_[1]), cp_[0], FPS, cam_at, *cp_[2:])
    if P.get("land_dust"): land_dust(Vector(P["land_dust"][1]), P["land_dust"][0], FPS)
    for k_, lk in enumerate(P.get("light_keys", [])):   # K3: soft keyed spots (e.g. warm pool on the basket at "abschalten")
        bpy.ops.object.light_add(type="SPOT", location=lk["pos"]); Lk = bpy.context.active_object; Lk.name = "lightkey%d" % k_; Lk.data.color = tuple(lk.get("col", (1.0, 0.8, 0.55)))
        Lk.rotation_euler = (Vector(lk["aim"]) - Vector(lk["pos"])).to_track_quat("-Z", "Y").to_euler(); Lk.data.spot_size = math.radians(lk.get("cone", 45)); Lk.data.spot_blend = 0.9; Lk.data.shadow_soft_size = lk.get("soft", 0.4)
        for t_, e_ in lk["keys"]: Lk.data.energy = e_; Lk.data.keyframe_insert("energy", frame=int(round(t_ * FPS)) + 1)

# ---------------- life in the room (Maurice 14.12. 00:21: "man soll sehen, dass sie schlafen", "es soll viel passieren") ----------------
def breathing(fps):
    """duvet rises and falls over each sleeper's chest (~4 s cycle, phase shifted): shape key + simple-expression driver"""
    dv = bpy.data.objects.get("duvet")
    if not dv: return
    if not dv.data.shape_keys: dv.shape_key_add(name="Basis")
    for k, (who, h) in enumerate(BN.HEADS.items()):
        sk = dv.shape_key_add(name="breath_" + who, from_mix=False)
        for i, v in enumerate(dv.data.vertices):
            X, Y = v.co.x, v.co.y
            w = math.exp(-((X - h["x"]) / 0.22) ** 2) * math.exp(-((Y - 1.30) / 0.16) ** 2)
            sk.data[i].co = v.co + Vector((0, 0, 0.016 * w))
        d = sk.driver_add("value").driver; d.type = "SCRIPTED"
        d.expression = "0.5 + 0.5 * sin(frame * %.5f + %.2f)" % (2 * math.pi / (4.0 * fps), 1.7 * k)

def zzz(origins, fps, nf, mirror=False, size=0.05, name="zzz", col=(0.85, 0.92, 1.0)):
    """soft 3D 'Z' letters rising from sleepers (camera-facing; pre-mirrored because the final picture is mirrored)"""
    cam = bpy.context.scene.camera; M = glow_mat(name + "_m", col, 2.2); out = []
    for oi, o in enumerate(origins):
        for k in range(3):
            cu = bpy.data.curves.new("%s%d_%d" % (name, oi, k), "FONT"); cu.body = "Z"; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = 0.004 / size
            ob = bpy.data.objects.new(cu.name, cu); bpy.context.scene.collection.objects.link(ob); ob.data.materials.append(M); ob.visible_shadow = False
            tc = ob.constraints.new("TRACK_TO"); tc.target = cam; tc.track_axis = "TRACK_Z"; tc.up_axis = "UP_Y"
            per = 3.0; off = k * per / 3 + oi * 0.47; t = -per + off
            while t < nf / fps + per:
                for u in (0.0, 0.15, 0.85, 1.0):
                    f = int(round((t + u * per) * fps)) + 1
                    if f < 1 or f > nf: continue
                    ob.location = Vector(o) + Vector((0.06 * u + 0.025 * math.sin(6 * u), 0.0, 0.05 + 0.32 * u))
                    s = size * (0.55 + 0.75 * u); ob.scale = (-s if mirror else s, s, s)
                    ob["op"] = 0.0 if u in (0.0, 1.0) else (0.85 if u == 0.15 else 0.6)
                    for p in ("location", "scale"): ob.keyframe_insert(p, frame=f)
                    ob.keyframe_insert('["op"]', frame=f)
                t += per
            out.append(ob)
    return out

def dust(n, box_min, box_max, fps, nf, seed=7, cam_at=None):
    """tiny motes drifting in the moonlight (catch the light, become bokeh in front of the lens)"""
    import random; R = random.Random(seed); M = glow_mat("dust_m", (0.9, 0.93, 1.0), 0.9); out = []
    for i in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=R.uniform(0.0015, 0.0035)); o = bpy.context.active_object; o.name = "dust%03d" % i
        o.data.materials.append(M); o.visible_shadow = False; o["op"] = R.uniform(0.12, 0.45)
        p = Vector([R.uniform(a, b) for a, b in zip(box_min, box_max)]); keys = []
        for f in range(1, nf + 1, 60):
            p += Vector((R.uniform(-0.03, 0.03), R.uniform(-0.03, 0.03), R.uniform(-0.02, 0.012)))
            o.location = p; o.keyframe_insert("location", frame=f); keys.append((f, p.copy()))
        if cam_at:   # never a big glowing blob right in front of the lens: fade motes near the camera
            op0 = o["op"]
            for f in range(1, nf + 1, 4):
                k = min(len(keys) - 1, (f - 1) // 60); f0, p0 = keys[k]; p1 = keys[min(k + 1, len(keys) - 1)][1]
                q = p0.lerp(p1, min(1.0, (f - f0) / 60.0)); d = (q - cam_at((f - 1) / fps)[0]).length
                s = max(0.0, min(1.0, (d - 0.5) / 0.5)); o["op"] = op0 * s * s * (3 - 2 * s); o.keyframe_insert('["op"]', frame=f)
        out.append(o)
    return out

def curtain_sway(fps):
    """curtains breathe in a faint draught: animated wave modifier"""
    for o in [o for o in bpy.data.objects if o.name.startswith("curtain") and o.type == "MESH" and "rod" not in o.name]:
        w = o.modifiers.new("draught", "WAVE"); w.use_normal = True; w.use_x = False; w.use_y = False
        w.height = 0.012; w.width = 0.6; w.narrowness = 1.0; w.speed = 0.012; w.start_position_x = 0; w.time_offset = 0

def wipe_post(cam_at, fps, t_cut, half=0.18):
    """dark bed post sliding through the frame right in front of the lens; the hard cut at t_cut hides behind it"""
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.active_object; o.name = "wipe_post"; o.scale = (0.10, 0.02, 0.6)
    m = bpy.data.materials.new("wipe_post_m"); m.use_nodes = True; b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (0.03, 0.018, 0.01, 1); b.inputs["Roughness"].default_value = 0.6
    o.data.materials.append(m); o.hide_render = True; o.keyframe_insert("hide_render", frame=1)
    f0 = int(round((t_cut - half) * fps)) + 1; f1 = int(round((t_cut + half) * fps)) + 1
    for f in range(f0, f1 + 1):
        t = (f - 1) / fps; pos, look, lens = cam_at(t); fw = (look - pos).normalized(); rt = fw.cross(Vector((0, 0, 1))).normalized()
        u = (t - t_cut) / half                     # -1 .. 1 : enters from one side, covers at the cut, leaves to the other
        o.location = pos + fw * 0.16 + rt * (-0.16 * u); o.rotation_euler = fw.to_track_quat("Y", "Z").to_euler()
        o.hide_render = False; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f); o.keyframe_insert("hide_render", frame=f)
    o.hide_render = True; o.keyframe_insert("hide_render", frame=f1 + 1)
def breath_puffs(card, nose_uv, fps, nf, per=2.6):
    """faint breath clouds from the guard's nose (card-local: x across, y up from the foot line, z towards the camera)"""
    M = glow_mat("breath_m", (0.8, 0.88, 1.0), 0.5); out = []
    for k in range(2):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1); o = bpy.context.active_object; o.name = "breath%d" % k
        o.data.materials.append(M); o.visible_shadow = False; o.parent = card; o["op"] = 0.0
        t = k * per / 2 - per
        while t < nf / fps + per:
            for u in (0.0, 0.1, 0.55, 1.0):
                f = int(round((t + u * per * 0.6) * fps)) + 1
                if f < 1 or f > nf: continue
                o.location = (nose_uv[0] + 0.02 * u, nose_uv[1] + 0.04 * u, 0.03 + 0.16 * u); s = 0.015 + 0.07 * u; o.scale = (s, s * 0.7, s)
                o["op"] = {0.0: 0.0, 0.1: 0.32, 0.55: 0.18, 1.0: 0.0}[u]
                for p in ("location", "scale"): o.keyframe_insert(p, frame=f)
                o.keyframe_insert('["op"]', frame=f)
            t += per
        out.append(o)
    return out
def ear_waves(p, times, fps, cam_at, n=3, dur=0.4):
    """x-ray: her ear works like an antenna - small arcs ripple out of the ear each time a sound ring arrives"""
    M = glow_mat("earwave_m", (0.55, 0.9, 1.0), 6.0)
    for k, ta in enumerate(times):
        for j in range(n):
            bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.05, major_segments=48, minor_segments=6, location=p); r = bpy.context.active_object
            r.name = "earwave%d_%d" % (k, j); r.data.materials.append(M); r.visible_shadow = False
            f0 = int(round((ta + 0.07 * j) * fps)) + 1; m_ = int(dur * fps)
            for i in range(-1, m_ + 2):
                f = f0 + i; u = max(0.0, min(1.0, i / m_)); pos = cam_at((f - 1) / fps)[0]
                r.rotation_euler = (pos - p).to_track_quat("Z", "Y").to_euler(); s = 0.015 + 0.06 * (1 - (1 - u) ** 2); r.scale = (s, s, s)
                r["op"] = 0.0 if i < 0 or i > m_ else min(1.0, i / 2.0) * (1 - u) ** 1.4
                for pth in ("rotation_euler", "scale"): r.keyframe_insert(pth, frame=f)
                r.keyframe_insert('["op"]', frame=f)

def ping(p, ta, fps, cam_at, energy=6.0, col=(1.0, 0.8, 0.5), aim=None, ring=True, dur=0.45):
    """'alles checken': a soft light ring blooms on the real thing Nami checks (door / window / you) - explanation as light in the room, no card"""
    M = glow_mat("ping_m%d" % int(ta * 100), (1.0, 0.86, 0.55), 6.0)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.03, major_segments=64, minor_segments=8, location=p); r = bpy.context.active_object
    r.name = "ping%d" % int(ta * 100); r.data.materials.append(M); r.visible_shadow = False
    bpy.ops.object.light_add(type="SPOT" if aim else "POINT", location=p); L = bpy.context.active_object; L.name = r.name + "_light"; L.data.color = tuple(col); L.data.shadow_soft_size = 0.3
    if aim: L.rotation_euler = (Vector(aim) - p).to_track_quat("-Z", "Y").to_euler(); L.data.spot_size = math.radians(38); L.data.spot_blend = 0.8
    if not ring: r.hide_render = True
    f0 = int(round(ta * fps)) + 1; n = int(dur * fps)
    for k in range(-1, n + 2):
        f = f0 + k; u = max(0.0, min(1.0, k / n)); pos = cam_at((f - 1) / fps)[0]
        r.rotation_euler = (pos - p).to_track_quat("Z", "Y").to_euler(); s = 0.05 + 0.17 * (1 - (1 - u) ** 2); r.scale = (s, s, s)
        op = 0.0 if k < 0 or k > n else (min(1.0, k / 3.0) * (1 - u) ** 1.5); r["op"] = op
        for pth in ("rotation_euler", "scale"): r.keyframe_insert(pth, frame=f)
        r.keyframe_insert('["op"]', frame=f); L.data.energy = energy * op; L.data.keyframe_insert("energy", frame=f)

def land_dust(p, ta, fps, n=10, seed=3):
    """landing: a small puff of moonlit dust rolls out flat from her paws and settles"""
    import random; R = random.Random(seed); M = glow_mat("landdust_m", (0.70, 0.68, 0.66), 0.22)
    f0 = int(round(ta * fps)) + 1; dur = int(0.6 * fps)
    for i in range(n):
        a = 2 * math.pi * i / n + R.uniform(-0.2, 0.2); rr = R.uniform(0.14, 0.26); up = R.uniform(0.02, 0.07)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=6, radius=1); o = bpy.context.active_object; o.name = "landdust%02d" % i
        o.data.materials.append(M); o.visible_shadow = False
        for k in range(-1, dur + 2):
            u = max(0.0, min(1.0, k / dur)); ue = 1 - (1 - u) ** 2.2
            o.location = p + Vector((math.cos(a) * rr * ue, math.sin(a) * rr * ue * 0.8, 0.015 + up * math.sin(math.pi * min(1, u * 1.3))))
            s = 0.03 + 0.07 * ue; o.scale = (s, s, s * 0.45); o["op"] = 0.0 if k < 0 or k > dur else (min(1.0, k / 2.0) * (1 - u) ** 1.6 * 0.35)
            for pth in ("location", "scale"): o.keyframe_insert(pth, frame=f0 + k)
            o.keyframe_insert('["op"]', frame=f0 + k)
