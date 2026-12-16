# Nami 3D – Runde 18 (15.12.2026)

Isoliert in `tests/nami3d/`. Sicherung in `rounds/r18/`: `nami_r18.blend`, Skripte, `c3/`, `prep_r18.json`, `run_r18.json`.

## Gesamt R18

| Rechnung | R17 | R18 |
|---|---|---|
| Aktuelle Regel | 6,1 | **6,1** |
| Alte S5-Regel | 7,6 | **7,6** |

| Punkt | R17 | **R18** |
|---|---|---|
| S1 | 10,0 | 10,0 |
| S2 | 9,2 | 9,2 |
| S3 | 9,9 | 9,9 |
| S4 | 8,2 | 8,2 |
| S5 | 6,1 | 6,1 |
| S6 | 10,0 | 10,0 |
| S7 | 9,0 | 9,0 |
| S8 | 8,5 | 8,5 |
| S9 | 8,5 | 8,5 |
| S10 | 8,9 | 8,9 |
| S11 | 8 | **8,5** |

**Die drei schwächsten Punkte:** S5 Profil (6,1), dann S4 (8,2), dann S8, S9 und S11 (je 8,5).

## Änderung: 3/4-Zeichnung trägt bis etwa 66°
- Bisher endete die 3/4-Zeichnung des Rigs bei etwa 52°. Zwischen 52° und dem Profil lag die Frontzeichnung schräg auf dem Kopf, dadurch war das Auge gestaucht und streifig.
- Jetzt reicht die 3/4-Zeichnung bis etwa 66° (`vp_out` 93).
- Neue Prüfansichten bei 50/55/60/64/67/70/75° (`extra_views` im Ortho-Durchlauf) zeigen den Übergang.
- Vergleich:
  - `uebergang_60_67grad_R17_R18.jpg`: oben R17, unten R18, jeweils 60° und 67°.
  - `orbit_R17_oben_R18_unten.jpg`: erstes Viertel des Orbits.
- Die Messpunkte S1–S10 sind unverändert. S11 steigt nach Urteil auf 8,5.

## Fehlversuche dieser Runde (nicht übernommen)
1. **Profilbild früher oder später einblenden** (`vps_lo`/`vps_hi` 24/20, 25/22, 32/28): Das Doppelauge bei 64–70° bleibt in allen Varianten gleich.
2. **Normalen-Schranke des Profilbilds aufheben** (`vps_n0`/`vps_n1` −1,6/−1,3): keine Änderung.
3. **Ohne Profilbild gerendert** (Diagnose): Das zweite Auge ist trotzdem da. Es kommt also nicht vom Profilbild. Vermutlich stammt es von der älteren Seitenprojektion, die nach Flächenneigung statt nach Blickwinkel überblendet.

## Was fehlt
- **S11:** Doppelauge bei 64–70° (Ursache eingegrenzt, nicht behoben); Blume bei 50–65° schmal.
- **S5:** ausgereizt (Entscheidung bei Maurice über den Prüfer).
- **S4:** 3/4-Kopf-IoU 0,873. Es fehlen die lange gezeichnete Schnauze und das größere Knick-Ohr der 3/4-Zeichnungen.
