# Priorisierter Verbesserungsplan (Vorschlag, wartet auf Maurices Freigabe)

Grundsatz: Jeder Schritt bekommt zuerst einen **kleinen Test**, mit identischer Kamera und identischem Licht vorher/nachher, als Eevee-Einzelbilder. Erst danach kommt er in die Folge. Cycles erst ganz am Ende, einmal.

## Stufe 1: Fehler, die Retention kosten (F22 v3)
1. Helligkeit (Q1): `look_grade.py` für die ganze Folge, Belichtung pro Einstellung geglättet. Weniger Fill in der Lichtung.
2. Nami beim Reden groß genug (Q2): B8/B9, D1, G1/G2 enger; Ziel gemessene Box ≥ 0,15, besser 0,25.
3. Anschnitt 17 s (Q4) und Bild 22,6 s (Q3) reparieren.
4. Tür-Stelle ohne Rückenansicht (Q5): Profil seitlich-vorn, warmes Türlicht auf ihrem Gesicht und dem Boden.
5. Ein Wischer (Q6/Q7): Posenwechsel hinter dem Korbrand verstecken.
6. Ende als Loop (Q8): Punch-in auf ihr Gesicht, Close-up-Größe.
7. Nebelband (Q9) weicher und dunkler.
8. Hook-Sprites (Q15) einbauen, sobald der Koordinator sie liefert.

## Stufe 2: Wertigkeit der Welt (Test zuerst)
9. Texturtest Schlafzimmer (Q13): 4–6 CC0-Materialien (Holzboden, Bettrahmen-Holz, Wandputz, Bettwäsche-Stoff, Teppich). Vergleichsbild aus identischer Kamera, Renderzeit messen.
10. Nacht-HDRI für Licht und Himmel hinter dem Fenster (Poly Haven, Nacht-Kategorie) statt des einfarbigen Himmels.
11. 1–2 Möbel-Modelle testen (Nachttisch, Stuhl), nur wenn Stil und Polygonzahl passen.

## Stufe 3: Figuren
12. Wölfe mit eigenem Gesicht (Sprites; Q10).
13. Menschen: bessere Körperkarten und größeres Framing (Q12).
14. Nami räumlicher: Test bessere Normal- und Tiefen-Maps + Volumen-Displace (V3). Kein 3D-Modell ohne Stiltest.

## Stufe 4: Wissen sichern
15. Bewährte Kamerabewegungen als Presets nach `library\CameraPresets`. Nur die bestätigten: Rückfahrt r5, Reißschwenk r3, Fenster-Durchflug, Wächter-Push.
16. Nach jeder Stufe: CHANGELOG, LESSONS_LEARNED, PRODUCTION_BIBLE und QUALITY_CONTROL aktualisieren.

## Asset-Vorschläge (alle CC0, ohne Login)
| Bedarf | Quelle | Kandidaten (vor dem Laden prüfen) |
|---|---|---|
| Holzboden | Poly Haven / ambientCG | z. B. "wood_floor" bzw. "WoodFloor0xx" (2k reicht) |
| Bettrahmen / Möbelholz | ambientCG | "Wood0xx" dunkel |
| Wandputz | Poly Haven / ambientCG | "plaster"/"PaintedPlaster0xx" |
| Bettwäsche / Decke | ambientCG | "Fabric0xx" (Leinen/Baumwolle) |
| Teppich | ambientCG | "Carpet0xx" |
| Nachttisch, Stuhl | Poly Haven | ClassicNightstand_01, WoodenChair_01 |
| Nacht-HDRI | Poly Haven | z. B. dikhololo_night, blue_lagoon_night (Himmel hinter dem Fenster, schwaches Licht) |
| Lichtung | Poly Haven / ambientCG | Gras-/Erdtextur, Fels-Modelle (rock_moss_set), falls Stil passt |

**BlenderKit:** braucht Add-on + Konto. Nach den Hausregeln installiere ich kein Add-on. Wenn Maurice es will, müsste er Add-on und Konto selbst einrichten.
**Sketchfab:** Downloads brauchen einen API-Token. Den müsste Maurice selbst erzeugen.
