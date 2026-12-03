# QuizAway als App – Implementierungsplan Phase 0a und 1a (Android, Schritt a)

**Version:** 0.1 (Entwurf für externen Review, Runde 4) · **Datum:** 2026-12-03 · **Abgelöst durch v0.2** (`quizaway-app-implementierungsplan-phase1a-v0.2-2026-12-03.md`); diese Fassung bleibt als das verschickte Briefing stehen.
**Grundlage:** Grobplan v0.4 vom 03.12.2026 (drei Reviewrunden, Entscheide E1–E5). Gebaut ist noch nichts.
**Briefing, verbindlich. Bitte ganz lesen, bevor du antwortest.**
**Erste Aufgabe:** Zitiere die letzte Zeile dieses Dokuments (den Ende-Marker). Fehlt sie bei dir, wurde der Text beim Einfügen gekürzt; sag das und antworte nicht weiter.

> **An den Gutachter**
>
> Du bist Gutachter, nicht Autor und nicht Projektbeteiligter. Erwartet wird **ausschließlich** deine Antwort auf die neun Fragen in Abschnitt 10, je in der dort genannten Form. Keine Zusammenfassung, keine überarbeitete Fassung, keine Rückfragen – wenn etwas unbekannt ist, schreibe „weiß ich nicht“.
> Zu jeder Tatsachenaussage über Android, Capacitor oder ein Plugin: Stand (Monat/Jahr) und ob du sie aus **Dokumentation** oder aus **eigener Erprobung** kennst. Wir prüfen jede Behauptung an der Quelle nach; nenne sie, wenn du kannst.
> Länge: höchstens zwei Seiten.

---

## 1. Worum es geht

QuizAway ist ein Reiseführer als Quiz: Unterwegs stellt die Seite zu dem Ort, an dem man vorbeikommt, eine Frage und liest sie auf Wunsch vor. Heute ist das eine einzelne Webseite ohne Framework (`index.html` 132 KB, Daten 6,67 MB + 1,7 MB als JS-Dateien, kein Server, kein Login). Sie arbeitet nur bei eingeschaltetem Bildschirm. Ein Entwickler, Windows-PC, Testgerät Samsung Galaxy A34.

**Entschieden (nicht Gegenstand):** Web-Hülle mit Capacitor · zuerst Android · Auslösung über einen Positionsstrom, nicht über System-Geofences · Plugin `@capgo/background-geolocation` · **Schritt a:** Ein Vordergrund-Dienst liefert Positionen in die Web-Ansicht, die vorhandene JavaScript-Logik filtert und löst aus; nativ sind nur Benachrichtigung, Vibration und Stimme. Erst wenn Schritt a auf einer echten Fahrt die Kriterien verfehlt, werden Filter und Auslösung nativ nachgebaut (Schritt b, eigener Plan).

**Ziel dieses Plans:** die kleinste App, mit der sich auf einer Fahrt von mindestens 90 Minuten bei gesperrtem Bildschirm messen lässt, ob Schritt a trägt. Keine Datenpakete vom Server, kein Store, kein iOS, keine neue Funktion.

## 2. Was die Seite heute tut (die Nahtstellen)

| Aufgabe | Heute in `index.html` | Bemerkung |
|---|---|---|
| Ortung | `gpsStarten()`: `navigator.geolocation.watchPosition`; der Rückruf filtert (Genauigkeit, Sprünge, Funkmast-Regel), setzt `pos` und schreibt die Spur | nutzt `coords.latitude/longitude/accuracy/speed` und `timestamp` |
| Takt | `setInterval` mit 1 s: schreibt die Position zwischen den Fixen fort, prüft die Fenster der Orte, startet bei Treffer die Frage, speichert den Spielstand | **die Auslösung hängt an diesem Zeitgeber, nicht am Fix** |
| Hinweis | `hinweis()`: `navigator.vibrate` und ein kurzer Ton über `AudioContext` | |
| Stimme | `sprich(text)`: zerlegt in Sätze, `speechSynthesis.speak` je Satz, Sprache de-DE; `still()` bricht ab | |
| Wachhalten | `navigator.wakeLock.request('screen')`, bei jedem Takt erneuert | |
| Spielstand | `localStorage` (`qa3-…`), im Takt gesichert | |
| Fahrtprotokoll | Ereignisse, Spur (bis 2.000 Fixe), verworfene Fixe mit Grund; Ausgabe über die Zwischenablage | |
| Route | einmal online von einem OSRM-Server | |
| Simulation | spielt eine Strecke ohne GPS durch | bleibt unverändert und dient als Rückfallprobe |

## 3. Aufbau im Repo

