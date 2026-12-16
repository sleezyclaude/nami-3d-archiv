# Nami 3D – N4 (Look A) – 15.12.2026

N3 gesichert unter clean/n3_backup (dazu build_nami_n4a.py / sdf_mesh_n4a.py = Zwischenstand vor der Schnauze).

## Modell
- Schnauze (Maurice' Wunsch): echte kurze Hundeschnauze (Keil nach vorn, Nasenrücken mit sanftem Stop, kleiner zurückgesetzter Unterkiefer statt Kinnbausch), Nase vorn an der Spitze.
- Hundemund: Philtrum, Oberlippe als weiches "w", Mundwinkel hinten an der Schnauzenseite; keine Menschen-Lächelfalte mehr.
- Zähne: zwei kleine Fangspitzen oben (beim Lächeln knapp sichtbar), Schneidezahnreihen oben/unten bei offenem Mund, Zunge dahinter. Alle Mundformen angepasst.
- Geschlossene Augen (^^, Blinzeln, sneaky): Augapfel samt Lidern wird in die Höhle abgeflacht (Tiefe 42 % bzw. 72 %).
- Halstuch: Falten in der Geometrie (vom Knoten zur Spitze), Wellen im Band, Saum als weiche Wulst.

## Bewegung (anim_n4.py)
- Skelett per Skript: Wurzel (Drehpunkt Hinterpfoten), Becken, Rücken, Brust, Hals, Kopf, 2 Ohren, Rute 5 Glieder, 4 Beine à 2 Knochen, Tuch-Knochen.
- Gewichte aus der Form berechnet (Rute, Ohren, Beine, Kopf/Hals, Rumpf).
- Fell folgt: jedes Haar ist an ein Dreieck gebunden und wird pro Bild auf den verformten Körper umgerechnet.
- Animation prozedural pro Bild (statt Keyframes/Treiber); Ohren, Rute und Tuch über Federn nachschwingend.
- Beine per FK statt IK.
- Ablauf: Hereinhüpfen (0–3 s), Plumpsen ins Sitzen (3,5–3,9 s), Kopf-Tilt, ab 5,0 s Lippensync "Na? Hast du mich vermisst?", ^^ und Rutewedeln ab 7,6 s.
- Kamera: langsamer Push-in, Tiefenunschärfe auf den Kopf.
- Zimmer: Holzdielen, runder Wollteppich, warme Wand, Stehlampe, weiches Fensterlicht, warmes Gegenlicht.

## Renderzeit
- Clip 240 Bilder, 1080×1920, Cycles 64 Samples: Ø 26 s/Bild (im Test 7 s; Fell-Neuaufbau pro Bild kostet), gesamt ca. 1 h 45 min.
- Ausdrucksblatt (6 Bilder, 128 Samples) siehe zeiten.txt.

## Fehlversuche / Probleme
- Neue Schnauze ragte über das Rechengitter hinaus → Loch an der Nasenspitze (Nase "verschwand", schwarzes Loch). Gitter vergrößert.
- Zimmerlicht anfangs völlig überstrahlt (420 W Fensterlicht) → auf ~70 W.
- Sitzen über Beckenrotation wirkungslos → jetzt Kippen um die Hinterpfoten.
- Zunge flog nach dem Umhängen an den Kopfknochen durchs Bild (Koordinatenraum) → eigener Anker.

## Strenge Bewertung (stilisierte Filmhunde)
- Modell: 7/10 (Schnauze jetzt hundig, Zähnchen, Augen eingebettet).
- Bewegung/Clip: 5/10.
  - Sitzen liest sich von vorn kaum (wirkt stehend).
  - ^^ zeigt noch orange Lidscheiben statt nur Lachbogen im Fell, und der Bogen ist zu flach.
  - Hüpfen etwas steif; Teppich-Ringmuster zu stark.
  - Keine echte IK.
