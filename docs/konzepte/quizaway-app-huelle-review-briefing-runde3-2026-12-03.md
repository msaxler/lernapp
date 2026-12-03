# QuizAway als App – Konzept und Begründung der Web-Hülle (Review-Briefing, Runde 3)

**Datum:** 2026-12-03 · **Grundlage:** Grobplan v0.3 vom 17.10.2026 (zwei Reviewrunden, 6 Gutachter) plus Stand und Entscheide bis heute.
**Briefing, verbindlich. Bitte ganz lesen, bevor du antwortest.**
**Erste Aufgabe:** Zitiere die letzte Zeile dieses Dokuments (den Ende-Marker). Fehlt sie bei dir, wurde der Text beim Einfügen gekürzt; sag das und antworte nicht weiter.

> **An den Gutachter**
>
> Du bist Gutachter, nicht Autor und nicht Projektbeteiligter. Erwartet wird **ausschließlich** deine Antwort auf die acht Fragen in Abschnitt 8, je in der dort genannten Form. Keine Zusammenfassung, keine überarbeitete Fassung, keine Rückfragen – wenn etwas unbekannt ist, schreibe „weiß ich nicht“.
> Aussagen über Plugins, Store-Regeln und Betriebssystem-Verhalten bitte mit Stand (Monat/Jahr) und danach, ob du sie aus Dokumentation oder aus eigener Erprobung kennst. Wir prüfen jede Tatsachenbehauptung nach.
> Länge: höchstens anderthalb Seiten.

---

## 1. Das Spiel in vier Sätzen

Ein Reiseführer als Quiz: Unterwegs stellt die App zu dem Ort, an dem man gerade vorbeikommt, eine Frage mit zwei bis vier Antworten und erzählt danach in höchstens 70 Wörtern, was wirklich ist. Gespielt wird im Auto (Beifahrer liest vor), in der Bahn und zu Fuß. Die App liest auf Wunsch vor. Ein Entwickler, kein Team; Zielgruppe zunächst Familie und Freunde.

## 2. Was es heute gibt

Eine einzelne Webseite ohne Framework, ohne Server, ohne Login:

| Bestandteil | Größe | Inhalt |
|---|---|---|
| `index.html` | 132 KB | Spiel, Oberfläche, Ortungslogik, Sprachausgabe, Simulation |
| `daten.js` | 6,67 MB | 588 Orte, 5.038 Karten; wächst um bis zu 30 Orte je Tag |
| `grund-de.js` | 1,7 MB | Grunddaten zu 10.754 Gemeinden |

Genutzte Browser-Dienste: Geolocation (`watchPosition`), Wake Lock, Sprachausgabe (`speechSynthesis`), Vibration, `localStorage`. Eine Route holt die Seite online von einem OSRM-Server.

**Im Feld erprobt** (Auto 28.10., Bahn 27. und 30.11.; der Fußweg-Modus ist gebaut, aber noch nicht im Feld geprüft): Die Ortungslogik in JavaScript ist über diese Fahrten gewachsen und der wertvollste Teil des Codes:
- Fixe schlechter als 50 m gelten nicht für Richtung und Tempo, bis 1.000 m aber als grobe Position.
- Sprünge über 120 m/s werden verworfen; stimmen drei Fixe in Folge am neuen Ort überein, gilt der neue Ort.
- Im ICE gab es zeitweise keinen Satellitenempfang: Die Position stand 30 bis 90 Sekunden auf einem Funkmast und sprang dann 4 bis 7 km weiter. Dafür gibt es eine eigene Regel über eine lange Zeitbasis.
- Auslösung im Auto und in der Bahn über Korridore von 5 km; zu Fuß über Punkte mit 60 m Radius (bei grobem GPS 120 m).

**Bekannte Grenze:** Die Seite arbeitet nur bei eingeschaltetem Bildschirm.

## 3. Warum eine App (unverändert seit v0.3)

1. **Ortung bei gesperrtem Bildschirm** – der Hauptgrund; eine Fahrt dauert Stunden.
2. **Sprachausgabe bei gesperrtem Bildschirm.**
3. **Installation und Aktualisierung** ohne Link.
4. **Daten ohne Browser-Grenzen** – die Datendatei hat die selbst gesetzte Marke von 5 MB überschritten.

