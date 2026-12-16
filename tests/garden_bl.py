# Blender-Test 13.12.2026: derselbe Garten wie die three.js-Testwelt, aber in Blender/Cycles (bpy 5.0.1 von PyPI).
# Nami bleibt 2D: Bildkarte (unveraenderte Zeichnung aus dem Rig) als Ebene IN der Szene + unsichtbare Schattenkarte zur Sonne.
# Aufruf: ~/bvenv/bin/python garden_bl.py <out.png> [frame-json]   (alles prozedural, keine Downloads)
import bpy, math, sys, json, random, os
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]   # blender.exe -b --python garden_bl.py -- out.png json
OUT = ARGS[0] if len(ARGS) > 0 else "/tmp/bl.png"
P = json.loads(ARGS[1]) if len(ARGS) > 1 and not os.path.isfile(ARGS[1]) else {}
if len(ARGS) > 1 and os.path.isfile(ARGS[1]): P = json.load(open(ARGS[1]))
RES = P.get("res", [1080, 1920]); SAMPLES = P.get("samples", 64)
CAM = P.get("cam", {"pos": [-1.9, -1.2, 0.48], "look": [0.35, 0.9, 0.26], "lens": 32})
NAMI = P.get("nami", {"img": "nami_walk.png", "foot": [0.3, 0.9], "h": 0.62, "foot_px": [800, 1300], "px": [1600, 1400], "size_px": 1000})
SUN_EL, SUN_AZ = P.get("sun", [9.0, 205.0])     # degrees: low golden-hour sun from behind-left

random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def path_x(y): return 0.55 * math.sin(y * 0.45) + 0.12 * y          # same path as garden.ts (garden z -> blender y)

# ---------------- materials ----------------
def mat(name, build):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); sh = build(nt); nt.links.new(sh.outputs[0], out.inputs[0]); return m
def noise(nt, scale, detail=6, rough=0.6, coord=None):
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
    if coord is not None: nt.links.new(coord, n.inputs["Vector"])
    return n
def ramp(nt, fac, stops):
    r = nt.nodes.new("ShaderNodeValToRGB"); el = r.color_ramp.elements
    el[0].position, el[0].color = stops[0][0], (*stops[0][1], 1); el[1].position, el[1].color = stops[-1][0], (*stops[-1][1], 1)
    for p, c in stops[1:-1]: e = el.new(p); e.color = (*c, 1)
    nt.links.new(fac, r.inputs[0]); return r
def principled(nt, col_out, rough=0.8, bump=None, bstr=0.3):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(col_out, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if bump is not None:
        bn = nt.nodes.new("ShaderNodeBump"); bn.inputs["Strength"].default_value = bstr; nt.links.new(bump, bn.inputs["Height"]); nt.links.new(bn.outputs[0], b.inputs["Normal"])
    return b
def srgb(h): h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

M_soil = mat("soil", lambda nt: principled(nt, ramp(nt, noise(nt, 18).outputs[0], [(0.3, srgb("#3d2b1e")), (0.55, srgb("#6b4d35")), (0.8, srgb("#8a6a4c"))]).outputs[0], 0.95, noise(nt, 40).outputs[0], 0.5))
M_lawn = mat("lawn", lambda nt: principled(nt, ramp(nt, noise(nt, 6).outputs[0], [(0.35, srgb("#23411f")), (0.7, srgb("#3f6a2c"))]).outputs[0], 0.95))
M_stone = mat("stone", lambda nt: principled(nt, ramp(nt, noise(nt, 9, 8).outputs[0], [(0.3, srgb("#6c665f")), (0.6, srgb("#a29b90")), (0.85, srgb("#b9b2a6"))]).outputs[0], 0.85, noise(nt, 25, 8).outputs[0], 0.6))
M_plaster = mat("plaster", lambda nt: principled(nt, ramp(nt, noise(nt, 4).outputs[0], [(0.4, srgb("#cdb69a")), (0.7, srgb("#e2d0b6"))]).outputs[0], 0.9, noise(nt, 60).outputs[0], 0.15))
M_bark = mat("bark", lambda nt: principled(nt, ramp(nt, noise(nt, 30, 8, 0.7).outputs[0], [(0.35, srgb("#2e231c")), (0.65, srgb("#6a5646"))]).outputs[0], 0.95, noise(nt, 30, 8).outputs[0], 0.8))
M_wood = mat("wood", lambda nt: principled(nt, ramp(nt, noise(nt, 12).outputs[0], [(0.3, srgb("#4a2e1d")), (0.7, srgb("#7a4f33"))]).outputs[0], 0.6))
M_roof = mat("roof", lambda nt: principled(nt, ramp(nt, noise(nt, 20).outputs[0], [(0.3, srgb("#4f271e")), (0.7, srgb("#8c4a3a"))]).outputs[0], 0.8))
def M_glow(col, s):
    def b(nt):
        e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*srgb(col), 1); e.inputs[1].default_value = s; return e
    return mat("glow" + col, b)
