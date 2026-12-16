# Stufe 1b, F22 V03b (Eevee-Vorschau), 15.12.2026

Auftrag: Stufe 1 abschließen. Die Punkte kommen aus der Koordinator-Notiz nach Maurices Freigabe vom 14.12.
Keine Endproduktion, keine Downloads, kein Cycles-Final.

**Sicherung:** V03 bleibt unverändert in `versions\Blender_Render_V03_wip\`. Der neue Stand liegt in `versions\Blender_Render_V03b_wip\`.
Die vorigen Fassungen der geänderten Dateien liegen daneben:
- `world_clearing_v2final.py`
- `world_bedroom_v2final.py`
- `f22_render_v2final.py`
- `make_k3_v3a.py`

Neue Parameter haben Standardwerte, mit denen V02 und V03 unverändert reproduzierbar bleiben.

"Vorher" ist die V03-Vorschau. Die Lichtung 5–8 s hatte in V03 noch keine Bilder; dort ist "Vorher" deshalb V02 (im Video so beschriftet).
Alle Werte sind HSV, gemessen bei 270×480.

## Messtabelle (`messtabelle.csv`)
| Abschnitt | V vorher → nachher | dunkelste 5 % | Sättigung | min. V | Nami-Höhe (min–Median, proj.) | V an Schnitten |
|---|---|---|---|---|---|---|
| A Hook 0–4,9 s | 52,7 → **47,8** | 17,9 → 14,4 | 43,7 → 49,5 | 41,2 | 0,33–0,50 | – |
| L Lichtung 5–9,3 s | 27,8 → **43,9** | 2,9 → 10,6 | 84,3 → **52,9** | 36,7 | 0,43–0,46 | 48,1 |
| B Dialog 9,3–13,4 s | 52,5 → 51,4 | 20,2 → 19,8 | 37,1 → 39,6 | 47,5 | 0,39–0,43 | – |
| D Korb/Tür 24,2–30,3 s | 42,3 → 38,7 | 15,0 → 13,5 | 37,4 → 40,6 | 36,4 | 0,19–0,33 | 37,8 |
| E Ende 29,5–33,6 s | 46,0 → 44,1 | 15,9 → 15,2 | 39,0 → 41,2 | 37,6 | 0,32–0,41 | 37,6 |

## 1. Hook-Helligkeit (Ziel V ≤ 48)
- **Was:** Neuer Parameter `bedAExtra` in `run_k1.ps1`, der nur für Bett-Weg A gilt (0–5,4 s). Dort Belichtung 0,5 → 0,3. Der Rest von K1 bleibt bei 0,5.
- **Ergebnis:** V 52,7 → 47,8, im Ziel.
- **Getestet:** 0,4 ergab bei 4 Testbildern V 49,3 (knapp darüber). Deshalb 0,3.

## 2. Lichtung 5–9,3 s
- **Ursache der türkisen "Nebelkante" (Q13):** Es ist kein Nebel. Rotes Testbild `cd`: Boden rot, Gras grün. Die Kante ist das Gras (Spitzenfarbe #5f9180), von der Seite im Mondlicht gesehen. Der Bodennebel `gfog` war nur ein Teil davon.
- **Was:**
  - Gras und Boden entsättigt: Gras #18222a → #344650, Boden #28333a / #36444a.
  - Bodennebel aus (`gfog` 0).
  - Himmel entsättigt: `sky_c0` [0,06, 0,07, 0,095], `sky_c1` [0,016, 0,019, 0,03], `sky_str` 2,6.
  - Mond heller und kühler-neutral: [0,85, 0,88, 1,0], Stärke 5,5.
  - Wölfe: `wolf_emit` 0,15.
  - Belichtung 2,1, nur für die Lichtung.
- **Neue Parameter:** `ground_c`, `grass_c` (`world_clearing.py`); `sky_c0`, `sky_c1`, `moon_over` (`f22_render.py`).
- **Ergebnis:** V 27,8 → 43,9 (Ziel 40–48). Sättigung 84 → 53: das Türkis ist weg. Die Wölfe sind grau statt hellblau.
- **Getestete Varianten** (Bilder 170, 200, 230, 260, Mittelwerte):

  | Variante | Änderung | V | Sättigung | Urteil |
  |---|---|---|---|---|
  | c0 | V03 | 23,0 | 89,1 | zu dunkel, türkis |
  | c1/c2 | nur Licht und Belichtung | 30,4 / 35,4 | 89 / 92 | Türkis bleibt |
  | c3/c4 | Boden/Gras entsättigt | 31,5 / 37,7 | 88 | Himmel bleibt knallblau |
  | c5 | Grasspitzen dunkler | 36,2 | 88,5 | Kante gedämpft |
  | c6/c7 | Himmel und Mond entsättigt | 31,6 / 34,3 | 67 / 57 | zu dunkel |
  | **c8, gewählt** | c7 + Belichtung 2,1, Himmel 2,6 | **43,7** | **52,7** | im Ziel |

- **Ehrlich:**
  - Der Himmel wirkt am Anfang der Lichtung (5–6 s) blass-grau, fast wie Dämmerung statt Nacht.
  - Eine hellere Grasfläche bleibt am Horizont sichtbar, aber nicht mehr türkis.
  - Hier sollte Maurice entscheiden, ob er mehr Nachtblau will (z. B. `sky_c0` blauer und Belichtung 1,8).

## 3. Laser-Sichtlinie 10–12 s
- **Was:** Neuer Schalter `sight_c_off` in `f22_fx.py`, Standard aus, also bleibt V03 reproduzierbar. In V03b ist die Linie aus.
- **Was stattdessen erzählt:** Der warme Türspalt, Namis Blick zur Tür und das Spitzlicht auf ihrem Gesicht (`light_keys` aus V03).
- **Ergebnis:** Kein Strich mehr im Bild (Kontaktbogen Zeile 3).

## 4. Korbrand im Vordergrund
- **Was:** Die Kamera im Korb (G0–H1) ist weiter weg und hat eine längere Linse.
  - G0: p [−1,00, −2,92, 0,74], 38 mm.
  - G1/G2/G3/H1: p ≈ [−0,88, −2,66, 0,66], Blick z 0,31, 48–52 mm.
- **Ergebnis:** Der Korbrand füllt nicht mehr die untere Bildhälfte, sondern etwa das untere Viertel. Nami bleibt gleich groß.
- **Ehrlich:** Direkt nach dem Schnitt (24,7 s) ist Nami klein (proj. 0,19), bis der Push greift.

## 5. Bettdecke
- **Was:** Die Bettdecke war hellblau-kühl (#d6e3ea). Sie ist jetzt Nachtblau, #8f9fb4 / #a3b2c4 (`duvet_c` in `world_bedroom.py`).

## 6. Cycles-Kontrolle (`cycles/eevee_vs_cycles.jpg`, `.csv`)
Sechs Einzelbilder mit gleichen Parametern, Cycles mit 64 Samples:

| Bild | V Eevee | V Cycles | Sättigung Eevee / Cycles |
|---|---|---|---|
| Hook 0,63 s | 49,6 | 37,6 | 54 / 39 |
| Lichtung 6,63 s | 39,2 | 48,7 | 61 / 49 |
| Dialog 12,3 s | 54,5 | 51,0 | 34 / 43 |
| Sprung 22,6 s | 40,1 | 30,3 | 45 / 51 |
| Korb/Tür 29,3 s | 39,5 | 30,4 | 39 / 58 |
| Ende 32,0 s | 46,9 | 34,8 | 43 / 46 |

- **Ergebnis:** Cycles ist im Zimmer etwa 10 V dunkler, in der Lichtung etwa 10 V heller.
- **Für das Final:** Belichtung im Zimmer rund +0,4 bis +0,5 (mit 2 Testbildern prüfen), Lichtung rund −0,3.
- **Lesson:** Eevee-Werte sind nicht 1:1 auf Cycles übertragbar. Vor jedem Final 6 Cycles-Testbilder messen.

## Lessons (für LESSONS_LEARNED)
- Eine "Nebelkante" kann Geometrie sein. Erst mit Falschfarben isolieren (Boden rot, Gras grün), dann korrigieren.
- Sichtlinien als leuchtende Linie lesen sich als Laser. Gerichtetes Licht ins Gesicht und der Blick tragen die Aussage besser.
- Statt näherer Weitwinkel-Kamera: weiter weg mit längerer Linse. Das verkleinert Vordergrund-Ränder bei gleicher Figurgröße.

## Dateien
- 5 × `*_vorher_nachher.mp4` (mit Ton)
- `kontaktbogen_vorher_nachher.jpg`
- `messtabelle.csv`
- `cycles/`
- `lichtung_test_*.jpg`
- `scripts/`
