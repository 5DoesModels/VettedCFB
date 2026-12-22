// Position-grade letters are computed in the page (posGrades). Serve two site folders, then:
// node engine/bootstrap/position_grades_diff.cjs OLD_PORT NEW_PORT   -> JSON list of position letter changes
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const out={};
for(const [k,port] of [['old',+process.argv[2]],['new',+process.argv[3]]]){const p=await b.newPage();await p.goto(`http://localhost:${port}/`);
 await p.waitForTimeout(1500);await p.evaluate(async()=>{D=await (await fetch('data.json')).json();_pg=null});
 out[k]=await p.evaluate(()=>Object.fromEntries(D.coaches.map(c=>[c.name,Object.fromEntries(posGrades(c).filter(x=>x[1]&&!x[7]).map(x=>[x[0],x[1]]))])));}
const ch=[];for(const n in out.old){const a=out.old[n],z=out.new[n]||{};for(const g of new Set([...Object.keys(a),...Object.keys(z)]))if(a[g]!==z[g])ch.push(`${n} ${g}: ${a[g]||'none'} → ${z[g]||'none'}`)}
console.log(JSON.stringify(ch));await b.close()})();
