# QuizAway App – Reviewrunde 4 zum Implementierungsplan Phase 1a: Auswertung und Synthese

**Stand:** 2026-12-03 · **7 von 7 Antworten** (Mistral, ChatGPT, Gemini, DeepSeek, Qwen, GLM, Kimi).
**Briefing:** `quizaway-app-implementierungsplan-phase1a-v0.1-2026-12-03.md` · **Ergebnis eingearbeitet in:** `quizaway-app-implementierungsplan-phase1a-v0.2-2026-12-03.md`.
Alle sieben haben den Ende-Marker zitiert; keiner hat etwas selbst erprobt. Kimi und ChatGPT berufen sich zusätzlich auf den Quellcode bzw. das Manifest des Plugins. Die Antworten selbst liegen im Gesprächsverlauf vom 3.12.

## 1. Auszählung

| Frage | Mistral | ChatGPT | Gemini | DeepSeek | Qwen | GLM | Kimi |
|---|---|---|---|---|---|---|---|
| 1 Trägt der Takt am Fix? | weiß nicht | Nein | Nein | Nein | Nein | Nein | Nein |
| 2 `distanceFilter` | 0 | 0 | 0 oder 10–25 | 0 | 10–20 | 100 | 25 |
| 2 `minIntervalMs` | 1000 | 0 | 2000–5000 | 1000 | 1000–2000 | Name fraglich, 1000 | 1000 |
| 2 `stale` | false | false | false | false | false | false | false |
| 3 Braucht der Fall `ACCESS_BACKGROUND_LOCATION`? | Nein | Nein | Nein | Nein | Ja | Ja | Nein |
| 3 Bringt das Plugin die Einträge mit? | weiß nicht | Ja | prüfen | Ja | Nein, von Hand | Ja | Ja |
| 4 Benachrichtigung aus JS bei Sperre sofort? | Ja, mit Vorbehalt | Ja | Ja | Ja | Ja | Nein | Ja, wenn JS läuft |
| 5 Stimme bei Sperre? | weiß nicht | weiß nicht | Nein | weiß nicht | weiß nicht | weiß nicht | weiß nicht |
| 6 Reicht das Protokoll? | Nein | Nein | Nein | Nein | Nein | Nein | Nein |
| 7 Reihenfolge | passt | passt | passt | S5 vor S4 | passt | passt + frühe Sperrprobe | S5 vor S4 |

## 2. Faktencheck

Geprüft am 3.12.2026 an den Originalseiten (Capgo-Beschreibung und -Manifest, Capacitor-Konfiguration, Android-Seite zu Standort-Freigaben, Beschreibungen der beiden anderen Plugins). „Zusammenfassung“ heißt: aus einem gekürzt gelesenen Seitenteil, beim Einrichten am Paket selbst nachzuprüfen.

