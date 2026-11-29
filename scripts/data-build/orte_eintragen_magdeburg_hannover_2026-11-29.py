"""Mike 2026-11-28/29: Strecke über Magdeburg, zweiter Teil Magdeburg–Hannover („mach morgen Altmark und Magdeburg–Hannover“,
29.11. „Ja, starten“). Bahn Magdeburg–Helmstedt–Braunschweig–Peine–Lehrte–Hannover; Lehrte (221) und Hannover (220) gibt es.
Auswahl: Orte mit Wikipedia-Artikel ≤ 5 km neben der Haltekette (Koordinaten Wikidata/Wikipedia, 29.11. geprüft), dazu
Marienborn (Gedenkstätte Grenzübergang, 0,1 km). Verworfen: Lehre (8 km), Sehnde (6 km), Hohe Börde (Einheitsgemeinde,
Niederndodeleben genügt). Titel geprüft: vorhanden, keine Begriffsklärung.
Reihenfolge Richtung Hannover, eingefügt hinter Magdeburg (556).
Aufruf: python -X utf8 scripts/data-build/orte_eintragen_magdeburg_hannover_2026-11-29.py
"""
import json, os

WURZEL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PFAD = os.path.join(WURZEL, 'data', 'gemeinde-achsen', 'bahn', 'orte.json')
# (hinter, slug, name, wikipedia-titel, einheit, land)
NEU = [('556-magdeburg', '557-niederndodeleben', 'Niederndodeleben', 'Niederndodeleben', 'Ortsteil von Hohe Börde', 'ST'),
       ('557-niederndodeleben', '558-eilsleben', 'Eilsleben', 'Eilsleben', 'Gemeinde', 'ST'),
       ('558-eilsleben', '559-marienborn', 'Marienborn', 'Marienborn', 'Ortsteil von Sommersdorf', 'ST'),
       ('559-marienborn', '560-helmstedt', 'Helmstedt', 'Helmstedt', 'Stadt', 'NI'),
       ('560-helmstedt', '561-suepplingen', 'Süpplingen', 'Süpplingen', 'Gemeinde', 'NI'),
       ('561-suepplingen', '562-koenigslutter', 'Königslutter am Elm', 'Königslutter am Elm', 'Stadt', 'NI'),
       ('562-koenigslutter', '563-braunschweig', 'Braunschweig', 'Braunschweig', 'Stadt', 'NI'),
       ('563-braunschweig', '564-vechelde', 'Vechelde', 'Vechelde', 'Gemeinde', 'NI'),
       ('564-vechelde', '565-peine', 'Peine', 'Peine', 'Stadt', 'NI')]

with open(PFAD, encoding='utf-8') as f:
    o = json.load(f)
orte = o['orte']
vorhanden = {e[0] for e in orte}
for hinter, slug, name, titel, einheit, land in NEU:
    if slug in vorhanden:
        print('schon da:', slug); continue
    i = next(i for i, e in enumerate(orte) if e[0] == hinter) + 1
    orte.insert(i, [slug, 'ziel', name, titel, einheit])
    o['laender'][slug] = land
    vorhanden.add(slug)
o['_doc'] += (' Strecke Magdeburg–Hannover (Mike 2026-11-29): Niederndodeleben, Eilsleben, Marienborn, Helmstedt, Süpplingen,'
              ' Königslutter am Elm, Braunschweig, Vechelde, Peine (557–565).')
with open(PFAD, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(o, f, ensure_ascii=False, indent=1)
    f.write('\n')
print('Orte:', len(orte))