```
apps/quizaway-reise/        die Seite – bleibt die einzige Quelle, läuft weiter als Webseite
apps/quizaway-app/
  package.json              Capacitor 9, Plugins mit festen Versionen
  capacitor.config.json     appId de.salrexo.quizaway, webDir www, android.useLegacyBridge: true
  www/                      wird erzeugt (nicht im Repo): Kopie der Seite
  android/                  von Capacitor erzeugtes Projekt (im Repo)
scripts/sync/quizaway_app_bauen.ps1   kopiert die Seite nach www/, `npx cap sync`, baut die Debug-Fassung
```

Von Hand wird in `www/` nichts geändert. Die App zeigt dieselbe Build-Nummer wie die Webseite, mit dem Zusatz „App“.

**Werkzeuge (laut Capacitor-Dokumentation, Stand 12/2026):** Capacitor 9, Android Studio ab 2026.1.4 (bringt das JDK mit), Android-SDK ab API 26; das Capgo-Plugin nennt für Capacitor 9 minSdk 26 und compileSdk 37. Am PC vorhanden: Node 24, npm 11. Die Capgo-Beschreibung nennt an einer Stelle Capacitor 8, an anderer 9 – wird beim Einrichten geklärt.

**Plugins:** `@capgo/background-geolocation` (Ortung) · `@capacitor/local-notifications` (Hinweis) · `@capacitor-community/text-to-speech` (Stimme) · `@capacitor/device` (Akkustand fürs Protokoll) · `@capacitor/filesystem` oder `@capacitor/share` (Protokoll aus der App holen).

## 4. Die Zwischenschicht in `index.html`

Ein Objekt `geraet` mit fünf Funktionen. Jede nimmt den Baustein der Hülle, wenn `window.Capacitor` vorhanden und die Plattform nativ ist, sonst den heutigen Browser-Dienst. Die Webseite verhält sich dadurch unverändert.

| Funktion | In der App | Im Browser (wie heute) |
|---|---|---|
| `geraet.ortungStarten(rueckruf)` / `ortungStoppen()` | Capgo `start({ backgroundTitle, backgroundMessage, requestPermissions: true, stale: false, distanceFilter: 0 }, rueckruf)`; der Ort wird in die Form `{ coords: { latitude, longitude, accuracy, speed }, timestamp }` gebracht, die der vorhandene Rückruf erwartet | `watchPosition` / `clearWatch` |
| `geraet.hinweis(titel, text)` | Vibration wie heute; **zusätzlich**, wenn die Seite nicht sichtbar ist: sofortige lokale Benachrichtigung auf einem Kanal mit Vibration | `navigator.vibrate` + Ton |
| `geraet.sprich(saetze)` / `geraet.still()` | Text-to-Speech-Plugin, Satz für Satz, `lang: 'de-DE'` | `speechSynthesis` |
| `geraet.wachHalten()` | nichts (die Fahrt soll gerade bei gesperrtem Bildschirm laufen) | Wake Lock |
| `geraet.akku()` | `Device.getBatteryInfo()` | – |

**Der Takt.** Der Rumpf des 1-Sekunden-Zeitgebers wird zu einer Funktion `takten()`. Sie wird wie heute vom Zeitgeber gerufen **und zusätzlich bei jedem eintreffenden Fix**, höchstens einmal je Sekunde. Stehen die Zeitgeber der Web-Ansicht bei gesperrtem Bildschirm, gibt der Positionsstrom den Takt. Die Fortschreibung zwischen den Fixen rechnet schon heute mit der Uhrzeit, nicht mit der Zahl der Takte.

**Der Dienst startet beim Tippen auf „Fahrt starten“** (Android lässt einen Standort-Vordergrund-Dienst nicht mehr zu, wenn die App schon im Hintergrund ist) und endet mit „Fahrt beenden“.

**Was bei gesperrtem Bildschirm geschehen soll:** Der Takt findet einen fälligen Ort → `ortStarten` läuft wie heute (die Frage steht dann auf dem Bildschirm, sobald man entsperrt) → `geraet.hinweis` vibriert und zeigt die Benachrichtigung „Ort in Sicht: X“ → bei eingeschaltetem Vorlesen spricht `geraet.sprich` den Ort und die Frage.

Umfang: geschätzt 150 bis 200 Zeilen in `index.html`, 60 Zeilen Bau-Skript, 40 Zeilen Einstellungen.

## 5. Was das Protokoll zusätzlich aufnimmt

Die Fahrt soll Frage 2 der dritten Runde am Gerät entscheiden. Dafür schreibt die App mit:

