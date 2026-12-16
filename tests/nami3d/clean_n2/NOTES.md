# Nami 3D – N2 (Look A, weich ohne Kontur) – 15.12.2026

## Neu in N2
- Farbe warm/weich wie 2D (#f59a45 / Creme #fff4e2), View Transform Standard, Belichtung −1 (AgX war blass, verworfen).
- Echtes stilisiertes Fell: 380.000 Haarkurven (Curves-Objekt), Wurzeln flächengewichtet auf der Haut, Farbe je Haar aus der Hautzone,
  Länge/Dichte-Karte (Körper ~3 mm, Wangen/Brust bis ~8 mm, Gesicht um Augen/Nase/Mund kurz bzw. frei), gekämmt vom Schnauzenspitz weg, geklumpt (0,75), leichte Unruhe.
- Filmlicht: warmes Key ~45°, kühles Fill ~1:4, kräftiges Rim von hinten beidseitig, dunklerer Verlaufshintergrund.
- Form: Wangenbüschel, rundere/dickere Ohren (Faltohr weich gebogen), Ringelrute mit Creme-Innenseite, kürzere dickere Beine, runderer Körper.
- Blume ~1,9×, Halstuch eng am Hals mit runder Spitze, Lider eng am Auge, Mund als echte Öffnung (Boolean) mit Lippenrand, Lächel-Linie.
- Sitzpose wie die 2D-Zeichnung.

## Renderzeiten (RTX, Cycles OptiX, 1080×1920, 128 Samples, mit Fell)
- Kopf 3/4 (2 Bilder): 77 s gesamt inkl. Aufbau (~30 s/Bild)
- Ansichten stehend (4): 88 s, sitzend (4): 86 s → ~20 s/Bild
- Ausdrücke (6): 177 s → ~28 s/Bild
- Turntable 144 Frames, 60 % Auflösung, 48 Samples: 1302 s → ~9 s/Frame

## Fehlversuche (dokumentiert)
- Partikelhaar (Hair-Partikelsystem): Haare wurden schwarz/dunkel (Farbe aus dem Attribut kam nicht an, Principled Hair physikalisch zu dunkel). Ersetzt durch eigene Haarkurven mit Farbattribut.
- Erste Haarkurven folgten der Drehung nicht (nicht an nami_root gehängt) und waren mit bis 16 mm viel zu lang/zottelig.
- Grauer Punkt am Bauch der Sitzpose: Loch zwischen Vorderbeinen und Keulen, durch das die Zunge (!) sichtbar war. Behoben mit Bauchfüllung.
- Sitz-Rute überlappte den Oberschenkel → Rute verschoben.

## Strenge Bewertung gegen echte 3D-Filmfiguren (Pets/Bolt-Niveau)
- N1: 4/10 (glatte Plastikfigur).
- N2 ohne Fell: 5/10 (sauberere Formen, aber weiterhin Plastik).
- **N2 mit Fell: 6/10.** Sie wirkt jetzt wie eine flauschige Figur mit Tiefe, Fellkante fängt Licht.
- Was noch fehlt für 8+: Lider bei ^^ und sneaky sind glatte Haut ohne Fell (fällt sofort auf); Schnauze ist fellfreie Fläche;
  Fell an Wangen noch nicht als klare Büschel lesbar; Blume und Halstuch noch zu glatt/plastikhaft; Stirnwulst/Schulter-/Hüftvolumen fehlt noch;
  Augen etwas zu glasig/groß gegenüber Filmniveau; Hintergrund/Licht noch Studio statt Filmszene.
