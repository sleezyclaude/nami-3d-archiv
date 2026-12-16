# Phase B – Bewegung (15.12.2026), Modell V1c

Skript: `anim_b.py`. Die Kopie `anim_b_vor_lipsync.py` ist der Stand vor Phase C. Vorgänger: `clean/anim_n5.py`, unverändert.

## Was neu ist (gegenüber N4/N5)
- **Kurven statt Einzelformeln.** Jede Hauptbewegung ist eine Liste von Schlüsselposen (Zeit, Wert). Dazwischen interpoliert eine monotone kubische Kurve: weiches Beschleunigen und Abbremsen, kein Überschwingen, kein Ruck. Halten heißt flache Tangente.
- **Nachschwingen und Überlappung.** Kopf, Ohren, Rute und Körperrollen laufen über gedämpfte Federn 2. Ordnung (Frequenz und Dämpfung je Teil). Dadurch kommt der Kopf nach dem Blick an, die Ohren wippen nach, und die Rute reagiert auf Drehung und Bremsen.
- **Blick führt.** Die Augen drehen zuerst. Was der Kopf schon gedreht hat, müssen die Augen nicht mehr. Bei großen Blicksprüngen blinzelt Nami.
- **Gang aus der gelaufenen Strecke.** Die Schrittphase hängt am zurückgelegten Weg (Schrittlänge 7,5 cm), damit die Pfoten nicht rutschen. Die Amplitude folgt dem Tempo, Anlaufen und Stehenbleiben gehen also weich. Trab mit diagonalen Paaren, Unterschenkel heben im Vorschwung, Körper wippt zweimal pro Zyklus, Körper rollt, Kopf nickt gegen. Beim Anlaufen neigt sie sich nach vorn, beim Bremsen nach hinten. Drehen auf der Stelle erzeugt Tippelschritte.
- **Hinsetzen mit Antizipation.** Erst kurz hoch (−0,10), dann Plumps (0,55 s), Kopf nickt nach. Aufstehen mit Ausholen (1,06).
- **Halstuch als echte Stoffsimulation.** Cloth-Modifier, oben an die Brust gepinnt (gleitende Pin-Gewichte über 2,6 Reihen), Kollision mit dem Körper, Luftdämpfung. „Nami“-Schriftzug und Saum folgen dem Stoff über Surface Deform. Ablauf: Posen als Keyframes, dann Stoff backen, dann rendern.

## Tests (Vorschau: 35 % Auflösung, 12 Samples, Fell 60 000 Haare; Final hat 380 000)
| Test | Datei | Renderzeit/Bild |
|---|---|---|
| Gehen (Anlauf, Gang, Bremsen, Kopf zur Kamera) | t_gehen.mp4 | 1,2 s |
| Hinsetzen + Aufstehen | t_sitzen.mp4 | 1,2 s |
| Drehen auf der Stelle (Blick → Kopf → Körper) | t_drehen.mp4 | 1,2 s |
| Kopf und Blick (Augen führen, Blinzeln) | t_kopf.mp4 | 1,2 s |
| Stoff: Hopser + Kopfdrehung | t_stoff.mp4 | 2,9 s (+ 220 s Stoffsimulation) |
| 11-s-Sequenz: herein, anhalten, schauen, setzen, ^^, aufstehen, umdrehen, hinaus | t_sequenz.mp4 | ca. 3 s |

## Fehlversuche
- Gang mit 26° Schwung, 34° Heben, 8,5 cm Schrittlänge: Bei den kurzen, dicken Beinen sah man praktisch keinen Schritt, es wirkte wie Rutschen. Jetzt 40° / 55° / 7,5 cm.
- Kamera-Verfolgung mit Faktor 0,55 und starker Glättung: Nami war die ersten 1,5 s aus dem Bild. Jetzt 0,8 und schnellere Nachführung.
- Offener Mund bei Kopfdrehung: Mit dem alten Ein-Form-Mund (`set_mouth`) stand die dunkle Mundfläche bei gedrehtem Kopf neben der Schnauze. In Phase B bleibt der Mund deshalb zu. Phase C mischt die Viseme neu.

## Ehrliche Noten (Bewegung)
- Bewegungsqualität 6,5/10: deutlich weicher und organischer als N4 (5/10). Die Übergänge haben kein Rucken mehr, Ohren und Rute schwingen nach. Schwächen: Die Beine verformen sich beim Schritt etwas gummiartig. Den Gang sieht man aus 3/4 gut, von der Seite verdeckt die Brust die Vorderbeine. Gewichtsverlagerung beim Stehen (kleines Atmen und Pendeln) fehlt noch, im Stand wirkt sie dadurch kurz starr.
- Stoff 6,5/10: schwingt bei Hopser und Drehung sichtbar nach. Die Bewegung ist noch eher klein, weil der Zipfel kurz ist.
