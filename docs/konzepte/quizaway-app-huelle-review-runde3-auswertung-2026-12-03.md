# QuizAway App-Hülle – Reviewrunde 3: Auswertung und Synthese

**Stand:** 2026-12-03 · **7 von 7 Antworten** (Mistral, ChatGPT, Gemini, DeepSeek, Qwen, GLM, Kimi).
**Briefing:** `quizaway-app-huelle-review-briefing-runde3-2026-12-03.md` · **Grundlage:** Grobplan v0.3 vom 17.10.2026.
Alle sieben haben den Ende-Marker zitiert. **Alle urteilen nach Dokumentation, keiner nach eigener Erprobung.** Die Antworten selbst liegen im Gesprächsverlauf vom 3.12.; hier stehen Auszählung, Faktencheck und Synthese. Entschieden ist nichts – Abschnitt 5 nennt, was bei Mike liegt.

## 1. Auszählung

| Frage | Mistral | ChatGPT | Gemini | DeepSeek | Qwen | GLM | Kimi |
|---|---|---|---|---|---|---|---|
| 1 Hülle trägt noch? | Ja | Ja | Ja | Ja | Ja | Ja | Ja |
| 2 Android: Vordergrund-Dienst + laufende Web-Ansicht reicht? | Ja, mit Vorbehalt | Nein | Nein | Nein | Nein | Nein | Nein |
| 3 Filterregeln | nativ | nativ | nativ | nativ | nativ | nativ | nativ |
| 3 Auslösung | nativ | nativ | nativ | JS | JS | nativ | nativ |
| 4 Auto | Strom | Strom | Strom | Strom | Geofence | Strom | Geofence |
| 4 Bahn | Strom | Strom | Strom | Strom | Strom | Strom | Strom |
| 4 zu Fuß | Geofence, sonst Strom | Strom | Strom | Strom | Strom | Strom | Strom |
| 5 Plugin erste Wahl | Transistorsoft | Capgo | Transistorsoft | Capgo | Transistorsoft | Capgo | Capgo |
| 7 Inhalte vom Server | unbedenklich | unbedenklich | bedenklich | unbedenklich | bedenklich | bedenklich | unbedenklich |

## 2. Faktencheck

Geprüft am 3.12.2026 an den Originalseiten (Plugin-Beschreibungen auf GitHub, Android-Entwicklerseiten, Apple-Prüfrichtlinien, Capacitor-Dokumentation).

| Nr. | Behauptung | Von | Ergebnis |
|---|---|---|---|
| F1 | Capgo: Hintergrund-Updates über die Capacitor-Brücke stoppen auf Android nach fünf Minuten | ChatGPT | **Teilweise.** Gedrosselt werden laut Capgo- und Community-Plugin die **HTTP-Anfragen der Web-Ansicht** (Abhilfe: natives HTTP). Dass Positionsmeldungen nach fünf Minuten ausbleiben, verhindert laut beiden die Einstellung `android.useLegacyBridge: true`. |
| F2 | Android hält bei gesperrtem Bildschirm die JS-Zeitgeber an, auch mit Vordergrund-Dienst | 6 Gutachter | **Nicht belegt.** Kein Gutachter nennt eine Fundstelle; die Plugin-Beschreibungen (F1) setzen voraus, dass Positionen im Hintergrund in der Web-Ansicht ankommen. Nur am Gerät zu klären. |
| F3 | Samsung beendet den Vordergrund-Dienst ohne Akku-Freigabe nach 15–30 Minuten | Gemini | **Nicht belegt**, nicht nachgeprüft. Als Prüfpunkt für die Fahrt übernommen. |
| F4 | Android empfiehlt 100–150 m Mindestradius für Geofences | 4 Gutachter | **Bestätigt.** Dazu: höchstens 100 je App; Meldung im Hintergrund im Mittel nach 2–3 Minuten, bei ruhendem Gerät bis 6 Minuten. |
| F5 | Transistorsoft: kostenpflichtig; unter Capacitor kein JS-Betrieb ohne Web-Ansicht | ChatGPT, Qwen | **Lizenz bestätigt** (für Release-Builds auf beiden Systemen nötig, Debug-Builds frei, Preis nicht auf der Seite). Die Aussage zum JS-Betrieb steht dort nicht – **nicht belegt**. |
| F6 | `@capacitor/background-runner` trägt die Hintergrundlogik | DeepSeek | **Falsch.** Aufgaben laufen etwa 30 Sekunden, auf Android frühestens alle 15 Minuten; für laufende Ortung ungeeignet. |
| F7 | Apple lehnt dauerhafte Hintergrund-Ortung ohne Navigation ab | Gemini | **Überzogen.** Regel 2.5.4 nennt Ortung als zulässigen Zweck von Hintergrunddiensten; geprüft wird die Begründung. Das Risiko steht in v0.3. |
| F8 | Regel für nachgeladene Inhalte: 2.5.2 oder 3.3.2 | ChatGPT, GLM / Gemini | **2.5.2 bestätigt** (kein Code laden, der Funktionen einführt oder ändert). Eine Regel 3.3.2 gibt es in den Prüfrichtlinien nicht. |
| F9 | Das System löscht die App bei Speicherdruck samt Spielstand | Qwen | Nicht nachgeprüft; nach meinem Wissen so falsch (Android räumt nur Zwischenspeicher, iOS lagert ungenutzte Apps aus und behält ihre Daten). |
| F10 | Ein Standort-Vordergrund-Dienst lässt sich nicht starten, wenn die App schon im Hintergrund ist | ChatGPT | **Bestätigt** (ab Android 12). Folge: Der Dienst startet beim Tippen auf „Fahrt starten“, nie später. |
| F11 | Apple hat Apps wegen nachgeladener `.js`-Dateien abgelehnt („capacitor-updater“) | GLM | **Nicht belegt**, nicht nachgeprüft. Die Regel 2.5.2 selbst trägt die Vorsicht. |
| F12 | Apple verlangt bei Zusatzdaten für den ersten Start Größenangabe und Nachfrage | Kimi | **Bestätigt** (Regel 4.2.3; aus einer Zusammenfassung der Seite, nicht wörtlich gelesen). |

