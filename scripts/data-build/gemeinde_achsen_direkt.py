"""Gemeinde-Achsen: Modellstufen als direkter, isolierter Aufruf (Kosten-Pareto H2; Spielkonzept v0.3.1 §8 Nr. 9).

Je Ort ein `claude -p` ohne Werkzeuge, in einem leeren Arbeitsordner außerhalb des Repos (kein Projektgedächtnis),
mit Tokenzählung aus der JSON-Ausgabe. Stufen:
  extraktion  Prompt <raum>/prompt-stufe1-v0.6.txt, Eingabe quellen-amtlich/<slug>.txt; bei dünner amtlicher Quelle
              (unter WIKI_AB Zeichen) kommt der Wikipedia-Text als eigener Abschnitt dazu. Ausgabe extraktion/<slug>.txt
  karten      Prompt <raum>/prompt-karten-v0.8.txt, Eingabe eingabe-v0.8/<slug>.txt. Ausgabe karten-v0.8/<slug>.md
  pruefung    Prompt <raum>/prompt-pruefung-v0.1.txt (Prüfstufe 1: Abgleich mit dem Quelltext, ohne Netz), Eingabe
              Karten + Quelltexte. Ausgabe pruefung-v0.1/<slug>.md
  stufe2      Prompt <raum>/prompt-stufe2-v0.1.txt (Prüfstufe 2: Netzsuche, nur WebSearch und WebFetch erlaubt), Eingabe
              nur die Karten, die Stufe 1 mit URTEIL stufe2 weitergereicht hat, samt dem, was offen ist. Orte ohne solche
              Karten laufen nicht. Ausgabe stufe2-v0.1/<slug>.md
  gegenprobe  Prompt <raum>/prompt-gegenprobe-v0.1.txt: volle Netzprüfung der Karten, die gegenprobe-auswahl.json für
              den Ort nennt (Stichprobe aus den in Stufe 1 bestätigten). Ausgabe gegenprobe-v0.1/<slug>.md
Aufwand je Aufruf: <raum>/aufwand/<stufe>[-<tag>]-<slug>.json (Modell, Token, Kosten, Dauer).
--tag X hängt X an die Ordner der Karten und Prüfungen (karten-v0.8-X, pruefung-v0.1-X): derselbe Ablauf mit
einem anderen Modell, ohne die erste Fassung zu überschreiben.

Aufruf:  GA_RAUM=bahn python -X utf8 scripts/data-build/gemeinde_achsen_direkt.py <stufe> [--model haiku] [--parallel 4] [slugs]
"""
import concurrent.futures
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

WURZEL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAUM = os.path.join(WURZEL, 'data', 'gemeinde-achsen', os.environ.get('GA_RAUM', 'iter1'))
WIKI_AB = 12000
VERBOTEN = 'Bash,Read,Write,Edit,Glob,Grep,WebSearch,WebFetch,Agent,Task,NotebookEdit,TodoWrite'
# Ortsporträt (2026-10-19): GA_PROMPT_EXTRAKTION=prompt-stufe1-v0.7.txt, GA_PORTRAET=1 (ZEUGEN-Block aus osm/ vor den
# Quelltexten, Wikipedia immer dabei), GA_EINGABE=eingabe-v0.9, GA_PROMPT_KARTEN=prompt-karten-v0.9.txt
PORTRAET = os.environ.get('GA_PORTRAET') == '1'
EINGABE = os.environ.get('GA_EINGABE', 'eingabe-v0.8')
# Vertiefung (Freiburg, Mike 2026-10-27): zusätzliche Karten zu einem Ort, der schon Karten hat. GA_VERTIEFUNG=1: die Extraktion
# liest nur quellen-vertiefung/<slug>.txt und schreibt extraktion/<slug>-tief.txt (eigene Fakt-Kennungen); die Prüfstufe 1
# bekommt diese Quelltexte dazu. Karten und Prüfungen laufen mit --tag tief, Eingabe GA_EINGABE=eingabe-v0.9-tief.
VERTIEFUNG = os.environ.get('GA_VERTIEFUNG') == '1'
# weitere Runde desselben Orts (Altstadt Runde 2): GA_TIEF=tief2 → quellen-vertiefung/<slug>-tief2.txt, extraktion/<slug>-tief2.txt
TIEF = os.environ.get('GA_TIEF', 'tief')


