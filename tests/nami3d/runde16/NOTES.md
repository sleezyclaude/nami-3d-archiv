# Nami 3D – Runde 16 (15.12.2026)

Isoliert in `tests/nami3d/`. Sicherung in `rounds/r16/`: `nami_r16.blend`, Skripte, `c3/` mit `depth/`, `prep_r16.json`, `run_r16.json`.

## Gesamt R16

| Rechnung | R15 | R16 |
|---|---|---|
| Aktuelle Regel | 5,9 | **6,1** |
| Alte S5-Regel | 7,6 | **7,6** |

Die Gesamtnote ist der schwächste Einzelpunkt. R16 hat damit den bisher besten Stand nach aktueller Regel.

| Punkt | R15 | **R16** | Messwert R16 |
|---|---|---|---|
| S1 | 10,0 | 10,0 | |
| S2 | 9,2 | 9,2 | SSIM 0,876 (σ3 0,937) |
| S3 | 9,9 | 9,9 | |
| S4 | 8,2 | 8,2 | |
| S5 | 5,9 | **6,1** | IoU 0,918; SSIM σ3 0,732 |
| S6 | 10,0 | 10,0 | |
| S7 | 9,0 | 9,0 | |
| S8 | 8 | 8 | |
| S9 | 8 | **8,5** | |
| S10 | 9,0 | 8,9 | SSIM min 0,846 bei den Sprech-Bildern |
| S11 | 8 | 8 | |

**Die drei schwächsten Punkte:** S5 Profil (6,1), dann S8 und S11 (je 8).

## Änderung: Rückenzeichnung nur noch auf der Rückfläche
**Problem.** Auf dem Oberkopf lagen in den Seiten- und Rückenschrägen dunkle Bogen-Streifen hinter den Ohren. Diese waren in allen Runden seit R3 sichtbar.

**Ursache, eingegrenzt mit vier Testrenderings:**
- Es waren nicht die Seitenzeichnung, nicht die 3/4-Zeichnungen und nicht ein Geometrie-Grat.
- Es waren die Ohransatz-Striche der **Rückenzeichnung**. Sie wurden entlang der Blickachse auch auf Flächen weit vor der eigentlichen Rückfläche projiziert.

**Lösung.**
- Neue Tiefenkarten von Kopf-Vorder- und Rückseite (`depth/head_depthF.png`, `head_depthB.png`).
- Die Rückenzeichnung wirkt nur noch, wo die Fläche höchstens 4–12 px vor der Rückfläche liegt. Woanders gilt die Fellfarbe.
- Für die Frontzeichnung bleibt das Fenster weit (15–40 px), sonst leidet die Front.

**Ergebnis.**
- Seiten und Hinterkopf sind sauber (`oberkopf_streifen_R15_R16.jpg`, oben R15, unten R16).
- S5 5,9 → 6,1, S9 8 → 8,5.
- Front, S1, S2 und S4 sind unverändert.
- Kleiner Nebeneffekt: Das Knick-Ohr hat in der Rückenansicht weniger Innenzeichnung.

## Fehlversuche dieser Runde (nicht übernommen)
1. **Ohr-Innenstriche aus der Seitenzeichnung entfernen** (`s_ear_ink`): keine sichtbare Änderung, nicht die Ursache.
2. **Stufe zwischen Ohr und Kopf weich verblenden** (`ear_blend`): Streifen blieben, S4 8,1, S7 8,9.
3. **Frontprojektion am Kopf enger** (`hg0` 0,15 bzw. 0,25): keine Änderung bzw. S2 8,9.
4. **Enges Tiefenfenster auch für die Frontzeichnung** (4–12 px): S2 5,4, weil das geglättete Netz bis zu 15 px von der Zeichnungstiefe abweicht.

## Was fehlt
- **S5 SSIM σ3:** 0,73 statt 0,85. Verluste an Hinterkopf-Kontur, Kinn/Schnauze und Blumenlage.
- **Rute (S8):** hinten 25 % seitlich.
- **Orbit (S11):** Blume bei 50–65° schmal; Auge bei 60–70° kurz gestaucht.
- **Sprech-Bilder (S10):** SSIM 0,85. Die Zeichnung wippt mit dem Kopf, die 3D-Blume nicht.
- **Kleinkram:** pinke Randfransen an der Blume, Spritzer an der Beinoberkante.
