# QuizAway als App: Plan für die Hülle um die bestehende Seite (v0.1, 03.12.2026)

**Status: ABGELÖST am 03.12.2026, nicht abnehmen.** Beim Schreiben wurde der Grobplan `quizaway-app-portierung-grobplan-v0.3-2026-10-17.md` übersehen (zwei Reviewrunden, 6 Gutachter, Entscheide Mikes vom 17.10.). Dieser Entwurf fällt in mehreren Punkten dahinter zurück: Hinweis-Schicht nativ ohne JavaScript, Geofence-Fenster, Kriterien der Machbarkeitsspitze (90 Minuten, 90 % der Korridore, Akku 10 %/h), Plugin-Wahl. Es gelten v0.3 und das Review-Briefing `quizaway-app-huelle-review-briefing-runde3-2026-12-03.md`. Brauchbar bleiben von hier nur: die Zeilenangaben der Browser-Dienste in `index.html` (Abschnitt 2), der Befund zu den fehlenden Werkzeugen am PC und die Hebel H1–H5.

**Entscheide Mike 03.12.2026:** keine Regionalpakete für die Webseite mehr · Richtung native App · zuerst Android, dann iOS · Windows entfällt · Bauweise: Hülle um die bestehende Seite (Capacitor).

## 1. Ziel und Grenze

Ziel dieser Stufe: QuizAway läuft auf dem A34 als installierte App und führt eine Fahrt **bei ausgeschaltetem Bildschirm** weiter (Ortung und Vorlesen). Die Seite `apps/quizaway-reise/index.html` bleibt die eine Codebasis für Webseite, Artifact und App.

Nicht Teil dieser Stufe: Play Store, iOS, neue Funktionen in der App, Umbau der Oberfläche.

## 2. Ausgangslage (gemessen 03.12.)

- Seite: `index.html` 132 KB, `daten.js` 6,67 MB (588 Orte), `grund-de.js` 1,7 MB, Ordner `schrift/`.
- Die Seite nutzt vier Browser-Dienste, die in einer App-Hülle anders liegen:

| Dienst | Stelle in `index.html` | In der Hülle |
|---|---|---|
| Ortung `navigator.geolocation.watchPosition` | Zeile 812 | im Vordergrund ja; bei Bildschirm aus nur über ein Ortungs-Modul mit Dauermeldung |
| Vorlesen `speechSynthesis` | Zeilen 500–542 | **zu prüfen** – in der Android-Webansicht fehlt die Sprachausgabe nach meinem Wissen; Ersatz: Sprach-Modul der Hülle |
| Bildschirm wach `navigator.wakeLock` | Zeile 928 | **zu prüfen**; Ersatz: Wachhalte-Modul |
| Route `fetch` an router.project-osrm.org | Zeile 761 | unverändert, braucht Netz wie heute |

- Am PC vorhanden: Node 24, npm 11. **Fehlt:** Java (JDK), Android-SDK, `adb`.
- Kein Service Worker; Fortschritt liegt in `localStorage` (`qa3-…`).

## 3. Bauweise

- Neuer Ordner `apps/quizaway-app/` mit dem Capacitor-Projekt. Ein Skript kopiert die Seite aus `apps/quizaway-reise/` hinein (wie heute `quizaway_pages_deploy.ps1`); von Hand wird dort nichts geändert.
- Die Seite wird **in die App eingepackt** (nicht vom Server geladen): Sie startet damit ohne Netz.
- In `index.html` kommt eine kleine Zwischenschicht mit drei Funktionen – Ortung, Sprechen, Wachhalten. Jede nimmt das Modul der Hülle, wenn es da ist, sonst den Browser-Dienst wie heute. Webseite und Artifact verhalten sich unverändert.
- Build-Nummer wie bisher +1 je Veröffentlichung; die App zeigt dieselbe Nummer.

## 4. Stufen

### Stufe 0 – Werkzeuge (Zeitbox: ein halber Tag)
JDK, Android Studio mit SDK und `adb` auf dem PC (mehrere GB), USB-Debugging am A34 einschalten. Überschreitet die Einrichtung die Zeitbox, Halt und Rückfrage.

### Stufe 1 – Probe-App im Vordergrund
Die Hülle lädt die unveränderte Seite; Installation per USB auf das A34.

Prüfliste am Gerät (ja/nein, je mit Beleg):
1. App startet im Flugmodus.
2. Simulation läuft wie im Browser.
3. Ortung im Vordergrund liefert Fixe (Protokoll der Seite).
4. Vorlesen ist zu hören – wenn nein, Sprach-Modul einbauen.
5. Bildschirm bleibt während der Fahrt an – wenn nein, Wachhalte-Modul einbauen.
6. Fortschritt übersteht Beenden und Neustart.