def M_red(nt): return principled(nt, nt.nodes.new("ShaderNodeRGB").outputs[0], 0.4)
M_ball = mat("ball", lambda nt: (lambda b: (b.inputs["Base Color"].__setattr__("default_value", (*srgb("#ff4b55"), 1)), b)[1])(nt.nodes.new("ShaderNodeBsdfPrincipled")))
# grass strands: colour along the blade (Hair Info Intercept), slight translucency
def grass_mat(nt):
    hi = nt.nodes.new("ShaderNodeHairInfo"); col = ramp(nt, hi.outputs["Intercept"], [(0.0, srgb("#1c3a18")), (0.6, srgb("#4f8a33")), (1.0, srgb("#8fbf55"))])
    var = noise(nt, 3, 2); mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.inputs[0].default_value = 0.25
    nt.links.new(col.outputs[0], mix.inputs[6]); nt.links.new(var.outputs[1], mix.inputs[7])
    b = principled(nt, mix.outputs[2], 0.6); b.inputs["Subsurface Weight"].default_value = 0.0
    tr = nt.nodes.new("ShaderNodeBsdfTranslucent"); nt.links.new(mix.outputs[2], tr.inputs[0])
    ms = nt.nodes.new("ShaderNodeMixShader"); ms.inputs[0].default_value = 0.25; nt.links.new(b.outputs[0], ms.inputs[1]); nt.links.new(tr.outputs[0], ms.inputs[2]); return ms
M_grass = mat("grass", grass_mat)

# leaf image (alpha) generated in Blender: a sprig of leaves on transparent
def leaf_image():
    W = 128; img = bpy.data.images.new("leaf", W, W, alpha=True); px = [0.0] * (W * W * 4); rnd = random.Random(7)
    for k in range(14):
        a = rnd.random() * 6.283; r = 30 + rnd.random() * 70; cx, cy = 128 + math.cos(a) * r, 128 + math.sin(a) * r; L = 30 + rnd.random() * 18; ang = a + 1.57 + (rnd.random() - 0.5)
        ca, sa = math.cos(ang), math.sin(ang); shade = 0.75 + rnd.random() * 0.25
        for y in range(int(cy - L - 2), int(cy + L + 2)):
            for x in range(int(cx - L - 2), int(cx + L + 2)):
                if not (0 <= x < W and 0 <= y < W): continue
                dx, dy = x - cx, y - cy; u, v = dx * ca + dy * sa, -dx * sa + dy * ca
                if (u / (L * 0.42)) ** 2 + (v / L) ** 2 <= 1:
                    i = (y * W + x) * 4; px[i:i + 4] = [0.85 * shade, 1.0 * shade, 0.62 * shade, 1.0]
    img.pixels = px; img.pack(); return img
LEAF = leaf_image()
def leaf_mat(col):
    def b(nt):
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = LEAF; mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1
        nt.links.new(tx.outputs[0], mul.inputs[6]); mul.inputs[7].default_value = (*srgb(col), 1)
        pb = principled(nt, mul.outputs[2], 0.6); tr = nt.nodes.new("ShaderNodeBsdfTranslucent"); nt.links.new(mul.outputs[2], tr.inputs[0])
        ms = nt.nodes.new("ShaderNodeMixShader"); ms.inputs[0].default_value = 0.3; nt.links.new(pb.outputs[0], ms.inputs[1]); nt.links.new(tr.outputs[0], ms.inputs[2])
        tp = nt.nodes.new("ShaderNodeBsdfTransparent"); m2 = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(tx.outputs[1], m2.inputs[0]); nt.links.new(tp.outputs[0], m2.inputs[1]); nt.links.new(ms.outputs[0], m2.inputs[2]); return m2
    return mat("leaf" + col, b)

