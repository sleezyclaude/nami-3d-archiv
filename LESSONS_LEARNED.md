# LESSONS LEARNED – Projekt B (Blender 3D)
Drei Klassen: **A = bewährte Produktionsregel** (mehrfach bestätigt) · **B = experimentelle Erkenntnis** (1 Test) · **C = Vermutung** (nicht geprüft).
Widerlegte Ansätze stehen unter "Gescheitert" und werden ohne neuen Grund nicht wiederholt.

---
## A. Bewährte Produktionsregeln

### A1 Eine Bewegungsidee pro Beat
- **Vorher:** K1 R3 Anfang: Push, seitlicher Track, Kran in 4 s. Maurice: "0:02 nicht gut".
- **Warum schlecht:** Jeder Wechsel zwingt das Auge zur Neuorientierung. Der seitliche Track an einer frontalen Karte lässt die Karte perspektivisch drehen und verrät das Papier.
- **Lösung:** eine Spline, Start in Bewegung, Ease nur am Ende, Übergabe in den nächsten Beat.
- **Warum besser:** 0 Richtungswechsel, Ruck 0,40 → 0,15 (R4) bzw. 1,2 bei viel größerem Maßstabswechsel (R5), Maurice nahm R5 an.
- **Alternativen:** R4 (eine ruhige Rückfahrt, wenig Maßstab) war zu ereignisarm (Tempo 0,032 < Rick). 45-mm-Zoom = Vertigo-Pumpen.
- **Wiederverwendbar:** jeder Folgenanfang, jede Enthüllung.
- **Grenzen:** Das Fluss-Werkzeug zerlegt schräge Fahrten in mehrere "Ideen" → analytisch prüfen.

### A2 Volumen-Karte statt flacher Karte oder Ebenen
- **Vorher:** flache Karte wirkt wie Sticker; 2,5D-Ebenen trennen in Seitenansicht die Beine.
- **Lösung:** eine Karte, unterteilt, Displace aus Tiefenkarte v2 (Kontur flach), Normal-Map, kein Motion Blur.
- **Getestet und schlechter:** C (Yaw folgt Kamera): überdreht, Blume abgeschnitten. Tiefenkarte v1: Konturband gedehnt.
- **Grenzen:** wirkt ab Neigung > 15° von oben und bei Rückenansicht wieder flach (V2 bei 26,8–29,5 s). Keine echte 3/4-Ansicht.

### A3 Übergänge in einer Bewegung
- Fenster-Durchflug (von Maurice gelobt), Match-Cut Wolf→Nami, Kran aus Endbild in den nächsten Abschnitt (402→403 Pixeldifferenz 2,0 = nahtlos).
- Reißschwenk nur ≤ 0,7 s und mit Ziel früh im Bild; 1,3 s mit dunkler Wand = tote Bilder.

### A4 Untertitel-Platz messen, nie projizieren
- **Vorher:** Bbox aus projizierten Kartenecken → bis zu ~100 px versetzt, Untertitel auf Namis Gesicht.
- **Lösung:** Cryptomatte-Masken-Pass (540x960), Box aus Alpha > 127 (von 255), PNG vorher spiegeln, Stichprobe mit eingezeichneter Box auf 5–10 Bildern.
- **Wiederverwendbar:** jede Folge. Format für captions_bbox.py: Pixel-Dict.

### A5 Erst Vorschau, dann ein Cycles-Final
- V2 wurde in Cycles gerendert (5,5 h), bevor Helligkeit und Struktur geprüft waren → strenge Bewertung 5/10, Struktur muss neu.
- **Regel:** Probe-Runden nur Eevee oder Einzelbilder; Cycles erst nach Maurices Abnahme der Vorschau; Look-Werte (V, dunkelste 5 %, Sättigung) vor dem Final messen.

### A6 Nami redet sichtbar und groß genug
- Lippensync in jedem sichtbaren Bild; im Profil eigener Mund (V1.4). Beim Reden Box ≥ ~0,25, sonst unlesbar (V2: 2–8 % bei 10–15 s).

