// Dependency-free tests: loads app.js in a sandbox with a stub DOM and checks the analyzer.
const vm = require('vm'), fs = require('fs'), path = require('path');
const stub = () => new Proxy(function () {}, {
  get: (t, k) => (k === 'classList' ? { add() {}, remove() {}, toggle() {} } : k === 'style' ? {} : k === 'matches' ? () => false : stub()),
  set: () => true, apply: () => stub()
});
const ctx = { URL: {}, Blob: function(){}, fetch: async()=>{}, document: { getElementById: stub, addEventListener() {}, querySelectorAll: () => [], createElement: stub, body: stub() }, navigator: {}, setTimeout, console };
vm.createContext(ctx);
for (const f of ['patterns.js','engine.js','app.js']) vm.runInContext(fs.readFileSync(path.join(__dirname, '..', f), 'utf8').replace(/^if\(typeof module.*$/m,''), ctx);
const run = (t) => { ctx.__t = t; return vm.runInContext('analyze(__t);({F:F.map(f=>({d:f.dim,s:f.status,q:f.quote})),Q:Q.map(q=>q.dim),score:readiness(),src})', ctx); };
const has = (r, d, s) => r.F.some(f => f.d === d && f.s === s);
let pass = 0, fail = 0;
const ok = (name, cond) => { cond ? pass++ : fail++; console.log((cond ? '  ok  ' : ' FAIL ') + name); };

console.log('Vague one-liner');
let r = run('Build a modern website quickly');
ok('"modern" is Unclear (look & feel)', has(r, 'design', 'unclear'));
ok('"quickly" is Unclear (deadline)', has(r, 'deadline', 'unclear'));
ok('pages are Missing', has(r, 'scope', 'missing'));
ok('budget is Missing', has(r, 'budget', 'missing'));
ok('readiness is low (< 20%)', r.score < 20);

console.log('Detailed request');
r = run('Hi! I run a bakery in Pune. We need a 5-page website (home, menu, about, gallery, contact) with online ordering and a contact form, ready by 20 March. I’ll send the photos and logo, you write the copy. Budget around ₹40,000. Something clean, like ruchi.in. WordPress is fine. 2 rounds of revisions.');
ok('page count Confirmed', has(r, 'scope', 'confirmed'));
ok('deadline date Confirmed', has(r, 'deadline', 'confirmed'));
ok('budget Confirmed', has(r, 'budget', 'confirmed'));
ok('content responsibility Confirmed', has(r, 'content', 'confirmed'));
ok('platform Confirmed', has(r, 'platform', 'confirmed'));
ok('revisions Confirmed', has(r, 'revisions', 'confirmed'));
ok('definition of done still Missing', has(r, 'done', 'missing'));
ok('readiness is much higher than the one-liner', r.score > 55);

console.log('Messy chat');
r = run('hey can u build me an app like uber for dog walkers?? needs to be simple n fast, i have some designs somewhere, launch asap. budget is tight. maybe also a website later etc');
ok('"like uber" flagged as an unclear reference', r.F.some(f => f.d === 'design' && f.s === 'unclear' && /uber/i.test(f.q)));
ok('"asap" is Unclear', r.F.some(f => f.d === 'deadline' && /asap/i.test(f.q)));
ok('"budget is tight" is Unclear', has(r, 'budget', 'unclear'));
ok('"etc" flagged', r.F.some(f => f.d === 'other' && /etc/i.test(f.q)));

console.log('Safety properties');
for (const t of ['Build a modern website quickly', 'I need 3 pages by Friday for $500, you provide nothing', '']) {
  r = run(t || ' ');
  ok('every quote appears verbatim in the request: "' + t.slice(0, 30) + '"', r.F.filter(f => f.q).every(f => r.src.includes(f.q)));
}
r = run('<script>alert(1)</script> website');
ok('HTML in input is only ever treated as text (esc() escapes <)', vm.runInContext('esc("<b>")', ctx) === '&lt;b&gt;');
console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