## 4. Warum die Web-Hülle (Capacitor) und nicht ein Neubau

| Weg | Was mit der Seite passiert | Urteil |
|---|---|---|
| A. Installierbare Webseite (PWA) | bleibt | löst Grund 1 nicht; bleibt Rückfall |
| **B. Web-Hülle (Capacitor)** | bleibt; native Bausteine für Ortung, Hinweis, Stimme | **gewählt** (Runde 2: 6 von 6 Gutachtern) |
| C. Flutter / React Native | Oberfläche und Logik neu | kein Gewinn bei der Hintergrund-Ortung, hoher Aufwand |
| D. Je System eigene App | alles neu, zweimal | doppelter Aufwand für eine Person |

Begründung: Die Spiel- und Ortungslogik ist klein, im Feld geprüft und soll nicht noch einmal entstehen. Webseite und App laufen aus einem Stand; ein Fehler wird einmal behoben. Was der Webseite fehlt, sind wenige Schnittstellen zum Betriebssystem. Die Regeln der Betriebssysteme zur Hintergrund-Ortung gelten für C und D genauso.

## 5. Was aus den ersten Runden feststeht (nicht Gegenstand, außer du hast einen harten Grund)

- **Zielbild:** Ortung und Hinweis laufen bei Sperre **nativ, ohne JavaScript**, weil die Web-Ansicht dann eingefroren oder entladen sein kann. Das Quiz bleibt im Web-Teil und erscheint, wenn man das Gerät in die Hand nimmt.
- **Geofence-Fenster:** iOS überwacht höchstens 20 Regionen, Android 100; die native Schicht hält die nächsten Korridore in Fahrtrichtung und schiebt nach.
- **Plugin:** `@capgo/background-geolocation`; Ersatz `@capacitor-community/background-geolocation` oder `@transistorsoft/capacitor-background-geolocation`. Alle sechs Gutachter urteilten nach Dokumentation, keiner nach Test.
- **Daten:** JavaScript-Dateien, kein SQLite auf dem Gerät.
- **Machbarkeitsspitze zuerst**, mit Kriterien je Plattform auf einer Fahrt von mindestens 90 Minuten bei gesperrtem Bildschirm: ≥ 90 % der Korridore lösen einen Hinweis aus (Tunnel ausgenommen) · Hinweis kommt, solange man im Korridor ist · ≤ 1 Fehlalarm je Stunde · Akku: Abbruch über 10 %/h zusätzlich, Ziel ≤ 6 %/h · Hinweis wird gesprochen **oder** Vibration und Benachrichtigung kommen an · nach Beenden durch das System steht der Spielstand beim nächsten Öffnen in 30 s.
- **Ortung nur zwischen „Fahrt starten“ und „Fahrt beenden“**, Positionen bleiben auf dem Gerät.

## 6. Was seit v0.3 neu ist

**Entscheide des Entwicklers (03.12.2026):**
- Die App wird gebaut; für die Webseite gibt es keine Regionalpakete mehr.
- **Zuerst Android, dann iOS** (v0.3 sah beide Plattformen in der Machbarkeitsspitze vor). Android-Testgerät: Samsung Galaxy A34. Windows entfällt.
- Verteilung zunächst als App-Datei direkt auf wenige Geräte; Play Store später.
- Gewünscht: Inhalte (Karten, Orte) sollen ohne neue App-Fassung korrigierbar sein, also vom eigenen Server kommen, mit Stand je Paket.

**Neue Sachlage:**
- Die Ortungslogik aus Abschnitt 2 gab es am 17.10. noch nicht. Im Zielbild von v0.3 entscheidet das System-Geofence über den Hinweis – die Regeln gegen Sprünge und Funkmast-Ortung lägen dann außerhalb des Auslösewegs, oder sie müssten nativ ein zweites Mal entstehen.
- Der Fußweg-Modus arbeitet mit 60 m Radius.
- Am Entwicklungsrechner (Windows) sind Node vorhanden, JDK und Android-SDK noch nicht. Kein Mac; für iOS ist ein gemieteter Cloud-Mac entschieden.