# ---------------- geometry helpers ----------------
def obj(mesh_op, name, m=None, **kw):
    mesh_op(**kw); o = bpy.context.active_object; o.name = name
    if m: o.data.materials.append(m)
    return o
def box(name, size, loc, m, rot=(0, 0, 0)):
    o = obj(bpy.ops.mesh.primitive_cube_add, name, m, size=1, location=loc, rotation=rot); o.scale = size; return o

# ground: big plane + finer lawn patch with displaced edges far away
g = obj(bpy.ops.mesh.primitive_plane_add, "ground", M_lawn, size=80, location=(0, 10, 0))
# path ribbon
import bmesh
me = bpy.data.meshes.new("path"); bm = bmesh.new(); N = 120; rows = []
for i in range(N + 1):
    y = -2.6 + 11.6 * i / N; x = path_x(y); w = 0.46 + 0.06 * math.sin(y * 3.1)
    rows.append((bm.verts.new((x - w, y, 0.006)), bm.verts.new((x + w, y, 0.006))))
for i in range(N): bm.faces.new((rows[i][0], rows[i][1], rows[i + 1][1], rows[i + 1][0]))
bm.to_mesh(me); po = bpy.data.objects.new("path", me); sc.collection.objects.link(po); me.materials.append(M_soil)
for i in range(9):
    y = -1.6 + i * 1.05; x = path_x(y) + (0.08 if i % 2 else -0.08); r = 0.24 + 0.05 * math.sin(i * 2.3)
    s = obj(bpy.ops.mesh.primitive_cylinder_add, "stone%d" % i, M_stone, radius=r, depth=0.05, vertices=28, location=(x, y, 0.02)); s.scale = (1.25, 0.9, 1); s.rotation_euler.z = i * 0.7
    bv = s.modifiers.new("bv", "BEVEL"); bv.width = 0.012; bv.segments = 3

# lawn patch with hair grass; density weight = distance from path (none on the path)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=160, y_subdivisions=260, size=1, location=(0.6, 3.4, 0)); lawn = bpy.context.active_object; lawn.name = "lawn"
lawn.scale = (7.2, 12.4, 1); bpy.ops.object.transform_apply(scale=True); lawn.data.materials.append(M_lawn); lawn.data.materials.append(M_grass)
vg = lawn.vertex_groups.new(name="dens")
for v in lawn.data.vertices:
    wv = lawn.matrix_world @ v.co; x, y = wv.x, wv.y; d = abs(x - path_x(y)) - 0.44
    w = 0.0 if (y < -2.3) else max(0.0, min(1.0, 0.25 + d * 1.6)) if d > 0 else 0.0
    vg.add([v.index], w, "REPLACE")
ps = lawn.modifiers.new("grass", "PARTICLE_SYSTEM").particle_system; pst = ps.settings
pst.type = "HAIR"; pst.count = P.get("grass", 60000); pst.use_advanced_hair = False
pst.child_type = "INTERPOLATED"; pst.child_percent = 12; pst.rendered_child_count = 12; pst.child_radius = 0.06; pst.roughness_2 = 0.03; pst.roughness_endpoint = 0.02
pst.material = 2; pst.root_radius = 0.0022; pst.tip_radius = 0.0002; pst.use_close_tip = True if hasattr(pst, "use_close_tip") else False
pst.normal_factor = 1.0; pst.factor_random = P.get("grand", 0.0); pst.length_random = 0.5 if hasattr(pst, "length_random") else 0
# factor_random 0.25 machte die Halme ~1 m lang (auf Maurices PC gemessen), daher Standard 0
pst.kink = "WAVE" if False else "NO"; pst.display_step = 3; pst.render_step = 3
ps.vertex_group_density = "dens"; ps.vertex_group_length = "dens"
if hasattr(pst, "brownian_factor"): pst.brownian_factor = 0.02
pst.radius_scale = P.get("grad", 0.4); pst.hair_length = P.get("glen", 0.13); print("GRASS len", pst.hair_length, "count", pst.count)

