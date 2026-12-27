const {chromium}=require('playwright'), assert=require('node:assert/strict'), fs=require('node:fs'),path=require('node:path'),http=require('node:http');
const site=path.resolve(__dirname,'../site');
const server=http.createServer((req,res)=>{try{
const f=path.resolve(site,'.'+new URL(req.url,'http://localhost').pathname);
if(!f.startsWith(site+path.sep)||!fs.statSync(f).isFile())throw Error();
res.setHeader('content-type',({'.html':'text/html','.js':'text/javascript','.json':'application/json'})[path.extname(f)]||'text/plain');res.end(fs.readFileSync(f));
}catch{res.writeHead(404);res.end()}});
(async()=>{let browser;try{await new Promise(r=>server.listen(0,'127.0.0.1',r));browser=await chromium.launch({headless:true});
 for(const width of [1366,390]){
 const page=await browser.newPage({viewport:{width,height:900}}),errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto('http://127.0.0.1:'+server.address().port+'/portal-intelligence.html');
 await page.locator('#board button').first().waitFor();
 assert.equal(await page.locator('#board button').count(),5);
 await page.locator('#q').fill('Sagapolutele');assert.equal(await page.locator('#board button').count(),1);
 await page.locator('#board button').click();
 await page.locator('#destination').selectOption('Indiana');
 assert.match(await page.locator('#room').innerText(),/Indiana · QB/);assert.match(await page.locator('#room').innerText(),/Hypothetical scenario/);
 await page.locator('#q').fill('nothere');assert.match(await page.locator('#board').innerText(),/No matches/);
 assert.deepEqual(errors,[]); assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await page.screenshot({path:'/tmp/vetted-portal-'+width+'.png',fullPage:true});await page.close();
 console.log('PASS portal interaction and layout '+width);
 }
}catch(e){console.error(e);process.exitCode=1}finally{if(browser)await browser.close();server.close()}})();