| Nr. | Behauptung | Von | Ergebnis |
|---|---|---|---|
| G1 | Capgo liefert den JS-Rückruf nur, solange die Web-Ansicht läuft | ChatGPT, Kimi, GLM | **Bestätigt**, wörtlich: „The callback only runs while the WebView does“. Das von GLM genannte Zitat „whether or not the web view is awake“ steht dort nicht. |
| G2 | `locationLog` zeichnet nativ auf | ChatGPT, Kimi | **Bestätigt**: jede Position zusätzlich in eine Datei auf dem Gerät, übersteht Neustarts. |
| G3 | Ohne `networkFallback: true` fragt Capgo auf Android nur GPS ab | Kimi | **Bestätigt (Zusammenfassung)**: Option vorhanden, Standard aus; ein Netz-Fix wird erst genommen, wenn GPS 20 s geschwiegen hat. |
| G4 | `minIntervalMs` steuert die JS-Rückrufe | Mistral, DeepSeek, Qwen, Gemini, Kimi / dagegen ChatGPT | **ChatGPT hat recht (Zusammenfassung)**: Die Option begrenzt native Netz-Meldungen, nicht den Positionsstrom. Ein `intervalMs` (GLM) gibt es nicht. |
| G5 | Standard von `distanceFilter` ist 10 | GLM | **Nicht bestätigt**; laut Zusammenfassung 0. |
| G6 | Das Plugin bringt Berechtigungen und Dienst selbst mit | ChatGPT, DeepSeek, GLM, Kimi / dagegen Qwen | **Bestätigt** am Manifest: grobe und genaue Ortung, `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_LOCATION`, `POST_NOTIFICATIONS`, `WAKE_LOCK`, dazu `RECEIVE_BOOT_COMPLETED` und `INTERNET`; Dienst mit Typ `location`, nicht exportiert. Nicht enthalten: `ACCESS_BACKGROUND_LOCATION`, `VIBRATE`. Qwen liegt falsch. |
| G7 | Der Fall braucht `ACCESS_BACKGROUND_LOCATION` | Qwen, GLM | **Nicht bestätigt.** Android zählt eine App mit laufendem Vordergrund-Dienst als Vordergrund-Ortung; der Zugriff bleibt im Hintergrund erhalten. |
| G8 | `useLegacyBridge` schaltet auf `addJavascriptInterface` zurück | ChatGPT, DeepSeek, Kimi | **Bestätigt** (seit Capacitor 4.5; Capacitor nennt den neuen Weg „sicherer“). GLM verwechselt die Option mit `resolveServiceWorkerRequests`. |
| G9 | Ohne Zeitangabe erscheint eine lokale Benachrichtigung sofort | 6 Gutachter | **Auf der Dokumentationsseite nicht belegt** (Kimi beruft sich auf den Quellcode). Kanal-Felder bestätigt: `importance` 0–5, `visibility` −1/0/1, `vibration`. GLMs Gegenbeleg (Issue 2864) nicht nachgeprüft. Entscheidet S4. |
| G10 | Standard der Sprech-Warteschlange ist „Flush“ und bricht den laufenden Satz ab | Kimi | **Bestätigt.** Satzweises Sprechen braucht „Add“. |
| G11 | Der Spur-Speicher fasst 2.000 Fixe und reicht bei 1 Hz keine 40 Minuten | Kimi | **Falsch – berichtigt am 3.12. abends.** Der Speicher fasst 2.000 Einträge, die Seite schreibt aber nur alle 10 Sekunden einen (`spurNotieren`); das reicht für gut 5,5 Stunden. Ich hatte die Behauptung zuerst als bestätigt eingetragen, ohne die 10-Sekunden-Regel zu lesen; das Briefing hatte die Angabe „bis 2.000 Fixe“ ohne den Abstand genannt. Für die Sperrprobe genügt die Spur trotzdem nicht (zu grob) – dafür gibt es die native Spur. |
| G12 | Das Protokoll nennt den Grund verworfener Fixe nicht; die Genauigkeit je Fix fehlt | Gemini, DeepSeek, Mistral, GLM | **Falsch** – beides steht schon drin (`genau` je Fix; verworfene Fixe mit „ungenau“ oder „sprung“). Richtig ist: Es bleiben nur die letzten 300 verworfenen. |

## 3. Synthese

**Kernfrage (Frage 1): Sechs sagen Nein, und das Plugin sagt es selbst (G1).** Der Takt am Fix macht die Auslösung unabhängig von Zeitgebern, aber nicht davon, dass die Web-Ansicht läuft. Ob sie bei gesperrtem Bildschirm läuft, solange der Dienst mit seiner Wachsperre arbeitet, bleibt eine Messfrage. Folgerung: Die Frage nicht erst auf der 90-Minuten-Fahrt klären, sondern mit einer **Sperrprobe von zehn Minuten** direkt nach der Ortung (GLM) – mit der nativen Aufzeichnung (G2) als Gegenbeleg, damit „Fix kam an, JavaScript lief nicht“ von „kein Fix“ zu unterscheiden ist (ChatGPT, Kimi).

**Einstellungen (Frage 2):** `stale: false` einhellig. `distanceFilter: 0` (drei Stimmen, und die eigene Filterlogik soll alles sehen); höhere Werte unterdrücken Fixe im Stand und nehmen der Funkmast-Regel ihre Zeitbasis. `minIntervalMs` entfällt als Stellgröße (G4). Neu und wichtig: `networkFallback: true` (G3) – sonst fehlen im Zug gerade die Funkmast-Fixe, für die es die eigene Regel gibt.

**Manifest (Frage 3):** Das Plugin bringt alles mit (G6); `ACCESS_BACKGROUND_LOCATION` wird nicht gebraucht (G7). Zu prüfen bleibt im zusammengeführten Manifest: `VIBRATE`.

**Benachrichtigung und Stimme (Fragen 4, 5):** Einig über den Kanal: vorab anlegen, `importance: 4`, `vibration: true`, `visibility: 1`, kleines Symbol; Freigabe für Benachrichtigungen vor der ersten Fahrt einholen. Zur Stimme weiß es keiner; kleinster nativer Zusatz wäre ein Sprechaufruf aus dem laufenden Dienst (fünf Stimmen) – das gehört zu Schritt b. Beide Tests müssen die **tatsächliche** Ausgabe prüfen, nicht den fehlerfreien Aufruf, und zwar bei schon länger gesperrtem Bildschirm (ChatGPT).

