# QuizAway Reise-Modus – Grobplan Portierung als App (Apple und Android)

**Version:** 0.4 (nach dritter Reviewrunde; löst v0.3 ab)
**Datum:** 2026-12-03
**Status:** Entschieden ist der Bau (Mike 03.12.2026): zuerst Android, dann iOS; Windows entfällt; keine Regionalpakete mehr für die Webseite. Entscheide E1–E5 aus Runde 3 sind eingearbeitet (Abschnitt 8). Nächster Schritt: Werkzeuge einrichten, dann Phase 1a.
**Änderungen gegenüber v0.3:** Abschnitt 13. **Auswertung der dritten Reviewrunde:** `quizaway-app-huelle-review-runde3-auswertung-2026-12-03.md` (7 Gutachter, Faktencheck). Auswertung der zweiten Runde: Abschnitt 12.

---

## 1. Ausgangslage

Der Prototyp ist eine einzelne Webseite:

| Bestandteil | Größe | Inhalt |
|---|---|---|
| `index.html` | 132 KB | Spiel, Oberfläche, Ortungslogik, Sprachausgabe, Simulation – ein Stück, ohne Framework |
| `daten.js` | 6,67 MB | 588 Orte, 5.038 Karten (Stand 03.12.); wächst um bis zu 30 Orte je Tag |
| `grund-de.js` | 1,7 MB | Grundversorgung: 10.754 Gemeinden ohne Modell-Karten |

Genutzte Browser-Schnittstellen: Geolocation, Wake Lock, Sprachausgabe (`speechSynthesis`), Vibration, `localStorage`, AudioContext, Zwischenablage. Kein Server, kein Login, keine Bilder, keine Landkarte.

**Ortungslogik (neu seit v0.3, auf den Fahrten vom 28.10., 27.11. und 30.11. entstanden):** Fixe schlechter als 50 m gelten nicht für Richtung und Tempo, bis 1.000 m aber als grobe Position · Sprünge über 120 m/s werden verworfen; stimmen drei Fixe in Folge am neuen Ort überein, gilt der neue Ort · eigene Regel mit langer Zeitbasis für die Funkmast-Ortung im Zug (Position steht 30–90 s, springt dann 4–7 km) · Auslösung über Korridore von 5 km, zu Fuß über Punkte mit 60 m Radius (bei grobem GPS 120 m; im Feld noch nicht geprüft). Eine Route holt die Seite online von einem OSRM-Server.

Das Spiel läuft heute im Browser (Feldtests auf dem Samsung Galaxy A34). Bekannte Grenze: **Pings kommen nur bei offenem Bildschirm** (Wake Lock). Bei gesperrtem Handy oder in der Tasche gibt es keinen Hinweis auf einen neuen Ort.

## 2. Warum überhaupt eine App

Nur Gründe, die die Webseite nicht erfüllen kann:

1. **Ortung bei gesperrtem Bildschirm** – der Hauptgrund. Eine Auto- oder Bahnfahrt dauert Stunden; das Handy liegt in der Tasche.
2. **Zuverlässige Sprachausgabe** – im Browser auf iOS wird die Stimme bei Bildschirmsperre abgeschnitten.
3. **Installation über den Store** – Auffindbarkeit, Vertrauen, Update-Mechanik, Zugriff ohne Link.
4. **Datenpakete ohne Browser-Grenzen** (Regionalpakete, später ganz Deutschland mit Karten).

Die Gründe 1 und 2 sind zugleich das, was eine App gegenüber einer „eingewickelten Webseite“ rechtfertigt (Apple-Richtlinie 4.2, Mindestfunktionalität). Fällt Grund 1 weg (etwa weil die Spielerin ohnehin mit offenem Bildschirm spielt), fällt der wichtigste Grund für eine App weg. Alle sechs Reviewer der zweiten Runde bejahen Grund 1. **Mike 03.12.2026: Die App wird gebaut**; Grund 4 gilt jetzt unmittelbar, weil die Datendatei die Marke von 5 MB überschritten hat und die Webseite keine Regionalpakete mehr bekommt.

## 3. Vier Wege

| Weg | Was passiert mit dem Prototyp | Plattformen | Einschätzung |
|---|---|---|---|
| **A. PWA** (installierbare Webseite) | bleibt unverändert | beide, aber kein Store auf iOS | billig; löst Grund 1 **nicht** (iOS lässt PWAs keine Hintergrund-Ortung); bleibt **Plan B** |
| **B. Web-Hülle** (Capacitor) | Spiel bleibt unverändert; native Bausteine für Ortung, Hinweis, Stimme | beide aus einer Codebasis | **Gewählt (Runde 2: 6 von 6, Runde 3: 7 von 7), unter Vorbehalt der Machbarkeitsspitze** |
| **C. Plattformübergreifend neu** (Flutter / React Native) | Spiel-Logik wird neu geschrieben | beide | kein Gewinn gegenüber B; die Regeln der Betriebssysteme zur Hintergrund-Ortung gelten dort genauso |
| **D. Zweimal nativ** (Swift / Kotlin) | alles neu, zweimal | beide | doppelter Aufwand; auch hier keine Befreiung von den Hintergrund-Regeln |

