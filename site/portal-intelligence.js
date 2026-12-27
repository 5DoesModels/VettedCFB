/* Separate current-cycle analysis. Never changes official Vetted grades. */
(function(root){
'use strict';
const labels={announced_intent:'Plans to enter (reported)',entered:'Entered',reported_commitment:'Commitment reported',confirmed_commitment:'Commitment confirmed',returned:'Returned / withdrew',enrolled:'Enrolled'};
const confirmed=new Set(['confirmed_commitment','enrolled']);
const unique=rows=>[...new Map(rows.map(r=>[r.id,r])).values()];
function history(tr,school,position,coach=false){
 const key=(coach?tr.C:tr.S).indexOf(school), out={n:0,drafted:0,actual:0,expected:0,unfinished:0};
 if(key<0)return out;
 // Matches Vetted's historical transfer report: arrivals 2021–25, finished at destination or active; active excluded from denominators.
 for(const r of tr.rows){
  if(r[0]<2021||r[0]>2025||r[3]!==position||r[coach?2:1]!==key||(!coach&&!r[12]))continue;
  if(r[14]){out.unfinished++;continue}
  out.n++;out.drafted+=r[6];out.actual+=r[4];out.expected+=r[5];
 }
 out.actual=Math.round(out.actual*10)/10;out.expected=Math.round(out.expected*10)/10;
 return out;
}
function impact(rows,school,position){
 const r=unique(rows).filter(x=>x.position===position);
 const v={in:r.filter(x=>x.destination===school&&confirmed.has(x.status)),out:r.filter(x=>x.origin===school&&confirmed.has(x.status)),
 reportedIn:r.filter(x=>x.destination===school&&x.status==='reported_commitment'),reportedOut:r.filter(x=>x.origin===school&&x.status==='reported_commitment'),
 intentOut:r.filter(x=>x.origin===school&&['announced_intent','entered'].includes(x.status))};
 v.net=v.in.length-v.out.length;return v;
}
function scenario(rows,player,school){
 const already=rows.some(x=>x.id===player.id&&x.destination===school&&confirmed.has(x.status));
 return {delta:already||school===player.origin?0:1,already};
}
const sampleLabel=n=>n===0?'No finished sample':n<3?'Small sample':n<5?'Limited sample':'Historical sample';
function researchLeads(tr,teams,needs,player){
 // Position history is a screening signal, not a prospect-specific probability.
 const counter=needs.filter(x=>x.position===player.position&&x.school!==player.origin);
 const historical=Object.keys(teams).filter(s=>s!==player.origin).map(s=>({school:s,h:history(tr,s,player.position)}))
 .filter(x=>x.h.n>=5).sort((a,b)=>((b.h.actual-b.h.expected)/b.h.n-(a.h.actual-a.h.expected)/a.h.n)||b.h.n-a.h.n||a.school.localeCompare(b.school));
 return {needs:counter,historical:historical.slice(0,5)};
}
const api={history,impact,scenario,sampleLabel,researchLeads,labels};
if(typeof module!=='undefined'&&module.exports)module.exports=api;
else root.PortalIntelligence=api;
})(typeof window!=='undefined'?window:globalThis);