**Protokoll (Frage 6): 7 von 7 „reicht nicht“.** Übernommen:
- native Aufzeichnung `locationLog` als unabhängige Spur (ChatGPT, Kimi);
- Spur vollständig statt Ringspeicher, verworfene Fixe vollständig (Kimi; G11, G12);
- laufendes Sichern, damit ein Abbruch die Messdaten nicht vernichtet (Gemini, Mistral);
- Zustand des Dienstes und Lebenszyklus der App (Pause, Fortsetzen, Neuladen) als Ereignisse (Qwen, GLM, ChatGPT, DeepSeek, Gemini);
- je Hinweis: Abstand zum Ort, Zeit seit Eintritt in den Korridor, Genauigkeit (Gemini, Mistral, Kimi);
- Beobachtungsbogen für die Mitfahrerin: Benachrichtigung gesehen, Vibration gespürt, Stimme gehört – je Ort (ChatGPT, GLM, Kimi);
- Gerätezustand zu Beginn: Akku-Freigabe, Energiesparmodus, Lautlos/Nicht stören, Build und Einstellungen (Gemini, GLM, Kimi);
- Akku: Zuordnung zur App über `adb shell dumpsys batterystats` statt einer Vergleichsfahrt (Mistral; ChatGPT und Kimi verlangen eine Referenz).

**Reihenfolge (Frage 7):** Protokoll vor Benachrichtigung und Stimme (DeepSeek, Kimi); Sperrprobe früh (GLM); die Brücken-Einstellung schon in S1 setzen, damit ein Bruch nicht erst in S3 auffällt (Mistral).

**Weitere übernommene Punkte (Frage 9):** feste Plugin-Versionen (ChatGPT) · nach einem Neuladen der Seite während der Fahrt meldet sie sich neu beim Plugin an (Kimi) · S3 prüft Dienst und Dauermeldung ausdrücklich (Kimi) · „Sichtbarkeit“ zusätzlich über die App-Ereignisse der Hülle, nicht nur über `visibilityState` (Kimi) · „Beenden durch das System“ wird mit `adb shell am kill` nachgestellt (Mistral) · Route vor der Abfahrt mit Netz holen; ohne Route gilt die Nähe-Regel (GLM) · Bau-Skript prüft, ob `www/` vollständig ist (Qwen) · Gegenprobe ohne `useLegacyBridge` (Kimi) · Start- und Speicherbedarf der 8,4 MB in S1 messen (Kimi, ChatGPT).

**Nicht übernommen:** G5, G7, G12; ein Dienst vom Typ Medienwiedergabe für die Stimme (DeepSeek) – erst bei Schritt b zu prüfen; Akku-Temperatur und CPU-Last der Web-Ansicht (Qwen) – ohne natives Messwerkzeug nicht zu erheben; Not-Aus ohne Entsperren (Qwen) – die Dauermeldung des Dienstes ist vom Sperrbildschirm erreichbar; Rückbau der Zwischenschicht (Mistral) – sie fällt im Browser auf die heutigen Dienste zurück und bleibt auch für Schritt b die Naht.

## 4. Zur Güte der Gutachten

**Kimi** mit Abstand am ergiebigsten: vier eigene, bestätigte Befunde (G3, G6, G10, Neuanmeldung nach Neuladen); G11 war falsch. **ChatGPT** durchgehend belegt (G1, G2, G4, G6, G8). **Mistral** vorsichtig und brauchbar (Kill-Definition, `batterystats`). **GLM** mit der besten Einzelidee (frühe Sperrprobe), aber drei falschen Angaben (G5, G7, G8, dazu ein nicht auffindbares Zitat). **Gemini** und **DeepSeek** je mit der falschen Protokoll-Kritik (G12). **Qwen** zweimal falsch (G6, G7).

## 5. Was sich für Mike ändert

| Nr. | Punkt | Empfehlung |
|---|---|---|
| R1 | **Sperrprobe als frühe Weiche:** nach der Ortung zehn Minuten gesperrt gehen oder fahren. Kommen dabei keine Fixe in JavaScript an (die native Aufzeichnung aber schon), ist Schritt a ohne Messfahrt entschieden, und es folgt gleich der Plan für Schritt b. | ja |
| R2 | **Akku über `batterystats` am PC** statt einer Vergleichsfahrt ohne QuizAway. | ja |
| R3 | **Beobachtungsbogen** auf der Messfahrt: Die mitfahrende Person notiert je Ort, was ankam. | ja – nur so ist die tatsächliche Ausgabe belegt |

Nach Lage der Dokumentation ist ein Scheitern von Schritt a wahrscheinlicher als ein Bestehen. Die Sperrprobe kostet wenig, und alles bis dahin Gebaute (Hülle, Zwischenschicht, Protokoll) trägt auch Schritt b.
