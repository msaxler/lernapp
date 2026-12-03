"""S6 (Implementierungsplan Phase 1a v0.2): native Stimme und Benachrichtigung in apps/quizaway-reise/index.html.

Die Android-Web-Ansicht hat keine Sprachausgabe (gemessen 3.12.2026) – in der App spricht deshalb das Plugin
@capacitor-community/text-to-speech 8.0.2. Ist die Seite verdeckt (Sperre, andere App), kommt beim Hinweis „Ort in Sicht“
zusätzlich eine Benachrichtigung über @capacitor/local-notifications 9.0.0 (Kanal mit Vibration). Die Seite fragt die
Stimme nur noch über geraet.* ab; der Browser-Zweig bleibt, wie er war. Build 106.
Die Spielregeln bleiben unberührt. Jede Ersetzung muss genau einmal greifen.
Aufruf: python -X utf8 scripts/data-build/edit_quizaway_s6_stimme_meldung_2026-12-03.py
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


ers('<span class="sp" id="build">Testfassung · Build 105</span>', '<span class="sp" id="build">Testfassung · Build 106</span>')

# --- Zwischenschicht: Stimme und Benachrichtigung
ers("""    stimmeDa: function(){ return !!window.speechSynthesis; },
    sprich: function(saetze, stimme){
      speechSynthesis.cancel();
      saetze.forEach(function(s){ var u = new SpeechSynthesisUtterance(s); u.lang = 'de-DE'; if(stimme) u.voice = stimme; speechSynthesis.speak(u); });
    },
    still: function(){ if(window.speechSynthesis) speechSynthesis.cancel(); },
