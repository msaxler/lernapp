#!/usr/bin/env bash
# Fortsetzung eines Ortsporträt-Laufs ab der Kartenstufe (2026-11-28: Lauf Celle brach dort ab, weil die claude-CLI zu alt
# für claude-opus-5-5 war; OSM, Webseiten, Extraktion und Eingabe lagen schon vor). Gleiche Einstellungen wie portraet-lauf.sh.
# Aufruf losgelöst: portraet-lauf-start.ps1 -Skript portraet-rest.sh -Orte "<slugs>" -Name <logname>
cd /d/claude-code/LernApp || exit 1
export GA_RAUM=bahn GA_PORTRAET=1 GA_EINGABE=eingabe-v0.9 GA_PROMPT_EXTRAKTION=prompt-stufe1-v0.7.txt \
       GA_PROMPT_KARTEN=prompt-karten-v0.9.txt GA_PROMPT_PRUEFUNG=prompt-pruefung-v0.2.txt
N="$*"
[ -n "$N" ] || { echo "keine Orte"; exit 1; }
D=scripts/data-build/gemeinde_achsen_direkt.py
M=claude-opus-5-5
echo "Orte (Fortsetzung ab Karten): $N"
for s in $N; do
  [ -f data/gemeinde-achsen/bahn/eingabe-v0.9/$s.txt ] || { echo "ABBRUCH: keine Eingabe für $s"; echo "Fertig mit Abbruch $(date +%T)"; exit 1; }
done
echo "== Karten v0.9 ($M) $(date +%T)"
python -X utf8 $D karten --model $M --parallel 3 --tag portraet $N
echo "== Prüfstufe 1 ($M) $(date +%T)"
python -X utf8 $D pruefung --model $M --parallel 3 --tag portraet $N
echo "== Stufe 2 ($M) $(date +%T)"
python -X utf8 $D stufe2 --model $M --parallel 3 --tag portraet $N
echo "Fertig $(date +%T)"