- je Fix: Zeit des Fixes, Empfangszeit in JavaScript, Sichtbarkeit der Seite (`document.visibilityState`);
- **Taktlücken:** jede Pause zwischen zwei Takten über 5 s mit Beginn, Dauer und Sichtbarkeit;
- **Fixlücken:** jede Pause zwischen zwei Fixen über 30 s;
- je Hinweis: Ort, Zeit, Sichtbarkeit, ob die Benachrichtigung und die Sprachausgabe ohne Fehler abgesetzt wurden;
- Akkustand bei „Fahrt starten“, alle 10 Minuten und bei „Fahrt beenden“;
- Neustarts: Lädt die Seite während einer laufenden Fahrt neu, ist das ein eigenes Ereignis mit Zeit.

Das Protokoll bleibt auf dem Gerät, kommt über „Teilen“ oder als Datei an den PC und wird nach der Auswertung gelöscht.

## 6. Reihenfolge und Abnahme je Schritt

| Nr. | Schritt | Abgenommen, wenn |
|---|---|---|
| S0 | Werkzeuge: Android Studio, SDK, `adb`; USB-Debugging am A34. Zeitbox ein halber Tag. | `adb devices` zeigt das A34 |
| S1 | Hülle mit der **unveränderten** Seite | App startet im Flugmodus; Simulation läuft durch; Spielstand übersteht Beenden und Neustart; Zeit bis zur Startseite gemessen |
| S2 | Zwischenschicht mit Browser-Rückfall, noch ohne Plugins | Webseite im Browser: Simulation derselben Strecke ergibt vor und nach der Änderung dasselbe Ereignisprotokoll |
| S3 | Ortung über Capgo, Takt auch am Fix | zu Fuß oder im Auto, Bildschirm an: Fixe kommen an, Orte lösen aus wie im Browser |
| S4 | Benachrichtigung, Vibration, native Stimme | Bildschirm gesperrt, kurze Strecke: Benachrichtigung und Vibration kommen, die Frage wird gesprochen |
| S5 | Protokoll-Erweiterung aus Abschnitt 5 | Protokoll einer kurzen Fahrt enthält alle Felder |
| S6 | **Messfahrt** ≥ 90 Minuten, Bildschirm gesperrt, Gerät in der Tasche; danach zweite Fahrt | Auswertung gegen die Kriterien in Abschnitt 7 |

Jeder Schritt bekommt eine eigene Build-Nummer. Zwischen S2 und S6 bleibt die Webseite jederzeit veröffentlichbar.

## 7. Kriterien der Messfahrt (aus Grobplan v0.4, unverändert)

≥ 90 % der durchfahrenen Korridore lösen einen Hinweis aus (Tunnel ausgenommen) · der Hinweis kommt, solange man im Korridor ist · ≤ 1 Fehlalarm je Stunde, kein doppelter Hinweis zum selben Ort · Akku: Abbruch über 10 %/h zusätzlich, 6 %/h ist Messgröße ohne Zusage · der Hinweis wird gesprochen **oder** Vibration und Benachrichtigung kommen an · nach Beenden durch das System steht der Spielstand beim nächsten Öffnen in 30 s.

Dazu mit ja/nein: einmal mit, einmal ohne Akku-Freigabe „nicht eingeschränkt“ · Standort-Freigabe entzogen · Ortung aus · Energiesparmodus · Neustart · von Hand beendet · Anruf, Navigations-App, Bluetooth-Wechsel, Stummschaltung.

**Schritt a gilt als gescheitert**, wenn die Kriterien verfehlt werden **und** das Protokoll Taktlücken oder Fixlücken als Ursache zeigt, die sich durch Einstellungen am Gerät nicht beheben lassen. Dann folgt Schritt b.

## 8. Bekannte Unsicherheiten

1. Ob die Web-Ansicht bei gesperrtem Bildschirm über Stunden weiterrechnet: unbelegt in beide Richtungen; sechs von sieben Gutachtern der dritten Runde erwarten nein. Genau das misst die Fahrt.
2. Ob eine aus JavaScript abgesetzte lokale Benachrichtigung bei gesperrtem Bildschirm sofort erscheint und vibriert: die Dokumentation des Plugins sagt dazu nichts.
3. Ob das Sprach-Plugin auf Android bei gesperrtem Bildschirm spricht: die Beschreibung nennt den Hintergrund nur für iOS.
4. Welche Einträge das Capgo-Plugin im Android-Manifest verlangt (Berechtigungen, Typ des Vordergrund-Dienstes): auf der Projektseite nicht gefunden.
5. Die Einstellung `android.useLegacyBridge: true` wird vom Plugin verlangt, damit Positionsmeldungen im Hintergrund nicht nach fünf Minuten ausbleiben; Nebenwirkungen unbekannt.
6. Ladezeit und Speicher für 8,4 MB JS-Daten in der Web-Ansicht des A34: ungemessen.

