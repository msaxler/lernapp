"""S4 (Implementierungsplan Phase 1a v0.2): Messung für die Sperrprobe in apps/quizaway-reise/index.html.

Bei Fahrten mit echter Ortung zählt die Seite Fixe und Takte (gesamt, je Minute, je verdecktem Abschnitt), hält
Takt- und Fixlücken, App-Ereignisse, Hinweise und den Akkustand fest (`fahrt.mess`, mit dem Spielstand laufend gesichert)
und nimmt beim Protokoll die native Spur des Plugins dazu. Ein schon laufender Dienst wird neu angemeldet. Build 105.
Die Spielregeln bleiben unberührt. Jede Ersetzung muss genau einmal greifen.
Aufruf: python -X utf8 scripts/data-build/edit_quizaway_s4_messung_2026-12-03.py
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


ers('<span class="sp" id="build">Testfassung · Build 104</span>', '<span class="sp" id="build">Testfassung · Build 105</span>')

# --- Zwischenschicht: laufenden Dienst neu anmelden, native Spur, Akku
ers("""      var cap = window.Capacitor;
      var start = function(){""", """      var cap = window.Capacitor, neuAngemeldet = false;
      var start = function(){""")
ers("""          if(err){ if(err.code !== 'ALREADY_STARTED') fehler({ code: err.code === 'NOT_AUTHORIZED' ? 1 : 2, message: err.message || String(err) }); return; }
""", """          // Dienst läuft schon (Seite neu geladen, „Weiter“): einmal stoppen und neu starten, sonst bekäme diese Seite keine Fixe
          if(err && err.code === 'ALREADY_STARTED' && !neuAngemeldet){ neuAngemeldet = true; cap.nativePromise('BackgroundGeolocation', 'stop', {}).then(start, start); return; }
          if(err){ fehler({ code: err.code === 'NOT_AUTHORIZED' ? 1 : 2, message: err.message || String(err) }); return; }
""")
ers("""    imVordergrund: function(){ return document.visibilityState !== 'hidden'; }
""", """    // unabhängige Spur des Plugins (S4): jede Position, die der Dienst erhielt – auch wenn die Seite stand. Zu Beginn
    // einer neuen Fahrt geleert, damit sie nur diese Fahrt enthält (und kein altes Bewegungsprofil liegen bleibt).
    nativeSpurLeeren: function(){
      if(!geraet.nativ) return;
      try{ window.Capacitor.nativePromise('BackgroundGeolocation', 'clearLocationLog', {}).then(null, function(){}); }catch(e){}
    },
    nativeSpur: function(abIso){
      if(!geraet.nativ) return Promise.resolve(null);
      var ab = new Date(abIso).getTime() - 1000;
      try{
        return window.Capacitor.nativePromise('BackgroundGeolocation', 'getLocationLog', { limit: 10000 }).then(function(r){
          return ((r && r.entries) || []).filter(function(e){ return e.time >= ab; }).map(function(e){
            return { t: Math.round(e.time / 1000), lat: Math.round(e.latitude * 1e5) / 1e5, lon: Math.round(e.longitude * 1e5) / 1e5, genau: Math.round(e.accuracy), id: e.id };
          });
        });
      }catch(e){ return Promise.reject(e); }
    },
    akku: function(){
      try{ return navigator.getBattery ? navigator.getBattery().then(function(b){ return { prozent: Math.round(b.level * 100), laedt: !!b.charging }; }, function(){ return null; }) : Promise.resolve(null); }
      catch(e){ return Promise.resolve(null); }
    },
    imVordergrund: function(){ return document.visibilityState !== 'hidden'; }
""")

# --- Seite während laufender Fahrt neu geladen
ers("  var fahrt = laden('fahrt', null);\n",
    "  var fahrt = laden('fahrt', null);\n"
    "  if(fahrt && !fahrt.ende && fahrt.mess) fahrt.mess.app.push({ art: 'neu-geladen', t: Math.round(Date.now() / 1000) });\n")

# --- Zählstellen
ers("gpsId = geraet.ortungStarten(function(p){ fixVerarbeiten(p); taktAmFix(); }, function(e){ gpsFehler = 'GPS: ' + ",
    "gpsId = geraet.ortungStarten(function(p){ messFix(p); fixVerarbeiten(p); taktAmFix(); }, function(e){ messApp('ortung-fehler'); gpsFehler = 'GPS: ' + ")
ers("  function takten(){\n    taktZuletzt = Date.now();\n", "  function takten(){\n    messTakt();\n    taktZuletzt = Date.now();\n")
ers("  function hinweis(){\n    try{ geraet.vibrieren(", "  function hinweis(){\n    messHinweis();\n    try{ geraet.vibrieren(")
ers("    sichern('fahrt', fahrt); tonFreigeben();\n", "    messStart();\n    sichern('fahrt', fahrt); tonFreigeben();\n")
ers("    fahrt.ende = fahrt.ende || new Date().toISOString(); sichern('fahrt', fahrt);",
    "    messEnde();\n    fahrt.ende = fahrt.ende || new Date().toISOString(); sichern('fahrt', fahrt);")
ers("  document.addEventListener('visibilitychange', wachHalten);\n",
    "  document.addEventListener('visibilitychange', wachHalten);\n  document.addEventListener('visibilitychange', messSicht);\n")

# --- die Messung selbst
ers("  function taktAmFix(){ if(Date.now() - taktZuletzt >= 1000) takten(); }\n", """  function taktAmFix(){ if(Date.now() - taktZuletzt >= 1000) takten(); }

  // ---- Messung für die Sperrprobe (S4, 2026-12-03) ----
  // Nur bei echter Ortung. Die Frage ist: Kommen bei gesperrtem Bildschirm Fixe in der Seite an, und läuft der Takt?
  // Gezählt wird dreifach, damit es auch ohne verlässliches Sichtbarkeits-Signal lesbar bleibt: gesamt, je Minute ab
  // Fahrtbeginn und je verdecktem Abschnitt. Dazu Lücken (Takt über 5 s, Fix über 30 s), App-Ereignisse, Hinweise, Akku.
  // Zeiten in Sekunden seit 1970 (Gerätezeit), damit sie zur nativen Spur des Plugins passen. Alles liegt in fahrt.mess
  // und wird mit dem Spielstand gesichert – ein Abbruch der App vernichtet die Messung nicht.
  var MESS = { takt_luecke: 5, fix_luecke: 30, akku_alle: 600, liste_max: 500 };
  function messAn(){ return fahrt && fahrt.mess && !fahrt.ende; }
  function messJetzt(){ return Math.round(Date.now() / 1000); }
  function messMinute(){ var m = fahrt.mess, i = Math.floor((messJetzt() - m.ab) / 60); if(i < 0) i = 0; return m.minuten[i] = m.minuten[i] || { fixe: 0, takte: 0 }; }
  function messMerken(liste, e){ if(liste.length < MESS.liste_max) liste.push(e); }
  function messAkku(art){ var m = fahrt.mess; geraet.akku().then(function(a){ if(a) messMerken(m.akku, { t: messJetzt(), art: art, prozent: a.prozent, laedt: a.laedt }); }); }
  function messStart(){
    if(fahrt.quelle !== 'gps') return;
    fahrt.mess = { ab: messJetzt(), fixe: 0, takte: 0, fix_zuletzt: 0, takt_zuletzt: 0, verzug_max: 0, minuten: [], verdeckt: [], offen: null,
                   takt_luecken: [], fix_luecken: [], hinweise: [], app: [], akku: [], akku_zuletzt: messJetzt(), agent: navigator.userAgent };
    geraet.nativeSpurLeeren();
    messAkku('start');
  }
  function messApp(art){ if(messAn()) messMerken(fahrt.mess.app, { art: art, t: messJetzt() }); }
  function messSicht(){
    if(!messAn()) return;
    var m = fahrt.mess, jetzt = messJetzt();
    if(!geraet.imVordergrund()){ if(!m.offen) m.offen = { ab: jetzt, fixe: 0, takte: 0, hinweise: 0 }; messMerken(m.app, { art: 'verdeckt', t: jetzt }); }
    else { if(m.offen){ m.offen.bis = jetzt; messMerken(m.verdeckt, m.offen); m.offen = null; } messMerken(m.app, { art: 'sichtbar', t: jetzt }); }
  }
  function messFix(p){
    if(!messAn()) return;
    var m = fahrt.mess, jetzt = messJetzt(), verdeckt = !geraet.imVordergrund();
    if(verdeckt && !m.offen) m.offen = { ab: jetzt, fixe: 0, takte: 0, hinweise: 0 };   // Sichtbarkeits-Ereignis verpasst
    if(m.fix_zuletzt && jetzt - m.fix_zuletzt > MESS.fix_luecke) messMerken(m.fix_luecken, { ab: m.fix_zuletzt, dauer: jetzt - m.fix_zuletzt, verdeckt: verdeckt });
    m.fix_zuletzt = jetzt; m.fixe++; messMinute().fixe++; if(m.offen) m.offen.fixe++;
    // Verzug zwischen Fix und Ankunft in der Seite: gebündelt nachgelieferte Fixe fallen hier auf
    if(p && p.timestamp){ var v = Math.round((Date.now() - p.timestamp) / 1000); if(v > m.verzug_max) m.verzug_max = v; }
  }
  function messTakt(){
    if(!messAn()) return;
    var m = fahrt.mess, jetzt = messJetzt(), verdeckt = !geraet.imVordergrund();
    if(m.takt_zuletzt && jetzt - m.takt_zuletzt > MESS.takt_luecke) messMerken(m.takt_luecken, { ab: m.takt_zuletzt, dauer: jetzt - m.takt_zuletzt, verdeckt: verdeckt });
    m.takt_zuletzt = jetzt; m.takte++; messMinute().takte++; if(m.offen) m.offen.takte++;
    if(jetzt - m.akku_zuletzt >= MESS.akku_alle){ m.akku_zuletzt = jetzt; messAkku('lauf'); }
  }
  function messHinweis(){
    if(!messAn()) return;
    var m = fahrt.mess, verdeckt = !geraet.imVordergrund();
    if(m.offen) m.offen.hinweise++;
    messMerken(m.hinweise, { t: messJetzt(), verdeckt: verdeckt, genau: pos && pos.genau != null ? pos.genau : null });
  }
  function messEnde(){
    if(!messAn()) return;
    var m = fahrt.mess;
    if(m.offen){ m.offen.bis = messJetzt(); messMerken(m.verdeckt, m.offen); m.offen = null; }
    m.bis = messJetzt();
    messAkku('ende');
  }
""")

# --- Protokoll: Messung und native Spur
ers("  $('e-protokoll').onclick = function(){\n    // nur Orte, die etwas erlebt haben",
    "  function protokollAusgeben(nativeSpur){\n    // nur Orte, die etwas erlebt haben")
ers("fenster_je_ort: orte, ereignisse: fahrt.ereignisse, fragen: fahrt.log, spur: spur,",
    "fenster_je_ort: orte, ereignisse: fahrt.ereignisse, fragen: fahrt.log, spur: spur,\n"
    "                                messung: fahrt.mess || null, native_spur: nativeSpur || null,")
ers("""    try{ navigator.clipboard.writeText(text).then(ok, zeigen); }catch(e){ zeigen(); }
  };
""", """    try{ navigator.clipboard.writeText(text).then(ok, zeigen); }catch(e){ zeigen(); }
  }
  // in der App kommt die native Spur des Plugins dazu; scheitert die Abfrage, geht das Protokoll ohne sie hinaus
  $('e-protokoll').onclick = function(){
    geraet.nativeSpur(fahrt.start).then(protokollAusgeben, function(){ protokollAusgeben(null); });
  };
""")

io.open(PFAD, 'w', encoding='utf-8', newline='').write(t.replace('\n', nl))
print('index.html:', vorher, '->', len(t), 'Zeichen')
