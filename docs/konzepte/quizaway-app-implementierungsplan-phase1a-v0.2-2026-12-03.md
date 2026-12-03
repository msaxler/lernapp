# QuizAway als App – Implementierungsplan Phase 0a und 1a (Android, Schritt a)

**Version:** 0.2 (nach Reviewrunde 4; löst v0.1 ab) · **Datum:** 2026-12-03
**Grundlage:** Grobplan v0.4 (Entscheide E1–E5). **Auswertung der Runde 4:** `quizaway-app-implementierungsplan-review-runde4-auswertung-2026-12-03.md`.
**Status:** Angenommen (Mike 03.12.2026: R1–R3 und Installation der Werkzeuge). Gebaut ist nichts; nächster Schritt S0.
**Änderungen gegenüber v0.1:** Abschnitt 11.

---

## 1. Worum es geht

QuizAway ist ein Reiseführer als Quiz: Unterwegs stellt die Seite zu dem Ort, an dem man vorbeikommt, eine Frage und liest sie auf Wunsch vor. Heute ist das eine einzelne Webseite ohne Framework (`index.html` 132 KB, Daten 6,67 MB + 1,7 MB als JS-Dateien, kein Server, kein Login). Sie arbeitet nur bei eingeschaltetem Bildschirm. Ein Entwickler, Windows-PC, Testgerät Samsung Galaxy A34.

**Entschieden:** Web-Hülle mit Capacitor · zuerst Android · Auslösung über einen Positionsstrom · Plugin `@capgo/background-geolocation` · **Schritt a:** Ein Vordergrund-Dienst liefert Positionen in die Web-Ansicht, die vorhandene JavaScript-Logik filtert und löst aus; nativ sind nur Benachrichtigung, Vibration und Stimme. Verfehlt Schritt a die Kriterien, werden Filter und Auslösung nativ nachgebaut (Schritt b, eigener Plan).

**Ziel dieses Plans:** die kleinste App, mit der sich messen lässt, ob Schritt a trägt – zuerst in einer Sperrprobe von zehn Minuten, dann auf einer Fahrt von mindestens 90 Minuten. Keine Datenpakete vom Server, kein Store, kein iOS, keine neue Funktion.

**Erwartung, ehrlich:** Sechs von sieben Gutachtern erwarten, dass Schritt a scheitert, und die Plugin-Beschreibung sagt selbst: „The callback only runs while the WebView does“. Ob die Web-Ansicht des A34 bei gesperrtem Bildschirm läuft, solange der Dienst mit seiner Wachsperre arbeitet, hat niemand gemessen. Alles, was bis zur Sperrprobe entsteht, trägt auch Schritt b.

## 2. Was die Seite heute tut (die Nahtstellen)

| Aufgabe | Heute in `index.html` | Bemerkung |
|---|---|---|
| Ortung | `gpsStarten()`: `navigator.geolocation.watchPosition`; der Rückruf filtert (Genauigkeit, Sprünge, Funkmast-Regel), setzt `pos` und schreibt die Spur | nutzt `coords.latitude/longitude/accuracy/speed` und `timestamp` |
| Takt | `setInterval` mit 1 s: schreibt die Position zwischen den Fixen fort, prüft die Fenster der Orte, startet bei Treffer die Frage, speichert den Spielstand | **die Auslösung hängt an diesem Zeitgeber, nicht am Fix** |
| Hinweis | `hinweis()`: `navigator.vibrate` und ein kurzer Ton über `AudioContext` | |
| Stimme | `sprich(text)`: zerlegt in Sätze, `speechSynthesis.speak` je Satz, Sprache de-DE; `still()` bricht ab | |
| Wachhalten | `navigator.wakeLock.request('screen')`, bei jedem Takt erneuert | |
| Spielstand | `localStorage` (`qa3-…`), im Takt gesichert | |
| Fahrtprotokoll | Ereignisse; Spur mit einem Eintrag je 10 Sekunden samt Genauigkeit, höchstens 2.000 Einträge; die letzten 300 verworfenen Fixe mit Grund; Ausgabe über die Zwischenablage | die Spur reicht gut 5,5 Stunden (berichtigt 3.12. abends; zuvor stand hier fälschlich „33 Minuten“) |
| Route | einmal online von einem OSRM-Server | |
| Simulation | spielt eine Strecke ohne GPS durch | bleibt unverändert und dient als Rückfallprobe |

