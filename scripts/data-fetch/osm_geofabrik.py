"""OSM-Zeugen ohne Overpass: Index aus Geofabrik-Länderauszügen (*.osm.pbf) und Abfrage je Ort.
Anlass 2026-12-02: overpass-api.de seit 24.11. gestört (osm-monitor.com: 7,7 Tage Ausfall), im Nachtlauf Freiburg–München
blieben 62 von 100 Orten ohne Zeugen. Mike: „Geofabrik-Weg als verfügbare Alternative mit Schalter bauen“.

Schalter: GA_OSM_QUELLE=geofabrik für gemeinde_achsen_osm.py (Vorgabe bleibt overpass). Gleiche Kategorien, gleiche
Gebietsfolge (Gemeinde: Grenze admin_level 8 um den Ortsmittelpunkt; Ortsteil: 10, dann 9; sonst Umkreis 3 bzw. 2 km),
gleiche Reihenfolge der Objekte (Knoten, Wege, Relationen, je nach Nummer) – damit sortieren()/block() unverändert gelten.

Index bauen (je Land einmal, ~10–20 min, braucht pyosmium + shapely):
  python -X utf8 scripts/data-fetch/osm_geofabrik.py bauen data/osm-geofabrik/baden-wuerttemberg-latest.osm.pbf [weitere.pbf]
Dateien: https://download.geofabrik.de/europe/germany/<land>-latest.osm.pbf nach data/osm-geofabrik/ (nicht im Repo).
Index: data/osm-geofabrik/index.sqlite (Tabellen objekt, grenze, datei). Ein Land neu bauen ersetzt nur dessen Zeilen.
Prüfen: python -X utf8 scripts/data-fetch/osm_geofabrik.py stand

Grenzen des Verfahrens: Ein Weg zählt zum Gebiet, wenn einer seiner (ausgedünnten) Punkte darin liegt; Relationen über die
Punkte ihrer Mitgliedswege (höchstens 30 je Weg). Overpass rechnet mit allen Punkten – am Gebietsrand kann je ein
Objekt fehlen oder dazukommen.
"""
import array, io, json, math, os, re, sqlite3, sys, time

WURZEL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ORDNER = os.path.join(WURZEL, 'data', 'osm-geofabrik')
INDEX = os.environ.get('GA_OSM_INDEX', os.path.join(ORDNER, 'index.sqlite'))
TYP = {'n': 0, 'w': 1, 'r': 2}
WEG_PUNKTE = 400        # ein Weg behält höchstens so viele Punkte (gleichmäßig ausgedünnt)
REL_PUNKTE = 60000      # eine Relation höchstens so viele (Fernwege über das ganze Land)


def filter_lesen(kategorien):
    """Overpass-Filter aus gemeinde_achsen_osm.KATEGORIEN → Liste von Bedingungslisten [(schlüssel, regex), …] (alle müssen gelten)."""
    aus = []
    for _, f in kategorien:
        bed = []
        for schl, op, wert in re.findall(r'\["(\w+)"(~|=)"(.+?)"\]', f):
            bed.append((schl, re.compile(wert if op == '~' else '^' + re.escape(wert) + '$')))
        aus.append(bed)
    return aus


def passt(tags, filter_):
    """Trifft ein Objekt mit Namen eine der Kategorien? (wie node/way/relation<filter>["name"] bei Overpass)"""
    for bed in filter_:
        if all(k in tags and r.search(tags[k]) for k, r in bed):
            return True
    return False


def duenn(punkte, n):
    if len(punkte) <= n:
        return punkte
    schritt = (len(punkte) - 1) / (n - 1)
    return [punkte[round(i * schritt)] for i in range(n)]


def blob(punkte):
    a = array.array('d')
    for lon, lat in punkte:
        a.append(lon); a.append(lat)
    return a.tobytes()


def punkte_aus(b):
    a = array.array('d'); a.frombytes(b)
    return [(a[i], a[i + 1]) for i in range(0, len(a), 2)]


