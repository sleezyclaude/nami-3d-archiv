# Nami 3D – Gesamtübersicht aller Runden (Stand 15.12.2026, früh: Runden 1–20)

Alles isoliert in `Nami-Blender/tests/nami3d/`. Die Original-Zeichnungen, das 2D-Rig, F22 und Projekt A sind unberührt. Jede Runde liegt als eigene `.blend` mit Skriptkopie in `rounds/rN/`.

## Dateien in diesem Ordner
- **`uebersicht_alle_runden.jpg`**
  - Oben steht die Zeichnung, darunter Runde 1 bis zur letzten Runde.
  - Spalten: Front, 3/4 rechts, 3/4 links, Profil, Rücken.
- **`uebersicht_mimik_alle_runden.jpg`**: Gesichtsausdrücke je Runde.
- **`drehung_alle_runden_1080x1920.mp4`**: die Drehung jeder Runde hintereinander, jeweils mit Runden-Nummer.
- **`notentabelle.md`**: alle Runden ab R3, mit den heutigen (strengsten) Regeln neu bewertet, damit die Runden vergleichbar sind.
  - Die Noten in den einzelnen Runden-Ordnern wurden noch mit den Regeln ihrer Zeit vergeben.
  - Die Gesamtnote ist immer der schwächste Einzelpunkt. Nami ist erst fertig, wenn alle 11 Punkte 10 erreichen.

## Die 11 Prüfpunkte
| Punkt | Inhalt |
|---|---|
| S1 | Front-Silhouette |
| S2 | Gesicht frontal |
| S3 | Farben |
| S4 | 3/4-Ansichten (Kopf) |
| S5 | Profil |
| S6 | Rücken |
| S7 | Blume und Halstuch |
| S8 | Rute |
| S9 | Linien |
| S10 | Mimik und Sprechen |
| S11 | Kamerafahrt |

S1–S7 und S10 werden gegen die Zeichnung gemessen (IoU, SSIM, ΔE). S8, S9 und S11 sind begründete Urteile.

## Was jede Runde besser gemacht hat
- **Runde 1 (erster Render):**
  - Ein glattes 3D-Modell mit aufgemalten Augen: Es sieht nach Plüsch aus, nicht nach Nami.
  - Ein Ring als Rute, Blume und Halstuch nur als Textur, die Farben blass.
  - Gegen die Zeichnung fehlt fast alles.
- **Runde 2:**
  - Die Zeichnung wird auf den Körper projiziert, so dass Nami das Gesicht aus der Zeichnung trägt.
  - Die Bauchseite ist aber grau, das Tuch ein Ring, und die Seitenansichten sind verschmiert.
- **Runde 3:**
  - Die Farben sind kalibriert: Ich habe gemessen, wie Blender die Farben verändert, und das vorab ausgeglichen.
  - Blume und Halstuch sind jetzt eigene 3D-Objekte.
  - Die 3/4-Ansicht zeigt noch das Frontgesicht verzerrt (S4 = 0).
- **Runde 4:**
  - Die 3/4-Zeichnungen aus dem Rig werden blickabhängig auf den Kopf projiziert. Das Gesicht stimmt dadurch auch schräg.
  - Rücken-Silhouette 9,8, Halstuch-Form deutlich besser.
- **Runde 5:**
  - Weichere Übergänge zwischen den Blickwinkeln, die Rute ist eine Spirale wie beim Shiba.
  - Dabei entstanden Doppelaugen beim Drehen: ein Fehlversuch, in R6 behoben.
- **Runde 6:**
  - Harte, schmale Wechsel zwischen den Zeichnungen (keine Doppelaugen mehr).
  - Eigene Beinkörper, ein kräftigeres Kinn, eine Schnauzenform.
  - Rücken 10/10, die Rute rollt mittig mit cremefarbener Unterseite.
- **Runde 7:**
  - Eine 3D-Nase für die Seitenansicht.
  - Die Farben noch genauer (Fell ΔE 5,8, Creme 0,5).
  - Eine Stirnwölbung, das Halstuch mit sauberen Kanten.
- **Runde 8:**
  - Die Blume folgt in jeder Kopfdrehung dem Ohr der Zeichnung. Ihr Abstand fiel von bis zu 22 % auf 0,1–0,3 % der Kopfbreite.
  - Die Rute sitzt höher und leicht zu ihrer linken Seite.
- **Runde 9:**
  - Beine ohne doppelte Linien, mit runder Oberkante wie gezeichnet (Linien 6,5 → 7,5).
  - Blume auch in den l-Ansichten am Ohr (≤ 2,2 %), Blumenmitte gelb.
- **Runde 10:**
  - Größere, höhere Rute, die zu ihrer linken Seite fällt.
  - Von vorn ist jetzt ein runder Bausch an der Hüfte zu sehen, im Profil eine hohe, buschige Rolle (Rute 7 → 8).
  - Gesamt 7,5. Die schwächsten Punkte sind jetzt Profil, Linien und Kamerafahrt (je 7,5).
