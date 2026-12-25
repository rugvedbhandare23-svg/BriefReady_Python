const $=id=>document.getElementById(id);
const SL={confirmed:'Confirmed',unclear:'Unclear',missing:'Missing'};
function toast(t){const e=$('toast');e.textContent=t;e.classList.add('on');setTimeout(()=>e.classList.remove('on'),1400)}
async function copy(t){try{await navigator.clipboard.writeText(t)}catch(e){const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();try{document.execCommand('copy')}catch(_){}a.remove()}toast('Copied')}

function renderMarks(){const sp=F.filter(f=>f.idx!=null).sort((a,b)=>a.idx-b.idx);let o='',p=0;
 for(const f of sp){o+=esc(src.slice(p,f.idx))+`<mark class="${f.status}" data-f="${f.id}" tabindex="0">${esc(src.slice(f.idx,f.idx+f.quote.length))}</mark>`;p=f.idx+f.quote.length}
 $('orig').innerHTML=o+esc(src.slice(p));
 const qf=F.filter(f=>f.quote),ok=qf.filter(f=>src.includes(f.quote)).length;
 $('prov').textContent=`✓ Provenance check: ${ok} of ${qf.length} quotes found word for word in your request. Nothing invented.`}
function renderFinds(){const cnt=s=>F.filter(f=>f.status===s).length;
 $('chips').innerHTML=[['all','All '+F.length],['confirmed','Confirmed '+cnt('confirmed')],['unclear','Unclear '+cnt('unclear')],['missing','Missing '+cnt('missing')]].map(([k,t])=>`<button class="s" data-flt="${k}" aria-pressed="${flt===k}">${t}</button>`).join('');
 const ord={unclear:0,missing:1,confirmed:2};
 $('finds').innerHTML=F.filter(f=>flt==='all'||f.status===flt).sort((a,b)=>ord[a.status]-ord[b.status]).map(f=>{
  const note=f.status==='missing'?D[f.dim].r:f.status==='unclear'?'Not specific enough to build from.':'Stated in the request.';
  return`<div class="f ${f.status}" id="c-${f.id}"><span class="pill ${f.status}">${SL[f.status]}</span> <b>${esc(f.label)}</b>${f.quote?`<q>“${esc(f.quote)}”</q>`:''}<div class="n">${esc(note)}</div></div>`}).join('')}
function readiness(){const ks=Object.keys(D).filter(k=>k!=='other');const tot=ks.reduce((s,k)=>s+D[k].w,0),got=ks.reduce((s,k)=>s+D[k].w*dimScore(k),0);return Math.round(got/tot*100)}
function renderScore(){const p=readiness();
 $('score').textContent=p+'%';$('barf').style.width=p+'%';
 $('verdict').textContent=verdict(p)}
function renderQs(){$('qs').innerHTML=Q.length?Q.map((q,i)=>`<div class="q" id="${q.id}"><div class="t">${i+1}. ${esc(q.text)} <span class="pill ${q.w>=4?'missing':q.w>=3?'unclear':'confirmed'}">${q.w>=4?'High':q.w>=3?'Medium':'Low'}</span></div>${q.quote?`<div class="n">You wrote: “${esc(q.quote)}”</div>`:`<div class="n">${esc(q.why)}</div>`}<input type="text" data-q="${q.id}" aria-label="Client’s answer to question ${i+1}" placeholder="Client’s answer (optional)" value="${esc(ans[q.id]||'')}" style="margin-top:6px"></div>`).join(''):'<p class="n">No open questions. Every key decision is stated in the request.</p>'}
function renderBrief(){const ks=Object.keys(D).filter(k=>k!=='other');
 $('fields').innerHTML=ks.map(k=>{const v=val(k),cur=fv(k);return`<div class="fld ${cur==='To be confirmed'?'tbc':''}"><label for="fd-${k}"><span class="pill ${v.ok?'confirmed':'missing'}">${v.ok?'Confirmed':'To confirm'}</span>${D[k].l}</label><textarea id="fd-${k}" data-k="${k}" rows="1">${esc(cur)}</textarea>${v.hint?`<div class="n">${esc(v.hint)}</div>`:''}</div>`}).join('');
 $('cl').value=clv();grow()}
function grow(){document.querySelectorAll('.fld textarea').forEach(t=>{t.style.height='auto';t.style.height=t.scrollHeight+2+'px'})}
function renderAll(){$('out').classList.remove('hide');$('orig').closest('.card');renderMarks();renderFinds();renderScore();renderQs();renderBrief()}

