"""Mike 2026-12-02 (0:50): Strecke Freiburg–München (Bahn und Auto) komplett als Ortsporträt v0.9, „bitte auch die Lücken füllen“.
Lücken = Abschnitte ohne Ort an A5/A8 (OSRM Freiburg→München, 410 km) oder an der ICE-Haltekette
(Rheintalbahn, Bruchsal–NBS–Vaihingen, Filstal/NBS Wendlingen–Ulm, Ulm–Augsburg–München). Auswahl: Wikipedia-Artikel vorhanden,
keine Begriffsklärung, Koordinaten Wikidata ≤ 5 km neben Auto- oder Bahnlinie (02.12. geprüft). Verworfen: Schutterwald (Hohberg genügt),
Malsch (Muggensturm/Ettlingen), Bretten, Sachsenheim, Kornwestheim (nicht an der NBS), Laichingen, Beimerstetten, Hattenhofen, Obermenzing (Pasing genügt).
Reihenfolge = Hinfahrt, eingefügt hinter dem jeweiligen Vorgänger.
Aufruf: python -X utf8 scripts/data-build/orte_eintragen_freiburg_muenchen_2026-12-02.py
"""
import json, os

WURZEL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PFAD = os.path.join(WURZEL, 'data', 'gemeinde-achsen', 'bahn', 'orte.json')
# (hinter, slug, name, wikipedia-titel, einheit, land)
NEU = [('12-herbolzheim', '566-ringsheim', 'Ringsheim', 'Ringsheim', 'Gemeinde', 'BW'),
       ('566-ringsheim', '567-rust', 'Rust', 'Rust (Baden)', 'Gemeinde', 'BW'),
       ('567-rust', '568-ettenheim', 'Ettenheim', 'Ettenheim', 'Stadt', 'BW'),
       ('568-ettenheim', '569-mahlberg', 'Mahlberg', 'Mahlberg', 'Stadt', 'BW'),
       ('569-mahlberg', '570-kippenheim', 'Kippenheim', 'Kippenheim', 'Gemeinde', 'BW'),
       ('30-friesenheim', '571-hohberg', 'Hohberg', 'Hohberg', 'Gemeinde', 'BW'),
       ('02-achern', '572-ottersweier', 'Ottersweier', 'Ottersweier', 'Gemeinde', 'BW'),
       ('15-buehl', '573-sinzheim', 'Sinzheim', 'Sinzheim', 'Gemeinde', 'BW'),
       ('03-rastatt', '574-muggensturm', 'Muggensturm', 'Muggensturm', 'Gemeinde', 'BW'),
       ('33-durmersheim', '575-ettlingen', 'Ettlingen', 'Ettlingen', 'Stadt', 'BW'),
       ('34-karlsruhe', '576-weingarten-baden', 'Weingarten', 'Weingarten (Baden)', 'Gemeinde', 'BW'),
       ('96-bruchsal', '577-knittlingen', 'Knittlingen', 'Knittlingen', 'Stadt', 'BW'),
       ('577-knittlingen', '578-maulbronn', 'Maulbronn', 'Maulbronn', 'Stadt', 'BW'),
       ('578-maulbronn', '579-illingen', 'Illingen', 'Illingen (Württemberg)', 'Gemeinde', 'BW'),
       ('104-kirchheim-teck', '580-weilheim-teck', 'Weilheim an der Teck', 'Weilheim an der Teck', 'Stadt', 'BW'),
       ('285-muehlhausen-taele', '581-drackenstein', 'Drackenstein', 'Drackenstein', 'Gemeinde', 'BW'),
       ('107-merklingen', '582-nellingen', 'Nellingen', 'Nellingen', 'Gemeinde', 'BW'),
       ('288-elchingen', '583-nersingen', 'Nersingen', 'Nersingen', 'Gemeinde', 'BY'),
       ('292-zusmarshausen', '584-horgau', 'Horgau', 'Horgau', 'Gemeinde', 'BY'),
       ('295-gessertshausen', '585-diedorf', 'Diedorf', 'Diedorf', 'Markt', 'BY'),
       ('303-althegnenberg', '586-mammendorf', 'Mammendorf', 'Mammendorf', 'Gemeinde', 'BY'),
       ('306-sulzemoos', '587-bergkirchen', 'Bergkirchen', 'Bergkirchen', 'Gemeinde', 'BY'),
       ('309-karlsfeld', '588-pasing', 'Pasing', 'Pasing', 'Ortsteil von München', 'BY')]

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
o['_doc'] += (' Strecke Freiburg–München als Ortsporträt, Lücken (Mike 2026-12-02): Ringsheim, Rust, Ettenheim, Mahlberg, Kippenheim,'
              ' Hohberg, Ottersweier, Sinzheim, Muggensturm, Ettlingen, Weingarten (Baden), Knittlingen, Maulbronn, Illingen,'
              ' Weilheim an der Teck, Drackenstein, Nellingen, Nersingen, Horgau, Diedorf, Mammendorf, Bergkirchen, Pasing (566–588).')
with open(PFAD, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(o, f, ensure_ascii=False, indent=1)
    f.write('\n')
print('Orte:', len(orte))
