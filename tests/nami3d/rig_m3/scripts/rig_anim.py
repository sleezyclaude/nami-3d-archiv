"""Nami M1 Bewegungstest (12 s, 30 fps): Cartoon statt Naturdoku.
Hereintippeln (federnde Tippelschritte, Kopf wippt, Rute wedelt im Takt) -> Fuesse tippen in Stand -> Antizipation + Plumps ins Sitzen (Squash, Ohren federn nach)
-> Umschauen mit Nami-Tilt -> Reden (Kopf wackelt, Betonungs-Nicken, Pfote hebt bei der Pointe, Blinzeln) -> Hinlegen -> Liegen (Atmen, Rute, Ohr-Zucken).
Alle Groessen pro Bild berechnet und als Keyframes in die Aktion geschrieben (.blend spielbar)."""
import bpy, os, math, json
from mathutils import Vector, Euler, Matrix
FPS = 30; T_END = 12.0

def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def ease_back(u, s=1.6):   # Overshoot (Cartoon)
    u = max(0.0, min(1.0, u)); u -= 1; return u * u * ((s + 1) * u + s) + 1
def seg(t, a, b): return 0.0 if t <= a else 1.0 if t >= b else (t - a) / (b - a)
def lerp(a, b, u): return a + (b - a) * u
def bump(t, c, w): return math.exp(-((t - c) / w) ** 2)

class Spring:
    """Gedaempfte Feder fuer Nachschwingen (Ohren, Rute, Blume, Tuchzipfel)."""
    def __init__(s, w=16.0, z=0.22): s.w, s.z, s.x, s.v = w, z, 0.0, 0.0
    def step(s, target, dt):
        a = s.w * s.w * (target - s.x) - 2 * s.z * s.w * s.v; s.v += a * dt; s.x += s.v * dt; return s.x

P0 = Vector((-0.80, 0.16)); P1 = Vector((0.04, -0.04)); YAW = math.degrees(math.atan2(P1.x - P0.x, -(P1.y - P0.y)))
DIST = (P1 - P0).length; STRIDE = 0.14   # M3: groessere, langsamere Huepf-Schritte (ein Hopser pro Zyklus)
N_STEPS = round(DIST / STRIDE); STRIDE = DIST / N_STEPS          # Weg = ganze Zyklen -> am Ende stehen alle Pfoten
T_WALK = 3.0; T_SETTLE = 3.4; HOP = (3.3, 3.62); YAW_END = 18.0   # Huepf-Drehung zur Kamera
FEET = {"ik_fl.L": 0.0, "ik_hl.R": 0.0, "ik_fl.R": 0.5, "ik_hl.L": 0.5}   # Trab-artig diagonal, kurz und schnell = Tippeln

def s_of(t):   # Weg: Anlauf, Tippeln, Abbremsen
    return DIST * ease(t / T_WALK) if t < T_WALK else DIST
# M2: pummeliges Sitzen (Dreieck-Silhouette, Hinterbacken seitlich gefaltet, Hinterpfoten vorn sichtbar)
SIT = dict(pitch=-37, drop=0.12, piv=(290, 640), fl_dy=0.03, hl_dy=-0.16, hl_lat=0.035, hl_pole_lat=0.35, chest_sx=1.45, chest_sz=1.15, hips_sx=1.5, hips_sz=1.1, fl_sx=1.18, fl_sy=0.88, fl_lat=0.02)   # M3: Vorderbeine dicker/kuerzer, leicht auseinander (sonst ein Klotz)
LIE = dict(pitch=-4, drop=0.118, piv=(420, 625), hl_dy=-0.06, hl_lat=0.03, hl_pole_lat=0.3, chest_sx=1.2, hips_sx=1.35, hips_sz=1.05)
import json as _json, os as _os
LIP = _json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "lipsync.json")))
def mixP(A, B, u):
    out = {}
    for k in set(A) | set(B):
        d0 = 1.0 if k.endswith(("_sx", "_sy", "_sz")) else 0.0; a, b = A.get(k, d0), B.get(k, d0)
        if k == "piv": a, b = A.get(k, (420, 625)), B.get(k, (420, 625)); out[k] = (lerp(a[0], b[0], u), lerp(a[1], b[1], u))
        else: out[k] = lerp(a, b, u)
    return out

