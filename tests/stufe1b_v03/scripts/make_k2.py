"""K2 = F22 13,4-25,0 s mit Beat-Kamera (14.12.2026). Schreibt k2_cam.json (Spec fuer f22_render) + k2_cams.csv (Kamera pro Bild 403-750).
Startet exakt im K1-Endbild (Totale, Kamera steht) und faehrt ohne Schnitt weiter. Harte Schnitte nur, wo Nami die Zeichnung/den Ort
wechselt: 21,567 (liegend -> steht frontal an der Bettkante, Schnitt auf Aktion) und 24,667 (Koerbchen, Satzanfang "Tipp").
Koordinaten = Renderwelt (ungespiegelt). Nami liegt 13,4-21,5 am Fussende (0, 0.25, 0.55), Kopf Richtung -x; Wecker (-1.18, 1.80, 0.52).
usage: python -I make_k2.py <k1_cam.json> <outdir>"""
import sys, os, json, math, csv
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import camera_beats

k1 = json.load(open(sys.argv[1])); out = sys.argv[2]
K1 = camera_beats.Beats(k1["beats"]); P0, L0, F0 = K1.at(13.4 - 1e-6)
FPS = 30; T_CUT_F, T_CUT_G = 647 / FPS, 740 / FPS
HEAD = [-0.12, 0.25, 0.74]            # Nami's head, lying (side drawing, heading -x)
LAND = [0.35, -0.40, 0.0]
beats = [
 # 1) out of the K1 overview: crane down + in towards the foot of the bed (no cut, starts where K1 stopped)
 {"name": "D1", "type": "crane", "t0": 13.40, "t1": 14.606, "v0": 0.0,
  "p0": [round(v, 4) for v in P0], "l0": [round(v, 4) for v in L0], "f0": round(F0, 2),
  "p1": [0.56, -0.92, 0.92], "l1": [-0.62, 1.20, 0.66], "f1": 29, "bend": [0.05, 0.05, 0.10]},
 # 2) "dreiundzwanzig Mal auf": low behind Nami, the clock (time-lapse digits + counter) sharp behind her, moonlight wandering
 {"name": "D2", "type": "push", "t0": 14.606, "t1": 16.358,
  "p1": [0.42, -0.78, 0.80], "l1": [-0.78, 1.62, 0.62], "f1": 30},
 # 3) "Ohren hoch, alles checken": onto her head; three small jolts on the check pings (door / window / you)
 {"name": "D3", "type": "push", "t0": 16.358, "t1": 18.179, "nudges": [[17.43, 0.2, 0.025], [17.64, 0.2, 0.025], [17.85, 0.2, 0.025]],
  "p1": [0.26, -0.62, 0.82], "l1": [-0.22, 0.75, 0.70], "f1": 29},
 # 4) "weiterschlafen": glides on, same axis
 {"name": "D4", "type": "drift", "t0": 18.179, "t1": 19.137,
  "p1": [0.18, -0.68, 0.83], "l1": [-0.02, 0.70, 0.70], "f1": 28},
 # 5) "Und selbst im Tiefschlaf hoert mein Gehirn mit": same axis + size as before, x-ray fades in on her; jolts on the rings
 {"name": "E", "type": "push", "t0": 19.137, "t1": T_CUT_F, "nudges": [[19.784, 0.2, 0.02], [20.484, 0.2, 0.02], [20.984, 0.2, 0.02]],
  "p1": [-0.22, -0.80, 0.86], "l1": [0.04, 0.55, 0.70], "f1": 26, "bend": [0.0, -0.10, 0.0]},
 # 6) cut on action: she stands frontal at the edge of the bed. Camera low (below her head, never from above), leads the jump
 {"name": "F1", "type": "cut", "t0": T_CUT_F, "t1": 22.33,
  "p0": [0.30, -1.30, 0.86], "l0": [0.06, -0.02, 0.92], "f0": 26,
  "p1": [0.40, -1.40, 0.74], "l1": [0.12, -0.12, 0.90], "f1": 25},
 {"name": "F2", "type": "crane", "t0": 22.33, "t1": 22.88,
  "p1": [0.47, -1.62, 0.36], "l1": [0.38, -0.38, 0.38], "f1": 25, "lbend": [0.0, 0.0, 0.18]},
 # 7) landing: impact bump (down and back), then a calm push on her sitting on the floor
 {"name": "F3", "type": "push", "t0": 22.88, "t1": T_CUT_G, "nudges": [[22.88, 0.16, 0.012, "bump"]],
  "p1": [0.67, -1.41, 0.34], "l1": [0.38, -0.40, 0.40], "f1": 25, "bend": [0.03, -0.05, 0.0]},
 # 8) "Tipp": cut to the basket (new section G, continues in K3)
 {"name": "G0", "type": "cut", "t0": T_CUT_G, "t1": 25.0, "v1": 1.0,
  "p0": [-0.62, -2.45, 0.62], "l0": [-0.10, -1.22, 0.26], "f0": 24,
  "p1": [-0.60, -2.36, 0.58], "l1": [-0.10, -1.22, 0.26], "f1": 24.5},
]
spec = dict(k1); spec.update({"name": "k2", "comment": "K2 Beat-Kamera 13,4-25,0 s (14.12.2026)", "duration": 25.0, "beats": beats,
                              "cuts_B": [T_CUT_F, T_CUT_G]})
B = camera_beats.Beats(beats); B.report()
NAMI = [0.0, 0.25, 0.85]; rows = []
for f in range(403, 751):
    t = (f - 1) / FPS; p, l, fl = B.at(t)
    dx, dy = p[0] - NAMI[0], p[1] - NAMI[1]; az = math.degrees(math.atan2(dx, -dy)); hz = math.hypot(dx, dy); el = math.degrees(math.atan2(p[2] - NAMI[2], hz))
    rows.append([f, round(t, 3), B.beat_at(t)["name"]] + [round(v, 4) for v in p + l] + [round(fl, 2), round(az, 1), round(el, 1), round(math.dist(p, NAMI), 3)])
json.dump(spec, open(os.path.join(out, "k2_cam.json"), "w"), indent=1)
with open(os.path.join(out, "k2_cams.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["frame", "t", "beat", "px", "py", "pz", "lx", "ly", "lz", "lens", "az_zu_nami_grad", "hoehe_grad", "abstand_m"]); w.writerows(rows)
print("K1 end", [round(v, 3) for v in P0], [round(v, 3) for v in L0], round(F0, 2))
