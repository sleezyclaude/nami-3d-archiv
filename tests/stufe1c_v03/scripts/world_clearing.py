# F22 Lichtung bei Nacht (13.12.2026): Wolfsrudel als flache dunkle Silhouetten-Karten (eigener Stil, keine 3D-Woelfe),
# schlafend im Kreis, ein Waechter aussen mit hohen Ohren. Jede Figur hat eine stehende Karte (Seitenansicht) und eine
# liegende Karte (Aufsicht); render blendet je nach Kamerawinkel zwischen beiden. Liegt hinter dem Fenster (x > 2.2), damit
# die Kamerafahrt aus dem Schlafzimmer durchgehend weiterlaeuft.
import bpy, math, random, bmesh, os
from mathutils import Vector
from wlib import srgb, mat, noise, ramp, principled, emission, obj, box

GUARD = (6.3, 0.9, 0.0)          # Waechter (Kamera zieht hin und steigt ueber ihm auf)
PACK_C, PACK_R = (7.55, 0.95), 0.85

def _smooth(pts, n=6):
    """closed Catmull-Rom through control points -> smooth outline"""
    out = []; N = len(pts)
    for i in range(N):
        p0, p1, p2, p3 = (Vector(pts[(i + k) % N]) for k in (-1, 0, 1, 2))
        for s in range(n):
            t = s / n; t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    return out

# outlines in metres, x forward (snout direction), y up; origin = ground contact centre
SIT_SIDE = [(-0.30, 0.0), (-0.36, 0.10), (-0.42, 0.06), (-0.50, 0.04), (-0.44, 0.13), (-0.33, 0.22), (-0.22, 0.42), (-0.10, 0.58), (-0.02, 0.66),
            (0.00, 0.80), (0.03, 0.92), (0.06, 0.82), (0.10, 0.84), (0.13, 0.94), (0.15, 0.80), (0.20, 0.74), (0.32, 0.70), (0.34, 0.66),
            (0.22, 0.62), (0.12, 0.55), (0.10, 0.40), (0.09, 0.12), (0.14, 0.03), (0.12, 0.0)]
SLEEP_SIDE = [(-0.42, 0.0), (-0.48, 0.08), (-0.40, 0.20), (-0.20, 0.27), (0.05, 0.28), (0.22, 0.24), (0.30, 0.20), (0.36, 0.25), (0.40, 0.21),
              (0.44, 0.13), (0.52, 0.10), (0.50, 0.04), (0.38, 0.0)]
SLEEP_TOP = [(math.cos(a) * 0.36 * (1 + 0.12 * math.sin(3 * a)), math.sin(a) * 0.30) for a in [i * math.pi / 8 for i in range(16)]] + []
SIT_TOP = [(-0.34, 0.0), (-0.28, 0.16), (-0.08, 0.22), (0.10, 0.17), (0.17, 0.13), (0.20, 0.17), (0.26, 0.10), (0.36, 0.06), (0.44, 0.02),
           (0.44, -0.02), (0.36, -0.06), (0.26, -0.10), (0.20, -0.17), (0.17, -0.13), (0.10, -0.17), (-0.08, -0.22), (-0.28, -0.16)]   # body, head with two ears

def _card(name, outline, m, flat=False):
    pts = _smooth(outline); me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new((p.x, 0.0, p.y) if not flat else (p.x, p.y, 0.0)) for p in pts]
    bm.faces.new(vs); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); return o

