# QuizAway – Stadtführer als Paket: Basiskonzept v0.2 (erste Stadt: Neuwied)

**Änderung gegenüber v0.1:** Mikes Entscheide vom 4.12.2026 eingearbeitet (Abschnitt 9): freies Umherstreifen zuerst, Übersicht „Was gibt es hier?“ ohne 60-m-Grenze, Hauptplätze als feste Rubriken, Praktisches in zwei getrennten Schichten, Auswahl nach Google-Bewertungen, Bestenliste über einen Rechercheauftrag an die Review-Partner.

**Datum:** 2026-12-04 · **Auftrag:** Mike, 4.12.2026 („Stadtführer Neuwied“, der zu Fuß, im Auto, im Bus „komplett alles zu Neuwied weiß“; Stadtteile eingeschlossen; inklusive Restaurants, Museen u. a.; Historie gehört dazu; Orientierung an den erfolgreichsten Vorbildern der App-Stores und Schriftreihen; danach „Stadtführer Freiburg“ usw. als ladbare Pakete) · **Status:** Grundlinien von Mike entschieden (4.12.), nichts gebaut · **Vorpapiere:** Grobplan App v0.4 (Pakete, Entscheid E5), Raum Neuwied 2.10.2026, Spielkonzept Reise-Modus v0.3.1, Ortsporträt v0.9.

## Kurzfassung

Der Reise-Modus kennt viele Orte flach: 588 Orte mit je rund acht Karten, ausgespielt entlang einer Strecke. Ein **Stadtführer** dreht das um: eine Stadt, dafür tief. Er ist kein neues Programm, sondern ein **Paket** für dieselbe App, mit drei Dingen, die der Reise-Modus so nicht hat: Punkte in jedem Stadtteil (für den Gang zu Fuß), **Themen der Stadt** (Geschichte quer über die Stadtteile) und **Praktisches** (Restaurants, Museen, Öffnungszeiten). Für Neuwied liegen acht der 14 Ortsbezirke schon mit Karten vor; Punkte, Themen und Praktisches fehlen ganz.

## 1. Was der Stadtführer ist – und was nicht

| | Reise-Modus (Bestand) | Stadtführer (neu) |
|---|---|---|
| Zuschnitt | viele Orte entlang einer Strecke | eine Stadt mit allen Stadtteilen |
| Tiefe | rund 8 Karten je Ort | 10–15 je Ortsbezirk, Innenstadt deutlich mehr |
| Auslöser | Ort kommt in Fahrtrichtung näher | zu Fuß der Punkt (60 m), im Fahrzeug der Stadtteil |
| Inhalt | Geschichten und Quizkarten | dazu Themen der Stadt und Praktisches |
| Lieferform | ein großer Datenbestand | ein Paket je Stadt, einzeln ladbar |

Es bleibt bei den zwei Spielarten **Quiz** (Frage, Tipp, Auflösung) und **Reiseführer** (die Geschichte wird erzählt). Der Stadtführer ist keine Bewertungsplattform und kein Routenplaner.

## 2. Vorbilder: Was die Erfolgreichen gemeinsam haben

Recherche vom 4.12.2026 (zwölf Apps, acht Schriftreihen; Zahlen sind Herstellerangaben aus den Store- und Verlagsseiten; Einzelnachweise im Anhang A).

**Apps**

| Vorbild | Einheit | Auslöser | Laden und Preis | Größenordnung |
|---|---|---|---|---|
| izi.TRAVEL | Tour, Museumsführer, Einzelgeschichte | GPS spielt von selbst; „Free Walk“ für alles Nahe; auch Rad, Auto, Boot | vorab laden; gratis, teils Kauftouren | 25.000 Touren, 2.500 Städte |
| VoiceMap | Tour entlang einer Route | GPS nach „Start“; Abspielen zu Hause | je Tour 3,99–19,99 $, mit Offline-Karte | 2.100+ Touren |
| Rick Steves Audio Europe | Hörtour in Listen je Stadt | von Hand | vorab laden, ganz gratis | rund 60 Touren |
| SmartGuide, GPSmyCity | Stadt mit Punkten und Rundgängen | Ton startet am Punkt bzw. Karte | Stadt 1,99–4,99 $, offline nur bezahlt | 1.000+ bzw. 1.800+ Städte |
| lialo, Actionbound | Rallye aus Stationen mit Quizfragen | Station erreichen, Frage zum Detail vor Ort | gratis bis wenige Euro | lialo 28 Städte |
| Marco Polo Erlebnistouren | Tour aus dem Buch | Karte mit Standort | gratis zum Buch | – |

