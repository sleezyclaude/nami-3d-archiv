# Nami 3D – N3 (Look A) – 15.12.2026

N2 gesichert unter clean/n2_backup (Skripte, Layout, Meshes, final_n2).

## Änderungen N3
1. Augen ~30 % tiefer in die Augenhöhle (Augapfel 0,0305 statt 0,029, 9 mm zurück), weicher Höhlenrand; Stirnwulst über und Polster unter jedem Auge.
2. Lider mit eigenem kurzem Fell (9.000 Haare je Lid, flach zur Lidkante gekämmt, an der Kante kürzer); ^^-Linie weiter außen und dicker, damit das Fell sie nicht verdeckt.
3. Schnauze: feines, sehr kurzes Fell bis nah an den Mund; frei bleibt nur die Mundöffnung.
4. Blume: Sheen, Subsurface, Adern-/Wellen-Relief, hellerer Rand, kein Klarlack. Halstuch: Baumwolle (Sheen, Webstruktur als Relief, matt). Blütenmitte: körnig.
5. Fell: Wirbel an Brust, Schultern, Hüften; Rücken ~16 % dunkler; Länge mit weichem Rauschen variiert (±30 %); Rute deutlich buschiger.
6. Volumen: Schulter- und Hüftbausch, Brust-Bausch (Bib) im Grundkörper.

## Renderzeiten (Cycles OptiX, 1080×1920, 128 Samples)
- Kopf 3/4: 80 s für 2 Bilder inkl. Aufbau (~30 s/Bild)
- Ansichten stehend 93 s / sitzend 89 s für je 4 (~20 s/Bild)
- Ausdrücke 184 s für 6 (~30 s/Bild)
- Turntable 144 Frames (60 %, 48 Samples): 1390 s (~10 s/Frame)

## Fehlversuche / Grenzen
- Fellwirbel sind im Bild nur schwach lesbar (Fell zu kurz, als dass die Richtung stark auffällt).
- Geschlossene Lider (^^) sind weiterhin gewölbte Kappen über dem Augapfel – mit Fell besser, aber noch "Kuppel".
- Halstuch-Webstruktur sieht man nur in der Nahaufnahme; aus der Totale wirkt es noch glatt. Blütenränder nur per Relief gewellt, nicht in der Geometrie.

## Strenge Bewertung (stilisierte Filmhunde, Pets/Bolt-Niveau)
- N1 4/10 · N2 6/10 · **N3 6,5/10**
- Besser: Augen sitzen im Kopf statt aufgesetzt, Blume weich, Lider fellig, Fell weniger gleichförmig.
- Für 8+: Lider bei ^^ flacher/eingesunken modellieren; Halstuch als echtes Stoffobjekt mit Falten/Saum (Geometrie, nicht nur Shader);
  Fell sichtbar in Strähnen-Gruppen mit klarer Richtung (längere Deckhaare); Szene/Licht wie Film statt Studio.
