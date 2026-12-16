# LESSONS LEARNED: Projekt B

Drei Stufen:
- **BEWÄHRT** (feste Produktionsregel)
- **EXPERIMENTELL** (funktioniert im Test)
- **VERMUTUNG** (ungeprüft)

Nur BEWÄHRTES wandert als [FEST] in die PRODUCTION_BIBLE.

---
## BEWÄHRT

### L1: Nami-Position messen, nicht projizieren
- **Vorher:** Die Box aus projizierten Kartenecken war versetzt und zu groß bzw. klein (die Karte hat transparente Ränder, Verdeckung fehlt).
- **Lösung:** Cryptomatte-Masken-Pass (Karte + Overlays) mit 4 Samples und eigenem Ausgang; Box aus Alpha.
- **Warum besser:** misst, was wirklich zu sehen ist, inklusive Röntgen und Verdeckung durch Bettkante oder Korbrand.
- **Alternativen:** projizierte Box (`nami_area.py`) taugt nur als schnelle Schätzung (Faktor ~0,6–0,8 zu groß bei kleinen Ansichten).
- **Wiederverwendbar:** jede Folge (Untertitel, Mindestgröße beim Reden).
- **Grenze:** zusätzlicher Render-Lauf (~10 min Eevee für die ganze Folge).

### L2: Dolly-Zoom und große Brennweitensprünge vermeiden
- **Vorher:** 26→45 mm in einer Fahrt wirkte wie Vertigo-Pumpen, und die Flussmessung zerfiel in Zoom-Phasen.
- **Lösung:** Brennweite innerhalb eines Beats um höchstens ~2–7 mm ändern; Größe über den Kameraweg.
- **Wiederverwendbar:** alle Push- und Pull-Fahrten.

### L3: Erst Vorschau, Cycles nur einmal
- **Vorher:** Das Cycles-Final (5,6 h) kam vor der kritischen Sichtung; danach fielen Strukturfehler auf.
- **Lösung:** Eevee-Vorschau + Prüfbilder + Abnahme, dann ein Cycles-Lauf.
- **Wiederverwendbar:** jede Folge. Spart pro vermiedenem Final ~5–6 h.

### L4: Eine flache Karte nie schräg oder von hinten zeigen
- **Vorher:** Der G-Schulterblick (26,8–29,5 s) zeigt die liegende Nami-Karte von hinten bzw. schräg: Papier-Look, kein Gesicht.
- **Warum:** Eine 2D-Zeichnung hat keine Rückseite; schräg wird die Flachheit sichtbar.
- **Regel:** Wenn ein Ziel hinter Nami liegt, das Ziel indirekt zeigen (Licht auf ihrem Gesicht, Spiegelung, Unschärfe im Hintergrund), statt die Kamera hinter sie zu stellen.
- **Grenze:** bis Nami räumlicher wird.

### L5: Lange Render-Abläufe losgelöst starten und am Ende selbst prüfen
- **Vorher:** Eine Hintergrund-Shell wurde beendet, und ein zweiter Ablauf, gestartet "zur Sicherheit", hat eine unvollständige Fassung encodiert.
- **Regel:**
  - Genau einen Ablauf starten (losgelöst, mit Log).
  - Vor jedem Neustart prüfen, ob der alte noch läuft (Prozessliste und Log).
  - Am Ende Bildzahl mit ffprobe und einen Kontaktbogen prüfen, dann sofort pushen.

## EXPERIMENTELL

### E1: Nachgrade statt Re-Render für Helligkeit
- **Vorher:** V02 V-Mittel 20–27.
- **Lösung:** `look_grade.py` mit linearer Belichtung, weicher Schulter, Mond-Weißabgleich außerhalb von Glühflächen, blauem Schatten-Lift, gezielter Sättigung, Auto-Belichtung auf V 44 und Nami-Maske. Spart ~5 h Re-Render.
- **Getestete Alternativen:**
  - Grauer Lift 0,05: wäscht aus (Sättigung 16).
  - Ohne Weißabgleich: Wände rosa.
  - Feste Belichtung: Streuung zwischen V 37 und 48 je nach Szene; deshalb Auto-Belichtung.
- **Grenze:**
  - Strukturfehler (Nebelband, Wischer) sind so nicht lösbar.
  - Wölfe werden hellblau.
  - Fürs ganze Video muss die Belichtung pro Einstellung geglättet werden, sonst pumpt sie.
- **Noch zu bestätigen:** ganze Folge mit Glättung.

### E2: Flussmessung unterschätzt dunkle Szenen
- **Beobachtung:**
  - B8 hat analytisch Tempo 0,84, gemessen 0,027.
  - Der Bereich 9–31 s liegt gemessen überall bei 0,02–0,06.
  - Mehr Kranweg (B9 0,13 → 0,20 analytisch) änderte das Gesamt-Tempo nicht.
- **Folgerung (vorläufig):** Die Messung erst nach dem Grade machen, oder das Tempo zusätzlich analytisch bewerten. Eine Kamera nicht nur wegen der Flusszahl schneller machen.

## VERMUTUNG
- V1: Mit dem helleren Grade steigt auch das gemessene Tempo (mehr Textur für den optischen Fluss). Prüfen, wenn die ganze Folge gegradet ist.
- V2: Echte CC0-Texturen (Holz, Stoff, Putz) statt Noise lassen den Raum hochwertiger wirken und verbessern die Flussmessung. Erst als Testbild mit identischer Kamera prüfen.
- V3: Nami bleibt eine Karte. Mehr Räumlichkeit gelingt eher über bessere Normal-/Tiefen-Maps + Volumen-Displace als über ein 3D-Modell (Stilbruch-Risiko). Ungeprüft.
