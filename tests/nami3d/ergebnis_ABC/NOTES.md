# Nami-Vergleichstest A / B / C (isoliert), 15.12.2026

**Ort:** `Nami-Blender\tests\nami3d\`. Skripte liegen als Kopie in `scripts/`.
- Gelesen wird nur `to-pc/namitest/spr`.
- Das F22-Nami-Modell, die F22-Szenen und alle 2D-Assets sind nicht angefasst.

## Aufbau (für alle Varianten identisch)
- **Testset:** Holzboden, Teppich, Wandecke, Bett mit Decke, Nachttisch mit Lampenschirm. Nur prozedurale Materialien, keine Downloads.
- **Licht (ein Setup für alle):**
  - Mond-Key: Sonne, 2,4, blau, 64° hoch
  - warme Praktikal-Lampe: Punktlicht 60 W
  - blaue Füllung: Fläche 80
  - Rand von hinten: Spot 300, zielt auf Nami
  - AgX "Medium High Contrast", Belichtung 0,5
- **Kameras (identisch):**
  1. Orbit 360° auf Augenhöhe, 6 s (r 1,25 m, 35 mm)
  2. Push-in aufs Gesicht, 2 s (35 → 45 mm, leicht 3/4)
  3. Kran von 1,7 m herab, 3 s
  4. statische Halbnahe, 287 Bilder: Kopf-Yaw 0–14, Neigung ±10, Nicken ±1, 9 Ausdrücke, 2 s Sprechen frontal, 2 s Sprechen 3/4
- **Ausgabe:** Eevee 540×960, 24 Samples, 30 fps.
- **Maßstab:** Nami sitzend 0,55 m (840 px = 0,55 m).

## Variante A: 2D-Volumen-Karte, Sprite nach Kamerawinkel
- Karte mit 260×260 Unterteilungen, Displace aus der Tiefenkarte (0,06), Normal-Map 0,6, Diffuse + Emission 0,22.
- Die Karte dreht nur um die Hochachse zur Kamera.
- Die Zeichnung wechselt nach Winkel, mit 4 Bildern Überblendung:

  | Winkel zur Kamera | Zeichnung |
  |---|---|
  | < 15° | Front |
  | 15–35° | 3/4 0,3 |
  | 35–60° | 3/4 0,5 |
  | 60–115° | 3/4 0,7 |
  | ab 115° | Rücken |

- Es gibt keine sitzende Seitenansicht im Rig. Die Seite zeigt deshalb 3/4 0,7.
- **Stärken:**
  - Originaltreue fast 100 %; Silhouette und Zeichnung sind exakt Nami (IoU Front 0,999).
  - Mimik, Sprechen und Kopfbewegung kommen 1:1 aus dem Rig, alle 287 Bilder.
- **Schwächen (gesehen im Orbit):**
  1. Bei jedem Wechsel der Zeichnung entsteht für 4 Bilder ein sichtbares Doppelbild.
  2. 3/4 0,7 ist verzerrt (Gesicht gestaucht, Schnauze an der Kante). Das stimmt mit deinem Befund überein: ab Yaw 0,5 sichtbar, ab 0,7 bricht es.
  3. Von 90–115° gibt es keine echte Seite.
  4. Der Schatten ist der Schatten einer Karte, die zur Kamera dreht. Er ändert beim Orbit seine Form.
  5. Die Tiefe 0,06 liest sich nur an der Kante. Tiefe 0,10 ist noch nicht gerendert.
- **Zeit:** 0,20–0,31 s/Bild. Gemessen, während parallel die F22-Vorschau lief.

## Variante B: 2,5D, aufgeblasenes Volumen
- **Geometrie** (`prep_b.py`):
  - Ausgangspunkt ist die Front-Silhouette, im 3-px-Raster.
  - Die Dicke ist ein Halbkreis-Profil über dem Randabstand: Körper R 120 px ×0,75, Kopf (oberhalb des Halstuchs) mit eigenem, dickerem Profil ×0,85.
  - Beides liegt auf einem Netz: Der Kopf hängt immer am Körper, die Ohren werden durch ihre Schmalheit von selbst dünn.
  - Das Netz ist geschlossen (Vorder- und Rückseite mit Randstreifen): 66 030 Vertices.
- **Textur:**
  - Front-Zeichnung von vorn, Rück-Zeichnung von hinten (gespiegelte UV), überblendet nach der Normale.
  - Auf den Flanken liegt eine "Fülltextur": Kontur entfernt, Fellfarbe nach außen fortgesetzt. Ohne sie zieht sich die schwarze Kontur als Band über die Seite. Das war der erste Versuch, ich habe ihn verworfen.
  - Die Zeichnung wird nur genutzt, wo ihr Alpha existiert. Sonst entsteht ein schwarzes Loch an der Rute (zweiter Versuch, verworfen).
- **Stärken:**
  - Echtes Volumen mit echtem Schatten und Licht von der Seite.
  - Von vorn fast originalgetreu (IoU Front 0,973, Rücken 0,901).
  - Kein Doppelbild beim Orbit.
- **Schwächen:**
  1. Von der Seite wirkt es wie ein Kissen bzw. eine Plüschfigur: keine Schnauze, die Rute ist eine Scheibe, die Ohren stehen falsch.
  2. 3/4 ab ca. 30° wirkt das Gesicht wie aufgemalt, auf eine Kugel projiziert.
  3. Kopf-Yaw und Mimik tauschen nur die Textur; die Geometrie dreht nicht mit.
  4. Die invertierte Konturhülle ist kaum sichtbar (Eevee-Rückseiten).
- **Zeit:** 0,27–0,30 s/Bild.

## Variante C: stilisiertes 3D-Modell (`nami3d_c.py`, komplett per Skript, ca. 60 Teile)
- **Proportionen** aus `view_front` gemessen (px → m).
- **Toon-Shader:** 3 Töne (Schatten, Grund, Licht) zu 65 %, dazu 35 % echtes diffuses Licht, damit sie zur Szene passt. Farben exakt aus der Palette:
  - fur #f59a45, furSh #d9773a, cream #fff4e2, teal #1fb0a0, pink #ff6fa5, petal #ffd23f
  - Kontur als invertierte Hülle in #241726, 4,5 mm
- **Merkmale:**
  - große braune Augen mit Iris und EINEM Glanzpunkt
  - Maro-Brauen, Creme-Maske (Urajiro), Rouge
  - Blume am linken Ohr, Knick-Ohr rechts
  - Ringelrute mit Creme innen, türkises Halstuch mit weißem Pfotenabdruck
  - keine Haare
- **"Rig":** Hierarchie aus Gelenken. Hals-Gelenk (Yaw, Neigung, Nicken), Kiefer, Lider, Brauen, Ohren, Rute (wedelt im Orbit).
- **Ausdrücke** joy, sneaky, shock, sleep, think, wow, alert, guilty: als Teil-Transformationen, *nicht* als Shape Keys. Ehrlich: Das ist ein grobes Test-Rig, kein Produktions-Rig.
- **Stärken:**
  - Die einzige Variante, die von allen Seiten wirklich funktioniert. Seite und Rücken sind echte Ansichten.
  - Kopf und Rute bewegen sich in 3D, Licht, Schatten und Kontaktschatten sind korrekt, kein Doppelbild, keine Verzerrung.
  - Schnellste Variante: 0,19–0,24 s/Bild.
- **Schwächen (klar sichtbar):**
  1. **Nicht originaltreu:** Silhouette Front IoU 0,735 (A 0,999, B 0,973). Kopf zu rund und zu klein, Ohren zu kurz, Körper zu breit.
  2. Das Gesicht liest sich als "irgendein Shiba-Plüsch", nicht als Nami:
     - Die Augen sitzen zu tief, ihnen fehlen Wimpern und die Kontur der Augenform.
     - Die Creme-Maske ist zu groß und wirkt wie ein Bart.
     - Der Mund ist fast unsichtbar.
     - Die Brauen sind kaum zu sehen.
  3. Halstuch: Der Ring wirkt wie ein Schwimmreifen, das Dreieck vorn verschwindet unter der Brust.
  4. Mimik und Sprechen sind schwach lesbar. Der Kiefer öffnet nur ein kleines dunkles Oval.
  5. Die Kontur liegt nur außen. Innere Tuschelinien (Beine, Wangen) fehlen, deshalb wirkt sie weniger "gezeichnet" als A.

## Silhouetten-IoU (orthografisch, 900×900, gegen die Referenz-Sprites)

| | Front | Rücken | 3/4 (35°) | Seite* |
|---|---|---|---|---|
| A | 0,999 | 0,999 | 0,999** | 0,44 |
| B | 0,973 | 0,901 | 0,762 | 0,25 |
| C | 0,735 | 0,695 | 0,651 | 0,47 |

\* Die Seiten-Referenz ist `view_side_stand`, also stehend (Gehpose), weil das Rig keine sitzende Seitenansicht hat. Der Wert ist deshalb kein fairer Vergleich mit den sitzenden Varianten.

\** Bei A ist das per Konstruktion die Referenz-Zeichnung selbst, also kein Qualitätsmaß.


## Fazit Test 1 (nicht freigeben, nur Befund)

| Kriterium | A | B | C |
|---|---|---|---|
| Treue zum Design | sehr hoch | hoch (vorn) | mittel |
| Ansichten 0–45° | gut | gut | gut |
| Seite/Rücken | schwach (keine Seite, Doppelbild) | schwach (Kissen) | **gut** |
| Mimik/Sprechen | **sehr gut** | gut (nur Textur) | schwach |
| Licht/Schatten | mittel (Kartenschatten) | gut | **gut** |
| Kamerafahrten (Orbit/Kran) | schwach | mittel | **gut** |

- Keine Variante ist allein produktionsreif.
- **Meine Empfehlung für Runde 2:**
  - **C** weiter verfeinern, bis die Silhouette Front ≥ 0,90 deckt: Kopfform und Ohren aus der Silhouette modellieren, Augen und Mund als Decals bzw. Textur aus den Original-Zeichnungen auf den 3D-Kopf projizieren.
  - Parallel **A** als Produktionsweg für Einstellungen bis 45° behalten.
  - Hybrid prüfen: C-Körper mit A-Gesicht als projizierte Zeichnung.
- **Gelernt:**
  - Die Volumen-Inflation (B) löst das Seitenproblem nicht. Die Seite braucht echte Anatomie (Schnauze, Rute), und die kann eine Front-Silhouette nicht liefern.
  - Primitive (Kugeln, Kegel) treffen den Charakter nicht; die Silhouette muss als Vorlage dienen.
