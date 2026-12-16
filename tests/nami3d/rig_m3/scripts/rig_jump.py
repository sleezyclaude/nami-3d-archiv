"""M3 Zusatztest (6 s, 30 fps): Nami tippelt zum Bett, holt Schwung, springt hoch, landet federnd,
dreht sich einmal im Kreis (kleine Hopser) und rollt sich zum Schlafen ein."""
import bpy, os, math, json
from mathutils import Vector
from rig_anim import ease, ease_back, seg, lerp, bump, Spring, cyc_bump, mixP, LIE
FPS = 30; T_END = 6.0
A = Vector((0.60, 0.80)); B = Vector((0.62, 1.20)); Cp = Vector((0.68, 1.80)); BED_Z = 0.565
T_WALK = 1.15; T_CROUCH = (1.2, 1.55); T_JUMP = (1.55, 2.15); T_SPIN = (2.5, 4.0); T_LIE = (4.0, 4.7); T_CURL = (4.6, 5.3)
STRIDE = 0.13; DIST = (B - A).length
def yaw_of(d): return math.degrees(math.atan2(d.x, -d.y))
CAMP = Vector((-0.42, 0.95, 0.42))
Y0 = yaw_of(B - A); YC = yaw_of(CAMP.xy - Cp); Y1 = YC + 360 * round((Y0 - YC) / 360) + 360   # eine volle Runde + zur Kamera
def s_of(t): return DIST * ease(t / T_WALK) if t < T_WALK else DIST
def feet_walk(s):
    ph = s / STRIDE; out = {}
    for f, o in {"ik_fl.L": 0.0, "ik_hl.R": 0.0, "ik_fl.R": 0.5, "ik_hl.L": 0.5}.items():
        q = ph - o; k = math.floor(q); fr = q - k
        def plant(k_): return min(max((k_ + 0.25 + o) * STRIDE, 0.0), DIST)
        if fr < 0.5: dy = plant(k) - s; lift = 0.0
        else:
            u = (fr - 0.5) / 0.5; a, b = plant(k), plant(k + 1); dy = lerp(a, b, ease(u)) - s; lift = 0.04 * math.sin(math.pi * u) * min(1.0, abs(b - a) / STRIDE * 2)
        out[f] = [0.0, -dy, lift]
    return out
def face_at(t):
    if 0.8 <= t < 0.9: return "expr_sleep"
    if 1.15 <= t < 1.55: return "expr_wow"
    if 2.12 <= t < 2.6: return "expr_joy"
    if t >= 5.05: return "expr_sleep"
    if 4.7 <= t < 4.8: return "expr_sleep"
    return "view_front"
