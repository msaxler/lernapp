"""Mike 2026-11-27: Zugfahrt Andernach–Berlin Ostbahnhof–Friedrichshain und zurück. Lücken der Strecke schließen
(Lehrte–Wolfsburg, Oebisfelde–Stendal, Rathenow–Spandau) und Berlin in Ortsteilen entlang der Bahn.
Wikipedia-Titel am 27.11. geprüft: vorhanden, keine Begriffsklärung.
Reihenfolge = Hinfahrt; Einfügen hinter dem jeweils vorigen Ort der Strecke.
Aufruf: python -X utf8 scripts/data-build/orte_eintragen_berlin_strecke_2026-11-27.py
"""
import json, os

WURZEL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PFAD = os.path.join(WURZEL, 'data', 'gemeinde-achsen', 'bahn', 'orte.json')
OB = 'Ortsteil von Berlin'
# (hinter, slug, name, wikipedia-titel, einheit, land)
NEU = [('221-lehrte', '506-uetze', 'Uetze', 'Uetze', 'Gemeinde', 'NI'),
       ('506-uetze', '507-meinersen', 'Meinersen', 'Meinersen', 'Gemeinde', 'NI'),
       ('507-meinersen', '508-leiferde', 'Leiferde', 'Leiferde', 'Gemeinde', 'NI'),
       ('222-gifhorn', '509-calberlah', 'Calberlah', 'Calberlah', 'Gemeinde', 'NI'),
       ('224-oebisfelde', '510-gardelegen', 'Gardelegen', 'Gardelegen', 'Stadt', 'ST'),
       ('226-rathenow', '511-nennhausen', 'Nennhausen', 'Nennhausen', 'Gemeinde', 'BB'),
       ('511-nennhausen', '512-wustermark', 'Wustermark', 'Wustermark', 'Gemeinde', 'BB'),
       ('512-wustermark', '513-dallgow-doeberitz', 'Dallgow-Döberitz', 'Dallgow-Döberitz', 'Gemeinde', 'BB'),
       ('513-dallgow-doeberitz', '514-falkensee', 'Falkensee', 'Falkensee', 'Stadt', 'BB'),
       ('227-berlin', '515-spandau', 'Spandau', 'Berlin-Spandau', OB, 'BE'),
       ('515-spandau', '516-moabit', 'Moabit', 'Berlin-Moabit', OB, 'BE'),
       ('516-moabit', '517-berlin-mitte', 'Mitte', 'Berlin-Mitte', OB, 'BE'),
       ('517-berlin-mitte', '518-friedrichshain', 'Friedrichshain', 'Berlin-Friedrichshain', OB, 'BE')]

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
o['_doc'] += (' Strecke Andernach–Berlin (Mike 2026-11-27): Lücken Uetze, Meinersen, Leiferde, Calberlah, Gardelegen,'
              ' Nennhausen, Wustermark, Dallgow-Döberitz, Falkensee; Berliner Ortsteile Spandau, Moabit, Mitte,'
              ' Friedrichshain (506–518).')
with open(PFAD, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(o, f, ensure_ascii=False, indent=1)
    f.write('\n')
print('Orte:', len(orte))
