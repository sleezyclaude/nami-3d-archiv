# Nami 3D – Runde 14 (15.12.2026)

Isoliert in `tests/nami3d/`. Sicherung in `rounds/r14/`: `nami_r14.blend`, Skripte inklusive `score.py`, `c3/`, `prep_r14.json`.

## Gesamt R14

| Rechnung | R13 | R14 |
|---|---|---|
| Aktuelle Regel | 4,8 | **6,0** |
| Alte S5-Regel | 7,5 | **7,5** |

Die Gesamtnote ist der schwächste Einzelpunkt.

| Punkt | R13 | **R14** | Messwert R14 |
|---|---|---|---|
| S1 | 10,0 | 10,0 | IoU 0,984 |
| S2 | 8,7 | 8,7 | SSIM 0,860 (σ3 0,911) |
| S3 | 9,9 | 9,9 | |
| S4 | 8,3 | 8,3 | |
| S5 | 4,8 | **6,0** | Blumenseite: Kopf-IoU ohne Ohren 0,917; SSIM σ3 0,731 (roh 0,674); Merkmals-Checks bestanden; Ohren-Urteil 8 |
| S6 | 10,0 | 10,0 | |
| S7 | 9,0 | 9,0 | |
| S8 | 8 | 8 | |
| S9 | 8 | 8 | |
| S10 | 9,3 | 9,3 | |
| S11 | 8 | 8 | |

**Die drei schwächsten Punkte:** S5 Profil (6,0), dann S8, S9 und S11 (je 8).

## Änderungen und Gründe
1. **Profil von der Blumenseite** (Freigabe des Prüfers).
   - Neue Ansicht `view_side_flower` (Kamera −90°), gemessen ohne Spiegeln, wie die Zeichnung.
   - Die andere Seite (`view_side_stand`) wird weiter gerendert und als Urteil bewertet.
   - Siehe `profil_beide_seiten_R14.jpg`: Zeichnung, Blumenseite, andere Seite.
   - Allein der Seitenwechsel brachte SSIM σ3 0,693 → 0,713.
2. **Größeres Profil-Gesicht aus der Zeichnung:** auch Stirnfleck und hintere Wange (`sf_up` 95, `sf_back` 160).
   - Die gezeichnete Blume ist ausgespart, weil die Blume ein eigenes 3D-Objekt ist.
   - Ergebnis: SSIM σ3 0,713 → 0,731.
3. **Stirnfleck nur auf der Blumenseite.**
   - Die andere Seite hat ihren Stirnfleck schon aus der Front-Projektion.
   - Ein erster Test zeigte ihn dort doppelt, mit falschem Vorzeichen der Seitenwahl. Korrigiert: Jetzt hat jede Seite genau einen.

## Was fehlt zu S5 = 10 (SSIM σ3 0,73 statt 0,85)
Aus der SSIM-Karte:
- **Hinterkopf-Kontur:** Der sitzende Kopf ist runder und größer als bei der stehenden Zeichnung. Die Front hat laut Prüfer Vorrang, deshalb ändere ich die Kopfform nicht.
- **Blume:** In der Zeichnung sitzt sie auf der Stirn vor dem Ohr, bei uns am Ohr. Die Lage ist durch Front und 3/4 festgelegt (S7: Abstand ≤ 3 %).
- **Ohr-Innenstriche:** Sie liegen als Streifen auf dem Oberkopf.
- **Untere Kopfkontur bzw. Kinnlinie.**
