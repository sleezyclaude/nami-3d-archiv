# Nami 3D – Runde 10 (15.12.2026)

Isoliert in `tests/nami3d/`. Sicherung in `rounds/r10/`: `nami_r10.blend`, Skripte, `c3/`, `tail_r10.txt`.

## Gesamt R10: **7,5 / 10** (R9: 7,0)

Die Gesamtnote ist der schwächste Einzelpunkt.

| Punkt | R9 | **R10** | Messwert R10 |
|---|---|---|---|
| S1 Front-Silhouette | 10,0 | 10,0 | IoU ohne Rutenfeld 0,984 |
| S2 Gesicht frontal | 8,7 | 8,7 | SSIM 0,860 |
| S3 Farben | 9,9 | 9,9 | |
| S4 3/4, nur Kopf | 8,3 | 8,3 | Kopf-IoU 0,874, SSIM 0,844 |
| S5 Profil | 7,5 | 7,5 | Kopf-IoU 0,826 |
| S6 Rücken | 10,0 | 10,0 | IoU 0,955 (R9: 0,964) |
| S7 Zusätze | 9,0 | 9,0 | Blume 0,1–2,2 % der Kopfbreite neben der Zeichnung |
| S8 Rute | 7 | **8** | Urteil nach 3 Kriterien |
| S9 Linien | 7,5 | 7,5 | Urteil |
| S10 Mimik und Sprechen | 9,3 | 9,3 | |
| S11 Kamerafahrt | 7,5 | 7,5 | Urteil |

**Die drei schwächsten Punkte:** S5 Profil, S9 Linien und S11 Kamerafahrt (je 7,5).

## Änderung und Grund
**Rute:**
- Die Rolle ist größer (Radius 84 statt 74, Dicke bis 52) und liegt weiter zu ihrer linken Seite (Mitte x 530, z 590).
- Ich habe zwei Varianten im Test verglichen:

  | Variante | Front-IoU ohne Rute | Rücken |
  |---|---|---|
  | A | 0,984 | 0,955 |
  | B | 0,983 | 0,960 |

  Übernommen ist A: Nur bei A ragt von vorn ein runder Bausch an der Hüfte heraus.
- Die drei Kriterien vom Koordinator:
  - **Von vorn:** runder Bausch an der rechten Hüfte (Bildseite rechts), angeschnitten. Erfüllt, aber ohne die Creme-Spirale, die die Zeichnung dort zeigt.
  - **Von hinten:** Rolle mit Creme-Unterseite, aber etwa 25 % der Körperbreite seitlich statt 10–15 %. Knapp.
  - **Profil:** hohe, buschige Rolle über der Kruppe. Erfüllt.

## Was fehlt
- **Rute:** Front-Bausch und mittige Rückenlage gleichzeitig. Ein Kompromiss ist mit einer einzigen Geometrie nötig, denn die Zeichnung ist in sich nicht ganz konsistent.
- **Profil, Linien und Kamerafahrt (je 7,5):**
  - Das Profil-Auge ist verzerrt, und die 3D-Nase springt bei etwa 52° auf.
  - An der Beinoberkante in 3/4 sind Rest-Spritzer.
- **Gesicht frontal 8,7:** Die Blütenblätter sind nicht einzeln umrandet wie in der Zeichnung.
