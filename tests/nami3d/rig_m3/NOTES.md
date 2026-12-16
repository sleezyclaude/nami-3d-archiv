# Nami 3D Rig – M3 (12 s Testclip + 6 s Sprung aufs Bett)

Videos: `nami_m3_test_12s.mp4` (mit Namis echter Stimme), `nami_m3_sprung_bett_6s.mp4` (ohne Ton). Szene: `nami_m3.blend` (12-s-Clip).
M2 ist unverändert gesichert: `../2026-12-15_rig_m2/` und lokal in `tests/nami3d/rig/m2_backup/`. Alle Änderungen liegen auf Kopien (Texturen in `rig/c3_m3`).
Vorher/Nachher: `vorher_nachher/` (oben M2, unten M3). Übersichten: `kontaktbogen_12s.jpg`, `kontaktbogen_sprung_6s.jpg`.

## Was geändert wurde
1. **Echte Stimme + Lippensync** (`1_lippensync_echte_stimme.jpg`): Die Windows-Sprachausgabe ist durch `to-pc/stimme_m3/nami_vermisst.wav` ersetzt. Die Mundöffnung kommt aus der Lautstärke, aber nur innerhalb der Wortzeiten aus `words.json`. In den Pausen bleibt der Mund zu (z. B. zwischen „Na?“ und „Hast“), jedes Wort öffnet ihn sichtbar. Das Kopfnicken folgt der Betonung.
2. **Tippel-Hüpfen** (`2_gang_tippelhuepfen.jpg`): ein Hopser pro Schrittzyklus mit Flugphase (alle vier Pfoten in der Luft, Körper 3,4 cm hoch), Streckung in der Luft, kräftiger Squash beim Aufkommen und kleiner Dip beim Zwischentritt. Der Körper kippt beim Absprung nach oben, und der Kopf nickt nach der Landung nach. Schrittlänge 14 statt 7 cm, damit die Hopser lesbar und nicht zappelig sind.
3. **Seitenkopf** (`3_seitenkopf_blume.jpg`): Offene dunkle Striche oberhalb der Augen (Ohransatz-Linien) sind aus den 3/4-Zeichnungen weggemalt. Brauenpunkte und Wimpern bleiben (`clean_q34b.py`). Für die Blume gibt es einen echten Kontakttest: BVH-Überlappung Blume gegen die verformten Ohrflächen, in jedem Bild. Bei Kontakt wird die Blume weggeschoben. Ergebnis über den ganzen Clip: 0 Kontakte, kleinster Abstand 3,1 cm. In der reinen Seitenansicht liegt die Blume optisch vor dem Ohransatz, schneidet es aber nicht.
4. **Kopfdrehung** (`4_kopfdrehung.jpg`): Die zwei Zwischen-Zeichnungen (±20/35°) habe ich herausgenommen, weil genau sie den Kopf gestaucht und schief aussehen ließen. Jetzt gibt es nur noch vorn, 3/4 (45°) und Profil. Neu ist außerdem, dass der 3D-Kopf auf den Winkel der gezeigten Zeichnung einrastet (Pose zu Pose wie im Zeichentrick). Zeichnung und Kopfform passen dadurch immer genau zusammen.
5. **Vorderbeine im Sitzen** (`5_sitzen_vorderbeine.jpg`): dicker (×1,18), etwas kürzer (×0,88) und 2 cm auseinander. Die erste Variante mit ×1,25 ließ beide Beine zu einem Klotz verschmelzen, das ist korrigiert.
6. **Sprung aufs Bett (6 s)**: Nami tippelt hin, schaut hoch (Sternaugen), duckt sich mit Po-Wackeln, springt mit Streckung hoch, landet mit Squash, dreht sich mit kleinen Hopsern einmal im Kreis und legt sich mit geschlossenen Augen hin. Die Kamera steigt mit.

## Fehler gefunden und behoben (betrafen auch M1/M2)
- **Linke Vorderpfote ging nie mit:** Die Zeile für das Pfote-Heben bei der Pointe hat in jedem Bild die Gangwerte der linken Vorderpfote überschrieben. Jetzt greift sie nur noch während der Pointe.
- **Vorderbeine verschwanden beim Hinlegen:** Beim Überblenden Sitzen→Liegen hatte der neue Wert „fl_sy“ den Grundwert 0 statt 1, die Beine schrumpften dadurch auf null. Ich habe es bemerkt, behoben und die betroffenen Bilder neu gerendert (`6_hinlegen.jpg`).

## Bewertung (ehrlich, M2 → M3)
| | M2 | M3 | Kommentar |
|---|---|---|---|
| W1 Wiedererkennung/Stil | 8,5 | 8,5 | unverändert gut |
| W2 Gesicht in Drehung | 8,5 | 8,5 | keine gestauchten Zwischenbilder mehr, dafür ist der Sprung 0→45° größer |
| W3 Körper/Silhouette | 8,5 | 8,5 | Vorderbeine pummeliger, wirken aber etwas klotzig, Hinterpfoten teils verdeckt |
| W4 Gang | 7,5 | 8,5 | richtiges Hüpfen mit Flugphase, deutlich cartooniger |
| W5 Sprechen | 8 | 9 | echte Stimme, Mund zu in Pausen |
| W6 Technik/Sauberkeit | 8 | 8,5 | Striche weg, Blumentest, zwei alte Fehler behoben |
| W7 Niedlichkeit/Charakter | 8 | 8,5 | Hüpfen und Stimme machen viel aus. Der Bett-Clip zeigt, dass sie frei springen kann |
| **Gesamt** | **8,1** | **8,6** | Bett-Clip separat: ca. 7,5 (siehe unten) |

## Was noch fehlt
- **Einrollen:** Nami legt sich nur hin und schließt die Augen, ein echtes Einrollen fehlt. Dafür bräuchte es eine biegsame Wirbelsäule (2–3 Knochen statt eines starren Rumpfes), das wäre M4.
- **Bett-Clip:** Das Licht am Bett ist dunkler als am Teppich, und beim Absprung sieht man kurz den Hinterkopf. Der Clip ist ein Bewegungstest, keine fertige Szene.
- **Kopfdrehung:** Der Wechsel von vorn auf 3/4 ist jetzt ein deutlicher Sprung. Eine bessere Zwischen-Zeichnung (neu gezeichnet, ca. 25°) würde ihn weicher machen.
- **Vorderbeine im Sitzen:** Ein Pfotenballen-Detail (Zehenlinien) würde die Pölsterchen lesbarer machen.

## Fehlversuche
- Erste Strich-Entfernung hat auch die Umrandung eines Brauenpunkts entfernt, weil der Ring eine kleine Lücke hat. Der Ring wird jetzt über die konvexe Hülle erkannt.
- Die Kontrollansicht der 16-bit-Texturen war zuerst falsch (zu dunkel). Gemalt habe ich deshalb kanalweise in voller Bittiefe.
- Vorderbeine ×1,25 / ×1,32: beide Beine verschmolzen zu einem Block, verworfen.
- Bett-Kamera auf Bodenhöhe: Nami verschwand hinter der Bettkante. Die Kamera steigt jetzt mit.
- Beim Einrollen hat die Kopfdrehung zur Rute die Blume vor das Auge geschoben. Der Kopf bleibt jetzt zur Kamera gerichtet.

Skripte: `scripts/` (nami_rig.py, rig_anim.py, rig_jump.py, clean_q34.py, clean_q34b.py, lipsync.py, anim_m3.json, lipsync.json).
