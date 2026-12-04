// Vorher-Nachher-Vergleich der Seite (Implementierungsplan Phase 1a v0.2, Schritt S2):
// spielt festgelegte Simulationsfahrten ohne Browser durch (jsdom) – einmal mit der Seite aus dem Arbeitsstand, einmal
// mit der Fassung aus Git – und vergleicht die Fahrtprotokolle. Gleich sein müssen: Fenster je Ort, Ereignisse, Fragen
// (ohne Uhrzeiten und Antwortdauer). Der Zeitgeber der Seite wird von Hand getaktet, der Zufall ist fest, Antworten
// folgen einer festen Regel; die Daten (daten.js, grund-de.js) sind in beiden Läufen dieselben.
// Aufruf (im Ordner apps/quizaway-app):  node pruef/sim_vergleich.js [--gegen HEAD] [--zeige]
// Rückgabe 0 = alle Fahrten gleich und nicht leer; 1 = Unterschied oder leere Fahrt.
'use strict';
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const { JSDOM, VirtualConsole } = require('jsdom');

const SEITE = path.resolve(__dirname, '..', '..', 'quizaway-reise');
const FAHRTEN = [
  { name: 'neuwied-quiz', raum: 'neuwied', modus: 'quiz', takte: 700 },
  { name: 'freiburg-quiz', raum: 'iter1', modus: 'quiz', takte: 700 },
  { name: 'neuwied-fuehrer', raum: 'neuwied', modus: 'fuehrer', takte: 700 },
  { name: 'bahn-quiz', raum: 'bahn', modus: 'quiz', takte: 500 },
  // echte Ortung: Fixe entlang der ersten Orte des Raums, 25 m/s, ein Fix je Sekunde; der Zeitgeber läuft vor jedem Fix
  { name: 'gps-neuwied', raum: 'neuwied', modus: 'quiz', gps: true, orte: 6 },
];
// dieselbe Fahrt bei stehendem Zeitgeber (gesperrter Bildschirm): nur die Fixe treiben die Seite. Kein Vorher-Nachher-
// Vergleich – vor S2 löste dabei nichts aus; verlangt wird, dass dieselben Orte kommen wie mit Zeitgeber.
const OHNE_ZEITGEBER = { name: 'gps-ohne-takt', raum: 'neuwied', modus: 'quiz', gps: true, orte: 6, ohneZeitgeber: true };
// dieselbe Fahrt im App-Zweig (seit S3): die Hülle ist nachgestellt (window.Capacitor mit nativeCallback/nativePromise),
// die Fixe kommen in der Form des Plugins. Verlangt: dieselben Orte und Karten wie im Browser-Zweig, die vereinbarten
// Einstellungen beim Start, ein Stopp am Ende der Fahrt, Umgebung „app“ im Protokoll.
const APP = { name: 'app-ortung', raum: 'neuwied', modus: 'quiz', gps: true, orte: 6, app: true };
// Sperrprobe im Modell (seit S4): im mittleren Drittel der Fahrt ist die Seite verdeckt und der Zeitgeber steht; nur die
// Fixe treiben sie. Verlangt: dieselben Fragen, und die Messung weist den verdeckten Abschnitt mit Fixen und Takten aus.
const APP_SPERRE = { name: 'app-sperre', raum: 'neuwied', modus: 'quiz', gps: true, orte: 6, app: true, sperre: true };
// Dienst läuft schon (Seite neu geladen): der erste Start meldet ALREADY_STARTED, die Seite muss stoppen und neu starten
const APP_LAEUFT = { name: 'app-laeuft-schon', raum: 'neuwied', modus: 'quiz', gps: true, orte: 6, app: true, laeuftSchon: true };
// Vorlesen in der App (seit S6): die Stimme geht über das Plugin TextToSpeech. Verlangt: Sprechaufrufe in Deutsch, je
// Auftrag der erste Satz mit Warteschlange 0 und die weiteren mit 1, und die Messung zählt jeden Satz und sein Ende.
const APP_VORLESEN = { name: 'app-vorlesen', raum: 'neuwied', modus: 'quiz', gps: true, orte: 6, app: true, vor: true };
// Aufruffolge der Ortung allein – Stimme und Benachrichtigung (S6) werden eigens geprüft
const ortung = (p) => p.huelle.aufrufe.filter((x) => x[0] === 'BackgroundGeolocation').map((x) => x[1]).join(' > ');
const rufe = (p, plugin, methode) => p.huelle.aufrufe.filter((x) => x[0] === plugin && x[1] === methode).map((x) => x[2]);

