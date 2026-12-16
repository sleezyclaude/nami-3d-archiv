#!/usr/bin/env python3
"""Deutsche Visem-Analyse fuer Nami-Lip-Sync.

Eingabe: WAV (mono) + words.json (Wortzeiten aus ElevenLabs: [{"w","s","e"}]).
Schritte:
 1. Pro Wort deutsche Phoneme mit espeak-ng (IPA).
 2. Phoneme im Wortintervall nach typischer Lautdauer verteilen (Vokale lang, Plosive kurz).
 3. Mit dem Audio verfeinern: Lautstaerke-Huellkurve -> Kieferoeffnung (jaw 0..1),
    Stille -> Mund zu (Pausen), Wortgrenzen nur in echte Stille.
 4. Koartikulation: Viseme bekommen Ein-/Ausblendung (Attack/Release), sehr kurze
    Viseme (<40 ms) werden mit dem Nachbarn verschmolzen, ausser Lippenschluss M/B/P
    (der muss sichtbar sein, min. 50 ms).
Ausgabe: JSON mit fps-Frames: pro Bild Gewichte aller Viseme + jaw + Wort/Pause-Info.

Visem-Set (11): X Ruhe, MBP, A, E, I, O, U, FV, STDN, L, SCH
"""
import json, subprocess, sys, re
import numpy as np, soundfile as sf

VIS = ["X", "MBP", "A", "E", "I", "O", "U", "FV", "STDN", "L", "SCH"]

# IPA -> Visem (Deutsch). Reihenfolge: laengste Symbole zuerst.
IPA_MAP = [
    ("aɪ", "A"), ("aʊ", "A"), ("ɔʏ", "O"), ("ɔɪ", "O"), ("ts", "STDN"), ("pf", "FV"), ("tʃ", "SCH"),
    ("ɑː", "A"), ("aː", "A"), ("a", "A"), ("ɑ", "A"), ("ɐ", "A"),
    ("eː", "E"), ("e", "E"), ("ɛː", "E"), ("ɛ", "E"), ("ə", "E"),
    ("iː", "I"), ("i", "I"), ("ɪ", "I"), ("j", "I"),
    ("oː", "O"), ("o", "O"), ("ɔ", "O"), ("øː", "O"), ("ø", "O"), ("œ", "O"),
    ("uː", "U"), ("u", "U"), ("ʊ", "U"), ("yː", "U"), ("y", "U"), ("ʏ", "U"),
    ("m", "MBP"), ("b", "MBP"), ("p", "MBP"),
    ("f", "FV"), ("v", "FV"),
    ("ʃ", "SCH"), ("ʒ", "SCH"), ("ç", "SCH"),
    ("s", "STDN"), ("z", "STDN"), ("t", "STDN"), ("d", "STDN"), ("n", "STDN"), ("ŋ", "STDN"),
    ("k", "STDN"), ("ɡ", "STDN"), ("g", "STDN"), ("x", "STDN"), ("h", "A"), ("ʁ", "STDN"), ("ɾ", "STDN"), ("r", "STDN"),
    ("l", "L"),
]
# relative Dauer pro Visem-Klasse
DUR = {"A": 1.6, "E": 1.3, "I": 1.2, "O": 1.6, "U": 1.4, "MBP": 0.8, "FV": 0.9, "STDN": 0.7, "L": 0.8, "SCH": 1.0, "X": 1.0}
# Grund-Kieferoeffnung pro Visem (wird mit Lautstaerke moduliert)
JAW = {"X": 0.0, "MBP": 0.0, "A": 1.0, "E": 0.6, "I": 0.35, "O": 0.75, "U": 0.4, "FV": 0.15, "STDN": 0.25, "L": 0.4, "SCH": 0.3}


def ipa(word):
    w = re.sub(r"[^\wäöüÄÖÜß'-]", "", word)
    if not w:
        return ""
    out = subprocess.run(["espeak-ng", "-v", "de", "-q", "--ipa", w], capture_output=True, text=True).stdout
    return re.sub(r"[ˈˌ\s‿ː̯]", lambda m: "ː" if m.group(0) == "ː" else "", out.strip())


def ipa_to_vis(s):
    res, i = [], 0
    while i < len(s):
        for sym, v in IPA_MAP:
            if s.startswith(sym, i):
                res.append((sym, v)); i += len(sym); break
        else:
            i += 1
    return res


def envelope(wav, sr, hop):
    n = len(wav) // hop
    rms = np.array([np.sqrt(np.mean(wav[k*hop:(k+1)*hop]**2) + 1e-12) for k in range(n)])
    db = 20*np.log10(rms + 1e-9)
    return db


