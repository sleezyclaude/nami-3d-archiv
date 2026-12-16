"""K1 = F22 0-13,4 s mit Beat-Kamera. Schreibt k1_cam.json (Spec fuer f22_render) + k1_cams.csv (Kamera pro Bild, Azimut zu Nami).
Koordinaten = Renderwelt (ungespiegelt; das Endbild wird gespiegelt). Nami-Fuss (0, 0.25, 0.556), Blick -y.
Tuer: Wand x = -2.2 (y 0.95..1.85); Fenster: Wand x = +2.2; Waechter (6.3, 0.9); Rudel um (7.55, 0.95).
usage: python -I make_k1.py <f22full_cam.json> <outdir>"""
import sys, os, json, math, csv
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools")); sys.path.insert(0, os.path.join(HERE, "..", "k1", "pipeline"))
import camera_beats, f22_cam

base = json.load(open(sys.argv[1])); out = sys.argv[2]
MM = base["match_map"]
def fwd(p, l, f): k = f22_cam.map_fwd(MM, [0, p, l, f]); return k[1], k[2]
# --- K1 Runde 2 (14.12.) ---
# Nami close-up right after the match cut: farther + looking above her head (Nami lower in the frame, room above), box <= 40 %
N7p0, N7l0 = [-0.40, -1.15, 0.72], [0.0, 0.25, 0.98]
N7p1, N7l1 = [-0.36, -1.07, 0.74], [0.0, 0.25, 0.98]
G6p1, G6l1 = fwd(N7p0, N7l0, 26); G6l1 = [G6l1[0], G6l1[1], G6l1[2] + 0.02]
NAMI = [0.0, 0.25, 0.85]
beats = [
 # --- K1 Runde 5 (14.12.): like Rick PL-Yr - starts close on her face, ONE pull back + up reveals the room; lens calm 27-28 mm. (Runde 4:): ONE continuous reveal 0-4.3 - already moving in frame 1, straight back + slightly up on a constant azimuth (no lateral part, no card turn),
 #     26 -> 33 mm (stays a clean pull-out, no dolly-zoom feel) so Nami shrinks a little while "du" and the partner grow in behind her; brakes only 3.9-4.3, then hands its speed to the whip
 {"name": "B1", "type": "pull", "t0": 0.00, "t1": 3.90, "v0": 0.6,
  "p0": [0.187, -0.553, 0.99], "p1": [0.41, -1.50, 1.15], "l0": [-0.20, 1.10, 1.20], "l1": [0.10, 0.90, 0.86], "f0": 27, "f1": 28},
 {"name": "B1h", "type": "drift", "t0": 3.90, "t1": 4.30,
  "p1": [0.42, -1.56, 1.16], "l1": [0.11, 0.82, 0.795], "f1": 28},
 {"name": "B4", "type": "whip", "t0": 4.30, "t1": 5.00,
  "p1": [1.75, 0.60, 1.82], "l1": [4.20, 0.80, 1.62], "f1": 24, "lbend": [0.9, -0.6, 0.4]},
 {"name": "B5", "type": "flythrough", "t0": 5.00, "t1": 7.20,
  "p1": [4.50, 1.45, 0.86], "l1": [6.55, 1.05, 0.40], "f1": 28, "bend": [0.0, 0.0, 0.25]},
 {"name": "B6", "type": "push", "t0": 7.20, "t1": 8.90, "v1": 1.0, "nudges": [[8.26, 0.2, 0.03]],
  "p1": G6p1, "l1": G6l1, "f1": 26},
 {"name": "B7", "type": "cut", "t0": 8.90, "t1": 9.35,
  "p0": N7p0, "p1": N7p1, "l0": N7l0, "l1": N7l1, "f0": 26, "f1": 26},
 {"name": "B8", "type": "track", "t0": 9.35, "t1": 10.60,
  "p1": [0.62, -1.45, 1.12], "l1": [-0.35, 0.58, 0.95], "f1": 31},
 {"name": "B9", "type": "crane", "t0": 10.60, "t1": 13.40,
  "p1": [0.88, -0.48, 1.25], "l1": [-0.70, 0.85, 0.90], "f1": 27, "bend": [0.10, -0.15, 0.05]},
]
spec = dict(base); spec.pop("path_A", None); spec.pop("path_B", None); spec.pop("cuts_B", None)
spec.update({"name": "k1", "comment": "K1 Beat-Kamera 0-13,4 s (14.12.2026)", "duration": 13.4, "beats": beats,
             "path_A": [[0, [0, 0, 0], [0, 1, 0], 24]], "path_B": [[0, [0, 0, 0], [0, 1, 0], 24]]})
B = camera_beats.Beats(beats); B.report()
FPS = spec["fps"]; NF = int(round(spec["duration"] * FPS))
cross = None; rows = []
for f in range(1, NF + 1):
    t = (f - 1) / FPS; p, l, fl = B.at(t)
    if cross is None and p[0] >= 2.2: cross = f
    dx, dy = p[0] - NAMI[0], p[1] - NAMI[1]; az = math.degrees(math.atan2(dx, -dy))   # 0 = straight in front of Nami (-y), + = camera towards +x
    hz = math.hypot(dx, dy); el = math.degrees(math.atan2(p[2] - NAMI[2], hz))
    rows.append([f, round(t, 3), B.beat_at(t)["name"]] + [round(v, 4) for v in p + l] + [round(fl, 2), round(az, 1), round(el, 1), round(math.dist(p, NAMI), 3)])
cutf = int(round(8.90 * FPS)) + 1
spec["trans"] = {"portal": [118, cross], "match": [cutf, cutf], "flash": 0.35, "flash_frames": 6}
spec["seg"] = {"A_bed": [1, cross + 3], "A_clear": [118, cutf - 1], "B_bed": [cutf, NF]}
json.dump(spec, open(os.path.join(out, "k1_cam.json"), "w"), indent=1)
with open(os.path.join(out, "k1_cams.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["frame", "t", "beat", "px", "py", "pz", "lx", "ly", "lz", "lens", "az_zu_nami_grad", "hoehe_grad", "abstand_m"]); w.writerows(rows)
print("cross", cross, "cut", cutf, "NF", NF, "guard cam", [round(v, 2) for v in G6p1], [round(v, 2) for v in G6l1])
