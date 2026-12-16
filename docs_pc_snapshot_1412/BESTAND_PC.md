# Bestandsaufnahme Projekt B (Blender 3D), Stand 14.12.2026, 23:00

Nur Projekt B: `C:\Users\mauri\Desktop\Claude\Nami-Blender\` und `C:\Users\mauri\Desktop\Claude\nami-transfer\`. Projekt A (2D, Folge 1–20) wurde nicht angefasst.
Erhoben durch Lesen der Skripte und einen Zähl-Lauf (Blender headless, Szene gebaut, **nicht gerendert**: `scratchpad\probe_count.py`).

## Technik-Basis
- Blender 5.3.1, `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`. GPU RTX 4070 (OptiX).
- Python-venv für Analyse: `C:\Users\mauri\Desktop\Claude\Nami-Storytelling\.venv\Scripts\python.exe` (opencv, numpy).
- ffmpeg über WinGet. Git-Transfer-Repo: `nami-transfer` (Branch main).
- Alles wird **per Skript** gebaut. Es gibt keine gespeicherte .blend-Szene und keine externen 3D-Modelle oder Bild-Texturen in der Welt.

## a) Welt- und Szenenskripte (`tests\k1\pipeline\`)
| Datei | Inhalt |
|---|---|
| `world_bedroom.py` | Schlafzimmer, rein prozedural: Raum, Bett (Matratze z 0,55, Fußende y 0), Tür links (x −2,2), Fenster rechts (x +2,2), Vorhänge, Bilderrahmen, Volumen-Staub. Rückgabe: ceiling, door, nami_foot, heads, clock. |
| `bedroom_night.py` | Nacht-Ausstattung: Mondlicht, zwei Schläfer (2D-Kopfkarten + Körperkarten), 7-Segment-Wecker (animiert), Hundekorb, Stuhl mit Kleidung, Glas, Handy, Hausschuhe, Kiefern vor dem Fenster. |
| `world_clearing.py` | Lichtung bei Nacht: Rasen mit Hair-Gras, Felsen, Kiefernwald, Mond, Sterne, Bodennebel (Volumen), Wolfsrudel als 2D-Karten (stehend/liegend). |
| `wlib.py` | Material-Helfer: Holz, Stoff, Putz. Alle aus Noise/Wave + ColorRamp + Bump. |
| `wlib_trees.py` | Kiefern aus Astkarten mit Alpha-Nadeln (instanziert), Bodennebel-Volumen. |

**Zählung Schlafzimmer:** 168 Meshes, ca. 64 800 Polygone.
- Größte: Bettdecke 29 760, Korbrand 9 216, Strickjacke 6 192, Überwurf 5 296, Jeans 3 520, Kissen je 384, Kiefern je 171.
- 48 Materialien, ausnahmslos prozedural: Principled + Noise/Wave + Bump, Emission für Wecker und Flurlicht.
- **0 Bild-Texturen** für Holz, Stoff, Wand, Boden.

**Zählung Lichtung:** 241 Meshes, ca. 26 900 Polygone. Rasen 14 400 + Hair-Partikel, 46 Kiefern zu je 171, 26 Materialien.

## b) Figuren-Setup
| Figur | Aufbau |
|---|---|
| **Nami** | `nami_actor.py` + Render-Zweig in `f22_render.py`. Siehe Liste unter der Tabelle. |
| **Menschen** ("du", Partner) | 2D-Kopfkarten (3 Zustände je Person: schläft a/b/c, schnarcht) + 2D-Körperkarten mit Tiefen- und Normalmaps (`to-pc\f22_full\mensch*`, `tiefe_figuren`), Volumen-Displace 0,055. Material: Diffuse + Emission + Transparent. |
| **Wölfe** | 2D-Karten aus `f22\woelfe` (Wächter: sit, alert, blink, look, jeweils mit Augen-Glow-Variante; schlafend side a/b). Eine stehende Karte (Seite) und eine liegende (Aufsicht), Überblendung je nach Kamerawinkel. Dazu AO-Kontaktschatten-Karten. |

Nami im Detail:
- Ein Billboard-Mesh dreht um die Hochachse.
- Die Sprite-Sequenz kommt als Bildfolge aus dem Rig: 1111 Bilder `nami_XXXX`, dazu je 1111 `norm`, `ao`, `depth`.
- Shader: Diffuse mit Tangent-Normalmap (nstr ~0,35), Kantenlicht aus Fresnel (rim), Emission 0,12–0,3 und Alpha-Transparent.
- Optionaler Volumen-Modus: Grid 300×330, DISPLACE entlang der Normalen mit Tiefenbild, Stärke ~0,07.
- Weitere Teile: Schatten-Karte zur Sonne (caster), Kontaktschatten pro Pfote, Bauch-AO, Fill-Licht nur für Nami (Light Linking).
- Posenwechsel per Ghost-Karte (Überblendung).
- Röntgen-Overlays `ov_*`: 70 xray-Sprites.
- Cryptomatte über nami_card + ov_* (Masken-Pass, `mask_pass`).

**Rig und Lippensync** kommen aus dem 2D-Rig `rig\dog_dev_projektB.ts` (Export-Seite). In Blender gibt es **kein Rig**: Mimik und Mund sind in die Sprites gebacken.

## c) Kamera
- `tools\camera_beats.py`: Beat-Kamera, reines Python.
  - Beat-Typen: push, pull, track, crane, flythrough, whip, hold-drift, cut. Optional bend/lbend (Bogen), nudges (Ruck auf Wort), v0/v1.
  - Bogenlängen-Parametrisierung, Rampen 25 % smoothstep, gemeinsame Tangenten an den Übergängen.
- Ältere Spline-Kamera: `f22_cam.py`.
- Kamera-Spezifikationen (k*_cam.json):
  - `tests\k1\k1_cam.json` bis `k1r5`, plus `tests\k1r6\k1_cam.json` (V2-Stand, wiederhergestellt).
  - `tests\k2\k2_cam.json`, `tests\k3\k3_cam.json`.
  - Erzeugt von `make_k1.py`, `make_k2.py`, `make_k3.py`.
- Vom Koordinator bzw. von Maurice bestätigt:
  - Rückfahrt am Anfang (K1 r5: B1 pull 0–3,9 s, Brennweite 27→28)
  - Reißschwenk zur Lichtung (K1 r3)
  - Fenster-Durchflug, Wächter-Push in der Lichtung (Wolfsszene: Maurice "wird immer besser")
  - Schulterblick bei G (ok vom Koordinator)
- Verworfen:
  - Dolly-Zoom 26→45 (Vertigo-Pumpen)
  - erste K1-r4-Achse (der Mensch "du" war hinter Nami verdeckt)
  - H2-Kippen (Nami angeschnitten)

## d) Licht und Render
**Schlafzimmer Nacht**
- Mond als SUN (Höhe ~26°, kühl 0,6/0,7/1,0), über die Zeit animiert (Zeitraffer D, 13,4–18,6 s).
- Flurlicht AREA hinter dem Türspalt (hall_w 200), Tür-Lichtkeil SPOT, kühles Fill-AREA (fill_n 30).
- Welt: Himmel nur für Kamerastrahlen sichtbar, schwaches warmes Licht.
- Extras je Abschnitt: light_keys (SPOT über dem Korb in G), Glow der Weckerziffern.

**Lichtung**
- Mond-SUN, Rim-AREA 900 W hinter dem Rudel, Bodennebel-Volumen (gfog 0,035).

**Render-Einstellungen**
- Farbe: AgX "Medium High Contrast", exposure 0,3 (+ exp_keys).
- Compositing: Bloom (Glare), Welt-Grade mit Nami-Maske.
- Eevee-Vorschau: 540×960, 24 Samples, Raytracing an. Etwa 2–5 s pro Bild.
- Cycles-Final: 1080×1920, 64 Samples, OptiX-Denoise (Albedo+Normal). Motion Blur 0,4 für die Welt, Nami und Overlays ohne. Gespiegelt.
- Renderzeiten V2-Final:

  | Teil | Bilder | Zeit |
  |---|---|---|
  | K1 Bett A | 161 | 2416 s |
  | K1 Lichtung | 150 | 2682 s |
  | K1 Bett B | 135 | 2179 s |
  | K2 | 348 | ~6350 s |
  | K3 | 361 | 6570 s |

  Insgesamt ca. 5,6 h, also 15–19 s pro Bild.

**Nachbearbeitung**
- `tests\v2\look_grade.py`: Grade auf fertigen Bildern. Belichtung, Mond-Weißabgleich, Schatten-Lift und Auto-Belichtung auf V 44; Nami wird über die Maske ausgespart. Vom Koordinator als fester Schritt angenommen.

## e) Analyse-Werkzeuge
| Datei | Zweck |
|---|---|
| `analyse\measure_cam.py` | Optischer Fluss → frames/shots/summary (Tempo, Ruck, Schnitte, Richtungswechsel, Zoom-Anteil). |
| `analyse\compare_open.py` | Streifen alle 0,2 s + Metriken gegen Referenzen. |
| `tests\v2\v2_compare.py` | Folge gegen die Spanne der 10 Rick-Clips. |
| `tests\*\eval_cam.py`, `ev.ps1` | Analytisch: Beat-Tempo, Ruck, Nami-Box, Bildposition wichtiger Punkte. |
| `tools\nami_area.py` | Projizierte Nami-Box (schnell, ungenau). |
| `tests\v2\v2_bbox.py` | **Gemessene** Nami-Box aus dem Masken-Pass → `nami_bbox.json`. |
| `tools\beats_check.py` | Prüfung der Beat-Grenzen. |

Rick-Referenzen: `analyse\ref\*.mp4`, **10 Clips**. Messwerte RC_* liegen in `analyse\out`.

## f) Versionen
| Version | Inhalt | Ort |
|---|---|---|
| **V01** | F22 Final 14.12. früh (Spline-Kamera, Cycles) | `f22\_v1_final_1412\` (Skripte + Parameter), Video `f22\full\f22_cycles_final.mp4` |
| **V02** (aktuell stabil) | F22 v2 Final 14.12. 20:14 (Beat-Kamera K1 r7, K2 r4, K3 r4, Cycles, ohne Ton) | Skript-Snapshot `versions\Blender_Render_V02\` (43 Dateien), Bilder `tests\v2\final\frames`, Video `tests\v2\final\f22_v2_final_ohne_ton.mp4`, gepusht `nami-transfer\to-claude\2026-12-14_f22v2_final\` |
| V03 (in Arbeit, gestoppt) | Erste Kamera-Änderung B8/B9, nicht gerendert | `tests\k1r6\make_k1_v3wip.py`. `make_k1.py` ist wieder auf V02. |

Zusätzliche Sicherungen: `make_k1_v2final.py`, `make_k2_v2final.py`, `make_k3_v2final.py`, `make_k3_r1.py`, `make_k2_r1.py`.

**Hinweis Speicherplatz:** `f22\` ist ~23 GB und `tests\` ~20 GB, überwiegend Zwischenbilder. Nicht gelöscht; Aufräumen nur nach Freigabe.
