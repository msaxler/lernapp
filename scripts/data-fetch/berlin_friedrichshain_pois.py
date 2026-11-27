"""Spaziergang Friedrichshain (Mike 2026-11-27): Orte mit Koordinaten für den Spaziergang-Modus.
Quelle: Wikipedia-Artikel mit Koordinaten (Geosuche) innerhalb der OSM-Grenze des Ortsteils Friedrichshain
(Nominatim, admin_level 10). Schreibt
  data/gemeinde-achsen/berlin-vertiefung/grenze-friedrichshain.json  (Polygon)
  data/gemeinde-achsen/berlin-vertiefung/pois.json                    (url, name, lat, lon, text) – wie visit/pois.json
  data/gemeinde-achsen/bahn/quellen-vertiefung/518-friedrichshain.txt (Format wie Freiburg-Vertiefung)
Aufruf: python -X utf8 scripts/data-fetch/berlin_friedrichshain_pois.py [--max 60]
"""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request

WURZEL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GA = os.path.join(WURZEL, 'data', 'gemeinde-achsen')
AUS = os.path.join(GA, 'berlin-vertiefung')
UA = {'User-Agent': 'QuizAway-Datenpflege/1.0 (privates Lernprojekt)'}
SLUG, ORT = '518-friedrichshain', 'Friedrichshain (Ortsteil von Berlin)'
MAX = int(sys.argv[sys.argv.index('--max') + 1]) if '--max' in sys.argv else 60
# Ausschlüsse: Gebiets-/Verwaltungsartikel und Listen statt Sehenswürdigkeiten
AUS_WORTE = ('Liste ', 'Berlin-Friedrichshain', 'Bezirk ', 'Friedrichshain-Kreuzberg', 'Wahlkreis', 'Ortslage')


def hole(url):
    req = urllib.request.Request(url, headers=UA)
    for versuch in range(6):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            if e.code != 429 or versuch == 5:
                raise
            time.sleep(10 * (versuch + 1))  # Wikipedia drosselt: warten und erneut


def grenze():
    pfad = os.path.join(AUS, 'grenze-friedrichshain.json')
    if os.path.exists(pfad):
        return json.load(open(pfad, encoding='utf-8'))
    q = urllib.parse.urlencode({'q': 'Friedrichshain, Berlin', 'format': 'json', 'polygon_geojson': 1, 'limit': 5})
    for t in hole('https://nominatim.openstreetmap.org/search?' + q):
        if t.get('type') == 'administrative' and t['geojson']['type'] in ('Polygon', 'MultiPolygon'):
            g = t['geojson']
            json.dump(g, open(pfad, 'w', encoding='utf-8'))
            return g
    raise SystemExit('keine Grenze gefunden')


def innen(lat, lon, g):
    polys = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
    for poly in polys:
        ring, drin = poly[0], False
        j = len(ring) - 1
        for i in range(len(ring)):
            xi, yi = ring[i]; xj, yj = ring[j]
            if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi) + xi:
                drin = not drin
            j = i
        if drin:
            return True
    return False


def main():
    os.makedirs(AUS, exist_ok=True)
    g = grenze()
    funde = {}
    # Geosuche ist auf 10 km Radius / 500 Treffer begrenzt; drei Mittelpunkte decken den Ortsteil ab
    for lat, lon in ((52.5160, 13.4400), (52.5120, 13.4620), (52.5230, 13.4380)):
        q = urllib.parse.urlencode({'action': 'query', 'list': 'geosearch', 'gscoord': f'{lat}|{lon}',
                                    'gsradius': 1500, 'gslimit': 500, 'format': 'json'})
        for t in hole('https://de.wikipedia.org/w/api.php?' + q)['query']['geosearch']:
            if innen(t['lat'], t['lon'], g) and not any(w in t['title'] for w in AUS_WORTE):
                funde[t['pageid']] = t
        time.sleep(3)
    print('Artikel innerhalb der Grenze:', len(funde))
    ids = list(funde)
    texte = {}
    for i in range(0, len(ids), 20):
        q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts|info|pageprops', 'exintro': 1, 'explaintext': 1,
                                    'inprop': 'url|length', 'pageids': '|'.join(map(str, ids[i:i + 20])), 'format': 'json'})
        for p in hole('https://de.wikipedia.org/w/api.php?' + q)['query']['pages'].values():
            texte[p['pageid']] = p
        time.sleep(3)
    # nach Artikellänge (grobe Bedeutung), nur mit brauchbarer Einleitung
    liste = []
    for pid, t in funde.items():
        p = texte.get(pid, {})
        txt = (p.get('extract') or '').strip()
        if len(txt) < 200 or 'disambiguation' in p.get('pageprops', {}):
            continue
        liste.append({'url': p['fullurl'], 'name': t['title'], 'lat': round(t['lat'], 5), 'lon': round(t['lon'], 5),
                      'laenge': p.get('length', 0), 'text': txt[:1800]})
    liste.sort(key=lambda x: -x['laenge'])
    liste = liste[:MAX]
    json.dump(liste, open(os.path.join(AUS, 'pois.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    zeilen = [f'ORT: {ORT}', '']
    for x in liste:
        zeilen += [f"=== QUELLE: {x['url']} | Wikipedia ===",
                   f"{x['name']} (Wikipedia; Koordinaten {x['lat']}, {x['lon']}; liegt nach der OpenStreetMap-Grenze im Ortsteil Friedrichshain)",
                   x['text'], '']
    pfad = os.path.join(GA, 'bahn', 'quellen-vertiefung', SLUG + '.txt')
    open(pfad, 'w', encoding='utf-8', newline='\n').write('\n'.join(zeilen))
    print('Punkte:', len(liste), '→', pfad)
    for x in liste[:40]:
        print(f"  {x['laenge']:6d}  {x['name']}")


if __name__ == '__main__':
    main()
