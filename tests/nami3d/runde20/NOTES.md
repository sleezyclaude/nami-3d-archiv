# Nami 3D – Runde 20 (15.12.2026)

Isoliert in `tests/nami3d/`. Sicherung in `rounds/r20/`: `nami_r20.blend`, Skripte, `c3/`, `prep_r20.json`, `run_r20.json`.

## Gesamt R20

| Rechnung | R19 | R20 |
|---|---|---|
| Aktuelle Regel | 6,2 | **6,2** |
| Alte S5-Regel | 7,6 | **7,6** |

| Punkt | R19 | **R20** |
|---|---|---|
| S1 | 10,0 | 10,0 |
| S2 | 9,2 | 9,2 |
| S3 | 9,9 | 9,9 |
| S4 | 8,2 | 8,2 |
| S5 | 6,2 | 6,2 |
| S6 | 10,0 | 10,0 |
| S7 | 9,0 | 9,0 |
| S8 | 8,5 | 8,5 |
| S9 | 8,5 | 8,5 |
| S10 | 8,9 | 8,9 |
| S11 | 8,5 | **8,7** |

**Die drei schwächsten Punkte:** S5 Profil (6,2), dann S4 (8,2), dann S8 und S9 (je 8,5).

## Änderung: klares Auge im ganzen Profil-Übergang
R19 hatte bei 64–70° ein weiches, blasses Auge ohne Kontur. R20 ändert drei Dinge:

- Die 3/4-Zeichnung trägt jetzt bis etwa 75° (`vp_out` 103).
- Fellfarbe ersetzt nur noch die schräg gesehene **Frontzeichnung** auf frontalen Flächen (`vps_killb`, ab etwa 58°). Die 3/4-Zeichnung darüber bleibt stehen.
- Das Profilbild blendet erst bei etwa 76–79° ein (`vps_lo`/`vps_hi` 14/11).

Ergebnis: Das Auge ist von 50° bis 75° gezeichnet, mit Kontur und Wimpern, und es gibt kein Doppelauge. Vergleich: `orbit_uebergang_R19_oben_R20_unten.jpg`, Spalten 3, 4 und 6.

**Rest:**
- bei etwa 65–73° kleine graue Doppel-Glanzpunkte, auf der Blumenseite etwas deutlicher
- Blume bei 50–65° schmal

## Fehlversuche dieser Runde (nicht übernommen)
1. **3/4-Zeichnung länger, aber Fellfarben-Ersatz wie R19 auf allen Zeichnungen** (`vk` 18/15 bzw. 14/11 mit `vp_out` 99/103): Das Auge erscheint bis etwa 70° doppelt, weil die Frontzeichnung noch durchscheint.

## Was fehlt
- **S11:** graue Doppel-Glanzpunkte bei 65–73°; Blume bei 50–65° schmal.
- **S5:** ausgereizt, Entscheidung bei Maurice.
- **S4:** 3/4-Kopf-IoU 0,873 (lange gezeichnete Schnauze, größeres Knick-Ohr).
- **S8 und S9:** Strich am Ohransatz, Fleckchen an den Beinoberseiten, rosa Saum der Blume.
