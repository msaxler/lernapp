#!/usr/bin/env bash
# 2026-11-28: zweiter Porträt-Lauf (Lücken Altmark/Elbe, 535–545) erst, wenn der Lauf Celle „Fertig“ meldet
# (nie zwei Läufe gleichzeitig; orte.json und grunddaten.json nicht während eines Laufs schreiben).
cd /d/claude-code/LernApp || exit 1
L1=data/gemeinde-achsen/bahn/portraet-2026-11-28-celle.log
# nur ein sauberes Ende zählt („Fertig 14:05:12“), nicht „Fertig mit Abbruch“ (12:40 schlug das alte Muster darauf an)
until grep -q -E "^Fertig( mit Abbruch)? [0-9]" "$L1"; do sleep 60; done
grep -q "^Fertig mit Abbruch" "$L1" && { echo "FEHLER Lauf Celle abgebrochen – Altmark nicht gestartet"; exit 1; }
echo "Lauf Celle fertig $(date +%T)"
S="535-miesterhorst 536-mieste 537-solpke 538-jaevenitz 539-uchtspringe 540-vinzelberg 541-staffelde 542-tangermuende 543-haemerten 544-schoenhausen 545-grosswudicke"
python -X utf8 scripts/data-build/orte_eintragen_altmark_2026-11-28.py || { echo "FEHLER Eintrag"; exit 1; }
GA_RAUM=bahn python -X utf8 scripts/data-fetch/gemeinde_achsen_quellen.py $S | tail -13 || { echo "FEHLER Quellen"; exit 1; }
GA_RAUM=bahn python -X utf8 scripts/data-fetch/gemeinde_achsen_grunddaten.py --nur-neue | tail -3 || { echo "FEHLER Grunddaten"; exit 1; }
powershell.exe -NoProfile -File "D:\\claude-code\\LernApp\\data\\gemeinde-achsen\\bahn\\portraet-lauf-start.ps1" -Orte "$S" -Name portraet-2026-11-28-altmark
echo "Lauf Altmark gestartet $(date +%T)"