## 4. Zielbild (Weg B)

```
┌──────────────────────────────────────────────────────────┐
│ App-Hülle (Capacitor), je Plattform ein Projekt           │
│                                                           │
│  Web-Ansicht: index.html + Daten                          │
│     ▲ Positionen (Android, Schritt a)                     │
│     │ bzw. „Quiz zu Ort X zeigen“ (Schritt b, iOS)        │
│                                                           │
│  Native Schicht (läuft bei Sperre weiter)                 │
│  ├─ Ortung:  Positionsstrom über einen Vordergrund-Dienst │
│  │           (Android) bzw. Hintergrund-Modus (iOS)       │
│  ├─ Hinweis: Benachrichtigung + Vibration + Stimme        │
│  ├─ Stimme:  native Sprachausgabe                         │
│  └─ Daten:   Pakete laden, Stand je Paket                 │
└──────────────────────────────────────────────────────────┘
```

**Auslöseweg: Positionsstrom statt Geofence (E1).** Runde 3: Bahn 7 von 7, zu Fuß 6 von 7, Auto 5 von 7. Android meldet einen Geofence-Übergang im Hintergrund im Mittel erst nach 2–3 Minuten, bei ruhendem Gerät bis 6 Minuten, und empfiehlt Radien ab 100–150 m; bei 130 km/h ist man in der Zeit 4–6 km weiter. Das Geofence-Fenster aus v0.3 (iOS höchstens 20 Regionen, Android 100) bleibt als **Rückfall**, falls der Akku-Abbruchwert überschritten wird; seine Beschreibung (die nächsten ≤ 18 Korridore in Fahrtrichtung, Nachschub bei jedem Übergang) steht in v0.3, Abschnitt 4.

**Wo die Ortungsregeln laufen (E2).** Sie müssen dort liegen, wo ausgelöst wird (Runde 3: 7 von 7).
- **Schritt a (Android zuerst):** Der Vordergrund-Dienst liefert Positionen in die Web-Ansicht; die vorhandene JavaScript-Logik filtert und löst aus; nativ sind nur Benachrichtigung, Vibration und Stimme. Sechs von sieben Gutachtern halten das über Stunden für unzuverlässig, belegt hat es keiner; die Plugin-Beschreibungen setzen es voraus (Einstellung `android.useLegacyBridge: true`). Die Fahrt auf dem A34 entscheidet.
- **Schritt b (nur wenn a scheitert, und in jedem Fall für iOS):** Filterregeln und Auslösung entstehen nativ. Die native Schicht liest dafür eine kleine Ortsliste (Slug, Koordinate, Korridor, Hinweis-Satz) aus den Paketdaten. Schwellen und Korridore kommen aus **einer** Datei für beide Fassungen; beide werden mit denselben aufgezeichneten Fahrten automatisch gegeneinander geprüft.
- Als Endbild verlässt sich die App nicht auf eine laufende Web-Ansicht (Runde 3: 7 von 7); auf iOS ist sie bei Sperre eingefroren oder entladen.

Im Browser fallen dieselben Aufrufe auf die heutigen Browser-Schnittstellen zurück. **So bleibt die Webseite lauffähig und ist weiterhin die Entwicklungsumgebung.** Die Schnittstelle ist so schmal, dass ein Plugin-Wechsel unter 200 LOC bleibt.

**Plugin für die Ortung (E3):** `@capgo/background-geolocation` für die Machbarkeitsspitze (Runde 2: 6 von 6; Runde 3: 4 von 7). Vor dem Einrichten klären, ob es Capacitor 8 oder 9 verlangt (die Beschreibung nennt beides). Netzanfragen aus der Web-Ansicht werden auf Android im Hintergrund gedrosselt – betrifft das Nachladen von Paketen, nicht die Ortung. Ersatz und Vergleich, falls Capgo die Kriterien verfehlt: `@transistorsoft/capacitor-background-geolocation` (Runde 3: 3 von 7; Debug-Builds frei, Release-Builds lizenzpflichtig) oder `@capacitor-community/background-geolocation`.

**Datenhaltung (E5):** kein SQLite (Entscheid 12.10.). Zu unterscheiden sind das **Ausgangspaket** (im App-Paket, als JS-Datei möglich; die App startet damit ohne Netz) und **nachgeladene Pakete** vom eigenen Server. Für nachgeladene Pakete gilt:
- reines **JSON**, keine `.js`-Dateien (Apple-Regel 2.5.2: kein nachgeladener Code, der Funktionen einführt oder ändert);
- Stand und Prüfsumme je Paket, Formatnummer in der Übersicht; umgeschaltet wird erst nach vollständigem Laden, sonst bleibt die letzte gültige Fassung;
- kein Paketwechsel während einer Fahrt;
- der Spielstand hängt an unveränderlichen Karten-Kennungen, nicht am Paketstand;
- braucht die App beim ersten Start Zusatzdaten, nennt sie die Größe und fragt vorher (Apple-Regel 4.2.3);
- geladen wird über eine native Netzanfrage, nicht aus der Web-Ansicht.
Inhaltsfehler sind damit ohne neue App-Fassung korrigierbar. Gemessen wird: Größe des installierten Pakets, Zeit bis zum Spielstart, Ladezeit beim Neuaufbau der Web-Ansicht, Abfragezeit je Ortswechsel.

