"""OSM-Zeugen nur im Umkreis um den Ortsmittelpunkt (2026-12-02): Für Großstädte bricht die Abfrage über die ganze Gemeindegrenze
ab (Lahr, Baden-Baden, Karlsruhe im Nachtlauf Freiburg–München: „nichts“). Holt nur die Umkreis-Stufe; gemeinde_achsen_osm.py
überschreibt eine vorhandene Liste später nicht mit „nichts“ (Overpass ohne Antwort).
Aufruf: GA_RAUM=bahn python -X utf8 scripts/data-fetch/gemeinde_achsen_osm_umkreis.py [--radius 3000] <slugs>
"""
import os, sys, importlib.util

pfad = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gemeinde_achsen_osm.py')
spec = importlib.util.spec_from_file_location('ga_osm', pfad)
osm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(osm)

args = sys.argv[1:]
radius = 3000
if '--radius' in args:
    i = args.index('--radius'); radius = int(args[i + 1]); del args[i:i + 2]
osm.gebiete = lambda einheit, lat, lon: [('', '(around:%d,%s,%s)' % (radius, lat, lon), 'Umkreis')]
sys.argv = [sys.argv[0]] + args
osm.main()
