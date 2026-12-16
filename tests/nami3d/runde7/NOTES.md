# Nami 3D – Runde 7 (15.12.2026)

Isoliert in `tests/nami3d/`. Sicherung in `rounds/r7/`: `nami_r7.blend`, Skripte, `c3/`, `tail_r7.txt`.

## Gesamt R7: **6,5 / 10** (R6: 6,5)

### Neue Regel S1 (ab R7)
Die Regel gilt seit der Koordinator-Notiz vom 15.12., 02:17.
- S1 misst die Front-Silhouette ohne das Rutenfeld (x 600–740, z 520–700).
- Grund: Front- und Rückenzeichnung widersprechen sich bei der Rute geometrisch. Ein Bausch rechts neben der Hüfte müsste von hinten links neben dem Körper auftauchen.
- Beide Werte stehen in `score.json`.
- Dafür ist S8 strenger. 10 gibt es nur, wenn drei Bedingungen erfüllt sind:
  - von vorn ein runder Bausch an der Hüfte
  - von hinten die Rolle mittig auf der Kruppe mit Creme-Unterseite
  - im Profil eine hohe, buschige Rolle

| Punkt | R6 | **R7** | Messwert R7 |
|---|---|---|---|
| S1 Front-Silhouette | 7,9 (alte Regel) | **10,0** | IoU ohne Rutenfeld 0,990; mit Rute 0,932 |
| S2 Gesicht frontal | 8,6 | 8,7 | SSIM 0,860 |
| S3 Farben | 9,4 | **9,9** | ΔE Fell 5,8, Creme 0,5, Teal 3,3, Pink 6,2 |
| S4 3/4, nur Kopf | 8,1 | 7,9 | Kopf-IoU 0,869, SSIM 0,838 |
| S5 Profil | 6,6 | **7,5** | Kopf-IoU 0,825 |
| S6 Rücken | 10,0 | 10,0 | IoU 0,966 |
| S7 Zusätze | 9,1 | 9,0 | Blume ×1,02, Kontakt in allen Ansichten; Tuch-IoU 0,854 |
| S8 Rute | 6,5 | 7 | Urteil nach den 3 Kriterien |
| S9 Linien | 6,5 | 6,5 | Urteil |
| S10 Mimik und Sprechen | 9,3 | 9,3 | |
| S11 Kamerafahrt | 7 | 7 | Urteil |

**Die drei schwächsten Punkte:** S9 Linien (6,5), S8 Rute (7), S11 Kamerafahrt (7). Knapp dahinter liegt S5 Profil (7,5).

## Änderungen und Gründe
1. **Stirn-Wölbung im Profil** (`brow` 45, Gauß über der Stirn): Profil-IoU 0,799 → 0,825.
   - Getestet: Mit 75 wird es schlechter (0,807).
   - Ohren nach vorn (`ear_c` −95) verschlechtern S4 und S5.
2. **Farb-Gain der Emission ×1,15:** Fell ΔE 7,0 → 5,8, Creme 1,4 → 0,5.
   - Gemessen ist das die Grenze von AgX MHC: Das Fell-Orange der Zeichnung ist nur bis ΔE 5,4 erreichbar, Pink bis 5,0.
   - Ein Gain von 1,3 ist zu viel (Fell ΔE 8,0).
3. **Rute leicht außermittig** (Mitte x 520): Von vorn ist ein Rand an der Hüfte zu sehen, die Rücken-IoU bleibt 0,966.

## Ehrlicher Hinweis zur Runde
- **Mischstand bei den Kamerafahrten:** Orbit, Push und Kran von R7 sind schon mit der ersten Fassung der Blumen-Korrektur (siehe R8) gerendert. Ich habe das Skript während des Laufs geändert.
- Die Ortho-Tafel und die Bewertung sind ohne diese Korrektur.
- Ab R8 teste ich nur noch an einer Kopie (`nami3d_c3_dev.py`). Die Runde läuft mit einem eingefrorenen Stand.

## Was fehlt
- **Blume in r40/r60** (Hinweis vom Koordinator):
  - Sie sitzt auf der Stirn statt am Ohransatz der Zeichnung, 9–22 % der Kopfbreite daneben.
  - Ursache: Die Blume dreht mit dem 3D-Kopf, das Ohr der gezeichneten 3/4-Ansicht steht aber anders.
  - Für R8: Die Blume folgt je Kopfwinkel dem Ohr der Zeichnung, mit einer gemessenen Versatz-Tabelle. Test: 3–6 %.
- **Profil:** Das Auge wirkt noch verzerrt. Getestet: die 0.7-Zeichnung bis 90° halten. Das Auge wird größer, aber es entstehen dunkle Schlieren, deshalb verworfen.
- **Rute:** Von vorn ist sie noch kein runder Bausch, im Profil flach.

## Dateien
- `tafel_8_ansichten_R7.jpg`
- `fortschritt_R1_R2_R7.jpg`
- `mimik_R7.jpg`
- `nami_3d_R7_drehung_1080x1920.mp4`
- `vergleich_R2_R7.mp4`
- `mimik_sprechen_R7.mp4`
- `orbit_R7.mp4`, `push_R7.mp4`, `crane_R7.mp4`
- `score.json`
- `scripts/`
