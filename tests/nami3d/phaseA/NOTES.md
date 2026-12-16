# Phase A – Kopfvarianten (15.12.2026)

Grundlage: N5-Skripte aus `clean/`, die selbst nicht verändert wurden. Jede Variante liegt als eigene Kopie in `shiba_a/Vn/`, erzeugt mit `make_variants.py` (Varianten-Patch + `variant.json`). Farben, Fell, Licht und Körper sind in allen Varianten gleich, geändert wurde nur die Kopf- und Gesichtsanatomie.
Alle Varianten tragen den neuen Schriftzug „Nami“ auf dem Halstuch. Er ist als Stoffapplikation umgesetzt: Der Textumriss wird auf das gefaltete Tuchraster abgebildet, folgt also den Falten, ist 0,9 mm erhaben und hat Creme-Webstoff. Schrift: Blender-Standardschrift, fett gemacht über den Font-Offset, weil Fredoka lokal nicht installiert ist.

Maßstab ist der FCI-Standard Nr. 257: Schädel zu Fang etwa 3:2, breite flache Stirn, sanfter Stop, keilförmiger Fang, kleine dreieckige Stehohren mit dicker Basis, leicht nach vorn geneigt, mandelförmige Augen mit äußerem Winkel nach oben.

| Variante | Änderung |
|---|---|
| V0 | N4/N5 unverändert (Referenz). Schädel 0,100/0,084/0,078, Augen r 30,5 mm |
| V1 | Schädel breiter und flacher (0,104/0,084/0,073), Stirnpolster zum Stop, Fang 10 mm länger und gestreckt, Augen −18 % (r 25 mm), Lider mandelförmig mit 10° Neigung außen hoch, beide Ohren stehend: kleiner (h 90 mm), dicker (24 mm), weiter auseinander (±64 mm), 8° nach vorn geneigt |
| V2 | wie V1, aber Fang 20 mm länger, Augen −30 % (r 21,3 mm), Ohren 80 mm / 26 mm dick |
| V3 | V1 mit Knick-Ohr rechts (Markenzeichen der 2D-Nami) |
| V4 | 2,5D-Projektionsmodell R20/M3 aus `out_r20/ortho8` (nur Referenz, sitzend) |

Renderzeit je Variante (4 Ansichten + 2 Kopfbilder, 64 Samples, 540×960): etwa 85 s (siehe `zeiten.txt`).

## Ehrliche Noten (1–10)
| | Shiba-Erkennbarkeit | Niedlich/Charakter | Anatomie | Emotion | Kommentar |
|---|---|---|---|---|---|
| V0 | 5 | 8 | 5 | 7 | Große runde Anime-Augen und ein kurzer, runder Fang. Das liest sich eher als Plüsch-Fuchswelpe. Von hinten: runder Ball. |
| V1 | 7,5 | 6,5 | 7,5 | 5,5 | Von der Seite und in 3/4 ist sofort ein Shiba zu erkennen: Keilfang, Stop, Stehohren, flache Stirn. Die Augen sind aber zu klein und wirken leicht traurig und müde, „freudig“ ist kaum lesbar. |
| V2 | 7,5 | 3,5 | 7 | 3 | Knopfaugen ohne Ausdruck, das sieht eher nach Stofftier als nach Hauptfigur aus. Realistischer heißt hier nicht besser. Verworfen. |
| V3 | 6,5 | 6,5 | 7 | 5,5 | Das Knick-Ohr ist nur seitlich zu erkennen. Von vorn liest es sich als kleines, schiefes Ohr und schwächt die Shiba-Silhouette. Für Maurice' Wunsch nach Stehohren verworfen. |
| V4 | 6 | 8,5 | 4 | 8,5 | Als Zeichnung sehr charmant und ausdrucksstark. Von hinten und von der Seite ist es aber eine flache Karte, ein Körper fehlt. |

## Entscheidung
Weiter mit **V1 als Grundform** (Schädel, Stirn, Stop, Fang, Ohren). Für die Verfeinerung V1b nehme ich die Augen zurück zwischen V0 und V1 (etwa −8 %, r ≈ 28 mm). Die Augen bleiben mandelförmig, mit weniger Lidschnitt oben, damit Nami offen und freundlich statt müde wirkt. Der Glanzpunkt wird größer. Dazu kommen ein deutlicherer Mund bei „freudig“ sowie Urajiro-Punkte und eine Brauen-Andeutung über den Augen für mehr Mimik.