def bauen(pfade):
    import osmium
    from osmium import filter as of
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gemeinde_achsen_osm as ga
    filter_ = filter_lesen(ga.KATEGORIEN)
    schluessel = sorted({k for bed in filter_ for k, _ in bed} | {'waterway', 'route'})
    os.makedirs(ORDNER, exist_ok=True)
    db = sqlite3.connect(INDEX)
    db.executescript('''
      create table if not exists objekt(datei text, typ integer, id integer, tags text, minx real, miny real, maxx real, maxy real, punkte blob);
      create table if not exists grenze(datei text, id integer, stufe integer, name text, minx real, miny real, maxx real, maxy real, wkb blob);
      create table if not exists datei(datei text primary key, stand text, gebaut text, objekte integer, grenzen integer);
      create index if not exists objekt_box on objekt(minx, maxx);
    ''')
    for pfad in pfade:
        name = os.path.basename(pfad)
        t0 = time.time()
        db.execute('delete from objekt where datei=?', (name,)); db.execute('delete from grenze where datei=?', (name,))
        zeilen = []

        def merken(typ, o_id, tags, punkte):
            if not punkte:
                return
            xs = [p[0] for p in punkte]; ys = [p[1] for p in punkte]
            zeilen.append((name, typ, o_id, json.dumps(tags, ensure_ascii=False), min(xs), min(ys), max(xs), max(ys), blob(punkte)))

        # 1) Relationen: Kategorien (Schutzgebiet, Industrie …) und Fernwege; ihre Mitgliedswege liefern später die Punkte
        rel, weg_fuer = {}, {}
        for o in osmium.FileProcessor(pfad, osmium.osm.RELATION).with_filter(of.KeyFilter('name')):
            tags = dict(o.tags)
            if not (passt(tags, filter_) or tags.get('route') in ('hiking', 'bicycle')):
                continue
            wege = [m.ref for m in o.members if m.type == 'w']
            knoten = [m.ref for m in o.members if m.type == 'n']
            rel[o.id] = {'tags': tags, 'wege': wege, 'knoten': set(knoten), 'punkte': []}
            for w in wege:
                weg_fuer.setdefault(w, []).append(o.id)
        print('%s: %d Relationen, %d Mitgliedswege  %.0f s' % (name, len(rel), len(weg_fuer), time.time() - t0), flush=True)

        # 2) Knoten mit Namen (und Knoten, die Mitglied einer Relation sind)
        knoten_fuer = {}
        for r_id, r in rel.items():
            for k in r['knoten']:
                knoten_fuer.setdefault(k, []).append(r_id)
        n_k = 0
        for o in osmium.FileProcessor(pfad, osmium.osm.NODE).with_filter(of.KeyFilter('name')):
            tags = dict(o.tags)
            if passt(tags, filter_):
                merken(TYP['n'], o.id, tags, [(o.location.lon, o.location.lat)]); n_k += 1
        if knoten_fuer:
            for o in osmium.FileProcessor(pfad, osmium.osm.NODE).with_filter(of.IdFilter(list(knoten_fuer))):
                for r_id in knoten_fuer.get(o.id, ()):
                    rel[r_id]['punkte'].append((o.location.lon, o.location.lat))
        print('%s: %d Knoten  %.0f s' % (name, n_k, time.time() - t0), flush=True)

        # 3) Wege (mit Knotenkoordinaten): eigene Treffer, Flüsse/Bäche, Mitgliedswege der Relationen
        n_w = 0
        for o in osmium.FileProcessor(pfad, osmium.osm.NODE | osmium.osm.WAY).with_locations().with_filter(of.EntityFilter(osmium.osm.WAY)):
            mitglied = weg_fuer.get(o.id)
            eigen = False
            if 'name' in o.tags:
                tags = dict(o.tags)
                eigen = passt(tags, filter_) or tags.get('waterway') in ('river', 'stream')
            if not (mitglied or eigen):
                continue
            pkt = [(n.lon, n.lat) for n in o.nodes if n.location.valid()]
            if not pkt:
                continue
            if eigen:
                merken(TYP['w'], o.id, tags, duenn(pkt, WEG_PUNKTE)); n_w += 1
            if mitglied:
                drei = duenn(pkt, 30)  # 2026-12-02: 3 Punkte je Weg ließen 0,7 % der Fernwege/Schutzgebiete aus
                for r_id in mitglied:
                    rel[r_id]['punkte'].extend(drei)
        print('%s: %d Wege  %.0f s' % (name, n_w, time.time() - t0), flush=True)
        for r_id, r in rel.items():
            merken(TYP['r'], r_id, r['tags'], duenn(r['punkte'], REL_PUNKTE))
        db.executemany('insert into objekt values(?,?,?,?,?,?,?,?,?)', zeilen)

        # 4) Verwaltungsgrenzen als Flächen: 4 (Land, für die Abdeckungsprüfung), 8 (Gemeinde), 9/10 (Ortsteile)
        from shapely import wkb as swkb
        fab = osmium.geom.WKBFactory()
        grenzen = []
        fp = (osmium.FileProcessor(pfad).with_areas(of.TagFilter(('boundary', 'administrative')))
              .with_filter(of.EntityFilter(osmium.osm.AREA)).with_filter(of.TagFilter(('boundary', 'administrative'))))
        for o in fp:
            stufe = o.tags.get('admin_level')
            if stufe not in ('4', '8', '9', '10') or o.from_way():
                continue
            try:
                g = swkb.loads(fab.create_multipolygon(o), hex=True)
            except Exception as e:
                print('  Grenze %s (%s): %s' % (o.tags.get('name'), o.orig_id(), e)); continue
            x0, y0, x1, y1 = g.bounds
            grenzen.append((name, o.orig_id(), int(stufe), o.tags.get('name', ''), x0, y0, x1, y1, g.wkb))
        db.executemany('insert into grenze values(?,?,?,?,?,?,?,?,?)', grenzen)
        stand = time.strftime('%Y-%m-%d %H:%M', time.localtime(os.path.getmtime(pfad)))
        db.execute('insert or replace into datei values(?,?,?,?,?)', (name, stand, time.strftime('%Y-%m-%d %H:%M'), len(zeilen), len(grenzen)))
        db.commit()
        print('%s: %d Objekte, %d Grenzen  %.0f s' % (name, len(zeilen), len(grenzen), time.time() - t0), flush=True)
    db.close()
    print('Fertig', time.strftime('%H:%M:%S'))


