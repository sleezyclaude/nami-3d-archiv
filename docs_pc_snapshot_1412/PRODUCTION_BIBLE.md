# PRODUCTION BIBLE: Nami, Projekt B (Blender 3D)

Stand: V02 (14.12.2026). Gilt nur für Projekt B. Projekt A (2D, Folge 1–20) bleibt unabhängig.
Jede Regel trägt einen Status:
- **[FEST]**: in mindestens einer Folge geprüft und bestätigt.
- **[TEST]**: funktioniert in Tests, noch nicht in einer fertigen Folge bestätigt.
- **[OFFEN]**: Vermutung, ungeprüft.

## 1. Visueller Stil und Qualitätsmaßstab
- [FEST] Maßstab sind die 10 Referenz-Clips von Rick (`analyse\ref`). Jede Folge wird mit `measure_cam.py` + `v2_compare.py` gegen deren Spanne gemessen.
- [FEST] "Alles liegt an der Retention" (Maurice): Hook in den ersten 1–2 s, Nami spricht sofort, kein leerer Moment.
- [FEST] Kein Sticker- oder Papier-Look. Eine flache Karte nie schräg oder von hinten zeigen (V02-Fehler bei 26,8–29,5 s).
- [TEST] Helligkeit Endbild: HSV-V-Mittel 40–48, dunkelste 5 % ≥ 8, Sättigung ≤ 60. Nacht bleibt blau, Lampen warm (V02 hatte 20–27, viel zu dunkel).
- [FEST] Gras und Pflanzen wachsen nie durch Steine oder Requisiten.

## 2. Charakterdesign und Modellierung
- [FEST] Nami bleibt 2D (gezeichnete Linien und Farben aus dem Rig), lebt aber in einer 3D-Welt ("2,5D").
- [FEST] Nami wird nie in ihrer Identität gespiegelt (Blume, Halstuch bleiben auf ihrer Seite). Gespiegelt wird nur das ganze Endbild.
- [FEST] Ausrichtung der Karten: Front = Billboard. Seitlich oder liegend: Rolle um die Körperachse zur Kamera.
- [OFFEN] Ziel laut Master-Direktive: Nami schrittweise räumlicher (Geometrie, Fell, Rig). Noch kein Ansatz getestet.

## 3. Nami: Modell, Material, Rig
- [FEST] Karte mit Normal- und AO-Map aus Namis eigenen Linien. Die Szene beleuchtet sie rund, ohne Linien oder Farben zu ändern.
- [FEST] Schatten über eine eigene Caster-Karte zur Sonne, Kontaktschatten pro Pfote, Bauch-AO.
- [FEST] Eigenes Fill-Licht nur für Nami (Light Linking). Nami wird im Grade über die Maske ausgespart und behält ihr Original-Orange.
- [FEST] Kein Motion Blur auf Nami und Overlays. Bei einer Sprite-Sequenz verschmiert sonst die Zeichnung.
- [TEST] Volumen-Karte (Displace 0,07 aus Tiefenbild) gibt echte Silhouetten-Schatten.

## 4. Mimik und Lippensync
- [FEST] Nami redet **immer sichtbar** mit Lippensync. Ihr Mund muss in jedem Abschnitt lesbar sein.
- [TEST] Mindestgröße beim Reden: Nami-Box (gemessen) ≥ ~0,15–0,25 Bildfläche. V02 hatte 0,02–0,08 bei 10–15 s und 25–27 s; das gilt als Fehler.
- [FEST] Mimik und Mund sind in den Sprites gebacken (2D-Rig `dog_dev_projektB.ts`). Neue Ausdrücke heißt neue Sprites.

## 5. Menschen und Antagonisten
- [FEST] Menschen: 2D-Kopf- und Körperkarten mit Tiefen- und Normalmaps, Zustände schläft/schnarcht.
- [OFFEN] Menschen wirken puppenhaft und klein (V02). Verbesserung noch offen.
- [FEST] Wölfe: 2D-Karten (eigener Stil), stehend/liegend mit Überblendung nach Kamerawinkel, Augen-Glow-Varianten.
- [OFFEN] Wölfe dürfen nicht wie graue Nami-Kopien aussehen (eigenes Gesicht nötig).

