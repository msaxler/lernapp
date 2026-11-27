"""Spaziergang Friedrichshain, Runde 2 (Mike 2026-11-27): Punkte nach Sehenswürdigkeit statt nach Artikellänge.
Runde 1 (berlin_friedrichshain_pois.py) nahm die 60 längsten Wikipedia-Artikel in der Ortsteilgrenze – darunter Straßen,
Klinikum, Stiftungen, Bürobauten; Frankfurter Tor, Strausberger Platz, Oberbaumbrücke fehlten.
Jetzt: Wikipedia-Kategorien entscheiden (Denkmal, Platz, Kirche, Brücke, Park, Kunstwerk, Bahnhof … rein; Krankenhaus,
Schule, Stiftung, Unternehmen, Bürogebäude, Einkaufszentrum, einfache Straße … raus), ein Randstreifen von 200 m jenseits
der Grenze zählt mit (Spreeufer), und Pflicht-Punkte ohne Wikipedia-Koordinate bekommen sie von Wikidata (P625).
Punkte, zu denen es aus Runde 1 schon eine Karte mit Punkt gibt, werden ausgelassen.
Schreibt: berlin-vertiefung/pois.json (ergänzt, Runde-1-Punkte bleiben) und bahn/quellen-vertiefung/518-friedrichshain-tief2.txt
Aufruf: python -X utf8 scripts/data-fetch/berlin_friedrichshain_sehenswuerdigkeiten.py [--max 30]
"""
import json, math, os, re, sys, time, urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from berlin_friedrichshain_pois import AUS, GA, ORT, SLUG, grenze, hole, innen  # noqa: E402

MAX = int(sys.argv[sys.argv.index('--max') + 1]) if '--max' in sys.argv else 30
RAND_M = 200
API = 'https://de.wikipedia.org/w/api.php?'
PFLICHT = ['Molecule Man', 'Oberbaumbrücke', 'Uber Arena', 'Frankfurter Tor', 'Strausberger Platz', 'Simon-Dach-Straße',
           'Großer Bunkerberg', 'Boxhagener Platz', 'RAW-Friedrichshain']
KIRCHEN_MAX = 5          # sonst stellen Kirchen die Hälfte der Punkte
NACHBARN = ('Berlin-Prenzlauer Berg', 'Berlin-Lichtenberg', 'Berlin-Mitte', 'Berlin-Rummelsburg')
REIN = ['Baudenkmal', 'Kulturdenkmal', 'Denkmal', 'Gedenkstätte', 'Kirchengebäude', 'Platz in Berlin', 'Brücke',
        'Parkanlage', 'Kunstwerk im öffentlichen Raum', 'Skulptur', 'Brunnen', 'Tor in Berlin', 'Museum', 'Kino',
        'Theater', 'Veranstaltungsstätte', 'Bahnhof in Berlin', 'Friedhof', 'Berliner Mauer', 'Hochhaus', 'Mehrzweckhalle',
        'Clubkultur', 'Diskothek', 'Kulturzentrum', 'Aussichtspunkt', 'Berg in Berlin', 'Wandmalerei', 'Trümmerberg',
        'Platz in Europa']
RAUS = ['Krankenhaus', 'Schule', 'Stiftung', 'Unternehmen', 'Bürogebäude', 'Einkaufszentrum', 'Verein', 'Organisation',
        'Behörde', 'Wahlkreis', 'Ortslage', 'Ortsteil', 'Musikschule', 'Verlag', 'Sportverein', 'Liste']
STRASSE = 'Straße in Berlin'


def km(a, b):
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    d = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(b[1] - a[1]) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(d))


def rand_m(lat, lon, g):
    """Abstand zur Grenzlinie in Metern (über die Eckpunkte und Kantenmitten genähert)."""
    polys = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
    best = 1e9
    for poly in polys:
        ring = poly[0]
        for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
            for t in (0, .25, .5, .75):
                best = min(best, km((lat, lon), (y1 + (y2 - y1) * t, x1 + (x2 - x1) * t)) * 1000)
    return best


def wikidata_koord(titel):
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'pageprops', 'titles': titel, 'redirects': 1, 'format': 'json'})
    for p in hole(API + q)['query']['pages'].values():
        qid = p.get('pageprops', {}).get('wikibase_item')
        if not qid:
            return None
        e = hole('https://www.wikidata.org/wiki/Special:EntityData/%s.json' % qid)['entities'][qid]
        c = e['claims'].get('P625')
        if c:
            v = c[0]['mainsnak']['datavalue']['value']
            return p['title'], v['latitude'], v['longitude']
    return None


