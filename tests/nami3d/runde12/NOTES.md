# Nami 3D – Runde 12 (15.12.2026)

Isoliert in `tests/nami3d/`. Sicherung in `rounds/r12/`: `nami_r12.blend`, Skripte, `c3/`, `prep_r12.json`.

## Gesamt R12: **7,5 / 10** (R11: 7,5)

Die Gesamtnote ist der schwächste Einzelpunkt, weiter S5 Profil-Umriss.

| Punkt | R11 | R12 |
|---|---|---|
| S1 | 10,0 | 10,0 |
| S2 | 8,7 | 8,7 |
| S3 | 9,9 | 9,9 |
| S4 | 8,3 | 8,3 |
| S5 | 7,5 | 7,5 |
| S6 | 10,0 | 10,0 |
| S7 | 9,0 | 9,0 |
| S8 | 8 | 8 |
| S9 | 8 | 8 |
| S10 | 9,3 | 9,3 |
| S11 | 8 | 8 |

**Die drei schwächsten Punkte:** S5 Profil (7,5), dann S8, S9 und S11 (je 8).

## Änderungen und Gründe
1. **Profil-Mund:**
   - Der offene Mund mit Zunge aus der Seitenzeichnung sitzt jetzt an der Schnauze.
   - Er ist relativ zur Nase platziert und wie das Profil-Auge skaliert (0,86).
   - Vorher war die Profil-Schnauze stumm. Das ist im Orbit sichtbar (`orbit_kontaktbogen_R12.jpg`); der Umriss-Wert S5 ändert sich dadurch nicht.
2. **Blumenbereich:**
   - Beim Entfernen der gezeichneten Blume aus den Texturen wird nur noch oranges Fell als Ersatz genommen.
   - Vorher blieb ein heller Fleck aus Ohr-Innenseite und Glanz stehen. Er ist sichtbar weg, die Messwerte sind unverändert.

## Fehlversuche (dokumentiert)
- **Ohren einzeln in der Tiefe versetzt** (`fehlversuch_ohren_versetzt.jpg`).
  - Ziel: Im Profil sollen beide Ohren gestaffelt sichtbar sein wie in der Zeichnung.

    | Variante | S5 | S4 |
    |---|---|---|
    | rechtes Ohr 45 px nach vorn | 7,5 → 8,2 | 8,3 → 7,5 |
    | linkes Ohr 45 px nach vorn | 7,8 | 7,7 |

  - Netto kein Gewinn, und das Ohr steht anatomisch schief. Nicht übernommen.
  - Die gestaffelten Ohren der Profilzeichnung sind eine 2D-Konvention, die ein echter 3D-Kopf nicht gleichzeitig mit den 3/4-Ansichten erfüllen kann.
- **Blütenblätter gestaffelt bei kleinerer Blume:**
  - Die Blume kippte sichtbar zur Seite, und S7 fiel auf 2,2.
  - Nicht übernommen.

## Was fehlt
- **S5 Profil-Umriss 7,5:**
  - Die Profil-IoU misst gegen eine stehende Seitenzeichnung mit gestaffelten Ohren und längerer Schnauze.
  - Mit einem Kopf, der in Front, 3/4 und Rücken stimmt, ist sie nach den Tests bei etwa 0,83–0,85 gedeckelt.
  - Für 10 bräuchte es entweder eine Profilzeichnung im sitzenden Stil aus dem Rig oder eine Regeländerung (z. B. ohne Ohren messen: dann liegt S5 bei etwa 0,87).
- **S4 8,3:** Die 3/4-Köpfe des Rigs sind 2D-Verformungen. Die Wangenbüschel und das Klappohr ragen dort weiter heraus, als ein gedrehter 3D-Kopf es zeigt.
- **S2 8,7:** Die Blütenblätter sind nicht einzeln umrandet.
- **Rute hinten:** etwa 25 % seitlich.