**Schriftreihen**

| Reihe | Aufbau | Markenzeichen |
|---|---|---|
| Baedeker | Einstieg → Hintergrund → Erleben und Genießen → Touren → Reiseziele A–Z → Praktisches | Sterne seit 1846, Tipps, Infografiken |
| Marco Polo | Bucketlist → Top-Highlights → „Das Beste zuerst“ → Sightseeing → Essen → Shoppen → Ausgehen → Erlebnistouren → „Gut zu wissen“ mit Quiz und „Bloß nicht!“ | Insider-Tipps, Du-Ton |
| DuMont direkt | 15 Kapitel nach Vierteln und Themen statt A–Z | erzählender Ton, Karte mit dem Text vernetzt |
| Michelin Grüner Führer | Hintergrund, dann Sehenswürdigkeiten alphabetisch | drei Sterne-Stufen („eine Reise wert“, „Umweg wert“, „interessant“) |
| Rick Steves | Orientierung → Sehenswertes → Rundgänge auf eigene Faust → Schlafen → Essen | strenge Auswahl, persönliche Wertung, vor Ort nachgeprüft |
| Reise Know-How CityTrip | 144 Seiten: Sehenswertes, Viertel, wenige Lokale, ein Stadtspaziergang, Faltplan, Web-App per QR | kompakt |

**Was daraus folgt** (meine Deutung der Recherche):

1. **Die Tour ist die Einheit**, freies Umherstreifen der zweite Modus. QuizAway hat bisher nur das Umherstreifen. Die „Themen der Stadt“ (Abschnitt 3) sind die fehlenden Touren.
2. **Auswahl schlägt Vollständigkeit.** Alle Reihen stellen eine Bestenliste an den Anfang und geben eine Rangfolge. „Komplett alles zu Neuwied“ braucht deshalb zwei Schichten: eine kurze, gewichtete Spitze („Das Beste zuerst“) und darunter die Tiefe.
3. **Fester Aufbau:** Einstieg → Sehenswertes → Essen, Einkaufen, Ausgehen → Touren → Praktisches. Das Paket übernimmt diese Folge als Menü.
4. **Paket je Stadt, vorab geladen, Einstieg gratis** – so machen es alle. Das deckt sich mit Entscheid E5.
5. **Restaurants pflegt keine der Tour-Apps.** Das tun Bewertungsplattformen oder Buchredaktionen mit knapper Auswahl. Rechtlich bleiben nur OpenStreetMap (Namensnennung und Weitergabe unter gleicher Lizenz) plus eigene Redaktion; Daten von Google und Tripadvisor dürfen nicht gespeichert und offline ausgeliefert werden.
6. **Quiz am Ort** ist bei den Rallye-Apps die Frage nach einem Detail, das man vor sich sieht. Das passt zu Mikes Regel „Frage aufs Detail“ und ist für Punktkarten die naheliegende Form.
7. **Persönlicher Ton** ist das Markenzeichen der Erfolgreichen, nicht die Datenmenge.

## 3. Was ein Stadtpaket weiß – fünf Ebenen

Menü des Pakets, nach dem Aufbau der Vorbilder: **Das Beste zuerst** (10–12 gewichtete Punkte und Geschichten) → **Stadtteile** → **Themen und Rundgänge** → **Essen, Museen, Ausgehen** → **Gut zu wissen**. Dahinter liegen fünf Ebenen:

