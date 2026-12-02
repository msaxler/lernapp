#!/usr/bin/env bash
# 2026-12-02, Fassung 2 (Mike 08:35: „wenn Gegenprobe passt, Nachholen auf Geofabrik umstellen und starten“):
# holt die OSM-Zeugen für alle Orte der Kette Freiburg–München ohne Zeugen aus dem lokalen Geofabrik-Index
# (GA_OSM_QUELLE=geofabrik, Gegenprobe 20 Orte: 3221 gleich, 5 nur Overpass, 0 nur Geofabrik) statt auf Overpass zu warten.
# Erst BW (Index steht), dann Bayern, sobald der Download fertig und der Index gebaut ist. Schreibt nur osm/<slug>.*;
# der laufende Block liest diese Dateien nach seiner Eingabe-Stufe nicht mehr. Block D bekommt seine Zeugen so VOR der Eingabe
# (die Overpass-Stufe des Blocks überschreibt eine vorhandene Liste nicht).
# „Fertig“ erst nach „Kette Ende“ – darauf wartet karten-nachrechnen-2026-12-02.sh (nie zwei Läufe gleichzeitig).
cd /d/claude-code/LernApp || exit 1
B=data/gemeinde-achsen/bahn
G=data/osm-geofabrik
alle=$(grep -E '^(A|Bk|C|D)="' $B/kette-2026-12-02-freiburg-muenchen.sh | sed 's/^[A-Za-z]*="//;s/"$//' | tr '\n' ' ')
fehlend() {  # $1 = Landkürzel aus orte.json (BW, BY)
  for s in $alle; do
    f=$B/osm/$s.json
    if [ ! -f "$f" ] || grep -q '"gebiet": "nichts"' "$f"; then
      grep -q "\"$s\": \"$1\"" $B/orte.json && echo -n "$s "
    fi
  done
}
S=$(fehlend BW)
echo "== BW: $(echo $S | wc -w) Orte $(date +%T): $S"
[ -n "$S" ] && GA_RAUM=bahn GA_OSM_QUELLE=geofabrik python -X utf8 scripts/data-fetch/gemeinde_achsen_osm.py $S
until [ -f $G/bayern-latest.osm.pbf ]; do sleep 20; done
echo "== Bayern geladen, baue Index $(date +%T)"
(cd $G && md5sum -c bayern-latest.osm.pbf.md5 2>&1 | tail -1)
python -X utf8 scripts/data-fetch/osm_geofabrik.py bauen $G/bayern-latest.osm.pbf 2>&1 | grep -v "^Fertig"
S=$(fehlend BY)
echo "== BY: $(echo $S | wc -w) Orte $(date +%T): $S"
[ -n "$S" ] && GA_RAUM=bahn GA_OSM_QUELLE=geofabrik python -X utf8 scripts/data-fetch/gemeinde_achsen_osm.py $S
echo "noch ohne OSM: $(fehlend BW)$(fehlend BY)"
echo "== warte auf das Ende der Nachtkette $(date +%T)"
until grep -q "^Kette Ende" $B/kette-2026-12-02-freiburg-muenchen.log; do sleep 120; done
echo "Fertig $(date +%T)"
