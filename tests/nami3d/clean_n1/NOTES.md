# N1 – sauber modellierte 3D-Nami (erste Fassung, nur Modell, keine Animation)

Diese Fassung ersetzt den 2D-in-3D-Weg (Rig M1–M3). Es gibt keine projizierten Zeichnungen und keine gemalten Texturen.
M3 liegt gesichert in `rig/m3_backup`, der unfertige M4-Stand in `rig/m4_wip`. Projekt A und die 2D-Assets sind unverändert.

## Aufbau (Skripte in `scripts/`)
- **Form:** Kopf, Pausbacken, Schnauze, Körper, Beine, Pfoten, Ohren und Ringelrute sind als Distanzfunktion mit weichen Übergängen beschrieben (`sdf_mesh.py`).
  - Daraus wird ein durchgehendes Quad-Mesh erzeugt (Surface Nets, dann QuadriFlow mit ca. 16 000 Quads).
  - Dazu kommen Subdivision 2 und Shade Smooth.
  - Das linke Ohr steht, das rechte hat einen weichen Knick. Beide haben eine Ohrmuschel und einen weichen Linsenquerschnitt.
- **Augen:** echte Augäpfel (leicht hochoval) mit Iris-Verlauf (unten bernstein, oben dunkelbraun), dunklem Irisrand und großer Pupille.
  - Glänzende Hornhaut als eigene Schale.
  - Zwei Glanzpunkte als Geometrie mit Emission.
  - Ober- und Unterlid als bewegliche Schalen (Pivot je Lid), Lidstrich und je drei Wimpern als Geometrie.
  - ^^-Augen: geschlossene Lider plus Bogenlinie.
- **Nase:** modelliert, dunkel, mit Klarlack.
- **Mund:** Platte auf der Schnauze mit Mundraum-Verlauf und Zunge. Dazu eine Lippenlinie mit Philtrum.
  - Shape Keys: zu, lächeln, offen, freude, o, grinsen, grinsen_schief.
- **Farben:** Orange, Creme, Blush, Ohr innen und Shiba-Punkte sind ein Farbattribut je Ecke, das aus den Formen berechnet wird. Die Übergänge sind weich, ohne Rauschen.
  - Fell: Principled mit leichtem Subsurface und Sheen.
- **Blume:** 5 gewölbte Blätter und eine gelbe Mitte. **Halstuch:** Band um den Hals und ein Dreieckszipfel mit Falten, beide mit Stoffmaterial.
- **Studio:** Cycles mit OptiX-Entrauschen, Hohlkehle mit weichem Verlauf, Key-, Fill-, 2 Rim- und Top-Licht, 1080×1920.
  - Variante B: dünne Kontur über einen aufgeblasenen Hüllkörper, der nur von der Kamera gesehen wird.

## Lieferung
- `nami_n1_turntable_6s.mp4`: Drehteller 360°, 24 fps, Variante A
- `ansichten_A.jpg` und `ansichten_B.jpg`: vorn, 3/4, Seite, hinten
- `variante_A_vs_B.jpg` und `ausdruck_A_vs_B.jpg`
- `ausdrucksblatt.jpg`: neutral, freudig, redend offen, ^^, sneaky, wow
- `vergleich_2d_3d.jpg`: 2D-Zeichnung neben 3D A und B
- `nami_n1.blend`: die Szene

## Strenge Bewertung gegen echte 3D-Animationsfilm-Figuren (nicht gegen frühere Runden)
| Punkt | Note | Warum |
|---|---|---|
| Gesamteindruck „clean 3D“ | 6 | Wirkt wie eine echte 3D-Figur, nicht mehr gemalt. Noch nicht Kinoqualität. |
| Kopf und Gesicht | 6.5 | Augen und Ausdrücke tragen. Der Unterkopf ist etwas birnenförmig und breit. |
| Augen | 7 | Iris, Glanz und Hornhaut sind gut. Lider wölben sich geschlossen wie Brillengläser. |
| Mund | 5.5 | Formen lesen sich gut, es ist aber eine Platte und kein echter Mundraum. |
| Ohren | 5.5 | Kanten zu hart und flach, das Knick-Ohr wirkt etwas papierartig. |
| Körper, Beine, Rute | 4.5 | Simpel und etwas klumpig. Die Rute ist von der Seite ein Wulst ohne klare Spirale, die Beine sind Säulen. |
| Halstuch | 4.5 | Das Band steht hinten wie ein steifer Reifen ab, der Zipfel ist zu spitz und zu kegelig. |
| Blume | 6 | Sauber, könnte etwas größer und weicher sitzen. |
| Topologie | 5 | Sauberes Quad-Mesh, aber automatisch erzeugt. Es gibt keine handgezogenen Kantenschleifen um Augen und Mund, das ist für spätere Animation nicht ideal. |
| Licht und Render | 6.5 | Sauber und weich, Farbe kräftig. Wirkt leicht plastikhaft, das Fell hat keine Struktur. |

**Gesamt: etwa 5.5/10** gegen echte 3D-Filmfiguren. Das ist ein klarer Sprung weg vom gemalten Look, aber noch nicht fertig.

## Gescheitert oder verworfen in dieser Runde
- Ohren als flachgedrückte Kegel: wirkten wie Katzenohren oder Klumpen. Ersetzt durch Dreiecke mit Linsenquerschnitt.
- Erster Ohrknick: Die Spitze wurde abgeschnitten bzw. verdoppelt, weil die Hälften nicht an der Knicklinie begrenzt waren. Behoben.
- Halstuch per Strahl von außen: Es traf Backen und Rute, das Band lag deshalb waagerecht bis zur Rute. Ersetzt durch Strahlen von der Halsachse in einer schrägen Ebene.
- Kontur per Solidify mit gedrehten Normalen: Die ganze Figur wurde schwarz. Ersetzt durch einen eigenen Hüllkörper.
- Lachaugen über ein skaliertes Unterlid: Es entstanden riesige Bögen, und der Glanzpunkt schien durch das Lid. Ersetzt durch eine eigene Bogenlinie und Lider ohne Subsurface.
- AgX-Farbumsetzung: Das Orange wurde blass lachsfarben. Jetzt Standard mit Belichtung −1.

## Nächste Schritte (Vorschlag)
1. Halstuch neu: weiches Band eng am Hals und ein Zipfel mit runder Spitze, eventuell ein kleiner Knoten hinten.
2. Rute als klare Spirale mit cremefarbener Innenseite. Beine kürzer und dicker, mit Pfotenform.
3. Ohrkanten weicher, Unterkopf schmaler.
4. Kantenschleifen um Augen und Mund, danach Rig und Animation.