# ── Abfrage ────────────────────────────────────────────────────────────────────

_db = None


def _verbindung():
    global _db
    if _db is None:
        if not os.path.exists(INDEX):
            sys.exit('Geofabrik-Index fehlt: %s – bauen mit scripts/data-fetch/osm_geofabrik.py bauen <land>.osm.pbf' % INDEX)
        _db = sqlite3.connect(INDEX)
    return _db


def _grenze(lat, lon, stufe):
    from shapely import wkb as swkb
    from shapely.geometry import Point
    p = Point(lon, lat)
    treffer = []
    for (b,) in _verbindung().execute('select wkb from grenze where stufe=? and minx<=? and maxx>=? and miny<=? and maxy>=?',
                                      (stufe, lon, lon, lat, lat)):
        g = swkb.loads(b)
        if g.contains(p):
            treffer.append(g)
    # mehrere Flächen derselben Stufe um einen Punkt (Überlappung im Auszug): wie Overpass die Vereinigung
    if len(treffer) > 1:
        from shapely.ops import unary_union
        return unary_union(treffer)
    return treffer[0] if treffer else None


def _elemente(box, innen):
    x0, y0, x1, y1 = box
    aus = []
    for typ, o_id, tags, b in _verbindung().execute(
            'select typ, id, tags, punkte from objekt where minx<=? and maxx>=? and miny<=? and maxy>=?', (x1, x0, y1, y0)):
        if any(innen(lon, lat) for lon, lat in punkte_aus(b)):
            aus.append((typ, o_id, tags))
    aus = sorted(set(aus))  # ein Objekt in zwei Länderauszügen (Grenzlage) nur einmal; Reihenfolge wie Overpass
    return [{'type': ('node', 'way', 'relation')[t], 'id': i, 'tags': json.loads(tg)} for t, i, tg in aus]


def holen(einheit, lat, lon):
    """Ersatz für gemeinde_achsen_osm.holen: ({'elements': […]}, 'Gemeindegrenze' | 'Umkreis' | 'nichts')."""
    from shapely.geometry import Point
    from shapely.prepared import prep
    if _grenze(lat, lon, 4) is None:
        sys.exit('Geofabrik-Index deckt %.4f,%.4f nicht ab (Land nicht geladen): %s' % (lat, lon, stand(aus=False)))
    ortsteil = einheit.startswith('Ortsteil')
    for stufe in ([10, 9] if ortsteil else [8]):
        g = _grenze(lat, lon, stufe)
        if g is None:
            continue
        gp = prep(g)
        el = _elemente(g.bounds, lambda x, y: gp.contains(Point(x, y)))
        if el:
            return {'elements': el}, 'Gemeindegrenze'
    radius = 2000 if ortsteil else 3000
    dy = radius / 111320.0
    dx = dy / math.cos(math.radians(lat))
    kx = 111320.0 * math.cos(math.radians(lat))
    el = _elemente((lon - dx, lat - dy, lon + dx, lat + dy),
                   lambda x, y: math.hypot((x - lon) * kx, (y - lat) * 111320.0) <= radius)
    return ({'elements': el}, 'Umkreis') if el else ({'elements': []}, 'nichts')


def stand(aus=True):
    zeilen = ['%s  Stand %s  gebaut %s  %d Objekte, %d Grenzen' % z for z in _verbindung().execute('select * from datei order by datei')]
    if aus:
        print('\n'.join(zeilen) or 'Index leer')
    return '; '.join(zeilen)


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'bauen':
        bauen(sys.argv[2:])
    elif len(sys.argv) == 2 and sys.argv[1] == 'stand':
        stand()
    else:
        sys.exit(__doc__)
