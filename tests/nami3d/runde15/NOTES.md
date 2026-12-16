# Nami 3D – Runde 15 (15.12.2026)

Isoliert in `tests/nami3d/`. Sicherung in `rounds/r15/`: `nami_r15.blend`, Skripte, `c3/`, `prep_r15.json`, `run_r15.json`.
Der verworfene erste Durchlauf liegt als `rounds/r15_versuchE/` daneben.

## Gesamt R15

| Rechnung | R14 | R15 |
|---|---|---|
| Aktuelle Regel | 6,0 | **5,9** |
| Alte S5-Regel | 7,5 | **7,6** |

Die Gesamtnote ist der schwächste Einzelpunkt. Ehrlich gesagt: Gesamt sinkt um 0,1, weil S5 0,1 verliert. Dafür steigt die Front.

| Punkt | R14 | **R15** | Messwert R15 |
|---|---|---|---|
| S1 | 10,0 | 10,0 | |
| S2 | 8,7 | **9,2** | SSIM 0,877 (σ3 0,938) |
| S3 | 9,9 | 9,9 | |
| S4 | 8,3 | 8,2 | |
| S5 | 6,0 | 5,9 | IoU 0,918; SSIM σ3 0,728 |
| S6 | 10,0 | 10,0 | |
| S7 | 9,0 | 9,0 | Blumenfläche ×1,00 |
| S8 | 8 | 8 | |
| S9 | 8 | 8 | |
| S10 | 9,3 | 9,0 | |
| S11 | 8 | 8 | |

**Die drei schwächsten Punkte:** S5 Profil (5,9), dann S8, S9 und S11 (je 8).

## Änderung: Blume als 3D-Plättchen in Zeichnungsform
Vorher bestand die Blume aus fünf Kugel-Blättern ohne einzelne Blattkonturen. Jetzt:
- Die Blume ist ein eigenes, dünnes, leicht gewölbtes 3D-Objekt (Zusatzobjekt, keine Fell-Textur).
- Es hat genau den Umriss der gezeichneten Blume und trägt die Zeichnung mit allen Blatt-Linien.
- Fläche wie in der Zeichnung (`fp_scale` 0,95, S7 Fläche ×1,00).
- Die Blume dreht sich ab etwa 66° Blickwinkel weich zur Kamera, damit sie in Orbit und Profil nie zur Kante wird. In den 3/4-Ansichten der linken Seite neigt sie sich leicht an den Kopf (Kontakt).
- Vergleich: `blume_zeichnung_R14_R15.jpg` zeigt Zeichnung, R14 und R15 für Front und 3/4 links.

**Wirkung**
- Front-Gesicht (S2): 0,860 → 0,877, Note 8,7 → 9,2.
- S4 −0,1.
- S5 −0,1: In der Blumenseiten-Ansicht steht die Blume flächiger als die Zeichnung sie zeigt.
- S10 −0,3.

## Fehlversuche dieser Runde (nicht übernommen)
1. **Gezeichnete Außenkontur am Oberkopf aus der Projektion nehmen** (`strip_ct`): Messwerte unverändert, optisch kein Gewinn. Standard aus.
2. **Blumen-Zeichnung als Textur auf den alten Kugel-Blättern** (`flower_tex`): Blätter verzerrt, S7 6,7.
3. **Plättchen fest frontal** (Drehung 0): von der Blumenseite unsichtbar (Kante hinter dem Ohr).
4. **Plättchen −40° gedreht:** S7 5,5.
5. **Erster R15-Durchlauf (`r15_versuchE`):** S5 6,1, Gesamt 6,1. Die Blume drehte sich dort von der Kamera weg und lief im Orbit bei ca. 75° durch die Kante. Deshalb verworfen. Die Profil-Note war dort 0,2 besser.
6. **Blume früher zur Kamera drehen** (ab 38°): S5 5,7.
7. **Hinterkopf voller** (`head_back` 45 bzw. 75): S5 5,4 bzw. 4,6. **Hinterkopf flacher** (−10): S5 5,5. Der bisherige Wert 18 ist das Optimum.

## Was fehlt
- **S5 SSIM σ3 0,73 statt 0,85.** Laut SSIM-Karte verliert das Profil an der Hinterkopf-Kontur oben, an der Schnauzen-/Kinnlinie und an der Blume. In der Zeichnung sitzt die Blume auf der Stirn, bei uns am Ohr.
- **Blume in 3/4 links:** In der Zeichnung steht sie hochkant (Kante), bei uns flächig.
- **Pinke Randfransen am linken Blumenrand** in der Front (2–3 px).
- Ohr-Innenstriche als Streifen, Rute hinten 25 % seitlich, Auge bei 60–70° kurz gestaucht.
