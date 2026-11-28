"""Mike 2026-11-28 im Zug über Magdeburg: dort nur Grundversorgung (Magdeburg kein Porträt). „mach die Strecke über Magdeburg“,
dann „mit dem Teil Magdeburg–Berlin jetzt anfangen“. Bahn Berlin–Potsdam–Brandenburg–Genthin–Burg–Magdeburg.
Wikipedia-Titel am 28.11. geprüft: vorhanden, keine Begriffsklärung; Koordinaten Wikidata P625.
Reihenfolge = Richtung Magdeburg, eingefügt hinter Potsdam (265). Teil Magdeburg–Hannover folgt (Helmstedt, Braunschweig …).
Aufruf: python -X utf8 scripts/data-build/orte_eintragen_magdeburg_berlin_2026-11-28.py
"""
import json, os

WURZEL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PFAD = os.path.join(WURZEL, 'data', 'gemeinde-achsen', 'bahn', 'orte.json')
# (hinter, slug, name, wikipedia-titel, einheit, land)
NEU = [('265-potsdam', '546-werder', 'Werder (Havel)', 'Werder (Havel)', 'Stadt', 'BB'),
       ('546-werder', '547-gross-kreutz', 'Groß Kreutz', 'Groß Kreutz (Havel)', 'Gemeinde', 'BB'),
       ('547-gross-kreutz', '548-brandenburg', 'Brandenburg an der Havel', 'Brandenburg an der Havel', 'Stadt', 'BB'),
       ('548-brandenburg', '549-kirchmoeser', 'Kirchmöser', 'Kirchmöser', 'Ortsteil von Brandenburg an der Havel', 'BB'),
       ('549-kirchmoeser', '550-wusterwitz', 'Wusterwitz', 'Wusterwitz', 'Gemeinde', 'BB'),
       ('550-wusterwitz', '551-genthin', 'Genthin', 'Genthin', 'Stadt', 'ST'),
       ('551-genthin', '552-guesen', 'Güsen', 'Güsen', 'Ortsteil von Elbe-Parey', 'ST'),
       ('552-guesen', '553-burg', 'Burg', 'Burg (bei Magdeburg)', 'Stadt', 'ST'),
       ('553-burg', '554-moeser', 'Möser', 'Möser', 'Gemeinde', 'ST'),
       ('554-moeser', '555-biederitz', 'Biederitz', 'Biederitz', 'Gemeinde', 'ST'),
       ('555-biederitz', '556-magdeburg', 'Magdeburg', 'Magdeburg', 'Stadt', 'ST')]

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
o['_doc'] += (' Strecke Berlin–Magdeburg (Mike 2026-11-28): Werder (Havel), Groß Kreutz, Brandenburg an der Havel, Kirchmöser,'
              ' Wusterwitz, Genthin, Güsen, Burg, Möser, Biederitz, Magdeburg (546–556).')
with open(PFAD, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(o, f, ensure_ascii=False, indent=1)
    f.write('\n')
print('Orte:', len(orte))