def foot_offsets(t):
    """Pfoten-Zielpunkte relativ zur Ruhelage (Armature-Raum): Standphase fest am Boden (kein Rutschen), Schwungphase mit Hub."""
    s = s_of(t); ph = s / STRIDE; out = {}
    for f, o in FEET.items():
        q = ph - o; k = math.floor(q); fr = q - k
        def plant(k_): return min(max((k_ + 0.25 + o) * STRIDE, 0.0), DIST)   # Ort der Wurzel zur Mitte der Standphase
        if fr < 0.5: dy = plant(k) - s; lift = 0.0
        else:
            u = (fr - 0.5) / 0.5; a, b = plant(k), plant(k + 1); dy = lerp(a, b, ease(u)) - s; lift = 0.040 * math.sin(math.pi * u) * min(1.0, abs(b - a) / STRIDE * 2)
        out[f] = [0.0, -dy, lift]
    # Nach dem Stopp: jede Pfote tippt einzeln in die Ruhelage (kleiner Hub)
    if t > T_WALK:
        for i, f in enumerate(("ik_fl.L", "ik_fl.R", "ik_hl.L", "ik_hl.R")):
            a0 = T_WALK + 0.06 + i * 0.08; u = seg(t, a0, a0 + 0.14)
            fs = foot_offsets_at_end[f] if foot_offsets_at_end else out[f]
            out[f] = [0.0, fs[1] * (1 - ease(u)), 0.022 * math.sin(math.pi * u)]
    return out
foot_offsets_at_end = None
HOP_H = 0.034
def hop_h(f1):
    """M3 Cartoon-Tippelhuepfen: Hoehe des Koerpers ueber dem Zyklus (Flugphase 0.55-1.0, Landung bei 0)."""
    return HOP_H * math.sin(math.pi * (f1 - 0.55) / 0.45) if f1 >= 0.55 else 0.0
def cyc_bump(f1, c, w):   # periodische Glocke im Zyklus
    d = (f1 - c + 0.5) % 1.0 - 0.5; return math.exp(-(d / w) ** 2)

TALK = (6.15, 6.15 + LIP["dur"] + 0.1); POINTE = 6.15 + 2.2; LIE_T = (TALK[1] + 0.25, TALK[1] + 1.45)
FACE_SEQ = []; CAM0 = (0.22, -1.0, 0.30); CAM1 = (0.16, -0.86, 0.30)
def face_at(t, f):
    if TALK[0] <= t < TALK[1]:   # echter Lippensync auf die Tonspur (Mundoeffnung je Bild aus der Lautstaerke)
        i = int((t - TALK[0]) * FPS); fr = LIP["frames"]; return fr[min(i, len(fr) - 1)] if i < len(fr) else "view_front"
    for b in (1.9, 4.95, 7.0, 11.2):   # Blinzeln
        if b <= t < b + 0.1: return "expr_sleep"
    if 3.45 <= t < 3.62: return "expr_joy"           # ^^ im Huepfer
    if 4.45 <= t < 4.95: return "expr_wow"           # Sternaugen nach dem Plumps
    if 5.15 <= t < 6.0: return "expr_sneaky"         # Seitenblick beim Umschauen
    if TALK[1] <= t < TALK[1] + 0.45 or t >= 11.4: return "expr_joy"   # ^^ zur Pointe / am Ende
    return "view_front"