## 3. Aufbau im Repo

```
apps/quizaway-reise/        die Seite – bleibt die einzige Quelle, läuft weiter als Webseite
apps/quizaway-app/
  package.json              Capacitor 9, Plugins mit **festen** Versionen (kein ^)
  capacitor.config.json     appId de.salrexo.quizaway, webDir www, android.useLegacyBridge: true
  www/                      wird erzeugt (nicht im Repo): Kopie der Seite
  android/                  von Capacitor erzeugtes Projekt (im Repo)
scripts/sync/quizaway_app_bauen.ps1   kopiert die Seite nach www/, prüft Vollständigkeit, `npx cap sync`, baut die Debug-Fassung
```

Von Hand wird in `www/` nichts geändert. Das Bau-Skript bricht ab, wenn in `www/` eine der Dateien `index.html`, `daten.js`, `grund-de.js` oder der Ordner `schrift/` fehlt oder die Größe von der Quelle abweicht. Die Build-Nummer steht nur in `index.html`; die App zeigt sie mit dem Zusatz „App“, und jedes Protokoll trägt sie.

**Werkzeuge (Capacitor-Dokumentation, Stand 12/2026):** Capacitor 9, Android Studio ab 2026.1.4 (bringt das JDK mit), Android-SDK ab API 26; Capgo nennt für Capacitor 9 minSdk 26 und compileSdk 37. Am PC vorhanden: Node 24, npm 11. Capgo nennt an einer Stelle Capacitor 8, an anderer 9 – beim Einrichten die Fassung wählen, die zu Capacitor 9 gehört, und festschreiben.

**Plugins:** `@capgo/background-geolocation` (Ortung) · `@capacitor/local-notifications` (Hinweis) · `@capacitor-community/text-to-speech` (Stimme) · `@capacitor/app` (Ereignisse Pause/Fortsetzen) · `@capacitor/device` (Akkustand) · `@capacitor/filesystem` und `@capacitor/share` (Protokoll sichern und an den PC geben).

**Manifest:** Das Capgo-Plugin bringt nach seinem eigenen Manifest alles mit – grobe und genaue Ortung, `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_LOCATION`, `POST_NOTIFICATIONS`, `WAKE_LOCK`, den Dienst mit Typ `location`. `ACCESS_BACKGROUND_LOCATION` wird für „Ortung nur zwischen Fahrt starten und Fahrt beenden“ nicht gebraucht und nicht eingetragen. In S3 wird das zusammengeführte Manifest gelesen; fehlt dort `VIBRATE`, wird es ergänzt.

**Zur Brücken-Einstellung:** `useLegacyBridge` schaltet auf den älteren Weg `addJavascriptInterface` zurück, den Capacitor als weniger sicher bezeichnet. Die App lädt nur ihre eigenen, eingepackten Dateien; fremde Seiten werden nicht in der Web-Ansicht geöffnet. Die Einstellung steht schon in S1, damit ein Bruch früh auffällt.

## 4. Die Zwischenschicht in `index.html`

Ein Objekt `geraet`. Jede Funktion nimmt den Baustein der Hülle, wenn die Seite in der nativen App läuft, sonst den heutigen Browser-Dienst. Die Webseite verhält sich dadurch unverändert; die Schicht bleibt auch für Schritt b die Naht.

