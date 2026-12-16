# Nami 3D – Runde 17 (15.12.2026)

Isoliert in `tests/nami3d/`. Sicherung in `rounds/r17/`: `nami_r17.blend`, Skripte, `c3/`, `prep_r17.json`, `run_r17.json`, `tail_r17.txt`.

## Gesamt R17

| Rechnung | R16 | R17 |
|---|---|---|
| Aktuelle Regel | 6,1 | **6,1** |
| Alte S5-Regel | 7,6 | **7,6** |

| Punkt | R16 | **R17** | Messwert R17 |
|---|---|---|---|
| S1 | 10,0 | 10,0 | IoU 0,988 (mit Rute 0,929) |
| S2 | 9,2 | 9,2 | |
| S3 | 9,9 | 9,9 | |
| S4 | 8,2 | 8,2 | |
| S5 | 6,1 | 6,1 | |
| S6 | 10,0 | 10,0 | IoU 0,955 → 0,961 |
| S7 | 9,0 | 9,0 | |
| S8 | 8 | **8,5** | |
| S9 | 8,5 | 8,5 | |
| S10 | 8,9 | 8,9 | |
| S11 | 8 | 8 | |

**Die drei schwächsten Punkte:** S5 Profil (6,1), dann S11 (8), dann S4 (8,2).

## Änderung: Rute von hinten mittiger
- Der Rutenkringel ist um 50 px zur Körpermitte verschoben. Der untere Bogen sitzt nur 20 px versetzt und 25 px tiefer.
- Von hinten sitzt die Rute jetzt fast mittig: etwa 10 % statt 25 % seitlich, die cremefarbene Unterseite ist sichtbar. Im Profil steht sie weiter hoch und buschig.
- Vergleich: `rute_zeichnung_R16_R17.jpg` zeigt oben die Zeichnungen, dann R16, dann R17.

**Offener Widerspruch in den Zeichnungen.**
- Die Frontzeichnung zeigt einen großen Rutenbausch seitlich neben der Hüfte, die Rückenzeichnung einen mittigen Kringel.
- Eine einzige 3D-Rute kann nicht beides zugleich. Vorn bleibt nur ein kleiner Bausch an der rechten Hüfte.
- Eine blickabhängige Verschiebung wäre möglich. Ich habe sie verworfen, weil die Rute in 3/4 sonst sichtbar vom Körper abstehen würde (Aufkleber-Wirkung).

## Fehlversuche dieser Runde (nicht übernommen)
1. **Größere Profil-Gesichtsfläche aus der Zeichnung** (`sf_down` 150/200, `sf_back` 220/300): S5 6,1 bzw. 6,0, kein Gewinn.
2. **Längere Schnauze für die 3/4-Silhouetten** (`snout` 140/170):
   - S4 8,0 bzw. 7,7.
   - S5 3,5 bzw. 0, Augen- und Nasen-Check nicht bestanden.
   - Die lange Schnauze der 3/4-Zeichnungen ist ein 2D-Kniff des Rigs, den die feste Kopfform nicht nachbilden kann, ohne Profil und Front zu verlieren.
3. **Rute nur 30 px verschoben:** Rücken weniger mittig.
4. **Rute 50 px verschoben, gleichmäßig:** Der vordere Bausch verschwindet ganz.

## Was fehlt
- **S5 (SSIM σ3 0,73):** Mit der aktuellen Kopfform ausgereizt. Sechs Ansätze in R15–R17 haben nichts gebracht oder geschadet. Für mehr müsste die Profilform des Kopfes vom Front-Kopf abweichen, und die Front hat Vorrang.
- **S4 (Kopf-IoU 3/4 0,873):** Verlust an der langen gezeichneten Schnauze und am größeren Knick-Ohr der 3/4-Zeichnungen.
- **S11:** Blume bei 50–65° schmal; Auge bei 60–70° kurz gestaucht.