def run(cam, setter, arm, body, R):
    global foot_offsets_at_end
    sc = bpy.context.scene; N = R.N; C = R.C; X = R.X
    out = os.path.join(N.OUT, "m1"); os.makedirs(out, exist_ok=True)
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = 50; sc.render.film_transparent = False
    for n in N.STAGE: bpy.data.objects[n].hide_render = False
    nfr = int(T_END * FPS); foot_offsets_at_end = foot_offsets(T_WALK - 1e-4)
    ear = {sd: Spring(X.get("ear_w", 15.0), X.get("ear_z", 0.13)) for sd in ("L", "R")}; tailS = Spring(12.0, 0.3); flS = Spring(20, 0.18); endS = Spring(14, 0.2)
    th = bpy.data.materials["c2_head"].node_tree.nodes["albA"]; fl = bpy.data.objects.get("flower"); ends = [bpy.data.objects[n] for n in ("end_-1", "end_1") if n in bpy.data.objects]
    prev_bob = 0.0; prev_v = 0.0; prev_look = 0.0; log = []
    snaps = []; dt = 1.0 / FPS
    cam_tgt = None
    for f in range(nfr):
        t = f / FPS
        # ---------- Wurzel (Objekt): Weg und Richtung
        s = s_of(t); pos = P0 + (P1 - P0).normalized() * s
        gz = R.GROUND * ease((pos.x + 0.72) / 0.05) if R.X.get("rug_edge", 1) else R.GROUND   # M2: Teppichkante - vorher Holzboden (Pfoten schwebten 1 cm)
        arm.location = (pos.x, pos.y, gz); hu = ease(seg(t, HOP[0] + 0.04, HOP[1] - 0.04)); arm.rotation_euler = (0, 0, math.radians(lerp(YAW, YAW_END, hu)))
        # ---------- Grundpose: Stehen -> Sitzen -> Liegen
        u_sit = ease_back(seg(t, 4.0, 4.4), 1.2); u_lie = ease(seg(t, *LIE_T))
        P = mixP(mixP({}, SIT, u_sit), LIE, u_lie) if u_lie > 0 else mixP({}, SIT, u_sit)
        P = dict(P); P["drop"] = P.get("drop", 0)
        # Antizipation vor dem Plumps: kurz hoch strecken, dann Squash beim Aufsetzen
        hop = math.sin(math.pi * seg(t, *HOP))   # Huepfer: Anlauf-Squash, Streckung in der Luft, Squash bei der Landung
        P["squash"] = 0.10 * bump(t, HOP[0] - 0.03, 0.04) - 0.08 * hop + 0.12 * bump(t, HOP[1] + 0.03, 0.04) - 0.07 * bump(t, 3.88, 0.07) + 0.16 * bump(t, 4.42, 0.06) - 0.04 * bump(t, 4.57, 0.06) + 0.10 * bump(t, LIE_T[1] + 0.02, 0.07)
        P["drop"] += -0.006 * bump(t, 3.88, 0.07) - 0.045 * hop + 0.008 * bump(t, HOP[0] - 0.03, 0.04) + 0.008 * bump(t, HOP[1] + 0.03, 0.04)
        P["hsquash"] = 0.10 * bump(t, 4.47, 0.06) - 0.05 * bump(t, 4.61, 0.06) + 0.08 * bump(t, HOP[1] + 0.05, 0.04)
        # ---------- Gang: federnd (nur nach unten), zwei Tritte pro Zyklus
        walk_amt = min(1.0, s_of(t + 0.05) - s_of(t - 0.05)) * 0 + (1.0 if t < T_WALK - 0.05 else max(0.0, 1 - (t - T_WALK + 0.05) / 0.25))
        ph = s / STRIDE; fr2 = (ph * 2) % 1.0
        f1 = ph % 1.0; hh = walk_amt * hop_h(f1)
        # M3: Flugphase (Koerper hebt ab), Squash beim Aufkommen, kleiner Dip beim Zwischentritt, Streckung in der Luft
        P["drop"] += -hh + walk_amt * (0.012 * cyc_bump(f1, 0.06, 0.07) + 0.005 * cyc_bump(f1, 0.52, 0.06))
        P["squash"] += walk_amt * (0.18 * cyc_bump(f1, 0.05, 0.06) + 0.06 * cyc_bump(f1, 0.52, 0.05) - 0.09 * (hh / HOP_H if walk_amt else 0))
        P["pitch"] = P.get("pitch", 0) + walk_amt * (5 * cyc_bump(f1, 0.62, 0.1) - 4 * cyc_bump(f1, 0.97, 0.08))
        P["roll"] = walk_amt * 3.5 * math.sin(math.pi * 2 * ph)
        # ---------- Pfoten
        feet = foot_offsets(t)
        if hh > 0:
            for k in feet: feet[k] = [feet[k][0], feet[k][1], feet[k][2] + 0.85 * hh]   # alle vier Pfoten in der Luft
        if t >= HOP[0]: feet = {k: [0, 0, 0.04 * hop] for k in feet}
        # Pfote hebt bei der Pointe (wie paw im 2D-Rig), sitzend
        pu = bump(t, POINTE, 0.22)   # M3-Fix: vorher ueberschrieb diese Zeile die Gangwerte der linken Vorderpfote in jedem Bild
        if pu > 1e-3: feet["ik_fl.L"] = [0.004 * pu, -0.030 * pu, 0.055 * pu]
        # M2: Hinlegen - Vorderpfoten tippeln nach vorn (vier kleine Schritte) statt zu gleiten
        if t >= LIE_T[0] - 0.05:
            L0 = LIE_T[0]
            for nm_, steps in (("ik_fl.L", ((0.00, 0.30, -0.045), (0.50, 0.80, -0.090))), ("ik_fl.R", ((0.25, 0.55, -0.045), (0.75, 1.05, -0.090)))):
                y_, z_, st_ = 0.0, 0.0, 0.0
                for a_, b_, dy_ in steps:
                    u_ = seg(t, L0 + a_, L0 + b_)
                    if u_ <= 0: break
                    y_ = lerp(st_, dy_, ease(u_)); z_ = 0.022 * math.sin(math.pi * u_); st_ = dy_
                feet[nm_] = [0.0, y_, z_]
        for k, v in feet.items(): P["foot_" + k] = v
        # ---------- Kopf: zur Kamera, Umschauen mit Tilt, Reden mit Wackeln/Nicken
        bpy.context.view_layer.update(); hp = arm.matrix_world @ arm.pose.bones["head"].head
        cp = Vector(cam.location) if cam_tgt is not None else Vector(CAM0)
        v = arm.matrix_world.inverted().to_3x3() @ (cp - hp); look_cam = math.degrees(math.atan2(v.x, -v.y))
        look = lerp(0.0, look_cam, ease(seg(t, 2.5, 3.2)))
        look += -46 * ease(seg(t, 5.1, 5.4)) * (1 - ease(seg(t, 5.55, 5.8))) + 34 * ease(seg(t, 5.55, 5.8)) * (1 - ease(seg(t, 5.9, 6.15)))
        tilt = 14 * ease(seg(t, 5.1, 5.4)) * (1 - ease(seg(t, 5.55, 5.8))) - 12 * ease(seg(t, 5.55, 5.8)) * (1 - ease(seg(t, 5.9, 6.15)))
        tilt += 16 * ease(seg(t, 6.15, 6.45)) * (1 - ease(seg(t, 6.75, 7.05)))          # typischer Nami-Tilt zum Gespraechsbeginn
        nod = walk_amt * (11.0 * cyc_bump(f1, 0.12, 0.09) - 6.0 * cyc_bump(f1, 0.72, 0.12))   # M3: Kopf wippt nach (nickt nach der Landung nach)
        if TALK[0] <= t < TALK[1]:
            tt = t - TALK[0]
            e_ = LIP["env"][min(int(tt * FPS), len(LIP["env"]) - 1)] if int(tt * FPS) < len(LIP["env"]) else 0
            nod += 3.0 * math.sin(2 * math.pi * 1.7 * tt) + 5 * e_ + 7 * bump(t, TALK[0] + 0.25, 0.12) + 8 * bump(t, POINTE, 0.15)
            tilt += 6 * math.sin(2 * math.pi * 0.6 * tt) - 12 * bump(t, TALK[0] + 0.3, 0.2) + 14 * bump(t, POINTE + 0.2, 0.25)
            look += 5 * math.sin(2 * math.pi * 0.45 * tt)
        tilt += 12 * ease(seg(t, LIE_T[1] + 0.1, LIE_T[1] + 0.6)) - 4 * bump(t, 11.9, 0.3)
        nod += -6 * ease(seg(t, LIE_T[0] + 0.2, LIE_T[1])) * (1 - ease(seg(t, LIE_T[1] + 0.1, LIE_T[1] + 0.5)))
        # Atmen
        breathe = 0.012 * math.sin(2 * math.pi * 0.55 * t) * (1 - walk_amt)
        P["squash"] += breathe
        P.update(look=look, tilt=tilt, nod=nod)
        # ---------- Rute: wedelt im Schritttakt, sonst langsam; Feder fuer Nachschwingen
        wag_t = walk_amt * 28 * math.sin(2 * math.pi * ph) + (1 - walk_amt) * (18 + 10 * (TALK[0] <= t < TALK[1] + 1)) * math.sin(2 * math.pi * 1.6 * t)
        P["wag"] = tailS.step(wag_t, dt)
        # M2: Rute mit 5 Gliedern - Welle laeuft zur Spitze (Ueberlappung), staerker beim Wedeln
        amp = 1.0 + 0.6 * walk_amt
        for j in range(5):
            ph_ = 2 * math.pi * (1.6 + 1.2 * walk_amt) * t - 0.7 * j
            P["tail%d" % j] = (6 * amp * math.sin(ph_ + 0.5), 0, 10 * amp * math.sin(ph_))
        # ---------- Ohren: Feder auf Hoehenbeschleunigung + Kopf-Drehgeschwindigkeit, ab und zu ein Zucken
        acc = ((P["drop"] - prev_bob) / dt - prev_v) / dt; prev_v = (P["drop"] - prev_bob) / dt; prev_bob = P["drop"]
        dlook = (look - prev_look) / dt; prev_look = look
        flick = 40 * bump(t, 6.0, 0.05) + 45 * bump(t, 11.25, 0.05) + 35 * bump(t, 11.7, 0.04) + 30 * bump(t, 1.2, 0.05)
        for sd, sg in (("L", 1), ("R", -1)):
            tgt = max(-55, min(55, 0.03 * acc)) + 0.07 * dlook * sg + (flick if sd == "R" else 0.6 * flick * (t > 11))
            e = ear[sd].step(tgt, dt); P["ear_" + sd] = (e, 0, 0)
        R.pose_from(arm, P)
        # ---------- Kamera: ruhig, folgt sanft; beim Reden langsamer Push-in
        tgt = arm.matrix_world @ (arm.pose.bones["torso"].head.lerp(arm.pose.bones["head"].head, 0.8))
        cam_tgt = tgt if cam_tgt is None else cam_tgt.lerp(tgt, 0.08)
        pin = ease(seg(t, 5.9, 9.4)); cpos = Vector(CAM0).lerp(Vector(CAM1), pin)
        R.cam_look(cam, cpos, cam_tgt + Vector((0, 0, 0.0)), 34 + 4 * pin)
        # ---------- Gesicht + Kopf-Material + Zusaetze
        fc = face_at(t, f); th.image = C.tex(fc); R.update_head(cam, arm)
        if fl is not None:
            fl.rotation_euler.x = math.radians(flS.step(0.25 * max(-40, min(40, 0.012 * acc)) + 0.02 * dlook, dt))
        for o in ends: o.rotation_euler.x = math.radians(endS.step(-0.4 * max(-40, min(40, 0.012 * acc)), dt))
        if R.X.get("flower_contact", 0):
            fcn = R.flower_contact(); log.append(("flower_contact", f, fcn)) if fcn else None
        # ---------- Keyframes (spielbar im .blend)
        # Werte merken; Keyframes erst nach dem Rendern schreiben (eine Aktion wuerde sonst jede Aenderung beim Auswerten ueberschreiben)
        snaps.append(([(pb.name, tuple(pb.location), tuple(pb.rotation_euler), tuple(pb.scale)) for pb in arm.pose.bones], tuple(arm.location), tuple(arm.rotation_euler)))
        log.append(dict(f=f + 1, face=fc, look=round(look, 1), tilt=round(tilt, 1), wag=round(P["wag"], 1), q=R._HS["q"], fdist=round(R._FC.get("dmin", -1), 4), drop=round(P["drop"], 4), sq=round(P["squash"], 3), fz=[round(v[2], 3) for k_, v in sorted(feet.items())], pz=[round((arm.matrix_world @ arm.pose.bones[n_].tail).z, 3) for n_ in ("fl_paw.L", "fl_paw.R", "hl_paw.L", "hl_paw.R")]))
        if X.get("no_render"): continue
        if X.get("every", 1) > 1 and f % X["every"]: continue
        if X.get("only") and (f + 1) not in X["only"]: continue
        sc.render.filepath = os.path.join(out, "f_%04d.png" % (f + 1)); bpy.ops.render.render(write_still=True)
    json.dump(log, open(os.path.join(out, "frames.json"), "w"), indent=0)
    for f, (bones, aloc, arot) in enumerate(snaps):
        for nm, l_, r_, s_ in bones:
            pb = arm.pose.bones[nm]; pb.location = l_; pb.rotation_euler = r_; pb.scale = s_
            pb.keyframe_insert("location", frame=f + 1); pb.keyframe_insert("rotation_euler", frame=f + 1); pb.keyframe_insert("scale", frame=f + 1)
        arm.location = aloc; arm.rotation_euler = arot; arm.keyframe_insert("location", frame=f + 1); arm.keyframe_insert("rotation_euler", frame=f + 1)
    sc.frame_start, sc.frame_end = 1, nfr
    if X.get("blend_out"): bpy.ops.wm.save_as_mainfile(filepath=X["blend_out"], copy=True)
