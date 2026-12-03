"""Grobplan App-Portierung v0.3 -> v0.4 (Entscheide Mike 03.12.2026, Reviewrunde 3).

Kopiert v0.3 und ersetzt gezielt: Kopf, Ausgangslage, Zielbild (Abschnitt 4 als Block zwischen zwei Marken),
Phasen 0/1, Ergänzungen in 5a, 6, 7, 8, 9 und hängt Abschnitt 13 an. Alles Übrige bleibt wörtlich.
Aufruf: python -X utf8 scripts/data-build/edit_app_grobplan_v04_2026-12-03.py
"""
import io
import os

ORDNER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'docs', 'konzepte')
ALT = os.path.join(ORDNER, 'quizaway-app-portierung-grobplan-v0.3-2026-10-17.md')
NEU = os.path.join(ORDNER, 'quizaway-app-portierung-grobplan-v0.4-2026-12-03.md')

t = io.open(ALT, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in t else '\n'
t = t.replace('\r\n', '\n')
alt_laenge = len(t)


def ers(alt, neu):
    global t
    assert t.count(alt) == 1, (alt[:60], t.count(alt))
    t = t.replace(alt, neu)


def block(von, bis, neu):
    """ersetzt alles ab Marke `von` bis vor Marke `bis`"""
    global t
    assert t.count(von) == 1 and t.count(bis) == 1, (von, bis)
    a, b = t.index(von), t.index(bis)
    assert a < b
    t = t[:a] + neu + t[b:]


# --- Kopf
block('**Version:** 0.3', '---\n\n## 1. Ausgangslage', '''**Version:** 0.4 (nach dritter Reviewrunde; löst v0.3 ab)
**Datum:** 2026-12-03
**Status:** Entschieden ist der Bau (Mike 03.12.2026): zuerst Android, dann iOS; Windows entfällt; keine Regionalpakete mehr für die Webseite. Entscheide E1–E5 aus Runde 3 sind eingearbeitet (Abschnitt 8). Nächster Schritt: Werkzeuge einrichten, dann Phase 1a.
**Änderungen gegenüber v0.3:** Abschnitt 13. **Auswertung der dritten Reviewrunde:** `quizaway-app-huelle-review-runde3-auswertung-2026-12-03.md` (7 Gutachter, Faktencheck). Auswertung der zweiten Runde: Abschnitt 12.

''')

# --- 1 Ausgangslage
ers('| `index.html` | 70 KB | Spiel, Oberfläche, GPS-Logik, Sprachausgabe – ein Stück, ohne Framework |',
    '| `index.html` | 132 KB | Spiel, Oberfläche, Ortungslogik, Sprachausgabe, Simulation – ein Stück, ohne Framework |')
ers('| `daten.js` | 4,4 MB | 417 Geschichten-Orte, 3.591 Karten (Stand 17.10.) |',
    '| `daten.js` | 6,67 MB | 588 Orte, 5.038 Karten (Stand 03.12.); wächst um bis zu 30 Orte je Tag |')
ers('Das Spiel läuft heute auf dem iPhone im Browser. Bekannte Grenze:',
    '''**Ortungslogik (neu seit v0.3, auf den Fahrten vom 28.10., 27.11. und 30.11. entstanden):** Fixe schlechter als 50 m gelten nicht für Richtung und Tempo, bis 1.000 m aber als grobe Position · Sprünge über 120 m/s werden verworfen; stimmen drei Fixe in Folge am neuen Ort überein, gilt der neue Ort · eigene Regel mit langer Zeitbasis für die Funkmast-Ortung im Zug (Position steht 30–90 s, springt dann 4–7 km) · Auslösung über Korridore von 5 km, zu Fuß über Punkte mit 60 m Radius (bei grobem GPS 120 m; im Feld noch nicht geprüft). Eine Route holt die Seite online von einem OSRM-Server.

Das Spiel läuft heute im Browser (Feldtests auf dem Samsung Galaxy A34). Bekannte Grenze:''')

# --- 2 Warum
ers('Alle sechs Reviewer bejahen Grund 1; den Beleg liefert erst der Feldtest der Webseite.',
    'Alle sechs Reviewer der zweiten Runde bejahen Grund 1. **Mike 03.12.2026: Die App wird gebaut**; Grund 4 gilt jetzt unmittelbar, weil die Datendatei die Marke von 5 MB überschritten hat und die Webseite keine Regionalpakete mehr bekommt.')

# --- 3 Wege
ers('**Vorschlag (6 von 6 Reviewern), unter Vorbehalt der Machbarkeitsspitze**',
    '**Gewählt (Runde 2: 6 von 6, Runde 3: 7 von 7), unter Vorbehalt der Machbarkeitsspitze**')

# --- 4 Zielbild (ganzer Abschnitt)
block('## 4. Zielbild (Weg B)', '## 5. Phasen', '''## 4. Zielbild (Weg B)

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

**Auslöseweg: Positionsstrom statt Geofence (E1).** Runde 3: Bahn 7 von 7, zu Fuß 6 von 7, Auto 5 von 7. Android meldet einen Geofence-Übergang im Hintergrund im Mittel erst nach 2–3 Minuten, bei ruhendem Gerät bis 6 Minuten, und empfiehlt Radien ab 100–150 m; bei 130 km/h ist man in der Zeit 4–6 km weiter. Das Geofence-Fenster aus v0.3 (iOS höchstens 20 Regionen, Android 100) bleibt als **Rückfall**, falls der Akku-Abbruchwert überschritten wird.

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

''')

# --- 5 Phasen
ers('| **0 Entscheid** | Review dieses Plans; nach dem 5.11.: Feldtest der Webseite zeigt, ob Grund 1 im Alltag trägt. Vorher keine Portierung. | – |',
    '| **0 Entscheid** | **Erledigt 03.12.2026:** drei Reviewrunden, Mike entscheidet den Bau (Android zuerst) und E1–E5. | – |\n'
    '| **0a Werkzeuge** | JDK, Android Studio mit SDK und `adb` auf dem PC; USB-Debugging am A34; die unveränderte Seite läuft als App auf dem A34, startet ohne Netz, Simulation läuft. Zeitbox ein halber Tag für die Einrichtung. | 1–2 Tage* |')
ers('| **1 Machbarkeitsspitze** | Capacitor-Gerüst mit dem unveränderten Prototyp; Capgo-Plugin; native Hinweis-Schicht in Rohform; Geofence-Fenster; echte Fahrt mit iPhone **und** Android-Gerät. Noch keine Datenpakete, keine Schnittstellen-Abstraktion. Ergebnis: Messung nach 5a. | 6–9 Tage + Fahrten |',
    '| **1a Machbarkeitsspitze Android, Schritt a** | Capgo-Plugin, Vordergrund-Dienst ab „Fahrt starten“, Positionen in die Web-Ansicht, vorhandene JS-Logik löst aus; Benachrichtigung, Vibration und native Stimme in Rohform. Echte Fahrt mit dem A34. Noch keine Datenpakete. Ergebnis: Messung nach 5a. | 3–5 Tage + Fahrten* |\n'
    '| **1b Schritt b** | Nur wenn 1a die Kriterien verfehlt: Filter und Auslösung nativ (Abschnitt 4), erneute Fahrt. | wird nach 1a geschätzt |\n'
    '| **1c iOS-Vorprüfung** | Parallel zu 1a, ohne Code: Regeln und Plugin-Grenzen für iOS aus der Dokumentation; ein Drehbuch für Berechtigungen, Ereignisse und Begründungstexte, das für beide Systeme gilt (E4). | 1 Tag* |\n'
    '| **1d iOS-Versuch** | Nach bestandenem 1a, bevor nativ gebaut wird: kleiner Ortungs-Versuch auf dem gemieteten Cloud-Mac mit gesperrtem Bildschirm (E4). Die volle iOS-Spitze nach 5a folgt später. | wird nach 1a geschätzt |')
ers('| **Go/No-Go** | Weiter nur, wenn beide Plattformen 5a erfüllen oder ein dokumentierter Kompromiss steht (z. B. nur iOS, oder Plan B). | – |',
    '| **Go/No-Go** | Je Plattform: weiter nur, wenn 5a erfüllt ist oder ein dokumentierter Kompromiss steht (z. B. nur Android, oder Plan B). Ein bestandenes Android sagt nichts über iOS. | – |')
ers('\\* Arbeitstage einer Person.', '\\* Arbeitstage einer Person. Die mit * markierten Zahlen der Phasen 0a, 1a und 1c sind eine Schätzung vom 03.12., von keinem Gutachter geprüft.')

# --- 5a
ers('Je Plattform, auf einer Fahrt von mindestens 90 Minuten mit gesperrtem Bildschirm, Handy in der Tasche:',
    'Je Plattform, auf einer Fahrt von mindestens 90 Minuten mit gesperrtem Bildschirm, Handy in der Tasche. **Eine Fahrt auf einem Gerät ist eine schmale Grundlage** (Runde 3): Das Ergebnis gilt für dieses Gerät und diesen Systemstand; vor dem Go eine zweite Fahrt, in der Beta ein zweites Gerät.')
ers('| Fehlalarme | ≤ 1 je Stunde | 5 passt, 1 wollte 0,5 |',
    '| Fehlalarme | ≤ 1 je Stunde. Als Fehlalarm zählt ein Hinweis zu einem Ort, dessen Korridor nicht durchfahren wurde; ein zweiter Hinweis zum selben Ort auf derselben Fahrt (Stau, Rückweg) zählt eigens als „doppelt“ und soll 0 sein. | 5 passt, 1 wollte 0,5; Zählweise ergänzt nach Runde 3 |')
ers('| Akku | **Abbruch bei > 10 %/h** zusätzlich; **Ziel ≤ 6 %/h** (mit Geofence statt Dauer-GPS erreichbar) | 3 passt, 2 wollten 5–6 %, 1 wollte 15 % |',
    '| Akku | **Abbruch bei > 10 %/h** zusätzlich. 6 %/h bleibt Messgröße ohne Zusage (E1: mit Positionsstrom statt Geofence nicht mehr als erreichbar vorausgesetzt); über 10 %/h erst das Abtast-Intervall strecken, dann das Geofence-Fenster als Rückfall prüfen. | Runde 2: 3 passt, 2 wollten 5–6 %, 1 wollte 15 % |')
ers('Protokoll: Zeit, GPS-Position, ausgelöster Ort, gesprochener Text',
    '''**Zusätzlich zu prüfen (Runde 3), je mit ja/nein im Protokoll:**
- Akku-Verwaltung des Herstellers: Fahrt einmal mit, einmal ohne Freigabe „nicht eingeschränkt“ (Behauptung eines Gutachters, Samsung beende den Dienst nach 15–30 Minuten – unbelegt).
- Störfälle: Standort-Freigabe entzogen · Ortung am Gerät aus · Energiesparmodus · Neustart des Geräts · App von Hand beendet. Erwartet wird jeweils ein sichtbarer Zustand beim nächsten Öffnen, kein stilles Schweigen.
- Ton: Anruf, Navigations-App, Bluetooth-Wechsel, Stummschaltung – Vibration und Benachrichtigung kommen trotzdem an, nichts wird doppelt gesprochen.
- Ladezeit der Daten, wenn das System die Web-Ansicht neu aufbauen musste.
- Wiederanlauf der Ortung, wenn das System den Prozess beendet hat.

Protokoll: Zeit, GPS-Position, ausgelöster Ort, gesprochener Text''')

# --- 6 Android
ers('- Höchstens 100 Geofences je App.',
    '- Höchstens 100 Geofences je App; Meldung im Hintergrund im Mittel nach 2–3 Minuten (nur noch für den Rückfall von Belang).\n'
    '- Ein Standort-Vordergrund-Dienst lässt sich seit Android 12 nicht mehr starten, wenn die App schon im Hintergrund ist: Er beginnt beim Tippen auf „Fahrt starten“, nie später.\n'
    '- Verteilung zunächst als App-Datei direkt auf wenige Geräte (Mike 03.12.). Vor der ersten Weitergabe: Signierschlüssel erzeugen und sichern (liegt bei Mike, nie im Repo), Weg für Updates über eine installierte Fassung festlegen, Spielstand über Updates hinweg prüfen.')

# --- 7 Risiken (neue Zeilen vor der letzten Zeile der Tabelle anhängen)
ers('| Karten mit wörtlichen Quellsätzen | Richtlinie 5.2 | Prüfskript auf lange gleiche Wortfolgen (ohne Modell), vor Phase 5 | Phase 5 | – |',
    '| Karten mit wörtlichen Quellsätzen | Richtlinie 5.2 | Prüfskript auf lange gleiche Wortfolgen (ohne Modell), vor Phase 5 | Phase 5 | – |\n'
    '| **Neu in v0.4:** Web-Ansicht rechnet bei Sperre nicht zuverlässig weiter (Android) | Schritt a trägt nicht | Schritt b; die Fahrt entscheidet | Phase 1a | 5a verfehlt |\n'
    '| Akku-Verwaltung des Herstellers beendet oder drosselt den Dienst | Ortung fällt nach einiger Zeit still aus | Freigabe von Hand, Hinweis in der Einführung, Zustand sichtbar | Phase 1a | – |\n'
    '| Ortungsregeln zweimal vorhanden (JS und nativ) laufen auseinander | App und Webseite verhalten sich verschieden | eine Parameterdatei; automatischer Vergleich mit aufgezeichneten Fahrten | Phase 1b / iOS | – |\n'
    '| Route kommt online vom OSRM-Server | im Funkloch keine Route, keine Korridore entlang der Strecke | Route bei „Fahrt starten“ holen und für die Fahrt behalten; ohne Route Nähe-Regel | Phase 2 | – |\n'
    '| Sprachausgabe verliert den Audio-Fokus | Hinweis geht unter oder kommt doppelt | Vibration + Benachrichtigung tragen allein; Fälle in 5a | Phase 1a, Beta | – |\n'
    '| Beschädigtes oder halb geladenes Paket; Paketwechsel während der Fahrt | App unbrauchbar oder falsche Karten | Regeln in Abschnitt 4 (Prüfsumme, Umschalten erst nach vollständigem Laden, Rückfall) | Phase 4 | – |\n'
    '| Protokolle und Server-Zugriffe widersprechen „Positionen bleiben auf dem Gerät“ | Datenschutz | Fahrtprotokoll nur lokal und nach Auswertung löschen; Paket-Abrufe verraten höchstens die geladene Region – so in der Datenschutzerklärung nennen; Hinweistext für Mitfahrende im Feldtest | Phase 1a, Phase 5 | – |\n'
    '| Android besteht, iOS scheitert später | Schnittstelle und Auslöseweg ändern sich nachträglich | 1c und 1d vor nativer Arbeit; Ereignisse plattformneutral festlegen | Phase 1c/1d | – |')

# --- 8 Hebel
ers('## 8. Was Mike entscheidet und von Hand macht (Hebel)\n',
    '''## 8. Was Mike entscheidet und von Hand macht (Hebel)

**Entscheide Mike 03.12.2026:**
- Die App wird gebaut; für die Webseite keine Regionalpakete mehr. **Zuerst Android, dann iOS**; Windows entfällt. Android-Testgerät: Samsung Galaxy A34. Verteilung zunächst als App-Datei direkt.
- **E1** Positionsstrom statt Geofence in allen drei Betriebsarten; Akku-Abbruch 10 %/h bleibt, 6 %/h wird Messgröße ohne Zusage.
- **E2** Android-Spitze in zwei Schritten (Abschnitt 4): erst die vorhandene JS-Logik mit Vordergrund-Dienst messen, nativ nachbauen nur bei Scheitern.
- **E3** Capgo für die Spitze; Transistorsoft nur als Vergleich im Debug-Build, falls Capgo die Kriterien verfehlt.
- **E4** iOS: jetzt Dokumentations-Prüfung und gemeinsames Berechtigungs-Drehbuch; Versuch auf dem Cloud-Mac nach bestandenem Schritt a.
- **E5** Nachgeladene Pakete als JSON mit den Auflagen aus Abschnitt 4 (ergänzt den Entscheid vom 12.10.).

Die folgenden Punkte stammen aus v0.3 (17.10.); wo sie das iPad und den Cloud-Mac betreffen, gelten sie für die iOS-Phase weiter. Nr. 1 und 2 sind durch den Entscheid vom 03.12. erledigt.
''')

# --- 9
block('## 9. Fragen an den Reviewer', '## 10. Nicht Teil dieses Plans', '''## 9. Fragen an den Reviewer

Drei Runden sind ausgewertet (Runde 2: Abschnitt 12; Runde 3: `quizaway-app-huelle-review-runde3-auswertung-2026-12-03.md`). Eine vierte Runde ist erst nach Phase 1a sinnvoll, mit dem Fahrtprotokoll als Grundlage.

''')
ers('- Ein Beginn der Phasen 1–2 vor dem 5.11.\n', '- Windows; Regionalpakete für die Webseite (Mike 03.12.)\n')

# --- 13 anhängen
t = t.rstrip('\n') + '''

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
'''

io.open(NEU, 'w', encoding='utf-8', newline='').write(t.replace('\n', nl))
print('v0.3:', alt_laenge, 'Zeichen · v0.4:', len(t), 'Zeichen ·', NEU)