| Funktion | In der App | Im Browser (wie heute) |
|---|---|---|
| `geraet.ortungStarten(rueckruf)` / `ortungStoppen()` | Capgo `start(…)` mit den Einstellungen unten; der Ort wird in die Form `{ coords: { latitude, longitude, accuracy, speed }, timestamp }` gebracht, die der vorhandene Rückruf erwartet | `watchPosition` / `clearWatch` |
| `geraet.hinweis(titel, text)` | Vibration wie heute; **zusätzlich**, wenn die App nicht im Vordergrund ist: sofortige lokale Benachrichtigung auf dem Kanal „Ort in Sicht“ | `navigator.vibrate` + Ton |
| `geraet.sprich(saetze)` / `geraet.still()` | Text-to-Speech-Plugin, `lang: 'de-DE'`, Warteschlange **„Add“** (der Standard „Flush“ bräche den laufenden Satz ab); `still()` ruft `stop()` | `speechSynthesis` |
| `geraet.wachHalten()` | nichts | Wake Lock |
| `geraet.akku()` | `Device.getBatteryInfo()` | – |
| `geraet.imVordergrund()` | Ereignisse des App-Plugins (Pause/Fortsetzen), zusätzlich `visibilityState` | `visibilityState` |

**Einstellungen der Ortung:** `distanceFilter: 0` (die eigene Filterlogik soll jeden Fix sehen; ein Abstandsfilter nähme der Funkmast-Regel im Stand die Zeitbasis) · `stale: false` · `networkFallback: true` (sonst fragt das Plugin auf Android nur GPS ab, und im Zug fehlen die Funkmast-Fixe) · `locationLog: true` (native Aufzeichnung jeder Position in eine Datei, unabhängig von der Web-Ansicht) · `requestPermissions: true` · Titel und Text der Dauermeldung („QuizAway begleitet deine Fahrt“). `minIntervalMs` wird nicht gesetzt: Die Option begrenzt native Netz-Meldungen, nicht den Positionsstrom. Die Optionsnamen `networkFallback` und `locationLog` beim Einrichten am Paket nachprüfen.

**Der Takt.** Der Rumpf des 1-Sekunden-Zeitgebers wird zu einer Funktion `takten()`. Sie wird wie heute vom Zeitgeber gerufen **und zusätzlich bei jedem eintreffenden Fix**, höchstens einmal je Sekunde. Das macht die Auslösung unabhängig von angehaltenen Zeitgebern – **nicht** davon, dass die Web-Ansicht überhaupt läuft. Genau das prüft die Sperrprobe.

**Start und Ende.** Der Dienst startet beim Tippen auf „Fahrt starten“ (später lässt Android einen Standort-Dienst nicht mehr zu) und endet mit „Fahrt beenden“. Davor, einmalig: Freigabe für Benachrichtigungen einholen und den Kanal anlegen (`importance: 4`, `vibration: true`, `visibility: 1`, kleines Symbol). Die Dauermeldung ist auch vom Sperrbildschirm aus erreichbar.

**Neuladen während der Fahrt.** Baut das System die Web-Ansicht neu auf, während der Dienst weiterläuft, findet die Seite beim Start eine laufende Fahrt im Spielstand, meldet sich neu beim Plugin an und schreibt das als Ereignis.

**Bei gesperrtem Bildschirm soll geschehen:** Der Takt findet einen fälligen Ort → `ortStarten` läuft wie heute (die Frage steht auf dem Bildschirm, sobald man entsperrt) → `geraet.hinweis` vibriert und zeigt „Ort in Sicht: X“ → bei eingeschaltetem Vorlesen spricht `geraet.sprich` den Ort und die Frage.

Umfang: geschätzt 200 bis 260 Zeilen in `index.html` (Zwischenschicht und Protokoll), 80 Zeilen Bau-Skript, 40 Zeilen Einstellungen.

## 5. Das Protokoll

Zwei unabhängige Aufzeichnungen:

**A. Native Spur** (`locationLog` des Plugins): jede Position, die der Dienst erhält – auch wenn die Web-Ansicht steht.