def main():
    g = grenze()
    funde = {}
    for lat, lon in ((52.5160, 13.4400), (52.5100, 13.4620), (52.5230, 13.4380), (52.5030, 13.4480), (52.5180, 13.4700)):
        q = urllib.parse.urlencode({'action': 'query', 'list': 'geosearch', 'gscoord': f'{lat}|{lon}', 'gsradius': 1500,
                                    'gslimit': 500, 'format': 'json'})
        for t in hole(API + q)['query']['geosearch']:
            if innen(t['lat'], t['lon'], g) or rand_m(t['lat'], t['lon'], g) <= RAND_M:
                funde[t['title']] = (t['lat'], t['lon'])
        time.sleep(3)
    for titel in PFLICHT:
        if titel not in funde:
            k = wikidata_koord(titel)
            if k:
                funde[k[0]] = (k[1], k[2])
                print('Pflicht über Wikidata:', k[0], k[1], k[2])
            else:
                print('Pflicht ohne Koordinate:', titel)
            time.sleep(2)
    print('Kandidaten (Grenze + %d m Rand + Pflicht):' % RAND_M, len(funde))
    titel = list(funde)
    info = {}
    for i in range(0, len(titel), 20):
        q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts|info|categories', 'exintro': 1, 'explaintext': 1,
                                    'exlimit': 20, 'inprop': 'url|length', 'clshow': '!hidden', 'cllimit': 500,
                                    'titles': '|'.join(titel[i:i + 20]), 'redirects': 1, 'format': 'json'})
        for p in hole(API + q)['query']['pages'].values():
            if 'missing' not in p:
                info.setdefault(p['title'], p)
        time.sleep(3)
    # Runde 1: Punkte, zu denen es schon eine Karte mit Punkt gibt, auslassen (diese Karten bleiben)
    alt = json.load(open(os.path.join(AUS, 'pois.json'), encoding='utf-8'))
    belegt = set(json.load(open(os.path.join(AUS, 'runde1-belegt.json'), encoding='utf-8')))
    wahl = []
    for t, (lat, lon) in funde.items():
        p = info.get(t)
        if not p:
            continue
        kat = [c['title'].replace('Kategorie:', '') for c in p.get('categories', [])]
        txt = (p.get('extract') or '').strip()
        rein = sum(1 for c in kat if any(r in c for r in REIN))
        raus = [c for c in kat if any(r in c for r in RAUS)]
        pflicht = p['title'] in PFLICHT
        strasse_allein = STRASSE in kat and not any(('denkmal' in c.lower()) for c in kat)
        # abgerissen: dort ist nichts mehr zu sehen (Ausnahme: Denkmal mit Geschichte am Ort, z. B. Lenindenkmal)
        weg = any('Abgegangenes Bauwerk' in c for c in kat) and not any(c.startswith('Denkmal') for c in kat)
        # Randstreifen nur fürs Spreeufer, nicht für die Nachbarviertel im Norden und Westen
        nachbar = any(c in NACHBARN for c in kat) and 'Berlin-Friedrichshain' not in kat
        if len(txt) < 200 or p['fullurl'] in belegt or (not pflicht and (raus or strasse_allein or not rein or weg or nachbar)):
            continue
        wahl.append({'url': p['fullurl'], 'name': p['title'], 'lat': round(lat, 5), 'lon': round(lon, 5),
                     'punkte': rein + (3 if t in PFLICHT else 0), 'laenge': p.get('length', 0), 'text': txt[:1800],
                     'kategorien': kat[:8]})
    wahl.sort(key=lambda x: (-x['punkte'], -x['laenge']))
    kirchen, gefiltert = 0, []
    for x in wahl:
        if any('Kirchengebäude' in c for c in x['kategorien']) or 'kirche' in x['name'].lower():
            kirchen += 1
            if kirchen > KIRCHEN_MAX:
                continue
        gefiltert.append(x)
    wahl = gefiltert[:MAX]
    neu = {x['url'] for x in wahl}
    gesamt = [x for x in alt if x['url'] not in neu] + [{k: v for k, v in x.items() if k != 'kategorien'} for x in wahl]
    json.dump(gesamt, open(os.path.join(AUS, 'pois.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    zeilen = [f'ORT: {ORT}', '']
    for x in wahl:
        zeilen += [f"=== QUELLE: {x['url']} | Wikipedia ===",
                   f"{x['name']} (Wikipedia; Koordinaten {x['lat']}, {x['lon']}; im Ortsteil Friedrichshain oder an seinem Rand)",
                   x['text'], '']
    pfad = os.path.join(GA, 'bahn', 'quellen-vertiefung', SLUG + '-tief2.txt')
    open(pfad, 'w', encoding='utf-8', newline='\n').write('\n'.join(zeilen))
    print('Gewählt:', len(wahl), '→', pfad)
    for x in wahl:
        print(f"  {x['punkte']:2d} {x['laenge']:6d}  {x['name']:45s} {', '.join(x['kategorien'][:3])}")


if __name__ == '__main__':
    main()
