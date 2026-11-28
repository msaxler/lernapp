"""Mike 2026-11-28: „mach auch die Lücken Stendal–Rathenow und Oebisfelde–Gardelegen“ – Bahnstrecke Hannover–Berlin.
Lücken nach dem 27.11.: Oebisfelde–Gardelegen ≈ 30 km, Gardelegen–Stendal ≈ 32 km, Stendal–Rathenow ≈ 33 km
(Gardelegen–Stendal hatte ich Mike in einem Zug mit genannt, deshalb mit dabei).
Auswahl: Orte mit Wikipedia-Artikel ≤ 3 km neben der Haltekette (Koordinaten Wikidata P625), dazu Tangermünde (7 km,
bekanntester Ort der Gegend). Wikipedia-Titel am 28.11. geprüft: vorhanden, keine Begriffsklärung; Zugehörigkeit Wikidata P131.
Einfügen hinter dem jeweils vorigen Ort der Strecke (Richtung Berlin).
Aufruf: python -X utf8 scripts/data-build/orte_eintragen_altmark_2026-11-28.py
"""
import json, os

WURZEL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PFAD = os.path.join(WURZEL, 'data', 'gemeinde-achsen', 'bahn', 'orte.json')
OG, OS = 'Ortsteil von Gardelegen', 'Ortsteil von Stendal'
# (hinter, slug, name, wikipedia-titel, einheit, land)
NEU = [('224-oebisfelde', '535-miesterhorst', 'Miesterhorst', 'Miesterhorst', OG, 'ST'),
       ('535-miesterhorst', '536-mieste', 'Mieste', 'Mieste', OG, 'ST'),
       ('536-mieste', '537-solpke', 'Solpke', 'Solpke', OG, 'ST'),
       ('510-gardelegen', '538-jaevenitz', 'Jävenitz', 'Jävenitz', OG, 'ST'),
       ('538-jaevenitz', '539-uchtspringe', 'Uchtspringe', 'Uchtspringe', OS, 'ST'),
       ('539-uchtspringe', '540-vinzelberg', 'Vinzelberg', 'Vinzelberg', OS, 'ST'),
       ('225-stendal', '541-staffelde', 'Staffelde', 'Staffelde (Stendal)', OS, 'ST'),
       ('541-staffelde', '542-tangermuende', 'Tangermünde', 'Tangermünde', 'Stadt', 'ST'),
       ('542-tangermuende', '543-haemerten', 'Hämerten', 'Hämerten', 'Ortsteil von Tangermünde', 'ST'),
       ('543-haemerten', '544-schoenhausen', 'Schönhausen', 'Schönhausen (Elbe)', 'Gemeinde', 'ST'),
       ('544-schoenhausen', '545-grosswudicke', 'Großwudicke', 'Großwudicke', 'Ortsteil von Milower Land', 'BB')]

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
o['_doc'] += (' Lücken Altmark/Elbe (Mike 2026-11-28): Miesterhorst, Mieste, Solpke, Jävenitz, Uchtspringe, Vinzelberg,'
              ' Staffelde, Tangermünde, Hämerten, Schönhausen (Elbe), Großwudicke (535–545).')
with open(PFAD, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(o, f, ensure_ascii=False, indent=1)
    f.write('\n')
print('Orte:', len(orte))
