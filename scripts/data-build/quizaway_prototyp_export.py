"""QuizAway Reise-Modus: Vorrat beider Räume für den Fahrt-Prototyp exportieren (apps/quizaway-reise/daten.js).

Liest je Raum vorrat-liste.json (welche Karten im Vorrat sind), die geprüften Fassungen (karten-geprueft/<lauf>/<ort>.md),
die Orts-Anschlüsse des jüngsten Kartenlaufs, Grunddaten (Name, Koordinaten) und kuratierung.json (Reihe des Kartensatzes
für den Tisch = erste Karte je Ort). Schreibt eine JavaScript-Datei (window.QA_DATEN = {...}), damit die Seite auch ohne
Server läuft. Karten, deren Lösung sich nicht lesen lässt, bleiben draußen und werden gemeldet.

Aufruf:  python -X utf8 scripts/data-build/quizaway_prototyp_export.py
"""
import io
import json
import math
import os
import re
import sys

WURZEL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GA = os.path.join(WURZEL, 'data', 'gemeinde-achsen')
ZIEL = os.path.join(WURZEL, 'apps', 'quizaway-reise', 'daten.js')
# Raum: Ordner, Anzeigename, Lauf mit den Orts-Anschlüssen, Lauf der Tisch-Reihe
RAEUME = [('iter1', 'Freiburg und Umland', 'v0.6', 'v0.5'), ('neuwied', 'Rhein und Wied', 'v0.7', 'v0.7'),
          ('bahn', 'Freiburg–Neuwied und Umgebung (Bahn und Auto)', 'v0.8', 'v0.8')]
KOPF = {'v0.4': 'Vorschlag'}


def lies(pfad):
    with io.open(pfad, encoding='utf-8') as f:
        return f.read()


def abschnitte(text, kopf):
    teile = re.split(r'^##\s*%s\s*(\d+)\s*$' % kopf, text, flags=re.M)
    return {int(teile[i]): re.split(r'^##\s*(?:STECKBRIEF|ORTS-ANSCHLUSS|NICHT VERWENDET|UNGEREGELT)', teile[i + 1], flags=re.M)[0]
            for i in range(1, len(teile), 2)}


def steckbrief_lesen(text):
    """v0.9 Ortsporträt: '## STECKBRIEF' mit Zeilen 'FACETTE: Text' → Liste [{facette, text}]."""
    m = re.search(r'^##\s*STECKBRIEF\s*\n(.*?)(?=^##\s|\Z)', text, flags=re.S | re.M)
    aus = []
    for z in (m.group(1) if m else '').strip().split('\n'):
        mm = re.match(r'^\s*-?\s*([A-ZÄÖÜ]+):\s*(.+)$', z.strip())
        if mm:
            aus.append({'facette': mm.group(1), 'text': ' '.join(mm.group(2).split())})
    return aus


def feld(text, name):
    m = re.search(r'^%s:[ \t]*(.*?)(?=^[A-ZÄÖÜ][A-ZÄÖÜ -]+:|\Z)' % name, text, flags=re.S | re.M)
    return m.group(1).strip() if m else ''


