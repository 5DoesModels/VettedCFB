// Isolated desktop/mobile browser smoke test. Requires Playwright and Chromium, and the site running in the real Worker
// (player data comes from its API since Dec. 23, 2026): `npx --yes wrangler@4 dev --port 8797 --local` in the repo.
// Run: node tests/browser-smoke.cjs [Worker URL, default http://127.0.0.1:8797/]
// No requests reach production; the local Worker writes contact/role test rows to its local D1 only.
const {chromium}=require('playwright');
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const site=path.join(__dirname,'..','site');
const fixture=JSON.parse(fs.readFileSync(path.join(site,'roster27.json'),'utf8'));
const url=(process.argv[2]||'http://127.0.0.1:8797/').replace(/\/?$/,'/');
const server={close(){}};
(async()=>{
 let browser;
 try{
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
  await p.getByRole('link',{name:'LSU',exact:true}).last().click();await p.waitForURL('**/#r/LSU');await p.locator('main h1').filter({hasText:'LSU'}).waitFor();await p.getByText('Rating coverage',{exact:false}).first().waitFor();   // the team's lists load from /api/r27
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
  assert.equal(await p.locator('.hirecard').count(),24);assert.equal(await p.locator('.hireopen>div').count(),0);assert.match(await p.locator('.hireopen').innerText(),/No open FBS jobs/);
  await p.locator('#hirehistory').getByText(/\d+ higher, \d+ unchanged, \d+ lower/).waitFor();
  await p.locator('#hiregroup').selectOption('up');assert.equal(await p.locator('.hirecard').count(),4);
  await p.locator('#hireq').fill('Baylor');assert.equal(await p.locator('.hirecard').count(),1);
  assert.match(await p.locator('.hirecard').innerText(),/84.7% distribution overlap/);assert.match(await p.locator('.hirecard').innerText(),/63–28/);assert.match(await p.locator('.hirecard').innerText(),/Sonny Dykes/);assert.doesNotMatch(await p.locator('.hirecard').innerText(),/[A-F][+-]? · [0-9.]+\/100/);
  await p.locator('.hirecard summary').click();assert.match(await p.locator('.hirecard details').innerText(),/Closest graded stints to UTSA/);assert.match(await p.locator('.hirecard details').innerText(),/[A-F][+-]? · [0-9.]+\/100/);
  await p.locator('#hireq').fill('Jason Eck');const eck=p.locator('.hirecard').filter({hasText:'TCU ·'});await eck.waitFor();
  assert.match(await eck.locator('.hiregrade').innerText(),/A\+/);assert.match(await eck.locator('.hiregrade').innerText(),/75% evidence coverage/);
  assert.match(await eck.locator('.hirebreak').innerText(),/Individual recruiting geography/);
  await p.locator('#hireq').fill('');await p.locator('#hiregroup').selectOption('all');
  assert.equal(await p.locator('.hiregrade[aria-label]').count(),10);assert.equal(await p.locator('.hiregrade-unassigned').count(),14);
  const order=()=>p.locator('.hirecard').evaluateAll(es=>es.map(e=>e.dataset.hire));
  assert.deepEqual((await order()).slice(0,10),['TCU','Baylor','UL Monroe','UTSA','Western Michigan','UTEP','Michigan','Wake Forest','Maryland','New Mexico']);
  await p.locator('[data-hire-grade="B"]').click();assert.deepEqual(await order(),['UL Monroe','UTSA','Western Michigan','UTEP']);
  assert.equal(await p.locator('[data-hire-grade="B"]').getAttribute('aria-pressed'),'true');
  await p.locator('#hireq').fill('Western Michigan');assert.deepEqual(await order(),['Western Michigan']);await p.locator('#hireq').fill('');
  await p.locator('[data-hire-grade="ungraded"]').click();assert.equal(await p.locator('.hirecard').count(),14);assert.equal(await p.locator('.hiregrade[aria-label]').count(),0);
  await p.locator('[data-hire-grade="all"]').click();assert.equal(await p.locator('.hirecard').count(),24);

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
  await m.locator('#hiregroup').selectOption('up');assert.equal(await m.locator('.hirecard').count(),4);assert.equal(await m.locator('.hiregrade[aria-label]').count(),4);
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
  {// player cards come from /api/players: held back, the coach page draws with placeholders that fill in place
   const slow=await newPage({width:390,height:844}),q=slow.page;let release;const held=new Promise(r=>release=r);
   await slow.context.route('**/api/players?*',async route=>{await held;route.continue()});
   await q.goto(url+'#c/Kirby%20Smart');await q.locator('.pcard').first().waitFor();await q.getByText('Loading player card',{exact:false}).first().waitFor();
   release();await q.locator('.hml .tag .nm').first().waitFor();assert.equal(await q.locator('[data-pid]').count(),0);await slow.context.close();console.log('PASS coach page draws before player cards; placeholders fill in place')}
  {// the data API fails: pages offer a retry or say the card could not load, never load forever; home unaffected
   const bad=await newPage({width:390,height:844}),q=bad.page;await bad.context.route('**/api/**',r=>r.request().method()==='GET'?r.abort():r.continue());
   await visit(q,'#home','#home-team');await q.goto(url+'#class/Iowa/2015');await q.getByText('The class could not load',{exact:false}).first().waitFor();
   await q.goto(url+'#c/Kirby%20Smart');await q.getByText('This player card could not load',{exact:false}).first().waitFor();
   await bad.context.close();console.log('PASS data API failure shows a retry or a clear message; home unaffected')}
  {// Dec. 23 private data: every view whose data moved behind the Worker shows the same names and numbers as before
   const {page:d,context:dc}=await newPage({width:1280,height:900});const txt=sel=>d.locator(sel).first().innerText();
   await d.goto(url+'#home');await d.waitForFunction(()=>document.querySelectorAll('#hwall .set:first-child .tag').length===8);console.log('PASS home wall: 8 overachiever cards from the API');
   await d.locator('#hq').fill('Smith');const sr=d.locator('#hr');await sr.getByText('Alex Smith').waitFor();assert.match(await sr.innerText(),/Alex Smith\s*2002 · QB · Utah · pick #1[\s\S]*Jason Smith\s*2004 · OL · Baylor · pick #2/);assert.equal(await sr.locator('button[data-pl]').count(),7);
   await d.locator('#hq').fill('Cam Ward');await sr.locator('button[data-pl^="Cam Ward|2020"]').click();const pop=d.locator('.playerpop');await pop.waitFor();
   assert.match(await pop.innerText(),/Shared by playing time: Incarnate Word 25%, Washington State 50%, Miami 25%/);assert.match(await pop.innerText(),/Pick\s*#1/);await pop.getByRole('button',{name:'Close'}).click();
   console.log('PASS search to player card (top matches, shared credit, pick)');
   await visit(d,'#class/Iowa/2015','table.pl');assert.match(await txt('main'),/20 signees · 3 drafted · 2 transferred out/);assert.equal(await d.locator('table.pl tr').count(),21);
   await visit(d,'#c/Kirk%20Ferentz','button[data-cls="2015|Iowa"]');await d.locator('button[data-cls="2015|Iowa"]').click();await d.locator('tr.clsx table').waitFor();assert.match(await txt('tr.clsx'),/Iowa 2015 class: 20 signees/);
   console.log('PASS class page and class-table rows (Iowa 2015: 20 signees, 3 drafted)');
   await visit(d,'#c/Kirby%20Smart','[data-why^="pos:"]');await d.locator('[data-why^="pos:"]').first().click();await d.locator('#whypl table').waitFor();assert.match(await txt('#whypl'),/His quarterbacks \(14\)/);
   await d.locator('.ask.pop [data-x]').click();console.log('PASS coach card position players list (Kirby Smart: 14 quarterbacks)');
   await visit(d,'#rankings/position','#lp');await d.locator('#lt b').first().waitFor();assert.match(await txt('#lt'),/Alabama has developed wide receivers best: \+406 draft points above expected from 43 players, 11 drafted \(2\.01×\)/);
   await d.locator('#lp').selectOption('QB');await d.waitForFunction(()=>/quarterbacks/.test(document.getElementById('lt').innerText));console.log('PASS position leaderboards (WR: Alabama +406 from 43 players)');
   await visit(d,'#find/WR/3','#fo .take');assert.match(await txt('#fo'),/2,199 3-star wide receivers signed with college programs \(signed 2002–2023\)\. 165 were drafted \(7\.5%\), and 145 entered the transfer portal/);
   const row=d.locator('#fo details.row').first();await row.locator('summary').click();await row.locator('table.pl').waitFor();assert.ok(await row.locator('table.pl tr').count()>5);
   console.log('PASS position lists in Find a Program (WR 3-star totals; a program opens its players)');
   await visit(d,'#find','#fp');await d.locator('[data-ty="juco"]').first().click();await d.locator('#jt b').waitFor();assert.match(await txt('#jt'),/Utah got the most out of JUCO players signed 2002–2023: 16 of 89 drafted, \+346/);
   await d.locator('#jl details').first().locator('summary').click();await d.locator('#jl details .tag .nm').first().waitFor();
   await d.locator('[data-ty="tr"]').first().click();await d.locator('#tt2 b').waitFor();assert.match(await txt('#tt2'),/Oregon has the best record with transfers like this: 17 of 35 drafted, \+236/);
   await visit(d,'#transfers','#ts');await d.locator('#ts').selectOption('Alabama');await d.locator('#tp').selectOption('WR');await d.locator('#to3 .take').waitFor();assert.match(await txt('#to3'),/stayed at least 3 years were drafted 40% of the time\. That's 1\.96×/);
   console.log('PASS JUCO, transfer and stay pages (Utah +346, Oregon +236, Alabama WR 40%)');
   await visit(d,'#predictions','#ro .take');assert.match(await txt('#ro'),/4,170 players from the 2026 class still in college/);assert.match(await txt('#ro details'),/Keisean Henderson/);
   await d.locator('#ro details').first().locator('summary').click();await d.locator('#ro details .sheet').first().waitFor();assert.match(await txt('#ro details .sheet'),/Hometown/);
   await d.locator('[data-pm="calc"]').click();await d.locator('#co table').waitFor();console.log('PASS current players list, card and the historical outcomes calculator');
   await visit(d,'#r/Alabama','main table.pl');assert.match(await txt('main'),/20 listed commits \(1 five-star, 3 four-star\)/);assert.match(await txt('main'),/Osani Gayles/);
   console.log('PASS 2027 roster team page (Alabama: 20 commits, player list)');
   await visit(d,'#nfl','#nl details');await d.locator('#nl details').first().locator('summary').click();await d.locator('#nl details .sheet h3').first().waitFor();assert.match(await txt('main'),/Aaron Donald tops the list/);
   console.log('PASS NFL careers page lists and school detail');
   await dc.close()}
  assert.deepEqual(errors,[],'uncaught browser errors');console.log('PASS no uncaught browser errors');
  await desktop.context.close();await mobile.context.close();
 }finally{if(browser)await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1;server.close()});
