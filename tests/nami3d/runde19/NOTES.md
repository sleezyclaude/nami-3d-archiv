# Nami 3D – Runde 19 (15.12.2026)

Isoliert in `tests/nami3d/`. Sicherung in `rounds/r19/`: `nami_r19.blend`, Skripte, `c3/`, `prep_r19.json`, `run_r19.json`.

## Gesamt R19

| Rechnung | R18 | R19 |
|---|---|---|
| Aktuelle Regel | 6,1 | **6,2** |
| Alte S5-Regel | 7,6 | **7,6** |

| Punkt | R18 | **R19** |
|---|---|---|
| S1 | 10,0 | 10,0 |
| S2 | 9,2 | 9,2 |
| S3 | 9,9 | 9,9 |
| S4 | 8,2 | 8,2 |
| S5 | 6,1 | **6,2** (SSIM σ3 0,737) |
| S6 | 10,0 | 10,0 |
| S7 | 9,0 | 9,0 |
| S8 | 8,5 | 8,5 |
| S9 | 8,5 | 8,5 |
| S10 | 8,9 | 8,9 |
| S11 | 8,5 | 8,5 |

**Die drei schwächsten Punkte:** S5 Profil (6,2), dann S4 (8,2), dann S8, S9 und S11 (je 8,5).

## Änderung: kein Doppelauge mehr bei 64–70°
**Ursache.** Im Übergang zum Profil sah man zugleich zwei Augen:
- die stark schräg gesehene Front- bzw. 3/4-Zeichnung auf den frontalen Flächen,
- das Profilauge auf den Seitenflächen.

**Lösung.**
- Ab etwa 65° ersetzt Fellfarbe die Zeichnung auf den frontalen Flächen (`vps_kill`, Blickwinkel 65°–68°).
- Das Profilbild blendet im selben Fenster ein (`vps_lo`/`vps_hi` 25/22).
- Vergleich `orbit_uebergang_R18_oben_R19_unten.jpg`: In Spalte 3 und 4 hat R18 zwei Augen, R19 eines.

**Ehrlicher Nachteil.** Bei 64–70° ist das eine Auge weich und blass, ohne Kontur. Das betrifft etwa 6° des Orbits. S11 bleibt deshalb bei 8,5.

**Nebeneffekt.** Das Profil von der Blumenseite wird minimal sauberer: S5 SSIM σ3 0,732 → 0,737.

## Fehlversuche dieser Runde (nicht übernommen)
1. **Alte Seitenprojektion abgeschaltet** (`sg0`/`sg1` 5/6, Diagnose): keine Änderung. Damit ist auch die Vermutung aus R18 widerlegt.
2. **Normalen-Schranke des Profilbilds aufgehoben** (zusätzlich zu R19): keine Änderung.
3. **Profilbild früher einblenden** (ab 50° bzw. 45°, mit früherem Fellfarben-Ersatz): Das Auge ist zwischen 55° und 70° ganz blass. Schlechter als R19.

## Erkenntnis für die nächste Runde
Das Profilbild erscheint erst nahe 90° wirklich deckend, obwohl die Blickwinkel-Schranke ab 68° voll offen ist. Wahrscheinlich trifft die Projektion entlang x bei 64–75° auf Flächen, deren Tiefe nicht zur Augenposition der Profilzeichnung passt. Ein sauberes Auge im ganzen Übergang braucht vermutlich eine eigene, schräge Augen-Projektion für etwa 65–75° (wie die 3/4-Zeichnungen).

## Was fehlt
- **S11:** blasses Auge bei 64–70°; Blume bei 50–65° schmal.
- **S5:** ausgereizt, Entscheidung über den Prüfer bei Maurice.
- **S4:** 3/4-Kopf-IoU 0,873 (gezeichnete lange Schnauze, größeres Knick-Ohr).