1. **Die Stadt.** Steckbrief und die großen Linien, für die Einfahrt und für Leute, die nur durchfahren. Hierher gehört die Bestenliste.
2. **Die Ortsbezirke.** Je Bezirk Karten wie im Reise-Modus (Ortsporträt v0.9), dazu der Lückenfüller beim Gehen.
3. **Punkte.** Bauwerk, Denkmal, Park, Museum, Aussichtspunkt – mit Koordinate. Eine Karte kommt, wenn man höchstens 60 m entfernt ist. So arbeitet der Spaziergang-Modus schon: 83 Karten haben einen Punkt (Freiburg 51, Berlin-Friedrichshain 32).
4. **Themen der Stadt (neu).** Ein Thema bündelt Karten und Punkte quer über die Stadtteile und lässt sich als Rundgang oder als Hörfolge spielen. Für Neuwied siehe Abschnitt 5.
5. **Praktisches (neu).** Name, Lage, Art, Öffnungszeiten, Stand. Das ist eine andere Sorte Wissen als die Karten – es veraltet schnell, taugt nicht zum Quiz und braucht ein sichtbares Stand-Datum. Es erscheint in der Übersicht „Was gibt es hier?“ (Abschnitt 4a), nie als Quizkarte. **Zwei getrennte Schichten (Mike 4.12.):**
   - **Verzeichnis:** vollständige Liste aus OpenStreetMap, mit Stand-Datum und Quellenhinweis.
   - **Empfehlungen:** wenige, von Hand geprüfte Einträge, als solche gekennzeichnet. Mike wählt später aus dem Verzeichnis aus.

   **Hauptplätze als feste Rubriken (Mike 4.12.):** Museen · Bäder · Sportstätten · Ämter und Behörden · Bühnen und Säle · Kirchen und Gemeinden · Parks und Aussicht · Essen und Trinken · Einkaufen · Bahnhöfe und Haltestellen.

**Vorbild ist die Verbindung von Marco Polo und Baedeker (Mike 4.12.):** vom Baedeker die Gründlichkeit – Hintergrundteil, Ziele von A–Z, eine Rangfolge in Sternen; von Marco Polo der Zugang – die Bestenliste vorn, kurze Tipps, der direkte Ton, „Bloß nicht!“.

**Auswahlkriterium (Mike 4.12.): Google-Bewertungen** (Note und Zahl der Bewertungen). Zwei Auflagen dazu: Die Bewertungen dienen nur der Auswahl und werden nicht ins Paket übernommen, weil Google das Speichern und Offline-Ausliefern seiner Ortsdaten untersagt (Anhang A). Und was ein Review-Partner als Note nennt, wird vor der Übernahme an der Quelle nachgeprüft.

## 4. Drei Arten, unterwegs zu sein

| Art | Auslöser | Inhalt | Stand heute |
|---|---|---|---|
| **Zu Fuß** | Punkt bis 60 m; dazwischen alle 5 Minuten eine Karte zum Stadtteil | lange Fassung, eine Karte je Punkt | gebaut (Schalter „Zu Fuß“); Punkte nur in Freiburg und Berlin-Friedrichshain |
| **Im Auto** | Einfahrt in einen Ortsbezirk; große Punkte in Sichtweite der Straße | kurz, vorgelesen, nichts zum Tippen für den Fahrer | Reise-Modus trägt die Ortsbezirke; „Punkt in Sicht“ fehlt |
| **Im Bus** | wie Auto; zusätzlich Haltestellen als Anker | wie Auto; an der Haltestelle darf es länger sein | fehlt; GPS im Stadtbus ist zu erproben |
| **Am Tisch** | durchtippen oder Simulation | alles | gebaut |

Heute stellt man „Zu Fuß“ oder „Im Auto, in der Bahn“ von Hand ein. **Entschieden (Mike 4.12.):** Die App erkennt die Art aus dem Tempo, der Schalter übersteuert nur noch.

### 4a. Freies Umherstreifen zuerst – und „Was gibt es hier?“

**Freies Umherstreifen ist die erste Ausbaustufe (Mike 4.12.)**, nach dem Muster „Free Walk“ von izi.TRAVEL: Man geht oder fährt, wohin man will, und die App meldet sich mit allem, was nah ist – Punktkarten, Stadtteilkarten, Hauptplätze. Rundgänge zu den Themen kommen danach.

Dazu gehört eine **Übersicht ohne die 60-m-Grenze (Mike 4.12.)**: Man lässt sich sagen, was es in der Umgebung gibt, und geht dann gezielt hin.

| Frage an die App | Antwort |
|---|---|
| „Was gibt es hier?“ | Liste nach Entfernung, mit Rubrik, Richtung und Rang (Bestenliste und Sterne zuerst); wählbarer Umkreis (300 m, 1 km, ganze Stadt) |
| „Was gibt es zu …?“ | dieselbe Liste, gefiltert nach Rubrik oder Thema |
| Antippen eines Eintrags | Kurztext, bei Hauptplätzen Öffnungszeiten mit Stand; Knopf **„Hinführen“** |

