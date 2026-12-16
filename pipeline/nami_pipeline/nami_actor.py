# NAMI ALS 2D-FIGUR IN DER BLENDER-WELT (13.12.2026)
# Die Zeichnung kommt unveraendert aus dem Rig (sprites/export.ts). Blender bekommt zusaetzlich eine Normal-Map und AO-Map,
# die aus Namis eigenen Linien berechnet sind (sprites/maps.py). Damit beleuchtet die Szene sie wie eine runde Figur
# (Sonnenseite, Schattenseite, Kantenlicht, Baumschatten wandern ueber sie), ohne dass Linien oder Farben veraendert werden.
# Bausteine: Karte (Billboard um die Hochachse), Schattenkarte zur Sonne, Kontaktschatten pro Pfote, Bauch-AO, Fill-Licht
# nur fuer Nami (Light Linking), Object-Index 7 fuer das Compositing.
import bpy, math, os, json
from mathutils import Vector

def _seq_image(path, colorspace="sRGB"):
    img = bpy.data.images.load(path); img.source = "SEQUENCE"; img.colorspace_settings.name = colorspace; return img

def _tex(nt, img, n_frames, interp="Cubic"):
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; t.interpolation = interp
    u = t.image_user; u.frame_duration = n_frames; u.frame_start = 1; u.frame_offset = 0; u.use_auto_refresh = True; u.use_cyclic = False
    return t

