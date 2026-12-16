# PROJEKT B – Blender 3D / neue Produktionsgeneration (ab 14.12.2026)

Komplett getrennt von **Projekt A** (Nami 2D: Folgen 1–20 und die laufende 2D-Produktion in `videos/`, `studio/`).
Regeln (Maurice, Master-Prompt 14.12.):
- Hier liegt ALLES, was Blender, 3D, 2,5D, Kamera-Experimente und Renders betrifft. Nichts davon wandert nach Projekt A.
- Projekt A wird von hier aus nie gelesen oder geändert. Was Projekt B aus A braucht, ist hier als Kopie abgelegt.
- Keine automatische Umstellung auf 3D. Projekt B ist Testgeneration, bis Maurice entscheidet.

## Ordner
| Ordner | Inhalt |
|---|---|
| `lib/` | eigene Kopie des Nami-Rigs (dog_dev.ts, toon.ts, continuity.ts), Stand 14.12. Änderungen nur hier, nie in studio/lib. |
| `pipeline/sprites/` | Sprite-Export für Blender (export_f22full.ts, run.cjs, maps.py, build_*.sh) |
| `pipeline/f22/` | F22-Daten: Stimme, Spec, Wölfe, Menschen, `post/` (Ton, Untertitel, Fertigstellung), `src_1412/` |
| `pipeline/nami_pipeline/`, `pipeline/shots/` | Garten-Test-Pipeline (render_shot.py u. a.) |
| `tests/` | Testrenders, Vorschauen, Transfer-Pakete |
| `episodes/f22/` | fertige Blender-F22 (Version 1, 14.12.) + Texte |
| `reference/ricks-clips/` | Kino-Referenz (Kopie) |
| `post/assets/` | Kopien aus der 2D-Produktion, die die Post braucht (dsp.py, paw_pool.npy, captions.py, Musik A1) |
| `analysis/` | Vergleich Rick vs. unser Render (ab 14.12.) |

Auf Maurices PC: `C:\Users\mauri\Desktop\Claude\Nami-Blender` (nur Projekt B). Transfer: Repo `nami-transfer` (nur Projekt B).
Sicherung vor der Trennung: `backups/vor_trennung_1412_studio-blender.tgz` (ohne mp4).

## Dokumentation (Master-Direktive 14.12. 23:44)
**Master-Kopie = dieser Ordner (Cloud).** Der PC hält eine Spiegelkopie über das Repo `nami-transfer` (to-pc/docs/). Bei Abweichung gilt die Cloud-Fassung; PC-Erkenntnisse werden hier eingepflegt.
| Datei | Zweck |
|---|---|
| PRODUCTION_BIBLE.md | Produktionshandbuch (Regeln mit Status REGEL/EXPERIMENT/OFFEN) |
| CHANGELOG.md | jede Änderung konkret mit Werten, Vorher/Nachher |
| LESSONS_LEARNED.md | bewährt / experimentell / Vermutung + gescheiterte Ansätze |
| ASSET_LIBRARY.md | eigene + externe Assets, Lizenz, Kamera-Presets |
| QUALITY_CONTROL.md | Checkliste + Fehlerliste mit Priorität und Status |
| BESTAND_PC.md, BIBLIOTHEKEN.md, VERBESSERUNGSPLAN.md | Bestandsaufnahme PC 14.12., Bibliotheks-Test, priorisierter Plan |
| library/ | eigene Bibliothek (14 Ordner), PC-Gegenstück Nami-Blender\library\ |
| docs_pc_snapshot_1412/ | erste PC-Fassung der Dokumente (zusammengeführt) |
Versionen: V01 = F22 Final 14.12. früh, **V02 = F22 v2 Final 14.12. 20:14 (aktuell stabil)**, V03 = in Planung.