## 5. Phasen

| Phase | Ergebnis | Grobaufwand* |
|---|---|---|
| **0 Entscheid** | **Erledigt 03.12.2026:** drei Reviewrunden, Mike entscheidet den Bau (Android zuerst) und E1–E5. | – |
| **0a Werkzeuge** | JDK, Android Studio mit SDK und `adb` auf dem PC; USB-Debugging am A34; die unveränderte Seite läuft als App auf dem A34, startet ohne Netz, Simulation läuft. Zeitbox ein halber Tag für die Einrichtung. | 1–2 Tage* |
| **1a Machbarkeitsspitze Android, Schritt a** | Capgo-Plugin, Vordergrund-Dienst ab „Fahrt starten“, Positionen in die Web-Ansicht, vorhandene JS-Logik löst aus; Benachrichtigung, Vibration und native Stimme in Rohform. Echte Fahrt mit dem A34. Noch keine Datenpakete. Ergebnis: Messung nach 5a. | 3–5 Tage + Fahrten* |
| **1b Schritt b** | Nur wenn 1a die Kriterien verfehlt: Filter und Auslösung nativ (Abschnitt 4), erneute Fahrt. | wird nach 1a geschätzt |
| **1c iOS-Vorprüfung** | Parallel zu 1a, ohne Code: Regeln und Plugin-Grenzen für iOS aus der Dokumentation; ein Drehbuch für Berechtigungen, Ereignisse und Begründungstexte, das für beide Systeme gilt (E4). | 1 Tag* |
| **1d iOS-Versuch** | Nach bestandenem 1a, bevor nativ gebaut wird: kleiner Ortungs-Versuch auf dem gemieteten Cloud-Mac mit gesperrtem Bildschirm (E4). Die volle iOS-Spitze nach 5a folgt später. | wird nach 1a geschätzt |
| **Go/No-Go** | Je Plattform: weiter nur, wenn 5a erfüllt ist oder ein dokumentierter Kompromiss steht (z. B. nur Android, oder Plan B). Ein bestandenes Android sagt nichts über iOS. | – |
| **2 Schnittstelle** | `index.html` ruft Ortung/Stimme/Wachhalten über eine Abstraktion; Browser-Rückfall; Webseite weiterhin spielbar; Spielstand nach jedem Zug gesichert | 3–5 Tage |
| **3 Ortung fertig** | Erklärbildschirm vor der Berechtigungsfrage; Umgang mit „nur ungefähr“ / „nur bei Nutzung“ / Entzug / zweiter Android-Dialog; sichtbarer Ortungszustand; Hinweis „App nicht wegwischen“; Akku-Takt; Hintergrund-Audio; Vibrations-Rückfall | 6–8 Tage |
| **4 Daten** | Paketdaten vs. nachladbare Pakete, Versionsstand, Aktualisierung ohne App-Update | 3–4 Tage |
| **5 Store-Vorbereitung** | Entwicklerkonten, Datenschutzerklärung, Berechtigungstexte, Quellenseite, Markenprüfung, Screenshots, Store-Texte, Video für Google, iPad-Darstellung | 3–5 Tage + Wartezeiten |
| **6 Beta** | TestFlight und interner Test mit 3–5 Personen, mindestens eine mehrstündige Fahrt je Plattform, Android auf zwei Herstellern | 2 Wochen Laufzeit |
| **7 Veröffentlichung** | Freigabe durch beide Stores | nicht planbar; Googles Prüfung des Hintergrund-Standorts kann Wochen dauern |

\* Arbeitstage einer Person. Die mit * markierten Zahlen der Phasen 0a, 1a und 1c sind eine Schätzung vom 03.12., von keinem Gutachter geprüft. Phasen 1 + 3 zusammen: Reviewer-Spannen 10–16, 10–15, 12–16, 10–14, 12–18, 12–16 → **12–16 Tage** angesetzt. Für die übrigen Phasen hielt kein Reviewer die Schätzung für falsch. **Die Schätzung wird nach Phase 1 neu gesetzt.** Phasen 1–2 ergeben schon eine nutzbare App ohne Hintergrund-Ortung – Plan B.

### 5a. Messbare Kriterien für die Machbarkeitsspitze

Je Plattform, auf einer Fahrt von mindestens 90 Minuten mit gesperrtem Bildschirm, Handy in der Tasche. **Eine Fahrt auf einem Gerät ist eine schmale Grundlage** (Runde 3): Das Ergebnis gilt für dieses Gerät und diesen Systemstand; vor dem Go eine zweite Fahrt, in der Beta ein zweites Gerät.