**Geführt wird nicht in QuizAway (Mike 4.12.).** „Hinführen“ übergibt Ziel und Namen an die Navigation des Geräts (Karten-App nach Wahl). QuizAway bleibt offen und meldet sich, wenn man am Punkt ankommt.

## 5. Neuwied: Bestand und Lücken

Neuwied hat 67.201 Einwohner (31.12.2025) auf 86,5 km² und besteht aus **14 Ortsbezirken**; Heddesdorf und Innenstadt sind erst seit 2024 eigene Ortsbezirke (Quelle: Wikipedia „Neuwied“, abgerufen 4.12.2026).

| Ortsbezirk | Karten heute | Punkte | Stichworte für das Paket (aus der Quelle, noch keine Karten) |
|---|---|---|---|
| Innenstadt | 9 (Eintrag „Neuwied“) | 0 | Schloss, Herrnhuter Viertel, Roentgen-Museum, Marktkirche, Mennonitenkirche, Schlosstheater, Deich mit Pegelturm |
| Heddesdorf | – | 0 | Raiffeisen (1852 Bürgermeister), römisches Kastell, eingemeindet 1904 |
| Irlich | – | 0 | St. Peter und Paul, eingemeindet 1969 |
| Feldkirchen | 9 | 0 | Feldkirche; Fahr, Gönnersdorf, Hüllenberg, Wollendorf; Wüstung Rockenfeld; Eiszeit-Fundplatz |
| Niederbieber | 7 | 0 | römisches Kastell, jüdischer Friedhof |
| Segendorf | 7 | 0 | Monrepos, Nodhausen |
| Oberbieber | 8 | 0 | ev. Kirche |
| Altwied | 9 (zweimal im Bestand) | 0 | Burg Altwied, frühere Residenz |
| Rodenbach | – | 0 | – |
| Torney | – | 0 | – |
| Gladbach | – | 0 | Wülfersberg-Kapelle |
| Heimbach-Weis | 10 | 0 | Abtei Rommersdorf, Zoo, Kleinkastell |
| Block | – | 0 | – |
| Engers | 10 | 0 | Schloss Engers, Landesmusikakademie |

Acht Ortsbezirke haben Karten (zusammen 69), sechs haben keine, **Punkte hat keiner**.

**Themen der Stadt** (Mikes Stichworte, Fakten nachgeschlagen):

| Thema | Kern | Wo |
|---|---|---|
| Gründung und Glaubensfreiheit | Stadtrechte 26.8.1653 durch Graf Friedrich III. zu Wied; Privileg vom 4.6.1662 mit weitgehender Religionsfreiheit; im 18. Jahrhundert sieben Gemeinschaften: Calvinisten, Lutheraner, Katholiken, Mennoniten, Inspirierte, Herrnhuter, Juden | Innenstadt |
| Herrnhuter Viertel | 1750 kommen 41 Herrnhuter; Kirchensaal von 1785 | Innenstadt, Friedrichstraße |
| Roentgen und Kinzing | Möbel von Abraham und David Roentgen, Uhren von Peter Kinzing; Kunden u. a. Katharina die Große und Ludwig XVI.; Betrieb 1791 aufgegeben; Roentgen-Museum (Träger Landkreis) | Innenstadt |
| Grafen und Fürsten zu Wied | Burg Altwied als frühere Residenz, Schloss ab 1706, Monrepos als Sommersitz (1969 abgebrannt); Maximilian zu Wied-Neuwied, Elisabeth zu Wied | Altwied, Innenstadt, Segendorf |
| Rommersdorf | gegründet um 1117, Prämonstratenser ab etwa 1135; heute Archiv-Außenstelle, Festspiele, Kreuzgangkonzerte | Heimbach-Weis |
| Stadt der Schulen | „fast 50 Schulen“; ältestes Gymnasium von 1707; Landesschulen für Gehörlose (1854) und Blinde (1899) | stadtweit |
| Musik | Landesmusikakademie und Villa Musica in Engers, Schlosstheater, Kreuzgangkonzerte, Kantorei; **die Chöre der Stadt nennt die Quelle kaum – hier ist Mikes Wissen die Quelle** | Engers, Innenstadt, Heimbach-Weis |
| Raiffeisen | 1852 Bürgermeister in Heddesdorf | Heddesdorf |
| Römer am Limes | Kastelle Heddesdorf und Niederbieber, Kleinkastell | drei Ortsbezirke |
| Eiszeit | Fundplatz Gönnersdorf, Forschungszentrum Monrepos | Feldkirchen, Segendorf |
| Rhein und Deich | Deich 1928–1931, 7,5 km, Pegelturm | Innenstadt |
| Arbeit | Rasselstein (1738), Bimsindustrie | stadtweit |