def main(wav_path, words_path, out_path, fps=24):
    wav, sr = sf.read(wav_path)
    if wav.ndim > 1:
        wav = wav.mean(1)
    words = json.load(open(words_path))["words"]
    dur = len(wav)/sr
    hop = int(sr/200)  # 5 ms
    db = envelope(wav, sr, hop)
    peak = np.percentile(db, 98)
    loud = np.clip((db - (peak-35)) / 35, 0, 1)  # 0..1
    silent = db < peak - 38

    # 1-2: Phoneme-Segmente
    # Wortgrenzen an echte Lautstaerke anpassen (ElevenLabs-Zeiten sind grob, ~40-80 ms Raster)
    def voiced(t):
        k = min(max(int(t*200), 0), len(db)-1); return not silent[k]
    for i, w in enumerate(words):
        nxt = words[i+1]["s"] if i+1 < len(words) else dur
        prv = words[i-1]["e"] if i > 0 else 0.0
        s, e = w["s"], w["e"]
        while s - 0.005 > prv and s > w["s"] - 0.08 and voiced(s - 0.005): s -= 0.005
        while e + 0.005 < nxt and e < w["e"] + 0.15 and voiced(e + 0.005): e += 0.005
        w["s"], w["e"] = round(s, 3), round(e, 3)

    segs = []
    for w in words:
        ph = ipa_to_vis(ipa(w["w"]))
        if not ph:
            continue
        s, e = w["s"], w["e"]
        # Wortende in echte Stille ziehen (max 120 ms vor Ende)
        # Konsonanten feste Dauer (~70 ms), Vokale teilen sich den Rest
        VOW = ("A", "E", "I", "O", "U")
        cons = [v not in VOW for _, v in ph]
        cdur = {"MBP": 0.08, "FV": 0.075, "SCH": 0.09}
        cd = np.array([cdur.get(v, 0.065) if c else 0.0 for (_, v), c in zip(ph, cons)])
        L = e - s
        if cd.sum() > 0.7*L or all(cons):
            cd = cd * (0.7*L/cd.sum()) if cd.sum() > 0 else cd
        rest = L - cd.sum()
        vw = np.array([DUR[v] if not c else 0.0 for (_, v), c in zip(ph, cons)])
        dd = cd + (vw/vw.sum()*rest if vw.sum() > 0 else 0)
        bounds = s + np.concatenate([[0], np.cumsum(dd)])
        for k, (sym, v) in enumerate(ph):
            segs.append({"s": float(bounds[k]), "e": float(bounds[k+1]), "v": v, "ph": sym, "word": w["w"]})

    # 4: sehr kurze Segmente verschmelzen (ausser MBP)
    merged = []
    for g in segs:
        if merged and g["e"] - g["s"] < 0.04 and g["v"] not in ("MBP",) and merged[-1]["word"] == g["word"]:
            merged[-1]["e"] = g["e"]; continue
        if g["v"] == "MBP" and g["e"] - g["s"] < 0.05:
            c = (g["s"] + g["e"]) / 2; g["s"], g["e"] = c - 0.025, c + 0.025
        merged.append(g)

    # 3+4: pro Bild Gewichte mit Attack/Release-Ueberblendung
    nfr = int(np.ceil(dur * fps))
    frames = []
    ATT, REL = 0.06, 0.08
    for f in range(nfr):
        t = f / fps
        wts = {v: 0.0 for v in VIS}
        for g in merged:
            if t < g["s"] - ATT or t > g["e"] + REL:
                continue
            if t < g["s"]:
                a = 1 - (g["s"] - t) / ATT
            elif t > g["e"]:
                a = 1 - (t - g["e"]) / REL
            else:
                a = 1.0
            a = a*a*(3-2*a)  # smoothstep
            wts[g["v"]] = max(wts[g["v"]], a)
        k = min(int(t*200), len(db)-1)
        win = slice(max(0, k-6), k+6)
        lo = float(loud[win].mean()); sil = bool(silent[win].mean() > 0.7)
        s = sum(wts.values())
        if s < 1e-3 or sil:
            wts = {v: 0.0 for v in VIS}; wts["X"] = 1.0
        else:
            wts = {v: x/s for v, x in wts.items()}
            if wts["MBP"] > 0.5:  # Lippenschluss hat Vorrang
                wts = {v: (1.0 if v == "MBP" else 0.0) for v in VIS}
        jaw = sum(JAW[v]*x for v, x in wts.items()) * (0.55 + 0.45*lo)
        cur = next((g["word"] for g in merged if g["s"] - 0.02 <= t <= g["e"]), None)
        frames.append({"f": f, "t": round(t, 3), "w": {v: round(x, 3) for v, x in wts.items() if x > 0.001},
                       "jaw": round(float(jaw), 3), "loud": round(lo, 3), "pause": cur is None, "word": cur})
    # zeitliche Glaettung (kein Springen zwischen Bildern), Lippenschluss bleibt erhalten
    for v in VIS + ["jaw"]:
        arr = np.array([(fr["jaw"] if v == "jaw" else fr["w"].get(v, 0.0)) for fr in frames])
        sm = arr.copy()
        for i in range(1, len(arr)):
            a = 0.65 if arr[i] > sm[i-1] else 0.5   # schnelles Oeffnen, etwas weicheres Schliessen
            sm[i] = sm[i-1] + a*(arr[i]-sm[i-1])
        if v == "MBP":
            sm = np.maximum(sm, arr)  # Verschluss nie wegglaetten
        for fr, x in zip(frames, sm):
            if v == "jaw": fr["jaw"] = round(float(x), 3)
            else: fr["w"][v] = round(float(x), 3)
    # jeder M/B/P-Laut bekommt mindestens ein Bild vollen Lippenschluss (Bild naechst zur Segmentmitte)
    for g in merged:
        if g["v"] == "MBP":
            k = min(int(round((g["s"]+g["e"])/2*fps)), len(frames)-1)
            frames[k]["w"]["MBP"] = 1.0
    for fr in frames:
        if fr["w"].get("MBP", 0) > 0.6:
            fr["jaw"] = 0.0
            fr["w"] = {k: (1.0 if k == "MBP" else 0.0) for k in VIS}
        tot = sum(fr["w"].values()) or 1
        fr["w"] = {k: round(x/tot, 3) for k, x in fr["w"].items() if x/tot > 0.01}

    json.dump({"fps": fps, "dur": dur, "visemes": VIS, "segments": merged, "frames": frames},
              open(out_path, "w"), ensure_ascii=False, indent=0)
    print(f"{len(merged)} Segmente, {nfr} Bilder -> {out_path}")


if __name__ == "__main__":
    main(*sys.argv[1:4], fps=int(sys.argv[4]) if len(sys.argv) > 4 else 24)