function zufall(saat) {   // mulberry32
  let a = saat >>> 0;
  return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

async function fahre(html, daten, grund, f) {
  const takte = [], fehler = [], aufrufe = [], nativ = [];
  let protokoll = null, fix = null, jetzt = 1796300000000, sicht = 'visible', gemeldet = false, gefuettert = 0;
  const vc = new VirtualConsole();
  vc.on('jsdomError', (e) => fehler.push(String(e && e.message || e)));
  const quelltext = html.replace('<script src="daten.js"></script>', '').replace('<script src="grund-de.js"></script>', '');
  if (quelltext.length !== html.length - '<script src="daten.js"></script>'.length - '<script src="grund-de.js"></script>'.length) throw new Error('Datenskripte in index.html nicht gefunden');
  const dom = new JSDOM(quelltext, {
    url: 'https://quizaway.test/', runScripts: 'dangerously', pretendToBeVisual: true, virtualConsole: vc,
    beforeParse(w) {
      w.Math.random = zufall(20261203);
      w.setInterval = (fn) => { takte.push(fn); return takte.length; };
      w.clearInterval = () => {};
      w.matchMedia = () => ({ matches: false, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} });
      Object.defineProperty(w.navigator, 'clipboard', { value: { writeText: (t) => { protokoll = t; return Promise.resolve(); } }, configurable: true });
      if (f.gps) {
        // die ganze Uhr der Seite läuft mit der nachgestellten Zeit – auch `new Date()` (Fahrtbeginn), sonst lägen die
        // Fixe vor dem Fahrtbeginn und fielen aus der nativen Spur
        const Echt = w.Date;
        w.Date = class extends Echt { constructor(...a) { if (a.length) super(...a); else super(jetzt); } static now() { return jetzt; } };
        Object.defineProperty(w.navigator, 'geolocation', { value: { watchPosition: (ok) => { if (f.app) throw new Error('App-Zweig ruft die Browser-Ortung'); fix = ok; return 1; }, clearWatch() {} }, configurable: true });
      }
      if (f.app) w.Capacitor = {
        isNativePlatform: () => true,
        nativePromise: (plugin, methode, opt) => {
          aufrufe.push([plugin, methode, opt]);
          if (methode === 'clearLocationLog') nativ.length = 0;
          return Promise.resolve(methode === 'getLocationLog' ? { entries: nativ.slice() } : {});
        },
        nativeCallback: (plugin, methode, opt, cb) => {
          aufrufe.push([plugin, methode, opt]);
          if (f.laeuftSchon && !gemeldet) { gemeldet = true; cb(null, { code: 'ALREADY_STARTED', message: 'Service already started' }); return 'rueckruf-0'; }
          fix = (p) => {
            const ort = { latitude: p.coords.latitude, longitude: p.coords.longitude, accuracy: p.coords.accuracy, altitude: null, altitudeAccuracy: null, simulated: false, bearing: null, speed: p.coords.speed, time: p.timestamp };
            nativ.push({ ...ort, id: nativ.length + 1 });   // der Dienst schreibt jede Position mit
            cb(ort);
          };
          return 'rueckruf-1';
        },
      };
      if (f.sperre) Object.defineProperty(w.document, 'visibilityState', { get: () => sicht, configurable: true });
      w.eval(daten); w.eval(grund);
    },
  });
  const d = dom.window.document, $ = (id) => d.getElementById(id);
  const klick = (el, was) => { if (!el) throw new Error('fehlt: ' + was); el.click(); };
  const sichtbar = () => { const s = [...d.querySelectorAll('section.scr')].filter((x) => !x.hidden); return s.length === 1 ? s[0].id : s.map((x) => x.id).join('+'); };

  const i = dom.window.QA_DATEN.raeume.findIndex((r) => r.id === f.raum);
  if (i < 0) throw new Error('Raum fehlt: ' + f.raum);
  klick(d.querySelector(`#modus [data-modus="${f.modus}"]`), 'Spielart');
  klick(d.querySelectorAll('#raeume button')[i], 'Raum');
  if (f.gps) {
    klick(d.querySelector('#quellen [data-quelle="gps"]'), 'Quelle GPS');
    klick(d.querySelector('#route [data-route="0"]'), 'ohne Route');
  } else {
    klick(d.querySelector('#quellen [data-quelle="sim"]'), 'Quelle Simulation');
    klick(d.querySelector('#sim-tempo [data-kmh="100"]'), 'Tempo');
    klick(d.querySelector('#sim-faktor [data-f="5"]'), 'Faktor');
  }
  klick(d.querySelector(`#vorlesen [data-vor="${f.vor ? 1 : 0}"]`), f.vor ? 'Vorlesen an' : 'Vorlesen aus');
  klick($('starten'), 'Starten');

  let fragen = 0;
  const handle = () => {
    for (let n = 0; n < 6; n++) {
      const s = sichtbar();
      if (s === 's-frage') {
        const opts = [...d.querySelectorAll('#f-opts .opt')];
        if (!opts.length) return;
        const auf = $('f-aufloesen');
        if (auf && !auf.hidden && auf.offsetParent !== undefined && d.querySelector('#f-opts .opt[aria-pressed="true"]')) { auf.click(); continue; }
        opts[fragen++ % opts.length].click();
      } else if (s === 's-leiter') { klick($('l-raus'), 'Leiter verlassen'); fragen++;
      } else if (s === 's-aufl') { klick($('a-zu'), 'Auflösung schließen');
      } else return;
    }
  };
  if (f.gps) {
    for (let n = 0; n < 5 && !fix; n++) await new Promise((r) => setTimeout(r, 0));   // App-Zweig: der Dienst startet erst nach der Freigabe-Abfrage
    if (!fix) throw new Error(f.name + ': die Seite hat keine Ortung angefordert');
    const orte = dom.window.QA_DATEN.raeume[i].orte.slice(0, f.orte), V = 25;
    const m = (a, b) => Math.hypot((b.lat - a.lat) * 111320, (b.lon - a.lon) * 111320 * Math.cos(a.lat * Math.PI / 180));
    // 3 km Anlauf vor dem ersten Ort, damit die Fahrtrichtung steht
    const weg = [{ lat: orte[0].lat - (orte[1].lat - orte[0].lat) * 3000 / m(orte[0], orte[1]), lon: orte[0].lon - (orte[1].lon - orte[0].lon) * 3000 / m(orte[0], orte[1]) }, ...orte];
    const schritte = weg.slice(0, -1).reduce((sum, a, k) => sum + Math.max(1, Math.round(m(a, weg[k + 1]) / V)), 0);
    const melde = (zustand) => { sicht = zustand; d.dispatchEvent(new dom.window.Event('visibilitychange')); };
    for (let k = 0; k + 1 < weg.length; k++) {
      const a = weg[k], b = weg[k + 1], n = Math.max(1, Math.round(m(a, b) / V));
      for (let s = 0; s < n; s++) {
        jetzt += 1000;
        if (f.sperre && gefuettert === Math.floor(schritte / 3)) melde('hidden');
        if (f.sperre && gefuettert === Math.floor(2 * schritte / 3)) melde('visible');
        gefuettert++;
        if (!f.ohneZeitgeber && sicht === 'visible') takte.forEach((fn) => fn());
        fix({ coords: { latitude: a.lat + (b.lat - a.lat) * s / n, longitude: a.lon + (b.lon - a.lon) * s / n, accuracy: 8, speed: V }, timestamp: jetzt });
        handle();
        if (f.app) await new Promise((r) => setTimeout(r, 0));   // die Antworten der nachgestellten Hülle ankommen lassen
      }
    }
  } else for (let t = 0; t < f.takte && sichtbar() !== 's-ende'; t++) { takte.forEach((fn) => fn()); handle(); }
  handle();
  if (sichtbar() === 's-karte') klick($('k-ende'), 'Fahrt beenden');
  if (sichtbar() !== 's-ende') throw new Error(f.name + ': Fahrt endet nicht auf dem Endbildschirm, sondern auf ' + sichtbar());
  klick($('e-protokoll'), 'Protokoll');
  await new Promise((r) => setTimeout(r, 0));
  dom.window.close();
  if (!protokoll) throw new Error(f.name + ': kein Protokoll');
  if (fehler.length) throw new Error(f.name + ': Skriptfehler in der Seite – ' + fehler[0]);
  const p = JSON.parse(protokoll);
  const umgebung = p.umgebung;
  delete p.start; delete p.ende;
  delete p.build; delete p.umgebung;   // seit S2 im Protokoll; Fassungen davor haben die Felder nicht
  const messung = p.messung, nativeSpur = p.native_spur;
  delete p.messung; delete p.native_spur;   // seit S4
  Object.defineProperty(p, 'huelle', { value: { aufrufe, umgebung, messung, nativeSpur, gefuettert }, enumerable: false });   // nicht Teil des Vergleichs
  for (const e of p.ereignisse) delete e.zeit;
  for (const e of p.fragen) { delete e.zeit; delete e.sekunden; }
  return p;
}

