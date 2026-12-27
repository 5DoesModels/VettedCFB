const assert=require('node:assert/strict'),fs=require('node:fs'),test=require('node:test');
const p=require('../site/portal-intelligence.js');
test('finished historical transfers honor position, school and time window',()=>{
 const tr={S:['A','B'],C:['C'],rows:[[2021,0,0,'QB',10,6,1,0,1,0,0,0,1,1,0],[2025,0,0,'QB',4,3,0,0,2,0,0,0,1,1,1],[2023,1,0,'QB',5,2,1,0,3,0,0,0,1,1,0],[2022,0,0,'WR',5,2,1,0,4,0,0,0,1,1,0]]};
 assert.deepEqual(p.history(tr,'A','QB'),{n:1,drafted:1,actual:10,expected:6,unfinished:1});
 assert.equal(p.history(tr,'Z','QB').n,0);
});
test('room impact separates reported and verified, excludes intent from confirmed',()=>{
 const rows=[{id:'a',position:'QB',origin:'A',destination:'B',status:'confirmed_commitment'},{id:'b',position:'QB',origin:'A',destination:'B',status:'reported_commitment'},{id:'c',position:'QB',origin:'B',status:'announced_intent'},{id:'d',position:'QB',origin:'B',destination:'A',status:'enrolled'}];
 const v=p.impact(rows,'B','QB');assert.deepEqual([v.in.length,v.out.length,v.reportedIn.length,v.intentOut.length,v.net],[1,1,1,1,0]);
});
test('scenario does not double count a confirmed commitment',()=>{
 const rows=[{id:'a',name:'A',position:'QB',origin:'A',destination:'B',status:'confirmed_commitment'}];
 assert.equal(p.scenario(rows,rows[0],'B').delta,0);
 assert.equal(p.scenario(rows,rows[0],'C').delta,1);
});
test('small samples are labeled and no unsupported fit scores',()=>{
 assert.equal(p.sampleLabel(0),'No finished sample');assert.equal(p.sampleLabel(4),'Limited sample');assert.equal(p.sampleLabel(10),'Historical sample');
});
