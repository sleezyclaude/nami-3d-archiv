# Nami Lip-Sync: deutsche Visem-Spur (Phase C, Cloud-Teil)

Erzeugt aus Stimme (WAV) + Wortzeiten (ElevenLabs) eine Visem-Spur pro Bild.

## Dateien
- `test1.wav` + `test1_visemes.json`: 5 Sätze mit Emotionen (excited/curious/sad/happy/playful), 9,84 s
- `test2.wav` + `test2_visemes.json`: "Na? Hast du mich vermisst?" 2,48 s
- `test1_preview.mp4`: Prüf-Video (einfacher 2D-Mund, nur zur Kontrolle von Timing und Formen)
- `visemes.py`, `preview.py`: Skripte (Cloud: espeak-ng, numpy, soundfile)

## JSON-Format
- `fps` (24), `dur`, `visemes`: X, MBP, A, E, I, O, U, FV, STDN, L, SCH
- `frames[]`: pro Bild `f`, `t`, `w` (Visem → Gewicht, Summe 1), `jaw` (0..1 Kieferöffnung), `loud`, `pause` (true = Mund zu/Ruhe), `word`
- `segments[]`: Laut-Segmente (`s`, `e`, `v`, `ph` IPA, `word`)
- `emotions[]` (nur test1): `emo`, `s`, `e` → Augen/Brauen/Kopfhaltung
- `accents[]` (nur test1): betonte Silben `t`, `strength` → kleines Kopfnicken/Brauen hoch, ca. 80 ms VOR `t` beginnen

## Ablauf
1. espeak-ng (de) → IPA pro Wort → Visem-Klassen
2. Wortgrenzen an echte Lautstärke angepasst (ElevenLabs-Zeiten haben 40–80-ms-Raster)
3. Konsonanten feste Dauer (~65–90 ms), Vokale füllen den Rest
4. Koartikulation: Ein-/Ausblenden 60/80 ms mit Smoothstep, zeitliche Glättung (öffnen schneller als schließen)
5. M/B/P: mindestens ein Bild voller Lippenschluss (Kiefer 0), wird nie weggeglättet
6. Stille → X (Ruhe), Kiefer = Visem-Grundöffnung × Lautstärke

## Für Blender (PC)
Shape Keys `vis_<NAME>` + Kiefer-Knochen. Pro Bild: Shape-Key-Wert = `w[NAME]`, Kiefer-Rotation = `jaw` × max. Winkel.
Viseme sollen die Shiba-Schnauze NICHT verformen: Öffnung über Unterkiefer, Rundung über Lefzen, Schnauzenform bleibt.

## Grenzen (ehrlich)
- Keine echte akustische Phonem-Erkennung (kein Forced Aligner im Netz erreichbar); Zeiten = Wortzeiten + Regeln + Lautstärke. Fehler innerhalb eines Worts bis ~40 ms möglich.
- espeak-Aussprache ist Standarddeutsch; Lautschrift-Tricks im TTS-Text können abweichen.
