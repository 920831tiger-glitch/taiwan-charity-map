// 執行：node --test tests/find.test.cjs
const test=require('node:test'),assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs');
const F=require('../lib/find.js');
const D=JSON.parse(fs.readFileSync(path.join(__dirname,'../data.json'),'utf8')).map((o,k)=>({...o,k}));
const find=q=>D.filter(o=>F.search(o,q)).map(o=>o.k);
const W=o=>({cats:[],subs:[],city:'',local:false,ways:[],cares:[],...o});

test('臺和台、全形和半形、大小寫都找得到同一批',()=>{
  assert.deepEqual(find('臺南'),find('台南'));assert.ok(find('台南').length>0);
  assert.deepEqual(find('ｔｎｒ'),find('TNR'));assert.deepEqual(find('tnr'),find('TNR'));assert.ok(find('tnr').length>=7)});
test('相近詞：無家者、浪浪、老人',()=>{
  for(const [a,b] of [['無家者','街友'],['老人','長者']]){const x=find(a);for(const k of D.filter(o=>[...o.c1,...o.c2].join().includes(b)).map(o=>o.k))assert.ok(x.includes(k),`${a} 找不到 ${D[k].n}`)}
  assert.ok(find('浪浪').length>=14)});
test('多個詞要同時符合',()=>{const k=find('台南 貓');assert.ok(k.length);for(const i of k){assert.ok(find('台南').includes(i));assert.ok(find('貓').includes(i))}});
test('愛心碼和統編要整組相同',()=>{const o=D.find(o=>o.inv&&o.tid);assert.ok(find(o.inv).includes(o.k));assert.ok(find(o.tid).includes(o.k));assert.ok(!find(o.tid.slice(0,7)).includes(o.k))});
test('名稱吻合排在簡介吻合前面',()=>{const o=D[47];assert.ok(F.search(o,'石虎').s>F.search(o,'調查').s)});
test('找不到就是空的',()=>assert.equal(find('完全不存在的詞xyz').length,0));
test('空白不會出錯',()=>assert.equal(find('   ').length,D.length));

test('每個選的對象都要符合，而且輪流出現',()=>{const r=F.recommend(D,W({cats:['動物','長者']}),1);
  assert.ok(r.every(x=>x.o.c1.includes('動物')||x.o.c1.includes('長者')));
  assert.ok(r.slice(0,4).some(x=>x.o.c1.includes('動物'))&&r.slice(0,4).some(x=>x.o.c1.includes('長者')));
  assert.equal(new Set(r.map(x=>x.o.k)).size,r.length);
  assert.equal(r.length,D.filter(o=>o.c1.includes('動物')||o.c1.includes('長者')).length)});
test('只看當地、捐發票是一定要符合的條件',()=>{
  assert.ok(F.recommend(D,W({city:'花蓮縣',local:true}),1).every(x=>F.inCity(x.o,'花蓮縣')));
  assert.ok(F.recommend(D,W({ways:['inv']}),1).every(x=>x.o.inv))});
test('細項只限制有選細項的那一類',()=>{const r=F.recommend(D,W({cats:['動物','長者'],subs:['鯨豚保育']}),1);
  assert.ok(r.some(x=>x.o.c1.includes('長者')));
  assert.ok(r.filter(x=>!x.o.c1.includes('長者')).every(x=>x.o.c2.includes('鯨豚保育')))});
test('在意的條件影響先後，沒有的會寫出來',()=>{const r=F.recommend(D,W({cares:['fin']}),1);
  const i=r.findIndex(x=>!x.o.fin);assert.ok(r.slice(0,i).every(x=>x.o.fin)&&r.slice(i).every(x=>!x.o.fin&&x.no.length===1))});
test('沒有選在意的條件時，財報和文號不影響先後',()=>{const r=F.recommend(D,W({cats:['動物']}),1);assert.equal(new Set(r.map(x=>x.s)).size,1)});
test('輪換公平：同分的團體，一年內進前五名的次數接近',()=>{
  const n={};const A=D.filter(o=>o.c1.includes('動物'));
  for(let d=0;d<365;d++){const t=new Date(Date.UTC(2027,0,1+d));const seed=t.getUTCFullYear()*10000+(t.getUTCMonth()+1)*100+t.getUTCDate();
    for(const r of F.recommend(D,W({cats:['動物']}),seed).slice(0,5))n[r.o.k]=(n[r.o.k]||0)+1}
  const avg=365*5/A.length;for(const o of A)assert.ok((n[o.k]||0)>avg*.5&&n[o.k]<avg*1.6,`${o.n} ${n[o.k]}，平均 ${avg.toFixed(0)}`)});
test('相近詞不會誤中地名：森林不會找到樹林區',()=>{for(const k of find('森林'))assert.ok(![...D[k].c1,...D[k].c2,D[k].i,D[k].n].join().includes('森林')?/樹|種樹|棲地/.test([...D[k].c2,D[k].i,D[k].n].join()):true,D[k].n)});
