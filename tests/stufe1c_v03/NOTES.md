# Stufe 1c: Lichtung zurück zur Nacht (15.12.2026)

Auftrag kam als Koordinator-Notiz. c8 aus Stufe 1b war zu weit gegangen: grauweißer Himmel, Gras weißlich, das Bild las sich wie ein nebliger Tag.

Ziel:
- Himmel dunkel und satt blau, mit Sternen.
- Helligkeit nur über Mond-Kantenlicht und eine Mondlicht-Insel.
- Wölfe grau mit gelben Augen.
- Mittelwert V 35–42, dunkelste 5 % ≥ 8.

Das sind nur Standbilder (Bilder 170, 200, 230, 260 der Lichtung). Das Video ist **noch nicht** neu gerendert.

## Ergebnis (`lichtung_c0_c8_n8.jpg`)
| Variante | V | dunkelste 5 % | Sättigung | Urteil |
|---|---|---|---|---|
| c0 (V03) | 23,0 | 2,1 | 89 | zu dunkel, Gras türkis |
| c8 (V03b) | 43,7 | 9,5 | 53 | Messwert gut, Bild liest sich als nebliger Tag |
| **n8 (neu)** | **43,3** | **8,4** | 84 | Nacht: dunkelblauer Himmel, Sterne, Wölfe grau-blau mit gelben Augen |

**Ehrlich:**
- V liegt mit 43,3 noch knapp über dem Ziel 42. Belichtung 1,3 statt 1,4 würde das korrigieren; nicht getestet.
- Hinter dem Rudel bleibt ein heller Grasstreifen (vom Mond gestreift). Er ist nicht mehr türkis, aber kühl-hell.
- Die Sterne stehen nur im Himmelsbereich hinter dem Rudel (die Sternobjekte waren schon in der Szene angelegt). Bei Bild 170 sind keine im Bild.

## Was geändert wurde
Alles neue Parameter. Ohne sie bleibt V03b unverändert.

- **Sterne:** `star_k` (Größe) und `star_e` (Leuchtkraft) in `world_clearing.py`. n8: 2,2 und 14.
- **Mondlicht-Insel:** `moon_pool` in `f22_render.py`, ein weicher Spot von oben auf die Lichtungsmitte (7 / 0,9), 9000 W, Kegel 20°.
- **Himmel:** satt blau, `sky_c0` [0,020, 0,045, 0,130], `sky_c1` [0,004, 0,010, 0,034], `sky_str` 1,8. Der höhere Wert hebt auch die Schatten an, für dunkel5 ≥ 8.
- **Mond:** kühl [0,78, 0,85, 1,0], Stärke 5.
- **Kantenlicht** (`rim_w`): 1200.
- **Belichtung:** 1,4.
- **Gras/Boden:** dunkel-blaugrau, Gras #1a2632 / #26364a, Boden #212d38 / #2c3a46.
- **Bodennebel:** aus.
- **Wölfe:** `wolf_emit` 0,12.
- **Nicht benutzt:** Der Schalter `stars` (Voronoi-Sterne im Welt-Shader) ist in `f22_render.py` eingebaut, war aber im Bild nicht sichtbar. In n8 nicht verwendet. Siehe "Gescheitert".

## Gescheitert und gelernt
- **n1–n6:** Ein stärkeres Kantenlicht (`rim_w` 2000–6000) machte die Bäume und den hinteren Grasstreifen schneeweiß. Kantenlicht trifft nicht nur die Wölfe. Ein schwächerer Mond allein half nicht.
- **Voronoi-Sterne im Welt-Shader** (`stars`): unsichtbar, auch bei Stärke 200. Wahrscheinlich passen die Koordinaten nicht (Ursache nicht geklärt). Die vorhandenen Sternobjekte zu vergrößern funktioniert.
- **Lehre:** Neben dem Messwert immer im Bild prüfen, ob es nach Tageszeit aussieht (A10).

## Nächster Schritt (nach Freigabe)
Lichtung 118–267 mit n8 rendern, Belichtung 1,3, dann `f22_combine` und den Vorher|Nachher-Clip.

## Sicherung
- Vorige Fassungen: `k1/pipeline/f22_render_v3b.py`, `world_clearing_v3b.py`
- Stand: `versions/Blender_Render_V03c_wip/`
- Skripte: `scripts/` (`v3c_test.ps1`, `n8_parameter.txt`, `messung_lichtung.py`)