""", """    // Stimme. Browser: speechSynthesis wie bisher. App (S6, 2026-12-03): die Android-Web-Ansicht hat keine Sprachausgabe,
    // es spricht das Plugin @capacitor-community/text-to-speech mit der Stimme des Geräts. Der erste Satz geht mit
    // Warteschlange 0 hinaus (ersetzt, was noch läuft – wie cancel), die weiteren mit 1 („Add“, hängt an). Das Plugin
    // meldet das Ende jedes Satzes; nach einem Abbruch meldet es für die verworfenen Sätze nichts mehr. Deshalb zählt
    // sprechLauf jeden Auftrag durch, und nur Meldungen des laufenden Auftrags verringern sprechOffen.
    // melde(art) bekommt in der App 'satz', 'fertig' und 'fehler' (mit Text) – für die Messung.
    sprechLauf: 0, sprechOffen: 0,
    stimmeDa: function(){ return geraet.nativ ? typeof window.Capacitor.nativePromise === 'function' : !!window.speechSynthesis; },
    sprich: function(saetze, stimme, melde){
      if(!geraet.nativ){
        speechSynthesis.cancel();
        saetze.forEach(function(s){ var u = new SpeechSynthesisUtterance(s); u.lang = 'de-DE'; if(stimme) u.voice = stimme; speechSynthesis.speak(u); });
        return;
      }
      if(!saetze.length){ geraet.still(); return; }
      var lauf = ++geraet.sprechLauf;
      geraet.sprechOffen = saetze.length;
      saetze.forEach(function(s, n){
        var zu = false;
        var ende = function(art, text){
          if(zu) return; zu = true;
          if(lauf === geraet.sprechLauf && geraet.sprechOffen > 0) geraet.sprechOffen--;
          if(melde) try{ melde(art, text); }catch(e){}
        };
        if(melde) try{ melde('satz'); }catch(e){}
        try{
          window.Capacitor.nativePromise('TextToSpeech', 'speak', { text: s, lang: 'de-DE', queueStrategy: n ? 1 : 0 })
            .then(function(){ ende('fertig'); }, function(e){ ende('fehler', (e && e.message) || String(e)); });
        }catch(e){ ende('fehler', String(e)); }
      });
    },
    spricht: function(){
      if(geraet.nativ) return geraet.sprechOffen > 0;
      return !!(window.speechSynthesis && (speechSynthesis.speaking || speechSynthesis.pending));
    },
    still: function(){
      if(geraet.nativ){
        geraet.sprechLauf++; geraet.sprechOffen = 0;
        try{ window.Capacitor.nativePromise('TextToSpeech', 'stop', {}).then(null, function(){}); }catch(e){}
        return;
      }
      if(window.speechSynthesis) speechSynthesis.cancel();
    },
    // Browser: ein leerer Satz im Fingertipp auf „Starten“ gibt die Sprachausgabe frei; die App braucht das nicht
    stimmeFreigeben: function(){ if(!geraet.nativ && window.speechSynthesis) speechSynthesis.speak(new SpeechSynthesisUtterance('')); },
    // Benachrichtigung „Ort in Sicht“ (S6): nur in der App und nur, wenn die Seite verdeckt ist (Sperre, andere App) –
    // im Vordergrund reichen Ton, Vibration und Stimme wie bisher. Der Kanal legt Wichtigkeit (4 = hoch), Sichtbarkeit
    // auf dem Sperrbildschirm und Vibration fest; Android hält diese Werte ab dem ersten Anlegen fest. Immer dieselbe
    // Nummer: ein neuer Ort ersetzt die alte Meldung. Kommt die Seite wieder nach vorn, wird die Meldung weggeräumt.
    // isExactNotification false: sonst öffnet das Plugin vor dem Absetzen die Systemseite „Wecker und Erinnerungen“
    // und wartet auf die Rückkehr (am A34 gemessen 4.12.2026) – eine sofortige Meldung braucht keinen Wecker.
    meldungBereit: function(){
      if(!geraet.nativ) return;
      try{ window.Capacitor.nativePromise('LocalNotifications', 'createChannel', { id: 'ort-in-sicht', name: 'Ort in Sicht',
        description: 'Hinweis, wenn unterwegs ein Ort an der Reihe ist', importance: 4, visibility: 1, vibration: true }).then(null, function(){}); }catch(e){}
    },
    melden: function(titel, text){
      if(!geraet.nativ || geraet.imVordergrund()) return Promise.resolve(null);
      try{
        return window.Capacitor.nativePromise('LocalNotifications', 'schedule', { notifications: [{ id: 1, title: titel, body: text, channelId: 'ort-in-sicht', isExactNotification: false }] })
          .then(function(){ return 'ok'; }, function(e){ return 'fehler: ' + ((e && e.message) || String(e)); });
      }catch(e){ return Promise.resolve('fehler: ' + String(e)); }
    },
    meldungWeg: function(){
      if(!geraet.nativ || !geraet.imVordergrund()) return;
      try{ window.Capacitor.nativePromise('LocalNotifications', 'removeDeliveredNotificationsById', { ids: [1] }).then(null, function(){}); }catch(e){}
    },
""")

# --- Seite: Stimme nur noch über geraet.*
ers("""      geraet.sprich(saetze, stimmeDe);
    }catch(e){}""", """      geraet.sprich(saetze, stimmeDe, messStimme);
    }catch(e){}""")
ers("""b.hidden = !(fahrt && fahrt.vor && window.speechSynthesis); });""", """b.hidden = !(fahrt && fahrt.vor && geraet.stimmeDa()); });""")
ers("""    try{ speechSynthesis.cancel(); var u = new SpeechSynthesisUtterance('Ort in Sicht. Kirchzarten. Welche Partei lag hier bei der Bundestagswahl vorn?');
         u.lang = 'de-DE'; if(stimmeDe) u.voice = stimmeDe; speechSynthesis.speak(u); }catch(e){}
""", """    try{ geraet.sprich(['Ort in Sicht. Kirchzarten. Welche Partei lag hier bei der Bundestagswahl vorn?'], stimmeDe); }catch(e){}
""")
ers("""    try{ if(window.speechSynthesis && fahrt.vor) speechSynthesis.speak(new SpeechSynthesisUtterance('')); }catch(e){}
""", """    try{ if(fahrt.vor) geraet.stimmeFreigeben(); }catch(e){}
    geraet.meldungBereit();
