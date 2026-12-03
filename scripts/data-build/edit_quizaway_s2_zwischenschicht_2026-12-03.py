"""S2 (Implementierungsplan Phase 1a v0.2): Zwischenschicht `geraet` in apps/quizaway-reise/index.html.

Die Seite ruft Ortung, Vibration und Sprachausgabe nur noch über `geraet.*`; im Browser tun diese Funktionen dasselbe wie
bisher. Dazu: Takt als eigene Funktion `takten()` (zusätzlich am Fix gerufen, höchstens einmal je Sekunde), Build-Nummer
und Umgebung im Protokoll, oberer Rand für die Statusleiste, Build 103.
Jede Ersetzung muss genau einmal greifen, sonst Abbruch ohne Schreiben.
Aufruf: python -X utf8 scripts/data-build/edit_quizaway_s2_zwischenschicht_2026-12-03.py
"""
import io
import os

PFAD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'apps', 'quizaway-reise', 'index.html')
roh = io.open(PFAD, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in roh else '\n'
t = roh.replace('\r\n', '\n')
vorher = len(t)


def ers(alt, neu):
    global t
    assert t.count(alt) == 1, (alt[:70], t.count(alt))
    t = t.replace(alt, neu)


# 1 Build-Nummer
ers('<span class="sp">Testfassung · Build 102</span>', '<span class="sp" id="build">Testfassung · Build 103</span>')

# 2 oberer Rand für die Statusleiste (App zeichnet bis unter die Systemleisten; im Browser ist der Wert 0)
ers('padding:16px 16px calc(16px + env(safe-area-inset-bottom));gap:10px;overflow:auto}',
    'padding:calc(16px + env(safe-area-inset-top, 0px)) 16px calc(16px + env(safe-area-inset-bottom));gap:10px;overflow:auto}')

# 3 die Zwischenschicht
ers("  var D = window.QA_DATEN, $ = function(id){ return document.getElementById(id); };\n",
    """  var D = window.QA_DATEN, $ = function(id){ return document.getElementById(id); };
  // ---- Gerät: Naht zur App-Hülle (Implementierungsplan Phase 1a v0.2, Schritt S2, 2026-12-03) ----
  // Die Seite ruft Ortung, Vibration und Sprachausgabe nur über geraet.*. Im Browser sind das die Browser-Dienste wie
  // bisher; in der Android-App (Capacitor) treten ab S3 die Bausteine der Hülle an ihre Stelle. Bis dahin verhält sich
  // die App wie der Browser. Der Bildschirm-Wachhalter (wachHalten) bleibt, bis die Ortung bei gesperrtem Bildschirm steht.
  var geraet = {
    nativ: !!(window.Capacitor && typeof window.Capacitor.isNativePlatform === 'function' && window.Capacitor.isNativePlatform()),
    umgebung: function(){ return geraet.nativ ? 'app' : 'browser'; },
    ortungDa: function(){ return !!navigator.geolocation; },
    ortungStarten: function(fix, fehler){ return navigator.geolocation.watchPosition(fix, fehler, { enableHighAccuracy: true, maximumAge: 2000, timeout: 20000 }); },
    ortungStoppen: function(id){ navigator.geolocation.clearWatch(id); },
    vibrieren: function(muster){ if(navigator.vibrate) navigator.vibrate(muster); },
    stimmeDa: function(){ return !!window.speechSynthesis; },
    sprich: function(saetze, stimme){
      speechSynthesis.cancel();
      saetze.forEach(function(s){ var u = new SpeechSynthesisUtterance(s); u.lang = 'de-DE'; if(stimme) u.voice = stimme; speechSynthesis.speak(u); });
    },
    still: function(){ if(window.speechSynthesis) speechSynthesis.cancel(); },
    imVordergrund: function(){ return document.visibilityState !== 'hidden'; }
  };
  // Build-Nummer steht einmal, in der Kopfzeile; die App hängt „App“ an, und jedes Protokoll trägt Nummer und Umgebung
  var BUILD = (function(){
    var e = $('build'), m = e && /Build (\\d+)/.exec(e.textContent);
    if(e && geraet.nativ) e.textContent += ' · App';
    return m ? Number(m[1]) : null;
  })();
""")

# 4 Sprachausgabe
ers("function still(){ try{ if(window.speechSynthesis) speechSynthesis.cancel(); }catch(e){} }",
    "function still(){ try{ geraet.still(); }catch(e){} }")
ers("""    if(!window.speechSynthesis || !fahrt || !fahrt.vor || (fahrt.stimme === false && !immer)) return;
    try{
      speechSynthesis.cancel();
""", """    if(!geraet.stimmeDa() || !fahrt || !fahrt.vor || (fahrt.stimme === false && !immer)) return;
    try{
      var saetze = [];
""")
ers("""        if(!s.trim()) return;
        var u = new SpeechSynthesisUtterance(s); u.lang = 'de-DE'; if(stimmeDe) u.voice = stimmeDe; speechSynthesis.speak(u);
      });
""", """        if(!s.trim()) return;
        saetze.push(s);
      });
      geraet.sprich(saetze, stimmeDe);
""")

# 5 Ortung
ers("    if(!navigator.geolocation){ gpsFehler = 'Dieses Gerät meldet kein GPS.'; return; }",
    "    if(!geraet.ortungDa()){ gpsFehler = 'Dieses Gerät meldet kein GPS.'; return; }")
ers("      gpsId = navigator.geolocation.watchPosition(function(p){\n", "      var fixVerarbeiten = function(p){\n")
ers("      }, function(e){ gpsFehler = 'GPS: ' + ",
    "      };\n      gpsId = geraet.ortungStarten(function(p){ fixVerarbeiten(p); taktAmFix(); }, function(e){ gpsFehler = 'GPS: ' + ")
ers(" von Hand.'; },\n      { enableHighAccuracy: true, maximumAge: 2000, timeout: 20000 });\n", " von Hand.'; });\n")
ers("try{ navigator.geolocation.clearWatch(gpsId); }catch(e){}", "try{ geraet.ortungStoppen(gpsId); }catch(e){}")

# 6 Vibration
ers("try{ if(navigator.vibrate) navigator.vibrate(fahrt.vor ? [120, 80, 120] : 150); }catch(e){}",
    "try{ geraet.vibrieren(fahrt.vor ? [120, 80, 120] : 150); }catch(e){}")

# 7 Takt als Funktion, zusätzlich am Fix
ers("  var ticker = setInterval(function(){\n    if(!fahrt || fahrt.ende || !istPush() || !rt) return;\n",
    "  function takten(){\n    taktZuletzt = Date.now();\n    if(!fahrt || fahrt.ende || !istPush() || !rt) return;\n")
ers("    if(takt === 0 || fahrt.raum !== 'alle') wachHalten();\n  }, 1000);\n  var takt = 0;\n",
    """    if(takt === 0 || fahrt.raum !== 'alle') wachHalten();
  }
  var takt = 0, taktZuletzt = 0;
  var ticker = setInterval(takten, 1000);
  // Takt auch am Fix (S2): Hält das System die Zeitgeber an (gesperrter Bildschirm in der App), gibt der Positionsstrom den
  // Takt. Läuft der Zeitgeber, liegt der letzte Takt keine Sekunde zurück, und dieser Aufruf tut nichts. Nur bei echter
  // Ortung gerufen – in der Simulation zählt jeder Takt einen Schritt.
  function taktAmFix(){ if(Date.now() - taktZuletzt >= 1000) takten(); }
""")

# 8 Protokoll: Build und Umgebung
ers("JSON.stringify({ prototyp: 'quizaway-reise 0.3.1', konzept: 'v0.3.1', raum: fahrt.raum,",
    "JSON.stringify({ prototyp: 'quizaway-reise 0.3.1', konzept: 'v0.3.1', build: BUILD, umgebung: geraet.umgebung(), raum: fahrt.raum,")

io.open(PFAD, 'w', encoding='utf-8', newline='').write(t.replace('\n', nl))
print('index.html:', vorher, '->', len(t), 'Zeichen')
