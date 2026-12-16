"""Stufe-1b-Vorschau V03b (15.12.2026): Vorher (V03-Vorschau, sonst V02-Final) | Nachher (V03b, Eevee) je Abschnitt als MP4 + Kontaktbogen + Messtabelle.
usage: python -I compare_v3.py <out_dir>"""
import sys, os, csv, glob, subprocess, json
import numpy as np, cv2
T = r"C:\Users\mauri\Desktop\Claude\Nami-Blender\tests"; OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
V2 = os.path.join(T, "v2", "final", "frames")
SRC_V3 = [(1, 161, "k1r6/out_pv_bedA"), (162, 267, "k1r6/out_pv_clearA"), (268, 402, "k1r6/out_pv_bedB"), (403, 750, "k2/out_pv_bedB"), (751, 1111, "k3/out_pv_bedB")]
SRC = [(1, 402, "k1r6/out_pvb_comb", False), (727, 750, "k2/out_pvb_bedB", True), (751, 1008, "k3/out_pvb_bedB", True)]   # (a, b, dir, noch spiegeln)
AREA = {}
for k in ("k1r6", "k2", "k3"):
    p = os.path.join(T, k, "mess", "area_now.csv")
    if os.path.exists(p):
        for r in csv.DictReader(open(p)):
            if r.get("nami_oben"): AREA[int(r["frame"])] = float(r["nami_unten"]) - float(r["nami_oben"])
SECTIONS = [("A_hook_0-4.9", 0.0, 4.9), ("L_lichtung_5-9.3", 5.0, 9.3), ("B_dialog_9.3-13.4", 9.3, 13.4),
            ("D_korb_24.2-30.3", 24.2, 30.3), ("E_ende_29.5-33.6", 29.5, 33.6)]
CUTS = {"D_korb_24.2-30.3": [24.667], "E_ende_29.5-33.6": [30.767], "L_lichtung_5-9.3": [9.3]}
def after_path(f):
    for a, b, d, fl in SRC:
        if a <= f <= b:
            p = os.path.join(T, d, "f_%04d.png" % f); return (p, fl) if os.path.exists(p) else None
def before_img(f):
    for a, b, d in SRC_V3:
        if a <= f <= b:
            p = os.path.join(T, d, "f_%04d.png" % f)
            if os.path.exists(p): return cv2.imread(p)[:, ::-1], "VORHER V03"
    return cv2.imread(os.path.join(V2, "f_%04d.png" % f)), "VORHER V02 (V03 hatte hier nichts)"
def load_after(f):
    r = after_path(f)
    if not r: return None
    im = cv2.imread(r[0]); return im[:, ::-1] if r[1] else im
def hsv_stats(im):
    h = cv2.cvtColor(cv2.resize(im, (270, 480)), cv2.COLOR_BGR2HSV).astype(np.float32); v = h[..., 2] / 2.55
    return v.mean(), np.percentile(v, 5), h[..., 1].mean() / 2.55
WAV = os.path.join(r"C:\Users\mauri\Desktop\Claude\Nami-Blender\f22", "full", "f22_full_m15.wav")
FF = glob.glob(os.path.join(os.environ["LOCALAPPDATA"], "Microsoft", "WinGet", "Packages", "**", "ffmpeg.exe"), recursive=True)[0]
rows = []; sheet = []
for name, t0, t1 in SECTIONS:
    f0, f1 = int(round(t0 * 30)) + 1, int(round(t1 * 30)); d = os.path.join(OUT, "_tmp_" + name); os.makedirs(d, exist_ok=True)
    stA, stB, boxes, minv = [], [], [], 999; k = 0; picks = []
    for f in range(f0, f1 + 1):
        a, lab_a = before_img(f); b = load_after(f)
        if a is None or b is None: continue
        a = cv2.resize(a, (540, 960)); b = cv2.resize(b, (540, 960))
        sa, sb = hsv_stats(a), hsv_stats(b); stA.append(sa); stB.append(sb); minv = min(minv, sb[0])
        if f in AREA: boxes.append(AREA[f])
        fr = np.concatenate([a, b], 1)
        for x, lab in ((10, lab_a), (550, "NACHHER V03b (Eevee)")):
            cv2.putText(fr, lab, (x, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 4); cv2.putText(fr, lab, (x, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        cv2.putText(fr, "%.2f s" % ((f - 1) / 30), (10, 950), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        k += 1; cv2.imwrite(os.path.join(d, "c_%04d.jpg" % k), fr, [cv2.IMWRITE_JPEG_QUALITY, 92])
        if (f - f0) % 15 == 0: picks.append(cv2.resize(fr, (432, 384)))
    mp4 = os.path.join(OUT, "%s_vorher_nachher.mp4" % name)
    subprocess.run([FF, "-y", "-loglevel", "error", "-framerate", "30", "-i", os.path.join(d, "c_%04d.jpg"), "-ss", "%.3f" % ((f0 - 1) / 30), "-i", WAV,
                    "-t", "%.3f" % (k / 30), "-c:v", "libx264", "-crf", "22", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", mp4], check=True)
    cutv = []
    for tc in CUTS.get(name, []):
        fc = int(round(tc * 30)) + 1; vs = []
        for f in range(fc - 2, fc + 3):
            b_ = load_after(f)
            if b_ is not None: vs.append(hsv_stats(b_)[0])
        if vs: cutv.append(round(min(vs), 1))
    A = np.array(stA).mean(0); B = np.array(stB).mean(0)
    rows.append([name, k, "%.1f" % A[0], "%.1f" % B[0], "%.1f" % A[1], "%.1f" % B[1], "%.1f" % A[2], "%.1f" % B[2], "%.1f" % minv,
                 "%.2f" % (min(boxes) if boxes else -1), "%.2f" % (np.median(boxes) if boxes else -1), ";".join(map(str, cutv))])
    sheet.append(np.concatenate(picks[:8] + [np.zeros_like(picks[0])] * (8 - len(picks[:8])), 1))
    for p in glob.glob(os.path.join(d, "*.jpg")): os.remove(p)
    os.rmdir(d); print(name, k, "frames", rows[-1])
cv2.imwrite(os.path.join(OUT, "kontaktbogen_vorher_nachher.jpg"), np.concatenate(sheet, 0), [cv2.IMWRITE_JPEG_QUALITY, 88])
hdr = ["abschnitt", "bilder", "V_vorher", "V_nachher", "dunkel5_vorher", "dunkel5_nachher", "sat_vorher", "sat_nachher", "min_V_bild_nachher",
       "nami_hoehe_min_proj", "nami_hoehe_median_proj", "min_V_an_schnitten_nachher"]
with open(os.path.join(OUT, "messtabelle.csv"), "w", newline="") as fh: w = csv.writer(fh); w.writerow(hdr); w.writerows(rows)
print("COMPARE_DONE")
