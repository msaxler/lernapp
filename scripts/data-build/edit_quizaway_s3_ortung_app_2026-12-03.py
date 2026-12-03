"""S3 (Implementierungsplan Phase 1a v0.2): Ortung der App über das Plugin @capgo/background-geolocation 9.0.1.

Ändert nur den Zweig `geraet.nativ` der Zwischenschicht in apps/quizaway-reise/index.html; der Browser-Zweig bleibt
wörtlich. Die Seite spricht das Plugin über die Brücke der Hülle an (Capacitor.nativeCallback / nativePromise), ohne
Bündelung. Build 104. Jede Ersetzung muss genau einmal greifen.
Aufruf: python -X utf8 scripts/data-build/edit_quizaway_s3_ortung_app_2026-12-03.py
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


ers('<span class="sp" id="build">Testfassung · Build 103</span>', '<span class="sp" id="build">Testfassung · Build 104</span>')

ers("""    ortungDa: function(){ return !!navigator.geolocation; },
    ortungStarten: function(fix, fehler){ return navigator.geolocation.watchPosition(fix, fehler, { enableHighAccuracy: true, maximumAge: 2000, timeout: 20000 }); },
    ortungStoppen: function(id){ navigator.geolocation.clearWatch(id); },
""", """    // Ortung. Browser: watchPosition wie bisher. App (S3, 2026-12-03): Plugin @capgo/background-geolocation – ein
    // Vordergrund-Dienst mit Dauermeldung liefert die Positionen, auch bei gesperrtem Bildschirm; die Seite bekommt sie in
    // derselben Form wie vom Browser. distanceFilter 0: der eigene Filter soll jeden Fix sehen. networkFallback: ohne ihn
    // fragt das Plugin nur GPS ab, und im Zug fehlten die Funkmast-Fixe. locationLog: das Plugin schreibt jede Position
    // zusätzlich nativ in eine Datei – die unabhängige Spur für die Sperrprobe.
    ortungDa: function(){ return geraet.nativ ? typeof window.Capacitor.nativeCallback === 'function' : !!navigator.geolocation; },
    ortungStarten: function(fix, fehler){
      if(!geraet.nativ) return navigator.geolocation.watchPosition(fix, fehler, { enableHighAccuracy: true, maximumAge: 2000, timeout: 20000 });
      var cap = window.Capacitor;
      var start = function(){
        cap.nativeCallback('BackgroundGeolocation', 'start', {
          backgroundTitle: 'QuizAway', backgroundMessage: 'QuizAway begleitet deine Fahrt',
          requestPermissions: true, stale: false, distanceFilter: 0, networkFallback: true, locationLog: true
        }, function(ort, err){
          // Fehlercodes wie beim Browser: 1 = Zugriff verweigert, 2 = keine Position
          if(err){ if(err.code !== 'ALREADY_STARTED') fehler({ code: err.code === 'NOT_AUTHORIZED' ? 1 : 2, message: err.message || String(err) }); return; }
          if(ort && typeof ort.latitude === 'number')
            fix({ coords: { latitude: ort.latitude, longitude: ort.longitude, accuracy: ort.accuracy, speed: ort.speed }, timestamp: ort.time || Date.now() });
        });
      };
      // erst die Freigaben für Standort und Benachrichtigung (Dauermeldung), dann der Dienst – beides noch im Fingertipp
      // auf „Starten“, denn später lässt Android einen Standort-Dienst nicht mehr starten
      try{ cap.nativePromise('BackgroundGeolocation', 'requestPermissions', { permissions: ['location', 'notification'] }).then(start, start); }
      catch(e){ start(); }
      return 'app';
    },
    ortungStoppen: function(id){
      if(id === 'app'){ try{ window.Capacitor.nativePromise('BackgroundGeolocation', 'stop', {}).then(null, function(){}); }catch(e){} return; }
      navigator.geolocation.clearWatch(id);
    },
""")

io.open(PFAD, 'w', encoding='utf-8', newline='').write(t.replace('\n', nl))
print('index.html:', vorher, '->', len(t), 'Zeichen')
