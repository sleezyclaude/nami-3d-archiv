#!/usr/bin/env python3
"""Pruef-Video fuer die Visem-Spur: einfacher Cartoon-Mund (Shiba-Schnauze von vorn),
pro Bild aus Visem-Gewichten + Kiefer gemischt, mit aktuellem Wort und Visem-Namen.
Nur zur Kontrolle von Timing/Formen, nicht das Endergebnis."""
import json, sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont

# pro Visem: (Breite, Oeffnung, Rundung 0..1, Zaehne sichtbar, Unterlippe an Zahn, Zunge)
SHAPE = {
    "X":    (1.00, 0.00, 0.0, 0, 0, 0),
    "MBP":  (0.95, 0.00, 0.0, 0, 0, 0),
    "A":    (1.00, 1.00, 0.2, 1, 0, 1),
    "E":    (1.15, 0.55, 0.0, 1, 0, 1),
    "I":    (1.20, 0.30, 0.0, 1, 0, 0),
    "O":    (0.70, 0.75, 1.0, 0, 0, 1),
    "U":    (0.55, 0.40, 1.0, 0, 0, 0),
    "FV":   (1.00, 0.15, 0.0, 1, 1, 0),
    "STDN": (1.05, 0.22, 0.0, 1, 0, 0),
    "L":    (1.00, 0.40, 0.1, 1, 0, 1),
    "SCH":  (0.75, 0.30, 0.8, 1, 0, 0),
}


def mix(w, jaw):
    acc = [0.0]*6
    for v, x in w.items():
        for i in range(6):
            acc[i] += SHAPE[v][i]*x
    acc[1] = max(acc[1], 0) * (0.4 + 0.9*jaw)
    return acc


def main(vjson, wav, out):
    d = json.load(open(vjson))
    fps = d["fps"]; W = H = 540
    tmp = out + "_frames"; os.makedirs(tmp, exist_ok=True)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34)
        small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    except OSError:
        font = small = ImageFont.load_default()
    for fr in d["frames"]:
        im = Image.new("RGB", (W, H), (245, 154, 69))
        dr = ImageDraw.Draw(im)
        dr.ellipse((90, 170, 450, 500), fill=(255, 244, 226))  # Schnauze creme
        dr.ellipse((235, 205, 305, 255), fill=(40, 28, 30))   # Nase
        dr.line((270, 255, 270, 300), fill=(40, 28, 30), width=5)  # Philtrum
        wdt, op, rnd, teeth, fv, tongue = mix(fr["w"], fr["jaw"])
        cx, cy = 270, 305
        hw = 70*wdt*(1-0.35*rnd); oh = 95*op
        if oh < 4:
            # geschlossen: w-Lippe
            dr.arc((cx-hw, cy-30, cx, cy+12), 20, 160, fill=(40, 28, 30), width=6)
            dr.arc((cx, cy-30, cx+hw, cy+12), 20, 160, fill=(40, 28, 30), width=6)
        else:
            box = (cx-hw, cy, cx+hw, cy+oh+8)
            dr.rounded_rectangle(box, radius=int(min(hw, oh)*(0.35+0.6*rnd)), fill=(110, 30, 45), outline=(40, 28, 30), width=5)
            if tongue and oh > 25:
                dr.ellipse((cx-hw*0.6, cy+oh*0.45, cx+hw*0.6, cy+oh+6), fill=(240, 130, 150))
            if teeth:
                dr.rectangle((cx-hw*0.7, cy+3, cx+hw*0.7, cy+10), fill=(255, 255, 255))
                dr.polygon([(cx-hw*0.55, cy+3), (cx-hw*0.45, cy+18), (cx-hw*0.35, cy+3)], fill=(255, 255, 255))
                dr.polygon([(cx+hw*0.35, cy+3), (cx+hw*0.45, cy+18), (cx+hw*0.55, cy+3)], fill=(255, 255, 255))
            if fv:
                dr.rectangle((cx-hw*0.8, cy+oh-2, cx+hw*0.8, cy+oh+8), fill=(200, 110, 110))
        top = max(fr["w"], key=fr["w"].get)
        dr.text((20, 20), fr["word"] or "(Pause)", font=font, fill=(36, 23, 36))
        dr.text((20, 64), f"Visem {top}   Kiefer {fr['jaw']:.2f}", font=small, fill=(36, 23, 36))
        dr.text((20, 96), f"t = {fr['t']:.2f} s", font=small, fill=(36, 23, 36))
        im.save(f"{tmp}/{fr['f']:05d}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", f"{tmp}/%05d.png", "-i", wav,
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out], check=True)
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