**B. Protokoll der Seite**, erweitert:
- Spur **vollständig** (kein Ringspeicher während einer Messfahrt), je Fix: Zeit des Fixes, Empfangszeit in JavaScript, Genauigkeit, Vordergrund ja/nein;
- verworfene Fixe vollständig, mit Grund (wie heute: ungenau, Sprung);
- **Taktlücken** über 5 s und **Fixlücken** über 30 s, je mit Beginn, Dauer, Vordergrund ja/nein;
- Ereignisse der App: Pause, Fortsetzen, Neuladen der Seite, Start und Stopp des Dienstes, Fehler des Plugins;
- je Hinweis: Ort, Zeit, Abstand zum Ort, Zeit seit Eintritt in den Korridor, Genauigkeit des auslösenden Fixes, Vordergrund ja/nein, Rückgabe von Benachrichtigung und Sprechaufruf (Beginn und Ende der Sprachausgabe, soweit das Plugin sie meldet);
- zu Beginn: Build, Einstellungen der Ortung, Akku-Freigabe, Energiesparmodus, Lautlos/Nicht stören, Benachrichtigungen erlaubt – was die App nicht lesen kann, fragt sie beim Start der Messfahrt ab;
- Akkustand bei „Fahrt starten“, alle 10 Minuten, bei „Fahrt beenden“.

Das Protokoll wird **jede Minute in eine Datei geschrieben** (Filesystem-Plugin), damit ein Abbruch die Messdaten nicht vernichtet.

**Auswertung am PC** (Skript, entsteht in S5): legt A und B übereinander. Aus A und den Ortsdaten berechnet es unabhängig von der Seite, welche Korridore wann betreten und verlassen wurden – das ist die Bezugsgröße für „90 % erkannt“ und „Hinweis im Korridor“. Positionen in A ohne Gegenstück in B heißen: Der Fix kam an, JavaScript lief nicht.

**Beobachtungsbogen (R3):** Die mitfahrende Person notiert je Ort Uhrzeit und was ankam – Benachrichtigung gesehen, Vibration gespürt, Stimme gehört. Nur das belegt die tatsächliche Ausgabe.

**Akku (R2):** Vor der Fahrt `adb shell dumpsys batterystats --reset`, danach `adb shell dumpsys batterystats` – der Anteil der App in mAh, umgerechnet auf %/h. Der Akkustand im Protokoll dient als Gegenprobe.

Beide Aufzeichnungen bleiben auf dem Gerät, kommen über „Teilen“ an den PC und werden nach der Auswertung gelöscht.

## 6. Reihenfolge und Abnahme je Schritt

| Nr. | Schritt | Abgenommen, wenn |
|---|---|---|
| S0 | Werkzeuge: Android Studio, SDK, `adb`; USB-Debugging am A34. Zeitbox ein halber Tag. | `adb devices` zeigt das A34 |
| S1 | Hülle mit der **unveränderten** Seite, `useLegacyBridge` gesetzt | App startet im Flugmodus; Simulation läuft durch; Spielstand übersteht Beenden und Neustart; Kaltstart, Warmstart und Speicherbedarf mit 8,4 MB Daten gemessen |
| S2 | Zwischenschicht mit Browser-Rückfall, noch ohne Plugins | Webseite im Browser: Die Simulation einer festgelegten Strecke ergibt vor und nach der Änderung dieselbe Folge von Ereignissen (Art und Ort; Zeitstempel ausgenommen), per Skript verglichen |
| S3 | Ortung über Capgo, Takt auch am Fix | Bildschirm an, im Auto: Fixe kommen an, Orte lösen aus wie im Browser. Dauermeldung sichtbar; `adb shell dumpsys activity services` zeigt den Dienst; zusammengeführtes Manifest gelesen |
| S4 | Protokoll-Erweiterung, native Spur, Auswerte-Skript | Protokoll und native Spur einer kurzen Strecke lassen sich übereinanderlegen |
| **S5** | **Sperrprobe:** zehn Minuten unterwegs mit gesperrtem Bildschirm, Gerät in der Tasche; einmal mit, einmal ohne Akku-Freigabe | **Weiche (R1):** Kommen bei Sperre Fixe in JavaScript an und läuft der Takt → weiter mit S6. Kommen sie nur in der nativen Spur an → Schritt a ist entschieden, es folgt der Plan für Schritt b |
| S6 | Benachrichtigung, Vibration, native Stimme | Bildschirm seit mindestens fünf Minuten gesperrt, dann ein Ort: Benachrichtigung und Vibration kommen an, die Frage ist zu **hören**; geprüft auch bei Lautlos und mit Bluetooth |
| S7 | **Messfahrt** ≥ 90 Minuten, Bildschirm gesperrt, Gerät in der Tasche; danach zweite Fahrt auf anderer Strecke oder mit anderem Verkehrsmittel | Auswertung gegen Abschnitt 7 |

