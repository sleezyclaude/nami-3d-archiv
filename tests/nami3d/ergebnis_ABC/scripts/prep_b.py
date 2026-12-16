"""Variante B, Vorberechnung (venv-Python): Front-Silhouette -> geschlossenes Volumen als npz (verts, quads, uvs).
Dicke = Halbkreis-Profil ueber dem Randabstand; Kopf (oberhalb Halstuch) eigenes, dickeres Profil auf demselben Netz.
usage: python -I prep_b.py <spr_dir> <out.npz> [step=3] [r_body=120] [k_body=0.75] [k_head=0.85]"""
import sys, json, numpy as np, cv2
from scipy import ndimage
spr, out = sys.argv[1], sys.argv[2]; a_ = [float(x) for x in sys.argv[3:]] + [None] * 4
step = int(a_[0] or 3); R_all = a_[1] or 120.0; k_body = a_[2] or 0.75; k_head = a_[3] or 0.85
names = [m["name"] for m in json.load(open(spr + "/meta.json"))]
al = cv2.imread(spr + "/nami_%04d.png" % (names.index("view_front") + 1), cv2.IMREAD_UNCHANGED)[..., 3]
a = al[::step, ::step] > 127; hm = np.zeros_like(a); hm[:int(0.608 * 900 / step)] = True; hm &= a
d_all = ndimage.distance_transform_edt(a) * step; d_head = ndimage.distance_transform_edt(hm) * step; R_head = d_head.max()
def prof(d, R): d = np.minimum(d, R); return np.sqrt(np.maximum(0, d * (2 * R - d)))
t = np.maximum(prof(d_all, R_all) * k_body, prof(d_head, R_head) * k_head); t = ndimage.gaussian_filter(t, 1.0) * a
H, W = a.shape; vid = -np.ones((2, H, W), int); verts, uvs = [], []
for side, sg in ((0, -1), (1, 1)):
    ys, xs = np.where(a)
    for yy, xx in zip(ys, xs):
        vid[side, yy, xx] = len(verts); verts.append((xx * step, sg * t[yy, xx], yy * step)); uvs.append((xx * step / 900.0, 1 - yy * step / 900.0))
quads = []; ec = {}
for yy in range(H - 1):
    for xx in range(W - 1):
        q = [(yy, xx), (yy, xx + 1), (yy + 1, xx + 1), (yy + 1, xx)]
        if all(a[p] for p in q):
            quads.append([vid[0][p] for p in q]); quads.append([vid[1][p] for p in q][::-1])
            for i in range(4):
                e = (q[i], q[(i + 1) % 4]); k = tuple(sorted(e)); ec.setdefault(k, []).append(e)
for k, es in ec.items():
    if len(es) == 1:
        p, q = es[0]; quads.append([vid[0][q], vid[0][p], vid[1][p], vid[1][q]])
np.savez_compressed(out, verts=np.array(verts, np.float32), quads=np.array(quads, np.int32), uvs=np.array(uvs, np.float32))
print("B mesh", len(verts), "verts", len(quads), "quads", "t_max px %.0f" % t.max(), "head R %.0f" % R_head)
# Fuell-Texturen fuer die Flanken: Tusche-Kontur entfernt, Fellfarbe nach aussen fortgesetzt (naechster Innenpixel).
# Sonst zieht die Projektion die schwarze Kontur als Band ueber die Seite.
import os
for nm in ("view_front", "view_back"):
    im = cv2.imread(spr + "/nami_%04d.png" % (names.index(nm) + 1), cv2.IMREAD_UNCHANGED).astype(np.float32)
    rgb = im[..., :3]; al_ = im[..., 3] > 127; lum = rgb.mean(2) / 255.0
    good = al_ & (lum > 0.30); good = ndimage.binary_erosion(good, iterations=3)
    _, (iy, ix) = ndimage.distance_transform_edt(~good, return_indices=True)
    fill = rgb[iy, ix]; fill = cv2.GaussianBlur(fill, (0, 0), 2.0)
    cv2.imwrite(os.path.join(os.path.dirname(os.path.abspath(out)), "fill_%s.png" % nm), fill.astype(np.uint8))
print("fills written")
