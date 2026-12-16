# CHANGELOG: Projekt B

Format je Eintrag: Version/Datum, Komponente, Problem, Ursache, Änderung, Technik, Vorher/Nachher, Bewertung, Rest-Probleme.
Einträge vor dem 14.12.2026, 23:00 sind aus Protokollen und Skripten rekonstruiert.

---
## V02-r1 bis V02 Final, 14.12.2026: F22 "Fußende"

### K1 r4/r5: Kamerafahrt am Anfang (0–4,3 s)
- **Problem:** Maurice: "Sekunde 0:02, die Kamerafahrt ist nicht gut."
- **Ursache:** r3 hatte einen Dolly-Zoom (Brennweite 26→45) plus Achse, bei der "du" hinter Nami verdeckt war. Der Fluss zerfiel in Zoom-Phasen, die Bewegung wirkte wie Vertigo-Pumpen.
- **Änderung:**
  - B1 pull 0–3,9 s, v0 0,6: p [0,187,−0,553,0,99] → [0,41,−1,50,1,15]; Blick [−0,20,1,10,0,92] → [0,10,0,90,0,80]; Brennweite 27→28.
  - B1h drift 3,9–4,3 s.
  - Kamera-x gespiegelt, damit "du" sichtbar ist.
- **Technik:** camera_beats pull mit smoothstep-Rampe, minimale Brennweitenänderung.
- **Vorher/Nachher (Fluss, 0–4,3 s):** r5 Tempo 0,109, Ruck-Median 1,20, 0 Richtungswechsel, 1 Bewegungsidee.
- **Bewertung:** vom Koordinator angenommen und eingefroren.
- **Rest:** Tempo unter dem Rick-Median (0,192).

### K2 r2/r3: Röntgenblick, Prüf-Pings, Ohren
- **Änderung:**
  - X-Ray-Deckkraft aus (R−B) per MapRange: Schale 0,45, Gehirn 0,95, multipliziert mit Namis Sprite-Alpha (Silhouetten-Clip).
  - check_pings als SPOT-Lichter mit Ziel (Tür, Fenster, Partner).
  - ear_waves; dissolve_long 3.
- **Fehler unterwegs:** leeres `else:` nach dem Einfügen (IndentationError), behoben.
- **Bewertung:** Mund unter dem Röntgen sichtbar, aber gedimmt.

### K3 r1–r4: Körbchen-Teil (25–37 s)
- **Problem:** Die Sichtlinie G (26–29 s) war ein senkrechter "Laser", Tür und Nami nicht zusammen im Bild. Tempo zu ruhig.
- **Ursache:** Die Kamera stand auf der −x-Seite, die Tür lag hinter der Kamera bzw. über ihr.
- **Änderung:**
  - G1 push 25,0–26,84 bis p [0,80,−1,80,0,48], Brennweite 18.
  - G2 track bis [0,76,−1,72,0,47].
  - G3 push bis [0,58,−2,02,0,50], Blick [−0,02,−1,20,0,28], Brennweite 27: Bogen zurück auf die Gesichtsseite.
  - H3 push bis [0,14,−2,48,0,56], Brennweite 28.
- **Vorher/Nachher:** Tür und Nami zusammen im Bild (Tür x 0,09 vs. Nami −0,30 bei 26,84 s); G3-Box 0,17 → 0,22.
- **Bewertung:** G mit Schulterblick vom Koordinator akzeptiert.
- **Rest:** Nami ~1,5 s von hinten, flache Karte schräg (Papier-Look). G1/G2-Box nur 0,07–0,10.

### Masken-Pass + gemessene nami_bbox.json
- **Problem:** nami_bbox.json war versetzt und zu klein; Bild 980 fehlte.
- **Ursache:** Die Box kam aus projizierten Kartenecken. Die Karte hat transparente Ränder, Verdeckungen wurden ignoriert.
- **Änderung:**
  - `P["mask_pass"]` ersetzt den Compositor-Ausgang durch die Cryptomatte-Matte von nami_card + ov_*.
  - `v2_bbox.py` misst die Box aus Alpha > 127, gespiegelt wie das Video.