| Messgröße | Bestanden, wenn | Reviewer |
|---|---|---|
| Erkannte Orte | ≥ 90 % der durchfahrenen Korridore lösen einen Hinweis aus (Tunnelabschnitte ausgenommen) | 5 passt, 1 wollte 80 % |
| Verspätung | Hinweis kommt, solange das Fahrzeug noch im Korridor ist; Korridore unter 3 Minuten Fahrzeit gelten nicht | 6 passt (1 mit dieser Ergänzung) |
| Fehlalarme | ≤ 1 je Stunde. Als Fehlalarm zählt ein Hinweis zu einem Ort, dessen Korridor nicht durchfahren wurde; ein zweiter Hinweis zum selben Ort auf derselben Fahrt (Stau, Rückweg) zählt eigens als „doppelt“ und soll 0 sein. | 5 passt, 1 wollte 0,5; Zählweise ergänzt nach Runde 3 |
| Akku | **Abbruch bei > 10 %/h** zusätzlich. 6 %/h bleibt Messgröße ohne Zusage (E1: mit Positionsstrom statt Geofence nicht mehr als erreichbar vorausgesetzt); über 10 %/h erst das Abtast-Intervall strecken, dann das Geofence-Fenster als Rückfall prüfen. | Runde 2: 3 passt, 2 wollten 5–6 %, 1 wollte 15 % |
| Hinweis | Text wird bei Sperre vollständig gesprochen **oder** Vibration + Benachrichtigung kommen an; Stimme allein darf nicht das einzige Signal sein | 6 passt (1 mit Vibrations-Zusatz) |
| Wiederaufnahme | Nach Beenden durch das System: beim nächsten Öffnen steht der letzte Spielstand innerhalb von 30 s, keine neue Runde. Ein selbsttätiger Neustart der App wird nicht verlangt. | 5 passt, 1 mit dieser Präzisierung |

**Zusätzlich zu prüfen (Runde 3), je mit ja/nein im Protokoll:**
- Akku-Verwaltung des Herstellers: Fahrt einmal mit, einmal ohne Freigabe „nicht eingeschränkt“ (Behauptung eines Gutachters, Samsung beende den Dienst nach 15–30 Minuten – unbelegt).
- Störfälle: Standort-Freigabe entzogen · Ortung am Gerät aus · Energiesparmodus · Neustart des Geräts · App von Hand beendet. Erwartet wird jeweils ein sichtbarer Zustand beim nächsten Öffnen, kein stilles Schweigen.
- Ton: Anruf, Navigations-App, Bluetooth-Wechsel, Stummschaltung – Vibration und Benachrichtigung kommen trotzdem an, nichts wird doppelt gesprochen.
- Ladezeit der Daten, wenn das System die Web-Ansicht neu aufbauen musste.
- Wiederanlauf der Ortung, wenn das System den Prozess beendet hat.

Protokoll: Zeit, GPS-Position, ausgelöster Ort, gesprochener Text – als Datei auf dem Gerät, danach am PC ausgewertet, **dann gelöscht** (Bewegungsprofil).

## 6. Plattform-Besonderheiten

**Apple (iOS)**
- Hintergrund-Ortung braucht den Hintergrund-Modus `location` und die Berechtigung „Immer“. Der Dialog für „Immer“ kommt pro Installation nur einmal; eine Ablehnung ist nur über die Einstellungen zu heilen → Erklärbildschirm vor dem Dialog (Phase 3).
- Höchstens 20 überwachte Regionen je App → Geofence-Fenster (Abschnitt 4).
- Die Begründungstexte für die Berechtigungen (in der Info.plist) müssen den Zweck konkret nennen; vage Texte sind ein häufiger Ablehnungsgrund.
- Sprachausgabe bei Sperre braucht zusätzlich den Hintergrund-Modus `audio`; Apple prüft dessen Verwendung getrennt von der Ortung.
- Wird die App von der Spielerin weggewischt, endet die Ortung bis zum nächsten Öffnen – Regel des Systems, kein Plugin-Fehler. Hinweis in die Einführung.
- Richtlinie 4.2 (Mindestfunktionalität): Hintergrund-Ortung und native Stimme sind der Mehrwert gegenüber der Webseite; so in den Prüfer-Notizen begründen.
- Richtlinie 5.2 (geistiges Eigentum): Quellenseite in der App beugt Rückfragen vor.
- Drei getrennte Pflichten: (1) Datenschutzangaben im Store, (2) Berechtigungstexte in der App, (3) Privacy Manifest – ob und wofür (3) nötig ist, hängt von den genutzten APIs und Plugins ab und wird in Phase 5 anhand der konkreten Toolchain geprüft.
- Build nur auf macOS mit Xcode oder über einen Cloud-Build-Dienst (Abschnitt 8, Nr. 4). iPad: Die App muss dort zumindest sinnvoll laufen; Hochformat-Layout genügt.
- Entwicklerkonto 99 USD/Jahr.

