"""S6, Nachtrag: jede Benachrichtigung „Ort in Sicht“ soll sich melden – apps/quizaway-reise/index.html, Build 107.

Am A34 gemessen (4.12.2026): Das Plugin setzt die Meldung mit ONLY_ALERT_ONCE ab. Weil die Seite immer dieselbe Nummer
nimmt, würde bei gesperrtem Bildschirm nur der erste Ort vibrieren und aufleuchten; jeder weitere ersetzte die Meldung
still. Deshalb räumt die Seite die alte Meldung erst weg und setzt dann die neue ab.
Jede Ersetzung muss genau einmal greifen.
Aufruf: python -X utf8 scripts/data-build/edit_quizaway_s6b_meldung_neu_2026-12-04.py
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


ers('<span class="sp" id="build">Testfassung · Build 106</span>', '<span class="sp" id="build">Testfassung · Build 107</span>')
ers("""        return window.Capacitor.nativePromise('LocalNotifications', 'schedule', { notifications: [{ id: 1, title: titel, body: text, channelId: 'ort-in-sicht', isExactNotification: false }] })
          .then(function(){ return 'ok'; }, function(e){ return 'fehler: ' + ((e && e.message) || String(e)); });
""", """        // erst die alte Meldung wegräumen: das Plugin setzt ONLY_ALERT_ONCE, eine nur ersetzte Meldung bliebe stumm
        // (am A34 gemessen 4.12.2026) – so vibriert und leuchtet jeder Ort neu
        var cap = window.Capacitor;
        var absetzen = function(){ return cap.nativePromise('LocalNotifications', 'schedule', { notifications: [{ id: 1, title: titel, body: text, channelId: 'ort-in-sicht', isExactNotification: false }] }); };
        return cap.nativePromise('LocalNotifications', 'removeDeliveredNotificationsById', { ids: [1] }).then(absetzen, absetzen)
          .then(function(){ return 'ok'; }, function(e){ return 'fehler: ' + ((e && e.message) || String(e)); });
""")
io.open(PFAD, 'w', encoding='utf-8', newline='').write(t.replace('\n', nl))
print('index.html:', vorher, '->', len(t), 'Zeichen')