## 7. Vorgesehene Reihenfolge

1. Werkzeuge einrichten; Hülle mit der unveränderten Seite auf dem A34 (startet ohne Netz, Simulation läuft).
2. Machbarkeitsspitze **nur Android**: Ortung und Hinweis bei gesperrtem Bildschirm, echte Fahrt, Kriterien aus Abschnitt 5.
3. Entscheidung weiter/abbrechen. Dann Schnittstelle in der Seite (Ortung, Stimme, Wachhalten mit Rückfall auf den Browser), Berechtigungs-Führung, Daten vom Server.
4. iOS mit eigener Machbarkeitsspitze.

## 8. Fragen

Beantworte jede Frage direkt und in der angegebenen Form.

**Frage 1 – Trägt die Begründung der Hülle noch?**
Form: *Ja/Nein + höchstens drei Sätze.* Bei gesperrtem Bildschirm arbeiten Ortung und Hinweis nativ; mit der Ortungslogik aus Abschnitt 2 wächst der native Anteil. Ist Weg B unter diesen Umständen weiter richtig, oder kippt die Rechnung zugunsten von C oder D?

**Frage 2 – Android zuerst: Reicht dort ein Vordergrund-Dienst mit laufender Web-Ansicht?**
Form: *Ja/Nein/weiß ich nicht + höchstens vier Sätze, mit Stand und Quelle (Dokumentation oder Erprobung).* Kann auf Android (Samsung, aktuelle Version) eine Capacitor-Web-Ansicht bei gesperrtem Bildschirm über Stunden zuverlässig weiterrechnen, wenn ein Vordergrund-Dienst mit Dauermeldung die Positionen liefert – sodass die vorhandene JavaScript-Logik auslöst und die native Hinweis-Schicht für Android entfiele?

**Frage 3 – Wohin gehört die Ortungslogik?**
Form: *Eine der drei Antworten „in JavaScript lassen“, „nativ nachbauen“, „geteilt“ + höchstens vier Sätze; bei „geteilt“: welche Regel wohin.* Gemeint sind die Regeln gegen Sprünge, grobe Fixe und Funkmast-Ortung aus Abschnitt 2.

**Frage 4 – Geofence oder Positionsstrom?**
Form: *Je Betriebsart (Auto, Bahn, zu Fuß) eines von beiden + je ein Satz.* System-Geofences haben praktische Mindestradien und Verzögerungen; die Bahn-Ortung springt um Kilometer; zu Fuß sind es 60 m.

**Frage 5 – Plugin, Stand Dezember 2026**
Form: *Genau ein Paketname als erste Wahl, optional ein Ersatz, je ein Satz; dazu „dokumentiert“ oder „erprobt“.* Gilt die Wahl aus Abschnitt 5 weiter – auch für den Fall, dass Frage 2 mit Ja beantwortet wird?

**Frage 6 – Risiko der Reihenfolge Android vor iOS**
Form: *Höchstens drei Stichpunkte, je ein Satz mit Folge und Gegenmittel.* Was droht, wenn Android besteht und erst danach iOS geprüft wird – und was davon lässt sich billig vorziehen?

**Frage 7 – Inhalte vom eigenen Server**
Form: *„unbedenklich“ oder „bedenklich“ + höchstens drei Sätze.* Karten und Orte als versionierte Dateien vom eigenen Server in den App-Speicher laden (kein Programmcode): Gibt es Store-Regeln, technische Grenzen oder Fallen beim Zusammenspiel von Paketstand und Spielstand, die dagegen sprechen?

**Frage 8 – Was fehlt?**
Form: *Höchstens fünf Stichpunkte, je ein Risiko mit Folge in einem Satz.* Nur was in den Abschnitten 5 bis 7 nicht steht.

## 9. Nicht Gegenstand

Spielregeln, Inhalte und Oberfläche · Einnahmen · Mehrspieler · der Aufwand in Tagen (wird nach der Machbarkeitsspitze neu gesetzt).

--- ENDE DES BRIEFINGS · QuizAway App-Hülle · Runde 3 · 2026-12-03 ---