# house: wall with door opening, door frame, warm interior + lamp, roof, window
for x, wd in ((-3.35, 5.7), (3.35, 5.7)): box("wall", (wd, 0.3, 4.2), (x, -3.15, 2.1), M_plaster)
box("lintel", (1.0, 0.3, 1.95), (0, -3.15, 3.22), M_plaster)
for x in (-0.56, 0.56): box("jamb", (0.12, 0.36, 2.32), (x, -3.1, 1.16), M_wood)
box("head", (1.24, 0.36, 0.12), (0, -3.1, 2.3), M_wood)
box("step", (1.5, 0.9, 0.16), (0, -2.55, 0.08), M_stone)
box("floor", (3.2, 3.2, 0.02), (0, -4.75, 0.0), M_wood); box("back", (3.2, 0.1, 3.0), (0, -6.3, 1.5), M_plaster)
for sd in (-1, 1): box("side", (0.1, 3.2, 3.0), (sd * 1.6, -4.75, 1.5), M_plaster)
box("ceil", (3.2, 3.2, 0.05), (0, -4.75, 3.0), M_plaster)
bpy.ops.object.light_add(type="POINT", location=(0, -4.6, 2.4)); L = bpy.context.active_object; L.data.energy = 120; L.data.color = (1.0, 0.7, 0.42); L.data.shadow_soft_size = 0.1
box("win", (1.1, 0.02, 1.2), (2.3, -2.99, 1.75), M_glow("#ffc27a", 3.0))
roof = box("roof", (12.5, 3.4, 0.12), (0, -4.3, 4.85), M_roof, rot=(-0.5, 0, 0))
box("lampbox", (0.12, 0.08, 0.16), (0.9, -2.95, 1.95), M_glow("#ffd59a", 8.0))
bpy.ops.object.light_add(type="POINT", location=(0.9, -2.7, 1.9)); L2 = bpy.context.active_object; L2.data.energy = 15; L2.data.color = (1.0, 0.68, 0.38); L2.data.shadow_soft_size = 0.05
# lanterns along the path
for x, y in ((-1.05, 0.7), (-0.95, 3.1)):
    obj(bpy.ops.mesh.primitive_cylinder_add, "lpost", M_wood, radius=0.025, depth=0.95, location=(x, y, 0.475))
    box("lglass", (0.13, 0.13, 0.17), (x, y, 1.03), M_glow("#ffd08a", 6.0))
    bpy.ops.object.light_add(type="POINT", location=(x, y, 1.0)); l = bpy.context.active_object; l.data.energy = 8; l.data.color = (1.0, 0.7, 0.4)
# fence
for i in range(12): box("post", (0.1, 0.1, 1.05), (-2.6, -2.4 + i, 0.52), M_wood)
for z in (0.35, 0.82): box("rail", (0.05, 11.2, 0.1), (-2.58, 3.1, z), M_wood)
# ball
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=(path_x(4.7) + 0.04, 4.7, 0.09), segments=48, ring_count=24); ball = bpy.context.active_object; ball.data.materials.append(M_ball); bpy.ops.object.shade_smooth()

# trees: recursive branches (tapered cylinders) + leaf clouds (hair particles instancing a leaf card)
leaf_card = obj(bpy.ops.mesh.primitive_plane_add, "leafcard", None, size=1, location=(0, 0, -50)); leaf_card.hide_render = False
def limb(a, b, r0, r1):
    d = b - a; L = d.length
    o = obj(bpy.ops.mesh.primitive_cone_add, "limb", M_bark, radius1=r0, radius2=r1, depth=L, vertices=10, location=(a + b) / 2)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); return o
def leaf_cloud(c, rad, n, size, col):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1, location=c); e = bpy.context.active_object; e.scale = rad; e.name = "crown"
    lc = leaf_card.copy(); lc.data = leaf_card.data.copy(); lc.data.materials.append(leaf_mat(col)); sc.collection.objects.link(lc); lc.location = (0, 0, -50)
    p = e.modifiers.new("lv", "PARTICLE_SYSTEM").particle_system; s = p.settings; s.type = "HAIR"; s.count = n; s.hair_length = 1; s.render_type = "OBJECT"; s.instance_object = lc
    s.particle_size = size; s.size_random = 0.5; s.use_rotations = True; s.rotation_mode = "NOR"; s.phase_factor_random = 2.0; s.rotation_factor_random = 0.6
    s.emit_from = "VOLUME"; s.distribution = "RAND"; e.show_instancer_for_render = False; s.use_advanced_hair = True