**Umfang (Schätzung, nicht gemessen):** 250–350 Karten und rund 100 Punkte. Nach dem bisherigen Satz (≈ 3,50 USD für rund acht Karten) wären das grob 110–150 USD Modellkosten, verteilt auf mehrere Tage im Tagesbudget.

## 6. Aufbau eines Pakets

Ein Paket ist ein Ordner mit JSON-Dateien nach den Regeln aus Grobplan v0.4 (E5): Kennung, Stand, Formatnummer, Prüfsumme; umgeschaltet wird erst nach vollständigem Laden; kein Wechsel während einer Fahrt; der Spielstand hängt an unveränderlichen Karten-Kennungen.

| Teil | Inhalt | Neu? |
|---|---|---|
| `paket` | Kennung (`stadt-neuwied`), Titel, Stand, Formatnummer, Prüfsumme, Umriss der Stadt | neu |
| `orte` | die Ortsbezirke mit Koordinate und Umriss | Bestand, Umriss neu |
| `karten` | wie heute, Feld `punkt` für die Koordinate | Bestand |
| `themen` | Kennung, Titel, Reihenfolge der Karten und Punkte | neu |
| `praktisches` | Einträge mit Art, Koordinate, Öffnungszeiten, Quelle, Stand | neu |

Die Karten eines Stadtpakets und die des Reise-Modus sind derselbe Vorrat: Der Reise-Modus nimmt je Ortsbezirk die besten, das Stadtpaket alle. Keine Karte wird doppelt gepflegt.

## 7. Weg in Stufen

Reihenfolge nach Mikes Entscheid: **zuerst Neuwied ganz, freies Umherstreifen als Erstes.**

1. **Rechercheauftrag an die Review-Partner** für die Bestenliste und die Hauptplätze (`quizaway-stadtfuehrer-rechercheauftrag-bestenliste-neuwied-2026-12-04.md`); Auswertung mit Nachprüfung jeder Tatsachenbehauptung.
2. **Punkteliste und Themenliste deskriptiv** – eine Tabelle je Ortsbezirk, noch ohne Karten, gespeist aus Schritt 1. Mike streicht, ergänzt, gewichtet. Erst danach wird erzeugt.
3. **Verzeichnis** aus OpenStreetMap für die zehn Rubriken; Mike wählt daraus die Empfehlungen.
4. **Karten für die sechs fehlenden Ortsbezirke** und die Innenstadt als eigener Eintrag, mit der bestehenden Kette (v0.9).
5. **Punkte**, zuerst Innenstadt, dann Engers, Heimbach-Weis, Segendorf.
6. **Freies Umherstreifen in der App:** Übersicht „Was gibt es hier?“, „Hinführen“, Tempo-Erkennung. Feldtest zu Fuß, im Auto, im Bus.
7. **Themen** als Rundgänge über den vorhandenen Karten; fehlende Karten nachziehen.
8. Danach dasselbe Raster für **Freiburg** – dort sind Stadtteile und 51 Punkte schon da, es fehlen Themen und Praktisches.

## 8. Wo ein Mensch mehr bringt als die Automatik

- **Mike kennt Neuwied.** Punkteliste und Themen in Stufe 2 durchzusehen kostet eine Stunde und erspart Karten zu Nebensachen. Rockenfeld und der Fundplatz Gönnersdorf kamen im Oktober genau so hinein.
- **Chöre, Vereine, Feste** stehen kaum in den Quellen. Fünf Stichworte von Mike sind mehr wert als jede Suche.
- **Restaurants:** eine Handvoll eigener Empfehlungen trägt weiter als eine vollständige Liste, die niemand pflegt.
- **Vor Ort nachsehen** (gibt es das Schild, ist der Weg offen) schlägt jede Fernprüfung.

## 9. Was Mike entschieden hat (4.12.2026)

