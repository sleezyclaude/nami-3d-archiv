# Stufe 1, F22 V03 (Eevee-Vorschau), 15.12.2026

Freigabe: Maurice, 14.12. 23:54 (Stufe 1 + isolierter Nami-3D-Test). Keine Endproduktion, kein Cycles, keine Downloads.

**Sicherung:** V02 bleibt unverändert in `Nami-Blender\versions\Blender_Render_V02\`. Die V02-Stände der geänderten Dateien liegen daneben als `*_v2final.py`:
- `make_k1_v2final.py`, `make_k2_v2final.py`, `make_k3_v2final.py`
- `pipeline\f22_fx_v2final.py`

Alle Messwerte unten sind gemessen, nicht geschätzt. "Box-Höhe proj." bedeutet: aus der Kamera projiziert (`nami_area.py`). Bei kleinen Ansichten ist dieser Wert 1,3–1,6× zu groß. Die echte Masken-Messung gibt es erst beim Cycles-Pass.

---
## 1. Q1 Licht: zuerst in der Szene, nicht im Nachgrade
- **Was:** Ich habe nur die Szenen-Parameter geändert, ohne Nachgrade:
  - Belichtung 0,3 → 0,5
  - Umgebungslicht nachts (`amb_n`) 0,12 → 0,16
  - Fülllicht (`fill_n`) 30 → 80
  - Flurlicht (`hall_w`) 200 → 260
- **Warum:** V02 lag bei Helligkeit V 24. Das ist eine Messung über die ganze Folge, 1 Bild pro Sekunde (Ziel V 40–48).
- **Getestete Alternativen** (Eevee, K2-Bilder 460/515/600/670, Mittelwerte):

  | Variante | Werte (Belichtung / amb_n / fill_n / hall_w) | Helligkeit V | dunkelste 5 % | Sättigung | Urteil |
  |---|---|---|---|---|---|
  | l0 = V02 | 0,3 / 0,12 / 30 / 200 | 28,4 | 7,5 | 55,7 | zu dunkel |
  | l1 | 1,0 / 0,30 / 90 / 200 | 61,1 | 29,6 | 37,4 | Tageslicht-Look, Nacht weg |
  | l2 | 0,9 / 0,45 / 140 / 260 | 68,6 | 38,3 | 32,2 | ausgewaschen |
  | l3 | 0,7 / 0,20 / 70 / 200 | 49,9 | 20,1 | 44,3 | knapp zu hell |
  | l4 | 0,6 / 0,16 / 80 / 260 | 49,0 | 19,8 | 45,0 | Nachtblau bleibt, knapp über Ziel |
  | **gewählt** | 0,5 / 0,16 / 80 / 260 | **42,3** | **15,4** | **35,6** | im Ziel (K3-Bilder 770–915) |

- **Gegen look_grade.py:** Der Nachgrade hob V02 auf V 43–45, hat aber drei Schwächen:
  - Er pumpt zwischen Einstellungen.
  - Die Wölfe werden hellblau.
  - Die Nebelkante lässt sich nur dämpfen.

  Das Licht in der Szene erreicht dasselbe Ziel ohne diese Nebenwirkungen. Nami bleibt dabei ungegradet, ihr Material ändert sich nicht. **Gewinner: Licht in der Szene.**
- **Gelernt:** Der Belichtungsregler allein reicht nicht. Ohne mehr Fülllicht und Umgebungslicht bleiben die Schatten bei dunkelste 5 % < 8 und die Mitte matschig.
- **Wiederverwendbar:** Nacht-Basis für jede Innenraum-Folge: Belichtung 0,5, amb_n 0,16, fill_n 80, hall_w 260. Vor jedem Final 4 Testbilder messen.
- **Offen:** Messung über die ganze Vorschau siehe `messtabelle.csv`. Die Lichtung (5–9 s) habe ich noch nicht einzeln abgestimmt.

## 2. Q4 + Q16 Schwarzbild und Wischer
- **Was:** Ich habe beide Vordergrund-Wischer entfernt (`"wipe_cuts":[]`). Das betrifft 24,667 s (K2) und 30,767 s (K3). Ersatz:
  - **24,667 s:** harter Schnitt auf "Tipp" ins Körbchen, neuer Winkel G0 auf der Gesichtsseite: p0 [−0,62, −2,45, 0,62], Blick [−0,10, −1,22, 0,26], 24 mm.
  - **30,767 s:** harter Schnitt auf Aktion, Nami setzt sich auf. Neuer Beat H1b: frontal, nah, tief; p0 [0,08, −2,28, 0,52], Blick [−0,02, −1,20, 0,47], 27 mm.
  - Am Schnitt gibt es keine Überblendung, weil der Bild-Index in `cuts_B` steht.
- **Warum:** Der Wischer (dunkler Bettpfosten 0,16 m vor der Linse) deckte das Bild fast 1 s ab, die Untertitel standen dann auf Schwarz. Zwei gleiche Tricks in 6 s wirken als Trick.
- **Alternative:** eine Überblendung von 3–4 Bildern. Verworfen: Beim Wechsel von liegend auf sitzend entsteht ein Geist-Doppelbild (LESSONS: 10-Bilder-Blende gescheitert).
- **Gelernt:** Ein Posenwechsel braucht keine Verdeckung, wenn der Schnitt auf die Aktion fällt und der Winkel deutlich wechselt (mehr als 30°, andere Brennweite).
- **Messung:** Die minimale Helligkeit an den Schnitten steht in `messtabelle.csv`. Prüfkriterium: kein Bild mit V < 8.

## 3. Q8 Rückenansicht an der Tür (25–30,7 s)
- **Was:** Ich habe G1–H1 neu gebaut. Die Kamera bleibt auf der Gesichtsseite, zwischen Nami und Tür, tief, auf der −y-Seite. Die Seitenkarte wird so nie gespiegelt.

  | Beat | Bewegung | Position | Blick | Brennweite |
  |---|---|---|---|---|
  | G1 | Push | [−0,50, −1,98, 0,45] | [−0,08, −1,22, 0,24] | 26 mm |
  | G2 | Drift in Blickrichtung zur Tür | [−0,53, −1,93, 0,44] | | |
  | G3 | Push | [−0,46, −1,86, 0,41] | | 27 mm |
  | H1 | Rückfahrt bis zum Schnitt | [−0,50, −2,0, 0,45] | | |

- Die Sichtlinie ("Laser") ist aus: neuer Schalter `sight_g` in `f22_fx.py`, Standard an, also bleibt V02 reproduzierbar.
- Stattdessen kommt ab 26,8 s warmes Türlicht als Spot von der Türseite auf ihr Gesicht: Position [−1,25, −0,85, 0,55], Kegel 35°, Stärke 0 → 8.
- **Warum:** In V02 lag die Kamera bei Azimut +55° hinter ihr. Man sah Hinterkopf und Rücken, die Lichtlinie wirkte wie ein Laser.
- **Ergebnis:**
  - Azimut jetzt etwa −45° zur Gesichtsseite. Der Winkel zur Kartennormale bleibt unter 60°.
  - Box-Höhe proj.: 0,26 (25,9 s), 0,33 (26,5 s), 0,35–0,43 (27–29 s), 0,40 (30 s).
  - Der Kopf hat ≥ 15 % Abstand zum Rand. Die Rute ist rechts leicht angeschnitten, das ist bewusst so: Gesicht vor Rute.
- **Schwäche:** Der Korbrand liegt unscharf groß im Vordergrund, etwa unteres Viertel. Die Kamera ist dafür schon 9 cm angehoben (vorher fast halbes Bild).

## 4. Q3 Nami beim Reden größer (8–13,4 s, 13,4–19 s)
- **K1 B8/B9** (Entwurf `make_k1_v3wip.py`, jetzt aktiv):
  - B8 Blick [−0,35, 0,58, 0,95], 31 mm
  - B9 Kran bis [0,88, −0,48, 1,25], Blick [−0,70, 0,85, 0,90], 27 mm
  - Box max. proj.: B8 0,24, B9 0,30
- **K2 D1–D4:** D1 endet näher: [0,56, −0,92, 0,92], 29 mm. D2–D4 Blick in x zur Mitte, damit Nami nicht am rechten Rand klebt.
  - Box-Anteil proj.: 14,4 s 0,15 (vorher 0,09); 16–18 s 0,21–0,36 (vorher 0,17–0,26)
- **Q7 (17–18 s, Kopf angeschnitten):** Der Kopf ist jetzt mit ≥ 0,09 Abstand links im Bild. Der Wecker ist kleiner und steht hinter ihr.

## 5. Q6 Sprung (21,6–22,9 s)
- Die Kamera habe ich nicht geändert. In der Eevee-Prüfung (Bilder 676/682/688) ist Nami ganz im Bild:
  - höchster Punkt bei y 0,18 (Kopfraum ≥ 5 %)
  - schärfer als V02, weil in Eevee kein Motion Blur auf der Karte liegt
- Im Cycles-Final schaltet `nami_mblur_off` (seit V02) die Bewegungsunschärfe auf Nami ab. V02 war bei 22,6 s trotzdem unscharf. Das prüfe ich im nächsten Cycles-Test an Einzelbildern, bevor ich es als gelöst melde.

## 6. Q2 Hook
- Die Hüpfer-Sprites 1–21 (Commit aba5d57) sind in der Vorschau aktiv.
- Bild 1: Nami ist in der Luft, Box-Höhe ca. 0,75.
- Die Kamera fährt ab Bild 1 zurück, mit 0,6 der Spitzengeschwindigkeit (eine Bewegungsidee: Rückfahrt).

---
## 7. Ergebnis Vorschau (Eevee 540×960, nur korrigierte Abschnitte)

**Dateien:**
- `*_vorher_nachher.mp4`: 5 Abschnitte; links V02-Final (Cycles), rechts V03 (Eevee); mit Ton
- `kontaktbogen_vorher_nachher.jpg`
- `messtabelle.csv`

**Messung:** HSV auf 270×480, über jedes Bild des Abschnitts gemittelt. Die Nami-Höhe ist aus der Kamera projiziert (`nami_area.py`), nicht aus der Maske gemessen.

| Abschnitt | V vorher → nachher | dunkelste 5 % | Sättigung | dunkelstes Bild V | Nami-Höhe min / Median | V an Schnitten |
|---|---|---|---|---|---|---|
| A Hook 0–4,9 | 26,7 → **52,7** | 5,0 → 17,9 | 46,9 → 43,7 | 45,5 | 0,33 / 0,50 | – |
| B Dialog 8–13,4 | 26,4 → **47,7** | 5,5 → 17,0 | 66,6 → 46,0 | 24,4 (Lichtung) | 0,39 / 0,44 | 48,6 |
| C Sprung 21–24,5 | 21,8 → **45,3** | 3,6 → 16,0 | 58,4 → 47,1 | 38,3 | 0,27 / 0,48 | 46,7 / 38,0 |
| D Tür 24,2–30,3 | 23,9 → **42,3** | 6,5 → 15,0 | 63,5 → 37,4 | 37,9 | 0,19 / 0,35 | 38,0 |
| E Ende 29,5–33,6 | 19,7 → **46,0** | 3,6 → 15,9 | 57,9 → 39,0 | 42,4 | 0,34 / 0,42 | 42,4 |

**Erfüllt:**
- Kein Bild unter V 8. Das dunkelste Bild hat V 24,4 (Lichtung), an allen Schnitten V ≥ 38. Damit ist das Schwarzbild weg.
- Dunkelste 5 % ≥ 8 und Sättigung ≤ 60 überall.
- Helligkeit V 40–48 in B, C, D und E.

**Nicht erfüllt / offen:**
1. **Hook zu hell:** V 52,7, Ziel ≤ 48. Grund: Das Close-up füllt das Bild mit Namis hellem Fell. Fix: Belichtung nur für Bett A auf 0,4 (nicht getestet).
2. **Nami-Höhe ≥ 0,30 nicht überall:**
   - Abschnitt D: Minimum 0,19, beim ersten Körbchen-Bild nach dem Schnitt 24,67 s (bewusste kurze Orientierung, dann Push).
   - Abschnitt C: Minimum 0,27.
   - Ab 25,9 s liegt die Höhe in D bei ≥ 0,26–0,43.
3. **Lichtung (8–9,3 s):** nicht neu abgestimmt. V 24, die türkise Nebelkante (Q13) ist noch da.
4. **Sichtlinie zur Tür bei 10–12 s (K1) ist noch an:** wirkt weiter als Laser. Das ist nicht Teil dieser Runde, `sight_c` wäre der Schalter.
5. **Nur Eevee:** Ob die Szenen-Lichtwerte in Cycles genauso aussehen, ist ungeprüft. Nächster Schritt wäre ein Cycles-Test an 6 Einzelbildern vor jedem Final.
6. **Nami-Höhe ist projiziert:** Bei kleinen Ansichten liegt sie 1,3–1,6× zu hoch. Die echte Prüfung erfolgt mit dem Masken-Pass.

## Gelernt (für LESSONS_LEARNED)
- **A (bestätigt):** Ein harter Schnitt auf Aktion ersetzt die Verdeckung beim Posenwechsel, wenn sich Winkel und Brennweite deutlich ändern. Ein Wischer ist dafür nicht nötig.
- **A (bestätigt):** Licht in der Szene schlägt Nachgrade. Gleiche Zielwerte, aber kein Pumpen, keine Farbverschiebung, Nami bleibt unberührt.
- **B (1 Test):** Für Gespräche mit liegender Profil-Nami gilt: Kamera auf der Gesichtsseite, Azimut 40–50° zur Schnauze, tief. Die Rute darf angeschnitten werden, der Kopf nie.
- **B:** Der Korbrand im Vordergrund frisst Bildfläche, wenn die Kamera unter 0,4 m Höhe kommt.
