# Nami 3D – Runde 8 (15.12.2026)

Isoliert in `tests/nami3d/`. Sicherung in `rounds/r8/`: `nami_r8.blend`, Skripte, `c3/`, `tail_r8.txt`.

## Gesamt R8: **6,5 / 10** (R7: 6,5)

| Punkt | R7 | **R8** | Messwert R8 |
|---|---|---|---|
| S1 Front-Silhouette | 10,0 | 10,0 | IoU ohne Rutenfeld 0,988 (mit Rute 0,929) |
| S2 Gesicht frontal | 8,7 | 8,7 | SSIM 0,860 |
| S3 Farben | 9,9 | 9,9 | ΔE Fell 5,8, Creme 0,5, Teal 3,3, Pink 6,2 |
| S4 3/4, nur Kopf | 7,9 | **8,2** | Kopf-IoU 0,872, SSIM 0,843 |
| S5 Profil | 7,5 | 7,5 | Kopf-IoU 0,825 |
| S6 Rücken | 10,0 | 10,0 | IoU 0,964 |
| S7 Zusätze | 9,0 | 9,0 | Blume Kontakt in allen Ansichten; Tuch-IoU 0,854 |
| S8 Rute | 7 | 7 | Urteil nach 3 Kriterien |
| S9 Linien | 6,5 | 6,5 | Urteil |
| S10 Mimik und Sprechen | 9,3 | 9,3 | |
| S11 Kamerafahrt | 7 | **7,5** | Urteil |

**Die drei schwächsten Punkte:** S9 Linien (6,5), S8 Rute (7), S5 Profil (7,5) zusammen mit S11 (7,5).

## Änderungen und Gründe
1. **Blume folgt dem Ohr der Zeichnung** (Hinweis vom Koordinator).
   - Pro Kopfwinkel gibt es einen gemessenen Versatz (Tabelle `flower_tab`). Die Blume wird nach der Kopfdrehung in Weltkoordinaten verschoben.
   - Abstand Blumenmitte zur Zeichnung in % der Kopfbreite (`flower_check.py`):

     | Ansicht | R7 | R8 |
     |---|---|---|
     | r40 (r0.3) | 8,8 | 0,3 |
     | r50 (r0.5) | 17,4 | 0,1 |
     | r60 (r0.7) | 22,1 | 0,3 |
     | l50 (l0.5) | 8,5 | 4,3 |
     | l60 (l0.7) | 10,2 | 5,4 |

   - Die l-Werte sind in der R9-Tabelle nachgezogen.
2. **Rute höher und leicht zu ihrer linken Seite** (Kompromiss vom Koordinator): Mitte x 495, z 610.
   - Von vorn ist ein Rand zu sehen, im Profil sitzt die Rolle höher.
   - Rücken-IoU bleibt 0,964.
3. **Saubere Runde:** Ab R8 teste ich an `nami3d_c3_dev.py`. Die Runde rendert mit dem eingefrorenen Stand.

## Was fehlt
- **Linien (S9):**
  - Die Beine haben vorn doppelte Linien (Hülle plus gezeichnete Linie) und eine gerade Schnittkante oben.
  - Für R9 schon getestet: Die Bein-Textur hat keine gezeichneten Beinlinien mehr, und die Beinoberkante ist rund wie in der Zeichnung.
- **Blumenmitte:** Sie wirkt blass-grünlich (Render RGB 227/217/144, Zeichnung 255/210/63). In R9 ist sie gesättigt gelb (#ffd23f).
- **Rute:**
  - Von vorn ist sie noch kein runder Bausch.
  - Von hinten liegt sie etwas höher als in der Zeichnung.
- **Profil:** Das Auge ist verzerrt (Frontprojektion bei 90°).

## Dateien
- `tafel_8_ansichten_R8.jpg`
- `fortschritt_R1_R2_R8.jpg`
- `mimik_R8.jpg`
- `nami_3d_R8_drehung_1080x1920.mp4`
- `vergleich_R2_R8.mp4`
- `mimik_sprechen_R8.mp4`
- `orbit_R8.mp4`, `push_R8.mp4`, `crane_R8.mp4`
- `score.json`
- `scripts/`