| Nr. | Frage | Entscheid |
|---|---|---|
| 0 | Bestenliste | „möglichst aus Review ermitteln, Rechercheauftrag an die Partner“ |
| 1 | Praktisches | „beides getrennt, ich kann nachher auswählen“ – Verzeichnis und Empfehlungen als zwei Schichten |
| 2 | Themen als eigene Ebene, Liste aus Abschnitt 5 | OK |
| 3 | Umfang 250–350 Karten, rund 100 Punkte | OK |
| 4 | Fortbewegung aus dem Tempo erkennen, Schalter übersteuert | OK |
| 5 | Reihenfolge | zuerst Neuwied |
| 6 | Name | Paket innerhalb von QuizAway |
| – | Gliederung des Stadtpakets (Abschnitt 3) | OK |
| – | Freies Umherstreifen | „finde ich gut“, „als erstes“ |
| – | Übersicht ohne 60-m-Grenze | sich sagen lassen, was es gibt, dann gezielt hingehen – mit eigener Navigation, nicht mit QuizAway |
| – | Hauptplätze | Bäder, Sportstätten, Museen, Ämter |
| – | Vorbild | Kombination aus Marco Polo und Baedeker |
| – | Auswahl schlägt Vollständigkeit | OK, Kriterium Google-Bewertungen |

**Nachtrag 4.12. abends – Rechercheauftrag ausgewertet** (`docs/reviews/stadtfuehrer-neuwied-recherche-auswertung-2026-12-04.md`, sieben Partner, Angaben nachgeprüft). Von Mike entschieden:

- **Bestenliste:** 1 Zoo · 2 Roentgen-Museum · 3 Abtei Rommersdorf · 4 Monrepos · 5 Schloss Engers · 6 Deich mit Pegelturm · 7 Herrnhuter Viertel mit Kirchensaal · 8 Schlosstheater · 9 Schloss Neuwied mit Schlosspark (Außenansicht) · 10 Burg Altwied mit Ortskern (Außenansicht) · 11 Deutsches Flippermuseum · 12 Marktkirche.
- **Themen, vier neue:** Jüdisches Leben und Verfolgung · Brücken und Eisenbahn · Schlacht bei Neuwied 1797 · Heddesdorfer Pfingstreiter.
- **Empfehlungen Essen und Trinken:** 15 Gaststätten an Google nachgesehen, alle über der Schwelle; Mike wählt daraus.
- Berichtigt gegenüber Abschnitt 5: Der Zoo nennt über 1.800 Tiere; Monrepos liegt in Segendorf; „Rockenfeld – Rockefeller“ ist nur schwach belegt.

**Offen:** nichts Grundsätzliches. Als Nächstes: Punkte- und Themenliste je Ortsbezirk zur Durchsicht (Abschnitt 7, Stufe 2).

## 10. Quellen

Wikipedia: „Neuwied“, „Neuwied-Innenstadt“, „Abtei Rommersdorf“, „Roentgen-Museum Neuwied“, „David Roentgen“ (abgerufen 4.12.2026); neuwied.de (Liste der 14 Stadtteile). Bestand: `apps/quizaway-reise/daten.js` (Stand Repo 4.12.2026), ausgelesen mit einem Hilfsskript. Nicht nachgeschlagen: Einwohner je Ortsbezirk, Adressen, Öffnungszeiten.

## Anhang A: Nachweise zu den Vorbildern (abgerufen 4.12.2026)

Apps: ricksteves.com/watch-read-listen/audio/audio-europe · App Store VoiceMap (id852027939), izi.TRAVEL (id554726752), SmartGuide (id318062323), GPSmyCity (id417207307), Marco Polo Erlebnistouren (id1445560108), lialo (id1557884307) · de.actionbound.com · support.google.com/maps/answer/6291838.
Schriftreihen: mairdumont.com (Pressemeldung Baedeker-Relaunch 2013; Marco-Polo-Relaunch März 2025; Interview DuMont direkt 2017) · Wikipedia „Baedeker (Reiseführer)“, „Michelin Guide“, „Lonely Planet“ · blog.ricksteves.com (2023-02, „good guidebook“) · reise-know-how.de (Infoblatt CityTrip Köln 2023).
Recht: openstreetmap.org/copyright (ODbL) · developers.google.com/maps/documentation/places/web-service/policies · docs.terra.tripadvisor.com/docs/caching-policy.
Nur aus Suchauszügen, nicht selbst geöffnet: Zahl der Rick-Steves-Touren, Kapitelfolge Rick Steves und Merian, Preise komoot und lialo. Nicht belegt: Auflagen von Baedeker; Restaurant-Behandlung im Grünen Führer; Offline-Verhalten von Atlas Obscura und Tripadvisor.
