# Nami 3D – Phase M1: frei bewegliche, niedliche Nami (15.12.2026)

Test, nichts in Produktion. Gearbeitet isoliert in `Nami-Blender/tests/nami3d/rig/`. Das bestehende Nami-Modell und die 2D-Assets sind unangetastet.

## Ergebnis
- **`nami_m1_test_12s.mp4`** (540×960, 30 fps). Ablauf:
  - Nami tippelt herein und dreht sich mit einem kleinen Hüpfer zur Kamera (^^-Augen).
  - Antizipation, dann ein Plumps ins Sitzen (Squash, Sternaugen).
  - Umschauen mit Nami-Tilt und sneaky Seitenblick.
  - Reden: Kopf wackelt und nickt, Pfote hebt sich bei der Pointe, Blinzeln.
  - Hinlegen, liegend Rute wedeln, Ohr-Zucken, ^^ am Ende.
- **`nami_m1.blend`**: Rig plus Animation als Keyframes (Bild 1–360). Der Ausdruckswechsel passiert beim Rendern per Skript.
- **Bilder:**
  - `bilder/kontaktbogen_12s.jpg`
  - `tippelgang_nah.jpg`
  - `huepfer_plumps.jpg`
  - `posen_stehen_ohren_sitzen.jpg`
  - `seite_vs_zeichnung.jpg` (neuer Körper gegen `view_side_stand`)

## Was gebaut wurde und warum
1. **Look eingefroren:** R20 ist der Referenz-Look (`scripts/look_r20.json`, Texturen in `rig/c3_r20/`).
2. **Kopf = R20, aber verformbar:**
   - Die Modifikatoren des Kopfs sind angewendet. Die Ruhe-Koordinaten liegen als Attribut `rest_co` im Netz.
   - Das Material liest die Zeichnung aus diesen Koordinaten. Den Blickwinkel bekommt es aus der Drehung des Kopf-Knochens, pro Bild gesetzt.
   - So klebt die Zeichnung am Kopf, und die 3/4-Zeichnungen erscheinen auch bei gedrehtem Kopf richtig.
   - Die Ohren haben eigene Gelenke. Die Gewichte entstehen automatisch aus der Kopfform.
   - Gebacken habe ich den Kopf **nicht**: Die blickabhängigen 3/4-Zeichnungen sind genau Namis 2D-Charme, und ein Bake hätte nur eine Ansicht behalten.
3. **Körper neu, stehend, nach `view_side_stand`:**
   - Metaball-Volumen, darauf Voxel-Remesh (Quads) und Glätten.
   - Fell und Creme sind als Wert pro Punkt im Netz gespeichert. Daraus ergibt sich eine scharfe, glatte Grenze, die mit der Verformung mitgeht. Farben über dieselbe AgX-Kalibrierung wie der Kopf.
   - Tuschekontur als invertierte Hülle.
4. **Halstuch** als echtes Dreieckstuch am Hals-Knochen. Halsband, Knoten und Zipfel hängen am Kopf. Die Zipfel und die Blume schwingen mit Federn nach.
5. **Skelett per Skript** (`scripts/nami_rig.py`):
   - root, torso (Steuerung und Squash), hips, chest, neck, head (Squash), 2 Ohren, Rute
   - 4 Beine mit je 3 Knochen, IK auf die Pfoten-Ziele, Pole für die Kniebiegung
   - automatische Gewichte
   - Rigify ist mitgeliefert, aber nicht aktiviert, darum nicht benutzt.
6. **Animation** (`scripts/rig_anim.py`), Cartoon statt Naturdoku:
   - Tippelgang im Trab-Takt. Die Pfoten stehen in der Standphase fest am Boden: Die Schrittlänge ist an den Weg gekoppelt, deshalb rutscht nichts.
   - Federndes Wippen nach unten, Squash bei jedem Tritt, Kopf wippt verzögert, Rute wedelt im Takt.
   - Hüpf-Drehung, Antizipation, Plumps mit Squash und Overshoot.
   - Ohren, Rute, Blume und Tuchzipfel hängen an gedämpften Federn und schwingen nach.
   - Atmen, Blinzeln. Die Ausdrücke kommen direkt aus den Rig-Zeichnungen (wow, joy, sneaky, sleep, talk_front_00–59).

## Bewertung M1 (0–10, ehrlich)

