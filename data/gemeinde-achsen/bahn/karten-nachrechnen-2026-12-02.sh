#!/usr/bin/env bash
# 2026-12-02 (Mike 08:00: „Ja, neu rechnen“): Orte der Strecke Freiburg–München, deren Karten ohne OSM-Zeugen entstanden sind
# (Overpass nachts ausgefallen), neu rechnen, sobald osm-nachholen-2026-12-02.sh die Zeugen geholt hat.
# Auswahl: osm/<slug>.json mit Gebiet ≠ „nichts“ und jünger als eingabe-v0.9/<slug>.txt. Danach geprüft + Export + Doppelte.
# Startet seinen Wachhalter erst, wenn wirklich gerechnet wird (kein „wait“ im Skript).
cd /d/claude-code/LernApp || exit 1
B=data/gemeinde-achsen/bahn
N=$B/osm-nachholen-2026-12-02.log
LOG=$B/karten-nachrechnen-2026-12-02.log
until grep -q -E "^Fertig [0-9]" "$N"; do sleep 120; done
echo "Nachholen beendet $(date +%T)"
alle=$(grep -E '^(A|Bk|C|D)="' $B/kette-2026-12-02-freiburg-muenchen.sh | sed 's/^[A-Za-z]*="//;s/"$//' | tr '\n' ' ')
S=""
for s in $alle; do
  o=$B/osm/$s.json; e=$B/eingabe-v0.9/$s.txt
  [ -f "$o" ] && [ -f "$e" ] || continue
  grep -q '"gebiet": "nichts"' "$o" && continue
  [ "$o" -nt "$e" ] && S="$S $s"
done
if [ -z "$S" ]; then echo "keine Orte mit neuen Zeugen – nichts zu rechnen"; echo "Fertig $(date +%T)"; exit 0; fi
echo "neu zu rechnen ($(echo $S | wc -w)):$S"
python -X utf8 /d/claude-code/projekte/omr/pipeline/wachhalten.py "$LOG" --max-minuten 480 > /dev/null 2>&1 &
GA_OSM_FERTIG=1 GA_PARALLEL=4 /usr/bin/bash $B/portraet-lauf.sh $S > $B/portraet-2026-12-02-fr-muc-osm-nachlauf.log 2>&1
tail -1 $B/portraet-2026-12-02-fr-muc-osm-nachlauf.log
echo "== geprüfte Fassung $(date +%T)"
GA_RAUM=bahn GA_LAUF=v0.9 GA_TAG=-portraet python -X utf8 scripts/data-build/gemeinde_achsen_bahn_geprueft.py 2>&1 | tail -5
echo "== Export $(date +%T)"
python -X utf8 scripts/data-build/quizaway_prototyp_export.py 2>&1 | tail -5
echo "== Doppelte Fakten $(date +%T)"
node scripts/check/quizaway_doppelte_fakten.js 2>&1 | tail -3
echo "Fertig $(date +%T)"
