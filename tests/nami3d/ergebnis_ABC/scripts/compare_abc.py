"""Nami-Test: Vergleichsvideo (Varianten nebeneinander, alle Clips hintereinander) + Kontaktbogen der Ansichten neben den Referenz-Sprites.
usage: python -I compare_abc.py <out_dir> <spr_dir> A B [C]"""
import sys, os, glob, json, subprocess
import numpy as np, cv2
OUT, SPR = sys.argv[1], sys.argv[2]; VARS = sys.argv[3:]; os.makedirs(OUT, exist_ok=True)
D = os.path.dirname(os.path.abspath(__file__)); names = [m["name"] for m in json.load(open(SPR + "/meta.json"))]
FF = glob.glob(os.path.join(os.environ["LOCALAPPDATA"], "Microsoft", "WinGet", "Packages", "**", "ffmpeg.exe"), recursive=True)[0]
LAB = {"A": "A  2D-Karte + Tiefe", "B": "B  2,5D-Volumen", "C": "C  3D-Modell"}
def lab(im, t, y=30, s=0.7):
    cv2.putText(im, t, (10, y), cv2.FONT_HERSHEY_SIMPLEX, s, (0, 0, 0), 4); cv2.putText(im, t, (10, y), cv2.FONT_HERSHEY_SIMPLEX, s, (255, 255, 255), 2)
tmp = os.path.join(OUT, "_tmp"); os.makedirs(tmp, exist_ok=True); k = 0
for clip in ("orbit", "push", "crane", "static"):
    n = min(len(glob.glob(os.path.join(D, "out_" + v, clip, "f_*.png"))) for v in VARS)
    for f in range(1, n + 1):
        row = []
        for v in VARS:
            im = cv2.imread(os.path.join(D, "out_" + v, clip, "f_%04d.png" % f)); im = cv2.resize(im, (540, 960)); lab(im, LAB[v]); lab(im, clip, 940, 0.6); row.append(im)
        k += 1; cv2.imwrite(os.path.join(tmp, "c_%05d.jpg" % k), np.concatenate(row, 1), [cv2.IMWRITE_JPEG_QUALITY, 90])
mp4 = os.path.join(OUT, "vergleich_%s.mp4" % "".join(VARS))
subprocess.run([FF, "-y", "-loglevel", "error", "-framerate", "30", "-i", os.path.join(tmp, "c_%05d.jpg"), "-c:v", "libx264", "-crf", "22", "-pix_fmt", "yuv420p", mp4], check=True)
for p in glob.glob(os.path.join(tmp, "*.jpg")): os.remove(p)
os.rmdir(tmp)
# Kontaktbogen: Spalten Front / 3-4 (45 Grad) / Seite (90) / Ruecken (180); erste Zeile Referenz-Sprites
VIEWS = [("Front", 1, "view_front"), ("3/4", 23, "view_q34_r0.5"), ("Seite", 46, "view_side_stand"), ("Ruecken", 91, "view_back")]
def ref(n):
    im = cv2.imread(SPR + "/nami_%04d.png" % (names.index(n) + 1), -1); a = im[..., 3:4] / 255.0
    bg = np.full_like(im[..., :3], (110, 92, 82)); return (im[..., :3] * a + bg * (1 - a)).astype(np.uint8)
rows = []
r0 = []
for t, _, n in VIEWS:
    im = cv2.resize(ref(n), (300, 300)); im = np.concatenate([im, np.full((233, 300, 3), (110, 92, 82), np.uint8)], 0); lab(im, "Referenz " + t, 26, 0.55); r0.append(im)
rows.append(np.concatenate(r0, 1))
for v in VARS:
    r = []
    for t, f, _ in VIEWS:
        im = cv2.imread(os.path.join(D, "out_" + v, "orbit", "f_%04d.png" % f)); im = cv2.resize(im, (300, 533)); lab(im, "%s %s" % (v, t), 26, 0.55); r.append(im)
    rows.append(np.concatenate(r, 1))
cv2.imwrite(os.path.join(OUT, "ansichten_%s.jpg" % "".join(VARS)), np.concatenate(rows, 0), [cv2.IMWRITE_JPEG_QUALITY, 90])
print("DONE", mp4, k, "Bilder")
