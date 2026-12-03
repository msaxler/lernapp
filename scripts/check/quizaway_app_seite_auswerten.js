// Führt Ausdrücke in der laufenden Seite der App aus (Chrome-DevTools-Protokoll über adb forward tcp:9333).
// Aufruf: node scripts/check/quizaway_app_seite_auswerten.js <schritte.json>  – Liste aus { name, js } oder { name, warte: Sekunden }
'use strict';
const fs = require('fs');
(async () => {
  const schritte = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const ziele = await (await fetch('http://127.0.0.1:9333/json')).json();
  const seite = ziele.find((z) => z.type === 'page');
  if (!seite) throw new Error('keine Seite: ' + JSON.stringify(ziele));
  const ws = new WebSocket(seite.webSocketDebuggerUrl);
  await new Promise((ok, nein) => { ws.onopen = ok; ws.onerror = () => nein(new Error('WebSocket')); });
  let nr = 0; const offen = new Map();
  ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && offen.has(d.id)) { offen.get(d.id)(d); offen.delete(d.id); } };
  const rufe = (js) => new Promise((ok) => { const id = ++nr; offen.set(id, ok); ws.send(JSON.stringify({ id, method: 'Runtime.evaluate', params: { expression: js, awaitPromise: true, returnByValue: true } })); });
  for (const s of schritte) {
    if (s.warte) { await new Promise((r) => setTimeout(r, s.warte * 1000)); console.log(`-- ${s.name}: ${s.warte} s gewartet`); continue; }
    const t0 = Date.now();
    const a = await Promise.race([rufe(s.js), new Promise((r) => setTimeout(() => r({ zeit: true }), (s.frist || 30) * 1000))]);
    const dauer = ((Date.now() - t0) / 1000).toFixed(1);
    if (a.zeit) console.log(`${s.name}: KEINE ANTWORT nach ${dauer} s`);
    else if (a.result && a.result.exceptionDetails) console.log(`${s.name}: FEHLER ${JSON.stringify(a.result.exceptionDetails.exception || a.result.exceptionDetails.text)} (${dauer} s)`);
    else console.log(`${s.name}: ${JSON.stringify(a.result && a.result.result && a.result.result.value)} (${dauer} s)`);
  }
  ws.close();
})().catch((e) => { console.log('ABBRUCH ' + e.message); process.exit(1); });
