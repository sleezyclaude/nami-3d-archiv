# Normal- und AO-Maps fuer Namis Sprites (13.12.2026). Aus der UNVERAENDERTEN Zeichnung abgeleitet, die Zeichnung selbst
# wird nicht angefasst: Hoehe = Abstand zum Silhouettenrand (Koerperrundung) + Abstand zu jeder Ink-Linie (Teil-Rundung).
# Aufruf: python3 maps.py <spriteDir> [sprite_size_px]   -> norm_0001.jpg (Tangentenraum, +y oben), ao_0001.jpg
import sys, os, glob, numpy as np
from PIL import Image
from scipy import ndimage as nd
from concurrent.futures import ProcessPoolExecutor
D = sys.argv[1]; SZ = float(sys.argv[2]) if len(sys.argv) > 2 else 900.0
RG, RP, SIG = 0.12 * SZ, 0.035 * SZ, 1.6
def prof(d, R): x = np.clip(d / R, 0, 1); return np.sqrt(1 - (1 - x) ** 2)
def one(fp):
    im = np.asarray(Image.open(fp).convert("RGBA")).astype(np.float32) / 255
    a = im[..., 3]; lum = 0.3 * im[..., 0] + 0.59 * im[..., 1] + 0.11 * im[..., 2]
    inside = a > 0.5; ink = inside & (lum < 0.22)
    dg = nd.distance_transform_edt(inside); dp = nd.distance_transform_edt(inside & ~ink)
    H = 0.62 * RG * prof(dg, RG) + 0.38 * RP * prof(dp, RP)
    H = nd.gaussian_filter(H, SIG)
    gy, gx = np.gradient(H); k = 1.0
    n = np.dstack([-gx * k, gy * k, np.ones_like(H)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    n[~inside] = (0, 0, 1)
    # crevice AO: inner ink lines (not the outer silhouette) darken their surroundings a little
    inner = ink & (dg > 5); dI = nd.distance_transform_edt(~inner)
    ao = 1 - 0.22 * np.exp(-dI / (0.012 * SZ)); ao[~inside] = 1
    ao = nd.gaussian_filter(ao, 1.2)
    num = os.path.basename(fp)[5:9]
    Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8)).save(os.path.join(D, f"norm_{num}.jpg"), quality=92)
    Image.fromarray((np.clip(ao, 0, 1) * 255).astype(np.uint8)).save(os.path.join(D, f"ao_{num}.jpg"), quality=90)
    if os.environ.get("DEPTH"):   # 2,5D-Volumenkarte v2 (14.12.): Aussen-Outline bleibt FLACH (kein Strecken ueber die Randwand),
        # Woelbung beginnt erst innen an der Outline und laeuft weich an (prof^1.3). 16 bit, 0..1 = 0..0.074*SZ px.
        OLW = 0.018 * SZ
        outer = ink & (dg <= OLW); core = inside & ~outer
        dc = nd.distance_transform_edt(core); dpc = nd.distance_transform_edt(core & ~ink)
        Hc = 0.62 * RG * prof(dc, RG) ** 1.3 + 0.38 * RP * prof(dpc, RP)
        Hc = nd.gaussian_filter(Hc, 2.0); Hc[~core] = 0
        Hn = np.clip(Hc / (0.62 * RG + 0.38 * RP), 0, 1)
        Image.fromarray((Hn * 65535).astype(np.uint16)).save(os.path.join(D, f"depth_{num}.png"))
    return num
if __name__ == "__main__":
    fs = sorted(glob.glob(os.path.join(D, "nami_*.png")))
    with ProcessPoolExecutor(4) as ex: done = list(ex.map(one, fs))
    print("maps", len(done))
