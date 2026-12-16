"""N2: Bildtafeln (nur Look A) + Vorher/Nachher gegen N1."""
import cv2, numpy as np, os
D = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(D, "final_n2"); N1 = os.path.join(D, "n1_backup", "final"); NF = os.path.join(D, "final_n2_ohnefell"); O = os.path.join(F, "tafeln")
os.makedirs(O, exist_ok=True); FONT = cv2.FONT_HERSHEY_SIMPLEX
def lab(im, t, s=1.3):
    im = im.copy(); cv2.putText(im, t, (28, 70), FONT, s, (255, 255, 255), 8, cv2.LINE_AA); cv2.putText(im, t, (28, 70), FONT, s, (60, 40, 40), 3, cv2.LINE_AA); return im
def rd(p):
    i = cv2.imread(p)
    if i is None: raise SystemExit("fehlt: " + p)
    return i
def W(n, im): cv2.imwrite(os.path.join(O, n), im, [cv2.IMWRITE_JPEG_QUALITY, 92])
names = {0: "vorn", 35: "3/4", 90: "Seite", 180: "hinten"}
for pose, tag in (("stand", "stehend"), ("sit", "sitzend")):
    W("ansichten_%s.jpg" % tag, np.concatenate([lab(rd(os.path.join(F, pose, "view_%03d.png" % d))[260:1760], names[d]) for d in (0, 35, 90, 180)], 1))
EX = [("neutral", "neutral"), ("freudig", "freudig"), ("redend", "redend offen"), ("hihi", "^^ Lachaugen"), ("sneaky", "sneaky"), ("wow", "wow")]
ims = [lab(rd(os.path.join(F, "E", "expr_%s.png" % n))[250:1450], t) for n, t in EX]
W("ausdrucksblatt.jpg", np.concatenate([np.concatenate(ims[:3], 1), np.concatenate(ims[3:], 1)], 0))
ref = cv2.imread(os.path.join(D, "..", "rig", "c3_m3", "tex", "view_front.png"), cv2.IMREAD_UNCHANGED)
if ref.shape[2] == 4:
    a = ref[:, :, 3:] / 255.0; ref = (ref[:, :, :3] * a + 246 * (1 - a)).astype(np.uint8)
ys, xs = np.where(ref.min(2) < 240); ref = ref[ys.min() - 20:ys.max() + 20, xs.min() - 20:xs.max() + 20]
H = 1500; ref = cv2.resize(ref, (int(ref.shape[1] * H / ref.shape[0]), H)); pad = (1080 - ref.shape[1]) // 2
ref = cv2.copyMakeBorder(ref, 0, 0, max(pad, 0), max(1080 - ref.shape[1] - pad, 0), cv2.BORDER_CONSTANT, value=(246, 246, 246))[:, :1080]
W("vergleich_2d_3d.jpg", np.concatenate([lab(ref, "2D (Zeichnung)"), lab(rd(os.path.join(F, "sit", "view_000.png"))[260:1760], "3D N2 sitzend"), lab(rd(os.path.join(F, "stand", "view_000.png"))[260:1760], "3D N2 stehend")], 1))
# Vorher/Nachher
vn = []
for d in (0, 35, 90, 180):
    vn.append(np.concatenate([lab(rd(os.path.join(N1, "A", "view_%03d.png" % d))[260:1760], "N1 " + names[d]), lab(rd(os.path.join(NF, "stand", "view_%03d.png" % d))[260:1760], "N2 ohne Fell"), lab(rd(os.path.join(F, "stand", "view_%03d.png" % d))[260:1760], "N2 mit Fell")], 1))
W("vorher_nachher_ansichten.jpg", np.concatenate([vn[0], vn[1]], 0)); W("vorher_nachher_seite_hinten.jpg", np.concatenate([vn[2], vn[3]], 0))
ve = [np.concatenate([lab(rd(os.path.join(N1, "E", "expr_%s.png" % n))[250:1450], "N1 " + t), lab(rd(os.path.join(NF, "E", "expr_%s.png" % n))[250:1450], "N2 ohne Fell"), lab(rd(os.path.join(F, "E", "expr_%s.png" % n))[250:1450], "N2 mit Fell")], 1) for n, t in (("freudig", "freudig"), ("hihi", "^^"), ("wow", "wow"))]
W("vorher_nachher_gesicht.jpg", np.concatenate(ve, 0))
W("kopf_3viertel_rim.jpg", np.concatenate([lab(rd(os.path.join(F, "kopf", "view_%s.png" % d))[150:1500], "Kopf 3/4") for d in ("030", "-30")], 1))
print("ok", O)
