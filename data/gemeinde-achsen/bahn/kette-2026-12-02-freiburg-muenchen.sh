#!/usr/bin/env bash
# 2026-12-02 (Mike 0:50: „komplett bauen mit Ortsporträts, über Nacht, PC wach halten“, „bitte auch die Lücken füllen“):
# Strecke Freiburg–München (Bahn + Auto) als Ortsporträt v0.9 – 77 Orte mit v0.8-Karten neu, 23 Lückenorte 566–588.
# Vier Blöcke nacheinander (nie zwei Läufe gleichzeitig), danach geprüfte Fassung, Export, Doppelten-Prüfung.
# Artifact, Pages-Deploy und Commit macht Claude nach der Auswertung. Wachhalter liest wach-2026-12-02.log.
cd /d/claude-code/LernApp || exit 1
B=data/gemeinde-achsen/bahn
WACH=$B/wach-2026-12-02.log
export GA_PARALLEL=4
A="01-kenzingen 12-herbolzheim 566-ringsheim 567-rust 568-ettenheim 569-mahlberg 570-kippenheim 13-lahr 30-friesenheim 571-hohberg 14-offenburg 31-appenweier 32-renchen 02-achern 572-ottersweier 15-buehl 573-sinzheim 16-baden-baden 03-rastatt 574-muggensturm 33-durmersheim 575-ettlingen 34-karlsruhe"
Bk="35-stutensee 576-weingarten-baden 96-bruchsal 577-knittlingen 578-maulbronn 579-illingen 97-vaihingen 98-ludwigsburg 266-karlsbad 267-remchingen 99-pforzheim 268-niefern-oeschelbronn 269-wurmberg 270-heimsheim 271-rutesheim 100-leonberg 272-sindelfingen 273-leinfelden-echterdingen 101-stuttgart 274-ostfildern 102-esslingen 275-denkendorf 103-plochingen 276-wendlingen 104-kirchheim-teck 580-weilheim-teck"
C="277-aichelberg 278-ebersbach-fils 279-uhingen 105-goeppingen 280-eislingen 281-suessen 282-gingen 283-kuchen 284-gruibingen 285-muehlhausen-taele 581-drackenstein 106-geislingen 107-merklingen 582-nellingen 286-amstetten 287-dornstadt 108-ulm 109-neu-ulm 288-elchingen 583-nersingen 289-leipheim 110-guenzburg"
D="290-offingen 111-burgau 291-jettingen-scheppach 292-zusmarshausen 584-horgau 293-dinkelscherben 294-adelsried 295-gessertshausen 585-diedorf 296-neusaess 297-gersthofen 112-augsburg 298-friedberg-bayern 299-kissing 301-dasing 300-mering 302-adelzhausen 303-althegnenberg 586-mammendorf 113-odelzhausen 306-sulzemoos 587-bergkirchen 305-maisach 114-olching 308-dachau 307-groebenzell 309-karlsfeld 588-pasing 115-muenchen"
echo "Kette Freiburg–München Start $(date +%T)" >> $WACH
for teil in A Bk C D; do
  eval S=\$$teil
  log=$B/portraet-2026-12-02-fr-muc-$teil.log
  echo "== Block $teil ($(echo $S | wc -w) Orte) $(date +%T)"
  echo "Block $teil läuft $(date +%T)" >> $WACH
  /usr/bin/bash $B/portraet-lauf.sh $S > $log 2>&1
  tail -1 $log
done
echo "== geprüfte Fassung $(date +%T)"
GA_RAUM=bahn GA_LAUF=v0.9 GA_TAG=-portraet python -X utf8 scripts/data-build/gemeinde_achsen_bahn_geprueft.py 2>&1 | tail -5
echo "== Export $(date +%T)"
python -X utf8 scripts/data-build/quizaway_prototyp_export.py 2>&1 | tail -5
echo "== Doppelte Fakten $(date +%T)"
node scripts/check/quizaway_doppelte_fakten.js 2>&1 | tail -3
echo "Kette Ende $(date +%T)"
echo "Kette durch $(date +%T) – Auswertung durch Claude folgt" >> $WACH