Jeder Schritt bekommt eine eigene Build-Nummer. Zwischen S2 und S7 bleibt die Webseite jederzeit veröffentlichbar. In S7 einmal zusätzlich: derselbe Aufbau ohne `useLegacyBridge` über zehn Minuten Sperre, als Gegenprobe zur Angabe des Plugins.

## 7. Kriterien der Messfahrt (aus Grobplan v0.4)

≥ 90 % der durchfahrenen Korridore lösen einen Hinweis aus (Tunnel ausgenommen; Bezugsgröße ist die native Spur) · der Hinweis kommt, solange man im Korridor ist · ≤ 1 Fehlalarm je Stunde, kein doppelter Hinweis zum selben Ort · Akku: Abbruch über 10 %/h zusätzlich, 6 %/h ist Messgröße ohne Zusage · der Hinweis wird gesprochen **oder** Vibration und Benachrichtigung kommen an (laut Beobachtungsbogen) · nach Beenden durch das System steht der Spielstand beim nächsten Öffnen in 30 s.

**„Beenden durch das System“** wird nachgestellt: App in den Hintergrund, `adb shell am kill de.salrexo.quizaway`, dann öffnen und die Zeit bis zum Spielstand messen. Notiert wird auch, ob der Dienst danach von selbst wieder läuft; verlangt ist das nicht.

Dazu mit ja/nein, je mit erwartetem Verhalten „sichtbarer Zustand beim nächsten Öffnen, kein stilles Schweigen“: Standort-Freigabe entzogen · Benachrichtigungen verweigert · Ortung aus · Energiesparmodus · Neustart des Geräts · von Hand beendet · Anruf, Navigations-App, Bluetooth-Wechsel, Lautlos/Nicht stören.

**Schritt a gilt als gescheitert**, wenn (1) die Sperrprobe zeigt, dass Fixe bei Sperre nicht in JavaScript ankommen, oder (2) die Messfahrt die Kriterien verfehlt und das Protokoll Taktlücken oder fehlende JavaScript-Zustellung als Ursache zeigt, die sich durch Einstellungen am Gerät nicht beheben lassen. Fehlen die Fixe schon in der nativen Spur, liegt es nicht an Schritt a, sondern an Ortung oder Dienst – dann zuerst dort suchen.

## 8. Bekannte Unsicherheiten

1. Ob die Web-Ansicht bei gesperrtem Bildschirm weiterrechnet – die Sperrprobe misst es.
2. Ob eine aus JavaScript abgesetzte Benachrichtigung bei Sperre sofort erscheint: sechs Gutachter ja, einer nein; die Dokumentationsseite schweigt. S6 prüft es.
3. Ob das Sprach-Plugin auf Android bei Sperre hörbar spricht: sechs von sieben wissen es nicht. S6 prüft es mit den Ohren.
4. Optionsnamen `networkFallback` und `locationLog` sowie die zu Capacitor 9 passende Plugin-Fassung: aus einer gekürzt gelesenen Seite, beim Einrichten am Paket prüfen.
5. Ob `document.visibilityState` bei gesperrtem Bildschirm wechselt: unbekannt, deshalb zusätzlich die App-Ereignisse.
6. Start- und Speicherbedarf der 8,4 MB Daten auf dem A34: S1 misst es.
7. Die Route wird online geholt. Vor der Abfahrt mit Netz starten; ohne Route arbeitet die Seite mit der Nähe-Regel.

## 9. Hebel (Mensch statt Automatik)