Capgo nennt an zwei Stellen verschiedene Capacitor-Fassungen (8 und 9) – vor dem Einrichten klären.

## 3. Synthese

**Frage 1 – die Hülle bleibt (7 von 7).** Einhellige Begründung: Ein Neubau löst die Hintergrund-Regeln der Betriebssysteme nicht und kostet die erprobte Logik.

**Frage 2 – strittig bleibt nur die Reihenfolge der Versuche.** Sechs sagen Nein, aber keiner belegt es (F2), und die Plugin-Beschreibungen sprechen dafür, dass Positionen auf Android auch im Hintergrund in der Web-Ansicht ankommen (F1). Einig sind alle sieben darin: Als **Endbild** darf man sich nicht darauf verlassen. Mistral: als erster Versuch billig. Daraus folgt eine Machbarkeitsspitze in zwei Schritten (Abschnitt 5, E2).

**Frage 3 – die Filterregeln müssen dorthin, wo ausgelöst wird (7 von 7).** Fünf legen auch die Auslösung nativ; die zwei anderen (DeepSeek, Qwen) widersprechen damit ihrem eigenen Nein zu Frage 2. Brauchbare Auflagen für den Fall des Nachbaus: Schwellen und Korridore aus **einer** Datei für beide Fassungen (Gemini, Qwen); beide Fassungen mit denselben aufgezeichneten Fahrten automatisch gegeneinander prüfen (ChatGPT, Kimi). Die Fahrtprotokolle der Seite liefern dieses Material schon.

**Frage 4 – Positionsstrom statt Geofence.** Bahn 7 von 7, zu Fuß 6 von 7, Auto 5 von 7. Der Faktencheck stützt das auch fürs Auto: Bei 2–3 Minuten Meldeverzug (F4) ist man mit 130 km/h 4 bis 6 km weiter – so breit ist der Korridor. **Das ändert das Zielbild von v0.3**, das auf Geofences mit Fenster setzt, und es berührt das Akku-Ziel: 6 %/h war ausdrücklich mit „Geofence statt Dauer-GPS“ begründet.

**Frage 5 – Plugin 4 zu 3 für Capgo**, keiner hat eines erprobt. Transistorsoft kostet für Release-Builds (F5), ist in Debug-Builds aber frei – ein Vergleich in der Spitze wäre ohne Kauf möglich.

**Frage 6 – iOS nicht erst am Ende ansehen (7 von 7).** Gestaffelt nach Preis: Regeln und Plugin-Grenzen für iOS aus der Dokumentation prüfen (Mistral, GLM); Ereignisse, Berechtigungs-Ablauf und Begründungstexte für beide Systeme gemeinsam entwerfen (Qwen, Kimi, ChatGPT); ein kleiner Ortungs-Versuch auf dem Cloud-Mac, bevor die Android-Schnittstelle feststeht (ChatGPT, DeepSeek, Qwen, Kimi).

**Frage 7 – in der Sache einig, trotz 4 zu 3.** Reine Daten vom Server sind zulässig; das Risiko sind ausführbare `.js`-Dateien (2.5.2). Gemeinsame Auflagen: nachgeladene Pakete als **JSON** (ChatGPT, Gemini, Qwen, GLM) · ein lauffähiges Ausgangspaket in der App (Kimi) · Stand und Prüfsumme je Paket, erst nach vollständigem Laden umschalten, Rückfall auf die letzte gültige Fassung · kein Paketwechsel während einer Fahrt · Spielstand an unveränderliche Karten-Kennungen binden (Gemini, Kimi).

**Frage 8 – neue Risiken, die ich übernehmen würde:**

