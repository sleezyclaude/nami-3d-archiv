# F22 Blender-Fassung: Stimme + leichte SFX + Musik A1 (20 dB unter Stimme). Aufruf: python3 f22_audio.py out.wav
import os, sys, json, numpy as np, soundfile as sf
SRC = "/mnt/project-files/projekt-b-blender/post/assets"   # Projekt B: eigene Kopien, nichts aus der 2D-Produktion
sys.path.insert(0, SRC)
from dsp import SR, ns, tt, place, pan, fades, lp, hp, bp, integrated, write_wav
from scipy.signal import resample_poly
from math import gcd
HERE = os.path.dirname(os.path.abspath(__file__)); F22 = os.path.dirname(HERE)
def load(p):
    import subprocess; subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-ar", str(SR), "-ac", "2", "/tmp/_l.wav"], check=True)
    v, _ = sf.read("/tmp/_l.wav"); return v.T.astype(float)
voice = load(F22 + "/f22_full.wav"); N = voice.shape[1] + ns(0.5); rng = np.random.default_rng(22)
sfx = np.zeros((2, N + ns(3)))
def S(x, t, g=1.0, p=0.0):
    x = np.asarray(x, float); x = pan(x, p) if x.ndim == 1 else x; place(sfx, x, t, g)
def creak(d=0.55):   # Holztuer knarzt: gleitende Resonanz + Rauschkoernung
    t = tt(d); f = 180 + 90 * np.sin(np.pi * t / d); ph = 2 * np.pi * np.cumsum(f) / SR
    grain = (rng.random(len(t)) < 0.02).astype(float); y = np.sin(ph) * (0.4 + bp(grain, 300, 1500) * 6)
    return fades(bp(y * np.sin(np.pi * t / d), 150, 2500), 0.03, 0.12)
def snore(d=0.9, g=1.0):
    t = tt(d); env = np.sin(np.pi * t / d) ** 2; n = rng.standard_normal(len(t)); buzz = np.sign(np.sin(2 * np.pi * 38 * t)) * 0.5
    return fades(lp(bp(n, 80, 900) * (0.6 + buzz) * env, 1200), 0.05, 0.15) * g
def soft_ring():   # helles, weiches Geraeusch-Ring-Signal (Glas)
    t = tt(0.9); y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / dcy) for f, a, dcy in [(1568, 1, .35), (2349, .5, .25), (3136, .25, .18)])
    return fades(hp(y, 600), 0.003, 0.2)
def thud(f=110, d=0.18):
    t = tt(d); return fades(lp(np.sin(2 * np.pi * f * t * (1 - 0.3 * t / d)) * np.exp(-t / 0.05), 600), 0.002, 0.04)
def tick():
    t = tt(0.04); return fades(hp(rng.standard_normal(len(t)) * np.exp(-t / 0.005), 3000), 0.0005, 0.01)
def whoosh_soft(d=0.7):   # sehr leise Luft beim Fensterdurchflug (kein Woosh-Effekt, nur Luft)
    t = tt(d); return fades(bp(rng.standard_normal(len(t)) * np.sin(np.pi * t / d) ** 2, 400, 1800), 0.1, 0.2)
PAWS = list(np.load(SRC + "/paw_pool.npy", allow_pickle=True))
S(creak(), 1.78, 0.18, -0.5)
S(snore(0.8, 0.5), 3.3, 0.10, -0.2); S(snore(0.8, 0.5), 4.3, 0.08, -0.2)
S(whoosh_soft(), 4.95, 0.05)
for k in range(27): S(tick(), 13.5 + k * 0.2, 0.05, 0.3)          # Wecker im Zeitraffer
for a in (19.784, 20.484, 20.984): S(soft_ring(), a - 0.35, 0.05, -0.4)   # Ringe starten an der Tuer
S(thud(), 22.88, 0.22); S(thud(160, 0.1), 22.94, 0.10)
for k, ts in enumerate((22.90, 23.02)): S(np.asarray(PAWS[(k * 7) % len(PAWS)], float), ts, 0.05, 0.1 * (-1) ** k)   # nur Landung, kein Laufen
for ts in (17.43, 17.64, 17.85): S(soft_ring(), ts, 0.025, 0.2)   # Haekchen in der Denkblase
for k in range(4): S(snore(0.75, 1.0), 31.63 + k * 0.85, 0.22, 0.35)  # Partner schnarcht laut
mus = load(SRC + "/musik_A1.mp3")
off = ns(0.570)   # erster Schlag auf 0,0 s
m = np.zeros((2, N));
src = mus[:, off:]; reps = int(np.ceil(N / src.shape[1])) + 1; src = np.tile(src, reps)[:, :N]; m[:] = src
v = np.zeros((2, N)); v[:, :voice.shape[1]] = voice
lv = integrated(v); v *= 10 ** ((-16 - lv) / 20)
lm = integrated(m); m *= 10 ** ((-36.5 - lm) / 20)
m[:, -ns(1.2):] *= np.linspace(1, 0, ns(1.2))
out = v + m + sfx[:, :N]
pk = np.max(np.abs(out)); out *= min(1, 0.89 / pk)
write_wav(sys.argv[1], out); print("LUFS", round(integrated(out), 1), "peak", round(20 * np.log10(np.max(np.abs(out))), 1))
