# Nami 3D – Runde 5 (15.12.2026)

Isoliert in `tests/nami3d/`. Sicherung in `rounds/r5/`: `nami_r5.blend`, Skripte, `c3/`, Rutenparameter `tail_r5.txt`/`tailgen.py`.

## Gesamt R5: **5,0 / 10** (R4: 4,0)

| Punkt | R4 | **R5** | Messwert R5 |
|---|---|---|---|
| S1 Front-Silhouette | 8,8 | **9,3** | IoU 0,941 → 0,949 |
| S2 Gesicht frontal | 8,9 | 8,9 | SSIM 0,866 |
| S3 Farben | 9,4 | 9,4 | ΔE Fell 7,0, Creme 1,4, Teal 4,6, Pink 7,1 |
| S4 3/4, nur Kopf | 4,0 | **7,4** | Kopf-IoU 0,810 → 0,861; Gesichts-SSIM 0,697 → 0,822 |
| S5 Profil | 6,9 | 7,0 | Kopf-IoU 0,809 |
| S6 Rücken | 9,8 | 9,2 | IoU 0,947 → 0,938 (Rute jetzt Rolle statt Bogen) |
| S7 Zusätze | 9,1 | 9,1 | Blume 2 px, Fläche ×1,01; Tuch-IoU 0,837; neuer Spalt-Test bestanden |
| S8 Rute | 4 | 5 | Urteil |
| S9 Linien | 5 | 5 | Urteil |
| S10 Mimik und Sprechen | 9,5 | 9,5 | SSIM min 0,865 |
| S11 Kamerafahrt | 7 | **5** | Urteil: Doppelaugen beim Drehen (neuer Fehler, siehe unten) |

**Die drei schwächsten Punkte:** S8 Rute, S9 Linien, S11 Kamerafahrt (je 5).

## Änderungen und Gründe

1. **3/4-Zeichnungen blickabhängig auf dem Kopf (S4).**
   - Problem: Die Frontzeichnung allein verschmiert bei 50–60° Kopfdrehung.
   - Lösung: Die fünf 3/4-Zeichnungen des Rigs werden bereinigt (Blume und Tuch weg, nur der Kopf). Jede wird entlang ihrer eigenen Blickrichtung auf den Kopf projiziert.
   - Eine Zeichnung ist nur sichtbar, wenn die Kamera, bezogen auf den Kopf, aus ihrer Richtung schaut.
   - Ergebnis: Gesichts-SSIM 0,70 → 0,82.
2. **Seitlicher Kopfversatz beim Drehen wie im 2D-Rig.**
   - Gemessen: Der Kopf rutscht beim Drehen um 12, 24 bzw. 36 px bei 40, 50 bzw. 60°.
   - Ergebnis: Kopf-IoU 0,81 → 0,86.
   - Gilt auch in der Mimik und den Kamerafahrten (`set_neck`).
3. **Rute als echte Rolle (Shiba).**
   - Kurzer, dicker Ansatz an der Kruppe, dann sofort eine 400°-Spirale mit abnehmendem Radius. Generator: `tailgen.py`.
   - Vier Lagen getestet. Front und Rücken ziehen in entgegengesetzte Richtungen: Die Frontzeichnung will die Rolle an der Hüfte, die Rückenzeichnung mittig.

     | Mitte der Rolle (x) | S1 | S6 |
     |---|---|---|
     | 590 | 9,9 | 8,5 |
     | 565 (gewählt) | 9,3 | 9,2 |
     | 555 | 9,0 | 9,7 |
     | 530 | 8,5 | 10,0 |
4. **Blume fest am Ohr.**
   - Die Tiefe kommt jetzt von der vordersten Kopf-/Ohrfläche unter der Blumenscheibe (`depth_disc`), nicht mehr von einem Einzelpixel.
   - Neuer Prüfpunkt in S7: Kontakt zwischen Blume und Fell in allen 8 Ansichten. Pro Ansicht wird der Anteil Fell im Ring um die Blume gemessen. Bestanden.
5. **Messung Halstuch.** Der Pfotenabdruck zählt jetzt zum Tuch (Löcher gefüllt).

## Gescheitert (nicht wiederholen)
- **Profilzeichnung blickabhängig auf den Kopf** (Hinweis vom Koordinator, Punkt 3).
  - Die Seitenzeichnung zeigt einen stehenden Hund mit längerer Schnauze und größerem Auge.
  - Auf unseren sitzenden Kopf projiziert, sitzt das Auge zu weit vorn und zu groß, und hinten am Kopf entstehen Reste.
  - Ich habe es abgeschaltet (`vp_side` = 0); der Code bleibt drin.
- **Lange Überblendung zwischen den 3/4-Zeichnungen:**
  - In R5 werden die Zeichnungen in einem schmalen Winkelfenster (4–14°) eingeblendet. In der Drehung entstehen dadurch Doppelaugen.
  - Deshalb fällt S11 von 7 auf 5.
  - In R6 schon gelöst (siehe unten).

## Was fehlt (ehrlich)
- **Drehung (S11):** Doppelaugen beim Übergang zwischen den 3/4-Zeichnungen.
  - Für R6 schon getestet: Die Zeichnungen wechseln in einem schmalen 5°-Fenster in der Mitte zwischen zwei Rig-Winkeln, wie ein Zeichnungswechsel im 2D-Anime.
  - Die Summe der Gewichte ist immer ≤ 1.
  - Ergebnis im Winkel-Test von −50° bis +50°: keine Doppelaugen mehr.
- **Innere Linien (S9):** Für R6 schon getestet. Die Vorderbeine werden eigene Körper mit eigener Tuschehülle, damit die Beinlinien in jeder Ansicht aus der Geometrie kommen.
- **Profil:**
  - Am Hals stand eine Creme-Säule wie ein "Knochen". Ursache war die dünne Kinn-Fellscheibe.
  - Der Tuchrand war von der Seite verschmiert.
  - Beides ist für R6 schon behoben: volles Kinn, Tuchkante einfarbig.
- **Blume:**
  - Sie bleibt in den l-Ansichten rund, also frontal zur Kamera.
  - In der Zeichnung sitzt sie dort hochkant am Kopfrand, weil sie zur Seite schaut.
  - Für R6: Blume zur Seite drehen (`flower_yaw` von +22° auf ca. −35°).
- **Rute (S8):** In der Rückenansicht liegt die Spirale nicht mittig. Die Creme-Innenseite ist zu dominant.

## Dateien
- `tafel_8_ansichten_R5.jpg`
- `fortschritt_R1_R2_R5.jpg`
- `mimik_R5.jpg`
- `nami_3d_R5_drehung_1080x1920.mp4`
- `vergleich_R2_R5.mp4`
- `mimik_sprechen_R5.mp4`
- `orbit_R5.mp4`, `push_R5.mp4`, `crane_R5.mp4`
- `score.json`
- `scripts/`