def tree(x, y, h, crown, col, seed, leaves=1600):
    rnd = random.Random(seed); tips = []
    def grow(a, d, L, r, depth):
        b = a + d * L; limb(a, b, r, r * 0.68)
        if depth == 0: tips.append(b); return
        nb = 2 if depth == 3 else 2 + (1 if rnd.random() > 0.5 else 0)
        for i in range(nb):
            az = i / nb * 6.283 + rnd.random() * 1.6; tl = 0.45 + rnd.random() * 0.35
            nd = (d * math.cos(tl) + Vector((math.cos(az), math.sin(az), 0)) * math.sin(tl)).normalized(); nd.z = max(0.25, nd.z); nd.normalize()
            grow(b, nd, L * (0.62 + 0.15 * rnd.random()), r * 0.68, depth - 1)
    grow(Vector((x, y, -0.05)), Vector((0, 0, 1)), h * 0.42, 0.07 * h, 3)
    per = leaves // len(tips)
    for t in tips: leaf_cloud(t + Vector((0, 0, crown * 0.15)), (crown * 0.55, crown * 0.55, crown * 0.42), per, 0.42 * crown / 1.4, col)
    leaf_cloud(Vector((x, y, h * 0.78)), (crown * 0.8, crown * 0.8, crown * 0.5), int(per * 1.2), 0.5 * crown / 1.4, col)
for (x, y, h, cr, col, sd) in ((-4.8, 3.8, 3.4, 1.5, "#6f9a4c", 2), (4.6, 7.2, 3.8, 1.7, "#7aa253", 5), (1.4, 12.5, 4.4, 2.0, "#668f46", 9), (-6.5, 10.5, 4.0, 1.8, "#76994c", 4), (7.5, 1.5, 3.2, 1.4, "#80a756", 7)):
    tree(x, y, h, cr, col, sd)
for i in range(12):
    a = -1.5 + 3.0 * i / 11; r = 15 + 7 * ((i * 0.37) % 1); h = 4.5 + 2.5 * ((i * 0.61) % 1)
    tree(math.sin(a) * r, 4 + math.cos(a) * r, h, h * 0.42, "#6c8f4c", 20 + i, 600)
for (x, y, r, col) in ((-1.9, -2.2, 0.55, "#6f9a4c"), (1.8, -2.3, 0.5, "#7aa653"), (3.6, 2.6, 0.7, "#6a9248"), (-3.5, 6.5, 0.8, "#749b4c")):
    leaf_cloud(Vector((x, y, r * 0.55)), (r, r, r * 0.6), int(700 * r), 0.25, col)

# ---------------- Nami: 2D card in the 3D world ----------------
def nami_card():
    img = bpy.data.images.load(os.path.join(HERE, NAMI["img"])); W, H = NAMI["px"]; S = NAMI["size_px"]; hm = NAMI["h"]; fx, fy = NAMI["foot_px"]
    w, h = W / S * hm, H / S * hm
    def card_mat(shadow_only):
        def b(nt):
            tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img; tx.interpolation = "Cubic"; tp = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(tx.outputs[1], mx.inputs[0]); nt.links.new(tp.outputs[0], mx.inputs[1])
            if shadow_only: d = nt.nodes.new("ShaderNodeBsdfDiffuse"); nt.links.new(d.outputs[0], mx.inputs[2]); return mx
            # identity: the drawing keeps its own colours (emission) and ADDITIONALLY takes the scene light (diffuse): shade, warm lamps, sky
            em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(tx.outputs[0], em.inputs[0]); em.inputs[1].default_value = P.get("nami_emit", 0.55)
            df = nt.nodes.new("ShaderNodeBsdfDiffuse"); nt.links.new(tx.outputs[0], df.inputs[0])
            ad = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(em.outputs[0], ad.inputs[0]); nt.links.new(df.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], mx.inputs[2]); return mx
        return mat("nami_shadow" if shadow_only else "nami", b)
    objs = []
    for shadow_only in (False, True):
        bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.active_object; o.name = "nami_caster" if shadow_only else "nami_card"
        o.scale = (w, h, 1); o.data.materials.append(card_mat(shadow_only))
        # move mesh so the foot pixel sits at the object origin
        for v in o.data.vertices: v.co.x -= (fx / W - 0.5); v.co.y += (fy / H - 0.5)
        if shadow_only: o.visible_camera = False; o.visible_diffuse = False; o.visible_glossy = False; o.visible_transmission = False; o.visible_volume_scatter = False
        else: o.visible_shadow = False
        objs.append(o)
    return objs