def run(cam, setter, arm, body, R):
    sc = bpy.context.scene; N = R.N; C = R.C; X = R.X
    out = os.path.join(N.OUT, "jump"); os.makedirs(out, exist_ok=True)
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = 50; sc.render.film_transparent = False
    for n in N.STAGE: bpy.data.objects[n].hide_render = False
    ear = {sd: Spring(15.0, 0.13) for sd in ("L", "R")}; tailS = Spring(12.0, 0.3); flS = Spring(20, 0.18)
    th = bpy.data.materials["c2_head"].node_tree.nodes["albA"]; fl = bpy.data.objects.get("flower")
    prev_bob = 0.0; prev_v = 0.0; prev_look = 0.0; dt = 1.0 / FPS; cam_tgt = None; log = []
    s_end = feet_walk(DIST - 1e-4)
    for f in range(int(T_END * FPS)):
        t = f / FPS; P = {"drop": 0.0, "squash": 0.0}
        # ---------- Wurzel: Weg, Sprungbogen, Drehung
        uj = seg(t, *T_JUMP); s = s_of(t)
        if t < T_JUMP[0]: xy = A + (B - A).normalized() * s; z = R.GROUND
        else:
            xy = B.lerp(Cp, ease(uj) * 0.85 + uj * 0.15)
            z = lerp(R.GROUND, BED_Z, uj) + 0.16 * math.sin(math.pi * uj) if uj < 1 else BED_Z - 0.008 * ease(seg(t, T_JUMP[1], T_JUMP[1] + 0.1))
        us = seg(t, *T_SPIN); spin_ph = us * 3.0
        yaw = lerp(Y0, Y1, ease(us))
        hopz = 0.018 * abs(math.sin(math.pi * spin_ph)) if 0 < us < 1 else 0.0   # drei kleine Hopser in der Drehung
        arm.location = (xy.x, xy.y, z + hopz); arm.rotation_euler = (0, 0, math.radians(yaw))
        # ---------- Gang (nur Anlauf)
        walk = 1.0 if t < T_WALK - 0.05 else max(0.0, 1 - (t - T_WALK + 0.05) / 0.2)
        ph = s / STRIDE; f1 = ph % 1.0; hh = walk * (0.03 * math.sin(math.pi * (f1 - 0.55) / 0.45) if f1 >= 0.55 else 0.0)
        P["drop"] += -hh + walk * 0.012 * cyc_bump(f1, 0.06, 0.07); P["squash"] += walk * (0.18 * cyc_bump(f1, 0.05, 0.06) - 0.09 * hh / 0.03)
        feet = feet_walk(s) if t < T_WALK else {k: [0, v[1] * (1 - ease(seg(t, T_WALK, T_WALK + 0.15))), 0] for k, v in s_end.items()}
        if hh > 0:
            for k in feet: feet[k][2] += 0.85 * hh
        # ---------- Ausholen: tief ducken, Hinterteil wackelt, Ohren nach hinten
        uc = seg(t, *T_CROUCH); crouch = ease(uc) * (1 - ease(seg(t, T_JUMP[0], T_JUMP[0] + 0.06)))
        P["drop"] += 0.035 * crouch; P["squash"] += 0.22 * crouch; P["pitch"] = -8 * crouch
        P["roll"] = 6 * crouch * math.sin(2 * math.pi * 5 * t)   # Po-Wackeln vor dem Sprung
        # ---------- Flug: Streckung, Nase hoch -> runter, Vorderpfoten vor, Hinterbeine nach hinten
        if 0 < uj < 1:
            st = math.sin(math.pi * uj); P["squash"] += -0.16 * st; P["pitch"] = P.get("pitch", 0) + lerp(-22, 18, uj) * st
            feet = {"ik_fl.L": [0, -0.05 * st, 0.05 * st], "ik_fl.R": [0, -0.05 * st, 0.05 * st], "ik_hl.L": [0, 0.06 * st, 0.03 * st], "ik_hl.R": [0, 0.06 * st, 0.03 * st]}
        # ---------- Landung: Squash + Nachfedern
        P["squash"] += 0.24 * bump(t, T_JUMP[1] + 0.03, 0.05) - 0.06 * bump(t, T_JUMP[1] + 0.16, 0.05) + 0.05 * bump(t, T_JUMP[1] + 0.28, 0.05)
        P["drop"] += 0.025 * bump(t, T_JUMP[1] + 0.03, 0.05)
        # ---------- Drehung: Pfoten tippeln im Hopser-Takt
        if 0 < us < 1:
            for i, k in enumerate(("ik_fl.L", "ik_fl.R", "ik_hl.L", "ik_hl.R")):
                feet[k] = [0, 0, 0.025 * max(0.0, math.sin(math.pi * (spin_ph * 2 + 0.5 * (i % 2))))]
            P["squash"] += 0.10 * max(0.0, math.cos(2 * math.pi * spin_ph)) ** 8
        # ---------- Hinlegen + Einrollen
        ul = ease(seg(t, *T_LIE)); uc2 = ease(seg(t, *T_CURL))
        if ul > 0: P = dict(mixP(P, dict(LIE, drop=LIE["drop"] + P["drop"], squash=P["squash"]), ul)) if ul < 1 else dict(LIE, drop=LIE["drop"] + P["drop"], squash=P["squash"])
        P["yaw"] = 28 * uc2; P["roll"] = P.get("roll", 0) + 6 * uc2
        breathe = 0.014 * math.sin(2 * math.pi * 0.45 * t) * uc2; P["squash"] = P.get("squash", 0) + breathe
        for k in feet: P["foot_" + k] = feet[k]
        if ul > 0:
            for k in ("ik_fl.L", "ik_fl.R"):
                P["foot_" + k] = [0, -0.07 * ul, 0.02 * math.sin(math.pi * seg(t, T_LIE[0] + (0.15 if k.endswith("R") else 0), T_LIE[0] + 0.45 + (0.15 if k.endswith("R") else 0)))]
        # ---------- Kopf
        bpy.context.view_layer.update(); hp = arm.matrix_world @ arm.pose.bones["head"].head
        v = arm.matrix_world.inverted().to_3x3() @ (Vector(cam.location) - hp); look_cam = math.degrees(math.atan2(v.x, -v.y))
        look = look_cam * (0.85 * bump(t, 0.75, 0.25) + 0.9 * ease(seg(t, 2.2, 2.45)) * (1 - ease(seg(t, 2.5, 2.7))) + 0.85 * ease(seg(t, 4.0, 4.6)))
        look += -8 * uc2   # leicht eingedreht (Blume darf nicht vors Auge)
        nod = -24 * ease(seg(t, 1.05, 1.3)) * (1 - ease(seg(t, T_JUMP[0] + 0.1, T_JUMP[1]))) + 10 * bump(t, T_JUMP[1] + 0.08, 0.06) + 14 * uc2
        tilt = 14 * bump(t, 1.25, 0.12) - 10 * bump(t, 2.35, 0.15) + 10 * uc2
        nod += walk * (11 * cyc_bump(f1, 0.12, 0.09) - 6 * cyc_bump(f1, 0.72, 0.12))
        P.update(look=look, nod=nod, tilt=tilt)
        # ---------- Rute + Ohren (Federn)
        wag_t = walk * 28 * math.sin(2 * math.pi * ph) + (1 - walk) * (1 - uc2) * 22 * math.sin(2 * math.pi * 2.2 * t) + 50 * uc2
        P["wag"] = tailS.step(wag_t, dt)
        for j in range(5):
            ph_ = 2 * math.pi * 2.0 * t - 0.7 * j; amp = (1 - uc2) * 1.3
            P["tail%d" % j] = (6 * amp * math.sin(ph_ + 0.5), 0, 10 * amp * math.sin(ph_) + 9 * uc2)
        dz = -(z + hopz) + P["drop"]
        acc = ((dz - prev_bob) / dt - prev_v) / dt; prev_v = (dz - prev_bob) / dt; prev_bob = dz
        dlook = (look - prev_look) / dt; prev_look = look
        flick = 40 * bump(t, 5.55, 0.05)
        for sd, sg in (("L", 1), ("R", -1)):
            tgt = max(-60, min(60, 0.02 * acc)) + 0.05 * dlook * sg - 35 * crouch - 25 * uc2 + (flick if sd == "R" else 0)
            P["ear_" + sd] = (ear[sd].step(tgt, dt), 0, 0)
        R.pose_from(arm, P)
        # ---------- Kamera: steht seitlich, schwenkt ruhig mit
        tgt = arm.matrix_world @ (arm.pose.bones["torso"].head.lerp(arm.pose.bones["head"].head, 0.6))
        cam_tgt = tgt if cam_tgt is None else cam_tgt.lerp(tgt, 0.06 + 0.12 * bump(t, 1.9, 0.35))
        cpos = CAMP.lerp(Vector((-0.20, 1.10, 1.02)), ease(seg(t, 1.5, 2.9)))   # steigt mit hoch, schaut dann von oben aufs Bett
        R.cam_look(cam, cpos, cam_tgt, lerp(28, 32, ease(seg(t, 3.0, 5.5))))
        fc = face_at(t); th.image = C.tex(fc); R.update_head(cam, arm)
        if fl is not None: fl.rotation_euler.x = math.radians(flS.step(0.25 * max(-40, min(40, 0.012 * acc)) + 0.02 * dlook, dt))
        if X.get("flower_contact", 0):
            n_ = R.flower_contact()
            if n_: log.append(["flower_contact", f, n_])
        log.append(dict(f=f + 1, face=fc, z=round(z + hopz, 3), yaw=round(yaw, 1), q=R._HS["q"]))
        if X.get("every", 1) > 1 and f % X["every"]: continue
        if X.get("only") and (f + 1) not in X["only"]: continue
        sc.render.filepath = os.path.join(out, "f_%04d.png" % (f + 1)); bpy.ops.render.render(write_still=True)
    json.dump(log, open(os.path.join(out, "frames.json"), "w"), indent=0)