| Hebel | Ersparnis | Preis | Empfehlung |
|---|---|---|---|
| Akku-Freigabe am A34 von Hand einstellen | Code, der die Einstellungen öffnet | einmal einstellen | ja |
| Gerätezustand beim Start der Messfahrt abfragen statt auslesen | native Abfragen | vier Antippfelder | ja |
| Beobachtungsbogen statt technischer Zustell-Nachweise | natives Mithören von Benachrichtigung und Ton | eine Mitfahrerin mit Stift | ja |
| Akku über `batterystats` statt Vergleichsfahrt | eine Fahrt | zwei Befehle am PC | ja |
| Sperrprobe vor der Messfahrt | im schlechten Fall S6 und S7 | zehn Minuten | ja |
| Daten vorerst mit einpacken | der ganze Paket-Lader | neue Orte = neue App-Datei | ja, bis Schritt a entschieden ist |
| Debug-Fassung per USB, noch kein Signierschlüssel | Schlüsselverwaltung | nur am PC installierbar | ja, bis zur ersten Weitergabe |

Kein Hebel berührt die Kriterien aus Abschnitt 7 oder die beiden Aufzeichnungen.

## 10. Entschieden von Mike (03.12.2026: „Ja, beides“)

R1–R3 sind angenommen, die Installation der Werkzeuge ist freigegeben.

| Nr. | Punkt | Empfehlung |
|---|---|---|
| R1 | Sperrprobe (S5) als frühe Weiche: Fällt sie durch, entfallen S6 und S7 für Schritt a, und es folgt der Plan für Schritt b. | ja |
| R2 | Akku über `batterystats` am PC statt einer Vergleichsfahrt. | ja |
| R3 | Beobachtungsbogen auf der Messfahrt. | ja |
| – | Android Studio samt SDK auf dem PC installieren (mehrere GB); USB-Debugging am A34 einschalten. | Voraussetzung für S0 |

## 11. Änderungen v0.1 → v0.2

- **Reihenfolge:** Protokoll vor Benachrichtigung und Stimme; neu die **Sperrprobe** als Weiche; `useLegacyBridge` schon in S1; S3 prüft Dienst, Dauermeldung und Manifest.
- **Ortung:** `networkFallback: true` und `locationLog: true` neu; `minIntervalMs` gestrichen; `distanceFilter: 0` begründet.
- **Manifest:** geklärt – das Plugin bringt alles mit, `ACCESS_BACKGROUND_LOCATION` wird nicht gebraucht.
- **Stimme:** Warteschlange „Add“. **Benachrichtigung:** Kanal vorab mit festen Werten, Freigabe vor der ersten Fahrt.
- **Protokoll:** zweite, native Aufzeichnung; Spur und verworfene Fixe vollständig; laufendes Sichern in eine Datei; App-Ereignisse; Angaben je Hinweis; Gerätezustand; Auswerte-Skript mit unabhängig berechneten Korridoren; Beobachtungsbogen; Akku über `batterystats`.
- **Kriterien:** „Beenden durch das System“ festgelegt; Abbruchkriterium um die Sperrprobe und um die Unterscheidung „Fix fehlt nativ“ ergänzt; verweigerte Benachrichtigungen und Lautlos in der Störfall-Liste.
- **Neu:** Neuanmeldung nach Neuladen der Seite; Vollständigkeitsprüfung im Bau-Skript; feste Plugin-Versionen; Gegenprobe ohne `useLegacyBridge`; Messung von Start und Speicher in S1; S2-Vergleich genau bestimmt.
- **Umfang** von 150–200 auf 200–260 Zeilen in `index.html` geschätzt (Protokoll).
- **Entfallen:** der Gutachter-Vorspann und die neun Fragen (beantwortet, siehe Auswertung).
- **Unverändert aus v0.1:** Ziel und Grenze, Nahtstellen, Aufbau im Repo, die Zwischenschicht im Grundsatz, die Kriterien im Kern, die Hebel.

## 12. Was sicher gelingt

Nach S1 liegt QuizAway als eigenes Symbol auf dem A34, startet ohne Browser und ohne Netz und spielt jede Strecke in der Simulation. Nach S4 gibt es zum ersten Mal eine lückenlose, vom Bildschirm unabhängige Aufzeichnung jeder Fahrt – die nützt der Ortungslogik auch dann, wenn die Sperrprobe gegen Schritt a ausgeht.