| Risiko | Genannt von | Wohin |
|---|---|---|
| Akku-Verwaltung von Samsung braucht eine Freigabe von Hand | Mistral, Gemini, DeepSeek | Prüfpunkt der ersten Fahrt; Hinweis in der Einführung |
| Sprachausgabe verliert den Audio-Fokus (Anruf, Navigation, Bluetooth, Stummschaltung) | ChatGPT, Gemini, Qwen, Kimi | Vibration und Benachrichtigung müssen allein tragen (steht in 5a) – Fälle in die Testliste |
| Route kommt online vom OSRM-Server; im Funkloch keine Route | Gemini, GLM | neu; Route beim Start holen und behalten |
| Vordergrund-Dienst muss beim Tippen auf „Fahrt starten“ beginnen | ChatGPT (F10) | Bauregel |
| Störfälle: Freigabe entzogen, Ortung aus, Energiesparmodus, Neustart, von Hand beendet | Kimi, ChatGPT, DeepSeek | Testliste; 5a kennt bisher nur das Beenden durch das System |
| Eine Fahrt auf einem Gerät ist eine schmale Grundlage | Kimi | ehrlich so ausweisen; zweite Fahrt, später zweites Gerät |
| Zählweise doppelter Auslösungen im selben Korridor (Stau, Rückweg) | Mistral | Kriterium „Fehlalarm“ in 5a schärfen |
| Signierschlüssel, Schlüsselsicherung, Update über eine installierte App-Datei | Kimi | vor der ersten Weitergabe |
| „Positionen bleiben auf dem Gerät“ gegen Fahrtprotokolle und Server-Zugriffsprotokolle halten | Kimi, Mistral | Hinweistext für Mitfahrende; Protokolle löschen (steht in 5a) |
| Ladezeit der Datendatei, wenn die Web-Ansicht neu aufgebaut wird | Gemini, Qwen | Messgröße der Spitze |

**Nicht übernommen:** F6 (Background Runner), F7 (Apple-Verbot), F9 (Löschen bei Speicherdruck); GPS-Drift im Stand (Qwen) – dafür hat die Seite schon eine Regel (`still_kmh`, `still_radius`); Erklärdialog und Weg bei verweigerter Freigabe (Gemini, GLM) – stehen in v0.3, Phase 3.

## 4. Zur Güte der Gutachten

Am tragfähigsten: **ChatGPT** (drei bestätigte Tatsachen, eine teilweise), **Kimi** (eigene, bestätigte Punkte; als einziger eine Testbasis-Kritik) und **Mistral** (einzige abweichende, aber begründete Antwort zu Frage 2). **GLM** solide, eine unbelegte Behauptung. **Gemini** mit zwei überzogenen oder unbelegten Aussagen (F3, F7) und einer falschen Regelnummer. **DeepSeek** und **Qwen** je mit einem Widerspruch zwischen Frage 2 und 3 und einer falschen Tatsache (F6, F9).

## 5. Was Mike entscheidet

| Nr. | Entscheidung | Empfehlung |
|---|---|---|
| E1 | **Positionsstrom statt Geofence** als Auslöseweg in allen drei Betriebsarten; das Geofence-Fenster aus v0.3 wird Rückfall. Das Akku-Kriterium bleibt (Abbruch über 10 %/h), das Ziel 6 %/h wird zur Messgröße ohne Zusage. | ja |
| E2 | **Android-Spitze in zwei Schritten:** (a) Vordergrund-Dienst liefert Positionen, die vorhandene JS-Logik löst aus, nativ nur Benachrichtigung, Vibration und Stimme – gemessen gegen 5a auf dem A34. (b) Nur wenn (a) scheitert: Filter und Auslösung nativ nachbauen. Besteht (a), entsteht die native Fassung erst für iOS. | ja – (a) kostet wenig und entscheidet die strittigste Frage am Gerät |
| E3 | **Plugin:** für die Spitze Capgo (bisherige Wahl, kostenlos); Transistorsoft nur als Vergleich im Debug-Build, falls Capgo die Kriterien verfehlt. | ja |
| E4 | **iOS vorziehen:** jetzt nur die Dokumentations-Prüfung und ein gemeinsames Drehbuch für Berechtigungen; der Versuch auf dem Cloud-Mac nach bestandenem Schritt (a), bevor nativ gebaut wird. | ja |
| E5 | **Nachgeladene Pakete als JSON** mit den Auflagen aus Frage 7. Das ergänzt den Entscheid vom 12.10. („JS-Dateien, kein SQLite“): Im App-Paket bleiben JS-Dateien möglich, vom Server kommt JSON. | ja |

Nach den Entscheiden: Grobplan v0.4 (Zielbild, Phase 1, Kriterien 5a, Risiken) – dann Werkzeuge einrichten.

## 6. Was unabhängig vom Ausgang gilt

Alle sieben Gutachter bestätigen den Weg, der die im Feld erprobte Seite erhält. Der erste Schritt – die unveränderte Seite als App auf dem A34, startet ohne Netz – gelingt in jedem Fall und ist die Grundlage für alles Weitere.
