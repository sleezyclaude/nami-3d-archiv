# ASSET LIBRARY – Projekt B (Blender 3D)
Jedes externe Asset wird hier eingetragen, BEVOR es in einer Szene benutzt wird. Lizenztexte als Kopie in `library/_licenses/`.
Download-Freigabe: Maurice 14.12. 23:43 für alle angefragten Domains (ohne Rückfrage). **Praktisch nutzbar ohne Maurices Einrichtung: Poly Haven, ambientCG.** Nicht nutzbar ohne ihn (getestet 14.12.): BlenderKit (Suche ohne Login ok, Download braucht Add-on + Konto/API-Key), Sketchfab (Download-API ohne Token = HTTP 401). Fab: nicht getestet. Die Cloud selbst bekommt auf allen Asset-Seiten 403, Downloads laufen über den PC. Ablage PC: `Nami-Blender\assets\ASSETS.csv` (Kopfzeile angelegt), `Nami-Blender\library\` (13 Ordner + `_licenses`). Regeln: CC0 bevorzugt, CC-BY nur mit Namensnennung, keine Logins durch Claude, keine ausführbaren Dateien/Add-ons, .blend nur mit `--disable-autoexec`.

## Prüfkriterien vor Einsatz
Lizenz · Geometrie (sauber, keine Löcher) · Polygonzahl (Möbel < 50k, Requisiten < 20k) · Texturauflösung (2k Standard, 4k nur Nahaufnahme) · UV-Mapping · Material-Kompatibilität (Principled BSDF, passt zum Nacht-Look) · Maßstab (Meter, Bett ~2 m) · Rig (falls Figur) · Renderzeit (Eevee-Test < +20 %).

## Ordnerstruktur (Cloud `library/`, PC `Nami-Blender\library\`)
Characters/Nami · Characters/Humans · Characters/Antagonists · Characters/Wolves · Environments · Furniture · Props · Materials · Textures · HDRIs · VFX · CameraPresets · AnimationPresets · _licenses

## Eigene Basis-Assets (V2, freigegeben)
| Name | Ordner | Quelle | Verwendung | Qualität | Einschränkungen |
|---|---|---|---|---|---|
| Nami-Sprites F22 (1111 + norm/ao/depth) | Characters/Nami | eigenes Rig `lib/dog_dev.ts`, Export `pipeline/sprites/` | F22 | gut | nur frontal/Profil |
| Tiefenkarte v2 | Characters/Nami | `maps.py` DEPTH=1 | alle Karten | gut | Rückenansicht flach |
| Wolf Wächter (sit, alert, look, blink, side) + Schlaf a/b | Characters/Wolves | `src_1412/wolf2.ts` | F22 Lichtung | mittel | Gesicht = Nami in Grau |
| Schläfer-Oberkörper du a–c, er a/b/c | Characters/Humans | `src_1412/hum2.ts` | F22 Bett | schwach | puppenhaft, Köpfe flach |
| Schlafzimmer, Lichtung, Körbchen | Environments | PC world_bedroom.py / world_clearing.py | F22 | mittel | prozedural, leer |
| Beat-Kamera | CameraPresets | PC camera_beats.py | F22 | gut | siehe Presets |
| Look-Grade | Materials/VFX | PC look_grade.py | Test | experimentell | Pumpen ungeprüft |

## Kamera-Presets (nur bestätigte)
| Preset | Beschreibung | Werte | Bestätigt |
|---|---|---|---|
| reveal_pullback | nah auf Nami → Rückfahrt enthüllt Raum | 0–3,9 s, v0 0,6, Azimut konstant, Höhe ~10°, 27→28 mm, Box 0,63→0,15 | K1 R5 |
| window_flythrough | durchs Fenster in die Außenszene | Reißschwenk 4,3–5,0 s, Fenster ab 4,6 im Bild, Belichtung +0,35 im Schwenk | K1 R3 |
| event_push_bump | Push-Ruck auf Ereignis | +2–2,5 % in 0,2 s | K1 R2, K2 R2 |
| match_return | Rückkehr nach Match in neuem Winkel | tiefer, Azimut ~16°, Box 0,23 | K1 R3 |
| crane_continue | Kran aus Endbild in nächsten Abschnitt | Pixeldifferenz an der Naht ≤ 2 | K2 R1 |

## Externe Assets
| Name | Quelle | Link | Lizenz | Zweck | Szene | Anpassungen | Qualität | Einschränkungen |
|---|---|---|---|---|---|---|---|---|
| (noch keine) | | | | | | | | |
