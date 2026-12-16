# Nami 3D Rig – M2 (12 s Testclip, gleiches Skript wie M1)

Video: `nami_m2_test_12s.mp4` (mit Ton). Szene: `nami_m2.blend`. M1 bleibt unverändert in `../2026-12-15_rig_m1/` und lokal in `tests/nami3d/rig/m1_backup/`.
Vorher/Nachher pro Punkt: `vorher_nachher/` (oben M1, unten M2, gleiche Bildnummern). Übersicht: `kontaktbogen_12s.jpg`.

## Was geändert wurde
1. **Sitzen (Hauptpunkt)** – `1_sitzen.jpg`: Brust ×1,45 breit, Hinterbacken ×1,5 seitlich, Hinterpfoten 16 cm nach vorn und nach außen (Pole außen). Ergebnis: pummeliges Dreieck statt dünner Säule, Hinterpfoten links/rechts neben den Vorderpfoten sichtbar. Halstuch hängt jetzt am Kopfknochen und liegt groß und gut sichtbar über der Brust.
2. **Kopfdrehung 60–75°** – `2_kopfdrehung.jpg`: Kein Überblenden mehr. Der Blickwinkel wird auf feste Zeichnungen gerastet (0, ±20, ±35, ±45, Profil), die 3/4-Zeichnung hält bis 72°, Hysterese 5° gegen Hin-und-her-Springen. Doppelaugen aus M1 (Bild 172/178) sind weg.
3. **Seitengang** – `3_seitengang_kopf.jpg`: Umriss-Tusche und gezeichnete Ohren aus den 3/4-Zeichnungen entfernt (`clean_q34.py`, nur Kopien in `c3_m2`). Die dunklen Streifen auf Stirn/Hinterkopf sind deutlich schwächer, ein kurzer Rest am Ohransatz bleibt. Blume 1,8 cm tiefer gesetzt. Sie sitzt jetzt am Ohransatz, in der reinen Seitenansicht aber noch nah am Ohr.
4. **Oranger Schein** – `4_schein_pfoten.jpg`: Ursache war Eevee-Raytracing (die leuchtenden Nami-Materialien strahlten auf den Boden). Raytracing aus, Nami nicht mehr für indirektes Licht sichtbar. Zusätzlich schwebten die Pfoten vor dem Teppich 1 cm über dem Holzboden, das ist auch behoben.
5. **Hinlegen** – `5_hinlegen.jpg`: Vorderpfoten tippeln in vier kleinen Schritten (L, R, L, R) mit Anheben nach vorn, statt zu gleiten.
6. **Niedlicher** – `6_gang_rute_ohren.jpg`: doppelter Hüpf-Bob und fast doppeltes Squash im Gang, stärkeres Kopfnicken, Ohren weicher gefedert mit größerem Überschwingen (Dämpfung 0,13 statt 0,2, Verstärkung ×2,5). Die Ringelrute hat jetzt 5 Glieder, eine Welle läuft zur Spitze.
7. **Lippensync**: Zeile „Na? Hast du mich vermisst?“ (Sekunde 6,15–9,7). Die Mundöffnung pro Bild kommt aus der Lautstärke der Tonspur und wird auf die gemessene Mundöffnung der 60 Original-Sprechbilder gelegt. Kopfnicken folgt der Betonung. **Achtung:** Die Stimme ist eine Windows-Sprachausgabe (Hedda, höher gestellt), nur als Platzhalter. Nicht Namis Stimme.

## Bewertung (ehrlich, M1 → M2)
| | M1 | M2 | Kommentar |
|---|---|---|---|
| W1 Wiedererkennung/Stil | 8 | 8,5 | Halstuch sichtbar, Sitzpose näher an F12–F20 |
| W2 Gesicht in Drehung | 7,5 | 8,5 | keine Geister mehr, Wechsel ist ein sichtbarer kleiner Sprung |
| W3 Körper/Silhouette | 7 | 8,5 | Sitzen ist jetzt pummelig, Vorderbeine noch etwas lang |
| W4 Gang | 7 | 7,5 | hüpfiger, Rute lebt, noch kein echtes Tippel-Hüpfen |
| W5 Sprechen | 7,5 | 8 | echter Lippensync, aber TTS-Stimme |
| W6 Technik/Sauberkeit | 7 | 8 | Schein weg, Striche fast weg. Rest: Strich am Ohransatz, Blume im Profil |
| W7 Niedlichkeit/Charakter | 7,5 | 8 | Sitzen und Hinlegen sind deutlich niedlicher, Gang noch zu brav |
| **Gesamt** | **7,4** | **8,1** | |

## Was noch fehlt (Vorschlag M3)
- Gang: echtes Tippeln mit kurzen Schwebephasen, Kopf schwingt gegenphasig.
- Strichrest am Ohransatz in der Seitenansicht. Blume im Profil auf die Ohrbasis statt neben das Ohr.
- Vorderbeine im Sitzen etwas kürzer und dicker (Pfoten wie Pölsterchen).
- Echte Nami-Stimme statt TTS.

## Fehlversuche (dokumentiert)
- Erster Schnitt der 3/4-Zeichnungen (Schädeldecke +12 px) ließ Ohrspitzen stehen, die als Flecken auf dem 3D-Ohr lagen. Mit +34 px sauber.
- Parameter „flower_off“ kollidierte mit einem bestehenden Parameter im Basisskript. Umbenannt in „flower_shift“.
- Erster Tippel-Code für die Pfoten hatte einen Vorzeichenfehler. Er ist vor dem Rendern bemerkt und korrigiert worden.

Skripte: `scripts/` (nami_rig.py, rig_anim.py, clean_q34.py, lipsync.py, anim_m2.json, lipsync.json).