| Punkt | Note | Begründung |
|---|---|---|
| W1 Wiedererkennung | **8** | Von vorn und schräg unverkennbar Nami (Original-Gesicht). Körperproportionen nach der Seitenzeichnung. |
| W2 Gesicht und Mimik | **7,5** | Alle Ausdrücke aus der Zeichnung, Wechsel klar lesbar. Schwach: Bei Kopfdrehungen um 60–75° wirkt das Gesicht kurz unruhig (Bild 61–73, 169), weil dort die Zeichnungen wechseln. |
| W3 Bewegung | **7** | Kein Rutschen im Gang, Hüpfer und Plumps lesen sich gut. Schwach: Beim Hinlegen gleiten die Vorderpfoten nach vorn statt zu tippeln. Im Sitzen verschwinden die Hinterbeine fast ganz. |
| W4 Verformung | **7** | Keine Risse, weiche Gelenke. Schwach: Im Sitzen taucht das Halstuch-Dreieck in die Brust (Bild 130 ff.). |
| W5 Look und Linien in Bewegung | **7,5** | Kontur und Farben halten in jeder Pose, die Zeichnung klebt am Kopf. Schwach: Am Anfang ein leichter oranger Schein unter den Pfoten. |
| W6 Sprechen | **7** | Der Mund spricht mit den Original-Sprechbildern, dazu Kopf-Wackeln, Nicken und Pfote bei der Pointe. Es gibt noch keinen echten Lippensync auf eine Tonspur. |
| W7 Niedlichkeit und Charakter | **7,5** | Wirkt wie eine Cartoon-Figur, nicht wie ein echter Hund. Für die Ohren fehlt noch Übertreibung, und der Gang könnte noch hüpfiger sein. |
| **Gesamt (Mittel)** | **7,4** | |

**Die drei schwächsten Punkte:**
1. Halstuch und Hinterbeine im Sitzen.
2. Gesicht bei Kopfdrehungen um 60–75°.
3. Hinlegen mit gleitenden Vorderpfoten. Dazu kommt das Sprechen ohne Tonspur.

## Was fehlt (nächste Schritte)
- Halstuch im Sitzen über der Brust halten, entweder mit eigenem Knochen oder per Shrinkwrap.
- Hinterbeine im Sitzen sichtbar seitlich falten (Pole nach außen).
- Ein Zeichnungs-Wechsel bei Kopfdrehungen, der in Bewegung ruhiger wirkt, z. B. mit zeitlicher Glättung.
- Vorderpfoten beim Hinlegen tippeln lassen.
- Rute mit 4–5 Gliedern, damit sie sich biegt statt nur zu drehen. Heute dreht die Ringelrute als Ganzes.
- Lippensync auf eine Tonspur, über Silben-Erkennung und die Wahl des Sprechbilds.

## Zeitschätzung nächste Phasen (ehrlich, Arbeitszeit am PC)

| Phase | Aufwand |
|---|---|
| Schwächen aus M1 beheben (Liste oben) | ca. ½ Tag |
| Laufzyklus fein, auch Kurven laufen | ca. ½ Tag |
| Trab und Rennen | ca. ½ Tag |
| Springen (auf das Bett, herunter) | ca. ½–1 Tag |
| Liegen, Schlafen, Aufstehen | ca. ½ Tag |
| Posen-Bibliothek (Sitzen, Pfote, Kopf-Tilt, Hüpfer, Freude, Schreck …) als wiederverwendbare Bausteine | ca. 1 Tag |
| Lippensync auf Tonspur | ca. ½ Tag |

## Fehlversuche und Lehren
1. **Keyframes während des Rechnens** setzen: Die Aktion überschrieb jede Änderung beim Auswerten, Nami blieb stehen.
   - Lösung: erst alle Bilder rechnen und rendern, danach die Keyframes schreiben.
2. **Erster Körper zu dünn** (Metaball-Radien): Er war in der Höhe etwa 35 % schmaler als die Zeichnung.
   - Lösung: Radien-Faktor 1,7, Vergleich gegen die Seitenzeichnung (`seite_vs_zeichnung.jpg`).
3. **Fell/Creme pro Fläche:** Das ergab eine Treppenkante.
   - Lösung: Wert pro Punkt im Netz, Schwelle im Shader.
4. **Sitzende Halstuch-Platte aus R20** sah im Stehen von der Seite wie ein Strich aus.
   - Lösung: eigenes Dreieckstuch.
5. **Erste Kamera** fuhr frontal auf Nami zu, der Gang war nicht lesbar.
   - Lösung: Nami läuft quer durchs Bild und dreht sich mit einem Hüpfer zur Kamera.

## Neu erzeugen
In `tests/nami3d`:

```
NAMI_C3=rig/c3_r20 blender -b --python rig/nami_rig.py -- C3 <out> anim "$(cat rig/anim_m1_full.json)"
```