### A7 Lange Renders genau einmal starten
- **Anlass V2:** Ein zweiter Ablauf "zur Sicherheit" encodierte zuerst eine unvollständige Fassung (759 statt 1111 Bilder).
- **Regel:** Langen Render genau einmal losgelöst starten; vor einem Neustart Prozessliste und Log prüfen; am Ende ffprobe-Bildzahl und Kontaktbogen, dann sofort pushen.

### A8 Licht in der Szene statt Nachgrade (V03)
- Gleiche Zielwerte (V 42–48) ohne Pumpen, ohne Farbverschiebung, Nami unberührt. Belichtung allein reicht nicht: Füll- und Umgebungslicht mit anheben. Nacht-Basis Innenraum: Belichtung 0,5, amb_n 0,16, fill_n 80, hall_w 260; vor jedem Final 4 Testbilder messen.

### A9 Schnitt auf Aktion statt Wischer (V03)
- Posenwechsel braucht keine Verdeckung, wenn der Schnitt auf die Aktion fällt und Winkel (> 30°) und Brennweite deutlich wechseln. Kein Schwarzbild, kein Trick-Gefühl.

### A10 Helligkeitsziel nie gegen die Stimmung tauschen (V03b)
- Lichtung erreichte V 44, sah aber wie ein nebliger Tag aus. Nacht hell machen = Kontrast + Mondlicht-Kanten + dunkler, satter Himmel mit hellen Inseln, NICHT den Himmel/Boden anheben. Jede Messung zusätzlich per Auge gegen Referenz (Rick-Nachtszenen) prüfen.

## B. Experimentelle Erkenntnisse
- **B1 Look-Grade auf Cycles-Bildern** (6 Bilder): Helligkeit lässt sich ohne Re-Render auf V 44 heben, wenn Nami per Maske ausgespart wird. Offene Frage: Pumpen zwischen Einstellungen, Wölfe zu hellblau. Erst nach ganzer Testsequenz zur Regel.
- **B2 Profil-Mund** lesbar ab Box ≈ 0,19, unter 0,18 nur "offen erkennbar".
- **B3 Licht als Erklärung** (Lichtlinie, Keil, Ring) liest sich besser als Karten. Laser-Wirkung, wenn die Linie aus dem Bild nach oben läuft und das Ziel nicht im Bild ist.
- **B4 Hüpfer im ersten Bild** als Hook (Sprites exportiert, nicht gerendert).

- **B5 2D-Rig 3/4-Grenze** (15.12., Sprite-Test): Front-Yaw ist bis 0,3 brauchbar, ab 0,5 wirkt das Gesicht aufgemalt, 0,7 bricht. Echte 3/4- und Rückansichten brauchen mehr als das 2D-Rig. Ob B oder C das löst, klärt der Test A/B/C.

- **B6 Nami-Test A/B (15.12.):** A ist die treueste Variante, solange die Kamera innerhalb ~45° von vorn bleibt; Sprite-Wechsel im Orbit erzeugt Doppelbilder. B (aufgeblasenes Volumen) löst das Rundum-Problem NICHT: Seitenansicht wirkt wie Kissen, Gesicht ab ~30° aufgemalt. Wiederverwendbar: A für frontale/halbfrontale Einstellungen, Kamerawinkel zur Karte ≤ 45° als Regel-Kandidat.

- **B7 3D-Modell aus Primitiven (C, 15.12.):** Kugeln/Kegel treffen Namis Charakter nicht (IoU 0,735). Die Front- und Seiten-Silhouette muss als Modellier-Vorlage dienen, das Gesicht trägt die Identität und sollte aus der Original-Zeichnung kommen. Mimik über Teil-Transformationen ist schwach; Produktion bräuchte Shape Keys/echtes Rig.