## 6. Kamera-Grammatik
- [FEST] Beat-Kamera (`tools\camera_beats.py`): **eine Bewegungsidee pro Beat**, Beats auf Wort-Einsätze getimt.
  - Bogen statt Zickzack. Rampen 25 % smoothstep, gemeinsame Tangenten an Übergängen.
- [FEST] Ruhige Push-ins dominieren, harte Schnitte selten. Viele Richtungswechsel wirken "clunky" (Maurice, 13.12.).
- [FEST] Sichtlinie: Quelle (Namis Augen) und Ziel gemeinsam im Bild, Linie flach. Nie ein senkrechter "Laser".
- [FEST] Platz für Untertitel: über oder unter Nami ein freies Band ≥ 0,08 Bildhöhe. Im Anfangs-Close-up Kopf ab y ≥ 0,42.
- [TEST] Nur ein Wischer pro Folge. Posenwechsel hinter einer Vordergrund-Verdeckung (Korbrand) verstecken, nie ein schwarzes Vollbild > 4–6 Bilder.
- [TEST] Ende als Loop: Punch-in auf Namis Gesicht, Größe wie im Anfangs-Close-up.
- Verworfen:
  - Dolly-Zoom mit großem Brennweitensprung (26→45): Vertigo-Pumpen.
  - Kamera, die Nami gegen eine Person verdeckt.

## 7. Animationsstandards
- [FEST] Posenwechsel (liegend ↔ sitzend) per Ghost-Überblendung oder versteckt hinter Verdeckung.
- [FEST] Nudges (kleine Rucke) nur auf betonte Wörter, Stärke ≤ 0,03.
- [OFFEN] Mehr Körperanimation (Sprung, Landung, Ohren) braucht neue Sprites. Der Koordinator liefert die Hook-Sprites.

## 8. Licht und Rendering
- [FEST] Nacht: Mond-SUN kühl, warmes Flurlicht durch den Türspalt, kleine warme Akzente (Wecker, Lampe).
- [FEST] AgX "Medium High Contrast". Bloom im Compositing.
- [FEST] Vorschau immer in Eevee (540×960, 24 Samples). **Cycles nur einmal am Ende**, nach Abnahme der Vorschau.
  - Final: 1080×1920, 64 Samples, OptiX-Denoise, ~15–19 s pro Bild.
- [TEST] Nachgrade `look_grade.py` als fester Schritt, pro Einstellung geglättet. Nami über die Maske ausgespart.

## 9. VFX-Standards
- [FEST] Sichtlinien, Ringe (Hör-Ringe), Pings, Ohren-Wellen, Zzz, Staub, Landestaub, Atemwolken aus `f22_fx.py`.
- [FEST] Röntgenblick: Schale 0,45 / Gehirn 0,95 Deckkraft, auf Namis Silhouette beschnitten.
- [TEST] Bodennebel nicht als grelles Band: weich, dunkel, nach hinten verlaufend.

## 10. Szenenaufbau und räumliche Integration
- [FEST] Koordinaten Schlafzimmer: Matratze z 0,55, Bett x ±0,8, y 0 (Fußende) bis 2,0. Tür x −2,2. Fenster x +2,2. Korb (0, −1,25).
- [FEST] Lichtung liegt hinter dem Fenster (x > 2,2), damit Durchflüge durchgehend laufen.
- [OFFEN] Welt-Materialien sind rein prozedural, ohne Bild-Texturen. Das ist der größte Realismus-Mangel. Plan: CC0-Texturen (Poly Haven, ambientCG).

## 11. Pflicht-Ablauf pro Folge
1. Text und Wort-Einsätze → Beats.
2. Eval: analytisches Tempo, Nami-Box, Sichtbarkeit.
3. Eevee-Vorschau.
4. Masken-Pass → gemessene Box.
5. Kontaktbogen und Prüfbilder selbst ansehen.
6. Messung gegen Rick.
7. QUALITY_CONTROL.md abarbeiten.
8. Abnahme.
9. Cycles-Final.
10. look_grade.
11. Encode.
12. CHANGELOG und LESSONS_LEARNED nachtragen.
