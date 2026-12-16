# Nami 3D, Runde 3 (15.12.2026)

Dauerauftrag von Maurice: so lange weitermachen, bis eine 10/10-Version in 3D gerendert ist, und jede Runde selbst streng bewerten.

Die Runde ist isoliert in `tests/nami3d/`. Originale, F22, Projekt A und das 2D-Rig sind unberührt.

**Sicherung:** `tests/nami3d/rounds/r3/` enthält:
- `nami_r3.blend`
- Skriptkopien
- `c3/` (Netze und Texturen dieser Runde)

## Gesamtnote R3: **2,4 / 10**
Die Gesamtnote ist der niedrigste Einzelwert (`score.json`).

| Punkt | R3 | Messwert | R2 zum Vergleich |
|---|---|---|---|
| S1 Front-Silhouette | 6,9 | IoU 0,913 | 0,898 |
| S2 Gesicht frontal | 7,0 | SSIM Gesicht 0,811 | (erst ab R3 gemessen) |
| S3 Farben | 9,4 | ΔE Fell 7,0 · Creme 1,4 · Teal 4,6 · Pink 7,1 | Creme ~17, grau |
| S4 3/4-Ansichten | **2,4** | IoU r25 0,846 · r40 0,766 · r60 0,703 · l40 0,738 · l60 0,684 | gleich |
| S5 Profil | 3,1 | Kopf-Profil IoU 0,694 | – |
| S6 Rücken | 7,5 | IoU 0,912 | 0,927 |
| S7 Zusätze | 6,2 | Blume 10 px versetzt, Fläche ×1,06; Tuch-IoU 0,825 | – |
| S8 Rute | 3 | Urteil: wirkt von hinten wie ein Arm, im Profil wie ein Henkel | – |
| S9 Linien | 5 | Urteil: Außenkontur gut, innere Linien verschmieren ab 40° | – |
| S10 Mimik + Sprechen | 7,7 | SSIM Gesicht min 0,810, Mittel 0,813 (12 Bilder) | – |
| S11 Kamerafahrt | 7 | Urteil: kein Springen oder Flackern; Gesicht schmiert bei 60–120° | – |

Die drei schwächsten Punkte: **S4, S8, S5**.

**Fortschritt zu Runde 1:**
- Front-IoU 0,735 → 0,913
- Rücken 0,695 → 0,912
- 3/4 0,651 → 0,766

## Was geändert wurde und warum
1. **Farbe (S3): AgX-Kalibrierung.**
   - Ursache des Grau: AgX MHC bildet Emission nicht 1:1 ab. Creme kam als #dbd5d0 (grau) heraus.
   - Neu, `calib_agx.py`: rendert ein Feld aus 17³ Emissionsfarben.
   - Neu, `lut_agx.py`: baut daraus eine Umkehr-Tabelle (Zeichnungsfarbe → nötige Emission; nächster erreichbarer Lab-Wert).
   - `prep_c3.py` kompensiert alle Texturen damit (16 bit, `c3/texc/`). Nami leuchtet jetzt rein emissiv in den Farben der Zeichnung.
   - Ergebnis: Creme ΔE 17 → 1,4, nie mehr grau.
   - Grenze: Gesättigtes Orange und Gelb liegen außerhalb dessen, was AgX darstellen kann. Fell bleibt bei ΔE ~7, die Blumenmitte ist zu blass.
2. **Schattierung:**
   - Eigener weicher Lambert-Faktor im Kameraraum: Licht vorn-oben-links in jeder Ansicht, wie in den Zeichnungen.
   - Warmer Schatten (0,92 / 0,86 / 0,82).
   - Dadurch sind Rücken und Profil nicht mehr dunkelbraun.
3. **Gesicht (S2/S10):**
   - Die Kopf-Seitenzeichnung wird nur noch dort eingeblendet, wo die Seite klar dominiert (|n.x| − |n.y| > 0,25). Vorher lag sie über den Wangen; das war der graue Wangen-Schmier.
   - Mund und Zunge lesen sich jetzt wie im Original.
   - Ausdrucks-Standbilder mit neutraler Kopfhaltung: 9 Ausdrücke und 3 Sprechbilder, alle SSIM ≥ 0,81.
4. **Blume (S7):**
   - Eigenes 3D-Objekt mit 5 Blättern und Tuschekontur.
   - Fehler gefunden: Die Skalierung saß am Objekt, die Kontur wurde dadurch fast null. Jetzt ist die Skalierung ins Netz eingerechnet.
   - Größe ×1,30, Blätter breiter.
5. **Halstuch (S7):**
   - Band dünner und hinten tiefer, kein Balken mehr seitlich.
   - Die Platte zeigt nur noch die Tuchfläche (Alpha).
   - Unter dem Tuch liegt dunkles Teal (#14857a) statt Fell. Die Tusche der Zeichnung bleibt erhalten.
   - Damit ist der graue Saum zwischen Kinn und Tuch weg.
6. **Vorderbeine:** runder Querschnitt (`leg_R`), dazu nach vorn ragende Pfoten (`fpaw_*`).

## Gescheitert (nicht wiederholen)
- **Diffuse + Emission mit warmem Faktor:** Weiß-Anteil und Sättigung ließen sich so nicht gleichzeitig treffen (ΔE Fell 15–27).
- **Umkehr-Tabelle per Newton-Verfahren:** Bei gesättigten Farben divergierte es (Pink → Weiß).
- **Ausrichtung der Sprechbilder per ECC:** unnötig, die Köpfe liegen schon deckungsgleich. Die niedrige SSIM kam von der Kopfneigung im Clip.
- **Rute mit Roll 40°:** Von hinten wirkt sie wie ein Arm (siehe S8).

## Schwächen, ehrlich
- Die Rute ist noch keine hohe Sichel auf dem Rücken.
- Profil- und 3/4-Ansichten passen nicht zu den Zeichnungen. Die Zeichnungen r0.5 und r0.7 sind deutlich frontaler als 40° und 60°. Die festen Winkel in der Tafel sind die Ursache.
- Kopf von der Seite: Die Schnauze ist zu kurz, die Projektion verschmiert dort.
- Das Fell ist dunkler und satter als in der Zeichnung (AgX-Grenze).

## Plan Runde 4
1. 3/4-Winkel per Silhouetten-Suche den Zeichnungen zuordnen (`sweep`: Kamerawinkel × Kopfdrehung). Die Tafel zeigt dann den passenden Winkel.
2. Rute: weniger Roll, dafür ~45° Gier. Damit wird sie im Profil zur Sichel und von hinten zur Spirale. Zwei Formvarianten sind getestet (t1/t2).
3. Profilkopf: Schnauze/Stop aus der Seitenzeichnung als Tiefe (S5).
4. Fell-Ton etwas heller.

## Dateien
- `tafel_8_ansichten_R3.jpg` (Zeichnung / R3 / R2)
- `fortschritt_R1_R2_R3.jpg`
- `mimik_R3.jpg`
- `nami_3d_R3_drehung_1080x1920.mp4`
- `vergleich_R2_R3.mp4`
- `mimik_sprechen_R3.mp4`
- `orbit_R3.mp4`, `push_R3.mp4`, `crane_R3.mp4`
- `score.json`
- `iou_8ansichten_R3.json`
- `c2_info.json`
- `scripts/`
