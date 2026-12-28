const {chromium}=require('playwright'), assert=require('node:assert/strict'), fs=require('node:fs'),path=require('node:path'),http=require('node:http');
const site=path.resolve(__dirname,'../site');
const server=http.createServer((req,res)=>{try{
let f=path.resolve(site,'.'+new URL(req.url,'http://localhost').pathname);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');
if(!f.startsWith(site+path.sep)||!fs.statSync(f).isFile())throw Error();
res.setHeader('content-type',({'.html':'text/html','.js':'text/javascript','.json':'application/json'})[path.extname(f)]||'text/plain');res.end(fs.readFileSync(f));
}catch{res.writeHead(404);res.end()}});
(async()=>{let browser;try{await new Promise(r=>server.listen(0,'127.0.0.1',r));browser=await chromium.launch({headless:true});const base='http://127.0.0.1:'+server.address().port+'/';
 for(const width of [1366,390]){
 const page=await browser.newPage({viewport:{width,height:900}}),errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto(base+'portal-intelligence.html');await page.waitForURL(/#pboard$/);   // old link redirects into the site
 await page.locator('a.prow').first().waitFor();
 assert.equal(await page.locator('a.prow').count(),5);
 await page.locator('#pbq').fill('Sagapolutele');assert.equal(await page.locator('a.prow').count(),1);
 await page.locator('a.prow').click();await page.waitForURL(/#pboard\/jaron-keawe-sagapolutele-cal$/);await page.locator('#pbrep h2').waitFor();
 if(width<900)assert.equal(await page.locator('a.prow').first().isVisible(),false,'phone: report is its own view');
 await page.locator('#pbdest').selectOption('Indiana');
 const rep=await page.locator('#pbrep').innerText();
 assert.match(rep,/Indiana: the QB room now/);assert.match(rep,/Hypothetical:/);assert.match(rep,/If he joins/i);assert.match(rep,/has not committed to Indiana/);assert.match(rep,/not verified 2027 returners/i);
 await page.goto(base+'#pboard');await page.locator('#pbq').fill('nothere');assert.match(await page.locator('#app').innerText(),/No tracked player matches/);
 assert.deepEqual(errors,[]); assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'no sideways scroll');
 await page.close();console.log('PASS portal board interaction and layout '+width);
 }
}catch(e){console.error(e);process.exitCode=1}finally{if(browser)await browser.close();server.close()}})();