**Android**
- Hintergrund-Ortung über Geofences des Systems, ergänzt um einen Vordergrund-Dienst mit dauerhafter Benachrichtigung während der Fahrt; „Standort im Hintergrund“ ist seit Android 10 eine **zweite, getrennte** Berechtigungsfrage – eine Ablehnung dort macht die Ortung stumm, ohne dass die Spielerin es merkt → Zustand sichtbar anzeigen (Phase 3).
- Höchstens 100 Geofences je App; Meldung im Hintergrund im Mittel nach 2–3 Minuten (nur noch für den Rückfall von Belang).
- Ein Standort-Vordergrund-Dienst lässt sich seit Android 12 nicht mehr starten, wenn die App schon im Hintergrund ist: Er beginnt beim Tippen auf „Fahrt starten“, nie später.
- Verteilung zunächst als App-Datei direkt auf wenige Geräte (Mike 03.12.). Vor der ersten Weitergabe: Signierschlüssel erzeugen und sichern (liegt bei Mike, nie im Repo), Weg für Updates über eine installierte Fassung festlegen, Spielstand über Updates hinweg prüfen.
- Play Console 25 USD einmalig; Datensicherheits-Formular; Google verlangt für Hintergrund-Standort eine gesonderte Begründung und ein Video des Anwendungsfalls; die Prüfung kann Wochen dauern.
- Akku-Sparmodi einzelner Hersteller beenden Dienste; Offline-Sprachausgabe klingt je Hersteller unterschiedlich oder fehlt → Vibration + Benachrichtigung als Rückfall, Beta auf mindestens zwei Herstellern.

**Beide**
- Ein Nachweis auf einer Plattform gilt nicht für die andere; die Kriterien in 5a werden je Plattform erfüllt.
- Ortung beginnt nur nach bewusstem „Fahrt starten“ und endet mit „Fahrt beenden“ – kein Dauer-Tracking. Das ist zugleich das Argument gegenüber beiden Store-Prüfungen.
- Wake Lock wird in der App überflüssig; im Browser-Rückfall bleibt er.
- Datenschutz: Positionen werden nur auf dem Gerät verarbeitet, nichts geht an einen Server. Damit entfällt eine Einwilligung über die Systemberechtigung hinaus; eine Datenschutzerklärung (Store-Pflicht beider Anbieter) ist trotzdem nötig und sagt genau das.
- Quellen- und Lizenzseite in der App (Wikipedia CC BY-SA 4.0, GeoBasis-DE/BKG, Wikidata CC0) – gilt bereits für die Webseite.
- Name „QuizAway“: Ein Reviewer nennt eine US-Marke (Klasse 41, 2019), unbelegt. **Fester Termin vor Phase 5:** DPMA/EUIPO prüfen, auch „Quiz-Away“ und „Quiz Away“.

## 7. Risiken

Jedes Risiko hat einen Prüfzeitpunkt und ein Abbruchkriterium.

