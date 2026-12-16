# ASSET LIBRARY: Projekt B

## Externe Assets
Stand 14.12.2026: **keine externen Assets in Verwendung.** Alle Welt-Objekte und -Materialien sind prozedural (siehe BESTAND_PC.md).
Neue Assets werden hier **und** in `assets\ASSETS.csv` eingetragen. Lizenztexte kommen nach `docs\licenses\`.

Hausregeln für Downloads:
- Freigabe für Poly Haven, ambientCG, Sketchfab und Fab; keine Rückfrage nötig (Maurice, 14.12.).
- Nur CC0. CC-BY nur mit notierter Namensnennung.
- Keine Logins, keine .exe/.bat, keine Add-ons.
- .blend nur mit `--disable-autoexec` öffnen.
- Ablage: `assets\<quelle>\<name>\`.

Vorlage je Asset:
| Feld | Inhalt |
|---|---|
| Name | |
| Quelle / Link | |
| Lizenz (+ Kopie in docs\licenses) | |
| Zweck | |
| Szene | |
| Anpassungen | |
| Technische Qualität (Polys, Texturauflösung, UV, Maßstab) | |
| Einschränkungen | |

## Eigene Assets (Bestand, prozedural bzw. aus dem 2D-Rig)
| Asset | Ort | Typ | Qualität | Einschränkung |
|---|---|---|---|---|
| Nami-Sprites (nami/norm/ao/depth, 4×1111) | `nami-transfer\to-pc\f22_full\spr` | 2D-Sequenz je Folge | gut, Linien sauber | an die Folge gebunden; keine Rückseite |
| Röntgen-Overlays (70) | ebd. `xray_*` | 2D | gut | – |
| Sprechblasen (39) | ebd. `bubble_*` | 2D | – | – |
| Menschen-Karten "du"/Partner | `to-pc\f22_full\mensch`, `mensch_koerper`, `tiefe_figuren` | 2D + Tiefe/Normal | mittel, puppenhaft | wenige Zustände |
| Wölfe (Wächter 7, schlafend 2) | `Nami-Blender\f22\woelfe` | 2D | mittel | Gesicht zu nah an Nami |
| Schlafzimmer | `tests\k1\pipeline\world_bedroom.py`, `bedroom_night.py` | prozedural | mittel | keine echten Texturen |
| Lichtung + Kiefern | `world_clearing.py`, `wlib_trees.py` | prozedural | gut bis mittel | Nebelband zu grell |
| Material-Helfer | `wlib.py` | prozedural (Noise/Wave) | einfach | – |

## Bibliothek `library\`
Ordner angelegt, noch leer:
- Characters\Nami, Humans, Antagonists, Wolves
- Environments, Furniture, Props, Materials, Textures, HDRIs, VFX
- CameraPresets, AnimationPresets

Befüllt wird erst mit **geprüften** Komponenten. Jede bekommt ein Vorschau-Bild und eine Versionsnummer. Freigegebene Basis-Assets werden nie ohne neue Version verändert.
