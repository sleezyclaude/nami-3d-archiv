# Nami 3D – Runde 13 (15.12.2026)

Isoliert in `tests/nami3d/`. Sicherung in `rounds/r13/`: `nami_r13.blend`, Skripte inklusive `score.py` mit der neuen S5-Regel, `c3/`, `prep_r13.json`.

## Gesamt R13

| Rechnung | R12 | R13 |
|---|---|---|
| Neue S5-Regel des Prüfers | 4,2 | **4,8** |
| Alte S5-Regel | 7,5 | **7,5** |

Die Gesamtnote ist der schwächste Einzelpunkt.

| Punkt | R12 | **R13** | Messwert R13 |
|---|---|---|---|
| S1 | 10,0 | 10,0 | IoU 0,984 |
| S2 | 8,7 | 8,7 | SSIM 0,860, Gegenprobe σ3 0,911 |
| S3 | 9,9 | 9,9 | |
| S4 | 8,3 | 8,3 | |
| S5 neu | 4,2 | **4,8** | Kopf-IoU ohne Ohren 0,917 (Ziel 0,90 erreicht); SSIM σ3 0,693 (roh 0,650, Ziel 0,85); Merkmals-Checks bestanden; Ohren-Urteil 8 |
| S5 alte Regel | 7,5 | 7,5 | IoU mit Ohren 0,826 |
| S6 | 10,0 | 10,0 | |
| S7 | 9,0 | 9,0 | |
| S8 | 8 | 8 | |
| S9 | 8 | 8 | |
| S10 | 9,3 | 9,3 | |
| S11 | 8 | 8 | |

Merkmals-Checks im Detail, Abweichung in Kopflänge:

| Merkmal | Abweichung |
|---|---|
| Augenmitte | 0,006 |
| Augengröße | 0,001 |
| Nasenspitze | 0,011 |

Ein Mund ist sichtbar.

**Die drei schwächsten Punkte:** S5 Profil (4,8 neu), dann S8, S9 und S11 (je 8).

## Kalibrierung der neuen Regel (Auftrag des Prüfers)
- Die frontale SSIM σ3 von R12 gegen `view_front` liegt bei 0,911. Sie ist also nicht unter 0,85.
- Die Schwelle bleibt deshalb wie vorgegeben bei 0,85, für S2 und S5.

## Änderungen und Gründe
1. **Profil-Auge versetzt:** 19 px weiter nach hinten und 12 px tiefer (`seye_dx` -39, `seye_dz` 12).
   - Vorher lag die Augenmitte 7–9 % der Kopflänge zu weit vorn und zu hoch, und der Merkmals-Check schlug fehl.
   - Jetzt beträgt die Abweichung 0,6 %.
2. **Profil-Gesicht aus der Seitenzeichnung** (`sface`).
   - Auge mit Wimpern, Wange, Creme-Maske und Schnauzenfläche kommen aus der Zeichnung. Sie sind an Auge und Nase des Modells ausgerichtet (Faktor 0,93).
   - Ausgespart bleiben:
     - der Umriss der Zeichnung, denn die Kontur kommt aus der 3D-Hülle
     - die gezeichnete Nase (sonst doppelt neben der 3D-Nase, im ersten Test so passiert)
   - Der Mund aus R12 liegt darüber.
   - Die unruhigen Wangen-Klumpen im Profil sind damit weg.

## Fehlversuch (dokumentiert)
- Das ganze Profil-Gesicht ohne Mund-Ebene und mit Nase ergab eine doppelte Nase und keinen Mund, bei unveränderter SSIM.

## Was fehlt zu S5 = 10
- **SSIM σ3 0,69 statt 0,85.** Die SSIM-Karte zeigt die Verluste an diesen Stellen:
  - Die **Hinterkopf-Kontur** liegt im Messfenster. Unser sitzender Kopf ist runder und größer als der der stehenden Zeichnung, daher fehlt dort die Linie.
  - Die **Blume** sitzt in der Zeichnung vor dem Ohr, bei uns hinter dem Ohr: Die Zeichnung zeigt ihre linke Seite, die Profilkamera ihre rechte.
  - **Ohr-Innenstriche** wirken seitlich als Streifen.
- Bei der Blume ist zu prüfen, ob für S5 die Profilseite mit der Blume gemessen werden sollte. Die Profilkamera schaut derzeit von der anderen Seite, und der Vergleich wird nur gespiegelt.
