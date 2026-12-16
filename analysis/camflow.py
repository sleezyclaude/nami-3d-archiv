# Kamerabewegung pro Bild aus einem Video schaetzen (Projekt B, 14.12.2026).
# Globale Bewegung = robuste Aehnlichkeitstransformation (Verschiebung, Zoom, Drehung) aus verfolgten Merkmalspunkten.
# Ausgabe: CSV pro Bild + Zusammenfassung pro Einstellung. Einheit Verschiebung: Bildbreiten pro Sekunde.
import cv2, numpy as np, sys, csv, json
src, out = sys.argv[1], sys.argv[2]
cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS) or 30
W = 270; prev = None; rows = []; i = 0
while True:
    ok, f = cap.read()
    if not ok: break
    h = int(f.shape[0] * W / f.shape[1]); g = cv2.cvtColor(cv2.resize(f, (W, h), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    r = dict(f=i, t=i / fps, tx=0, ty=0, zoom=0, rot=0, diff=0, inl=0)
    if prev is not None:
        r["diff"] = float(np.abs(g.astype(float) - prev.astype(float)).mean())
        p0 = cv2.goodFeaturesToTrack(prev, 400, 0.01, 6)
        if p0 is not None and len(p0) >= 12:
            p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, p0, None, winSize=(21, 21), maxLevel=3)
            a, b = p0[st == 1], p1[st == 1]
            if len(a) >= 10:
                M, inl = cv2.estimateAffinePartial2D(a, b, method=cv2.RANSAC, ransacReprojThreshold=1.5)
                if M is not None:
                    s = float(np.hypot(M[0, 0], M[1, 0])); ang = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
                    r.update(tx=float(M[0, 2]) / W * fps, ty=float(M[1, 2]) / W * fps, zoom=(s - 1) * fps, rot=ang * fps, inl=int(inl.sum()))
    rows.append(r); prev = g; i += 1
# harte Schnitte: Bilddifferenz-Spruenge
d = np.array([r["diff"] for r in rows]); med = np.median(d[1:]) + 1e-6
cuts = [k for k in range(1, len(d)) if d[k] > max(18, 6 * med) and d[k] > 2.5 * max(d[k - 1], d[min(k + 1, len(d) - 1)] if k + 1 < len(d) else 0, 1)]
with open(out + "_frames.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) + ["cut"]); w.writeheader()
    for r in rows: w.writerow(dict(r, cut=int(r["f"] in cuts)))
# Kennzahlen: Kamera-Tempo (Verschiebung + Zoom zusammengefasst), geglaettet ueber 3 Bilder
sp = np.array([np.hypot(r["tx"], r["ty"]) + abs(r["zoom"]) * 0.5 for r in rows])
for c in cuts: sp[c] = np.nan
def seg_stats(a, b):
    v = sp[a:b]; v = v[~np.isnan(v)]
    if len(v) < 6: return None
    vs = np.convolve(v, np.ones(3) / 3, mode="same"); acc = np.diff(vs) * fps; jerk = np.diff(acc) * fps
    tx = np.array([rows[k]["tx"] for k in range(a, b)]); ty = np.array([rows[k]["ty"] for k in range(a, b)])
    ang = np.arctan2(ty, tx); mv = np.hypot(tx, ty) > 0.02
    turns = int(np.sum(np.abs(np.diff(np.unwrap(ang[mv]))) > np.pi / 2)) if mv.sum() > 3 else 0
    still = float(np.mean(vs < 0.01))
    z = np.array([rows[k]["zoom"] for k in range(a, b)]); kind = "push/pull" if np.mean(np.abs(z)) * 0.5 > np.mean(np.hypot(tx, ty)) else "track/pan"
    return dict(start=round(a / fps, 2), dur=round((b - a) / fps, 2), speed_med=round(float(np.median(vs)), 3), speed_p95=round(float(np.percentile(vs, 95)), 3),
                acc_p95=round(float(np.percentile(np.abs(acc), 95)), 2), jerk_med=round(float(np.median(np.abs(jerk))), 1), jerk_p95=round(float(np.percentile(np.abs(jerk), 95)), 1),
                jerk_rel=round(float(np.percentile(np.abs(jerk), 95) / (np.median(vs) + 0.02)), 1), turns=turns, still=round(still, 2), kind=kind)
bounds = [0] + cuts + [len(rows)]; segs = [s for s in (seg_stats(a, b) for a, b in zip(bounds, bounds[1:])) if s]
json.dump(dict(video=src, fps=fps, frames=len(rows), cuts=[round(c / fps, 2) for c in cuts], cuts_per_min=round(len(cuts) / (len(rows) / fps) * 60, 1), shots=segs), open(out + "_summary.json", "w"), indent=1)
print(len(rows), "frames", len(cuts), "cuts")
for s in segs: print(s)