## 9. Hebel (Mensch statt Automatik)

| Hebel | Ersparnis | Preis | Empfehlung |
|---|---|---|---|
| Akku-Freigabe am A34 von Hand einstellen | Code, der die Einstellungen öffnet | einmal einstellen | ja |
| Protokoll über „Teilen“ an den PC statt eigener Übertragung | Übertragungsweg | ein Tipp nach der Fahrt | ja |
| Messfahrt als echte Fahrt statt Emulator mit eingespielter Strecke | Testaufbau | zwei Fahrten | ja – das Verhalten bei Sperre zeigt nur das Gerät |
| Daten vorerst mit einpacken | der ganze Paket-Lader | neue Orte = neue App-Datei | ja, bis Schritt a entschieden ist |
| Debug-Fassung per USB aufspielen, noch kein Signierschlüssel | Schlüsselverwaltung | nur am PC installierbar | ja, bis zur ersten Weitergabe |

Kein Hebel berührt die Kriterien aus Abschnitt 7 oder das Protokoll.

## 10. Fragen

Beantworte jede Frage direkt und in der angegebenen Form.

**Frage 1 – Trägt der Takt am Fix?**
Form: *Ja/Nein/weiß ich nicht + höchstens vier Sätze.* Reicht es, die Auslösung zusätzlich bei jedem eintreffenden Fix zu rufen (Abschnitt 4), damit sie von angehaltenen Zeitgebern der Web-Ansicht unabhängig wird – oder werden auch die Rückrufe des Plugins in die Web-Ansicht bei gesperrtem Bildschirm zurückgehalten?

**Frage 2 – Capgo-Einstellungen für einen dichten Positionsstrom**
Form: *Die empfohlenen Werte für `distanceFilter`, `minIntervalMs` und `stale` + je ein Satz; dazu „dokumentiert“ oder „erprobt“.* Gesucht: Auto bis 130 km/h, Bahn bis 300 km/h, Korridore von 5 km, Akku höchstens 10 %/h zusätzlich.

**Frage 3 – Manifest und Dienst**
Form: *Liste der nötigen Berechtigungen und Dienst-Einträge für Android 14 bis 16, je eine Zeile; dazu, ob das Plugin sie selbst mitbringt.* Gemeint ist der Fall „Ortung nur zwischen Fahrt starten und Fahrt beenden, App darf dabei gesperrt sein“. Braucht dieser Fall `ACCESS_BACKGROUND_LOCATION`?

**Frage 4 – Benachrichtigung aus JavaScript bei Sperre**
Form: *Ja/Nein/weiß ich nicht + höchstens drei Sätze.* Erscheint eine mit `LocalNotifications.schedule` ohne Zeitangabe abgesetzte Benachrichtigung auf Android sofort, auch bei gesperrtem Bildschirm, mit Vibration des Kanals? Welche Kanal-Einstellung ist nötig?

**Frage 5 – Sprachausgabe bei Sperre**
Form: *Ja/Nein/weiß ich nicht + höchstens drei Sätze; bei Nein: der kleinste native Zusatz.* Spricht `@capacitor-community/text-to-speech` auf Android bei gesperrtem Bildschirm, solange der Vordergrund-Dienst läuft?

**Frage 6 – Reicht das Protokoll, um Schritt a zu entscheiden?**
Form: *Ja/Nein + höchstens fünf Stichpunkte zu fehlenden Messgrößen.* Gemeint sind Abschnitt 5 und das Abbruchkriterium in Abschnitt 7.

**Frage 7 – Reihenfolge**
Form: *„passt“ oder die geänderte Reihenfolge der Schritte S0–S6 + ein Satz.*

**Frage 8 – `useLegacyBridge` und große JS-Dateien**
Form: *Je ein bis zwei Sätze, mit „dokumentiert“ oder „erprobt“.* Welche Nebenwirkungen hat `android.useLegacyBridge: true`? Ist das Laden von 8,4 MB JS-Daten per `<script>` in der Capacitor-Web-Ansicht auf einem Mittelklasse-Gerät ein Problem?

**Frage 9 – Was fehlt?**
Form: *Höchstens fünf Stichpunkte, je ein Fehler oder eine Lücke dieses Plans mit Folge in einem Satz.* Nur was in den Abschnitten 3 bis 9 nicht steht.

## 11. Nicht Gegenstand

Die Wahl der Hülle, des Plugins und des Positionsstroms (entschieden) · Schritt b · iOS · Datenpakete vom Server · Store · Spielregeln, Inhalte, Oberfläche.

--- ENDE DES BRIEFINGS · QuizAway Implementierungsplan Phase 1a · Runde 4 · 2026-12-03 ---
