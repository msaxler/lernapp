"""Gegenprobe Geofabrik-Index gegen vorhandene Overpass-Zeugen (2026-12-02): je Ort die Namen je Kategorie aus
<raum>/osm/<slug>.json (Overpass) gegen die Abfrage des lokalen Index. Schreibt nichts in osm/.
Aufruf: GA_RAUM=bahn python -X utf8 scripts/check/osm_geofabrik_gegenprobe.py <slugs>
"""
import io, json, os, sys

WURZEL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(WURZEL, 'scripts', 'data-fetch'))
import gemeinde_achsen_osm as ga
import osm_geofabrik as geo

with io.open(os.path.join(ga.RAUM, 'orte.json'), encoding='utf-8') as f:
    orte = {o[0]: o for o in json.load(f)['orte']}
with io.open(os.path.join(ga.RAUM, 'grunddaten.json'), encoding='utf-8') as f:
    grund = {o['slug']: o for o in json.load(f)['orte']}
sum_gleich = sum_nur_o = sum_nur_g = 0
for slug in sys.argv[1:]:
    pfad = os.path.join(ga.AUS, slug + '.json')
    alt = json.load(io.open(pfad, encoding='utf-8'))
    d, art = geo.holen(orte[slug][4], grund[slug]['lat'], grund[slug]['lon'])
    neu = ga.sortieren(d)
    a = {(k, x['name']) for k, v in alt['kategorien'].items() for x in v}
    n = {(k, x['name']) for k, v in neu.items() for x in v}
    block_a = set(ga.block(alt['kategorien'], alt['gebiet']).split('\n')[1:])
    block_n = set(ga.block(neu, art).split('\n')[1:])
    sum_gleich += len(a & n); sum_nur_o += len(a - n); sum_nur_g += len(n - a)
    print('%-22s %s/%s  gleich %3d  nur Overpass %2d  nur Geofabrik %2d   Block: gleich %2d, nur O %d, nur G %d'
          % (slug, alt['gebiet'][:6], art[:6], len(a & n), len(a - n), len(n - a), len(block_a & block_n), len(block_a - block_n), len(block_n - block_a)))
    for k, name in sorted(a - n)[:6]:
        print('     nur Overpass:  %s: %s' % (k, name))
    for k, name in sorted(n - a)[:6]:
        print('     nur Geofabrik: %s: %s' % (k, name))
print('Summe: gleich %d, nur Overpass %d, nur Geofabrik %d' % (sum_gleich, sum_nur_o, sum_nur_g))