card, caster = nami_card()
foot = Vector((NAMI["foot"][0], NAMI["foot"][1], P.get("foot_z", 0.006)))
camp, look = Vector(CAM["pos"]), Vector(CAM["look"])
for o in (card, caster): o.location = foot
# card faces the camera (billboard around the vertical axis: she stands upright in the world)
dv = camp - foot; card.rotation_euler = (math.pi / 2, 0, math.atan2(dv.y, dv.x) + math.pi / 2)
# caster faces the sun
sun_dir = Vector((math.cos(math.radians(SUN_EL)) * math.sin(math.radians(SUN_AZ)), math.cos(math.radians(SUN_EL)) * math.cos(math.radians(SUN_AZ)), math.sin(math.radians(SUN_EL))))
caster.rotation_euler = (math.pi / 2, 0, math.atan2(sun_dir.y, sun_dir.x) + math.pi / 2)

# ---------------- light: physical sky + sun ----------------
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; nt.nodes.clear()
sky = nt.nodes.new("ShaderNodeTexSky")
if hasattr(sky, "sky_type"):
    for t in ("NISHITA", "MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "HOSEK_WILKIE"):  # 5.3: NISHITA gone
        try: sky.sky_type = t; break
        except Exception: pass
try: sky.sun_elevation = math.radians(SUN_EL); sky.sun_rotation = math.radians(SUN_AZ + 180); sky.air_density = 1.4; sky.dust_density = 3.0
except Exception as e: print("sky", e)
bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs[1].default_value = P.get("sky_str", 0.35); wo = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(sky.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], wo.inputs[0])
bpy.ops.object.light_add(type="SUN"); sun = bpy.context.active_object; sun.data.energy = P.get("sun_str", 3.2); sun.data.angle = math.radians(1.2); sun.data.color = (1.0, 0.78, 0.55)
sun.rotation_euler = (-sun_dir).to_track_quat("-Z", "Y").to_euler()
# atmosphere: very thin volume for depth haze (atmospheric perspective)
if P.get("haze", 0.012) > 0:
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 12, 6)); hz = bpy.context.active_object; hz.scale = (70, 70, 14)
    hm_ = bpy.data.materials.new("haze"); hm_.use_nodes = True; n2 = hm_.node_tree; n2.nodes.remove(n2.nodes["Principled BSDF"])
    pv = n2.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = P.get("haze", 0.012); pv.inputs["Color"].default_value = (0.85, 0.82, 0.95, 1)
    n2.links.new(pv.outputs[0], n2.nodes["Material Output"].inputs["Volume"]); hz.data.materials.append(hm_)

# ---------------- camera + render ----------------
bpy.ops.object.camera_add(location=camp); cam = bpy.context.active_object; sc.camera = cam
cam.rotation_euler = (look - camp).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = CAM["lens"]; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
cam.data.dof.use_dof = True; cam.data.dof.focus_distance = (foot + Vector((0, 0, 0.25)) - camp).length; cam.data.dof.aperture_fstop = P.get("fstop", 2.2)
r = sc.render; r.engine = P.get("engine", "CYCLES"); r.resolution_x, r.resolution_y = RES; r.resolution_percentage = 100; r.filepath = OUT; r.image_settings.file_format = "PNG"
sc.cycles.device = "CPU"
if P.get("gpu"):
    cp = bpy.context.preferences.addons["cycles"].preferences
    for be in ("OPTIX", "CUDA", "HIP", "METAL"):
        try: cp.compute_device_type = be; cp.get_devices(); break
        except Exception: pass
    for d in cp.devices: d.use = (d.type != "CPU")
    sc.cycles.device = "GPU"; print("GPU backend", cp.compute_device_type)
sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 24
try: sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
except Exception as e: print("view", e)
sc.view_settings.exposure = P.get("exposure", 0.0)
r.threads_mode = "FIXED"; r.threads = os.cpu_count()
if r.engine == "BLENDER_EEVEE":
    ee = sc.eevee; ee.taa_render_samples = SAMPLES
    for k, v in (("use_raytracing", True), ("use_shadows", True), ("shadow_ray_count", 2), ("shadow_step_count", 8), ("use_volumetric_shadows", True), ("volumetric_tile_size", "4"), ("fast_gi_method", "GLOBAL_ILLUMINATION")):
        try: setattr(ee, k, v)
        except Exception as e: print("eevee", k, e)
    sun.data.shadow_maximum_resolution = 0.002 if hasattr(sun.data, "shadow_maximum_resolution") else None
import time; t0 = time.time(); bpy.ops.render.render(write_still=True); print("RENDER_SECONDS", round(time.time() - t0, 1))
