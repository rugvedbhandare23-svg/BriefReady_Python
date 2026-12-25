// Compares the JavaScript engine with output recorded from the original Python engine.
const fs = require('fs'), path = require('path'), E = require('../engine.js');
const fx = JSON.parse(fs.readFileSync(path.join(__dirname, 'python-parity.json'), 'utf8'));
let bad = 0;
const eq = (n, a, b) => { const ok = JSON.stringify(a) === JSON.stringify(b); if (!ok) { bad++; console.log(' FAIL ' + n + '\n   js: ' + JSON.stringify(a) + '\n   py: ' + JSON.stringify(b)); } else console.log('  ok  ' + n); };
fx.forEach((c, i) => {
  E.analyze(c.text); const s = E.state(), t = c.text.slice(0, 28);
  eq(`#${i} findings (${t})`, s.F.map(f => [f.dim, f.status, f.quote, f.idx]), c.findings);
  eq(`#${i} questions`, s.Q.map(q => [q.dim, q.text, q.w]), c.questions);
  eq(`#${i} readiness`, E.readiness(), c.ready); eq(`#${i} type`, s.typ, c.type);
  eq(`#${i} answer sheet`, E.sheetTxt(), c.sheet); eq(`#${i} brief`, E.briefMd(), c.brief);
});
const dsPath = path.join(__dirname, 'labelled.json');
if (fs.existsSync(dsPath)) { const r = E.evaluate(JSON.parse(fs.readFileSync(dsPath, 'utf8'))); console.log(`benchmark: ${r.correct}/${r.total} (${r.accuracy.toFixed(1)}%), invented quotes: ${r.provBad}`); if (r.provBad) bad++; }
console.log(bad ? `\n${bad} mismatches` : '\nJS engine matches the Python engine'); process.exit(bad ? 1 : 0);
