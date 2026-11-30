"""QuizAway: Schriften selbst ausliefern statt von Google Fonts laden (Mike 2026-11-30, Datenschutz salrexo.de).

Holt einmalig die variablen WOFF2-Dateien von Fraunces (500–700, mit optischer Größe) und Nunito Sans (400–700) in den
Teilsätzen latin und latin-ext nach apps/quizaway-reise/schrift/ und druckt die @font-face-Regeln für index.html.
Beide Schriften stehen unter der SIL Open Font License 1.1 (Weitergabe erlaubt; Lizenztext liegt als OFL.txt daneben).
Aufruf: python -X utf8 scripts/sync/quizaway_schriften_holen.py
"""
import os, re, urllib.request

WURZEL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ZIEL = os.path.join(WURZEL, 'apps', 'quizaway-reise', 'schrift')
CSS = ('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700'
       '&family=Nunito+Sans:wght@400;600;700&display=swap')
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'}
GEWICHT = {'Fraunces': '500 700', 'Nunito Sans': '400 700'}


def hole(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()


def main():
    os.makedirs(ZIEL, exist_ok=True)
    css = hole(CSS).decode('utf-8')
    regeln, fertig = [], set()
    for teil, block in re.findall(r'/\* ([a-z-]+) \*/\s*@font-face \{(.*?)\}', css, re.S):
        if teil not in ('latin', 'latin-ext'):
            continue
        familie = re.search(r"font-family: '([^']+)'", block).group(1)
        url = re.search(r'url\((https://[^)]+\.woff2)\)', block).group(1)
        bereich = re.search(r'unicode-range: ([^;]+);', block).group(1)
        name = '%s-%s.woff2' % (familie.lower().replace(' ', '-'), teil)
        if name in fertig:                      # variable Schrift: dieselbe Datei für jedes Gewicht
            continue
        fertig.add(name)
        daten = hole(url)
        with open(os.path.join(ZIEL, name), 'wb') as f:
            f.write(daten)
        print('# %-30s %6d Bytes' % (name, len(daten)))
        regeln.append("@font-face{font-family:\"%s\";font-style:normal;font-weight:%s;font-display:swap;"
                      "src:url(schrift/%s) format(\"woff2\");unicode-range:%s}" % (familie, GEWICHT[familie], name, bereich))
    print('\n'.join(regeln))


if __name__ == '__main__':
    main()
