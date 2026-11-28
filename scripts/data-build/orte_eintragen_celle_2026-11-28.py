"""Mike 2026-11-28: unterwegs in der Region Celle, dort kamen nur Grundversorgungs-Fragen (Kfz, Einwohner, Wahl).
Rückfahrt Montag 30.11. mit der Bahn Celle – Großburgwedel – Isernhagen – Langenhagen – Hannover, ab dort bekannte Strecke.
Auftrag: Strecke plus Celle-Umland (Auswahl des Umlands von Claude: Ring um Celle, Landkreis Celle).
Wikipedia-Titel am 28.11. geprüft: vorhanden, keine Begriffsklärung.
Angehängt ans Ende der Liste (wie Essen-Ring), die Kette Hannover–Lehrte bleibt unberührt.
Aufruf: python -X utf8 scripts/data-build/orte_eintragen_celle_2026-11-28.py
"""
import json, os

WURZEL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PFAD = os.path.join(WURZEL, 'data', 'gemeinde-achsen', 'bahn', 'orte.json')
# (slug, name, wikipedia-titel, einheit) – alle Niedersachsen
NEU = [('519-langenhagen', 'Langenhagen', 'Langenhagen', 'Stadt'),
       ('520-isernhagen', 'Isernhagen', 'Isernhagen', 'Gemeinde'),
       ('521-burgwedel', 'Burgwedel', 'Burgwedel', 'Stadt'),
       ('522-adelheidsdorf', 'Adelheidsdorf', 'Adelheidsdorf', 'Gemeinde'),
       ('523-celle', 'Celle', 'Celle', 'Stadt'),
       ('524-hambuehren', 'Hambühren', 'Hambühren', 'Gemeinde'),
       ('525-winsen-aller', 'Winsen (Aller)', 'Winsen (Aller)', 'Gemeinde'),
       ('526-wietze', 'Wietze', 'Wietze', 'Gemeinde'),
       ('527-nienhagen', 'Nienhagen', 'Nienhagen (Landkreis Celle)', 'Gemeinde'),
       ('528-wathlingen', 'Wathlingen', 'Wathlingen', 'Gemeinde'),
       ('529-wienhausen', 'Wienhausen', 'Wienhausen', 'Gemeinde'),
       ('530-lachendorf', 'Lachendorf', 'Lachendorf', 'Gemeinde'),
       ('531-eschede', 'Eschede', 'Eschede', 'Gemeinde'),
       ('532-bergen', 'Bergen', 'Bergen (Landkreis Celle)', 'Stadt'),
       ('533-suedheide', 'Südheide', 'Südheide (Gemeinde)', 'Gemeinde'),
       ('534-fassberg', 'Faßberg', 'Faßberg', 'Gemeinde')]

with open(PFAD, encoding='utf-8') as f:
    o = json.load(f)
orte = o['orte']
vorhanden = {e[0] for e in orte}
for slug, name, titel, einheit in NEU:
    if slug in vorhanden:
        print('schon da:', slug); continue
    orte.append([slug, 'ziel', name, titel, einheit])
    o['laender'][slug] = 'NI'
    vorhanden.add(slug)
o['_doc'] += (' Region Celle (Mike 2026-11-28): Bahn Hannover–Celle über Langenhagen, Isernhagen, Burgwedel, Adelheidsdorf,'
              ' Celle; Umland Hambühren, Winsen (Aller), Wietze, Nienhagen, Wathlingen, Wienhausen, Lachendorf, Eschede,'
              ' Bergen, Südheide, Faßberg (519–534).')
with open(PFAD, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(o, f, ensure_ascii=False, indent=1)
    f.write('\n')
print('Orte:', len(orte))