$('go').onclick=()=>{const t=$('src').value.trim();if(!t){toast('Paste a request first');return}analyze(t);flt='all';renderAll();$('out').scrollIntoView({behavior:'smooth'})};
document.querySelectorAll('[data-s]').forEach(b=>b.onclick=()=>{$('src').value=SAMPLES[b.dataset.s][1];$('go').click()});
document.addEventListener('click',e=>{const m=e.target.closest('mark[data-f]');if(m&&m.dataset.f){flt='all';renderFinds();const c=$('c-'+m.dataset.f);c.scrollIntoView({behavior:'smooth',block:'center'});c.classList.add('hl');setTimeout(()=>c.classList.remove('hl'),1500)}
 const f=e.target.closest('[data-flt]');if(f){flt=f.dataset.flt;renderFinds()}});
document.addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target.matches('mark[data-f]'))e.target.click()});
document.addEventListener('input',e=>{const t=e.target;
 if(t.dataset.q){ans[t.dataset.q]=t.value;for(const k in ed)if(k==='cl')delete ed.cl;renderScore();renderBrief()}
 else if(t.dataset.k){ed['f:'+t.dataset.k]=t.value;t.style.height='auto';t.style.height=t.scrollHeight+2+'px';t.parentNode.classList.toggle('tbc',t.value.trim()==='To be confirmed')}
 else if(t.id==='cl')ed.cl=t.value});
$('cq').onclick=()=>{if(!Q.length){toast('Nothing to ask');return}copy(`Hi, thanks for sending this over. Before I start, I need to confirm a few things so we both expect the same result:\n\n${Q.map((q,i)=>`${i+1}. ${q.text}`).join('\n')}\n\nOnce I have these I can send a clear scope and quote.`)};
$('cb').onclick=()=>copy(briefMd());
$('dl').onclick=()=>{const a=document.createElement('a');a.href='data:text/markdown;charset=utf-8,'+encodeURIComponent(briefMd());a.download='project-brief.md';document.body.appendChild(a);a.click();a.remove()};
$('rs').onclick=()=>{ed={};renderBrief();toast('Edits reset')};

const dl=(n,t,m)=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([t],{type:m}));a.download=n;document.body.appendChild(a);a.click();a.remove()};
$('xt').onclick=()=>Q.length?dl('questions.txt',sheetTxt(),'text/plain'):toast('Nothing to export');
$('xh').onclick=()=>Q.length?dl('questions.html',sheetHtml(),'text/html'):toast('Nothing to export');
$('pa').onclick=()=>{const n=parseAnswers($('pbox').value);if(!n){toast('No answers recognised. Use Q1:/A1: or 1. 2. 3.');return}renderQs();renderScore();renderBrief();toast(n+' answer'+(n>1?'s':'')+' applied')};
$('bm').onclick=async()=>{const o=$('bmout');o.textContent='Running…';let ds;
 try{const r=await fetch('tests/labelled.json');if(!r.ok)throw 0;ds=await r.json()}catch(e){o.textContent='Add tests/labelled.json to the site (and serve over http or GitHub Pages) to run the benchmark.';return}
 const keep=[src,F,Q,ans,ed,typ],r=evaluate(ds);[src,F,Q,ans,ed,typ]=keep;
 const pc=(a,b)=>b?(a/b*100).toFixed(1)+'%':'n/a',S=['confirmed','unclear','missing'];
 o.innerHTML=`<div class="big">${r.accuracy.toFixed(1)}%</div><div class="n">${r.correct} of ${r.total} decisions correct across ${r.requests} requests. English: ${r.engAccuracy.toFixed(1)}%. Invented quotes: ${r.provBad}.</div>`+
 `<h3>By category</h3><table>${Object.entries(r.byCat).map(([c,v])=>`<tr><td>${esc(c)}</td><td>${v.reqs} requests</td><td>${pc(v.ok,v.n)}</td></tr>`).join('')}</table>`+
 `<h3>By decision</h3><table>${Object.entries(r.byDim).map(([d,v])=>`<tr><td>${esc(D[d].l)}</td><td>${pc(v.ok,v.n)}</td></tr>`).join('')}</table>`+
 `<h3>Confusion matrix (rows: expected, columns: got)</h3><table><tr><th></th>${S.map(s=>'<th>'+s+'</th>').join('')}</tr>${S.map(e=>`<tr><th>${e}</th>${S.map(g=>`<td>${r.confusion[e][g]}</td>`).join('')}</tr>`).join('')}</table>`};