(async () => {
  const gegen = process.argv.includes('--gegen') ? process.argv[process.argv.indexOf('--gegen') + 1] : 'HEAD';
  const daten = fs.readFileSync(path.join(SEITE, 'daten.js'), 'utf8'), grund = fs.readFileSync(path.join(SEITE, 'grund-de.js'), 'utf8');
  const neu = fs.readFileSync(path.join(SEITE, 'index.html'), 'utf8');
  const alt = execFileSync('git', ['show', gegen + ':apps/quizaway-reise/index.html'], { cwd: SEITE, maxBuffer: 64 * 1024 * 1024 }).toString('utf8');
  console.log(`Vergleich Arbeitsstand gegen ${gegen}` + (alt === neu ? ' (index.html ist unverändert)' : ''));
  let schlecht = 0;
  for (const f of FAHRTEN) {
    try {
      const a = await fahre(alt, daten, grund, f), b = await fahre(neu, daten, grund, f);
      const ja = JSON.stringify(a), jb = JSON.stringify(b);
      const leer = !b.fragen.length || !b.fenster_je_ort.length;
      const gleich = ja === jb;
      if (!gleich || leer) schlecht++;
      console.log(`${gleich && !leer ? 'gleich ' : 'FEHLER '} ${f.name.padEnd(16)} Orte ${String(b.fenster_je_ort.length).padStart(3)} · Fragen ${String(b.fragen.length).padStart(3)} · Ereignisse ${String(b.ereignisse.length).padStart(3)}`
        + (leer ? ' · leere Fahrt' : '') + (gleich ? '' : ' · Protokolle verschieden'));
      if (!gleich) {
        const za = JSON.stringify(a, null, 1).split('\n'), zb = JSON.stringify(b, null, 1).split('\n');
        const k = za.findIndex((z, n) => z !== zb[n]);
        console.log(`        erste Abweichung in Zeile ${k + 1}:\n        vorher:  ${(za[k] || '').trim()}\n        nachher: ${(zb[k] || '').trim()}`);
      }
      if (process.argv.includes('--zeige')) console.log(JSON.stringify(b.fragen.map((x) => [x.ort, x.karte, x.status, x.wie, x.fahrzeit])));
    } catch (e) { schlecht++; console.log(`FEHLER  ${f.name.padEnd(16)} ${e.message}`); }
  }
  // App-Zweig: nachgestellte Hülle, dieselbe Strecke
  try {
    const browser = await fahre(neu, daten, grund, FAHRTEN.find((x) => x.name === 'gps-neuwied')), app = await fahre(neu, daten, grund, APP);
    const liste = (p) => JSON.stringify(p.fragen.map((x) => [x.ort, x.karte, x.fahrzeit]));
    const start = app.huelle.aufrufe.find((x) => x[1] === 'start'), o = (start && start[2]) || {};
    const folge = ortung(app);
    const maengel = [];
    // S6: Kanal einmal beim Start; ohne Sperre keine Benachrichtigung, ohne Vorlesen kein Sprechaufruf
    const kanal = rufe(app, 'LocalNotifications', 'createChannel');
    if (kanal.length !== 1 || kanal[0].id !== 'ort-in-sicht' || kanal[0].importance !== 4 || kanal[0].vibration !== true || kanal[0].visibility !== 1) maengel.push('Kanal: ' + JSON.stringify(kanal));
    if (rufe(app, 'LocalNotifications', 'schedule').length) maengel.push('Benachrichtigung trotz sichtbarer Seite');
    if (rufe(app, 'TextToSpeech', 'speak').length) maengel.push('Sprechaufruf trotz „Vorlesen aus“');
    if (browser.huelle.aufrufe.length) maengel.push('Browser-Zweig ruft die Hülle');
    if (liste(browser) !== liste(app) || !app.fragen.length) maengel.push('Fragen weichen vom Browser-Zweig ab');
    if (folge !== 'clearLocationLog > requestPermissions > start > stop > getLocationLog') maengel.push('Aufruffolge: ' + folge);
    const ms = app.huelle.messung, ns = app.huelle.nativeSpur, n = app.huelle.gefuettert;
    if (!ms || ms.fixe !== n || ms.minuten.reduce((s, x) => s + (x ? x.fixe : 0), 0) !== n) maengel.push(`Messung zählt ${ms && ms.fixe} Fixe, gefüttert ${n}`);
    if (!ms || ms.takte < n - 1 || ms.takt_luecken.length || ms.fix_luecken.length) maengel.push(`Messung: Takte ${ms && ms.takte}, Taktlücken ${ms && ms.takt_luecken.length}, Fixlücken ${ms && ms.fix_luecken.length}`);
    if (!ms || ms.hinweise.length < 1 || ms.verdeckt.length) maengel.push('Messung: Hinweise oder verdeckte Abschnitte stimmen nicht');
    if (!ns || ns.length !== n) maengel.push(`native Spur ${ns && ns.length} Einträge, gefüttert ${n}`);
    if (browser.huelle.messung === undefined || browser.huelle.nativeSpur !== null) maengel.push('Browser-Zweig: Messung fehlt oder native Spur ist nicht leer');
    if (!start || start[0] !== 'BackgroundGeolocation') maengel.push('falsches Plugin');
    if (!(o.distanceFilter === 0 && o.stale === false && o.networkFallback === true && o.locationLog === true && o.backgroundMessage)) maengel.push('Einstellungen: ' + JSON.stringify(o));
    if (app.huelle.umgebung !== 'app') maengel.push('Umgebung im Protokoll: ' + app.huelle.umgebung);
    if (browser.huelle.umgebung !== 'browser') maengel.push('Browser-Zweig meldet Umgebung ' + browser.huelle.umgebung);
    if (maengel.length) schlecht++;
    console.log(`${maengel.length ? 'FEHLER ' : 'gleich '} ${APP.name.padEnd(16)} Fragen ${app.fragen.length} in der App gegen ${browser.fragen.length} im Browser · ${folge}` + (maengel.length ? '\n        ' + maengel.join('\n        ') : ''));
  } catch (e) { schlecht++; console.log(`FEHLER  ${APP.name.padEnd(16)} ${e.message}`); }
  // Sperrprobe im Modell und Neuanmeldung bei laufendem Dienst
  try {
    const frei = await fahre(neu, daten, grund, APP), zu = await fahre(neu, daten, grund, APP_SPERRE), schon = await fahre(neu, daten, grund, APP_LAEUFT);
    const liste = (p) => JSON.stringify(p.fragen.map((x) => [x.ort, x.karte]));
    const ms = zu.huelle.messung, v = (ms && ms.verdeckt[0]) || {}, n = zu.huelle.gefuettert, drittel = Math.floor(2 * n / 3) - Math.floor(n / 3);
    const m1 = [];
    if (liste(frei) !== liste(zu)) m1.push('Fragen weichen von der Fahrt ohne Sperre ab');
    if (!ms || ms.verdeckt.length !== 1 || v.fixe !== drittel || v.takte < drittel - 1) m1.push(`verdeckter Abschnitt: ${JSON.stringify(ms && ms.verdeckt)} (erwartet ${drittel} Fixe)`);
    if (ms && (ms.takt_luecken.length || ms.fixe !== n)) m1.push(`Taktlücken ${ms.takt_luecken.length}, Fixe ${ms.fixe} von ${n}`);
    if (ms && ms.app.map((x) => x.art).join(',') !== 'verdeckt,sichtbar') m1.push('App-Ereignisse: ' + ms.app.map((x) => x.art).join(','));
    // S6: je Hinweis bei verdeckter Seite eine Benachrichtigung mit Ortsnamen, das Ergebnis steht in der Messung;
    // wird die Seite wieder sichtbar, räumt sie die Meldung weg
    const meld = rufe(zu, 'LocalNotifications', 'schedule').map((x) => x.notifications[0]);
    if (meld.length !== v.hinweise || !meld.length || meld.some((x) => x.id !== 1 || x.channelId !== 'ort-in-sicht' || x.title !== 'Ort in Sicht' || x.isExactNotification !== false || !x.body || x.body === 'QuizAway')) m1.push(`Benachrichtigungen ${meld.length} bei ${v.hinweise} verdeckten Hinweisen: ${JSON.stringify(meld.slice(0, 2))}`);
    if (ms && (ms.hinweise.filter((x) => x.verdeckt && x.meldung === 'ok').length !== v.hinweise || ms.hinweise.some((x) => !x.verdeckt && x.meldung))) m1.push('Messung: Ergebnis der Benachrichtigung fehlt oder steht bei sichtbaren Hinweisen');
    // vor jeder Benachrichtigung wird die alte weggeräumt (sonst bliebe die neue stumm), dazu einmal nach der Sperre
    const folgeM = zu.huelle.aufrufe.filter((x) => x[0] === 'LocalNotifications' && x[1] !== 'createChannel').map((x) => x[1] === 'schedule' ? 'S' : 'R').join('');
    // (zwei Hinweise im selben Augenblick – Ort unterbricht Ort – ergeben RRSS; verlangt ist: nie ein Absetzen ohne Wegräumen davor)
    const zaehl = (z) => folgeM.split(z).length - 1;
    let offenR = 0; const ohneR = [...folgeM].some((z) => { offenR += z === 'R' ? 1 : -1; return offenR < 0; });
    if (zaehl('S') !== v.hinweise || zaehl('R') !== v.hinweise + 1 || ohneR || !folgeM.endsWith('R')) m1.push('Folge Wegräumen/Absetzen: ' + folgeM);
    if (m1.length) schlecht++;
    // --muster <Datei>: das Protokoll dieser Modellfahrt ablegen, als Futter für scripts/check/quizaway_sperrprobe_auswerten.py
    if (process.argv.includes('--muster')) fs.writeFileSync(process.argv[process.argv.indexOf('--muster') + 1], JSON.stringify({ ...zu, messung: ms, native_spur: zu.huelle.nativeSpur, umgebung: 'app', build: 0 }, null, 1));
    console.log(`${m1.length ? 'FEHLER ' : 'gleich '} ${APP_SPERRE.name.padEnd(16)} verdeckt ${v.fixe} Fixe, ${v.takte} Takte, ${v.hinweise} Hinweise, ${meld.length} Benachrichtigungen · Fragen ${zu.fragen.length}` + (m1.length ? '\n        ' + m1.join('\n        ') : ''));
    const folge = ortung(schon), m2 = [];
    if (folge !== 'clearLocationLog > requestPermissions > start > stop > start > stop > getLocationLog') m2.push('Aufruffolge: ' + folge);
    if (liste(frei) !== liste(schon)) m2.push('Fragen weichen ab');
    if (m2.length) schlecht++;
    console.log(`${m2.length ? 'FEHLER ' : 'gleich '} ${APP_LAEUFT.name.padEnd(16)} Fragen ${schon.fragen.length} · ${folge}` + (m2.length ? '\n        ' + m2.join('\n        ') : ''));
  } catch (e) { schlecht++; console.log(`FEHLER  app-sperre/laeuft ${e.message}`); }
  // Vorlesen in der App (S6)
  try {
    const vor = await fahre(neu, daten, grund, APP_VORLESEN), spr = rufe(vor, 'TextToSpeech', 'speak'), st = (vor.huelle.messung || {}).stimme || {}, m3 = [];
    const erste = spr.filter((x) => x.queueStrategy === 0).length;
    if (!vor.fragen.length) m3.push('keine Fragen');
    if (spr.length < vor.fragen.length || spr.some((x) => x.lang !== 'de-DE' || !x.text || (x.queueStrategy !== 0 && x.queueStrategy !== 1))) m3.push(`Sprechaufrufe ${spr.length} bei ${vor.fragen.length} Fragen`);
    if (erste < vor.fragen.length || erste === spr.length) m3.push(`Warteschlange: ${erste} erste Sätze von ${spr.length}`);
    if (st.saetze !== spr.length || st.fertig !== spr.length || st.fehler) m3.push(`Messung der Stimme ${JSON.stringify(st)} bei ${spr.length} Aufrufen`);
    if (vor.huelle.aufrufe.some((x) => x[0] === 'TextToSpeech' && x[1] !== 'speak' && x[1] !== 'stop')) m3.push('unbekannter Aufruf der Stimme');
    if (m3.length) schlecht++;
    console.log(`${m3.length ? 'FEHLER ' : 'gleich '} ${APP_VORLESEN.name.padEnd(16)} Fragen ${vor.fragen.length} · ${spr.length} Sätze gesprochen in ${erste} Aufträgen · Abbrüche ${rufe(vor, 'TextToSpeech', 'stop').length}` + (m3.length ? '\n        ' + m3.join('\n        ') : ''));
  } catch (e) { schlecht++; console.log(`FEHLER  ${APP_VORLESEN.name.padEnd(16)} ${e.message}`); }
  // Zeitgeber steht: Arbeitsstand muss dieselben Orte und Karten bringen wie mit Zeitgeber
  try {
    const mit = await fahre(neu, daten, grund, FAHRTEN.find((x) => x.name === 'gps-neuwied')), ohne = await fahre(neu, daten, grund, OHNE_ZEITGEBER);
    const liste = (p) => JSON.stringify(p.fragen.map((x) => [x.ort, x.karte]));
    const gut = ohne.fragen.length > 0 && liste(mit) === liste(ohne);
    if (!gut) schlecht++;
    console.log(`${gut ? 'gleich ' : 'FEHLER '} ${OHNE_ZEITGEBER.name.padEnd(16)} Fragen ${ohne.fragen.length} ohne Zeitgeber gegen ${mit.fragen.length} mit Zeitgeber` + (gut ? '' : ' · Orte oder Karten weichen ab'));
    let vor = -1; try { vor = (await fahre(alt, daten, grund, OHNE_ZEITGEBER)).fragen.length; } catch (e) { vor = 'Fehler: ' + e.message; }
    console.log(`        zum Vergleich ${gegen} ohne Zeitgeber: Fragen ${vor}`);
  } catch (e) { schlecht++; console.log(`FEHLER  ${OHNE_ZEITGEBER.name.padEnd(16)} ${e.message}`); }
  process.exit(schlecht ? 1 : 0);
})();
