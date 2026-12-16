# Nami Blender-Standard (Projekt B) – gilt für JEDE Blender-Folge
Stand 14.12.2026, aus F22-Iteration gegen Rick's Clips. Pflicht vor, während und nach jeder Folge.

## A. Kamera (Rick-Grammatik)
1. Ein Beat = ein Gedanke = EINE Bewegung (Push, Pull, Track, Kran, Flug, Reißschwenk, Halte-Drift). Beatstart auf Wort-Einsatz.
2. Ease 25 % / Gleiten / 25 %, Geschwindigkeitsübergabe zwischen Beats, kein Richtungswechsel im Beat, eine Spline pro Abschnitt.
3. Anfang = EINE Fahrt mit großem Maßstabswechsel (z. B. nah auf Nami → Rückfahrt enthüllt "du"), Kamera bewegt sich ab Bild 1.
4. Übergänge ohne harten Schnitt: Durchflug (Fenster), Match-Cut, Reißschwenk ≤0,7 s (Ziel früh im Bild, keine dunklen Leerbilder), Vordergrund-Wischer, Zeitsprung-Blende.
5. Nie: seitlicher Track an frontaler Karte, sitzende Front-Karte von oben (Neigung ≤15°), Nami halb am Bildrand, gleicher Ausschnitt nach Rückkehr (neuer Winkel/Größe), Kamera-Kreisen.
6. Kamera reagiert auf Ton/Ereignis: kleiner Push-Ruck (2–2,5 % in 0,2 s), Kran folgt Sprüngen.

## B. Nami und Figuren (2,5D, nie Papier)
7. Volumen-Karte: Tiefenkarte v2 (maps.py DEPTH=1, Rand flach), Displace 0,06; Normal-Map; Kontakt-/Schlagschatten; Bauch-AO; Verdeckung vorn. Motion Blur für Karten aus.
8. Design nie ändern (Knick-Ohr, Blume, Halstuch, Kopf nie vom Körper). yaw ≤ ±0,3. Neue Ansichten nur mit Maurices OK.
9. Nami redet IMMER sichtbar (auch liegend: Profil-"talk" im Projekt-B-Rig), Handlung kommt von Nami (Ohren, Blick, Rute, Sprung).
10. Nami ≤ 40 % Bild (Ausnahme Close-up am Anfang ≤0,8 s), über/unter ihr ≥ 8 % Bildhöhe frei für Untertitel.
11. Nebenfiguren (Wölfe, Menschen) ebenfalls Volumen-Karten, Menschen mit Körper im Bett, sichtbar schlafend.

## C. Welt und Erklärung
12. Bild beweist jeden Satz. Erklärung als Licht/Objekt IN der Welt (Lichtlinie, Lichtkeil, Röntgen in derselben Einstellung, Uhr im Raum) statt Karte/Overlay.
13. Licht erzählt: Nacht-Thema = Nacht-Look, drinnen warm/draußen kalt, dunkler + satter als 2D (Messziel Helligkeit 41–49, Sättigung 41–49), Grade nur auf die Welt.
14. Gras nie durch Objekte; Welt detailreich, Figur klein bis mittel.

## D. Ablauf und Prüfung (nie überspringen)
15. Shot-Plan mit Beats auf Wortzeiten → Testabschnitte (~12 s) in Eevee → je Abschnitt mind. 3 Runden.
16. Jede Runde: eigener Kontaktbogen (alle 0,2–0,4 s), Messung (Tempo, statisch, Ruck, Richtungswechsel, Nami-Box) UND Seit-an-Seit-Streifen mit Rick-Clips. Ziel = Rick-Spanne (10 Clips): tempo_mittel 0,13–0,38, statisch 0,11–0,55, Ruck ≤ Rick-Median. Achtung: Fluss-Messung unterschätzt dunkle Szenen → analytische Kamerawerte mit ausweisen.
17. Untertitel aus Masken-Pass (Cryptomatte, nami_bbox.json), nie projiziert; vor Abgabe Bbox auf 5–10 Bildern einzeichnen.
18. Ton: Musik A1, SFX auf Ereignisse, loudnorm −15 LUFS, Peak ≤ −1. Selbstcheck (watch.sh/Kontaktbogen mit Untertiteln) vor jeder Präsentation.
19. Cycles erst nach bestandener Eevee-Vorschau. Projekt A (2D) nie anfassen.

## E. Unsere eigene Note (was Rick nicht hat)
- Nami spricht direkt zu "dir", Ich-Perspektive einer Hündin, warm und frech.
- 2D-Figur mit Lippensync in filmischer 3D-Welt (nicht Strichmännchen).
- Hundesicht als Stilmittel: Röntgen-Blick in den Kopf, Sichtlinien aus Namis Augen, Ohren-Wellen, Zeitraffer der Nacht.
- Warmer Nacht-Look mit einem Lichtakzent pro Folge.