| Risiko | Folge | Gegenmittel | Prüfung | Abbruch, wenn |
|---|---|---|---|---|
| Hintergrund-Ortung unzuverlässig | Hauptgrund für die App entfällt | Machbarkeitsspitze zuerst; Plan B | Phase 1 | Kriterien 5a auf iOS verfehlt |
| Geofence-Ereignis erreicht bei entladener WebView keinen Hinweis | App schweigt genau im Zustand, für den sie gebaut wird | Hinweis-Schicht nativ (Abschnitt 4); in Phase 1 ausdrücklich mit entladener WebView testen | Phase 1 | Hinweis braucht JavaScript |
| Geofence-Grenze (iOS 20, Android 100) | Orte verpasst | Geofence-Fenster mit Nachschub bei jedem Übergang; Rückfall: periodische Positionsprüfung | Phase 1 | Fenster-Nachschub verpasst Orte |
| Akku und Wärme über 3 Stunden Fahrt | Spielerin schaltet ab | Geofence statt Dauer-GPS; Takt dicht/normal/ruhig | Phase 1, Beta | > 10 %/h |
| GPS ungenau, Ort übersprungen, Hinweis zu spät | Spiel wirkt kaputt | Korridor je Ort weiten; verpasster Ort beim nächsten Halt nachholen („Du bist eben durch X gefahren“) | Phase 1 | < 90 % erkannt |
| Stimme bei Sperre stumm oder je Gerät schlecht | Hinweis geht unter | Hintergrund-Modus `audio`; Vibration + Benachrichtigung immer zusätzlich | Phase 1, Beta | Apple lehnt `audio` ab **und** Vibration reicht nicht |
| Berechtigung nur „bei Nutzung“ / „ungefähr“ / zweiter Android-Dialog abgelehnt / später entzogen | App schweigt ohne Erklärung | Erklärbildschirm; Zustand sichtbar („Ortung aus – antippen“) | Phase 3 | – (Gestaltung) |
| App vom System beendet oder weggewischt | Runde verloren, Ortung aus | Spielstand nach jedem Zug sichern; Hinweis in der Einführung | Phase 2 | – |
| Nachgeladenes Paket passt nicht zum Spielstand | Karten fehlen oder doppeln | Paketversion im Spielstand; Prüfung beim Start | Phase 4 | – |
| Kein Mac verfügbar | iOS-Build nur über Cloud, Fehlersuche mühsam | Abschnitt 8 Nr. 4 vor Phase 1 klären | Phase 0 | – |
| Plugin verwaist (ein Maintainer) oder bricht mit neuer iOS/Android-Version | Wartungslast auf eine Person | schmale Schnittstelle (< 200 LOC Wechsel); Ersatz-Plugins benannt; jährlicher Prüftermin nach den Herbst-Releases | Phase 1, dann jährlich | – |
| Store-Richtlinien verschärfen sich nach Veröffentlichung | App fliegt aus dem Store oder Update blockiert | Plan B bleibt veröffentlichbar; jährlicher Prüftermin | jährlich | – |
| Apple lehnt „Immer“-Ortung als unnötig ab | Kernfunktion fehlt auf iOS | Ortung nur nach „Fahrt starten“; Begründung im Prüfer-Hinweis; **Plan B:** Zwischenstand nach Phase 2 (Vordergrund + Wake Lock + Hinweis „Bildschirm an lassen“) | Phase 7 | zweite Ablehnung nach Nachbesserung |
| Google-Prüfung des Hintergrund-Standorts dauert Wochen | Termin rutscht | Phase 5 früh einreichen; kein fester Veröffentlichungstermin versprechen | Phase 5 | – |
| Fahrtprotokoll als Bewegungsprofil | Datenschutz | lokal, nach Auswertung löschen | Phase 1 | – |
| Store-Texte, Screenshots, Datenschutz unterschätzt | Verzögerung | Phase 5 mit Checkliste | Phase 5 | – |
| Karten mit wörtlichen Quellsätzen | Richtlinie 5.2 | Prüfskript auf lange gleiche Wortfolgen (ohne Modell), vor Phase 5 | Phase 5 | – |
| **Neu in v0.4:** Web-Ansicht rechnet bei Sperre nicht zuverlässig weiter (Android) | Schritt a trägt nicht | Schritt b; die Fahrt entscheidet | Phase 1a | 5a verfehlt |
| Akku-Verwaltung des Herstellers beendet oder drosselt den Dienst | Ortung fällt nach einiger Zeit still aus | Freigabe von Hand, Hinweis in der Einführung, Zustand sichtbar | Phase 1a | – |
| Ortungsregeln zweimal vorhanden (JS und nativ) laufen auseinander | App und Webseite verhalten sich verschieden | eine Parameterdatei; automatischer Vergleich mit aufgezeichneten Fahrten | Phase 1b / iOS | – |
| Route kommt online vom OSRM-Server | im Funkloch keine Route, keine Korridore entlang der Strecke | Route bei „Fahrt starten“ holen und für die Fahrt behalten; ohne Route Nähe-Regel | Phase 2 | – |
| Sprachausgabe verliert den Audio-Fokus | Hinweis geht unter oder kommt doppelt | Vibration + Benachrichtigung tragen allein; Fälle in 5a | Phase 1a, Beta | – |
| Beschädigtes oder halb geladenes Paket; Paketwechsel während der Fahrt | App unbrauchbar oder falsche Karten | Regeln in Abschnitt 4 (Prüfsumme, Umschalten erst nach vollständigem Laden, Rückfall) | Phase 4 | – |
| Protokolle und Server-Zugriffe widersprechen „Positionen bleiben auf dem Gerät“ | Datenschutz | Fahrtprotokoll nur lokal und nach Auswertung löschen; Paket-Abrufe verraten höchstens die geladene Region – so in der Datenschutzerklärung nennen; Hinweistext für Mitfahrende im Feldtest | Phase 1a, Phase 5 | – |
| Android besteht, iOS scheitert später | Schnittstelle und Auslöseweg ändern sich nachträglich | 1c und 1d vor nativer Arbeit; Ereignisse plattformneutral festlegen | Phase 1c/1d | – |

## 8. Was Mike entscheidet und von Hand macht (Hebel)

**Entscheide Mike 03.12.2026:**
- Die App wird gebaut; für die Webseite keine Regionalpakete mehr. **Zuerst Android, dann iOS**; Windows entfällt. Android-Testgerät: Samsung Galaxy A34. Verteilung zunächst als App-Datei direkt.
- **E1** Positionsstrom statt Geofence in allen drei Betriebsarten; Akku-Abbruch 10 %/h bleibt, 6 %/h wird Messgröße ohne Zusage.
- **E2** Android-Spitze in zwei Schritten (Abschnitt 4): erst die vorhandene JS-Logik mit Vordergrund-Dienst messen, nativ nachbauen nur bei Scheitern.
- **E3** Capgo für die Spitze; Transistorsoft nur als Vergleich im Debug-Build, falls Capgo die Kriterien verfehlt.
- **E4** iOS: jetzt Dokumentations-Prüfung und gemeinsames Berechtigungs-Drehbuch; Versuch auf dem Cloud-Mac nach bestandenem Schritt a.
- **E5** Nachgeladene Pakete als JSON mit den Auflagen aus Abschnitt 4 (ergänzt den Entscheid vom 12.10.).

Die folgenden Punkte stammen aus v0.3 (17.10.); wo sie das iPad und den Cloud-Mac betreffen, gelten sie für die iOS-Phase weiter. Nr. 1 und 2 sind durch den Entscheid vom 03.12. erledigt.

