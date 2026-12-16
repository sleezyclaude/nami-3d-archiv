import cv2, numpy as np, os, sys
H = os.path.dirname(os.path.abspath(__file__)); R20 = os.path.join(H, "..", "out_r20")
CW, CH = 360, 420
def fit(im, crop=None):
    if crop: h, w = im.shape[:2]; y0, y1, x0, x1 = crop; im = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    s = min(CW / im.shape[1], CH / im.shape[0]); im = cv2.resize(im, (int(im.shape[1] * s), int(im.shape[0] * s)), interpolation=cv2.INTER_AREA)
    c = np.full((CH, CW, 3), 235, np.uint8); y = (CH - im.shape[0]) // 2; x = (CW - im.shape[1]) // 2; c[y:y + im.shape[0], x:x + im.shape[1]] = im; return c
ROWS = [("V0  N4/N5 (Referenz)", "V0"), ("V1  Shiba-nah stilisiert", "V1"), ("V2  Shiba-naeher", "V2"), ("V3  V1 + Knick-Ohr", "V3"), ("V4  2,5D R20/M3 (Referenz)", None)]
COLS = ["vorn", "3/4", "Seite", "hinten", "Kopf 3/4 neutral", "Kopf 3/4 freudig"]
BODY = (0.22, 0.80, 0.0, 1.0); HEAD = (0.25, 0.75, 0.0, 1.0)
rows = []
for lab, v in ROWS:
    if v:
        d = os.path.join(H, v, "r"); ims = [fit(cv2.imread(os.path.join(d, "view_%03d.png" % a)), BODY) for a in (0, 35, 90, 180)]
        ims += [fit(cv2.imread(os.path.join(d, "expr_%s.png" % e)), HEAD) for e in ("neutral", "freudig")]
        for a, n in zip((0, 35, 90, 180), range(4)): cv2.imwrite(os.path.join(H, "einzel", "%s_%s.jpg" % (v, ["vorn", "34", "seite", "hinten"][n])), cv2.imread(os.path.join(d, "view_%03d.png" % a)))
        for e in ("neutral", "freudig"): cv2.imwrite(os.path.join(H, "einzel", "%s_kopf34_%s.jpg" % (v, e)), cv2.imread(os.path.join(d, "expr_%s.png" % e)))
    else:
        fs = ["ortho8/view_front.png", "ortho8/view_q34_r0.5.png", "ortho8/view_side_stand.png", "ortho8/view_back.png", "ortho8/view_q34_r0.5.png", "orthoexpr/expr_happy.png"]
        ims = []
        for i, f in enumerate(fs):
            im = cv2.imread(os.path.join(R20, f)); bg = (im.sum(2) < 20); im[bg] = 235
            ims.append(fit(im, (0.0, 0.6, 0.15, 0.85) if i >= 4 else None))
    row = np.concatenate(ims, 1); lab_ = np.full((CH, 250, 3), 255, np.uint8)
    for k, t in enumerate(lab.split("  ")): cv2.putText(lab_, t, (12, 190 + 40 * k), cv2.FONT_HERSHEY_SIMPLEX, 0.75 if k else 1.1, (40, 40, 40), 2)
    rows.append(np.concatenate([lab_, row], 1))
hdr = np.full((60, rows[0].shape[1], 3), 255, np.uint8)
for i, c in enumerate(COLS): cv2.putText(hdr, c, (250 + i * CW + 14, 42), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (40, 40, 40), 2)
out = np.concatenate([hdr] + rows, 0); cv2.imwrite(os.path.join(H, "varianten_ansichten.jpg"), out, [cv2.IMWRITE_JPEG_QUALITY, 88]); print(out.shape)