- **Vorher/Nachher:** 10 Stichbilder mit eingezeichneter Box passen exakt (`docs\vergleiche`); 974 von 1111 Bildern sichtbar.
- **Bewertung:** Coordinator: "kein Untertitel liegt mehr auf Nami".

### B9/D1 Kran im Bogen
- **Problem:** tempo_mittel 0,121 < Rick-Minimum 0,128.
- **Änderung:**
  - B9 bend [0,90,0,35,0,35].
  - D1 bend [0,35,−0,15,0,20].
  - Übergaben unverändert.
- **Vorher/Nachher:** analytisch B9 0,13 → 0,20, D1 0,17 → 0,19. Gemessen gesamt 0,121 → 0,120.
- **Bewertung:** kaum Wirkung. Der Fluss misst in dunklen, texturarmen Bildern zu wenig (9–31 s: 0,02–0,06 pro Sekunde).
- **Rest:** Ziel 0,128 nicht erreicht. Versuchte Alternative: B9 mit v1 = 1 (weiterfahren in den Schnitt) erzeugte einen Richtungsknick am Übergang und wurde verworfen.

### V02 Cycles-Final (20:14)
- **Technik:** 1080×1920, 64 Samples, Motion Blur 0,4 nur für die Welt (`nami_mblur_off`), 5,6 h.
- **Fehler im Ablauf:** Ein zweiter, parallel gestarteter Ablauf encodierte zunächst eine unvollständige Fassung (759 Bilder). Die korrekte Fassung (1111 Bilder) wurde danach geschrieben und mit ffprobe geprüft. Der Push kam verspätet.
- **Selbstbewertung:** 5/10 (Details in QUALITY_CONTROL.md).

---
## V03-Test, 14.12.2026, 22:00: Nachgrade (look_grade.py), nur 6 Prüfbilder
- **Problem:** V02 viel zu dunkel. HSV-V 20–27, dunkelste 5 % ≈ 1–4, ab 13 s braun-matschig.
- **Ursache:** Mond-SUN schwach, Exposure nur 0,3, AgX mit hohem Kontrast. Kein Fill in den Schatten, warmes Holz und Stoff ohne Gegengewicht.
- **Änderung (Nachbearbeitung, kein Re-Render):** Belichtung linear ×6,5 mit weicher Schulter; Mond-Weißabgleich (B ×1,17, R ×0,86) außerhalb von Glühflächen; blauer Schatten-Lift 0,014; Sättigung ×1,35 für nicht-warme Töne, Deckel 58 %; Cyan-Dämpfung für das Nebelband; Auto-Belichtung auf V 44; Nami über die Maske ausgespart.
- **Vorher → Nachher (V-Mittel / dunkelste 5 % / Sättigung):**

  | Zeit | Vorher | Nachher |
  |---|---|---|
  | 0,5 s | 27/3,5/45 | 44/7,8/35 |
  | 7 s | 25/0,8/86 | 45/18/56 |
  | 15 s | 24/3,5/63 | 44/18/33 |
  | 22 s | 22/3,9/54 | 43/18/35 |
  | 27 s | 22/8,2/55 | 44/21/34 |
  | 33 s | 20/3,9/56 | 43/18/37 |

  Bild: `docs\vergleiche\V02_look_grade_vorher_nachher.jpg`.
- **Verworfene Zwischenstufen:**
  - Grauer Lift 0,05 → Sättigung fiel auf 16 (ausgewaschen).
  - Ohne Weißabgleich → Wände lachsrosa.
- **Bewertung:** Ziel erreicht, außer der dunkelsten Stelle bei 0,5 s (7,8). Vom Koordinator als fester Schritt angenommen.
- **Rest:** Wölfe werden zu hellblau (weniger Fill in der Lichtung nötig). Das Nebelband ist nur gedämpft.

## V03-WIP (gestoppt, nicht gerendert)
- B8 Brennweite 21 → 31, Blick näher an Nami; B9 endet nah hinter Nami auf der Türachse, p [0,88,−0,48,1,25], Brennweite 27.
- Projizierte Box bei 10–13 s: 0,06 → 0,15–0,30.
- Datei `tests\k1r6\make_k1_v3wip.py`. `make_k1.py` steht wieder auf V02.