def card_material(sprite_dir, n_frames, P, alb_dir=None, name="nami_card"):
    """Nami-Material. P: gain (Helligkeit unter vollem Licht), emit (Grundhelligkeit, damit Schatten nie matschig werden),
    rim (Staerke Kantenlicht aus Gegenlicht), nstr (Normal-Map-Staerke)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    alb = _tex(nt, _seq_image(os.path.join(alb_dir or sprite_dir, "nami_0001.png")), n_frames)
    nrm = _tex(nt, _seq_image(os.path.join(sprite_dir, "norm_0001.jpg"), "Non-Color"), n_frames, "Linear")
    ao = _tex(nt, _seq_image(os.path.join(sprite_dir, "ao_0001.jpg"), "Non-Color"), n_frames, "Linear")
    # albedo = drawing * crevice AO * gain
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1
    L(alb.outputs["Color"], mul.inputs[6]); L(ao.outputs["Color"], mul.inputs[7])
    gain = nt.nodes.new("ShaderNodeVectorMath"); gain.operation = "SCALE"; gain.inputs["Scale"].default_value = P.get("gain", 1.0)
    L(mul.outputs[2], gain.inputs[0])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.space = "TANGENT"; nm.inputs["Strength"].default_value = P.get("nstr", 1.0); L(nrm.outputs["Color"], nm.inputs["Color"])
    key = nt.nodes.new("ShaderNodeBsdfDiffuse"); L(gain.outputs[0], key.inputs["Color"]); L(nm.outputs[0], key.inputs["Normal"])
    # rim: same drawing, lit through a normal bent AWAY from the camera, only where the surface turns away (silhouette band).
    # It is real light: trees and walls shadow it like everything else.
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    bend = nt.nodes.new("ShaderNodeVectorMath"); bend.operation = "SCALE"; bend.inputs["Scale"].default_value = -0.9; L(geo.outputs["Incoming"], bend.inputs[0])
    add = nt.nodes.new("ShaderNodeVectorMath"); add.operation = "ADD"; L(nm.outputs[0], add.inputs[0]); L(bend.outputs[0], add.inputs[1])
    nrmz = nt.nodes.new("ShaderNodeVectorMath"); nrmz.operation = "NORMALIZE"; L(add.outputs[0], nrmz.inputs[0])
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"; L(nm.outputs[0], dot.inputs[0]); L(geo.outputs["Incoming"], dot.inputs[1])
    edge = nt.nodes.new("ShaderNodeMath"); edge.operation = "SUBTRACT"; edge.inputs[0].default_value = 1.0; L(dot.outputs["Value"], edge.inputs[1])
    edge2 = nt.nodes.new("ShaderNodeMath"); edge2.operation = "POWER"; edge2.inputs[1].default_value = 1.5; L(edge.outputs[0], edge2.inputs[0])
    rk = nt.nodes.new("ShaderNodeMath"); rk.operation = "MULTIPLY"; rk.inputs[1].default_value = P.get("rim", 1.6); rk.use_clamp = False; L(edge2.outputs[0], rk.inputs[0])
    rcol = nt.nodes.new("ShaderNodeVectorMath"); rcol.operation = "SCALE"; L(gain.outputs[0], rcol.inputs[0]); L(rk.outputs[0], rcol.inputs["Scale"])
    rim = nt.nodes.new("ShaderNodeBsdfDiffuse"); L(rcol.outputs[0], rim.inputs["Color"]); L(nrmz.outputs[0], rim.inputs["Normal"])
    em = nt.nodes.new("ShaderNodeEmission"); L(mul.outputs[2], em.inputs["Color"]); em.inputs["Strength"].default_value = P.get("emit", 0.12)
    a1 = nt.nodes.new("ShaderNodeAddShader"); L(key.outputs[0], a1.inputs[0]); L(rim.outputs[0], a1.inputs[1])
    a2 = nt.nodes.new("ShaderNodeAddShader"); L(a1.outputs[0], a2.inputs[0]); L(em.outputs[0], a2.inputs[1])
    if P.get("flat"):   # lighting approach 1: the original drawing, unlit (pure emission); shadows/compositing only
        em.inputs["Strength"].default_value = 1.0; a2 = em
    dbg = P.get("dbg")
    if dbg: a2 = {"emit": em, "key": key, "rim": rim}[dbg]
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    L(alb.outputs["Alpha"], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(a2.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs["Surface"])
    m.blend_method = "HASHED" if hasattr(m, "blend_method") else None
    return m, alb.image

def caster_material(img, n_frames):
    m = bpy.data.materials.new("nami_caster"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial"); t = _tex(nt, img, n_frames, "Linear")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); d = nt.nodes.new("ShaderNodeBsdfDiffuse"); mx = nt.nodes.new("ShaderNodeMixShader")
    L(t.outputs["Alpha"], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(d.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs["Surface"]); return m

def blob_material(name, strength):
    """dark soft decal on the ground: radial falloff, absorbs light (contact shadow / belly AO)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    out = nt.nodes.new("ShaderNodeOutputMaterial"); tc = nt.nodes.new("ShaderNodeTexCoord")
    s2 = nt.nodes.new("ShaderNodeVectorMath"); s2.operation = "SCALE"; s2.inputs["Scale"].default_value = 2.0; L(tc.outputs["Object"], s2.inputs[0])
    gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"; L(s2.outputs[0], gr.inputs["Vector"])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.6; L(gr.outputs["Fac"], pw.inputs[0])
    k = nt.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = strength; L(pw.outputs[0], k.inputs[0])
    attr = nt.nodes.new("ShaderNodeAttribute"); attr.attribute_type = "OBJECT"; attr.attribute_name = "op"   # per-object opacity (keyframed)
    k2 = nt.nodes.new("ShaderNodeMath"); k2.operation = "MULTIPLY"; L(k.outputs[0], k2.inputs[0]); L(attr.outputs["Fac"], k2.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); d = nt.nodes.new("ShaderNodeBsdfDiffuse"); d.inputs["Color"].default_value = (0.02, 0.018, 0.015, 1)
    mx = nt.nodes.new("ShaderNodeMixShader"); L(k2.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(d.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs["Surface"])
    return m

def _plane(name, w, h, ox, oy, mat):
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.active_object; o.name = name
    for v in o.data.vertices: v.co.x = (v.co.x) * w - ox; v.co.y = (v.co.y) * h + oy
    o.data.materials.append(mat); return o

PAWS_SIDE = {"fF": -1, "fH": -1, "nF": 1, "nH": 1}   # far legs a little behind the card, near legs in front (towards the camera)

def build(meta, sprite_dir, spec, sun_dir, P, ground_z=0.006):
    """meta = list of per-frame dicts from the sprite export (frame f -> scene frame f+1)."""
    sc = bpy.context.scene; n = len(meta)
    cw, ch = meta[0]["card_m"]; au, av = meta[0]["anchor"]
    mat, img = card_material(sprite_dir, n, P)
    card = _plane("nami_card", cw, ch, (au - 0.5) * cw, (av - 0.5) * ch, mat)
    card.pass_index = 7; card.visible_shadow = False
    # 2.5D (variant C/D): disjoint depth layers of the same drawing on parallel cards; the full card stays as the shadow source only
    layers = {}
    if P.get("layers") and os.path.isdir(os.path.join(sprite_dir, "L_body")):
        card.hide_render = True
        for Ln in ("far", "body", "near"):
            lm, _ = card_material(sprite_dir, n, P, os.path.join(sprite_dir, "L_" + Ln), "nami_" + Ln)
            lc = _plane("nami_L_" + Ln, cw, ch, (au - 0.5) * cw, (av - 0.5) * ch, lm); lc.pass_index = 7; lc.visible_shadow = False; layers[Ln] = lc
    caster = _plane("nami_caster", cw, ch, (au - 0.5) * cw, (av - 0.5) * ch, caster_material(img, n))
    for k in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"): setattr(caster, k, False)
    cmat = blob_material("contact", P.get("contact", 0.85)); bmat = blob_material("belly", P.get("belly", 0.45))
    paws = {}
    for name in ("fF", "fH", "nF", "nH", "pawL", "pawR0"):
        bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.active_object; o.name = "contact_" + name; o.data.materials.append(cmat)
        o.scale = (P.get("contact_w", 0.13), P.get("contact_h", 0.07), 1); o["op"] = 0.0; o.visible_shadow = False; paws[name] = o
    bpy.ops.mesh.primitive_plane_add(size=1); belly = bpy.context.active_object; belly.name = "belly_ao"; belly.data.materials.append(bmat); belly["op"] = 1.0; belly.visible_shadow = False
    sd = Vector(sun_dir).normalized(); sun_yaw = math.atan2(sd.y, sd.x) + math.pi / 2
    for m in meta:
        fr = m["f"] + 1; foot = Vector(m["foot"]); cam = Vector(m["cam"]["pos"])
        dv = cam - foot; yaw = math.atan2(dv.y, dv.x) + math.pi / 2
        card.location = foot + Vector((0, 0, P.get("lift", 0.003))); card.rotation_euler = (math.pi / 2, 0, yaw)
        card.keyframe_insert("location", frame=fr); card.keyframe_insert("rotation_euler", frame=fr)
        if layers:   # depth offsets along the camera direction (m): side = legs either side of the body, front = tail behind, head forward
            tw = Vector((dv.x, dv.y, 0)).normalized(); side_v = m["view"] == "side"
            D = {"far": -P.get("ldepth", 0.055) if side_v else -0.06, "body": 0.0, "near": P.get("ldepth", 0.055) if side_v else 0.02}
            for Ln, lc in layers.items():
                lc.location = foot + tw * D[Ln]; lc.rotation_euler = (math.pi / 2, 0, yaw)
                lc.keyframe_insert("location", frame=fr); lc.keyframe_insert("rotation_euler", frame=fr)
        # shadow card moved TOWARDS the sun along the light ray: its ground shadow is identical (parallel light), but it now
        # stands behind Nami's card and no longer blocks sky light on her front (that caused a vertical seam, test 13.12.)
        caster.location = foot + sd * P.get("caster_shift", 1.0); caster.rotation_euler = (math.pi / 2, 0, sun_yaw)
        caster.keyframe_insert("location", frame=fr); caster.keyframe_insert("rotation_euler", frame=fr)
        right = Vector((math.cos(yaw), math.sin(yaw), 0)); toward = Vector((dv.x, dv.y, 0)).normalized()
        side = m["view"] == "side"
        for name, o in paws.items():
            a = m["anch"].get(name)
            if a is None or (side and name in ("pawL", "pawR0")) or (not side and name in PAWS_SIDE):
                o["op"] = 0.0; o.keyframe_insert('["op"]', frame=fr); continue
            depth = PAWS_SIDE.get(name, 0.3) * 0.045
            p = foot + right * ((a[0] - au) * cw) + toward * depth
            o.location = (p.x, p.y, ground_z + 0.008)   # above the stepping stones (top 0.008): at +0.002 they cut the decal = hard rectangles (13.12.); o.rotation_euler = (0, 0, yaw)
            o["op"] = max(0.0, 1.0 - a[2] / 0.03)
            o.keyframe_insert("location", frame=fr); o.keyframe_insert("rotation_euler", frame=fr); o.keyframe_insert('["op"]', frame=fr)
        # belly AO: long soft ellipse under the body (side) or round under the sitting body (front)
        belly.location = (foot.x, foot.y, ground_z + 0.0075); belly.rotation_euler = (0, 0, yaw)
        belly.scale = (0.30 * cw, 0.07, 1) if side else (0.24 * cw, 0.13, 1)
        belly.keyframe_insert("location", frame=fr); belly.keyframe_insert("rotation_euler", frame=fr); belly.keyframe_insert("scale", frame=fr)
    # constant interpolation: one sprite per frame, no blending between keys
    for o in [card, caster, belly] + list(paws.values()) + list(layers.values()):
        ad = o.animation_data
        if ad and ad.action:
            try:
                for fc in ad.action.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
            except Exception: pass   # 5.x layered actions: default bezier is fine at 1 key per frame
    # fill light only for Nami (film: bounce board), so her face stays readable in backlight
    nami_col = bpy.data.collections.new("nami_only"); sc.collection.children.link(nami_col); nami_col.objects.link(card)
    for lc in layers.values(): nami_col.objects.link(lc)
    fill = None
    if P.get("fill", 0) > 0:
        bpy.ops.object.light_add(type="AREA"); fill = bpy.context.active_object; fill.name = "nami_fill"
        fill.data.energy = P["fill"]; fill.data.size = 1.5; fill.data.color = (1.0, 0.93, 0.84)
        try: fill.light_linking.receiver_collection = nami_col
        except Exception as e: print("light linking", e)
        con = fill.constraints.new("TRACK_TO"); con.target = card; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
    return {"layers": layers, "card": card, "caster": caster, "paws": paws, "belly": belly, "fill": fill, "collection": nami_col}
