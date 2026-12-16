# F22 Schlafzimmer (13.12.2026). Koordinaten nach Absprache: Matratze oben z 0.55, Bett x +-0.8, y 0 (Fussende) .. 2.0 (Kopf),
# Nami-Fusspunkt (0, 0.25, 0.55). Tuer in der linken Wand (x -2.2), Fenster in der rechten Wand (x +2.2) -> Morgensonne faellt
# als Streifen (Fensterkreuz) ueber Bett und Boden, Staub im Strahl. Rein prozedural.
import bpy, math, random
from mathutils import Vector
import bedroom_night
from wlib import srgb, mat, noise, ramp, principled, emission, obj, box, wood_mat, fabric_mat, plaster_mat

ROOM = dict(x0=-2.2, x1=2.2, y0=-2.8, y1=2.45, h=2.6)
WIN = dict(y0=-0.35, y1=1.25, z0=0.85, z1=2.15)       # opening in the right wall (x = +2.2)
DOOR = dict(y0=0.95, y1=1.85, z1=2.05)                  # opening in the left wall (x = -2.2)

def build(P):
    random.seed(4); sc = bpy.context.scene; R = ROOM; NIGHT = bool(P.get("night"))
    M_wall = plaster_mat("wall", "#e9dccb", "#f3e9dc")
    M_wall2 = plaster_mat("wall_accent", "#c9d3c4", "#d6dfd1")       # soft blue-green wall behind the bed
    M_floor = wood_mat("floor", "#6b4428", "#9a6a43", (1, 14, 1), 0.45)
    M_wood = wood_mat("bedwood", "#5a3a24", "#835a3b")
    M_door = wood_mat("door", "#c9b79c", "#ddd0b9", (1, 6, 1), 0.5)
    M_white = mat("white_paint", lambda nt: principled(nt, srgb("#efe9df"), 0.5))
    M_sheet = fabric_mat("sheet", "#e8e4dc", "#f4f1ea", 60, 0.3)
    M_duvet = fabric_mat("duvet", *P.get("duvet_c", ["#d6e3ea", "#eaf1f4"]), 30, 0.5)   # V03: Farbe ueberschreibbar
    M_throw = fabric_mat("throw", "#c9a77a", "#dcc09a", 90, 0.4)          # warm mustard blanket at the foot end
    M_pillow = fabric_mat("pillow", "#f1ede6", "#fbf9f5", 50, 0.3)
    M_rug = fabric_mat("rug", "#b5634a", "#c97d5f", 120, 0.2)
    M_curtain = fabric_mat("curtain", "#e4cfa6", "#f0dfbd", 20, 0.3)
    M_metal = mat("brass", lambda nt: (lambda b: (b.inputs["Metallic"].__setattr__("default_value", 1.0), b)[1])(principled(nt, srgb("#c9a45c"), 0.3)))
    M_shade = mat("lampshade", lambda nt: principled(nt, srgb("#f5ead2"), 0.7))
    M_frame = wood_mat("frame", "#2e2a26", "#3f3a34")
    M_art1 = emission(srgb("#f2c46d"), 0.0, "art1"); M_art1 = mat("art1", lambda nt: principled(nt, srgb("#e7a65a"), 0.8))
    M_art2 = mat("art2", lambda nt: principled(nt, srgb("#6f9fb0"), 0.8))
    M_plant = mat("plant", lambda nt: principled(nt, srgb("#4f7d3a"), 0.6))
    M_pot = mat("pot", lambda nt: principled(nt, srgb("#c8734f"), 0.7))

    x0, x1, y0, y1, H = R["x0"], R["x1"], R["y0"], R["y1"], R["h"]; t = 0.12
    # floor, ceiling, back wall (behind the bed), front wall (behind the start camera) is left open
    box("floor", (x1 - x0, y1 - y0, 0.04), ((x0 + x1) / 2, (y0 + y1) / 2, -0.02), M_floor)
    ceil = box("ceiling", (x1 - x0 + 0.3, y1 - y0 + 0.3, t), ((x0 + x1) / 2, (y0 + y1) / 2, H + t / 2), M_wall)
    box("wall_back", (x1 - x0 + 0.3, t, H), ((x0 + x1) / 2, y1 + t / 2, H / 2), M_wall2)
    box("wall_front", (x1 - x0 + 0.3, t, H), ((x0 + x1) / 2, y0 - t / 2, H / 2), M_wall)
    # right wall with window opening
    W = WIN
    box("wallR_a", (t, W["y0"] - y0, H), (x1 + t / 2, (y0 + W["y0"]) / 2, H / 2), M_wall)
    box("wallR_b", (t, y1 - W["y1"], H), (x1 + t / 2, (W["y1"] + y1) / 2, H / 2), M_wall)
    box("wallR_low", (t, W["y1"] - W["y0"], W["z0"]), (x1 + t / 2, (W["y0"] + W["y1"]) / 2, W["z0"] / 2), M_wall)
    box("wallR_top", (t, W["y1"] - W["y0"], H - W["z1"]), (x1 + t / 2, (W["y0"] + W["y1"]) / 2, (W["z1"] + H) / 2), M_wall)
    # window frame + cross (casts the striped light), sill
    wy, wz = (W["y0"] + W["y1"]) / 2, (W["z0"] + W["z1"]) / 2; fw = 0.05
    for (sy, sz, py, pz) in ((W["y1"] - W["y0"], fw, wy, W["z0"] + fw / 2), (W["y1"] - W["y0"], fw, wy, W["z1"] - fw / 2), (W["y1"] - W["y0"], fw * 0.7, wy, wz),
                             (fw, W["z1"] - W["z0"], W["y0"] + fw / 2, wz), (fw, W["z1"] - W["z0"], W["y1"] - fw / 2, wz), (fw * 0.7, W["z1"] - W["z0"], wy, wz)):
        box("winframe", (0.07, sy, sz), (x1 + 0.03, py, pz), M_white)
    box("sill", (0.22, W["y1"] - W["y0"] + 0.16, 0.04), (x1 - 0.05, wy, W["z0"] - 0.02), M_white)
    # curtains: wavy panels left/right of the window, open
    for side, yy in ((-1, W["y0"] - 0.22), (1, W["y1"] + 0.22)):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=2, size=1, location=(0, 0, 0)); c = bpy.context.active_object; c.name = "curtain"
        for v in c.data.vertices:
            u = v.co.x + 0.5; v.co = Vector((0.04 * math.sin(u * 28) , (u - 0.5) * 0.42, (v.co.y + 0.5) * 2.35))
        c.location = (x1 - 0.1, yy, 0.12); c.data.materials.append(M_curtain)
        sd = c.modifiers.new("sol", "SOLIDIFY"); sd.thickness = 0.01
    box("curtain_rod", (0.03, W["y1"] - W["y0"] + 1.1, 0.03), (x1 - 0.1, wy, 2.48), M_metal)
    # left wall with door opening + door (slightly ajar, dark gap = something could come in)
    D = DOOR
    box("wallL_a", (t, D["y0"] - y0, H), (x0 - t / 2, (y0 + D["y0"]) / 2, H / 2), M_wall)
    box("wallL_b", (t, y1 - D["y1"], H), (x0 - t / 2, (D["y1"] + y1) / 2, H / 2), M_wall)
    box("wallL_top", (t, D["y1"] - D["y0"], H - D["z1"]), (x0 - t / 2, (D["y0"] + D["y1"]) / 2, (D["z1"] + H) / 2), M_wall)
    for yy in (D["y0"] - 0.04, D["y1"] + 0.04): box("doorjamb", (0.16, 0.08, D["z1"] + 0.08), (x0 + 0.01, yy, (D["z1"] + 0.08) / 2), M_white)
    box("doorhead", (0.16, D["y1"] - D["y0"] + 0.16, 0.08), (x0 + 0.01, (D["y0"] + D["y1"]) / 2, D["z1"] + 0.04), M_white)
    dw = D["y1"] - D["y0"]
    door = box("door", (0.045, dw, D["z1"] - 0.01), (0, dw / 2, (D["z1"] - 0.01) / 2), M_door)
    bpy.ops.object.transform_apply(location=True, scale=True); door.location = (x0 - 0.02, D["y0"], 0); door.rotation_euler.z = math.radians(P.get("door_open", 14))
    for (py, pz, sy, sz) in ((dw * 0.5, 1.45, dw * 0.7, 0.75), (dw * 0.5, 0.5, dw * 0.7, 0.7)):   # raised panels
        pnl = box("doorpanel", (0.01, sy, sz), (0.03, py, pz), M_door); pnl.parent = door
    knob = obj(bpy.ops.mesh.primitive_uv_sphere_add, "knob", M_metal, radius=0.03, location=(0.05, dw - 0.09, 1.0)); knob.parent = door
    # dark hallway behind the door
    box("hall_floor", (2.0, 2.0, 0.04), (x0 - 1.1, (D["y0"] + D["y1"]) / 2, -0.02), M_floor)
    box("hall_wall", (0.1, 2.0, H), (x0 - 2.0, (D["y0"] + D["y1"]) / 2, H / 2), M_wall)
    box("hall_ceil", (2.0, 2.0, 0.1), (x0 - 1.1, (D["y0"] + D["y1"]) / 2, H + 0.05), M_wall)
    for yy in (D["y0"] - 0.9, D["y1"] + 0.9): box("hall_side", (2.0, 0.1, H), (x0 - 1.1, yy, H / 2), M_wall)
    # skirting boards
    box("skirt_back", (x1 - x0, 0.02, 0.08), ((x0 + x1) / 2, y1 - 0.01, 0.04), M_white)

    # ---- bed ----
    box("bedframe", (1.74, 2.12, 0.28), (0, 1.0, 0.2), M_wood, bevel=0.015)
    for xx in (-0.82, 0.82):
        for yy in (-0.02, 2.02): box("bedleg", (0.07, 0.07, 0.08), (xx, yy, 0.04), M_wood)
    box("footboard", (1.78, 0.06, 0.18), (0, -0.06, 0.43), M_wood, bevel=0.01)        # low footboard: Nami stays visible
    box("headboard", (1.84, 0.08, 1.2), (0, 2.1, 0.62), M_wood, bevel=0.02)
    box("mattress", (1.6, 2.0, 0.21), (0, 1.0, 0.445), M_sheet, bevel=0.04)          # top at 0.55
    # duvet: subdivided slab with soft folds, covers the head part; foot end shows the throw blanket where Nami sits
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=60, size=1, location=(0, 0, 0)); dv = bpy.context.active_object; dv.name = "duvet"
    rnd = random.Random(2)
    for v in dv.data.vertices:
        u, w = v.co.x + 0.5, v.co.y + 0.5; X = (u - 0.5) * 1.95; Y = 0.55 + w * 1.25
        edge = max(0.0, abs(X) - 0.8)                                   # hangs down over the sides
        z = 0.62 - edge * 1.6 + 0.018 * math.sin(Y * 9 + X * 3) + 0.012 * math.sin(X * 13 - Y * 4) - 0.03 * max(0.0, 0.62 - Y) * 3
        if NIGHT: z += bedroom_night.duvet_bulge(X, Y)
        v.co = Vector((max(-0.86, min(0.86, X)), Y, max(0.30, z)))
    dv.data.materials.append(M_duvet); sd = dv.modifiers.new("sol", "SOLIDIFY"); sd.thickness = 0.03; dv.modifiers.new("sub", "SUBSURF").levels = 1
    bpy.ops.object.shade_smooth()
    # throw blanket at the foot end, folded, top just below Nami's paws
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=50, y_subdivisions=12, size=1, location=(0, 0, 0)); th = bpy.context.active_object; th.name = "throw"
    for v in th.data.vertices:
        u, w = v.co.x + 0.5, v.co.y + 0.5; X = (u - 0.5) * 1.95; Y = -0.02 + w * 0.6
        edge = max(0.0, abs(X) - 0.8); z = 0.556 - edge * 1.8 + 0.004 * math.sin(X * 10)
        v.co = Vector((max(-0.85, min(0.85, X)), Y, max(0.33, z)))
    th.data.materials.append(M_throw); sd = th.modifiers.new("sol", "SOLIDIFY"); sd.thickness = 0.012; sd.offset = -1; th.modifiers.new("sub", "SUBSURF").levels = 1
    bpy.ops.object.shade_smooth()
    for xx in (-0.42, 0.42):
        pl = obj(bpy.ops.mesh.primitive_cube_add, "pillow", M_pillow, size=1, location=(xx, 1.82, 0.66)); pl.scale = (0.66, 0.36, 0.14)
        bpy.ops.object.transform_apply(scale=True); pl.modifiers.new("sub", "SUBSURF").levels = 3; cs = pl.modifiers.new("cast", "CAST"); cs.factor = 0.55; bpy.ops.object.shade_smooth()
    # nightstands + lamps (the left lamp off, the right lamp off: morning)
    for xx in (-1.22, 1.22):
        box("nightstand", (0.48, 0.42, 0.52), (xx, 1.9, 0.26), M_wood, bevel=0.01)
        ly = 2.0 if NIGHT else 1.9
        obj(bpy.ops.mesh.primitive_cylinder_add, "lampfoot", M_metal, radius=0.06, depth=0.32, location=(xx, ly, 0.68))
        obj(bpy.ops.mesh.primitive_cone_add, "lampshade", M_shade, radius1=0.17, radius2=0.11, depth=0.2, location=(xx, ly, 0.92))
    obj(bpy.ops.mesh.primitive_cylinder_add, "book", M_art1, radius=0.0, depth=0.0, location=(0, 0, -5))
    if not NIGHT: box("book1", (0.2, 0.15, 0.03), (-1.15, 1.8, 0.535), M_art2); box("book2", (0.18, 0.13, 0.025), (-1.13, 1.79, 0.56), M_art1)
    else: box("book1", (0.2, 0.15, 0.03), (1.25, 1.75, 0.535), M_art2)
    # pictures above the bed
    for (xx, w_, h_, m_) in ((-0.45, 0.42, 0.55, M_art1), (0.4, 0.55, 0.42, M_art2)):
        box("picframe", (w_ + 0.05, 0.03, h_ + 0.05), (xx, y1 - 0.02, 1.62), M_frame); box("pic", (w_, 0.01, h_), (xx, y1 - 0.04, 1.62), m_)
    # rug + plant + dresser for depth
    rg = box("rug", (1.9, 1.3, 0.012), (0.15, -0.9, 0.006), M_rug)
    box("dresser", (0.5, 1.1, 0.85), (x0 + 0.27, -1.6, 0.425), M_wood, bevel=0.01)
    obj(bpy.ops.mesh.primitive_cylinder_add, "pot", M_pot, radius=0.13, depth=0.26, location=(x1 - 0.35, -1.9, 0.13))
    for i in range(9):
        a = i * 0.7; L_ = 0.35 + 0.15 * ((i * 0.37) % 1)
        lf = obj(bpy.ops.mesh.primitive_cone_add, "leafp", M_plant, radius1=0.05, radius2=0.0, depth=L_, location=(x1 - 0.35 + math.cos(a) * 0.05, -1.9 + math.sin(a) * 0.05, 0.26 + L_ / 2))
        lf.rotation_euler = (math.cos(a) * 0.4, math.sin(a) * 0.4, 0)

    NX = bedroom_night.build_night(P, R, WIN, DOOR) if NIGHT else {}
    # outside the window: bright morning garden (ground + soft trees) so the window is not a blank hole
    M_out = mat("outside_grass", lambda nt: principled(nt, srgb("#7fae55"), 0.9))
    if not NIGHT: box("outside_ground", (30, 30, 0.05), (x1 + 15.5, 0.5, -0.3), M_out)
    M_tree = mat("outside_tree", lambda nt: principled(nt, srgb("#5f8f45"), 0.8))
    for (xx, yy, r) in (() if NIGHT else ((5.5, -3.2, 1.2), (7.0, 4.2, 1.6), (12, 5.5, 1.8), (6.5, 6.5, 1.4))):   # outside the sun beam
        tr = obj(bpy.ops.mesh.primitive_ico_sphere_add, "outside_tree", M_tree, subdivisions=3, radius=r, location=(xx, yy, r + 0.6))

    # volume in the room: makes the sun beams visible (stronger than the garden haze)
    if P.get("beam", 0.025) > 0:
        bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, H / 2)); hz = bpy.context.active_object; hz.name = "room_haze"
        hz.scale = (x1 - x0 - 0.02, y1 - y0 - 0.02, H - 0.02)
        hm = bpy.data.materials.new("room_haze"); hm.use_nodes = True; n2 = hm.node_tree; n2.nodes.remove(n2.nodes["Principled BSDF"])
        pv = n2.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = P.get("beam", 0.025) * (0.35 if "EEVEE" in P.get("engine", "") else 1.0); pv.inputs["Color"].default_value = (1.0, 0.97, 0.92, 1)
        try: pv.inputs["Anisotropy"].default_value = 0.45
        except Exception: pass
        n2.links.new(pv.outputs[0], n2.nodes["Material Output"].inputs["Volume"]); hz.data.materials.append(hm)
    # dust specks floating in the room (only bright where the beam hits them)
    if P.get("dust_room", 0 if NIGHT else 1):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0.6, 0.4, 1.3)); em = bpy.context.active_object; em.name = "dust_emitter"; em.scale = (2.8, 2.4, 1.6); em.show_instancer_for_render = False
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1, location=(0, 0, -30)); sp = bpy.context.active_object; sp.name = "dust_speck"
        dm = mat("dust_speck", lambda nt: principled(nt, (1.0, 0.95, 0.85), 0.4)); sp.data.materials.append(dm)
        ps = em.modifiers.new("dust", "PARTICLE_SYSTEM").particle_system; s = ps.settings
        s.count = P.get("dust_n", 900); s.frame_start = -300; s.frame_end = 1; s.lifetime = 2000; s.emit_from = "VOLUME"; s.physics_type = "NEWTON"; s.normal_factor = 0
        s.effector_weights.gravity = 0.0; s.brownian_factor = 0.03; s.drag_factor = 0.5; s.render_type = "OBJECT"; s.instance_object = sp; s.particle_size = 0.0016; s.size_random = 0.7
    return {"ceiling": ceil, "door": door, "nami_foot": (0.0, 0.25, 0.55), **NX}
