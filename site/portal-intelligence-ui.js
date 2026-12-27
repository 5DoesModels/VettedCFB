'use strict';
(async()=>{
const A=window.PortalIntelligence, el=id=>document.getElementById(id), esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const opt=(value,name=value)=>'<option value="'+esc(value)+'">'+esc(name)+'</option>';
const get=async name=>{const r=await fetch('./'+name);if(!r.ok)throw Error(name+' unavailable');return r.json()};
try{
const [d,roster,tr,core]=await Promise.all(['portal-intelligence.json','roster27.json','tr.json','data.json'].map(get));
const rows=d.rows,teams=roster.teams,progs=new Map(core.progs.map(p=>[p.name,p]));
let selected=rows[0]??null;
el('coverage').textContent='Reports checked '+d.asof+' · '+d.scope+'. Counts below cover only this verified sample. No automatic refresh yet.';
let metric=(n,l)=>'<div class="metric"><strong>'+esc(n)+'</strong><span class="small">'+esc(l)+'</span></div>';
el('metrics').innerHTML=[metric(rows.length,'Players tracked'),metric(rows.filter(x=>x.status==='announced_intent').length,'Reported plans'),metric(rows.filter(x=>x.status==='entered').length,'Verified entries'),metric(rows.filter(x=>['confirmed_commitment','enrolled'].includes(x.status)).length,'Confirmed destinations')].join('');
const distinct=k=>[...new Set(rows.map(r=>r[k]))].sort();
el('pos').innerHTML+=distinct('position').map(s=>opt(s)).join('');
el('status').innerHTML+=Object.entries(A.labels).map(([k,v])=>opt(k,v)).join('');
el('origin').innerHTML+=distinct('origin').map(s=>opt(s)).join('');
el('destination').innerHTML=Object.keys(teams).sort().map(s=>opt(s)).join('');
const srcs=s=>(s||[]).map(v=>'<a class="source" href="'+esc(v.url)+'" target="_blank" rel="noopener noreferrer">'+esc(v.label)+' ↗</a>').join('');
const stat=(h)=>'<div class="card"><b>'+esc(A.sampleLabel(h.n))+'</b><p>'+h.n+' finished transfers · '+h.drafted+' drafted'+(h.n?' ('+Math.round(h.drafted/h.n*100)+'%)':'')+' · '+h.unfinished+' still active</p>'+(h.n?'<p class="small">Draft points: '+h.actual+' actual / '+h.expected+' expected.</p>':'<p class="small">Insufficient history for a rate.</p>')+'</div>';
function draw(){
 const q=el('q').value.trim().toLowerCase(),p=el('pos').value,s=el('status').value,o=el('origin').value;
 const r=rows.filter(x=>(!q||(x.name+' '+x.origin+' '+(x.destination||'')).toLowerCase().includes(q))&&(!p||x.position===p)&&(!s||x.status===s)&&(!o||x.origin===o));
 el('count').textContent=r.length+' of '+rows.length+' tracked players';
 el('board').innerHTML=r.map(x=>'<button class="row" data-player="'+esc(x.id)+'" aria-pressed="'+(selected?.id===x.id)+'"><span><b>'+esc(x.name)+'</b><br><span class="small">'+esc(x.position+' · '+x.origin)+(x.destination?' → '+esc(x.destination):'')+'</span></span><span class="badge">'+esc(A.labels[x.status])+'</span></button>').join('')||'<p>No matches in the curated sample.</p>';
 el('board').querySelectorAll('button').forEach(b=>b.onclick=()=>{selected=rows.find(x=>x.id===b.dataset.player);profile(true);draw()});
}
function profile(reset=false){
 if(!selected){el('profile').textContent='No player records available.';return}
 const p=selected,lead=A.researchLeads(tr,teams,d.needs,p);
 if(reset){const dest=p.destination||lead.needs[0]?.school||lead.historical[0]?.school||Object.keys(teams)[0];el('destination').value=dest}
 el('profile').innerHTML='<h3>'+esc(p.name)+'</h3><p><span class="pill">'+esc(p.position+' · '+p.origin)+'</span> <span class="badge">'+esc(A.labels[p.status])+'</span></p><p>'+esc(p.production||'Recent production unverified.')+'</p><p class="small">Eligibility: '+esc(p.eligibility??'not reconciled')+' · checked '+esc(p.updated)+'</p>'+srcs(p.sources)+'<h3>Destination research leads</h3><p class="small">Not a commitment forecast or a final fit score. Verified room needs first; then historical position outcomes. Current roster and scheme must be checked before recommending a destination.</p>'+(lead.needs.length?lead.needs.map(n=>'<div class="card"><button data-school="'+esc(n.school)+'"><b>'+esc(n.school)+'</b> · reported position need</button><p>'+esc(n.note)+'</p>'+srcs(n.sources)+'</div>').join(''):'<p class="small">No independently sourced destination vacancy in the current sample.</p>')+lead.historical.map(x=>'<button class="row" data-school="'+esc(x.school)+'"><b>'+esc(x.school)+'</b><span class="small">'+x.h.drafted+'/'+x.h.n+' drafted</span></button>').join('');
 el('profile').querySelectorAll('[data-school]').forEach(b=>b.onclick=()=>{el('destination').value=b.dataset.school;room()});room()
}
function room(){
 if(!selected)return;
 const p=selected,s=el('destination').value,t=teams[s],prog=progs.get(s),coach=prog?.cur,pos=p.position;
 if(!t){el('room').textContent='No baseline available.';return}
 const v=A.impact(rows,s,pos),sim=A.scenario(rows,p,s),n=t.ros?.[pos],recruits=t.c?.filter(r=>r[1]===pos)||[];
 const names=r=>r.length?r.map(x=>esc(x.name)).join(', '):'None in tracked sample';
 el('room').innerHTML='<h3>'+esc(s+' · '+pos)+'</h3><div class="split"><div class="card"><div class="num">'+esc(n??'—')+'</div>2026 listed roster count <p class="small">Not 2027 returners</p></div><div class="card"><div class="num">'+recruits.length+'</div>2027 HS commits<p class="small">Snapshot '+esc(roster.asof.commits)+'</p></div></div><p class="small">Incoming high-school recruits: '+(recruits.map(r=>esc(r[0])).join(', ')||'None in snapshot')+'</p><h3>Current tracked changes</h3><p><b>Confirmed in:</b> '+names(v.in)+'<br><b>Confirmed out:</b> '+names(v.out)+'<br><b>Reported incoming:</b> '+names(v.reportedIn)+'<br><b>Reported outgoing commitments:</b> '+names(v.reportedOut)+'<br><b>Plans / entries from school:</b> '+names(v.intentOut)+'</p><div class="note"><b>'+((sim.already)?'Confirmed in sample': 'Hypothetical scenario')+'</b><br>'+esc(p.name)+' → '+esc(s)+': '+(sim.delta?'one additional '+pos+' in the room if he commits.':p.origin===s?'return to current school; no new player.':'already counted; no duplicate addition.')+' Exact net 2027 depth, production and starter role remain unverified.</div><h3>Historical position outcomes at '+esc(s)+'</h3>'+stat(A.history(tr,s,pos))+(coach?'<h3>Current coach snapshot: '+esc(coach)+'</h3>'+stat(A.history(tr,coach,pos,true)):'<p class="small">Coach history unavailable.</p>')+'<p class="small">Coach attributed at arrival across schools; snapshot may not reflect recent changes. Research only.</p>';
}
['q','pos','status','origin'].forEach(id=>el(id).addEventListener(id==='q'?'input':'change',draw));el('destination').addEventListener('change',room);draw();profile(true);
}catch(err){el('coverage').textContent='Portal data could not be loaded. Try refreshing. '+err.message;}
})();