- **B8 Profil-Nami im Gespräch** (1 Test): Kamera auf der Gesichtsseite, Azimut 40–50° zur Schnauze, tief; Rute darf angeschnitten sein, Kopf nie. Vordergrund-Korbrand frisst Bild, wenn Kamera < 0,4 m.

### B9 Rig-Kopf ungebacken mit blickabhängiger Zeichnung (M1, experimentell)
Zeichnung klebt über Ruhe-Koordinaten am verformbaren Kopf, Ansicht aus dem Kopf-Knochen. Hält Namis 3/4-Charme in Bewegung. Schwäche: beim Wechsel der Zeichnung (60–75°) kurz Doppelaugen → zeitlich glätten oder Ansicht halten.
### B10 Sitzen von vorn braucht breite Hinterbacken im Bild (M1, Vermutung aus Prüfung)
Ein Sitzkörper, der von vorn nur Brust + Vorderbeine zeigt, liest sich als dünne Säule unter großem Kopf (Figürchen statt Nami). Hinterbacken seitlich sichtbar falten, Brust runder.

## C. Vermutungen (ungeprüft)
- C1 Externe Modelle/Texturen (Poly Haven) heben die Welt deutlich, ohne Namis Stil zu stören, wenn Materialien leicht vereinfacht werden (Toon-nahe Rauheit, weniger Mikrodetail).
- C2 (Befund: B8 analytisch 0,84 vs. gemessen 0,027) Fluss-Messung braucht für dunkle Szenen eine Helligkeits-Normalisierung, sonst systematisch zu niedrige Tempo-Werte.
- C3 Eine 3/4-Ansicht von Nami würde die Frontal-Monotonie am stärksten brechen (nur mit Maurices OK, Design-Abgleich nötig).

## Gescheitert (nicht wiederholen ohne neuen Grund)
| Ansatz | Warum gescheitert | Datum |
|---|---|---|
| 2,5D-Ebenen (C/D) in Seitenansicht | Beine lösen sich vom Körper | 13.12. |
| Karten-Yaw folgt Kamera (Methode C) | überdreht, Blume abgeschnitten | 14.12. |
| Tiefenkarte v1 | Konturband gedehnt | 14.12. |
| Bbox aus projizierten Kartenecken | versetzt, Untertitel auf Nami | 14.12. |
| Seitlicher Track an frontaler Karte | Aufsteller-Wirkung | 14.12. |
| 45-mm-Zoom bei Rückfahrt | Vertigo-Pumpen | 14.12. |
| Tür als Glühkarte | heller flacher Block | 14.12. |
| 10-Bilder-Posenblende | Geist-Doppelbild | 14.12. |
| B9 mit v1 = 1,0 in den Schnitt | Richtungsknick an der Naht B9→D1, Kran-Scheitel braucht Halt | 14.12. |
| Look-Grade mit grauem Lift 0,05 | Sättigung fällt auf 16 | 14.12. |
| Look-Grade ohne Weißabgleich | Wände lachsrosa | 14.12. |
| Zweiter Render-Ablauf "zur Sicherheit" | unvollständige Fassung encodiert | 14.12. |
| 2,5D-Volumen (B) für Rundum-Ansichten | Seite = Kissen ohne Schnauze, Mimik nur Textur | 15.12. |
| B: Originalkontur auf den Flanken | schwarzes Band über die Seite | 15.12. |
| Look-Grade als Hauptlösung fürs Licht | pumpt, Wölfe hellblau, Nebelkante bleibt | 15.12. |
| Licht-Variante Belichtung 1,0 / amb 0,30 | Tageslicht-Look, Nacht weg | 15.12. |
| 3D-Nami aus Primitiven (C Runde 1) | nicht Nami: Bär-/Plüsch-Look, IoU 0,735 | 15.12. |
| Cycles-Final vor geprüfter Helligkeit | 5,5 h für V 24 | 14.12. |
| Zwei Schwarz-Wischer in 6 s | wirkt als Trick, Schwarzbild | 14.12. |