### Stufe 2 – Fahrt bei ausgeschaltetem Bildschirm (der eigentliche Zweck)
Ortungs-Modul mit Dauermeldung („QuizAway begleitet deine Fahrt“), Berechtigung „Standort immer“, Vorlesen über das Sprach-Modul.

**Hauptrisiko:** Android drosselt eine Webansicht im Hintergrund; ob die Seite bei Bildschirm aus zuverlässig weiterrechnet und spricht, zeigt nur das Gerät. Samsung beendet Hintergrund-Apps zusätzlich streng (Akku-Einstellung der App auf „nicht eingeschränkt“).

**Messsatz (vor der Probe festgelegt):** eine echte Fahrt von mindestens 60 Minuten, Bildschirm aus.
- Bestanden: keine Lücke zwischen Fixen über 60 s außerhalb bekannter Funklöcher · jede fällige Frage wird vorgelesen · App läuft am Ende noch.
- Durchgefallen: Ortung oder Vorlesen setzt bei Bildschirm aus wiederholt aus und lässt sich durch Einstellungen nicht beheben.
- Bei Durchfallen: Halt. Nächster Kandidat ist eine schmale eigene Android-Schicht für Ortung und Sprechen unter derselben Seite, erst danach Flutter.

Der Akkuverbrauch wird notiert, ist aber kein Kriterium dieser Stufe.

### Stufe 3 – Daten vom Server
Erst nach bestandener Stufe 2. `quizaway_prototyp_export.py` schreibt zusätzlich eine Übersicht (alle Orte mit Koordinaten, Paket, Stand, Formatnummer) und je Raum ein Paket. Die App lädt Pakete in ihren eigenen Speicher und holt nur, was einen neueren Stand hat. Inhaltsfehler sind dann ohne neue App-Fassung korrigierbar.

### Stufe 4 – Verteilung
Zunächst die App-Datei direkt auf die Geräte (deins, das deiner Tochter). Play Store später: Konto einmalig 25 USD; für neue private Konten verlangt Google nach meinem Wissen einen geschlossenen Test mit 12 Testern über 14 Tage – vor dem Start bei Google nachlesen. Den Signierschlüssel erzeugst und verwahrst du; er kommt nie ins Repo.

### Stufe 5 – iOS
Eigene Planung. Braucht einen Mac oder einen Build-Dienst und das Apple-Entwicklerkonto (99 USD/Jahr); die Hintergrund-Ortung hat dort eigene Regeln und braucht eine eigene Probe.

## 5. Umfang (grobe Schätzung)

| Teil | Umfang |
|---|---|
| Hülle, Kopier-Skript, Einstellungen | etwa 80 Zeilen |
| Zwischenschicht Ortung/Sprechen/Wachhalten in `index.html` | etwa 150 Zeilen |
| Export in Übersicht + Pakete (Stufe 3) | etwa 120 Zeilen |
| Paket-Lader in der App (Stufe 3) | etwa 200 Zeilen |

Stufen 0–2 zusammen: etwa 230 Zeilen plus die Probefahrt.

## 6. Hebel (Mensch statt Automatik)

| Hebel | Ersparnis | Preis | Empfehlung |
|---|---|---|---|
| H1 Daten vorerst mit einpacken | Stufe 3 (≈ 320 Zeilen) wandert hinter die Probe | neue Orte = neue App-Datei, die du installierst | ja, bis Stufe 2 bestanden ist |
| H2 App-Datei direkt statt Play Store | Testerpflicht, Store-Prüfung | Installation von Hand, „unbekannte Quelle“ erlauben | ja, für die Familie |
| H3 Knopf „Pakete für diese Fahrt laden“ statt Erkennung der Region | Automatik samt Tests | ein Tipp vor der Abfahrt | ja |
| H4 Probe als deine echte Fahrt statt Emulator-Tests | Testaufbau | eine Fahrt mit Protokoll | ja – nur das Gerät zeigt das Verhalten |
| H5 Akku-Einstellung am A34 von Hand | Code, der Einstellungen öffnet | einmal einstellen | ja |

Kein Hebel berührt den Messsatz aus Stufe 2 oder das Protokoll der Fahrt.

## 7. Fragen an dich

1. Android Studio samt SDK auf dem PC installieren – einverstanden?
2. Name und Kennung der App: „QuizAway“ mit `de.salrexo.quizaway`?
3. Hebel H1–H5 wie empfohlen?

## 8. Was sicher klappt

Nach Stufe 1 liegt QuizAway als eigenes Symbol auf deinem A34, startet ohne Browser und ohne Netz und spielt jede Strecke in der Simulation – unabhängig davon, wie die Probe bei ausgeschaltetem Bildschirm ausgeht.