- **Runde 11:**
  - Das Profil-Auge ist jetzt ein gezeichnetes rundes Auge statt der verzerrten Front-Projektion, die Nase wächst beim Drehen weich ein.
  - Linien 8, Kamerafahrt 8. Gesamt 7,5: Nur noch der Profil-Umriss (Ohren, fehlender Mund) liegt bei 7,5.
- **Runde 12:**
  - Das Profil hat jetzt auch den offenen Mund mit Zunge aus der Zeichnung, und der helle Fleck neben der Blume ist weg.
  - Gesamt 7,5. Versetzte Ohren für den Profil-Umriss habe ich getestet und verworfen: Das Profil wurde besser, aber die 3/4-Ansicht schlechter.
- **Runde 13:**
  - Das Profil-Gesicht (Auge mit Wimpern, Creme-Maske, Schnauze) kommt jetzt aus der Seitenzeichnung, Mund darüber. Das Auge sitzt an der gemessenen Stelle.
  - Profil nach neuer Regel 4,8 (Kopf-IoU ohne Ohren 0,917, alle Merkmals-Checks bestanden). Gesamt 4,8 nach neuer, 7,5 nach alter Regel.
- **Runde 14:**
  - Profil von der Blumenseite (wie die Zeichnung), dazu ein größeres Profil-Gesicht mit Stirnfleck.
  - S5 6,0 (SSIM σ3 0,731, IoU 0,917, Merkmale bestanden). Gesamt 6,0 nach aktueller, 7,5 nach alter Regel.
- **Runde 15:**
  - Blume als eigenes 3D-Plättchen in Form der gezeichneten Blume, mit den gezeichneten Blatt-Linien. Sie dreht sich an den Seiten weich zur Kamera.
  - Front-Gesicht S2 8,7 → 9,2; S4 8,2; S5 5,9.
  - Gesamt 5,9 nach aktueller, 7,6 nach alter Regel.
  - Fehlversuche (Kontur-Entfernung, Hinterkopf-Tiefe, andere Blumendrehungen) stehen in den NOTES der Runde.
- **Runde 16:**
  - Die Bogen-Streifen auf dem Oberkopf (seit R3) sind weg.
  - Ursache: Die Rückenzeichnung wurde auch auf Flächen vor der Rückfläche projiziert. Jetzt wirkt sie dank Tiefenkarte nur noch dort, wo sie hingehört.
  - S5 6,1, S9 8,5. Gesamt 6,1 nach aktueller (bisher bester Stand), 7,6 nach alter Regel.
- **Runde 17:**
  - Rute von hinten fast mittig (ca. 10 % statt 25 % seitlich), S8 8,5.
  - Längere Schnauze und größere Profil-Gesichtsfläche getestet und verworfen.
  - S5 ist mit der aktuellen Kopfform ausgereizt (SSIM σ3 0,73). Gesamt 6,1, nach alter Regel 7,6.
- **Runde 18:**
  - Das Auge ist im Orbit bei 50–63° nicht mehr gestaucht, die 3/4-Zeichnung trägt jetzt bis etwa 66°. S11 8,5.
  - Ein kurzes Doppelauge bei 64–70° bleibt; die Ursache ist eingegrenzt. Gesamt 6,1.
- **Runde 19:**
  - Kein Doppelauge mehr bei 64–70°. Dort ist das Auge allerdings ca. 6° lang weich und blass.
  - S5 6,2. Gesamt 6,2 nach aktueller (bester Stand), 7,6 nach alter Regel.
- **Runde 20:**
  - Das Auge ist im ganzen Profil-Übergang (50–75°) gezeichnet, mit Kontur, ohne Doppelauge. Es bleiben kleine graue Doppel-Glanzpunkte.
  - S11 8,7. Gesamt 6,2 (alt 7,6).

## Was noch fehlt bis 10/10
1. **Rute (8):**
   - Von vorn zeigt die Zeichnung einen großen runden Bausch mit Creme-Spirale neben der Hüfte. Hinten soll sie mittig liegen. Beides gleichzeitig geht nur als Kompromiss.
   - Seit R10 ist der Bausch von vorn angeschnitten sichtbar, hinten liegt er dafür etwas seitlich.
2. **Profil (7,5):**
   - Seit R11 ist das Profil-Auge ein gezeichnetes rundes Auge.
   - Der Umriss weicht noch an den Ohren und am fehlenden offenen Mund ab. Die Kopfform-Varianten in R9 brachten kaum etwas.
3. **Linien (8):** Kleine Spritzer an der Beinoberkante in 3/4, Strichreste am Hinterkopf in den Rücken-Schrägen.
4. **Kamerafahrt (8):** Bei etwa 60–70° ist das Auge im Übergang kurz gestaucht.
5. **Gesicht frontal (8,7):**
   - SSIM 0,86, Ziel 0,90.
   - Die Abweichung sitzt fast nur in der Blumenregion: Die Blütenblätter sind nicht einzeln umrandet wie in der Zeichnung.
