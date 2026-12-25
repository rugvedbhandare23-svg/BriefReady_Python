/* BriefReady rule engine: JavaScript port of engine.py (patterns come from patterns.js). */
const PAT_ = typeof PAT !== 'undefined' ? PAT : require('./patterns.js');
const rx = (s) => new RegExp(s, 'gi');
const D = {}, CORE = [];
for (const k in PAT_.D) { const d = { ...PAT_.D[k] }; if (d.c) d.c = rx(d.c); if (d.v) d.v = rx(d.v); D[k] = d; if (k !== 'other') CORE.push(k); }
const FE = PAT_.FE, H = PAT_.H.map(h => ({ ...h, re: rx(h.re) }));
const VO = rx(PAT_.VO), PT = rx(PAT_.PT);
const VQ = {
  scope: t => `“${t}” is a range, not a fixed count. How many pages or screens should be in scope?`,
  content: t => `You mention “${t}”. Who supplies it, in what form, and by when?`,
  deadline: t => `What exact date does this need to be finished by? “${t}” isn’t a date.`,
  budget: t => `What is the budget as a number or range? “${t}” can’t be quoted against.`,
  design: t => /^(like|similar|inspired)/i.test(t) ? `“${t}” is a reference. Which parts should be copied: look, features or flow?` : `“${t}” means different things to different people. Can you share two or three sites you like, or your brand colours?`,
  hosting: t => `You mention “${t}”. Who sets it up and who pays?`
};
const HQ = t => `“${t}” is approximate. How many exact pages or screens do you need?`;
const SAMPLES = [
  ['One-liner', 'Build a modern website quickly'],
  ['Detailed', 'Hi! I run a bakery in Pune. We need a 5-page website (home, menu, about, gallery, contact) with online ordering and a contact form, ready by 20 March. I’ll send the photos and logo, you write the copy. Budget around ₹40,000. Something clean, like ruchi.in. WordPress is fine. 2 rounds of revisions.'],
  ['Messy chat', 'hey can u build me an app like uber for dog walkers?? needs to be simple n fast, i have some designs somewhere, launch asap. budget is tight. maybe also a website later etc'],
  ['Hinglish', 'ASAP bhai ek landing page chahiye next week tak. 20k ke around budget hai. Kuch aisa banana jo mast aur simple lage. Photo aur logo main bhej dunga, copy tum likh dena. Domain mere paas hai.']
];
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#x27;' }[c]));
let src = '', F = [], Q = [], ans = {}, ed = {}, typ = 'Project';