def karte_lesen(text):
    vorn = [z.strip() for z in feld(text, 'VORDERSEITE').split('\n') if z.strip()]
    rueck_ganz = feld(text, 'RÜCKSEITE')
    rueck, _, quelle = rueck_ganz.partition('\nQuelle:')
    if not quelle:
        m = re.search(r'^(.*?)\s*Quelle:\s*(.*)$', rueck_ganz, flags=re.S)
        rueck, quelle = (m.group(1), m.group(2)) if m else (rueck_ganz, '')
    rueck = ' '.join(rueck.split())
    familie = feld(text, 'FAMILIE').split()[0].upper() if feld(text, 'FAMILIE') else '?'
    optionen = [re.sub(r'^\d[.):]?\s+', '', z) for z in vorn[2:] if re.match(r'^\d[.):]?\s', z)]
    frage = ' '.join(z for z in vorn[2:] if not re.match(r'^\d[.):]?\s', z))
    # Leiter: "Höher bis Stufe N" ist die Formel; Kartenläufe schreiben je nach Frage auch "Größer/Mehr/Älter bis Stufe N"
    m = re.search(r'(Richtig war|Die Lüge war|(?:Höher|Größer|Mehr|Älter) bis Stufe)\s*(\d)', rueck)
    if not m:
        return None
    art = 'leiter' if m.group(1).endswith('bis Stufe') else {'Richtig war': 'richtig', 'Die Lüge war': 'luege'}[m.group(1)]
    if 'LEITER' in familie:
        art = 'leiter'
    # v0.9 Ortsporträt: Facette, Charakteristikum und Rang (1 = beste Karte zuerst); ältere Karten haben sie nicht
    rang = re.match(r'(\d+)', feld(text, 'RANG') or '')
    extra = {k: v for k, v in (('facette', (feld(text, 'FACETTE').split() or [''])[0].upper() or None),
                               ('charakteristikum', feld(text, 'CHARAKTERISTIKUM') or None),
                               ('rang', int(rang.group(1)) if rang else None)) if v}
    return dict(extra, **{'familie': 'Leiter' if art == 'leiter' else familie, 'sorte': (feld(text, 'SORTE').split() or ['Geschichte'])[0],
            'ort': vorn[0], 'steckbrief': vorn[1] if len(vorn) > 1 else '', 'frage': frage, 'optionen': optionen,
            'art': art, 'loesung': int(m.group(2)), 'rueckseite': rueck,
            'quelle': ' '.join(quelle.split()).replace('Quelle: ', ''),
            'faktencheck': (feld(text, 'FAKTENCHECK').split(' – ')[0] or 'ungeprüft').strip()})


# Spaziergang-Modus (Mike 2026-10-27): eine Karte, deren Fakt von einer Ortsseite mit Koordinaten stammt (visit.freiburg.de),
# bekommt einen Punkt [lat, lon, Name]; zu Fuß kommt sie, wenn man dort steht. Fakt-Kennung → fakten/<stamm>.txt → QUELLE.
# Friedrichshain (Mike 2026-11-27): Punkte aus Wikipedia-Artikeln mit Koordinaten, gleiches Format.
POIS = [os.path.join(GA, 'freiburg-vertiefung', 'visit', 'pois.json'),
        os.path.join(GA, 'berlin-vertiefung', 'pois.json')]
_pois, _fakten = None, {}


def punkt(iter_, text):
    global _pois
    if _pois is None:
        _pois = {p['url']: p for pfad in POIS if os.path.exists(pfad) for p in json.loads(lies(pfad))}
    m = re.match(r'([^\s/]+)/(\d+)', feld(text, 'FAKT-ID'))
    if not m or not _pois:
        return None
    stamm, nr = m.groups()
    pfad = os.path.join(iter_, 'fakten', stamm + '.txt')
    if pfad not in _fakten:
        _fakten[pfad] = {}
        if os.path.exists(pfad):
            for b in re.split(r'^---\s*$', lies(pfad), flags=re.M):
                k = re.search(r'^ID:\s*\S+/(\d+)', b, flags=re.M)
                q = re.search(r'QUELLE:\s*(\S+)', b)
                if k and q:
                    _fakten[pfad][k.group(1)] = q.group(1)
    p = _pois.get(_fakten[pfad].get(nr))
    return [round(p['lat'], 5), round(p['lon'], 5), p['name']] if p and p.get('lat') else None


def km(a, b):
    p1, p2 = math.radians(a['lat']), math.radians(b['lat'])
    d = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(b['lon'] - a['lon']) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(d))


