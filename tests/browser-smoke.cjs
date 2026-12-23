// Isolated desktop/mobile browser smoke test. Requires Playwright and Chromium.
// No requests reach production, no data is written to the repository.
// Run: node tests/browser-smoke.cjs [static site directory]
const {chromium}=require('playwright');
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),http=require('node:http');
const site=path.resolve(process.argv[2]||path.join(__dirname,'..','site'));
const fixture=JSON.parse(fs.readFileSync(path.join(site,'roster27.json'),'utf8'));
const server=http.createServer((req,res)=>{
 try{
  const u=new URL(req.url,'http://127.0.0.1');
  if(u.pathname.startsWith('/api/')){res.writeHead(200,{'content-type':'application/json'});return res.end('{"ok":true}')}
  const target=path.resolve(site,'.'+decodeURIComponent(u.pathname==='/'?'/index.html':u.pathname));
  if(!target.startsWith(site+path.sep)||!fs.statSync(target).isFile())throw Error('not found');
  const ext=path.extname(target);res.setHeader('content-type',({'.html':'text/html; charset=utf-8','.json':'application/json','.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.png':'image/png','.ico':'image/x-icon'})[ext]||'application/octet-stream');
  fs.createReadStream(target).pipe(res);
 }catch{res.writeHead(404);res.end('Not part of static fixture')}
});
(async()=>{
 let browser;
 try{
  await new Promise((r,j)=>{server.once('error',j);server.listen(0,'127.0.0.1',r)});
  const url='http://127.0.0.1:'+server.address().port+'/';
  browser=await chromium.launch({headless:true});
  const errors=[];
  async function newPage(viewport){
   const context=await browser.newContext({viewport,reducedMotion:'reduce'});
   await context.route('**/*',route=>route.request().url().startsWith(url)?route.continue():route.abort());
   const page=await context.newPage();
   page.setDefaultTimeout(15000);page.on('pageerror',e=>errors.push(String(e)));
   await page.addInitScript(()=>{localStorage.setItem('vc_asked','1')});
   return {context,page};
  }
  const desktop=await newPage({width:1280,height:900}),p=desktop.page;
  const visit=async(page,hash,selector)=>{await page.goto(url+hash);await page.locator(selector).first().waitFor({state:'visible'})};
  const content=()=>p.locator('main').innerText();
  await visit(p,'#home','#home-team');
  const news=p.locator('[data-hpop="new"]'),newsDialog=p.getByRole('dialog',{name:"What's new"});
  await news.click();await newsDialog.waitFor();
  assert.equal(await newsDialog.locator('#news-title').evaluate(e=>document.activeElement===e),true);
  assert.equal(await newsDialog.locator('.box').count(),0); // dialog itself is the scroll container
  assert.equal(await newsDialog.evaluate(e=>e.scrollTop),0);
  const dates=await newsDialog.locator('.newsl>li>time').evaluateAll(es=>es.map(e=>e.dateTime));
  assert.ok(dates.length>=3);assert.deepEqual(dates,[...new Set(dates)].sort().reverse());
  assert.match(await newsDialog.locator('.newsl>li').first().innerText(),/Class report cards[\s\S]*New: Signing class report cards[\s\S]*Design: Faster home page/);
  assert.match(await newsDialog.locator('.newsl>li').nth(1).innerText(),/Dec\. 23, 2026[\s\S]*Fairer coach grades/);
  assert.equal(await newsDialog.getByRole('button',{name:'Close',exact:true}).count(),1);
  await newsDialog.locator('#news-title').press('Tab');assert.equal(await newsDialog.getByRole('button',{name:'Close'}).evaluate(e=>document.activeElement===e),true);
  await newsDialog.getByRole('button',{name:'Close'}).press('Escape');assert.equal(await newsDialog.isVisible(),false);
  assert.equal(await news.evaluate(e=>document.activeElement===e),true);
  await p.locator('[data-hpop="hot"]').click();await p.getByRole('dialog',{name:"What's hot"}).getByRole('link',{name:/Playoff breakdown/}).waitFor();await p.getByRole('dialog',{name:"What's hot"}).getByRole('button',{name:'Close'}).click();
  console.log('PASS desktop changelog grouping, focus, Escape, and What’s Hot unchanged');
  await p.locator('#home-team').fill('UL Lafayette');await p.locator('#home-team-form button[type=submit]').click();
  await p.waitForURL('**/#p/Louisiana');await p.locator('main h1').filter({hasText:'Louisiana'}).waitFor();
  await visit(p,'#home','#home-team');await p.locator('#home-team').fill('zzzzzz');await p.locator('#home-team-form button[type=submit]').click();assert.match(await p.locator('#home-team-status').innerText(),/No match/);
  console.log('PASS desktop homepage alias lookup and no-match state');
  await visit(p,'#roster','#r27sort');assert.equal(await p.locator('main table tr').count(),Object.keys(fixture.teams).length+1);
  await p.locator('#r27sort').selectOption('avg');await p.locator('#r27sort').selectOption('coverage');await p.locator('#r27q').fill('LSU');assert.equal(await p.locator('main table tr').count(),2);
  await p.locator('#r27c').selectOption('Big Ten');assert.equal(await p.locator('main table tr').count(),1);
  await p.locator('#r27c').selectOption('SEC');assert.equal(await p.locator('main table tr').count(),2);
  await p.getByRole('link',{name:'LSU',exact:true}).last().click();await p.waitForURL('**/#r/LSU');await p.locator('main h1').filter({hasText:'LSU'}).waitFor();assert.match(await content(),/Rating coverage/);
  await visit(p,'#r/Air%20Force','main h1');await p.getByText('Historical development grade unavailable',{exact:false}).first().waitFor();
  console.log('PASS roster sort/filter, links and unavailable historical grade');
  await visit(p,'#playoff','.pcard2');
  const cards=p.locator('.pcard2');assert.equal(await cards.count(),12);assert.match(await content(),/Recruiting record unmatched/);assert.match(await content(),/1,113 of 1,368/);
  const links=cards.getByRole('link',{name:/View .* report card/});assert.equal(await links.count(),12);
  await p.locator('#pocovhelp').click();assert.ok(await p.locator('#playoff-method').evaluate(e=>e.open));
  const href=await links.first().getAttribute('href');await links.first().click();await p.waitForURL('**/'+href);await p.locator('main h1').waitFor();
  await p.goBack();await p.locator('.pcard2').first().waitFor();console.log('PASS playoff coverage, notes, report action and back navigation');
  await visit(p,'#programs','.program-hub');await p.getByRole('link',{name:'Compare two programs',exact:true}).click();
  await p.locator('.pc-compare-table').waitFor();
  assert.equal(await p.locator('#pc-a').inputValue(),'LSU');assert.equal(await p.locator('#pc-b').inputValue(),'Ohio State');
  assert.match(await p.locator('#pc-result').innerText(),/Ohio State has the higher overall historical development score/);
  assert.equal(await p.locator('#pc-star').isDisabled(),true);
  await p.locator('#pc-a').selectOption('Florida');await p.waitForURL('**/#compare/Florida/Ohio%20State/all/any');
  await p.locator('#pc-b').selectOption('Florida State');await p.waitForURL('**/#compare/Florida/Florida%20State/all/any');
  await p.locator('#pc-pos').selectOption('WR');await p.waitForURL('**/#compare/Florida/Florida%20State/WR/any');
  await p.locator('#pc-star').selectOption('3');await p.waitForURL('**/#compare/Florida/Florida%20State/WR/3');
  await p.locator('#pc-result').getByText('Florida State leads in total draft points above expected.',{exact:false}).waitFor();
  assert.match(await p.locator('.pc-compare-table').innerText(),/Finder cohort grade/);
  assert.match(await p.locator('#pc-result').innerText(),/same school/);
  await p.locator('#pc-swap').click();await p.waitForURL('**/#compare/Florida%20State/Florida/WR/3');
  assert.equal(await p.locator('#pc-a').inputValue(),'Florida State');
  await p.locator('#pc-b').selectOption('Florida State');await p.locator('#pc-result').getByText('Choose two different programs',{exact:false}).waitFor();
  await visit(p,'#compare/Texas%20A%26M/LSU/all/any','.pc-compare-table');assert.equal(await p.locator('#pc-a').inputValue(),'Texas A&M');
  await p.locator('.pc-compare-table a').filter({hasText:'Texas A&M'}).click();await p.waitForURL('**/#p/Texas%20A%26M');
  await p.getByRole('link',{name:'Compare program',exact:true}).click();await p.locator('.pc-compare-table').waitFor();
  assert.equal(await p.locator('#pc-a').inputValue(),'Texas A&M');
  console.log('PASS comparison navigation, published grades, position/star filtering, swap, duplicate guard, encoded shareable links and report links');
  await visit(p,'#coaches','main h1');await p.getByRole('link',{name:'New hire report cards →',exact:true}).click();await p.locator('.hirecard').first().waitFor();
  assert.equal(await p.locator('.hirecard').count(),20);assert.equal(await p.locator('.hireopen>div').count(),3);
  await p.locator('#hirehistory').getByText(/\d+ higher, \d+ unchanged, \d+ lower/).waitFor();
  await p.locator('#hiregroup').selectOption('up');assert.equal(await p.locator('.hirecard').count(),3);
  await p.locator('#hireq').fill('Baylor');assert.equal(await p.locator('.hirecard').count(),1);
  assert.match(await p.locator('.hirecard').innerText(),/84.7% distribution overlap/);assert.match(await p.locator('.hirecard').innerText(),/63–28/);assert.match(await p.locator('.hirecard').innerText(),/Sonny Dykes/);assert.doesNotMatch(await p.locator('.hirecard').innerText(),/[A-F][+-]? · [0-9.]+\/100/);
  await p.locator('.hirecard summary').click();assert.match(await p.locator('.hirecard details').innerText(),/Closest graded stints to UTSA/);assert.match(await p.locator('.hirecard details').innerText(),/[A-F][+-]? · [0-9.]+\/100/);
  await p.locator('#hireq').fill('Jason Eck');const eck=p.locator('.hirecard').filter({hasText:'TCU ·'});await eck.waitFor();
  assert.match(await eck.locator('.hiregrade').innerText(),/A\+/);assert.match(await eck.locator('.hiregrade').innerText(),/75% evidence coverage/);
  assert.match(await eck.locator('.hirebreak').innerText(),/Individual recruiting geography/);
  await p.locator('#hireq').fill('');await p.locator('#hiregroup').selectOption('all');
  assert.equal(await p.locator('.hiregrade[aria-label]').count(),8);assert.equal(await p.locator('.hiregrade-unassigned').count(),12);
  const order=()=>p.locator('.hirecard').evaluateAll(es=>es.map(e=>e.dataset.hire));
  assert.deepEqual((await order()).slice(0,8),['TCU','Baylor','UTSA','Western Michigan','UTEP','Michigan','Maryland','New Mexico']);
  await p.locator('[data-hire-grade="B"]').click();assert.deepEqual(await order(),['UTSA','Western Michigan','UTEP']);
  assert.equal(await p.locator('[data-hire-grade="B"]').getAttribute('aria-pressed'),'true');
  await p.locator('#hireq').fill('Western Michigan');assert.deepEqual(await order(),['Western Michigan']);await p.locator('#hireq').fill('');
  await p.locator('[data-hire-grade="ungraded"]').click();assert.equal(await p.locator('.hirecard').count(),12);assert.equal(await p.locator('.hiregrade[aria-label]').count(),0);
  await p.locator('[data-hire-grade="all"]').click();assert.equal(await p.locator('.hirecard').count(),20);

  await p.locator('#hireq').fill('Schumann');assert.match(await p.locator('.hiregrade').innerText(),/Not graded/);
  await p.locator('#hireq').fill('');
  await p.locator('.hiremethod summary').click();assert.match(await p.locator('.hiremethod').innerText(),/15% prior win rate/);
  console.log('PASS new hire navigation, confirmed and open counts, historical cohort, search, filters and comparable evidence');
  await visit(p,'#playoff','.pcard2');
  await p.locator('#avtoggle').click();await p.locator('#avpanel').waitFor();assert.equal(await p.locator('#avquestion').evaluate(e=>e===document.activeElement),true);
  assert.ok((await p.locator('#avpanel').boundingBox()).width>=600,'larger desktop Ask Vetted panel');assert.ok((await p.locator('#avtoggle').boundingBox()).height>=56,'larger Ask button');
  await p.locator('#avquestion').fill('Who wins the 2026 playoff?');await p.locator('#avsubmit').click();assert.match(await p.locator('#avanswer').innerText(),/not current/);assert.match(await p.locator('#avusage').innerText(),/10 of 10/);
  assert.equal(await p.locator('#avanswer a[href="#playoff"]').count(),1);
  await p.locator('#avquestion').fill('How does a college football player’s hometown and high school program influence their development and chances of reaching the NFL?');await p.locator('#avsubmit').click();
  assert.match(await p.locator('#avanswer').innerText(),/1.07×/);assert.match(await p.locator('#avanswer').innerText(),/1.0[0-9]×/);assert.equal(await p.locator('#avanswer a[href="#stayhome"]').count(),1);assert.match(await p.locator('#avusage').innerText(),/9 of 10/);
  await p.locator('#avquestion').fill('What percent of three-star recruits get drafted?');await p.locator('#avsubmit').click();assert.match(await p.locator('#avanswer').innerText(),/3-star: [0-9.]+% drafted/);assert.match(await p.locator('#avusage').innerText(),/8 of 10/);
  await p.locator('[data-av-example]').nth(1).click();await p.locator('#avsubmit').click();await p.locator('#avanswer').getByText('Florida State ranks higher', {exact:false}).waitFor();assert.match(await p.locator('#avusage').innerText(),/7 of 10/);assert.equal(await p.locator('#avanswer a[href="#compare/Florida/Florida%20State/WR/3"]').count(),1);
  await p.locator('#avanswer a[href="#find/WR/3"]').click();await p.waitForURL('**/#find/WR/3');await p.locator('#fp').waitFor();assert.equal(await p.locator('#fp').inputValue(),'WR');assert.equal(await p.locator('#fs').inputValue(),'3');assert.equal(await p.locator('#avpanel').isVisible(),false);
  await p.locator('#avtoggle').click();await p.locator('#avquestion').press('Escape');assert.equal(await p.locator('#avpanel').isVisible(),false);
  await p.evaluate(()=>localStorage.setItem('vetted-ask-v1',JSON.stringify({day:new Date().toISOString().slice(0,10),used:9})));
  await p.locator('#avtoggle').click();await p.locator('#avquestion').fill('Compare Ohio State and LSU');await p.locator('#avsubmit').click();await p.locator('#avanswer').getByText('Ohio State has the higher', {exact:false}).waitFor();assert.equal(await p.locator('#avsubmit').isDisabled(),true);assert.match(await p.locator('#avusage').innerText(),/0 of 10/);
  console.log('PASS Ask Vetted end-to-end examples, unsupported prompt, filtered Finder, keyboard and quota');
  const mobile=await newPage({width:390,height:844}),m=mobile.page;
  await visit(m,'#home','#home-team');assert.ok(await m.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),'mobile homepage overflow');
  await m.locator('[data-hpop="new"]').click();
  const mobileNews=m.getByRole('dialog',{name:"What's new"});
  await mobileNews.waitFor();
  assert.ok(await mobileNews.evaluate(e=>e.scrollWidth<=e.clientWidth+2),'changelog horizontal overflow');
  await mobileNews.evaluate(e=>e.scrollTop=e.scrollHeight);
  const mobileClose=mobileNews.getByRole('button',{name:'Close',exact:true}),closeBox=await mobileClose.boundingBox();
  assert.ok(closeBox&&closeBox.y>=0&&closeBox.y+closeBox.height<=844,'changelog close should stay visible on scroll');
  await mobileClose.click();assert.equal(await mobileNews.isVisible(),false);
  console.log('PASS mobile changelog bounds and sticky close');

  await visit(m,'#hires','.hirecard');assert.ok(await m.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),'mobile hire cards overflow');
  await m.locator('[data-hire-grade="A+"]').click();assert.equal(await m.locator('.hirecard').count(),1);assert.equal(await m.locator('.hirecard').getAttribute('data-hire'),'TCU');
  await m.locator('[data-hire-grade="all"]').click();
  await m.locator('#hiregroup').selectOption('up');assert.equal(await m.locator('.hirecard').count(),3);assert.equal(await m.locator('.hiregrade[aria-label]').count(),3);
  await m.locator('.hirecard summary').first().click();assert.ok(await m.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),'mobile hire evidence overflow');
  await visit(m,'#compare/LSU/Ohio%20State/WR/any','.pc-compare-table');
  assert.equal(await m.locator('#pc-pos').inputValue(),'WR');
  assert.ok(await m.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),'mobile comparison page overflow');
  assert.ok(await m.locator('.pc-compare-table').evaluate(e=>e.scrollWidth<=e.clientWidth+2),'mobile comparison table overflow');
  await m.locator('#pc-pos').selectOption('');await m.locator('#pc-result').getByText('Ohio State has the higher',{exact:false}).waitFor();
  assert.equal(await m.locator('#pc-star').isDisabled(),true);
  console.log('PASS comparison mobile layout and filter reset');
  await m.locator('#avtoggle').click();await m.locator('#avpanel').waitFor();const box=await m.locator('#avpanel').boundingBox();assert.ok(box.x>=0&&box.y>=0&&box.x+box.width<=392&&box.y+box.height<=846,'assistant panel outside viewport');assert.ok(box.width>=370,'larger mobile Ask panel');
  await m.locator('#avquestion').fill('Compare Ohio State and LSU');await m.locator('#avsubmit').click();await m.locator('#avanswer').getByText('Ohio State has the higher',{exact:false}).waitFor();assert.ok(await m.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),'mobile answer overflow');
  await m.locator('#avclose').click();await visit(m,'#roster','#r27sort');assert.ok(await m.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),'mobile roster overflow');
  const before=await m.locator('html').getAttribute('data-vt');await m.locator('#thm').click();assert.notEqual(await m.locator('html').getAttribute('data-vt'),before);
  await visit(m,'#playoff','.pcard2');assert.ok(await m.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2),'mobile playoff overflow');
  console.log('PASS mobile home, assistant bounds and answer, roster, theme, playoff');
  {// Dec. 23 split: with players.json held back, home still draws and other pages wait without an error
   const slow=await newPage({width:390,height:844}),q=slow.page;let release;const held=new Promise(r=>release=r);
   await slow.context.route('**/players.json',async route=>{await held;route.continue()});
   await visit(q,'#home','#home-team');
   await q.goto(url+'#c/Kirby%20Smart');await q.getByText('Loading site data').first().waitFor();
   release();await q.locator('.pcard').first().waitFor();await slow.context.close();console.log('PASS home before player records; other pages wait for them')}
  {// players.json fails: home stays, other pages offer a retry instead of loading forever
   const bad=await newPage({width:390,height:844}),q=bad.page;await bad.context.route('**/players.json',r=>r.abort());
   await visit(q,'#home','#home-team');await q.goto(url+'#c/Kirby%20Smart');await q.getByText('Player data could not load').first().waitFor();
   await bad.context.close();console.log('PASS player data failure shows a retry; home unaffected')}
  assert.deepEqual(errors,[],'uncaught browser errors');console.log('PASS no uncaught browser errors');
  await desktop.context.close();await mobile.context.close();
 }finally{if(browser)await browser.close();server.close()}
})().catch(e=>{console.error(e);process.exitCode=1;server.close()});
