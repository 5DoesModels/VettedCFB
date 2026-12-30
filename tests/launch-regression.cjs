// Vetted CFB launch regression suite. Node 20+ only; no external service calls.
// Run from any directory: node tests/launch-regression.cjs [static site directory]
// The historical and 2027 counts are Dec. 14, 2026 snapshot assertions. If the
// source data legitimately changes, review and update these dated expectations.
// No production data, generated JSON, or model inputs are written by these tests.
const fs0=require('node:fs'),path0=require('node:path'),assert0=require('node:assert/strict'),vm0=require('node:vm');
const SITE=path0.resolve(process.argv[2]||path0.join(__dirname,'..','site'));
const read=name=>fs0.readFileSync(path0.join(SITE,name),'utf8');
// data.json plus the player records, which now live encrypted in site/_private (tests/private.cjs; needs the data key)
const PRIV=require('./private.cjs');
const readD=()=>{const d=JSON.parse(read('data.json'));d.tags=PRIV.players(SITE);return d};
const HTML=read('index.html');
for(const m of HTML.matchAll(/<script(?: [^>]*)?>([\s\S]*?)<\/script>/g))if(m[1].trim())new vm0.Script(m[1]);
console.log('PASS inline JavaScript syntax');

// Public changelog is chronological, grouped by release, and safe to render.
(()=>{
 const ctx=vm0.createContext({esc:x=>String(x).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;')});
 vm0.runInContext(HTML.slice(HTML.indexOf('const NEWS='),HTML.indexOf('/* ---------- v1.56 HOW COMPLETE')),ctx);
 const entries=JSON.parse(vm0.runInContext('JSON.stringify(NEWS)',ctx));
 assert0.ok(entries.length>=3);
 const dates=entries.map(r=>r.iso);
 assert0.deepEqual(dates,[...new Set(dates)].sort().reverse());
 assert0.ok(entries.every(r=>r.title&&r.changes.length&&r.changes.every(([kind,note])=>['New','Research','Design'].includes(kind)&&note.length<=140)));
 const result=vm0.runInContext('newsListHTML()',ctx);
 assert0.equal((result.match(/<time datetime=/g)||[]).length,entries.length);
 assert0.ok(result.includes('Compare programs')&&result.includes('missing from the recruiting data'));
 assert0.doesNotMatch(result,/765 draft picks|development 45%/);
 assert0.match(HTML,/NEWS\[0\]\.date/);
 assert0.match(HTML,/NEWS\[0\]\.title/);
 console.log('PASS release changelog order, grouping, categories and summary rendering');
})();


// reliable-layout-polish-test
(()=>{
const vm=require('vm'),fs=require('fs'),assert=require('assert/strict');
const s=HTML,D=readD();
const esc=x=>String(x??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;');
const ward=Object.values(D.tags).find(t=>t.n==='Cam Ward'&&t.dy===2025),hunt=Object.values(D.tags).find(t=>t.n==='Margus Hunt');
const context=vm.createContext({auxReady:true,countObserver:null,playerOpenSerial:0,D,esc,AZ:(a,b)=>a.localeCompare(b),yy:y=>'’'+String(y).slice(2),location:{hash:'#pl/Cam%20Ward|2020|QB'},IDX:null,POS:{QB:'QB'},enc:encodeURIComponent,console});
const run=x=>vm.runInContext(x,context);
run(s.slice(s.indexOf('const pathTxt='),s.indexOf('function tag(t){')));
run(s.slice(s.indexOf('function creditNote(t)'),s.indexOf('/* ---------- PLAYERS ---------- */')));
run(s.slice(s.indexOf('function schoolLink(name)'),s.indexOf('function shareBar()')));
run(s.slice(s.indexOf('const searchNorm='),s.indexOf('function closeSearch()')));
context.ward=ward;context.hunt=hunt;
assert.equal(run('cardPath(ward)'),'Incarnate Word → Washington State ’22 → Miami');
assert.match(run('pathHTML(ward)'),/2020<\/b><span>Started at Incarnate Word/);
assert.match(run('pathHTML(ward)'),/Drafted #1 from <a href="#p\/Miami">Miami/);
assert.doesNotMatch(run('creditNote(ward)'),/started at Miami/);
assert.match(run('creditNote(ward)'),/Shared by playing time: .*Incarnate Word .*Washington State .*%/);
assert.match(run('pathHTML(hunt)'),/2006<\/b><span>Signed with <a href="#p\/SMU">SMU/);
assert.match(run('cardPath({n:"Example",sg:"A",dt:"A",dy:2020,mv:[[2019,"B"]]})'),/order uncertain/);
assert.equal(run('searchNorm("Ja’Marr Chase")'),'jamarr chase');
assert.equal(run('searchNorm("San José State")'),'san jose state');
assert.equal(run('rankedSearch(D.progs,"ul lafayette",p=>p.name,p=>TEAM_ALIASES[p.name]||[])[0].name'),'Louisiana');
assert.equal(run('rankedSearch(D.progs,"bama",p=>p.name,p=>TEAM_ALIASES[p.name]||[])[0].name'),'Alabama');
assert.equal(run('rankedSearch(D.progs,"miami ohio",p=>p.name,p=>TEAM_ALIASES[p.name]||[])[0].name'),'Miami (OH)');
context.IDX={p:[],s:['Miami'],g:['QB']};assert.equal(run('searchSchoolPath(["Cam Ward",2020,0,0,0,1])'),'Incarnate Word → Washington State → Miami');
console.log('PASS: real Ward/Hunt record checks, conservative uncertain path, search normalization and aliases');
const empty={innerHTML:''};context.document={getElementById:()=>empty};context.target=empty;context.tag=t=>esc(t.n);context.plLink=()=>'';
let resolver;context.api=(path,q)=>q.n==='Cam Ward'?Promise.resolve({ok:true,ic:0,t:ward,f:null}):new Promise(r=>resolver=r);   // /api/player answers
run(s.slice(s.indexOf('const PLX=new Map()'),s.indexOf('function creditNote(')));
run('showPlayer("Cam Ward",2020,"QB",target)');
setImmediate(()=>{assert.match(empty.innerHTML,/Incarnate Word/);context.location.hash='#pl/Example|2007|QB';
run('showPlayer("Example",2007,"QB",target)');context.location.hash='#home';empty.innerHTML='HOME';resolver({ok:true,ic:null,t:null,f:null});
setImmediate(()=>{assert.equal(empty.innerHTML,'HOME');console.log('PASS: stale asynchronous profile result cannot overwrite a new route')})});

})();

// reliable-layout-test
(()=>{
const vm=require('vm'),fs=require('fs'),assert=require('assert/strict');
const s=HTML,D=readD();
const esc=x=>String(x??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;');
const app={innerHTML:'',querySelectorAll:()=>[]},fields={};let calls=[];
const doc={getElementById:id=>fields[id]??(fields[id]={innerHTML:'',value:'',insertAdjacentHTML(){}})};
const context=vm.createContext({auxReady:true,countObserver:null,playerOpenSerial:0,D,esc,app,document:doc,AZ:(a,b)=>a.localeCompare(b),yy:y=>'’'+String(y).slice(2),enc:encodeURIComponent,location:{hash:'#home'},window:{scrollTo(){}},stopTour(){},setNav:r=>calls.push(['primary',r]),subnav:r=>calls.push(['subnav',r]),profPage(){},rosterTeam(){},home(){},ALIAS:{},routes:{rankings(){calls.push(['rankings'])},crank(){calls.push(['coach rankings'])},players(){}},rkMode:'programs',coView:'dev',rkAll:true,console,IDX:null,POS:{QB:'QB'},ST:{},STAROPT:()=>'<option>Any</option>',yrHTML:()=>'',wireYr(){},notes:()=>'',matchMedia:()=>({matches:false}),loadIdx:()=>Promise.resolve(),stars:n=>'★'.repeat(n),tagMini:()=>'',f0:x=>String(x),GLN:{QB:'QB'},getFin:()=>Promise.resolve([]),setTimeout,clearTimeout});
const run=x=>vm.runInContext(x,context);
run(s.slice(s.indexOf('const pathTxt='),s.indexOf('function tag(t){')));
run(s.slice(s.indexOf('function schoolLink('),s.indexOf('function shareBar()')));
run(s.slice(s.indexOf('const searchNorm='),s.indexOf('function closeSearch()')));
run(s.slice(s.indexOf('function hubLookup('),s.indexOf('function hubTop(')));
const ward=Object.values(D.tags).find(t=>t.n==='Cam Ward'&&t.dy===2025);
const hunt=Object.values(D.tags).find(t=>t.n==='Margus Hunt');
context.ward=ward;context.hunt=hunt;
let html=run('pathHTML(ward)');
assert.match(html,/Started at Incarnate Word/);assert.match(html,/href="#p\/Washington%20State">Washington State/);
assert.match(html,/Drafted #1 from <a href="#p\/Miami">Miami/);
assert.doesNotMatch(html,/#p\/Incarnate/);
assert.match(run('pathHTML(hunt)'),/Signed with <a href="#p\/SMU">SMU/);
assert.equal(run('ratioRead(1.73)'),'73% more draft value than expected');assert.equal(run('ratioRead(.8)'),'20% less draft value than expected');
assert.equal(run('ratioRead(1)'),'About the expected draft value');
console.log('PASS real player histories and reverse profile links; plain-language ratio');
run('wireHubLookup("hp",D.progs,"p")');
fields.hp.value='UL Lafayette';fields['hp-form'].onsubmit({preventDefault(){}});assert.equal(context.location.hash,'#p/Louisiana');
fields.hp.value='Texas';fields['hp-form'].onsubmit({preventDefault(){}});assert.equal(context.location.hash,'#p/Texas');
fields.hp.value='zzzz';fields['hp-form'].onsubmit({preventDefault(){}});assert.match(fields['hp-status'].innerHTML,/No match/);
fields.hp.value='Miami';fields['hp-form'].onsubmit({preventDefault(){}});assert.equal(context.location.hash,'#p/Miami');
fields.hp.value='State';fields['hp-form'].onsubmit({preventDefault(){}});assert.match(fields['hp-status'].innerHTML,/Choose a match/);
console.log('PASS actual program lookup, exact-before-partial, alias and ambiguous/error states');
const route=s.split('\n').find(l=>l.startsWith('function go(){'));
run(route);context.players=(n,y)=>calls.push(['players',n,y]);
context.location.hash='#players/school/Texas%20A%26M';run('go()');assert.deepEqual(calls.slice(-3),[['primary','players'],['players','Texas A&M',null],['subnav','players']]);
context.location.hash='#players/school/Texas%20A%26M/class/2020';run('go()');assert.deepEqual(calls.slice(-3),[['primary','players'],['players','Texas A&M',2020],['subnav','players']]);
for(const [r,mode,section] of [['programs','programs','rankings'],['coaches','coaches','crank'],['lean','coaches','crank'],['rising','rising','crank'],['conf','conf','rankings']]){context.location.hash='#rankings/'+r;run('go()');assert.equal(context.rkMode,mode);assert.equal(calls.at(-1)[1],section)}
console.log('PASS direct school route and correct section highlighting for ranking subroutes');
const playerBlock=s.slice(s.indexOf("let plSort='dev'"),s.indexOf('/* ----------',s.indexOf('function drawPlayers(){')));
run(playerBlock);run('let pY=[2002,2026]');
// players list filtering now runs in the Worker (/api/plist); checked with the real LSU rows
const X=PRIV.search(SITE),si=X.s.indexOf('LSU'),nBoth=X.p.filter(r=>r[3]===si||r[4]===si).length,n2020=X.p.filter(r=>r[3]===si&&r[1]===2020).length;
context.IDX=JSON.parse(read('idx.json'));
fields.po={innerHTML:'',querySelectorAll:()=>[]};fields.pq={value:''};
PRIV.worker().then(W=>{context.apiRows=async(p,q,n)=>{const j=await W(p,{...q,off:0,n:Math.min(200,n)});return j};
run('players("LSU")');
setTimeout(()=>{assert.match(app.innerHTML,/Back to LSU report card/);assert.match(fields.pf.innerHTML,new RegExp('<option value="'+si+'" selected>LSU'));assert.match(fields.po.innerHTML,new RegExp(nBoth.toLocaleString()+'</b> players · LSU'));assert.ok(nBoth>500);run('resetPlayerFilters()');assert.equal(run('plSch'), '');assert.equal(run('plQ'),'');assert.deepEqual(Array.from(run('pY')),[2002,2026]);console.log('PASS school-filter player lookup with the real LSU rows: signing and final schools, and reset');fields.po.innerHTML='';run('players("LSU",2020)');setTimeout(()=>{assert.match(fields.po.innerHTML,new RegExp(n2020+'</b> players · Signed with LSU · class of 2020'));console.log('PASS exact signing-class scope for the linked class (signing school only, no later transfers)')},300)},300)});

})();

// reliable-logic-test
(()=>{
const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
const source=HTML;
const data=readD(),pub=JSON.parse(read('roster27.json')),coverage=JSON.parse(read('coverage.json'));
// public roster27.json has counts only; the per-team player lists are private (/api/r27)
const slug27=n=>n.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
const roster={...pub,teams:Object.fromEntries(Object.entries(pub.teams).map(([n,t])=>[n,{...t,...PRIV.json('r27/'+slug27(n)+'.json')}]))};
const app={innerHTML:''},fields={};
const context=vm.createContext({auxReady:true,countObserver:null,playerOpenSerial:0,D:data,app,Date,console,document:{getElementById:id=>fields[id]??(fields[id]={})},location:{hash:'#roster'},esc:s=>String(s).replace(/&/g,'&amp;').replace(/"/g,'&quot;').replace(/</g,'&lt;'),enc:encodeURIComponent,AZ:(a,b)=>String(a).localeCompare(String(b),'en',{sensitivity:'base'}),PLUR:{QB:'quarterbacks'},stars:n=>'★'.repeat(n),shareBar:()=>'',cellsHTML:a=>a.map(r=>r.join(': ')).join(' | '),window:{scrollTo:()=>{}},stopTour:()=>{},setNav:()=>{},subnav:()=>{},profPage:()=>{},rkMode:'programs',coView:'dev',rkAll:true,ALIAS:{},routes:{rankings(){context.ran=true}},home:()=>{},rosterData:roster});
const block=source.slice(source.indexOf('let R27=null'),source.indexOf('/* ---------- v1.50 HUBS'));
context.rosterData=pub;context.fullData=roster;vm.runInContext(block+'\nR27=rosterData;',context);
const run=x=>vm.runInContext(x,context), render=()=>{run('roster()');return app.innerHTML};
assert.equal(Object.keys(roster.teams).length,138);assert.equal(data.progs.length,127);assert.equal(Object.keys(roster.teams).filter(n=>!data.progs.some(p=>p.name===n)).length,11);
for(const [name,t] of Object.entries(roster.teams)){assert.equal(t.n,t.c.length,name);assert.equal(t.s4+t.s5,t.c.filter(r=>r[2]>=4).length,name);assert.equal(t.ln.tin,t.tin.length,name);assert.equal(t.ln.tout,t.tout.length,name);
  assert.deepEqual(vm.runInContext('r27Quality(rosterData.teams['+JSON.stringify(name)+'])',context),vm.runInContext('r27Quality(fullData.teams['+JSON.stringify(name)+'])',context),name);}   // counts-only list = full lists
console.log('PASS 138 real roster records and 127 graded-program records; all commitment counts reconcile');
let h=render();assert.equal((h.match(/<tr>/g)||[]).length,139);assert.match(h,/Nov 30, 2026|Nov\. 30, 2026/);assert.match(h,/Historical snapshot/);assert.match(h,/Showing 138 of 138/);
assert.equal(run('r27Quality(R27.teams.LSU).rated'),18);assert.equal(run('r27Quality(R27.teams["Air Force"]).rated'),1);assert.equal(run('r27Quality(R27.teams.Akron).coverage'),null);assert.equal(run('r27Quality(R27.teams.Akron).blue'),null);assert.equal(run('r27Pct(null)'),'—');
for(const key of ['rank','avg','blue','size','coverage']){run("r27Sort='"+key+"'");h=render();const orders=run('Object.keys(R27.teams).sort((a,b)=>r27Compare(R27.teams[a],R27.teams[b]))');assert.equal(orders.length,138);for(let i=1;i<orders.length;i++)assert.ok(run('r27Compare(R27.teams['+JSON.stringify(orders[i-1])+'],R27.teams['+JSON.stringify(orders[i])+'])')<=0);if(['avg','blue','coverage'].includes(key))assert.ok(orders.indexOf('Akron')>=130);assert.ok(h.includes('value="'+key+'" selected'));}
run('r27Q="LSU";r27C="SEC"');h=render();assert.match(h,/Showing 1 of 138/);assert.match(h,/18 \/ 18/);run('r27C="Big Ten"');assert.match(render(),/Showing 0 of 138/);
run('R27=fullData');run('rosterTeam("LSU")');assert.match(app.innerHTML,/href="#p\/LSU"/);assert.match(app.innerHTML,/Rating coverage: 100%/);
run('rosterTeam("Air Force")');assert.match(app.innerHTML,/Historical development grade unavailable/);assert.doesNotMatch(app.innerHTML,/href="#p\/Air/);assert.match(app.innerHTML,/1 \/ 38/);
run('rosterTeam("Akron")');assert.match(app.innerHTML,/0 \/ 0/);assert.match(app.innerHTML,/Rating coverage: —/);
console.log('PASS roster rendering, all 5 sort modes, filters, grade availability, missing and zero counts');
const routeLine=source.split('\n').find(l=>l.startsWith('function go(){'));
context.document.getElementById('teambar');vm.runInContext(routeLine,context);
for(const [hash,mode,view] of [['programs','programs','dev'],['coaches','coaches','dev'],['lean','coaches','lean'],['conf','conf','dev'],['position','position','dev'],['rising','rising','dev']]){context.location.hash='#rankings/'+hash;run('go()');assert.equal(context.rkMode,mode);assert.equal(context.coView,view);assert.equal(context.ran,true);}
vm.runInContext(source.split('\n').find(l=>l.startsWith('const rHref=')),context);assert.equal(run('rHref("rankings","coaches")'),'#rankings/coaches');assert.equal(run('rHref("roster","")'),'#roster');
assert.ok(source.includes('href="#p/${enc(p.name)}">${gp(p.g)}'));assert.ok(source.includes('href="#c/${enc(c.name)}">${gp(c.g.all[0])}'));
console.log('PASS 6 deep-link routing modes and direct report anchors');
assert.equal(coverage.drafts.reduce((s,r)=>s+r[1],0),4729);assert.equal(coverage.drafts.reduce((s,r)=>s+r[2],0),4721);
assert.ok(source.includes('N/A · not graded'));assert.ok(source.includes('unmatched and out-of-scope picks'));assert.ok(source.includes('not a verified census'));
for(const [anchor,hash] of [["const GCUT=", "f3fca5bff38af0f933f9681cb4342c894d37efc1a921c7f08b4301d618783a4e"], ["const gpP=", "b281b6574dec793ed3054f3ccce5bff38298d4a21da98cda328fd297d0bf9033"], ["const NGC=", "c86683fdd0aba38f7d35b3241a2c5b1874309607a4704ab3d529635f1c6565ed"]]){const line=source.split('\n').find(l=>l.includes(anchor));assert.ok(line,anchor);assert.equal(require('node:crypto').createHash('sha256').update(line).digest('hex'),hash,anchor);}
console.log('PASS coverage counts and unchanged grade thresholds/player score cap/coach count logic');

})();

// reliability-test
(()=>{
const assert=require('node:assert/strict'), vm=require('node:vm'), fs=require('node:fs');
const s=HTML, flush=()=>new Promise(setImmediate);
let requests=[], timers=[], page={section:{}}, nodes={fo:{innerHTML:''}};
const app={querySelector(sel){if(sel==='.page')return page;if(sel==='.page section')return page.section;return null},firstElementChild:null,set innerHTML(v){page={section:{querySelector(){return this.button??(this.button={})}}}},prepend(){}};
const ctx=vm.createContext({app,document:{getElementById:id=>nodes[id]},location:{hash:'#finder'},esc:x=>x,fetch:(path,{signal})=>new Promise((resolve,reject)=>{requests.push({path,resolve,reject,signal});signal.addEventListener('abort',()=>reject(Error('aborted')))}),AbortController,setTimeout:(fn,ms)=>{timers.push({fn,ms});return timers.length-1},clearTimeout:i=>timers[i].cleared=true,console,URLSearchParams,POS:{QB:'QB',RB:'RB'},fP:'QB',fS:'3',fSt:'',fY:[2002,2023],fFCS:false,fRk:'prog',drawFinder:()=>draws.push(ctx.fP)});
let draws=[];
const run=x=>vm.runInContext(x,ctx),respond=(path,j,ok=true)=>{let q=requests.find(x=>(x.path===path||x.path.startsWith('/api/')&&x.path.includes(path))&&!x.done);assert.ok(q,path);q.done=true;q.resolve({ok,json:()=>Promise.resolve(j)})};
run('let D=null;');run(s.slice(s.indexOf('const TAGP={}'),s.indexOf('// Deduplicate in-flight')));
run(s.slice(s.indexOf('const pendingJSON'),s.indexOf('const PLUR')));
run(s.slice(s.indexOf('let finSerial=0;'),s.indexOf('const outcome=')));
(async()=>{
 let a=run("readJSON('data.json')"),b=run("readJSON('data.json')");assert.equal(a,b);assert.equal(requests.length,1);
 const d=JSON.parse(read('data.json'));respond('data.json',d);assert.equal(await a,d);assert.equal(await b,d);assert(timers[0].cleared);
 assert(run('validJSON("data.json",{})')===false);
 ctx.roster=JSON.parse(read('roster27.json'));ctx.coverage=JSON.parse(read('coverage.json'));assert(run('validJSON("roster27.json",roster)'));assert(run('validJSON("coverage.json",coverage)'));
 let bad=run("readJSON('idx.json')");respond('idx.json',{},true);await assert.rejects(bad,/Unexpected/);
 bad=run("readJSON('idx.json')");respond('idx.json',{},false);await assert.rejects(bad,/unavailable/);
 let good=run("readJSON('idx.json')");respond('idx.json',{s:[],g:[],cn:[]});await good;
 bad=run("api('lb',{pos:'QB'})");respond('/api/lb?pos=QB',{ok:false},true);await assert.rejects(bad,/Unexpected/);   // an API answer must say ok
 good=run("api('lb',{pos:'QB'})");respond('/api/lb?pos=QB',{ok:true,g:{}});assert.deepEqual((await good).g,{});assert.equal(run("api('lb',{pos:'QB'})"),run("api('lb',{pos:'QB'})"));
 let timeout=run("readJSON('map.json')");assert.equal(timers.at(-1).ms,45000);timers.at(-1).fn();await assert.rejects(timeout,/aborted/);assert(timers.at(-1).cleared);
 console.log('PASS shared loader: same in-flight promise, HTTP/shape rejection, fresh retry, actual core/roster/coverage schemas, timeout/cleanup');
 ctx.rendered=0;ctx.assigned=0;run("loadPageData('studies.json',()=>assigned++,()=>rendered++,'Research')");ctx.location.hash='#home';page={section:{}};respond('studies.json',{best:[],worst:[]});await flush();assert.equal(ctx.assigned,1);assert.equal(ctx.rendered,0);
 ctx.location.hash='#studies';run("loadPageData('studies.json',()=>assigned++,()=>rendered++,'Research')");respond('studies.json',{},false);await flush();assert.equal(typeof page.section.button.onclick,'function');page.section.button.onclick();respond('studies.json',{best:[],worst:[]});await flush();assert.equal(ctx.rendered,1);
 console.log('PASS late research response cannot overwrite another route; failed research request retries actual data');
 ctx.location.hash='#finder';run('loadFin()');ctx.fP='RB';run('loadFin()');respond('pos=QB&',{ok:true,progs:[]});await flush();assert.deepEqual(draws,[]);respond('pos=RB&',{ok:true,progs:[]});await flush();assert.deepEqual(draws,['RB']);
 ctx.fP='ATH';run('loadFin()');nodes.fo={innerHTML:''};ctx.location.hash='#home';respond('pos=ATH&',{ok:true,progs:[]});await flush();assert.deepEqual(draws,['RB']);
 console.log('PASS position filter race, navigation race and cached result handling');
})().catch(e=>{console.error(e);process.exitCode=1});

})();

// new-test (Find a Program groups now come from the Worker: lib/api.mjs, checked here against the private WR rows)
(async()=>{
const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const s=HTML,D=readD(),P=JSON.parse(read('playoff.json')),WR=PRIV.finder('WR'),W=await PRIV.worker();
const GS={'':(await W('finder',{pos:'WR',star:'',y0:2002,y1:2023})).progs,'3':(await W('finder',{pos:'WR',star:'3',y0:2002,y1:2023})).progs};
let stored={};const context=vm.createContext({D,PLUR:{WR:'wide receivers',QB:'quarterbacks'},POS:{WR:'Wide receiver',QB:'Quarterback'},LS2:{get:k=>stored[k],set:(k,v)=>stored[k]=v},Date,Number,console,esc:x=>String(x).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;'),enc:encodeURIComponent,location:{hash:'#home'},document:{getElementById:()=>({})},app:{},P,WR,GS});
const run=q=>vm.runInContext(q,context);
run(s.slice(s.indexOf('const searchNorm='),s.indexOf('function closeSearch()')));
run(s.slice(s.indexOf('const EXP_MIN='),s.indexOf('const CL=')));
run(s.slice(s.indexOf('const SMIN='),s.indexOf('function drawFinder(')));
run(s.slice(s.indexOf('/* ---------- SIDE-BY-SIDE PROGRAM COMPARISONS ---------- */'),s.indexOf('const routes=')));
run(s.slice(s.indexOf('/* Ask Vetted:'),s.indexOf('function askInit()')));
run(s.slice(s.indexOf('function playoffCoverage'),s.indexOf('const PREC=')));
const j=x=>JSON.parse(JSON.stringify(run(x)));
assert.deepEqual(j("askParse('Who develops wide receivers better, Ohio State or LSU?',D.progs)"),{teams:['Ohio State','LSU'],pos:'WR',star:''});
assert.deepEqual(j("askParse('Florida or Florida State for a three-star wide receiver?',D.progs)"),{teams:['Florida','Florida State'],pos:'WR',star:'3'});
assert.deepEqual(j("askParse('Florida State or Florida for a 3 star WR?',D.progs)"),{teams:['Florida State','Florida'],pos:'WR',star:'3'});
assert.deepEqual(j("askParse('Compare Bama and LSU',D.progs)"),{teams:['Alabama','LSU'],pos:'',star:''});
assert.match(run("askParse('who wins the 2026 playoff?',D.progs).error"),/not current/);
assert.ok(run("askParse('Florida State vs an unknown program, 3-star QB',D.progs).error"));
assert.ok(run("askParse('Florida or Florida State for a three-star recruit',D.progs).error"));
assert.ok(run("askParse('Who is transferring from LSU?',D.progs).error"));
assert.match(run("askOverall(askParse('Compare Ohio State and LSU',D.progs))"),/Ohio State has the higher/);
const cases=[['Ohio State','LSU',''],['Florida','Florida State','3']];
for(const [a,b,star] of cases){
 const groups=GS[star];
 for(const school of [a,b]){
  const records=WR.filter(r=>r[6]===school&&r[7]===school&&r[1]>=2002&&r[1]<=2023&&(!star||r[2]===+star));
  const graded=records.filter(r=>r[9]!=null&&!(r[15]&&!r[10]));
  const g=groups.find(p=>p.k===school);
  assert.equal(g.n,records.length);assert.equal(g.ge,graded.length);assert.equal(g.d,records.filter(r=>r[11]).length);
  assert.ok(Math.abs(g.v-graded.reduce((s,r)=>s+r[8]-r[9],0))<1e-8);
  console.log(school,star||'all stars','listed',g.n,'graded',g.ge,'drafted',g.d,'gap',g.v.toFixed(2),'per graded',(g.v/g.ge).toFixed(2));
 }
 const html=run(`askPosition({teams:[${JSON.stringify(a)},${JSON.stringify(b)}],pos:'WR',star:${JSON.stringify(star)}},GS[${JSON.stringify(star)}])`);
 assert.match(html,new RegExp('#find/WR/'+(star||'any')));
}
// Program comparison shares the same underlying cohorts, not a second grading formula.
context.rankG=(rank,n)=>'rank '+rank+'/'+n;context.gp=x=>x||'';
assert.deepEqual(j("pcCompareSpec('compare')"),{a:'LSU',b:'Ohio State',pos:'',star:'',invalid:false});
assert.equal(run("pcCompareHref('Texas A&M','Miami (OH)','WR','3')"),'#compare/Texas%20A%26M/Miami%20(OH)/WR/3');
assert.equal(run("pcCompareSpec(pcCompareHref('Texas A&M','Miami (OH)','WR','3').slice(1)).a"),'Texas A&M');
assert.equal(run("pcCompareSpec('compare/%ZZ/LSU/unknown/7').invalid"),true);
assert.match(run("pcCompareResult(pcCompareSpec('compare'))"),/Ohio State has the higher overall historical development score/);
assert.match(run("pcCompareResult({a:'LSU',b:'LSU',pos:'WR',star:'3'})"),/Choose two different/);
const cspec={a:'Florida',b:'Florida State',pos:'WR',star:'3'};context.cspec=cspec;
const comp=j("pcCompareCohort(cspec,GS['3'])"), direct=GS['3'];
for(const x of comp){const d=direct.find(p=>p.k===x.k);assert.equal(x.n,d.n);assert.equal(x.ge,d.ge);assert.equal(x.d,d.d);assert.equal(x.v,d.v);assert.equal(x.first,WR.filter(r=>r[6]===x.k&&r[7]===x.k&&r[1]>=2002&&r[1]<=2023&&r[2]===3&&r[11]&&+r[12]===1).length);}
assert.match(run("pcCompareResult(cspec,GS['3'])"),/Florida State leads in total/);
assert.match(run('pcCompareResult(cspec,[])'),/Not enough eligible data/);
assert.match(run('pcCompareResult(cspec,[])'),/No matching records/);
assert.match(run("askPosition({teams:['Florida','Florida State'],pos:'WR',star:'3'},GS['3'])"),/#compare\/Florida\/Florida%20State\/WR\/3/);
console.log('PASS program comparison routes, exact Finder cohorts, published grades, duplicates and missing data, Ask deep links');
for(let i=0;i<10;i++)assert.equal(run("askConsume(new Date('2026-12-14T10:00:00Z'))"),true);
assert.equal(run("askConsume(new Date('2026-12-14T11:00:00Z'))"),false);
assert.equal(run("askUsage(new Date('2026-12-15T00:00:00Z')).used"),0);
assert.equal(run("askConsume(new Date('2026-12-15T00:00:00Z'))"),true);
console.log('PASS exact prompt parsing, overlap aliases, unsupported handling, actual filtered WR/overall metrics, 10/day UTC reset');
const cv=j('playoffFieldCoverage(P.field)');assert.deepEqual([cv.n,cv.matched,cv.missing,cv.regular,cv.regularMissing],[1368,1113,255,501,37]);   // Dec. 22 refresh: 2 more regular-season playoff players have CFBD records
assert.equal(P.field.length,12);for(const p of P.field){assert.equal(p.n,p.home+p.transfer+p.juco+p.none);assert.equal(p.c.n,p.c.home+p.c.transfer+p.c.juco+p.c.none);assert.ok(D.progs.some(x=>x.name===p.t));assert.ok(Math.abs(100*p.transfer/(p.n-p.none)-p.tr)<0.051);}
console.log('PASS all 12 field roster/contributor group counts, actual transfer denominator, every report exists, total coverage');
context.app={innerHTML:''};const elements={poy:{value:'2025'},poth:{innerHTML:''},pocovhelp:{},'playoff-method':{open:false,scrollIntoView(){},querySelector(){return {focus(){}}}}};
context.document={getElementById:id=>elements[id]};
context.gp=g=>String(g);context.findCoach=n=>D.coaches.find(c=>c.name===n);context.isProv=()=>false;context.RM=true;
run(s.slice(s.indexOf('let PO=null;'),s.indexOf('function profPage('))+'\nPO=P;drawPlayoff();');
assert.match(context.app.innerHTML,/1,113 of 1,368 roster players matched \(81.4%\)/);
assert.equal((context.app.innerHTML.match(/View [^<]+ report card →/g)||[]).length,12);
assert.ok(context.app.innerHTML.includes('Recruiting record unmatched'));
assert.ok(!context.app.innerHTML.includes('Walk-on or no recruiting record'));
assert.match(context.app.innerHTML,/of 107 matched HS\/prep records/);
elements.pocovhelp.onclick();assert.equal(elements['playoff-method'].open,true);
console.log('PASS full playoff render with actual data, all 12 report buttons and working coverage-notes control');

// Actual full WR dataset verifies top result, no fabricated links for ungraded programs.
const top=GS[''].filter(p=>p.ge>=5&&!p.low).sort((a,b)=>b.v-a.v)[0];
assert.ok(top);assert.ok(run("askPosition({teams:[],pos:'WR',star:''},GS[''])").includes(top.k+' leads eligible programs'));
{const r=WR.find(x=>x[9]!=null&&x[8]>x[9]),e=6*r[9],p=6*r[8];context.extra=[{k:'Air Force',n:6,d:6*(r[11]?1:0),p,e,ge:6,first:0,v:p-e,low:e<5}]}   // six synthetic graded players at a school without a report card
const extraHtml=run("askPosition({teams:[],pos:'WR',star:''},extra)");
assert.match(extraHtml,/Air Force/);assert.match(extraHtml,/Historical report unavailable/);assert.doesNotMatch(extraHtml,/#p\/Air%20Force/);
console.log('PASS full position leaderboard and safe missing-report links');

})().catch(e=>{console.error(e);process.exitCode=1});

// A mocked interaction check executes the actual assistant controller, DOM handlers,
// and Finder route, not just the pure answer calculator.
(async()=>{
 const vm=require('node:vm'),assert=require('node:assert/strict');
 const D=readD(),W=await PRIV.worker(),s=HTML;
 const handlers={},elements={},stored={};
 const el=id=>elements[id]??(elements[id]={hidden:id==='avpanel'||id==='avtoggle',value:'',innerHTML:'',textContent:'',attrs:{},listeners:{},setAttribute(k,v){this.attrs[k]=v},focus(){this.focused=true},addEventListener(k,f){this.listeners[k]=f}});
 const ctx=vm.createContext({D,PLUR:{WR:'wide receivers'},POS:{WR:'Wide receiver'},LS2:{get:k=>stored[k],set:(k,v)=>stored[k]=v},Date,Number,console,esc:x=>String(x).replace(/&/g,'&amp;').replace(/</g,'&lt;'),enc:encodeURIComponent,location:{hash:'#home'},document:{getElementById:el},addEventListener(k,f){handlers[k]=f},api:(p,q)=>W(p,q),app:{innerHTML:''}});
 const run=x=>vm.runInContext(x,ctx);
 run(s.slice(s.indexOf('const searchNorm='),s.indexOf('function closeSearch()')));
 run(s.slice(s.indexOf('const EXP_MIN='),s.indexOf('const CL=')));
 run(s.slice(s.indexOf('const SMIN='),s.indexOf('function drawFinder(')));
 run(s.slice(s.indexOf('/* ---------- SIDE-BY-SIDE PROGRAM COMPARISONS ---------- */'),s.indexOf('const routes=')));
 run(s.slice(s.indexOf('/* Ask Vetted:'),s.indexOf('askInit();\naddEventListener')));
 run('askInit()');assert.equal(el('avtoggle').hidden,false);assert.equal(el('avpanel').hidden,true);
 el('avtoggle').onclick();assert.equal(el('avpanel').hidden,false);assert.equal(el('avquestion').focused,true);
 const submit=()=>el('avform').onsubmit({preventDefault(){}});
 el('avquestion').value='who wins the 2026 playoff?';await submit();assert.match(el('avanswer').innerHTML,/not current/);assert.match(el('avanswer').innerHTML,/#playoff/);assert.match(el('avusage').textContent,/10 of 10/);
 el('avquestion').value='How does a college football player’s hometown and high school program influence their development and chances of reaching the NFL?';await submit();assert.match(el('avanswer').innerHTML,/1.07×/);assert.match(el('avanswer').innerHTML,/#stayhome/);assert.match(el('avusage').textContent,/9 of 10/);
 el('avquestion').value='Florida or Florida State for a three-star wide receiver?';await submit();assert.match(el('avanswer').innerHTML,/Florida State ranks higher/);assert.match(el('avusage').textContent,/8 of 10/);
 ctx.api=async()=>{throw Error('fixture unavailable')};await submit();assert.match(el('avanswer').textContent,/could not load/);assert.equal(el('avsubmit').disabled,false);assert.match(el('avusage').textContent,/7 of 10/);
 for(let i=0;i<7;i++)await submit();assert.equal(el('avsubmit').disabled,true);assert.match(el('avusage').textContent,/0 of 10/);await submit();assert.match(el('avusage').textContent,/0 of 10/);
 el('avpanel').listeners.keydown({key:'Escape',preventDefault(){}});assert.equal(el('avpanel').hidden,true);assert.equal(el('avtoggle').focused,true);
 assert.equal(typeof handlers.storage,'function');
 console.log('PASS assistant controller: opt-in, focus, unsupported prompt, real answer, failed request, quota and Escape');
 Object.assign(ctx,{auxReady:true,countObserver:null,playerOpenSerial:0,window:{scrollTo(){}},stopTour(){},setNav(){},subnav(){},ALIAS:{},routes:{find(){ctx.findRendered=true}},home(){},rkMode:'programs',fType:'tr',fP:'QB',fS:'0',fSt:'LA',fFCS:true,fRk:'coach',fAll:true,fY:[2015,2018]});
 run(s.split('\n').find(l=>l.startsWith('function go(){')));
 ctx.location.hash='#find/WR/3';run('go()');assert.equal(ctx.findRendered,true);assert.equal(ctx.fP,'WR');assert.equal(ctx.fS,'3');assert.equal(ctx.fType,'hs');assert.equal(ctx.fSt,'');assert.deepEqual(Array.from(ctx.fY),[2002,2023]);
 ctx.location.hash='#find/WR/any';run('go()');assert.equal(ctx.fS,'');
 console.log('PASS Ask Vetted filtered Finder deep links and reset of prior filter state');
})().catch(e=>{console.error(e);process.exitCode=1});

// 2027 transfer window: dates, phase boundaries, and reported intentions never shown as confirmed entries.
(()=>{
 const ctx=vm0.createContext({}),a=HTML.indexOf('const PORTAL27=');vm0.runInContext(HTML.slice(a,HTML.indexOf('function rosterHTML(',a)),ctx);
 const run=x=>vm0.runInContext(x,ctx);
 assert0.deepEqual(['2027-01-03','2027-01-04','2027-02-08','2027-02-09'].map(d=>run(`portalPhase('${d}')`)),['before','open','open','after']);
 assert0.match(run("portalWindowHTML('before')"),/January 4 to February 8[\s\S]*Not open yet[\s\S]*not confirmed entries/);
 for(const ph of ['before','open','after'])assert0.match(run(`portalWindowHTML('${ph}')`),/Reported intention:[\s\S]*Confirmed entry:[\s\S]*Commitment:[\s\S]*No 2027 moves are counted/);
 console.log('PASS 2027 transfer window dates and reported, confirmed and committed wording');
})();

// Coach hire historical evidence from the committed source, not fabricated fixtures.
(()=>{
 const D=readD(),H=JSON.parse(read('hires.json')),R=JSON.parse(read('rising.json'));
 const ctx=vm0.createContext({D,H,R,window:{},enc:encodeURIComponent,esc:x=>String(x).replace(/&/g,'&amp;').replace(/</g,'&lt;'),gp:g=>g||'',f1:n=>(n>=0?'+':'')+n.toFixed(1),CATL:{dev:'Development',win:'Winning',rec:'Recruiting',lift:'Recruiting lift',port:'Transfers',ret:'Retention'}});
 const run=x=>vm0.runInContext(x,ctx);
 run(HTML.slice(HTML.indexOf('const findCoach='),HTML.indexOf('const isProv=')+HTML.slice(HTML.indexOf('const isProv=')).indexOf(';')+1));
 run(HTML.slice(HTML.indexOf('const STGK='),HTML.indexOf('function compsHTML(')));
 run(HTML.slice(HTML.indexOf('/* ---------- NEW HIRE REPORT CARDS ---------- */'),HTML.indexOf('const routes=')));
 const hist=JSON.parse(run('JSON.stringify(hireHistory(R.moves))'));
 assert0.equal(H.hires.length,24);assert0.equal(H.open.length,0);
 assert0.equal(new Set(H.hires.map(h=>h.school)).size,24);
 assert0.ok([...H.hires,...H.open].every(h=>h.source.startsWith('https://')));
 assert0.equal(H.hires.filter(h=>h.group==='up').length,4);
 assert0.equal(run("H.hires.filter(h=>findCoach(h.coach)?.g?.all).length"),7);
 assert0.deepEqual([hist.n,hist.gradeN,hist.up,hist.same,hist.down,hist.median],[28,19,10,0,9,5]);   // v1.7: school grades on schedule-adjusted winning (SRS)
 assert0.equal((hist.before*100).toFixed(2),'47.28');assert0.deepEqual(hist.years.map(x=>(100*x).toFixed(2)),['44.05','51.86','55.64']);
 assert0.match(run("hireCoach(H.hires.find(h=>h.coach==='Jeff Traylor'))"),/[A-F][+-]? · [0-9.]+\/100/);
 assert0.match(run("hireCoach(H.hires.find(h=>h.coach==='Jason Eck'))"),/Insufficient data/);
 assert0.match(run("hireCoach(H.hires.find(h=>h.coach==='Jake Dickert'))"),/Washington State \(earlier job\)/);
 assert0.equal(run("H.hires.filter(h=>hireCoach(h).includes('Insufficient data')).length"),17);
 assert0.match(run("hireHistoryHTML(hireHistory(R.moves))"),/10 higher, 0 unchanged, 9 lower/);
 const tr=H.hires.find(h=>h.coach==='Jeff Traylor').evidence,ec=H.hires.find(h=>h.coach==='Jason Eck').evidence;
 assert0.deepEqual(tr.destination,[[2025,5,7],[2026,6,6]]);
 assert0.equal(tr.footprint.origin_n,80);assert0.equal(tr.footprint.origin_home,68);assert0.equal(tr.footprint.dest_n,93);assert0.equal(tr.footprint.dest_home,70);assert0.equal(tr.footprint.overlap,84.7);
 assert0.equal(tr.comparables.pool,2);assert0.deepEqual(tr.comparables.matches.map(x=>x.coach),['Sonny Dykes','Tom Herman']);
 assert0.equal(ec.recent.w,19);assert0.equal(ec.recent.l,6);assert0.equal(ec.recent.rank,124);assert0.equal(ec.recent.prior,143);assert0.equal(ec.footprint.kind,'school');assert0.equal(ec.comparables.pool,26);
 assert0.ok(H.hires.every(h=>h.evidence.destination.length===2&&h.evidence.footprint.dest_n>=20));
 assert0.ok(H.hires.every(h=>h.evidence.recent||h.evidence.experience||D.coaches.some(c=>c.name===h.coach)));
 assert0.match(run("hireCoach(H.hires.find(h=>h.coach==='Jeff Traylor'))"),/84.7% distribution overlap/);
 assert0.match(run("hireCoach(H.hires.find(h=>h.coach==='Jason Eck'))"),/30.6% → 76.0%/);
 assert0.match(run("hireCoach(H.hires.find(h=>h.coach==='Glenn Schumann'))"),/37 NFL draft picks/);
 assert0.match(run("hireCoach(H.hires.find(h=>h.coach==='Cal'||h.school==='Cal'))"),/#p\/California/);
 const fit=H.hires.filter(h=>h.fitGrade.status==='graded'),ungraded=H.hires.filter(h=>h.fitGrade.status==='ungraded');
 assert0.equal(fit.length,10);assert0.equal(ungraded.length,14);
 assert0.deepEqual(fit.map(h=>[h.coach,h.fitGrade.grade,h.fitGrade.coverage]),[['Matt Entz','B-',75],['Chip Lindsey','B',75],['Brian Kelly','B',75],['Jake Dickert','B-',75],['Sonny Cumbie','C-',100],['Bobby Petrino','B',75],['Zach Kittley','B',75],['Lance Taylor','C',100],['Jason Eck','A+',75],['Jeff Traylor','A-',100]]);
 const weights=H.fitMethod.weights;
 for(const h of fit){
   const g=h.fitGrade;
   assert0.ok(g.games>=24&&g.parts.length>=3&&g.coverage>=75);
   assert0.equal(g.parts.reduce((a,p)=>a+p.weight,0),g.coverage);
   assert0.ok(g.parts.every(p=>weights[p.key]===p.weight&&p.score>=40&&p.score<=100&&(!p.n||p.n>=20)));
   assert0.equal(Math.round(10*g.parts.reduce((a,p)=>a+p.score*p.weight,0)/g.coverage)/10,g.score);
   assert0.equal(g.parts.some(p=>p.key==='geography'),h.evidence.footprint.kind==='coach');
   assert0.ok(g.parts.every(p=>p.key==='geography'||Number.isFinite(p.percentile)));
 }
 const eck=fit.find(h=>h.coach==='Jason Eck').fitGrade;
 assert0.ok(eck.missing.includes('geography')&&eck.parts.some(p=>p.key==='impact'&&Math.abs(p.value-45.4)<.1));
 assert0.ok(eck.parts.some(p=>p.key==='recruiting'&&p.value===19));
 assert0.match(run("hireCoach(H.hires.find(h=>h.coach==='Jason Eck'))"),/Provisional hire-fit grade A\+/);
 assert0.match(run("hireCoach(H.hires.find(h=>h.coach==='Jason Eck'))"),/Not scored:<\/b> Individual recruiting geography/);
 assert0.match(run("hireCoach(H.hires.find(h=>h.coach==='Glenn Schumann'))"),/Not graded/);
 assert0.match(run("hireCoach(H.hires.find(h=>h.coach==='Glenn Schumann'))"),/Why no grade/);
 assert0.ok(ungraded.every(h=>h.fitGrade.reason&&!h.fitGrade.grade));
 console.log('PASS ten qualified hire-fit grades, 14 ungraded, weight math, source evidence, missing geography and separate career grade');
 const sorted=JSON.parse(run("JSON.stringify(hireRows(H.hires))"));
 assert0.deepEqual(sorted.slice(0,10).map(h=>h.school),['TCU','Baylor','UL Monroe','UTSA','Western Michigan','UTEP','Michigan','Wake Forest','Maryland','New Mexico']);
 assert0.equal(sorted.slice(10).every(h=>h.fitGrade.status==='ungraded'),true);
 assert0.deepEqual(sorted.slice(10).map(h=>h.school),sorted.slice(10).map(h=>h.school).sort((a,b)=>a.localeCompare(b)));
 assert0.deepEqual(JSON.parse(run("JSON.stringify(hireRows(H.hires,'','all','B').map(h=>h.school))")),['UL Monroe','UTSA','Western Michigan','UTEP']);
 assert0.equal(run("hireRows(H.hires,'Jason Eck','up','A+').length"),1);
 assert0.equal(run("hireRows(H.hires,'Jason Eck','up','ungraded').length"),0);
 assert0.equal(run("hireRows(H.hires,'','all','ungraded').length"),14);
 assert0.match(run("hireListHTML(hireRows(H.hires))"),/Graded hires[\s\S]*Not graded/);
 assert0.match(run("hireGradeFilters(H.hires,'B')"),/data-hire-grade="B" aria-pressed="true">B \(4\)/);
 assert0.match(run("hireListHTML(hireRows(H.hires,'Jason Eck','up','ungraded'))"),/No matching hires/);
 console.log('PASS best-first hire score order, alphabetical ungraded, exact grade filters and combined search/move filters');
 console.log('PASS evidence-first raw records, geography denominators, same-state vs cross-state analogs, coordinator evidence and Cal alias');
 console.log('PASS 24 verified hires, 0 open jobs, 7 grades, 17 ungraded, 28 complete historical moves, 19 grade pairs, comparable stint evidence');
})();

// class report cards (Dec. 23): /api/class totals agree with the best-classes study (Alabama 2017: 13 drafted, 8 first-round)
(async()=>{const assert=require('assert/strict');const S=JSON.parse(read('studies.json')),W=await PRIV.worker();
 const J=await W('class',{s:'Alabama',y:2017}),o=J.o,b=S.best.find(r=>r[0]==='Alabama'&&r[1]===2017);
 assert.equal(o.dr,b[3]);assert.equal(o.r1,b[4]);assert.equal(o.n,J.p.length);assert.ok(J.p.every(r=>r[1]===2017));assert.equal(J.band,'top quarter');assert.equal(J.prev,true);assert.equal(J.next,true);
 assert.equal(Object.keys(PRIV.json('cls_by.json')).length>=20,true);
 const none=await W('class',{s:'Alabama',y:1990});assert.equal(none.o,null);assert.deepEqual(none.p,[]);
 console.log('PASS class report card totals match the best-classes study')})().catch(e=>{console.error(e);process.exitCode=1});