def silhouette_mat():
    def b(nt):
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_type = "OBJECT"; at.attribute_name = "op"
        d = principled(nt, srgb("#0b0f1c"), 0.9)
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(at.outputs["Fac"], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(d.outputs[0], mx.inputs[2]); return mx
    return mat("wolf_silhouette", b)

def build(P):
    random.seed(8); sc = bpy.context.scene
    M_ground = mat("night_ground", lambda nt: principled(nt, ramp(nt, noise(nt, 2).outputs[0], [(0.3, srgb(P.get("ground_c", ["#33584c", "#4a7563"])[0])), (0.7, srgb(P.get("ground_c", ["#33584c", "#4a7563"])[1]))]).outputs[0], 0.95))
    M_grass = mat("night_grass", lambda nt: principled(nt, ramp(nt, nt.nodes.new("ShaderNodeHairInfo").outputs["Intercept"], [(0.0, srgb(P.get("grass_c", ["#21403a", "#5f9180"])[0])), (1.0, srgb(P.get("grass_c", ["#21403a", "#5f9180"])[1]))]).outputs[0], 0.7))
    M_pine = mat("pine", lambda nt: principled(nt, srgb("#0e1a1c"), 0.9))
    M_rock = mat("rock", lambda nt: principled(nt, ramp(nt, noise(nt, 6).outputs[0], [(0.3, srgb("#3a4150")), (0.7, srgb("#59606e"))]).outputs[0], 0.9, noise(nt, 20).outputs[0], 0.4))
    M_sil = silhouette_mat()
    # ground + grass (no grass where the wolves lie / rocks stand: rule 13.12.)
    obj(bpy.ops.mesh.primitive_plane_add, "night_ground", M_ground, size=120, location=(30, 0, 0))
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=120, size=1, location=(7.0, 0.9, 0.001)); lawn = bpy.context.active_object; lawn.name = "night_lawn"
    lawn.scale = (12, 12, 1); bpy.ops.object.transform_apply(scale=True); lawn.data.materials.append(M_ground); lawn.data.materials.append(M_grass)
    vg = lawn.vertex_groups.new(name="dens"); rocks = [(5.2, -1.4, 0.35), (9.6, 2.6, 0.5), (8.4, -1.2, 0.28)]
    G_YAW = math.radians(P.get("lie_yaw", 62) + P.get("match_rot", 0))
    SLEEP = []
    for i in range(5):
        a = math.radians((-110, -50, 10, 70, 130)[i]); SLEEP.append(((PACK_C[0] + math.cos(a) * (PACK_R + 0.15), PACK_C[1] + math.sin(a) * (PACK_R + 0.15)),
                                                          math.radians(-90 + (-20, 15, -10, 25, -5)[i]), 0.92 + 0.1 * ((i * 0.53) % 1)))
    FOOT = [((GUARD[0], GUARD[1]), G_YAW, 1.0)] + SLEEP     # (xy, yaw, scale): body ellipse ~0.30 x 0.12 m around the card centre
    def in_body(x, y):
        for (cx, cy), yw, s_ in FOOT:
            dx, dy = x - cx, y - cy; u = dx * math.cos(yw) + dy * math.sin(yw); v = -dx * math.sin(yw) + dy * math.cos(yw)
            if (u / (0.32 * s_)) ** 2 + ((v - 0.08 * s_) / (0.15 * s_)) ** 2 < 1.0: return True
        return False
    for v in lawn.data.vertices:
        wv = lawn.matrix_world @ v.co; w = 1.0
        if (Vector((wv.x, wv.y)) - Vector(PACK_C)).length < PACK_R - 0.2: w = 0.7          # trampled middle of the sleeping circle
        if in_body(wv.x, wv.y): w = 0.0          # no grass through a wolf; grass right in front overlaps the lower body edge
        for (rx, ry, rr) in rocks:
            if (Vector((wv.x, wv.y)) - Vector((rx, ry))).length < rr * 1.25: w = 0.0
        vg.add([v.index], w, "REPLACE")
    ps = lawn.modifiers.new("grass", "PARTICLE_SYSTEM").particle_system; s = ps.settings
    s.type = "HAIR"; s.count = P.get("grass", 50000); s.hair_length = P.get("glen", 0.09); s.material = 2; s.root_radius = 0.003; s.tip_radius = 0.0003
    s.child_type = "INTERPOLATED"; s.rendered_child_count = 8; s.child_radius = 0.08; s.roughness_2 = 0.04; s.factor_random = 0.0; s.radius_scale = 0.4
    ps.vertex_group_density = "dens"; ps.vertex_group_length = "dens"
    for (rx, ry, rr) in rocks:
        r_ = obj(bpy.ops.mesh.primitive_ico_sphere_add, "rock", M_rock, subdivisions=2, radius=rr, location=(rx, ry, rr * 0.25)); r_.scale = (1.3, 1.0, 0.6)
    # ring of dark pines around the clearing (silhouettes against the moonlit sky)
    rnd = random.Random(3); PINES = []
    for i in range(46):
        a = i / 46 * 6.283 + rnd.random() * 0.1; r = 7.5 + rnd.random() * 3.5; x, y = 7.5 + math.cos(a) * r, 0.9 + math.sin(a) * r
        if x < 3.5: continue          # keep the view back towards the house open
        h = 3.5 + rnd.random() * 3.0
        if P.get("cone_pines"):
            for k in range(3):
                obj(bpy.ops.mesh.primitive_cone_add, "pine", M_pine, radius1=h * (0.28 - k * 0.06), radius2=0, depth=h * (0.55 - k * 0.08), vertices=9, location=(x, y, h * (0.3 + k * 0.22)))
        else: PINES.append((x, y, h))
    # second, nearer row of smaller young pines + a few in the clearing edge for depth
    for i in range(18):
        a = rnd.uniform(-1.4, 1.4); r = 5.6 + rnd.random() * 1.2; x, y = 7.5 + math.cos(a) * r, 0.9 + math.sin(a) * r
        PINES.append((x, y, 1.4 + rnd.random() * 1.6))
    if PINES:
        import wlib_trees; wlib_trees.forest(PINES, 3)
        wlib_trees.ground_fog((8.0, 0.9), (22, 22), 0.6, P.get("gfog", 0.12), (0.45, 0.55, 0.8))
    # moon (visible disc) + stars
    moon = obj(bpy.ops.mesh.primitive_uv_sphere_add, "moon", emission(srgb("#f4f1e4"), 6.0, "moon"), radius=1.4, location=(40, 18, 22))
    M_star = emission((1, 1, 1), P.get("star_e", 8.0), "star")   # V03c: Sterne heller/groesser schaltbar
    for i in range(160):
        a = rnd.random() * 1.6 - 0.8; e = 0.25 + rnd.random() * 0.9; R_ = 70
        obj(bpy.ops.mesh.primitive_ico_sphere_add, "star", M_star, subdivisions=1, radius=(0.06 + rnd.random() * 0.08) * P.get("star_k", 1.0),
            location=(7 + R_ * math.cos(e) * math.cos(a), 0.9 + R_ * math.cos(e) * math.sin(a), R_ * math.sin(e)))

    # wolves: each = standing side card (faces -x, towards the arriving camera) + flat top card; "op" animated by render
    WOLVES = []
    def wolf(name, pos, side, top, yaw_top, scale=1.0, flip=False):
        sd = _card(name + "_side", side, M_sil); sd.location = pos; sd.scale = (-scale if flip else scale, scale, scale); sd.rotation_euler.z = math.radians(90)
        tp = _card(name + "_top", top, M_sil, flat=True); tp.location = (pos[0], pos[1], 0.012); tp.scale = (scale, scale, scale); tp.rotation_euler.z = yaw_top
        for o in (sd, tp): o["op"] = 1.0; o.visible_shadow = True
        WOLVES.append((sd, tp)); return sd, tp
    WD = P.get("wolf_dir")
    if WD and os.path.exists(os.path.join(WD, "wolf_guard_side.png")):
        # drawn wolves from the rig (Nami style): same px/m as Nami (900 px = 0.992 m), foot line y 509/560
        def img_mat(fn):
            img = bpy.data.images.load(os.path.join(WD, fn))
            def b(nt):
                tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img; tx.interpolation = "Cubic"
                at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_type = "OBJECT"; at.attribute_name = "op"
                d = nt.nodes.new("ShaderNodeBsdfDiffuse"); nt.links.new(tx.outputs["Color"], d.inputs["Color"])
                em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(tx.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = P.get("wolf_emit", 0.12)
                ad = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(d.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1])
                gp = os.path.join(WD, fn[:-4] + "_glow.png")
                if os.path.exists(gp):   # eyes shine in the moonlight: emission only where the glow mask is white
                    gi = nt.nodes.new("ShaderNodeTexImage"); gi.image = bpy.data.images.load(gp); ge = nt.nodes.new("ShaderNodeEmission")
                    gm = nt.nodes.new("ShaderNodeMixRGB"); gm.blend_type = "MULTIPLY"; gm.inputs[0].default_value = 1.0
                    nt.links.new(gi.outputs["Color"], gm.inputs[1]); nt.links.new(tx.outputs["Color"], gm.inputs[2])   # glow keeps the drawn eye (yellow iris, pupil)
                    nt.links.new(gm.outputs[0], ge.inputs["Color"]); ge.inputs["Strength"].default_value = P.get("eye_glow", 2.2)
                    ad2 = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(ad.outputs[0], ad2.inputs[0]); nt.links.new(ge.outputs[0], ad2.inputs[1]); ad = ad2
                al = nt.nodes.new("ShaderNodeMath"); al.operation = "MULTIPLY"; nt.links.new(tx.outputs["Alpha"], al.inputs[0]); nt.links.new(at.outputs["Fac"], al.inputs[1])
                tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
                nt.links.new(al.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(ad.outputs[0], mx.inputs[2]); return mx
            return mat("wolfimg_" + fn, b)
        CW = P.get("wolf_w", 0.87); CH, AV = CW * 560 / 900, 509 / 560   # wolf ~1.4x Nami (lying length 611 px both)
        def plane(name, m_, flat):
            bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.active_object; o.name = name
            for v in o.data.vertices: v.co.x = v.co.x * CW; v.co.y = (v.co.y + 0.5 - (1 - AV)) * CH
            o.data.materials.append(m_); o["op"] = 1.0; return o
        def ao_mat():
            def b(nt):
                tc = nt.nodes.new("ShaderNodeTexCoord"); gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"
                mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.0, 2.0, 1.0); nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], gr.inputs["Vector"])
                pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.6; nt.links.new(gr.outputs["Fac"], pw.inputs[0])
                k = nt.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = P.get("wolf_ao", 0.8); nt.links.new(pw.outputs[0], k.inputs[0])
                tr = nt.nodes.new("ShaderNodeBsdfTransparent"); d = nt.nodes.new("ShaderNodeBsdfDiffuse"); d.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1)
                mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(k.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(d.outputs[0], mx.inputs[2]); return mx
            return mat("wolf_ao", b)
        M_ao = ao_mat()
        def wolf_img(name, xy, fn, yaw, s=1.0):
            m_ = img_mat(fn)
            sd = plane(name + "_side", m_, False); sd.hide_render = True; sd["op"] = 0.0      # kept for compatibility, not rendered
            tp = plane(name + "_card", m_, True); tp.location = (xy[0], xy[1], 0.012); tp.rotation_euler = (0, 0, yaw); tp.scale = (s, s, s)
            tp["yaw"] = yaw; tp.visible_shadow = False
            bpy.ops.mesh.primitive_plane_add(size=1, location=(xy[0], xy[1], 0.006)); ao = bpy.context.active_object; ao.name = name + "_ao"
            ao.data.materials.append(M_ao); ao.rotation_euler.z = yaw; ao.scale = (0.78 * s, 0.30 * s, 1); ao.visible_shadow = False
            WOLVES.append((sd, tp)); return sd, tp
        GSTATES = {}
        if os.path.exists(os.path.join(WD, "wolf_guard_sit.png")):   # 14.12.: the guard SITS upright, facing the camera (billboard); states sit/alert/look/blink swap
            import numpy as np
            for st in ("sit", "sit_alert", "sit_look", "sit_blink"):
                fn = "wolf_guard_%s.png" % st
                if not os.path.exists(os.path.join(WD, fn)): continue
                img = bpy.data.images.load(os.path.join(WD, fn)); w_, h_ = img.size
                px = np.empty(w_ * h_ * 4, np.float32); img.pixels.foreach_get(px); al_ = px.reshape(h_, w_, 4)[..., 3]
                rows = np.nonzero(al_.max(1) > 0.2)[0]; foot_row = rows.min() if len(rows) else 0          # pixels are stored bottom-up
                ppm = 900 / CW / P.get("guard_s", 1.0); gw, gh = w_ / ppm, h_ / ppm
                bpy.ops.mesh.primitive_plane_add(size=1); g_ = bpy.context.active_object; g_.name = "guard_" + st
                for v in g_.data.vertices: v.co.x = v.co.x * gw; v.co.y = (v.co.y + 0.5) * gh - foot_row / h_ * gh
                g_.data.materials.append(img_mat(fn)); g_["op"] = 1.0; g_["front"] = 1; g_["yaw"] = 0.0; g_.visible_shadow = True
                g_.location = (GUARD[0], GUARD[1], 0.0); g_.rotation_euler = (math.pi / 2, 0, 0); g_["ppm"] = ppm; g_["foot_row"] = float(foot_row)
                sd_ = plane("guard_side_" + st, img_mat(fn), False); sd_.hide_render = True; WOLVES.append((sd_, g_)); GSTATES[st] = g_
            bpy.ops.mesh.primitive_plane_add(size=1, location=(GUARD[0], GUARD[1], 0.006)); ao = bpy.context.active_object; ao.name = "guard_ao"
            ao.data.materials.append(M_ao); ao.scale = (0.45, 0.32, 1); ao.visible_shadow = False
            guard = (None, GSTATES["sit"])
        else:
            guard = wolf_img("guard", GUARD[:2], "wolf_guard_side.png", G_YAW, 1.0)
        for i, (xy, yw, s_) in enumerate(SLEEP):
            wolf_img("wolf%d" % i, xy, "wolf_sleep_side_a.png" if i % 2 == 0 else "wolf_sleep_side_b.png", yw, s_)
    else:
        guard = wolf("guard", GUARD, SIT_SIDE, SIT_TOP, math.radians(180), 1.05, flip=True)    # placeholder shapes
        for i in range(5):
            a = math.radians(40 + i * 70); x, y = PACK_C[0] + math.cos(a) * PACK_R, PACK_C[1] + math.sin(a) * PACK_R
            wolf("wolf%d" % i, (x, y, 0.0), SLEEP_SIDE, SLEEP_TOP, a + 1.57, 0.9 + 0.12 * ((i * 0.53) % 1), flip=(i % 2 == 1))
    # low ground fog (blue), thin: depth without milkiness
    if P.get("fog", 0.008) > 0:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(10, 0.9, 0.6)); fg = bpy.context.active_object; fg.name = "fog"; fg.scale = (30, 30, 1.2)
        fm = bpy.data.materials.new("fog"); fm.use_nodes = True; n2 = fm.node_tree; n2.nodes.remove(n2.nodes["Principled BSDF"])
        pv = n2.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = P.get("fog", 0.008); pv.inputs["Color"].default_value = (0.7, 0.8, 1.0, 1)
        n2.links.new(pv.outputs[0], n2.nodes["Material Output"].inputs["Volume"]); fg.data.materials.append(fm)
    return {"wolves": WOLVES, "guard": guard, "moon": moon, "sleepers": [(xy[0], xy[1]) for xy, yw, s_ in SLEEP], "guard_states": GSTATES if WD else {}}
