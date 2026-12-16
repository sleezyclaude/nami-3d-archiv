"""M3: offene dunkle Striche oberhalb der Augen (Ohransatz-Linien der gezeichneten Ohren) aus den 3/4-Kopfzeichnungen wegmalen.
Geschlossene Ringe (Augenbrauen-Punkte) und alles, was mit den Augen verbunden ist (Wimpern), bleibt."""
import cv2, numpy as np, sys, os
D = sys.argv[1]
for nm in ("view_q34_r0.3_head", "view_q34_r0.5_head", "view_q34_r0.7_head", "view_q34_l0.5_head", "view_q34_l0.7_head"):
    p0 = os.path.join(D, "tex", nm + ".png"); im = cv2.imread(p0, -1); a = im[..., 3] > 20
    dark = (im[..., :3].astype(float).mean(2) < 80) & a
    n, lab, st, _ = cv2.connectedComponentsWithStats(dark.astype(np.uint8))
    big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); eye_top = st[big, cv2.CC_STAT_TOP]
    kill = np.zeros_like(dark)
    for i in range(1, n):
        x, y, w, h, ar = st[i]
        if i == big or y >= eye_top or ar > 4000: continue   # Augen, Nase/Mund (beginnen unterhalb), grosse Flaechen bleiben
        m = (lab == i).astype(np.uint8); cs, hier = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        if hier is not None and (hier[0][:, 3] >= 0).any(): continue   # hat ein Loch (Brauenpunkt, fernes Auge) -> behalten
        hull = cv2.convexHull(np.concatenate(cs)); 
        if cv2.contourArea(hull) > 2.8 * ar: continue                    # fast geschlossener Ring (Brauenpunkt mit Luecke) -> behalten
        kill |= m > 0
    kill = cv2.dilate(kill.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2)
    for sub in ("tex", "texc"):
        p = os.path.join(D, sub, nm + ".png"); im2 = cv2.imread(p, -1)
        if im2 is None: continue
        for ch in range(3):   # kanalweise in Originaltiefe (texc ist 16 bit, kalibriert)
            c_ = im2[..., ch]; src = c_.astype(np.float32); fix = cv2.inpaint(src, kill, 7, cv2.INPAINT_TELEA)
            im2[..., ch] = np.where(kill > 0, np.clip(fix, 0, 65535 if im2.dtype == np.uint16 else 255).astype(im2.dtype), c_)
        cv2.imwrite(p, im2)
    print(nm, "Augen-Oberkante", eye_top, "weggemalt px", int(kill.sum()))
