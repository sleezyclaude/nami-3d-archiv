"""M2: 3/4-Kopfzeichnungen fuer den beweglichen Kopf saeubern: Umriss-Tusche der Zeichnung (aussen) und Ohren entfernen -
die 3D-Huelle zeichnet die Kontur selbst, Ohren sind Geometrie. Sonst liegen diese Striche als Streifen auf Stirn/Hinterkopf."""
import cv2, numpy as np, sys, os
D = sys.argv[1]; band = int(sys.argv[2]) if len(sys.argv) > 2 else 16; ytop = int(sys.argv[3]) if len(sys.argv) > 3 else 12
for nm in ("view_q34_r0.3_head", "view_q34_r0.5_head", "view_q34_r0.7_head", "view_q34_l0.5_head", "view_q34_l0.7_head"):
    im = cv2.imread(os.path.join(D, "tex", nm + ".png"), -1); a = im[..., 3] > 20
    lum = im[..., :3].astype(float).mean(2); dark = lum < 80
    outside = cv2.dilate((~a).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=band) > 0
    # dunkle Pixel, die mit dem Aussenrand zusammenhaengen (Umrisslinie)
    n, lab = cv2.connectedComponents((dark & a).astype(np.uint8))
    edge_ids = set(np.unique(lab[outside & dark & a])) - {0}
    rim = np.isin(lab, list(edge_ids)) & outside
    # Ohren: alles oberhalb der Schaedeldecke in der Kopfmitte (Spalte zwischen den Augen)
    cols = np.where(a.any(0))[0]; xc = int((cols.min() + cols.max()) / 2); rows = np.where(a[:, xc - 15:xc + 15].any(1))[0]
    sk = rows.min() + ytop; yy = np.arange(a.shape[0])[:, None]
    kill = rim | (a & (yy < sk))
    kill = cv2.dilate(kill.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2) > 0
    for sub in ("tex", "texc"):
        p = os.path.join(D, sub, nm + ".png"); im2 = cv2.imread(p, -1)
        if im2 is None: continue
        mx = 65535 if im2.dtype == np.uint16 else 255
        alpha = im2[..., 3].astype(float); alpha[kill] = 0; im2[..., 3] = alpha.astype(im2.dtype); cv2.imwrite(p, im2)
    print(nm, "entfernt px", int(kill.sum()), "Schaedeldecke y", sk)
