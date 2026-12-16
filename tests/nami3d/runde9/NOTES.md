# Nami 3D – Runde 9 (15.12.2026)

Isoliert in `tests/nami3d/`. Sicherung in `rounds/r9/`: `nami_r9.blend`, Skripte, `c3/`, `tail_r9.txt`.

## Gesamt R9: **7,0 / 10** (R8: 6,5)

Die Gesamtnote ist der schwächste Einzelpunkt.

| Punkt | R8 | **R9** | Messwert R9 |
|---|---|---|---|
| S1 Front-Silhouette | 10,0 | 10,0 | IoU ohne Rutenfeld 0,988 (mit Rute 0,929) |
| S2 Gesicht frontal | 8,7 | 8,7 | SSIM 0,860 |
| S3 Farben | 9,9 | 9,9 | ΔE Fell 5,8, Creme 0,5, Teal 3,3, Pink 6,2 |
| S4 3/4, nur Kopf | 8,2 | **8,3** | Kopf-IoU 0,874, SSIM 0,844 |
| S5 Profil | 7,5 | 7,5 | Kopf-IoU 0,825 |
| S6 Rücken | 10,0 | 10,0 | IoU 0,964 |
| S7 Zusätze | 9,0 | 9,0 | Blume in allen Ansichten mit Kontakt |
| S8 Rute | 7 | 7 | Urteil |
| S9 Linien | 6,5 | **7,5** | Urteil |
| S10 Mimik und Sprechen | 9,3 | 9,3 | |
| S11 Kamerafahrt | 7,5 | 7,5 | Urteil |

**Die drei schwächsten Punkte:** S8 Rute (7), dann S5 Profil, S9 Linien und S11 Kamerafahrt (je 7,5).

## Änderungen und Gründe
1. **Beine ohne doppelte Linien.**
   - Die Beinkörper bekommen eine eigene Textur ohne die gezeichneten Beinlinien (`prep_c3.py`, `leg_clean`).
   - Die Kontur kommt nur noch aus der Tuschehülle des 3D-Beins.
2. **Runde Beinoberkante** wie in der Zeichnung (Halbkreis, `leg_round`) statt der geraden Schnittkante.
3. **Blume in den l-Ansichten:**
   - Die Folgetabelle ist nachgezogen.
   - Abstand der Blumenmitte zur Zeichnung: l50 0,7 % und l60 2,2 % der Kopfbreite (R8: 4,3 und 5,4).
   - In den r-Ansichten bleibt er ≤ 0,3 %.
4. **Blumenmitte gelb** (#ffd23f statt #fff09a).
   - Das Gelb ist kräftiger, liegt aber an der Gamut-Grenze. Das Gelb der Zeichnung ist mit dieser Emission/AgX-Kalibrierung nur bis etwa ΔE 17–19 erreichbar (gemessen).

## Fehlversuche (dokumentiert)
- **Profilform:** Ich habe drei Varianten der Kopfform getestet:

  | Variante | S5 |
  |---|---|
  | Hinterkopf flacher | 7,3 |
  | Stirn kräftiger | 7,6 |
  | Stirn kräftiger und längere Schnauze | 7,2 |

  - Der Gewinn ist kaum messbar. Die Profil-IoU wird von den Ohren dominiert: Ohne das obere Kopfdrittel liegen R3 bis R8 alle bei etwa 0,87.
- **Blume:**
  - Die Blütenblätter überlappen jetzt gestaffelt, damit jedes eine eigene Kontur bekommt wie in der Zeichnung.
  - Die Fläche wurde dabei aber ×1,20 und S7 fiel auf 7,5.
  - Eine blickabhängige Blumendrehung schob die l-Blume 5 % weg.
  - Beides ist nicht übernommen.

## Was fehlt
- **Rute:** von vorn kein runder Bausch, im Profil nicht hoch über dem Rücken.
- **Profil:** Das Auge ist verzerrt, weil die Frontzeichnung bei 90° projiziert wird.
- **Gesicht frontal:** SSIM 0,86, Ziel 0,90.
  - Die Abweichung sitzt in der Blumenregion: Die Bereinigung hinterlässt einen hellen Fleck, und die Blütenblätter sind nicht einzeln umrandet.
- **Blumenmitte:** sichtbar dunkler und grünlicher als in der Zeichnung (Gamut-Grenze).