""")
ers("""    $('k-stimme').hidden = !(fahrt.vor && window.speechSynthesis);""", """    $('k-stimme').hidden = !(fahrt.vor && geraet.stimmeDa());""")
ers("""    var stimme = fahrt.vor && fahrt.stimme !== false && window.speechSynthesis;
    var spricht = stimme && (speechSynthesis.speaking || speechSynthesis.pending);
""", """    var stimme = fahrt.vor && fahrt.stimme !== false && geraet.stimmeDa();
    var spricht = stimme && geraet.spricht();
""")
ers("""(fahrt.stimme === false || !window.speechSynthesis ? 'Vorlesen, dann gemeinsam festlegen.'""", """(fahrt.stimme === false || !geraet.stimmeDa() ? 'Vorlesen, dann gemeinsam festlegen.'""")

# --- Hinweis: Benachrichtigung dazu, Ergebnis in die Messung
ers("""      e.onclick = function(){ ereignis('wechsel', fahrt.orte[w].slug); unterbrechOrt = -1; gleich(); ortStarten(w, 'push'); };
    });
    hinweis();
""", """      e.onclick = function(){ ereignis('wechsel', fahrt.orte[w].slug); unterbrechOrt = -1; gleich(); ortStarten(w, 'push'); };
    });
    hinweis(name);
""")
ers("""  function hinweis(){
    messHinweis();
""", """  function hinweis(name){
    var eintrag = messHinweis();
    // verdeckt (Sperre): Benachrichtigung der App; was das Plugin zurückgibt, steht beim Hinweis in der Messung
    try{ geraet.melden('Ort in Sicht', name || 'QuizAway').then(function(r){ if(r && eintrag) eintrag.meldung = r; }); }catch(e){}
""")
ers("""    if(wie === 'push'){ hinweis(); fahrt.letzterPush = uhr(); }""", """    if(wie === 'push'){ hinweis(ortVon(f.slug).name); fahrt.letzterPush = uhr(); }""")
ers("""    if(m.offen) m.offen.hinweise++;
    messMerken(m.hinweise, { t: messJetzt(), verdeckt: verdeckt, genau: pos && pos.genau != null ? pos.genau : null });
  }
""", """    if(m.offen) m.offen.hinweise++;
    var e = { t: messJetzt(), verdeckt: verdeckt, genau: pos && pos.genau != null ? pos.genau : null };
    messMerken(m.hinweise, e);
    return e;
  }
  // Stimme der App (S6): Sätze abgeschickt, zu Ende gesprochen, fehlgeschlagen – gesamt und bei verdeckter Seite.
  // Abgebrochene Sätze meldet das Plugin nicht; „fertig“ darf also unter „saetze“ liegen.
  function messStimme(art, text){
    if(!messAn()) return;
    var m = fahrt.mess, s = m.stimme = m.stimme || { saetze: 0, fertig: 0, fehler: 0, verdeckt_saetze: 0, verdeckt_fertig: 0, fehler_text: null };
    var verdeckt = !geraet.imVordergrund();
    if(art === 'satz'){ s.saetze++; if(verdeckt) s.verdeckt_saetze++; }
    else if(art === 'fertig'){ s.fertig++; if(verdeckt) s.verdeckt_fertig++; }
    else { s.fehler++; s.fehler_text = text || null; }
  }
""")
ers("""  document.addEventListener('visibilitychange', messSicht);
""", """  document.addEventListener('visibilitychange', messSicht);
  document.addEventListener('visibilitychange', geraet.meldungWeg);
""")

assert 'speechSynthesis.speak(u)' in t
reste = [z for z in t.split('\n') if 'speechSynthesis' in z and 'geraet' not in z and not z.lstrip().startswith('//')]
print('Zeilen mit speechSynthesis außerhalb von geraet-Aufrufen:', len(reste))
for z in reste:
    print('   ', z.strip()[:150])
io.open(PFAD, 'w', encoding='utf-8', newline='').write(t.replace('\n', nl))
print('index.html:', vorher, '->', len(t), 'Zeichen')