6. **Farben (9,9):** Das Gelb der Blumenmitte ist mit dieser Render-Kalibrierung nicht ganz erreichbar (gemessen).

## Ehrliche Einschätzung
- Front und Rücken sind praktisch auf dem Stand der Zeichnung (je 10).
- Die schrägen Ansichten sind gut (8,3).
- Die Schwachstellen sind der Übergang ins Profil und die Rute. Dort kann die 2D-Zeichnung nur begrenzt in 3D übertragen werden. Für 10/10 braucht es dort echte modellierte Geometrie und vermutlich eine eigene Profil-Kopfzeichnung im sitzenden Stil aus dem Rig.

## Wo die Grenze liegt (Stand R12)
- Der schwächste Punkt ist seit R10 der **Profil-Umriss (7,5)**.
- Er wird gegen eine **stehende** Seitenzeichnung gemessen, deren Ohren in 2D gestaffelt gezeichnet sind und deren Schnauze länger ist.
- Ein 3D-Kopf, der Front, 3/4 und Rücken trifft, kommt dort nach allen Tests nicht über eine IoU von etwa 0,85 hinaus.
- Für 10/10 bräuchte es eine Profilzeichnung von Nami **sitzend im selben Stil** aus dem Rig als Maßstab. Ohne die Ohren gemessen läge das Profil heute schon bei etwa 0,87.

## Neue S5-Regel (Prüfer-Entscheidung, gilt rückwirkend für alle Runden)
- **Messung:** Kopf ohne Ohren. Render und Seitenzeichnung werden an Auge und Nasenspitze ausgerichtet. Gemessen wird ein Fenster von der Stirn bis zum Kinn, ohne Hals. Darin zählen die Kopf-IoU und die SSIM des Gesichts.
- **10 Punkte** gibt es nur bei IoU ≥ 0,90 und SSIM ≥ 0,85. Die Ohren werden als Urteil mitbewertet.
- **Ergebnis** (`notentabelle.md`, die alte Zahl steht daneben):
  - Die **IoU ohne Ohren** liegt ab R7 bei 0,87–0,89, also fast am Ziel.
  - Die **Gesichts-SSIM** liegt in allen Runden bei 0,59–0,64. Damit landet S5 bei 2–3 Punkten und ist der neue Gesamt-Engpass.
- **Warum die SSIM so niedrig bleibt** (gemessen, SSIM-Karte):
  - Die Seitenzeichnung zeigt einen **stehenden** Hund mit längerer Schnauze, größerem Auge und anderem Hinterkopf.
  - SSIM bestraft jede um wenige Pixel versetzte Tuschelinie.
  - Ein Test mit dem ganzen gezeichneten Profil-Gesicht als Abziehbild (Auge, Wange, Schnauze, an Auge und Nase ausgerichtet) blieb bei 0,638. Er ist nicht übernommen, weil der Mund dabei verschwand.

## Nachtrag zur S5-Regel (Prüfer, fairer für 3D gegen 2D)
- **SSIM:** wird jetzt auf weichgezeichneten Bildern gemessen (Gauß σ = 3 px).
- **Merkmals-Checks:** Augenmitte, Augengröße und Nasenspitze dürfen höchstens 5 % der Kopflänge abweichen, und ein Mund muss sichtbar sein.
- **Kalibrierung:**
  - Frontal erreicht R12 mit σ3 eine SSIM von 0,911.
  - Die Schwelle bleibt damit bei 0,85.
- **Notentabelle:** Sie zeigt für jede Runde alle drei Zahlen: alte Regel, SSIM roh und SSIM σ3.
- **Stand R13:**

  | Messgröße | Wert | Ziel |
  |---|---|---|
  | Kopf-IoU ohne Ohren | 0,917 | erreicht |
  | Merkmals-Checks | bestanden | erreicht |
  | SSIM σ3 | 0,693 | 0,85 |

- **Was die SSIM noch drückt:**
  - die Hinterkopf-Kontur, weil der sitzende Kopf runder ist
  - die Blume, die in der Zeichnung auf der anderen Kopfseite sichtbar ist
  - Ohr-Innenstriche

## Profilseite (ab R14)
- S5 wird mit Zustimmung des Prüfers ab R14 von der Blumenseite gemessen, ohne Spiegeln, wie die Zeichnung.
- R3–R13 haben diese Ansicht nicht. Ihre S5-Werte in der Tabelle stammen von der anderen Seite, gespiegelt verglichen.
- Die andere Seite wird ab R14 weiter gerendert und als Urteil bewertet.
- In `uebersicht_alle_runden.jpg` zeigt die Spalte „Profil“ ab R14 die Blumenseite.
