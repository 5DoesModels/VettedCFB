// Accessibility check (axe-core, WCAG 2.2 AA) on key pages, day and night, desktop and phone. Exits 1 on any violation.
// Needs: npm install --no-save axe-core@4 playwright. Usage: node tests/a11y_check.cjs http://localhost:8797/ (the local Worker)
const {chromium}=require('playwright');const fs=require('fs');
const AXE=fs.readFileSync(require.resolve('axe-core/axe.min.js'),'utf8'),BASE=process.argv[2]||'http://localhost:8797/';
const routes=['#home','#c/Kirby%20Smart','#p/Alabama','#rankings/coaches','#rankings/programs','#methods','#class/Iowa/2015','#pl/Cam%20Ward|2020|QB','#players','#compare'];
(async()=>{const b=await chromium.launch();let bad=0;
 for(const theme of ['light','dark'])for(const w of [1366,390]){
  const ctx=await b.newContext({viewport:{width:w,height:900},reducedMotion:'reduce'});
  await ctx.addInitScript(t=>{localStorage.setItem('vc_theme',t);localStorage.setItem('vc_asked','1')},theme);const p=await ctx.newPage();
  for(const r of routes){await p.goto(BASE+r);await p.waitForTimeout(2000);await p.addScriptTag({content:AXE});
   const v=await p.evaluate(async()=>(await axe.run(document,{runOnly:['wcag2a','wcag2aa','wcag21aa','wcag22aa']})).violations.map(x=>`${x.id} (${x.nodes.length}): ${x.nodes[0].target.join(' ')}`));
   v.forEach(x=>console.log(`FAIL ${theme} ${w} ${r} ${x}`));bad+=v.length}
  await ctx.close()}
 await b.close();console.log(bad?`${bad} accessibility violations`:'PASS accessibility: 0 violations (10 pages x day/night x 1366/390)');process.exit(bad?1:0)})();
