"""M2 Lippensync: Lautstaerke der Tonspur pro Bild (30 fps) -> Sprechbild mit passender Mundoeffnung (aus den Original-Sprechbildern talk_front_00-59 gemessen)."""
import cv2, numpy as np, wave, json, sys, os
D, wav, out = sys.argv[1], sys.argv[2], sys.argv[3]; FPS = 30
ims = [cv2.imread(os.path.join(D, "tex", "talk_front_%02d.png" % i), -1) for i in range(60)]
st = np.stack([im[..., :3].astype(float).mean(2) for im in ims]); var = st.std(0); ys, xs = np.where(var > 12)
y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max(); print("Mundbereich", x0, x1, y0, y1)
def openness(im):
    c = im[y0:y1 + 1, x0:x1 + 1, :3].astype(float); b, g, r = c[..., 0], c[..., 1], c[..., 2]
    return int(((r > g + 25) & ((r + g + b) / 3 < 150)).sum() + ((r + g + b) / 3 < 60).sum())
op = np.array([openness(im) for im in ims]); order = np.argsort(op); print("Oeffnung min/max", op.min(), op.max())
w = wave.open(wav); n = w.getnframes(); sr = w.getframerate(); a = np.frombuffer(w.readframes(n), np.int16).astype(float) / 32768.0
hop = sr // FPS; rms = np.array([np.sqrt((a[i * hop:(i + 1) * hop] ** 2).mean()) for i in range(n // hop)])
rms = np.convolve(rms, [0.25, 0.5, 0.25], "same"); env = np.clip(rms / (np.percentile(rms, 95) + 1e-6), 0, 1)
env[rms < 0.02 * rms.max() + 1e-4] = 0
if len(sys.argv) > 4:   # M3: Wortzeiten - Mund nur in Woertern offen, in Pausen zu
    W = json.load(open(sys.argv[4]))["words"]; tt = (np.arange(len(env)) + 0.5) / FPS
    inw = np.zeros(len(env), bool)
    for w_ in W: inw |= (tt >= w_["s"] - 0.03) & (tt <= w_["e"] + 0.02)
    env[~inw] = 0
    for w_ in W:   # jedes Wort oeffnet den Mund sichtbar (mind. 35 %), auch leise Silben
        m = (tt >= w_["s"]) & (tt <= w_["e"]); env[m] = np.maximum(env[m], 0.35)
lo, hi = op.min(), op.max(); seq = []
for e in env:
    tgt = lo + e * (hi - lo); i = int(np.argmin(np.abs(op - tgt))); seq.append("talk_front_%02d" % i)
json.dump({"dur": n / sr, "frames": seq, "env": [round(float(e), 3) for e in env]}, open(out, "w"))
print("Dauer %.2f s, Bilder %d" % (n / sr, len(seq)))
