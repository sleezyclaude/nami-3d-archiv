# Nami-Test Runde 2: Variante C2 (Hybrid), 15.12.2026

Projekt B, isoliert in `Nami-Blender\tests\nami3d\`. Keine Produktion, keine Downloads, Originale unberührt.
Bühne, Licht und Kameras sind dieselben wie in Runde 1 (`nami3d.build_stage`, `CLIPDEF`, `STATIC_CAM`).

## Vorgaben (Maurice, 15.12.)
- Rute wie bei einem Shiba Inu, kein Kreis.
- Gesicht so beibehalten oder 3D wie das Original.
- Blume und Halstuch sind Zusätze, keine Texturen.
  - Allgemeine Regel: Zusätze sind eigene Objekte.

## Was gebaut wurde
- **Form** (`prep_c2.py`, venv):
  - Die Front-Silhouette ist exakt `view_front`; die Rute ist ausgeschnitten.
  - Tiefe aus benannten Teilen, je Teil Mitte und Halbkreis-Dicke; Vereinigung als Vorderseite = min, Rückseite = max.
    - Kopf: Ellipsoid plus weicher Fellrand.
    - Schnauze: Buckel 118 px mit Stop, Profil nach `view_side_stand`.
    - Ohren: dreieckiges Profil.
    - Rumpf: Mitte wandert nach hinten.
    - Vorderbeine: aus den cremefarbenen Beinflächen der Zeichnung.
    - Keulen hinten, Hinterpfoten vorn.
  - Kopf und Körper sind getrennte Netze; der Kopf hängt am Hals-Gelenk.
  - In Blender: Voxel-Remesh 3 mm, dann Smooth.
  - Die Projektion läuft über Objekt-Koordinaten statt UV, deshalb darf das Netz neu vernetzt werden.
- **Oberfläche:**
  - Vorne die Original-Zeichnung bzw. der Ausdrucks- oder Sprech-Sprite (Kopf), hinten `view_back`.
  - Flanken: geglättete Füllfarbe ohne Tusche.
  - Kontur: invertierte Hülle, 5 mm.
- **Gesicht:**
  - Original-Mimik als Textur auf dem 3D-Kopf (71 Texturen gereinigt).
  - Kopf dreht, neigt und nickt in 3D.
  - `talk_q34` nutzt die frontale Sprech-Zeichnung plus 3D-Drehung.
- **Zusätze als eigene Objekte:**
  - Blume am linken Ohr: 5 Blätter #ff6fa5, Mitte #ffd23f, Glanzpunkt, Kontur. Lage und Größe aus der Zeichnung gemessen (`c2_info.json`). Hängt am Kopf.
  - Halstuch:
    - Band um den Hals.
    - Dreieck vorn als eigene Platte; die Form kommt aus der Zeichnung, der Pfotenabdruck ist ein Decal auf dem Tuch.
    - Knoten hinten mit zwei Schlaufen und zwei Enden.
  - Aufgemalte Blume und aufgemaltes Tuch sind aus allen Kopf- und Körpertexturen entfernt.
    - Ersatz ist das nächste Fellpixel, weich geglättet.
    - Kopien liegen in `c2/tex/`, die Originale sind unberührt.
- **Rute** (Shiba): dicker Fellschlauch.
  - Steigt vom Rutenansatz hoch und legt sich als geschlossene Rolle nach vorn über den Rücken; die Spitze liegt auf.
  - Innenseite (Unterseite der Rute) creme, Kern der Rolle gefüllt.
  - Um 40° zur rechten Seite gekippt, so wie sie in der Front-Zeichnung rechts hervorschaut.
  - Die aufgemalte Rute der Rückenzeichnung ist entfernt.
- **Farbe:** Sättigung 1,1 statt 1,2, Grundleuchten 0,55 statt 0,22. Näher an der Zeichnung, weniger satt im Raumlicht.

## Messung: Silhouette gegen die Zeichnung (IoU, Alpha > 127, Ortho 900×900)
| Ansicht | C Runde 1 | C2 Runde 2 |
|---|---|---|
| Front | 0,735 | **0,898** |
| 3/4 r 25 | – | 0,836 |
| 3/4 r 40 | 0,651 | **0,769** |
| 3/4 r 60 | – | 0,703 |
| 3/4 l 40 | – | 0,739 |
| 3/4 l 60 | – | 0,678 |
| Rücken | 0,695 | **0,927** |
| Seite* | 0,472 | 0,432 |

\* Die Seitenzeichnung zeigt Nami stehend, das Modell sitzt. Diese Zahl ist kein Qualitätsmaß.

Ehrlich: Die Front ist zum Teil konstruktionsbedingt hoch, weil die Form aus der Front-Zeichnung gebaut ist. Die 3D-Kontur, Blume und Tuch kosten etwa 0,07 (vor den Zusätzen lag die Front bei 0,968). Aussagekräftig sind die Werte für Rücken und 3/4.

Renderzeit (Eevee): 0,35 s pro Bild bei 540×960, 0,66 s pro Bild bei 1080×1920.

## Dateien
- `nami_3d_C2_drehung_1080x1920.mp4`: 8 s, 360°, Zimmer.
- `tafel_8_ansichten_C2.jpg`: Zeichnung oben, C2 darunter, mit IoU.
- `vergleich_CC2.mp4`: Runde 1 neben Runde 2 (Orbit, Push, Kran, Mimik und Sprechen).
- `ansichten_CC2.jpg`
- `iou_C2_8ansichten.json`, `iou_C_vs_C2.json`, `c2_info.json`
- `scripts/`
- `zwischenstand/`: erster Stand vor Maurices Feedback (Kreis-Rute, Blume und Tuch noch aufgemalt).

## Schwächen (offen)
1. **Creme wirkt grau** auf Beinen und Brust. Das liegt am Licht und an der Hülle, die Farbe an sich ist richtig. Gesicht und Mund wirken frontal etwas matt.
2. **Flanken:** Das ist immer noch Füllfarbe, keine Zeichnung. Von der Seite flächig orange, an den Wangen grau verwischt.
   - Nächster Schritt: Kopf-Seitenzeichnung (`view_side_stand`, Kopfteil) seitlich aufprojizieren.
3. **Vorderbeine:** Von 3/4 noch etwas kantig, mit dunklen Strichen der Bein-Zeichnung.
4. **Rute:** Sie ist eine Rolle, aber von der Seite noch eher Ring als hohe Sichel, und sie ist glatt statt buschig.
5. **Schnauze von 3/4:** Die frontale Gesichtszeichnung wird über die Schnauze gestreckt; der Mund wirkt dann etwas schief.
6. **Blume:** Wirkt etwas kleiner und blasser als in der Zeichnung.
7. Die Halsnaht ist unter dem Tuch versteckt. Bei großer Kopfdrehung (über 40°) ist sie noch nicht geprüft.

## Fehlversuche (dokumentiert)
- **Erster Tuchversuch:** Tiefe aus der Körper-Front, die außerhalb des Körpers unendlich ist. Ergebnis: Tuch 650 km tief. Ursache: Kopf und Körper waren nicht kombiniert. Behoben.
- **Eltern-Bindung ohne View-Layer-Update:** Der Kopf saß 23 cm zu hoch, die Rutenkugel war 2 m groß. Behoben mit `view_layer.update()` vor `matrix_world`.
- **Inpainting (cv2 TELEA)** für Blume und Tuch hat Tusche ins Fell gezogen; das Ergebnis war ein schwarzes Dreieck. Ersetzt durch das nächste Fellpixel, Türkis, Pink und Gelb als Quelle ausgeschlossen.
- **Kreis-Rute** (Spirale in einer Ebene, Runde 2a): Laut Maurice „kein Kreis". Ersetzt durch die Shiba-Rolle über den Rücken.
- **Erste Shiba-Rute** als offene hohe Sichel: Von der Seite wie ein Henkel mit Loch. Jetzt geschlossene Rolle mit gefülltem Kern, zur Seite gekippt.
- **Grid-Netz ohne Remesh:** Treppenstufen an den Flanken, als Streifen sichtbar. Behoben mit Voxel-Remesh und Projektion über Objekt-Koordinaten.