def quellen_tief(slug):
    return os.path.join(RAUM, 'quellen-vertiefung', slug + ('' if TIEF == 'tief' else '-' + TIEF) + '.txt')
STUFEN = {
    'extraktion': (os.environ.get('GA_PROMPT_EXTRAKTION', 'prompt-stufe1-v0.6.txt'), 'extraktion', '.txt'),
    # GA_PROMPT_KARTEN / GA_PROMPT_PRUEFUNG wählen eine spätere Prompt-Fassung (v0.8.1, v0.2: Zahlenregel nach der
    # Gegenprobe, Mike 2026-10-03); die Ausgabeordner bleiben, die Fassung steht im Aufwand-Protokoll
    'karten': (os.environ.get('GA_PROMPT_KARTEN', 'prompt-karten-v0.8.txt'), 'karten-v0.8', '.md'),
    'pruefung': (os.environ.get('GA_PROMPT_PRUEFUNG', 'prompt-pruefung-v0.1.txt'), 'pruefung-v0.1', '.md'),
    'stufe2': ('prompt-stufe2-v0.1.txt', 'stufe2-v0.1', '.md'),
    'gegenprobe': ('prompt-gegenprobe-v0.1.txt', 'gegenprobe-v0.1', '.md'),
}
TAG = ''   # main() setzt '-<tag>'


def kd(name):
    """Ordner einer Fassung: karten-v0.8, pruefung-v0.1, stufe2-v0.1 mit Tag."""
    return name + TAG
# Prüfstufe 2 darf ins Netz, sonst nichts
VERBOTEN_STUFE2 = 'Bash,Read,Write,Edit,Glob,Grep,Agent,Task,NotebookEdit,TodoWrite'


def abschnitte(text):
    """'## Karte N'-Abschnitte einer Datei als {N: Text}."""
    teile = re.split(r'^## Karte (\d+)\s*$', text, flags=re.M)
    return dict((int(teile[i]), teile[i + 1].strip()) for i in range(1, len(teile) - 1, 2))


def offen_stufe2(slug):
    pr = abschnitte(lies(os.path.join(RAUM, kd('pruefung-v0.1'), slug + '.md')))
    return sorted(n for n, t in pr.items() if re.search(r'^URTEIL:\s*stufe2', t, flags=re.M | re.I))


def lies(p):
    with io.open(p, encoding='utf-8') as f:
        return f.read()


def eingabe(stufe, slug, name, titel):
    if stufe == 'extraktion' and VERTIEFUNG:
        return lies(quellen_tief(slug))
    if stufe == 'extraktion':
        t = lies(os.path.join(RAUM, 'quellen-amtlich', slug + '.txt'))
        wiki = os.path.join(RAUM, 'quellen', slug + '.txt')
        if (len(t) < WIKI_AB or PORTRAET) and os.path.exists(wiki):
            t += '\n\n=== QUELLE: https://de.wikipedia.org/wiki/%s | Wikipedia ===\n%s' % (titel.replace(' ', '_'), lies(wiki))
        osm = os.path.join(RAUM, 'osm', slug + '.txt')
        if PORTRAET and os.path.exists(osm):
            t = lies(osm) + '\n' + t
        return t
    if stufe == 'karten':
        return lies(os.path.join(RAUM, EINGABE, slug + '.txt'))
    if stufe == 'stufe2':
        karten = abschnitte(lies(os.path.join(RAUM, kd('karten-v0.8'), slug + '.md')))
        pr = abschnitte(lies(os.path.join(RAUM, kd('pruefung-v0.1'), slug + '.md')))
        return '\n\n'.join('## Karte %d\n%s\n\nOFFEN NACH STUFE 1:\n%s' % (n, karten.get(n, ''), pr[n]) for n in offen_stufe2(slug))
    if stufe == 'gegenprobe':
        karten = abschnitte(lies(os.path.join(RAUM, kd('karten-v0.8'), slug + '.md')))
        return '\n\n'.join('## Karte %s %d\n%s' % (name, n, karten[n]) for n in auswahl(slug))
    if stufe == 'pruefung':
        tief = quellen_tief(slug)
        return ('=== KARTEN ===\n' + lies(os.path.join(RAUM, kd('karten-v0.8'), slug + '.md')) +
                '\n\n=== FAKTEN, AUS DENEN DIE KARTEN GEBAUT SIND ===\n' + lies(os.path.join(RAUM, EINGABE, slug + '.txt')) +
                '\n\n=== QUELLTEXTE ===\n' + (lies(tief) + '\n\n' if VERTIEFUNG and os.path.exists(tief) else '') +
                lies(os.path.join(RAUM, 'quellen-amtlich', slug + '.txt')))