1. **Ob überhaupt** – reicht die Webseite mit Wake Lock für den Alltag? Der Feldtest auf dem iPhone (liegt bei Mike) zeigt das. Vor dieser Antwort wird nichts gebaut.
2. **Wann** – nicht vor dem 5.11.; danach konkurriert die App mit weiteren Orten und Regionen um das Tagesbudget.
3. **Go/No-Go nach Phase 1** – Mike liest das Fahrtprotokoll und entscheidet gegen die Kriterien in 5a. **Entschieden (Mike 17.10.):** Akku-Abbruch bei 10 %/h, Ziel 6 %/h.
4. **Mac für Phase 1** – die Reviewer sind 3:3 zwischen „Mac leihen“ und „Cloud-Build (GitHub-Actions-macOS-Runner oder Codemagic)“. **Mike 17.10.: kein Mac zum Leihen.** Ein Mac ist nicht zwingend: Build, Signatur und TestFlight-Upload laufen über einen macOS-Runner in der Cloud; getestet wird auf dem iPhone über TestFlight; Fehler in der App-WebView kommen über das Fahrtprotokoll (Logdatei mit Teilen-Knopf) ans Licht, weil ohne Mac der Safari Web Inspector fehlt. **Entschieden (Mike 17.10.):** für Phase 1 einen Mac mini in der Cloud **mieten** (Scaleway oder MacinCloud, Remote-Desktop, voller Xcode) – schnelle Build-Zyklen ohne Kauf; Kauf eines gebrauchten Mac mini erst nach bestandenem Go/No-Go. Apple-Entwicklerkonto in jedem Fall nötig.
5. **Entwicklerkonten** anlegen (Apple, Google) – Identität, Zahlung, Verträge: nur Mike.
6. **Fahrten für Phase 1 und Beta** – nur echte Fahrten zeigen, ob Pings bei Sperre ankommen. **Testgerät (Mike 17.10.: kein eigenes iPhone, nur iPad):** Für Build, TestFlight und Bedienung genügt das iPad. Für die Messung in 5a braucht es ein Gerät mit GPS – das haben nur iPad-Modelle „Wi-Fi + Cellular“; ein reines Wi-Fi-iPad ortet nur über WLAN und ist im Auto und in der Bahn blind. **Entschieden (Mike 17.10.):** Testgerät ist das iPad Air 4. Generation (2020, Wi-Fi + Cellular, eigener GPS-Empfänger, aktuelles iPadOS; keine SIM nötig, GPS arbeitet ohne Mobilfunk). Phase 1 misst damit; Akkuwerte sind nur Richtwert, weil der iPad-Akku größer ist. Die Beta läuft zusätzlich auf dem iPhone der Tochter (TestFlight-Einladung), weil das die Zielplattform ist.
7. **Markenprüfung, Store-Texte, Screenshots** – fester Termin vor Phase 5.
8. **Beta-Tester** auswählen (Familie, Freunde; mindestens ein Android-Gerät eines zweiten Herstellers).

## 9. Fragen an den Reviewer

Drei Runden sind ausgewertet (Runde 2: Abschnitt 12; Runde 3: `quizaway-app-huelle-review-runde3-auswertung-2026-12-03.md`). Eine vierte Runde ist erst nach Phase 1a sinnvoll, mit dem Fahrtprotokoll als Grundlage.

## 10. Nicht Teil dieses Plans

- Mehrspieler / Duell (eigene Konzepte unter `docs/konzepte/quizaway-7a-*`, ruhen)
- Neue Spielfamilien oder Regionen (laufen in der Daten-Kette weiter, unabhängig von der App)
- Einnahmen, Preismodell, Werbung
- Windows; Regionalpakete für die Webseite (Mike 03.12.)

## 11. Änderungen v0.2 → v0.3

- **Zielbild:** Hinweis-Schicht nativ, ohne JavaScript (3 Reviewer: Geofence-Ereignis erreicht die entladene WebView nicht). Geofence-Fenster wegen der Grenze von 20 (iOS) / 100 (Android) Regionen (3 Reviewer). Phase 1 um 1 Tag, Phase 3 um 1 Tag erhöht.
- **Plugin:** Capgo festgelegt (6/6); Ersatz Community oder Transistorsoft.
- **Aufwand Phase 1 + 3:** 12–16 Tage (Mitte der sechs Spannen).
- **5a:** Tunnel ausgenommen; Korridore unter 3 min gelten nicht; Akku als Abbruch 10 %/h + Ziel 6 %/h (Entscheid Mike offen); Hinweis = Stimme **oder** Vibration + Benachrichtigung; Wiederaufnahme präzisiert („beim nächsten Öffnen, 30 s“); Protokoll löschen.
- **Risiken neu:** Geofence-Ereignis ohne WebView, Geofence-Grenze, Paketversion vs. Spielstand, Store-Richtlinien später, Google-Prüfdauer, Fahrtprotokoll, zweiter Android-Dialog, Android-Stimmqualität.
- **Markenprüfung** mit festem Termin vor Phase 5.
- **Abschnitt 9** geschlossen; Abschnitt 12 neu.

