# Nami 3D – Runde 6 (15.12.2026)

Isoliert in `tests/nami3d/`. Sicherung in `rounds/r6/`: `nami_r6.blend`, Skripte, `c3/`, `tail_r6.txt`.

## Gesamt R6: **6,5 / 10** (R5: 5,0)

| Punkt | R5 | **R6** | Messwert R6 |
|---|---|---|---|
| S1 Front-Silhouette | 9,3 | 7,9 | IoU 0,949 → 0,929 (Rute von vorn verdeckt, siehe 4.) |
| S2 Gesicht frontal | 8,9 | 8,6 | SSIM 0,866 → 0,859 |
| S3 Farben | 9,4 | 9,4 | ΔE Fell 7,0, Creme 1,4, Teal 4,6, Pink 7,1 |
| S4 3/4, nur Kopf | 7,4 | **8,1** | Kopf-IoU 0,871, Gesichts-SSIM 0,836 |
| S5 Profil | 7,0 | 6,6 | Kopf-IoU 0,799 (die neue 3D-Nase verschiebt die Box, siehe unten) |
| S6 Rücken | 9,2 | **10,0** | IoU 0,964 |
| S7 Zusätze | 9,1 | 9,1 | Blume Fläche ×1,01, Kontakt in allen Ansichten; Tuch-IoU 0,861 |
| S8 Rute | 5 | **6,5** | Urteil |
| S9 Linien | 5 | **6,5** | Urteil |
| S10 Mimik und Sprechen | 9,5 | 9,3 | SSIM min 0,859 |
| S11 Kamerafahrt | 5 | **7** | Urteil: keine Doppelaugen mehr |

**Die drei schwächsten Punkte:** S5 Profil (6,6), S8 Rute (6,5), S9 Linien (6,5).

## Änderungen und Gründe

1. **Keine Doppelaugen mehr (S11).**
   - Die 3/4-Zeichnungen werden nicht mehr lang überblendet. Sie wechseln in einem 5°-Fenster in der Mitte zwischen zwei Rig-Winkeln, wie ein Zeichnungswechsel im 2D-Anime.
   - Die Gewichte ergeben zusammen mit der Basis-Projektion immer 1.
   - Geprüft mit einem Winkel-Test von −70° bis +60° in 5°-Schritten.
2. **Vorderbeine als eigene Körper (S9).** Sie haben eine eigene Tuschehülle, damit die Beinlinien in jeder Ansicht aus der Geometrie kommen.
3. **Profil (Hinweis vom Koordinator: echte Geometrie).**
   - **Schnauze als Block mit Stop:** Super-Gauß mit Exponent 4 statt Kegel. Getestet: Variante A (110 px) S5 0,835, Variante B (140 px) 0,801. A gewählt.
   - **Volles Kinn:** Am Hals stand im Profil eine Creme-Säule wie ein "Knochen". Ursache war die dünne Fellscheibe unter der Kopf-Ellipse; das Kinn ist jetzt ein volles Stück.
   - **3D-Nasenspitze als Zusatzkörper:** Sie ist nur sichtbar, wenn der Kopfwinkel zur Kamera über 52° liegt.
     - Darunter trägt die Zeichnung die Nase; sonst gäbe es in 3/4 zwei Nasen.
     - Ehrlich: Optisch ist das klar besser (das Profil hat jetzt eine Nase), aber die bbox-normierte Profil-IoU sinkt um 0,035.
   - **Tuchplatte von der Seite einfarbig** statt der verschmierten Front-Textur.
4. **Rute mittig auf der Kruppe** (Koordinator-Regel: Die Rückenzeichnung gewinnt).
   - Kleine flache Rolle, Mitte bei x 452, z 680. Creme nur als schmale Sichel. Fell weniger klumpig (`bushy` 0,09 → 0,035).
   - Rücken-IoU 0,964. Von vorn ist die Rute jetzt verdeckt, deshalb fällt S1 auf 7,9.
5. **Blume zur Seite gedreht** (`flower_yaw` +22° → −40°, Größe ×1,28).
   - In den l-Ansichten steht sie jetzt hochkant am Kopfrand wie in der Zeichnung.
   - In r0.5 schaut sie frontal zur Kamera wie in der Zeichnung. Die Fläche frontal bleibt ×1,01.

## Gescheitert (nicht wiederholen)
- Ohren im Profil nach vorn (`ear_c` −95): S4 8,1 → 7,3, S5 schlechter.
- Schnauze 140 px: S5 schlechter (0,801).

## Schon für R7 getestet (rendert gerade)
- **Stirn-Wölbung (`brow` 45):** S5 7,5 (0,825). Mit 75 wird es schlechter.
- **Rute leicht außermittig** (Mitte x 520): Von vorn ist sie angeschnitten zu sehen (S1 8,1), die Rücken-IoU bleibt 0,966.
- **Farb-Gain der Emission ×1,15:**
  - Ergebnis: S3 9,4 → 9,9 (Fell ΔE 7,0 → 5,8, Creme 0,5, Teal 3,3, Pink 6,2).
  - Gemessen ist das die AgX-Grenze: Das Fell-Orange der Zeichnung ist unter AgX MHC nur bis ΔE 5,4 erreichbar, Pink bis 5,0.

## Dateien
- `tafel_8_ansichten_R6.jpg`
- `fortschritt_R1_R2_R6.jpg`
- `mimik_R6.jpg`
- `nami_3d_R6_drehung_1080x1920.mp4`
- `vergleich_R2_R6.mp4`
- `mimik_sprechen_R6.mp4`
- `orbit_R6.mp4`, `push_R6.mp4`, `crane_R6.mp4`
- `score.json`
- `scripts/`
