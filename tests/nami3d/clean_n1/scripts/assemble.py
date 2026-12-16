"""N1: Bildtafeln aus den Endrendern (Ansichten A/B, Ausdrucksblatt, Vergleich mit 2D)."""
import cv2, numpy as np, os, sys
D = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(D, "final"); O = sys.argv[1] if len(sys.argv) > 1 else os.path.join(F, "tafeln")
os.makedirs(O, exist_ok=True)
FONT = cv2.FONT_HERSHEY_SIMPLEX
def lab(im, t, s=1.3):
    im = im.copy(); cv2.putText(im, t, (28, 70), FONT, s, (255, 255, 255), 8, cv2.LINE_AA); cv2.putText(im, t, (28, 70), FONT, s, (60, 40, 40), 3, cv2.LINE_AA); return im
def rd(p): return cv2.imread(p)
names = {0: "vorn", 35: "3/4", 90: "Seite", 180: "hinten"}
for v in ("A", "B"):
    ims = [lab(rd(os.path.join(F, v, "view_%03d.png" % d))[260:1760], names[d]) for d in (0, 35, 90, 180)]
    cv2.imwrite(os.path.join(O, "ansichten_%s.jpg" % v), np.concatenate(ims, 1), [cv2.IMWRITE_JPEG_QUALITY, 92])
ab = [lab(rd(os.path.join(F, "A", "view_%03d.png" % d))[260:1760], "A weich " + names[d]) for d in (0, 35)] + [lab(rd(os.path.join(F, "B", "view_%03d.png" % d))[260:1760], "B Kontur " + names[d]) for d in (0, 35)]
cv2.imwrite(os.path.join(O, "variante_A_vs_B.jpg"), np.concatenate(ab, 1), [cv2.IMWRITE_JPEG_QUALITY, 92])
EX = [("neutral", "neutral"), ("freudig", "freudig"), ("redend", "redend offen"), ("hihi", "^^ Lachaugen"), ("sneaky", "sneaky"), ("wow", "wow")]
ims = [lab(rd(os.path.join(F, "E", "expr_%s.png" % n))[250:1450], t) for n, t in EX]
sheet = np.concatenate([np.concatenate(ims[:3], 1), np.concatenate(ims[3:], 1)], 0)
cv2.imwrite(os.path.join(O, "ausdrucksblatt.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 92])
eb = [lab(rd(os.path.join(F, "E", "expr_%s.png" % n))[250:1450], "A " + n) for n in ("neutral", "freudig")] + [lab(rd(os.path.join(F, "EB", "expr_%s.png" % n))[250:1450], "B " + n) for n in ("neutral", "freudig")]
cv2.imwrite(os.path.join(O, "ausdruck_A_vs_B.jpg"), np.concatenate(eb, 1), [cv2.IMWRITE_JPEG_QUALITY, 92])
# Vergleich mit der 2D-Nami (bestehende Zeichnung, unveraendert gelesen)
ref = cv2.imread(os.path.join(D, "..", "rig", "c3_m3", "tex", "view_front.png"), cv2.IMREAD_UNCHANGED)
if ref.shape[2] == 4:
    a = ref[:, :, 3:] / 255.0; ref = (ref[:, :, :3] * a + 246 * (1 - a)).astype(np.uint8)
ys, xs = np.where(ref.min(2) < 240); ref = ref[ys.min() - 20:ys.max() + 20, xs.min() - 20:xs.max() + 20]
H = 1500; ref = cv2.resize(ref, (int(ref.shape[1] * H / ref.shape[0]), H)); pad = (1080 - ref.shape[1]) // 2
ref = cv2.copyMakeBorder(ref, 0, 0, max(pad, 0), max(1080 - ref.shape[1] - pad, 0), cv2.BORDER_CONSTANT, value=(246, 246, 246))[:, :1080]
cmp_ = [lab(ref, "2D (Zeichnung)"), lab(rd(os.path.join(F, "A", "view_000.png"))[260:1760], "3D N1 - A weich"), lab(rd(os.path.join(F, "B", "view_000.png"))[260:1760], "3D N1 - B Kontur")]
cv2.imwrite(os.path.join(O, "vergleich_2d_3d.jpg"), np.concatenate(cmp_, 1), [cv2.IMWRITE_JPEG_QUALITY, 92])
print("ok", O)