def auswahl(slug):
    pfad = os.path.join(RAUM, 'gegenprobe-auswahl.json')
    return json.loads(lies(pfad)).get(slug, []) if os.path.exists(pfad) else []


# 2026-11-28: Rechner ohne D:\Programme\Git und ohne npm-claude.cmd (Git unter C:\Program Files, claude.exe in ~/.local/bin)
GIT_BASH = next((p for p in (r'D:\Programme\Git\bin\bash.exe', r'C:\Program Files\Git\bin\bash.exe') if os.path.exists(p)),
                r'D:\Programme\Git\bin\bash.exe')
CLAUDE = (shutil.which('claude.cmd') or shutil.which('claude')
          or next((p for p in (os.path.expanduser(r'~\.local\bin\claude.exe'),) if os.path.exists(p)), 'claude.cmd'))


def umgebung():
    env = dict(os.environ)
    for k in list(env):
        if (k.startswith('CLAUDE_CODE_') and k != 'CLAUDE_CODE_GIT_BASH_PATH') or k in (
                'ANTHROPIC_BASE_URL', 'CLAUDECODE', 'CLAUDE_AGENT_SDK_VERSION',
                # 2026-11-28: auf diesem Rechner ist ANTHROPIC_API_KEY systemweit gesetzt; die Läufe gehen übers Abo
                # (Tagesbudget in % Wochenlimit), nicht über API-Abrechnung
                'ANTHROPIC_API_KEY'):
            del env[k]
    env['CLAUDE_CODE_GIT_BASH_PATH'] = GIT_BASH
    return env


def lauf(stufe, slug, name, titel, modell, versuch=1):
    """Ein Aufruf; ein Kartenlauf mit weniger als MIN_KARTEN Karten (Zeitüberschreitung beim Dienst, oder nur der letzte
    Teil einer sehr langen Antwort kam an: Lahr, Heppenheim 2026-10-03) wird einmal wiederholt."""
    slug_, a = lauf_einmal(stufe, slug, name, titel, modell)
    if stufe == 'karten' and versuch == 1:
        pfad = os.path.join(RAUM, kd(STUFEN['karten'][1]), slug + '.md')
        n = len(re.findall(r'^## Karte \d+', lies(pfad), flags=re.M)) if os.path.exists(pfad) else 0
        if n < MIN_KARTEN:
            a2 = lauf(stufe, slug, name, titel, modell, versuch=2)[1]
            a2['wiederholt'] = {'erster_versuch_karten': n, 'erster_versuch': {k: a.get(k) for k in ('token_ein', 'token_aus', 'kosten_usd', 'sekunden', 'fehler')}}
            if 'token_ein' in a2:
                with io.open(os.path.join(RAUM, 'aufwand', '%s%s-%s.json' % (stufe, TAG, slug)), 'w', encoding='utf-8') as f:
                    json.dump(a2, f, ensure_ascii=False, indent=1)
            return slug, a2
    return slug_, a


MIN_KARTEN = 7 if not VERTIEFUNG else 3


