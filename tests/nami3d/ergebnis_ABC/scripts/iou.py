"""Silhouetten-IoU der Varianten gegen die Referenz-Sprites (Alpha > 127). usage: python -I iou.py <spr_dir> <out_A> <out_B> <out_C>"""
import sys, json, cv2, numpy as np, os
spr = sys.argv[1]; names = [m["name"] for m in json.load(open(spr + "/meta.json"))]
def ref(n): return cv2.imread(spr + "/nami_%04d.png" % (names.index(n) + 1), -1)[..., 3] > 127
R = {"front": ref("view_front"), "back": ref("view_back"), "side": ref("view_side_stand"), "q34": ref("view_q34_r0.5")}
res = {}
for d in sys.argv[2:]:
    v = os.path.basename(d.rstrip("/\\"))[-1]; res[v] = {}
    for k, r in R.items():
        p = os.path.join(d, "ortho", k + ".png")
        if not os.path.exists(p): continue
        a = cv2.imread(p, -1)[..., 3] > 127
        for cand in (a, a[:, ::-1]):   # Seiten-Referenz kann gespiegelt liegen: beste Orientierung zaehlt, wird vermerkt
            pass
        iou = (a & r).sum() / max(1, (a | r).sum()); iou_m = (a[:, ::-1] & r).sum() / max(1, (a[:, ::-1] | r).sum())
        res[v][k] = round(float(iou), 3) if k != "side" else {"iou": round(float(max(iou, iou_m)), 3), "gespiegelt": bool(iou_m > iou)}
print(json.dumps(res, indent=1)); json.dump(res, open("iou.json", "w"), indent=1)
