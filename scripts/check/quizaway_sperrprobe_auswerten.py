"""Sperrprobe auswerten (Implementierungsplan Phase 1a v0.2, Schritt S5).

Liest ein Fahrtprotokoll der App (ab Build 105, aus „Protokoll kopieren“) und beantwortet die Frage der Sperrprobe:
Kamen bei verdeckter Seite (gesperrter Bildschirm) Fixe in JavaScript an, und lief der Takt?
Bezugsgröße ist die native Spur des Plugins – jede Position, die der Dienst erhielt, auch wenn die Seite stand.

Urteil je verdecktem Abschnitt ab 30 s Dauer:
  trägt        Seite bekam mindestens 80 % der nativen Fixe, und der Takt lief (mindestens 80 % der Fixe)
  trägt nicht  native Fixe vorhanden, aber die Seite bekam weniger als 20 % davon oder keinen Takt
  unklar       dazwischen, oder im Abschnitt gab es auch nativ keine Fixe (dann fehlt die Ortung, nicht die Seite)
Koordinaten werden nicht ausgegeben.

Aufruf: python -I -X utf8 scripts/check/quizaway_sperrprobe_auswerten.py <protokoll.json>
"""
import json
import sys
from datetime import datetime


def uhr(t):
    return datetime.fromtimestamp(t).strftime('%H:%M:%S')


def main(pfad):
    p = json.load(open(pfad, encoding='utf-8'))
    m, nativ = p.get('messung'), p.get('native_spur')
    print(f"Protokoll: Build {p.get('build')} · Umgebung {p.get('umgebung')} · Quelle {p.get('quelle')} · Fragen {len(p.get('fragen') or [])}")
    if not m:
        print('FEHLER: keine Messung im Protokoll (Fahrt ohne echte Ortung oder Build vor 105).')
        return 2
    bis = m.get('bis') or max([m['ab']] + [x['t'] for x in (nativ or [])])
    print(f"Fahrt {uhr(m['ab'])}–{uhr(bis)} ({(bis - m['ab']) / 60:.1f} min) · Fixe in der Seite {m['fixe']} · Takte {m['takte']} · "
          f"native Fixe {len(nativ) if nativ is not None else 'keine Spur'} · größter Verzug Fix→Seite {m.get('verzug_max', 0)} s")
    if nativ is None:
        print('Hinweis: ohne native Spur fehlt die Bezugsgröße; die Abschnitte werden nur gezählt.')
    nat = sorted(x['t'] for x in (nativ or []))

    def nativ_in(a, b):
        return sum(1 for t in nat if a <= t <= b)

    abschnitte = list(m.get('verdeckt') or [])
    if m.get('offen'):
        abschnitte.append(dict(m['offen'], bis=bis, offen=True))
    print('\nVerdeckte Abschnitte (Seite nicht sichtbar):')
    urteile = []
    if not abschnitte:
        print('  keine – die Seite meldete sich nie als verdeckt. Entweder war der Bildschirm nie gesperrt, oder das')
        print('  Sichtbarkeits-Signal bleibt bei Sperre aus; dann gilt die Minuten-Tabelle zusammen mit der notierten Sperrzeit.')
    for a in abschnitte:
        dauer, n = a['bis'] - a['ab'], nativ_in(a['ab'], a['bis'])
        if dauer < 30:
            urteil = 'zu kurz'
        elif nativ is None or n == 0:
            urteil = 'unklar (keine nativen Fixe im Abschnitt)'
        elif a['fixe'] >= 0.8 * n and a['takte'] >= 0.8 * a['fixe']:
            urteil = 'trägt'
        elif a['fixe'] < 0.2 * n or a['takte'] == 0:
            urteil = 'trägt nicht'
        else:
            urteil = 'unklar'
        urteile.append(urteil)
        print(f"  {uhr(a['ab'])}–{uhr(a['bis'])} ({dauer:4d} s){' offen' if a.get('offen') else ''}: Seite {a['fixe']:4d} Fixe, {a['takte']:4d} Takte, "
              f"{a.get('hinweise', 0)} Hinweise · nativ {n:4d} Fixe → {urteil}")

    print('\nJe Minute ab Fahrtbeginn (Seite Fixe / Seite Takte / native Fixe):')
    minuten = m.get('minuten') or []
    zeilen = []
    for i in range(max(len(minuten), int((bis - m['ab']) // 60) + 1)):
        s = minuten[i] if i < len(minuten) and minuten[i] else {'fixe': 0, 'takte': 0}
        zeilen.append(f"{i:3d}: {s['fixe']:3d}/{s['takte']:3d}/{nativ_in(m['ab'] + i * 60, m['ab'] + i * 60 + 59):3d}")
    for k in range(0, len(zeilen), 6):
        print('  ' + '   '.join(zeilen[k:k + 6]))

    for name, titel in (('takt_luecken', 'Taktlücken über 5 s'), ('fix_luecken', 'Fixlücken über 30 s')):
        ll = m.get(name) or []
        print(f"\n{titel}: {len(ll)}" + ('' if not ll else ' – ' + ', '.join(f"{uhr(x['ab'])} {x['dauer']} s{' verdeckt' if x.get('verdeckt') else ''}" for x in ll[:12])
                                        + (' …' if len(ll) > 12 else '')))
    hinw = m.get('hinweise') or []
    print(f"Hinweise: {len(hinw)}, davon bei verdeckter Seite {sum(1 for h in hinw if h.get('verdeckt'))}")
    print('App-Ereignisse: ' + (', '.join(f"{uhr(x['t'])} {x['art']}" for x in (m.get('app') or [])) or 'keine'))
    akku = m.get('akku') or []
    if len(akku) >= 2 and akku[-1]['t'] > akku[0]['t']:
        h = (akku[-1]['t'] - akku[0]['t']) / 3600
        print(f"Akku: {akku[0]['prozent']} % → {akku[-1]['prozent']} % in {h * 60:.0f} min"
              + (f" = {(akku[0]['prozent'] - akku[-1]['prozent']) / h:.1f} %/h" if not any(a.get('laedt') for a in akku) else ' (Gerät lud, kein Verbrauchswert)'))
    else:
        print('Akku: zu wenige Werte')

    gewertet = [u for u in urteile if u in ('trägt', 'trägt nicht') or u.startswith('unklar')]
    print('\nUrteil der Sperrprobe: ', end='')
    if not gewertet:
        print('nicht entscheidbar – kein verdeckter Abschnitt ab 30 s. Minuten-Tabelle mit der notierten Sperrzeit lesen.')
        return 1
    if all(u == 'trägt' for u in gewertet):
        print('Schritt a TRÄGT in dieser Probe – bei verdeckter Seite kamen die Fixe an und der Takt lief.')
        return 0
    if any(u == 'trägt nicht' for u in gewertet):
        print('Schritt a TRÄGT NICHT – bei verdeckter Seite kamen native Fixe, aber nicht in der Seite.')
        return 3
    print('unklar – siehe Abschnitte.')
    return 1


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main(sys.argv[1]))