def lauf_einmal(stufe, slug, name, titel, modell):
    prompt_datei, ordner, endung = STUFEN[stufe]
    if stufe in ('karten', 'pruefung', 'stufe2'):
        ordner = kd(ordner)
    anleitung = lies(os.path.join(RAUM, prompt_datei)).replace('{ORTSNAME}', name)
    text = ('Du bekommst eine Anleitung und eine Eingabe. Arbeite genau nach der Anleitung. Gib nur die Ausgabe im '
            'verlangten Format zurück, ohne Vorrede.\n\n=== ANLEITUNG ===\n' + anleitung + '\n\n=== EINGABE ===\n' +
            eingabe(stufe, slug, name, titel))
    if stufe == 'stufe2' and not offen_stufe2(slug):
        return slug, {'fehler': 'keine Karte an Stufe 2 – kein Lauf'}
    if stufe == 'gegenprobe' and not auswahl(slug):
        return slug, {'fehler': 'keine Karte in der Stichprobe – kein Lauf'}
    arbeit = tempfile.mkdtemp(prefix='qa-direkt-')
    t0 = time.time()
    netz = stufe in ('stufe2', 'gegenprobe')
    verboten = VERBOTEN_STUFE2 if netz else VERBOTEN
    werkzeug = ['--allowedTools', 'WebSearch,WebFetch'] if netz else []
    try:
        p = subprocess.run([CLAUDE, '-p', '--model', modell, '--output-format', 'json', '--disallowedTools', verboten] + werkzeug,
                           input=text.encode('utf-8'), capture_output=True, cwd=arbeit, env=umgebung(), timeout=5400)
    except subprocess.TimeoutExpired:
        return slug, {'fehler': 'Zeitüberschreitung nach 90 min'}
    dauer = time.time() - t0
    try:
        d = json.loads(p.stdout.decode('utf-8', 'replace'))
    except ValueError:
        return slug, {'fehler': (p.stderr or p.stdout).decode('utf-8', 'replace')[:500]}
    os.makedirs(os.path.join(RAUM, ordner), exist_ok=True)
    datei = slug + ('-' + TIEF if VERTIEFUNG and stufe == 'extraktion' else '') + endung
    with io.open(os.path.join(RAUM, ordner, datei), 'w', encoding='utf-8', newline='\n') as f:
        f.write(d.get('result', '') + '\n')
    u = d.get('usage', {})
    # die Extraktion einer Vertiefung läuft ohne --tag; ihr Protokoll bekommt die Runde, sonst überschriebe es das der
    # ersten Extraktion (2026-10-27, 14 Orte)
    marke = TAG or ('-' + TIEF if VERTIEFUNG and stufe == 'extraktion' else '')
    a = {'stufe': stufe + marke, 'ort': slug, 'prompt': prompt_datei, 'modell_wunsch': modell, 'modelle': list((d.get('modelUsage') or {}).keys()),
         'eingabe_zeichen': len(text), 'token_ein': u.get('input_tokens', 0) + u.get('cache_creation_input_tokens', 0) +
         u.get('cache_read_input_tokens', 0), 'token_aus': u.get('output_tokens', 0), 'usage': u,
         'kosten_usd': d.get('total_cost_usd'), 'sekunden': round(dauer), 'fehler': d.get('is_error'),
         'zeit': time.strftime('%Y-%m-%dT%H:%M:%S')}
    os.makedirs(os.path.join(RAUM, 'aufwand'), exist_ok=True)
    with io.open(os.path.join(RAUM, 'aufwand', '%s%s-%s.json' % (stufe, marke, slug)), 'w', encoding='utf-8') as f:
        json.dump(a, f, ensure_ascii=False, indent=1)
    return slug, a


def main():
    global TAG
    args = sys.argv[1:]
    stufe = args.pop(0)
    modell, parallel = 'haiku', 4
    if '--model' in args:
        i = args.index('--model'); modell = args[i + 1]; del args[i:i + 2]
    if '--parallel' in args:
        i = args.index('--parallel'); parallel = int(args[i + 1]); del args[i:i + 2]
    if '--tag' in args:
        i = args.index('--tag'); TAG = '-' + args[i + 1]; del args[i:i + 2]
    conf = json.loads(lies(os.path.join(RAUM, 'orte.json')))
    orte = [(s, n, t) for s, r, n, t, _ in conf['orte'] if r == 'ziel' and (not args or s in args)]
    with concurrent.futures.ThreadPoolExecutor(parallel) as ex:
        for slug, a in ex.map(lambda o: lauf(stufe, o[0], o[1], o[2], modell), orte):
            if 'token_ein' in a:
                print('%-20s %-10s ein %6d  aus %6d  %5.2f USD  %4d s  %s' % (slug, stufe, a['token_ein'], a['token_aus'],
                      a['kosten_usd'] or 0, a['sekunden'], ','.join(a['modelle'])), flush=True)
            else:
                print('%-20s FEHLER %s' % (slug, a['fehler']), flush=True)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