function analyze(text) {
  src = text; F = []; ans = {}; ed = {}; typ = 'Project'; let n = 0;
  const add = (dim, status, raw, idx, label = '', q = '') => {
    const quote = raw.trim().replace(/[.,;:]+$/, '').slice(0, 90);
    let start = idx;
    if (idx != null) {
      start = idx + raw.length - raw.trimStart().length;
      for (const f of F) if (f.idx != null && start < f.idx + f.quote.length && f.idx < start + quote.length) return false;
    }
    F.push({ id: 'f' + (++n), dim, status, quote: status === 'missing' ? '' : quote, idx: start, label: label || D[dim].l, q });
    return true;
  };
  for (const k of CORE) {
    const d = D[k]; let found = false, unc = false;
    const hc = H.filter(h => h.d === k && h.s === 'confirmed'), hu = H.filter(h => h.d === k && h.s === 'unclear');
    const uncl = (re, hq) => { for (const m of text.matchAll(re)) if (add(k, 'unclear', m[0], m.index, '', (hq ? HQ : VQ[k])(m[0].trim()))) unc = true; };
    if (k === 'scope') { for (const h of hu) uncl(h.re, h.hq); if (d.v) uncl(d.v); }
    if (d.f) for (const [pat, lb] of FE) { const m = text.match(new RegExp('\\b(?:' + pat + ')\\b', 'i')); if (m) { add(k, 'confirmed', m[0], m.index, lb); found = true; } }
    if (d.c) for (const m of text.matchAll(d.c)) if (add(k, 'confirmed', m[0], m.index)) found = true;
    for (const h of hc) for (const m of text.matchAll(h.re)) if (add(k, 'confirmed', m[0], m.index)) found = true;
    if (k !== 'scope' && !(d.sv && found)) { if (d.v) uncl(d.v); for (const h of hu) uncl(h.re, h.hq); }
    if (!found && !unc) add(k, 'missing', '', null, '', d.q);
  }
  let oc = 0;
  const other = re => { for (const m of text.matchAll(re)) { if (oc >= 6) break; if (add('other', 'unclear', m[0], m.index, '', `What exactly does “${m[0].trim()}” include? Please list the items.`)) oc++; } };
  other(VO); for (const h of H) if (h.d === 'other') other(h.re);
  const mt = text.match(PT); if (mt) typ = mt[0][0].toUpperCase() + mt[0].slice(1).toLowerCase();
  const seen = new Set(); let qs = [];
  for (const f of F) {
    if (f.status === 'confirmed') continue;
    const t = f.status === 'missing' ? D[f.dim].q : f.q; if (seen.has(t)) continue; seen.add(t);
    qs.push({ id: 'q' + qs.length, dim: f.dim, text: t, quote: f.quote, why: f.status === 'missing' ? D[f.dim].r : '', w: D[f.dim].w, ms: f.status === 'missing' ? 1 : 0 });
  }
  qs.sort((a, b) => b.w - a.w || b.ms - a.ms); Q = qs.slice(0, 8); Q.forEach((q, i) => q.id = 'q' + i);
}
const dimQ = k => Q.filter(q => q.dim === k), dimAns = k => dimQ(k).filter(q => (ans[q.id] || '').trim());
function dimScore(k) {
  const fs = F.filter(f => f.dim === k), conf = fs.some(f => f.status === 'confirmed'), unc = fs.some(f => f.status === 'unclear'), qs = dimQ(k), a = dimAns(k);
  if (qs.length && a.length === qs.length) return 1;
  let b = conf && !unc ? 1 : conf ? .6 : unc ? .25 : 0; if (a.length) b = Math.max(b, .6); return b;
}
function readiness() { const tot = CORE.reduce((s, k) => s + D[k].w, 0), got = CORE.reduce((s, k) => s + D[k].w * dimScore(k), 0); return tot ? Math.round(got / tot * 100) : 0; }
const verdict = p => p < 50 ? 'Not ready to quote. Key decisions are open.' : p < 80 ? 'Quote with caveats. A few decisions are still open.' : 'Ready to quote.';
function val(k) {
  const parts = [...new Set(F.filter(f => f.dim === k && f.status === 'confirmed').map(f => '“' + f.quote + '”'))];
  const a = dimAns(k).map(q => ans[q.id].trim() + ' (client answer)'), all = [...parts, ...a];
  const hint = F.filter(f => f.dim === k && f.status === 'unclear').map(f => '“' + f.quote + '”');
  return { text: all.length ? all.join('; ') : 'To be confirmed', ok: all.length > 0, hint: hint.length && !a.length ? 'Request says ' + hint.join(', ') + ', which is not specific enough.' : '' };
}
const fv = k => ed['f:' + k] ?? val(k).text;
function checklist() {
  const L = [], fc = F.filter(f => f.dim === 'features' && f.status === 'confirmed');
  for (const f of fc) L.push(`- [ ] ${f.label}: “${f.quote}”`);
  for (const k of ['scope', 'platform', 'content', 'deadline', 'design', 'revisions']) { const v = val(k); L.push(v.ok ? `- [ ] ${D[k].l}: ${v.text}` : `- [ ] To be confirmed: ${D[k].l.toLowerCase()}`); }
  if (!fc.length) L.push('- [ ] To be confirmed: features');
  const v = val('done'); L.push(v.ok ? `- [ ] Done when: ${v.text}` : '- [ ] To be confirmed: definition of done'); return L.join('\n');
}
const clv = () => ed.cl ?? checklist();
const briefMd = () => `# Project brief: ${typ}\n\nDraft from the client’s pasted request. Items marked To be confirmed have not been agreed.\n\n## Details\n${CORE.map(k => `- **${D[k].l}:** ${fv(k)}`).join('\n')}\n\n## Deliverables checklist\n${clv()}\n\n## Original request\n${src.split(/\r\n|\r|\n/).map(l => '> ' + l).join('\n')}\n`;
const questionsMessage = () => `Hi, thanks for sending this over. Before I start, I need to confirm a few things so we both expect the same result:\n\n${Q.map((q, i) => `${i + 1}. ${q.text}`).join('\n')}\n\nOnce I have these I can send a clear scope and quote.`;
const prio = q => q.w >= 4 ? 'High' : q.w >= 3 ? 'Medium' : 'Low';
function sheetTxt() {
  const L = [`BRIEFREADY — QUESTIONS FOR YOUR ${typ.toUpperCase()}`, '='.repeat(54), 'Please reply right after each A# line (leave unsure items blank).', ''];
  Q.forEach((q, i) => { L.push(`Q${i + 1} [${prio(q)}]: ${q.text}`); if (q.quote) L.push(`   (You wrote: “${q.quote}”)`); else if (q.why) L.push(`   (Why it matters: ${q.why})`); L.push(`A${i + 1}: `, ''); });
  return L.join('\n');
}
function sheetHtml() {
  const rows = Q.map((q, i) => `<div class="item"><label for="a${i + 1}">${i + 1}. ${esc(q.text)} <b>${prio(q)}</b></label><div class="note">${q.quote ? 'You wrote: “' + esc(q.quote) + '”' : esc(q.why)}</div><textarea id="a${i + 1}" data-i="${i + 1}" data-q="${esc(q.text)}" rows="2" placeholder="Type your answer here…"></textarea></div>`).join('');
  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Project questions: ${esc(typ)}</title><style>body{margin:0;background:#eef1f5;color:#16202e;font:16px/1.5 system-ui,sans-serif}.w{max-width:720px;margin:0 auto;padding:24px 16px}h1{font:600 28px Georgia,serif}.item{background:#fff;border:1px solid #d6dce5;border-radius:8px;padding:12px;margin:10px 0}label{font-weight:600}.note{color:#5b687a;font-size:14px;margin:4px 0 8px}textarea{width:100%;font:inherit;padding:8px;border:1px solid #d6dce5;border-radius:8px}button{font:600 14px system-ui;padding:10px 16px;border-radius:8px;border:0;background:#1f3a5f;color:#fff;cursor:pointer}@media print{button{display:none}}</style></head><body><div class="w"><h1>Questions for your ${esc(typ.toLowerCase())}</h1><p>Fill in what you know (leave anything unsure blank), then click <b>Copy my answers</b> and paste the reply back in chat or email.</p>${rows}<button id="b">Copy my answers</button> <span id="m" role="status"></span></div><script>document.getElementById('b').onclick=async()=>{const L=[];document.querySelectorAll('textarea').forEach(t=>{const v=t.value.trim();if(v)L.push('Q'+t.dataset.i+': '+t.dataset.q+'\\nA'+t.dataset.i+': '+v)});const x=L.join('\\n\\n'),m=document.getElementById('m');if(!x){m.textContent='Fill in at least one answer first.';return}try{await navigator.clipboard.writeText(x);m.textContent='Copied! Paste it back into chat.'}catch(e){m.textContent='Copy blocked: select and copy manually.';prompt('Copy:',x)}}<\/script></body></html>`;
}
function parseAnswers(raw) {
  const t = (raw || '').replace(/\r\n/g, '\n').trim(); if (!t || !Q.length) return 0; let n = 0;
  const run = (re) => { for (const m of t.matchAll(re)) { const i = parseInt(m[1]) - 1, v = m[2].trim(); if (i >= 0 && i < Q.length && v) { ans[Q[i].id] = v; n++; } } };
  if (/(?:^|\n)\s*A\s*\d+\s*[:.)]/i.test(t)) run(/(?:^|\n)\s*A\s*(\d+)\s*[:.)]\s*([\s\S]*?)(?=(?:\n\s*(?:Q|A)\s*\d+\s*[:.)])|$)/gi); else run(/(?:^|\n)\s*(\d+)\s*[.):]\s*([\s\S]*?)(?=(?:\n\s*\d+\s*[.):])|$)/g);
  if (n) delete ed.cl; return n;
}
const predStatus = k => F.some(f => f.dim === k && f.status === 'confirmed') ? 'confirmed' : F.some(f => f.dim === k && f.status === 'unclear') ? 'unclear' : 'missing';
function evaluate(ds) {
  const S = ['confirmed', 'unclear', 'missing'], conf = {}, byCat = {}, byDim = {}; let total = 0, ok = 0, provBad = 0;
  S.forEach(e => { conf[e] = { confirmed: 0, unclear: 0, missing: 0 }; }); CORE.forEach(d => byDim[d] = { ok: 0, n: 0 });
  for (const it of ds) {
    analyze(it.text); provBad += F.filter(f => f.quote && !src.includes(f.quote)).length;
    const c = byCat[it.category] ??= { ok: 0, n: 0, reqs: 0 }; c.reqs++;
    for (const d of CORE) { const e = it.labels[d], g = predStatus(d); total++; c.n++; byDim[d].n++; conf[e][g]++; if (e === g) { ok++; c.ok++; byDim[d].ok++; } }
  }
  const en = Object.entries(byCat).filter(([c]) => c !== 'hinglish').reduce((a, [, v]) => [a[0] + v.ok, a[1] + v.n], [0, 0]);
  return { requests: ds.length, total, correct: ok, accuracy: total ? ok / total * 100 : 0, engAccuracy: en[1] ? en[0] / en[1] * 100 : 0, byCat, byDim, confusion: conf, provBad };
}
if (typeof module !== 'undefined') module.exports = { analyze, evaluate, sheetTxt, sheetHtml, parseAnswers, briefMd, readiness, state: () => ({ F, Q, typ, ans }), setAns: (i, v) => { ans[Q[i].id] = v; } };
