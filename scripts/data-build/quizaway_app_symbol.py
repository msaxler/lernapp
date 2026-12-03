"""App-Symbol für QuizAway (Android) aus dem Entwurf K erzeugen (Mike 03.12.2026: „K einbauen“).

Android schneidet das Symbol selbst zu (rund oder abgerundet) und zeigt von der 108er-Fläche nur die mittleren zwei
Drittel. Der Entwurf füllt deshalb genau diese Mitte; der Rand darum setzt die Randfarben des Entwurfs fort.
Erzeugt: mipmap-*/ic_launcher_foreground.png (108 dp), ic_launcher.png und ic_launcher_round.png (48 dp, für alte
Startbildschirme), die Hintergrundfarbe in values/ic_launcher_background.xml und ein Prüfblatt.
Aufruf: python -P -E -X utf8 scripts/data-build/quizaway_app_symbol.py [Prüfblatt.png]
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HIER = os.path.dirname(os.path.abspath(__file__))
QUELLE = os.path.join(HIER, '..', '..', 'docs', 'assets', 'quizaway-logo', 'QuizAwayLogoK.png')
RES = os.path.join(HIER, '..', '..', 'apps', 'quizaway-app', 'android', 'app', 'src', 'main', 'res')
DICHTEN = {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}
MITTE = 72 / 108          # sichtbarer Anteil der Fläche
N = 1728                  # Arbeitsgröße der ganzen Fläche (432 * 4)

k = Image.open(QUELLE).convert('RGB')
assert k.width == k.height, 'Entwurf ist nicht quadratisch'
a = np.asarray(k, dtype=np.float64)
h = a.shape[0]

# Das Motiv darf den Rand des Entwurfs nicht berühren, sonst zöge die Fortsetzung Streifen
grund = a[:, :, 0] < 120      # wenig Rot = Blau bis Türkis des Verlaufs; Weiß und Gelb des Motivs haben viel Rot
kante = np.concatenate([grund[0, :], grund[-1, :], grund[:, 0], grund[:, -1]])
assert kante.all(), 'das Motiv reicht bis an den Rand des Entwurfs'

# ganze Fläche: der Entwurf in der Mitte, außen wird sein jeweils nächster Randpunkt fortgesetzt (ein erster Versuch mit
# einer angepassten Ebene ließ einen sichtbaren Absatz, weil der Verlauf des Entwurfs nicht geradlinig ist)
innen = round(N * MITTE)
rand = (N - innen) // 2
mitte = np.asarray(k.resize((innen, innen), Image.LANCZOS))
i = np.clip(np.arange(N) - rand, 0, innen - 1)
flaeche = mitte[i[:, None], i[None, :]]
bild = Image.fromarray(flaeche, 'RGB')


def kreis(b):
    n = b.width
    m = Image.new('L', (n * 4, n * 4), 0)
    ImageDraw.Draw(m).ellipse((0, 0, n * 4 - 1, n * 4 - 1), fill=255)
    aus = b.convert('RGBA')
    aus.putalpha(m.resize((n, n), Image.LANCZOS))
    return aus


def rundeck(b, anteil=0.22):
    n = b.width
    m = Image.new('L', (n * 4, n * 4), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, n * 4 - 1, n * 4 - 1), radius=int(n * 4 * anteil), fill=255)
    aus = b.convert('RGBA')
    aus.putalpha(m.resize((n, n), Image.LANCZOS))
    return aus


sicht = bild.crop((rand, rand, rand + innen, rand + innen))      # was der Startbildschirm höchstens zeigt
for name, f in DICHTEN.items():
    ordner = os.path.join(RES, 'mipmap-' + name)
    bild.resize((round(108 * f),) * 2, Image.LANCZOS).save(os.path.join(ordner, 'ic_launcher_foreground.png'))
    klein = sicht.resize((round(48 * f),) * 2, Image.LANCZOS)
    rundeck(klein).save(os.path.join(ordner, 'ic_launcher.png'))
    kreis(klein).save(os.path.join(ordner, 'ic_launcher_round.png'))

farbe = '#%02X%02X%02X' % tuple(int(x) for x in flaeche[N // 2, N // 2])
with open(os.path.join(RES, 'values', 'ic_launcher_background.xml'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">%s</color>\n</resources>\n' % farbe)

print(f'Hintergrund: {grund.mean():.0%} der Fläche, Rand frei vom Motiv · Hintergrundfarbe {farbe}')
if len(sys.argv) > 1:
    blatt = Image.new('RGB', (2160, 300), (120, 120, 120))
    x = 10
    for n in (192, 96, 48):
        for form in (kreis, rundeck):
            for hg in ((255, 255, 255), (20, 24, 32)):
                ImageDraw.Draw(blatt).rectangle((x, 10, x + n + 20, n + 30), fill=hg)
                s = form(sicht.resize((n, n), Image.LANCZOS))
                blatt.paste(s, (x + 10, 20), s)
                x += n + 30
    ganz = bild.resize((270, 270), Image.LANCZOS)
    blatt.paste(ganz, (x, 15))
    blatt.save(sys.argv[1])
    print('Prüfblatt:', sys.argv[1])
