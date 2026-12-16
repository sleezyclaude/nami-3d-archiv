"""K3 = F22 25,0-37,03 s mit Beat-Kamera (14.12.2026). Schreibt k3_cam.json + k3_cams.csv (Bilder 751-1111).
Anschluss an K2 (G0 nach dem Wischer, Kamera fast stehend). Nami im Koerbchen (0, -1.25, 0.085): liegt bis 30,77 (Kopf -x, Richtung Tuer),
dann sitzt sie frontal (Posenwechsel hinter einem Vordergrund-Wischer). Sitzende Front-Karte nie von oben: Kamera ab H tief (z <= 0.72).
usage: python -I make_k3.py <k2_cam.json> <outdir>"""
import sys, os, json, math, csv
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import camera_beats

k2 = json.load(open(sys.argv[1])); out = sys.argv[2]
K2 = camera_beats.Beats(k2["beats"]); P0, L0, F0 = K2.at(25.0 - 1e-6)
FPS = 30; T_POSE = 923 / FPS          # lying -> sitting (frame 924)
beats = [
 # V03: camera stays on her FACE side (between Nami and the door, low, -y side so the drawing is never mirrored); no sight line
 # G "Tipp: Stell mein Koerbchen so ..." - push in on her face; "Koerbchen" 25.70: light ring around the basket
 {"name": "G1", "type": "push", "t0": 25.0, "t1": 26.84, "v0": 0.0,
  "p0": [round(v, 4) for v in P0], "l0": [round(v, 4) for v in L0], "f0": round(F0, 2),
  "p1": [-0.50, -1.98, 0.45], "l1": [-0.08, -1.22, 0.24], "f1": 26},
 # "Tuer sehe" 26.84: she looks to the door - the camera drifts a little the way she looks, door light warms her face
 {"name": "G2", "type": "drift", "t0": 26.84, "t1": 27.63,
  "p1": [-0.53, -1.93, 0.44], "l1": [-0.12, -1.19, 0.25], "f1": 26.5},
 # "Dann kann ich abschalten" 27.63: calm push onto her face, eyes close
 {"name": "G3", "type": "push", "t0": 27.63, "t1": 29.32,
  "p1": [-0.46, -1.86, 0.41], "l1": [-0.10, -1.22, 0.23], "f1": 27},
 # H "Ich halte die ganze Nacht Wache" 29.32: slow pull back along the same axis (she is still lying)
 {"name": "H1", "type": "pull", "t0": 29.32, "t1": T_POSE,
  "p1": [-0.50, -2.0, 0.45], "l1": [-0.08, -1.22, 0.24], "f1": 26},
 # 30.767 hard cut on action: she sits up - new angle, frontal, close and low (replaces the bed-post wipe)
 {"name": "H1b", "type": "cut", "t0": T_POSE, "t1": 30.99, "v1": 1.0,
  "p0": [0.08, -2.28, 0.52], "l0": [-0.02, -1.20, 0.47], "f0": 27,
  "p1": [0.09, -2.30, 0.53], "l1": [-0.02, -1.18, 0.48], "f1": 26.5},
 # "Und er? Schnarcht." 30.99: look up over her to the snoring partner (she glances to the bed)
 {"name": "H2", "type": "tilt", "t0": 30.99, "t1": 32.76,
  "p1": [0.22, -2.74, 0.86], "l1": [-0.06, -0.60, 0.56], "f1": 23},
 # "Ich sag ja nur" 32.76: cheeky look into the lens - small push back down onto her
 {"name": "H3", "type": "push", "t0": 32.76, "t1": 34.04, "nudges": [[32.76, 0.2, 0.03]],
  "p1": [0.14, -2.48, 0.56], "l1": [-0.06, -1.12, 0.42], "f1": 28},
 # I "Also, wenn du heute Nacht die Augen zumachst..." 34.04: low, calm pull-out to the sleeping room; end frame on the K1 start axis
 {"name": "I", "type": "pull", "t0": 34.04, "t1": 37.034,
  "p1": [0.50, -2.74, 0.68], "l1": [-0.05, 0.40, 0.70], "f1": 19, "v1": 0.35},
]
spec = dict(k2); spec.update({"name": "k3", "comment": "K3 Beat-Kamera 25,0-37,03 s (14.12.2026)", "duration": 37.034, "beats": beats,
                              "cuts_B": [T_POSE]})
B = camera_beats.Beats(beats); B.report()
NAMI = [0.0, -1.25, 0.40]; rows = []
for f in range(751, 1112):
    t = (f - 1) / FPS; p, l, fl = B.at(t)
    dx, dy = p[0] - NAMI[0], p[1] - NAMI[1]; az = math.degrees(math.atan2(dx, -dy)); hz = math.hypot(dx, dy); el = math.degrees(math.atan2(p[2] - NAMI[2], hz))
    rows.append([f, round(t, 3), B.beat_at(t)["name"]] + [round(v, 4) for v in p + l] + [round(fl, 2), round(az, 1), round(el, 1), round(math.dist(p, NAMI), 3)])
json.dump(spec, open(os.path.join(out, "k3_cam.json"), "w"), indent=1)
with open(os.path.join(out, "k3_cams.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["frame", "t", "beat", "px", "py", "pz", "lx", "ly", "lz", "lens", "az_zu_nami_grad", "hoehe_grad", "abstand_m"]); w.writerows(rows)
print("K2 end", [round(v, 3) for v in P0], [round(v, 3) for v in L0], round(F0, 2))