## 12. Auswertung der zweiten Reviewrunde (6 Antworten)

| Frage | Ergebnis | Übernommen |
|---|---|---|
| 1 App lohnt? | 6× Ja | ja |
| 2 Capacitor? | 6× Ja | ja |
| 3 Plugin | 6× Capgo erste Wahl; Ersatz 4× Community, 2× Transistorsoft; 6× „Geofences ja“ (alle nach Dokumentation, keiner nach Test) | ja, Test in Phase 1 |
| 4 Mac Phase 1 | 3× leihen, 3× Cloud; danach 3× Cloud, 2× kaufen, 1× leihen | Entscheid Mike (8.4) |
| 5 Aufwand 1+3 | 10–16 / 10–15 / 12–16 / 10–14 / 12–18 / 12–16 | 12–16 |
| 6 SQLite | 6× beibehalten | ja |
| 7 Risiken | 20 Stichpunkte, 8 neue Risiken übernommen (Abschnitt 11) | teilweise |
| 8 Kriterien | Erkannt: 5 passt / 1× 80 % · Verspätung: 6 passt · Fehlalarm: 5 passt / 1× 0,5 · Akku: 3 passt / 5 % / 6 % / 15 % · Stimme: 6 passt · Wiederaufnahme: 5 passt / 1 präzisiert | Mehrheit, Akku offen |

**Nicht übernommen nach Faktencheck:**
- „Google Play untersagt seit Ende Oktober 2026 Vordergrunddienste nur für Geofencing“ (DeepSeek) – Datum liegt nach dem heutigen Tag, nicht belegbar; die Android-Umsetzung nutzt ohnehin System-Geofences und den Dienst nur während „Fahrt“.
- „iOS 26 startet nach Force-Quit Region-Monitoring nicht mehr neu“ (DeepSeek) – das war nie anders: Nach Wegwischen ruht jede Ortung bis zum nächsten Öffnen (steht in Abschnitt 6). Die Präzisierung des Kriteriums „Wiederaufnahme“ ist trotzdem richtig und übernommen.
- Erkannte Orte 80 % (GLM) – Tunnel werden ausgenommen, damit bleibt 90 % haltbar.
- Akku 15 %/h (Qwen) – widerspricht dem Zweck der Geofences; abgelehnt.
- „Offline-Fähigkeit nachladbarer Pakete durch Store-Restriktionen gefährdet“ (Qwen) – kein bekannter Mechanismus.
- Ersatz Transistorsoft als Paketname: `@transistorsoft/capacitor-background-geolocation` (von GLM/Qwen richtig genannt; in Runde 1 falsch).

## 13. Änderungen v0.3 → v0.4 (03.12.2026)

- **Entscheid zum Bau** (Mike): Android zuerst, dann iOS; Windows entfällt; keine Regionalpakete für die Webseite; Testgerät A34; Verteilung zunächst als App-Datei.
- **Ausgangslage** auf den Stand 03.12. gebracht (132 KB, 6,67 MB, 588 Orte); die Ortungslogik aus den Feldfahrten beschrieben.
- **Zielbild:** Positionsstrom statt Geofence als Auslöseweg (E1), Geofence-Fenster nur noch Rückfall. Android in zwei Schritten: erst die JS-Logik mit Vordergrund-Dienst, nativ nachbauen nur bei Scheitern (E2). Datenhaltung: nachgeladene Pakete als JSON mit Auflagen (E5).
- **Phasen:** 0 erledigt; neu 0a (Werkzeuge), 1a/1b (Android-Spitze), 1c/1d (iOS-Vorprüfung und -Versuch, E4); Go/No-Go je Plattform.
- **5a:** Hinweis zur schmalen Testgrundlage; Zählweise für Fehlalarme und doppelte Hinweise; Akku-Ziel ohne Zusage; Prüfliste für Hersteller-Akku-Verwaltung, Störfälle, Ton, Ladezeit, Wiederanlauf.
- **Abschnitt 6:** Startregel für den Vordergrund-Dienst; Signierschlüssel und Update-Weg.
- **Risiken neu:** acht Zeilen (Web-Ansicht bei Sperre, Hersteller-Akku-Verwaltung, doppelte Ortungsregeln, Route online, Audio-Fokus, Paketfehler, Datenwege, Android besteht / iOS scheitert).
- **Aus v0.3 unverändert übernommen:** Gründe für die App, die vier Wege, Kriterien 5a im Kern, Apple- und Android-Besonderheiten, Risiken, Entscheide vom 17.10. (Cloud-Mac, iPad Air 4), Auswertung der zweiten Runde.
- **Überholt, im Text belassen und hier vermerkt:** In Abschnitt 6 und 7 nennen einzelne Zeilen aus v0.3 noch Geofences als Hauptweg (iOS „→ Geofence-Fenster“, Android „über Geofences des Systems“, Risiko-Zeilen „Geofence-Ereignis …“ und „Geofence-Grenze“). Sie gelten nur noch für den Rückfall nach E1.