## Fehlversuche / Funde
- Das Knick-Ohr (`fold`) war schon in N3/N4 praktisch unsichtbar: Die Biegung von 125° bei 49 % Höhe fällt unter dem Fell nicht auf. Erst 160° bei 40 % sind sichtbar (V3).
- Bei V2 waren die Augenhöhlen so flach, dass die Füllfläche für geschlossene Augen fast leer war und der Aufbau abbrach. Lösung: Schwelle 0,02 mm statt 0,25 mm und ein Schutz, wenn keine Fläche entsteht.
- Ein erster Versuch, das Schädeldach mit einer Schnittebene flach zu machen, hätte auch die Ohren abgeschnitten. Stattdessen habe ich das Kopf-Ellipsoid flacher gemacht und ein Stirnpolster ergänzt.
- Lidneigung −10° (statt +10°) ließ Lid und Wimpern in der Höhle verschwinden. +10° ist die richtige Richtung (äußerer Winkel hoch).

## V1b – gewählte, verfeinerte Variante
- Grundform wie V1 (Schädel, Stirn, Stop, Keilfang, Stehohren). Augen r 28 mm (−8 % statt −18 %), Lider weiter offen (oben 42° statt 34°), Lidschnitt 8°.
- Ergebnis: Von allen Seiten ein Shiba, dazu wieder offen und freundlich. Lachaugen (^^) und sneaky funktionieren mit der neuen Kopfform.
- Noten: Shiba-Erkennbarkeit 7,5, niedlich/Charakter 7,5, Anatomie 7,5, Emotion 6,5.
- Fehlversuch: Den offenen Mund nur größer zu machen (Höhe 16 mm) ergab eine flache, dunkle Platte vor dem Fang, ohne Zähne und Tiefe (`V1b` Testbild m). Verworfen und zurück auf 11 mm. Der Mund wird in Phase C neu gebaut: echter Unterkiefer, der sich öffnet, mit Visem-Shape-Keys.
- Noch offen: Die Schrift ist von der Seite kaum lesbar (das ist normal). Das Tuch ist noch steif und bekommt in Phase B die Stoffsimulation.

## Runde 3: V1c (nach Maurice: „Kopf etwas zu breit … man soll sich in die Figur verlieben“)
V1b ist gesichert (`V1b_backup_1517/`). Als Leitlinie diente das Kindchenschema: großer Kopf, hohe gewölbte Stirn, große Augen, runde Pausbacken, kleine Nase und kleiner Mund, kurze dicke Beine, pummeliger Körper. Dazu kamen die Shiba-Merkmale Maro-Mayu, Urajiro und das Shiba-Lächeln.

**Änderungen gegenüber V1b:**
- Schädel 12 % schmaler (x 0,104 → 0,092) und höher gewölbt (z 0,073 → 0,080). Das Stirnpolster sitzt höher.
- Breite unten aus Mochi-Backen (Wangenkugeln r 0,050, tiefer und weiter vorn). Von vorn ergibt das eine Tropfenform statt eines Pfannkuchens.
- Augen 2 % größer als V1b (r 28,6 mm), 9 mm tiefer gesetzt und näher an der Schnauze, Glanzpunkt ×1,12, Mandelschnitt 10°.
- Maro-Mayu-Punkte ×1,35 und tiefer, also deutlich sichtbar. Ohrinnenseite heller creme.
- Mundwinkel auch neutral leicht hoch (Shiba-Smile).
- Ohren: 92 mm, etwas rundere Spitze, enger zusammen (±58 mm), 10° nach vorn gekippt.
- Körper chubby: runder und tiefer (0,082/0,082/0,074), Brust r 0,070, Beine dicker (r 32 mm), Pfoten ×1,12 runder, Rute dicker (30/16 mm).

**Fehlversuch V1c-1:** Ohren 82 mm mit sehr runder Spitze (rnd 0,020) und weit außen. Das wirkte sofort wie Bären- oder Hamsterohren, die Shiba-Silhouette war weg. Korrigiert auf 92 mm, rnd 0,013, ±58 mm. Der Glanzpunkt ×1,35 war zu groß und wirkte wie zwei Flecken, jetzt ×1,12.

**Herz-Test** (`V1c_herztest.jpg`): 3/4-Nahaufnahme freudig, 128 Samples. Die Kopfneigung ist hier noch als Bilddrehung um 11° simuliert, die echte Neigung kommt mit dem Rig in Phase B.

**Noten V1c:** Shiba-Erkennbarkeit 7,5 · Niedlichkeit/Charakter 8 · Anatomie/Proportionen 7,5 · Emotion 7.
Ehrliche Schwächen:
- Am nahen Auge ist in 3/4 unten-außen ein grauer Keil zu sehen (Augapfelrand am Lid).
- Der Mund mit den kleinen Zähnchen wirkt wie eine Naht, das kommt in Phase C neu.
- Die Schrift „Nami“ ist leicht verzerrt (Falten).

**Entscheidung:** V1c gewinnt gegen V1b (deutlich niedlicher, Shiba-Merkmale klarer). Phase B läuft auf V1c.
