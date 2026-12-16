# QUALITY CONTROL: Projekt B

Prioritäten:
- **P1:** sichtbarer Fehler oder Regelbruch, blockiert die Abgabe.
- **P2:** deutliche Schwäche, die Retention kostet.
- **P3:** Feinschliff.

Status: offen, in Arbeit, gelöst (mit Version), verworfen.

## Checkliste vor jeder Abgabe
| # | Prüfpunkt | Wie | Grenzwert |
|---|---|---|---|
| 1 | Figuren aus allen Kamerawinkeln | Kontaktbogen alle 0,5 s | keine Karte schräg oder von hinten |
| 2 | Mimik und Mund | Nami-Box (gemessen) in Sprech-Bildern | ≥ 0,15 (Ziel ≥ 0,25), Mund lesbar |
| 3 | Körperbewegungen | Posenwechsel ansehen | kein Springen, versteckt oder überblendet |
| 4 | Räumliche Integration | Kontaktschatten, Pfoten auf dem Boden | kein Schweben (Ausnahme: Sprung) |
| 5 | Schatten und Licht | HSV-Messung pro Sekunde | V 40–48, dunkelste 5 % ≥ 8, Sättigung ≤ 60 |
| 6 | Kamerafahrten | eval + measure_cam vs. Rick | in Rick-Spanne; eine Idee pro Beat |
| 7 | Übergänge | Bilder um jeden Schnitt bzw. Wischer | kein Schwarzbild > 6 Bilder, max. 1 Wischer |
| 8 | VFX | Sichtlinien, Ringe, Nebel | Quelle + Ziel im Bild, keine grellen Bänder |
| 9 | Renderqualität | Vollbild 1:1 an 6 Stellen | kein Rauschen, keine Artefakte, keine fehlenden Bilder (ffprobe) |
| 10 | Originalreferenzen | Nami vs. Rig-Sprite, Rick-Look | Farben von Nami unverändert, nie gespiegelt |
| 11 | Untertitel-Platz | nami_bbox.json | Band ≥ 0,08 über oder unter Nami |
| 12 | Anschnitt | Box am Bildrand | Namis Kopf nie angeschnitten |
| 13 | Ende / Loop | letztes vs. erstes Bild | ähnliche Größe, Loop passt |

## Fehlerliste V02 (F22 v2 Final), Selbstbewertung 5/10
| ID | Prio | Zeit | Fehler | Ursache | Lösung (geplant) | Status |
|---|---|---|---|---|---|---|
| Q1 | P1 | ganz | zu dunkel (V 20–27) | schwaches Mondlicht, AgX hoher Kontrast, keine Schatten-Füllung | look_grade.py (E1), dazu mehr Fill | Test bestanden (6 Bilder), offen für die ganze Folge |
| Q2 | P1 | 10–15 s, 25–27 s | Nami beim Reden 2–8 % groß | Totale und Kran zu weit, kurze Brennweite | Beats näher, längere Brennweite | in Arbeit (V03-WIP, gestoppt) |
| Q3 | P1 | 22,6 s | Nami schwebt unscharf, Kopf oben angeschnitten | F2-Kran zu nah, Schärfe/Fokus auf Bett | Kamera weiter, Bogen lesbar | offen |
| Q4 | P1 | 17–18 s | Namis Kopf links angeschnitten | D3/D4 zu eng, Wecker im Fokus | Rahmen verschieben, Wecker darf raus | offen |
| Q5 | P1 | 26,8–29,5 s | Rücken- und Schrägansicht der Karte | Kamera hinter Nami für Tür + Nami | Profil seitlich-vorn, Türlicht auf dem Gesicht (L4) | offen |
| Q6 | P1 | 30,4–31,0 s | fast 1 s schwarzer Wischer | Wischer verdeckt den Posenwechsel zu lang | Verdeckung durch Korbrand, 3–5 Bilder | offen |
| Q7 | P2 | 24,6 + 30,8 s | zwei gleiche Wischer in 6 s | wiederholter Trick | nur einer (24,6 s) | offen |
| Q8 | P2 | 31–37 s | Ende ohne Höhepunkt, Rückfahrt | Pull statt Punch-in | Punch-in bei "Ich sag ja nur", Close-up-Loop | offen |
| Q9 | P2 | 5–9 s | grelle türkise Nebelkante | Bodennebel-Volumen + Horizont hart | Nebel weicher, dunkler, Verlauf | offen |
| Q10 | P2 | 5–9 s | Wölfe wie graue Nami-Kopien | gleiche Gesichts-Vorlage | eigenes Wolfsgesicht (Sprites) | offen |
| Q11 | P2 | 4,5 s | Übergang = verschmierter Schwenk über leere Wand | Reißschwenk ohne Match-Motiv | Match über Fenster oder Mond | offen |
| Q12 | P2 | ganz | Menschen puppenhaft und klein | einfache 2D-Karten | bessere Körperkarten, Framing | offen |
| Q13 | P2 | ganz | Welt-Materialien ohne echte Texturen | rein prozedural | CC0-Texturen testen (V2) | offen |
| Q14 | P3 | ganz | Tempo 0,120 < 0,128; Richtungswechsel 1,25 > 0,88 | Fluss unterschätzt dunkle Bilder (E2); Werkzeug zählt Beat-Übergänge | nach Grade neu messen | offen |
| Q15 | P2 | 0–0,6 s | Hook ohne Aktion | – | neue Sprung-Sprites (Koordinator) | wartet auf Sprites |
| Q16 | – | – | Maurices eigene Fehlerliste | – | wird hier eingetragen | wartet |
