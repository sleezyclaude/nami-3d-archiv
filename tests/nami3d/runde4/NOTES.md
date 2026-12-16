# Nami 3D – Runde 4 (15.12.2026)

Isoliert in `tests/nami3d/`. Sicherung: `rounds/r4/` mit `nami_r4.blend`, Skripten und `c3/` (Netze und Texturen).

## Gesamt R4: **4,0 / 10** (R3 nach neuer Regel: 0,0)

### Neue Bewertungsregel S4 (ab R4)
Diese Regel gilt seit der Koordinator-Notiz vom 15.12., 01:40.
- Gemessen wird nur der Kopf mit Blume oberhalb des Halstuchs (Bildzeile < 455).
- Messwerte: Kopf-IoU und Gesichts-SSIM gegen die Rig-Yaw-Zeichnung mit derselben Drehrichtung.
- 10 Punkte gibt es bei IoU ≥ 0,90 und SSIM ≥ 0,85.
- Körper und Rute werden in 3/4 nicht gegen die 2D-Zeichnung gemessen, weil das Rig dort nur den Kopf dreht. Sie gehen in S8 und S11 ein.
- R3 habe ich nach dieser Regel nachgerechnet: `score_R3_nach_neuer_Regel.json`.

| Punkt | R3 (neue Regel) | **R4** | Messwert R4 |
|---|---|---|---|
| S1 Front-Silhouette | 6,9 | **8,8** | IoU 0,913 → 0,941 |
| S2 Gesicht frontal | 7,0 | **8,9** | SSIM 0,811 → 0,866 |
| S3 Farben | 9,4 | 9,4 | ΔE Fell 7,0, Creme 1,4, Teal 4,6, Pink 7,1 |
| S4 3/4 (nur Kopf) | 0,0 | **4,0** | Kopf-IoU 0,724 → 0,810; Gesichts-SSIM 0,612 → 0,697 |
| S5 Profil | 4,9* | **6,9** | Kopf-IoU 0,748 → 0,807 |
| S6 Rücken | 7,5 | **9,8** | IoU 0,912 → 0,947 |
| S7 Zusätze | 6,2 | **9,1** | Blume 3 px versetzt, Fläche ×1,00; Tuch-IoU 0,837 |
| S8 Rute | 3 | 4 | Urteil, siehe unten |
| S9 Linien | 5 | 5 | Urteil |
| S10 Mimik + Sprechen | 7,7 | **9,5** | SSIM min 0,866 (12 Bilder) |
| S11 Kamerafahrt | 7 | 7 | Urteil |

\* In S5 war ein Messfehler, er ist behoben. Die Referenz schnitt beim stehenden Hund Rücken und Rute mit in den Kopfausschnitt. Jetzt zählt nur der Kopf (x ≥ 430, z < 560). R3 hat danach 0,748 statt 0,694.

**Die drei schwächsten Punkte:** S4 (4,0), S8 (4), S9 (5).

## Änderungen und Gründe
1. **Drehrichtung korrigiert** (Hinweis vom Koordinator).
   - In R3 zeigte die Schnauze in den r-Ansichten nach links.
   - Ich habe Kamerawinkel × Kopfdrehung abgesucht (`sweep`, 117 Silhouetten).
   - Ergebnis: Wie im 2D-Rig bleibt der Körper fast frontal (±15–20°), der Kopf dreht 40–60°. Vorzeichen: + heißt Schnauze nach Bild-rechts.
   - `VIEWS8` hat jetzt pro Ansicht einen Kamerawinkel und eine Kopf-Gier.
   - Die Blume sitzt in jeder Ansicht auf der richtigen Seite, in l40 außen links.
2. **Kontur trifft die Silhouette.**
   - Die Tuschehülle lag ~7 px außerhalb der Zeichnung.
   - Jetzt wird das Netz vor der Hülle um 0,9 × Hüllendicke nach innen versetzt (Displace).
   - Dadurch: Kopf nicht mehr zu breit, Augen wirken wieder so groß wie im Sprite. Messung: S2 und S10 deutlich höher.
3. **Ohren im Profil.**
   - Die Ohren saßen ~100 px zu weit hinten.
   - Neu: `ear_c` 18 → −60 und `ear_lean` 0,12 → 0,05, jetzt Standard in `prep_c3.py`.
4. **Rute neu.**
   - Verlauf: Ansatz an der Kruppe, steil hoch, über den Rücken zur linken Körperseite. Das ist Bild-rechts, wie in der Frontzeichnung, wo die Rute rechts neben der Hüfte zu sehen ist.
   - Die Spitze liegt auf der Flanke. Kein Roll mehr, kein Kern-Ball.
5. **Blume.** 45 px weiter vor dem Kopf, damit sie nicht mehr halb hinter dem Ohr steckt. Größe ×1,18; die Fläche ist jetzt genau ×1,00.
6. **Halstuch.**
   - Gemessen: Das Dreieck ist nicht zu klein. Bounding-Box Zeichnung 325–601 × 458–582, Render 319–598 × 457–592.
   - Die Tuch-Messung zählt jetzt den Pfotenabdruck mit (Löcher gefüllt).
   - Das Band ist bewusst nicht dicker. In der Zeichnung sieht man vorn kein Band, nur die Dreiecksoberkante.

## Gescheitert (nicht wiederholen)
- **Winkel-Suche nur über die Silhouette:** Sie wählte die falsche Drehrichtung. Die Rute liegt im 2D-Rig immer rechts, das dominiert die IoU. Lösung: das Gesicht (SSIM) mitbewerten und die Richtung im Bild prüfen.
- **Rute mit 40° Roll** (R3): wirkte wie ein Arm.

## Was fehlt (ehrlich)
- **3/4-Gesicht (S4):**
  - Problem: Die Frontzeichnung wird auf den gedrehten Kopf projiziert. Bei 50–60° rutschen Mund und Wange zusammen (SSIM 0,70).
  - Plan R5: die 3/4-Zeichnungen des Rigs als blickabhängige Projektion auf den Kopf legen. Jede Zeichnung wird nur eingeblendet, wenn die Kamera aus ihrer Richtung schaut.
- **Rute (S8):** Im Profil ist der Bogen zu dünn und zu hoch. Die Creme-Unterseite ist zu schmal.
- **Innere Linien (S9):** Beine und Brust verschmieren ab 40°.
- **Fell:** dunkler und satter als die Zeichnung (AgX-Grenze, ΔE 7).

## Dateien
- `tafel_8_ansichten_R4.jpg`
- `fortschritt_R1_R2_R4.jpg`
- `mimik_R4.jpg`
- `nami_3d_R4_drehung_1080x1920.mp4`
- `vergleich_R2_R4.mp4`
- `mimik_sprechen_R4.mp4`
- `orbit_R4.mp4`, `push_R4.mp4`, `crane_R4.mp4`
- `score.json`
- `score_R3_nach_neuer_Regel.json`
- `scripts/`