def main():
    daten, fehler = {'stand': '', 'raeume': []}, []
    for ordner, anzeige, lauf_anschluss, lauf_reihe in RAEUME:
        iter_ = os.path.join(GA, ordner)
        grund = {o['slug']: o for o in json.loads(lies(os.path.join(iter_, 'grunddaten.json')))['orte'] if o['rolle'] == 'ziel'}
        vorrat = json.loads(lies(os.path.join(iter_, 'vorrat-liste.json')))
        kur = json.loads(lies(os.path.join(iter_, 'kuratierung.json')))
        reihe = kur.get('kartensatz', {}).get('reihe', {})
        # Herausnahme ohne Modell (kuratierung.json "raus": je Ort Liste {lauf, karte, grund}), z. B. Wahlbeteiligungs-
        # Karten ohne deutlichen Abstand zum Landeswert (Mike 2026-10-19)
        raus = {(slug, e['lauf'], e['karte']) for slug, liste in kur.get('raus', {}).items() for e in liste}
        pfad_b = os.path.join(iter_, 'anschluss-berichtigt.json')
        berichtigt = json.loads(lies(pfad_b)) if os.path.exists(pfad_b) else {}
        pfad_u = os.path.join(iter_, 'anschluesse-umkreis.json')
        umkreis = json.loads(lies(pfad_u))['anschluesse'] if os.path.exists(pfad_u) else {}
        orte, vorher = [], None
        # Reihenfolge der Fahrt: orte.json, wo es sie gibt (Raum bahn: Nummern 01–10 Messorte, 11–29 Ausbau), sonst Slug
        pfad_o = os.path.join(iter_, 'orte.json')
        reihe_orte = [o[0] for o in json.loads(lies(pfad_o))['orte'] if o[0] in grund] if os.path.exists(pfad_o) else sorted(grund)
        # breiteres Zielfenster für Städte abseits der Autobahn (Mike 2026-10-13: bis 7 km, z. B. Jena, Gotha, Potsdam)
        korridor = json.loads(lies(pfad_o)).get('korridor_m', {}) if os.path.exists(pfad_o) else {}
        # nur Orte mit Karten im Vorrat (im Raum bahn laufen die Ausbau-Orte noch)
        reihe_orte = [s for s in reihe_orte if any(x['ort'] == s for x in vorrat)]
        for slug in reihe_orte:
            g = grund[slug]
            karten = []
            for v in [x for x in vorrat if x['ort'] == slug and (slug, x['lauf'], x['karte']) not in raus]:
                pfad = os.path.join(iter_, 'karten-geprueft', v['lauf'], slug + '.md')
                roh = abschnitte(lies(pfad), KOPF.get(v['lauf'], 'Karte'))[v['karte']]
                k = karte_lesen(roh)
                if not k:
                    fehler.append('%s %s %s %d: Lösung nicht lesbar' % (ordner, slug, v['lauf'], v['karte']))
                    continue
                k['id'] = '%s/%s/%d' % (slug, v['lauf'], v['karte'])
                pk = punkt(iter_, roh)
                if pk:
                    k['punkt'] = pk
                k['tisch'] = (v['lauf'] == lauf_reihe and reihe.get(slug) == v['karte'])
                karten.append(k)
            anschluss, steckbrief = [], []
            # ein Ort mit Ortsporträt-Karten (v0.9) hat seinen Anschluss und Steckbrief in dessen geprüfter Fassung
            # (Zusatzkarten einer Vertiefung, Lauf …-tief, haben weder Steckbrief noch Anschluss)
            lauf_ort = max((x['lauf'] for x in vorrat if x['ort'] == slug and '-tief' not in x['lauf']), default=lauf_anschluss)
            pfad = os.path.join(iter_, 'karten-geprueft', lauf_ort, slug + '.md')
            if os.path.exists(pfad):
                m = re.search(r'^## ORTS-ANSCHLUSS\s*\n(.*?)(?=^## |\Z)', lies(pfad), flags=re.S | re.M)
                if m:
                    anschluss = [z.strip(' -') for z in m.group(1).strip().split('\n') if z.strip() and not z.lower().startswith('keiner')]
                steckbrief = steckbrief_lesen(lies(pfad))
            # Der Anschluss des Kartenlaufs gilt nur für den Vorgänger, den seine Eingabe als LETZTER_PIN hatte; ist auf
            # der Fahrt ein anderer Ort davor (Raum bahn nach dem Ausbau), entfällt er
            pfad_e = os.path.join(iter_, 'eingabe-' + lauf_ort, slug + '.txt')
            if anschluss and vorher and os.path.exists(pfad_e):
                m = re.search(r'^LETZTER_PIN:\s*(.*?)\s*\(', lies(pfad_e), flags=re.M)
                if m and m.group(1) != grund[vorher]['name']:
                    anschluss = []
            # berichtigte Fassung (Alltagssprache, beide Orte beim Namen; Mike 2026-10-03) geht vor; mit "von" nur für
            # genau diesen Vorgänger
            b = berichtigt.get(slug)
            if isinstance(b, dict):
                anschluss = b['zeilen'] if b.get('von') == vorher else []
            elif b:
                anschluss = b
            # der Prüfvermerk „(Namensteil)“ ist für den Faktencheck, nicht für den Bildschirm
            anschluss = [re.sub(r'\s*\(Namensteil\)\s*$', '', z) for z in anschluss]
            # Anschlüsse in alle Richtungen (Mike 2026-10-07): gerechnete je Nachbarort im Umkreis, darüber die Handzeile
            # für ihr Ortspaar; der Prototyp zeigt die, deren „von“ der zuvor gespielte Ort ist
            anschluesse = {v: z for v, z in umkreis.get(slug, {}).items() if v in reihe_orte}
            if isinstance(b, dict) and b.get('von') in reihe_orte:
                anschluesse[b['von']] = [re.sub(r'\s*\(Namensteil\)\s*$', '', z) for z in b['zeilen']]
            if anschluss and vorher:
                anschluesse[vorher] = anschluss
            ort = {'slug': slug, 'name': g['name'], 'lat': g['lat'], 'lon': g['lon'], 'karten': karten,
                   'anschluss_von': vorher, 'anschluss': anschluss, 'anschluesse': anschluesse,
                   # Gemeindeschlüssel: im GPS-Modus ersetzt ein Ort mit Geschichten-Karten die Grundversorgung derselben
                   # Gemeinde (ein Ortsteil wie Zähringen nicht die Stadt Freiburg)
                   'ags': g.get('gemeindeschluessel'), 'ortsteil': g.get('einheit', '').startswith('Ortsteil')}
            if steckbrief:
                ort['steckbrief'] = steckbrief
            if slug in korridor:
                ort['korridor'] = korridor[slug]
            if vorher:
                ort['km_vom_vorigen'] = round(km(grund[vorher], g), 1)
            orte.append(ort)
            vorher = slug
        daten['raeume'].append({'id': ordner, 'name': anzeige, 'orte': orte})
        print('%-8s %2d Orte, %3d Karten, Tisch-Reihe %d' % (ordner, len(orte), sum(len(o['karten']) for o in orte),
                                                            sum(1 for o in orte for k in o['karten'] if k['tisch'])))
    os.makedirs(os.path.dirname(ZIEL), exist_ok=True)
    with io.open(ZIEL, 'w', encoding='utf-8', newline='\n') as f:
        f.write('// Erzeugt von scripts/data-build/quizaway_prototyp_export.py – nicht von Hand ändern.\n')
        f.write('window.QA_DATEN = ' + json.dumps(daten, ensure_ascii=False, indent=0) + ';\n')
    print('geschrieben:', ZIEL, os.path.getsize(ZIEL), 'Bytes')
    for f in fehler:
        print('  -', f)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
