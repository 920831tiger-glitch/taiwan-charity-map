// 用真的瀏覽器走一遍主要流程。需要 playwright 和 Chromium。
// 執行：node --test tests/site.test.cjs
const {describe,it:test,before,after}=require('node:test'),assert=require('node:assert/strict'),http=require('node:http'),fs=require('node:fs'),path=require('node:path');
const {chromium}=require('playwright');
const ROOT=path.join(__dirname,'..'),T={'.html':'text/html','.js':'text/javascript','.json':'application/json','.svg':'image/svg+xml','.png':'image/png','.ico':'image/x-icon'};
let srv,br,U;const D=JSON.parse(fs.readFileSync(path.join(ROOT,'data.json'),'utf8'));
before(async()=>{srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=path.join(ROOT,p);
  if(!f.startsWith(ROOT)||!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r)}).listen(0,'127.0.0.1');
  await new Promise(r=>srv.once('listening',r));U=`http://127.0.0.1:${srv.address().port}/`;br=await chromium.launch()});
after(async()=>{await br?.close();srv?.close()});
async function open(t,url='',{wiz=false,...o}={}){
  const c=await br.newContext({viewport:{width:390,height:844},hasTouch:true,isMobile:true,reducedMotion:'reduce',locale:'zh-TW',...o});
  const p=await c.newPage(),err=[];p.on('pageerror',e=>err.push(e.message));p.on('console',m=>{if(/Content Security|Refused/.test(m.text()))err.push(m.text())});
  await c.route(u=>u.hostname!=='127.0.0.1',r=>r.abort());
  if(!wiz)await p.addInitScript(()=>localStorage.setItem('cmapWiz','1'));
  await p.goto(U+url);await p.waitForFunction(()=>!document.getElementById('load'));
  t.after(async()=>{await c.close();assert.deepEqual(err,[])});return p}
const desk={viewport:{width:1280,height:800},hasTouch:false,isMobile:false};
const sum=p=>p.locator('#sum').textContent();
const focus=p=>p.evaluate(()=>{const a=document.activeElement;return a.dataset.k??a.tagName+(a.id?'#'+a.id:'')});

describe('網站',{concurrency:5},()=>{
test('手機：打開團體再按上一頁，回到清單原來的位置',async t=>{const p=await open(t);
  const it=p.locator('.item:not(.spotb)').nth(6),k=await it.getAttribute('data-k');await it.click();
  assert.equal(await p.evaluate(()=>location.hash),'#org-'+k);assert.equal(await p.locator('.det h2').textContent(),D[k].n);assert.equal(await focus(p),'H2');
  await p.goBack();await p.waitForSelector('.item');assert.equal(await p.evaluate(()=>location.hash),'');assert.equal(await focus(p),k);
  assert.ok(await p.evaluate(()=>document.getElementById('body').scrollTop)>100)});
test('按畫面上的回到清單，再按瀏覽器上一頁，不會跳回團體',async t=>{const p=await open(t);
  await p.locator('.item').first().click();await p.locator('[data-back]').click();await p.waitForFunction(()=>location.hash==='');
  await p.locator('.item').nth(2).click();assert.match(await p.evaluate(()=>location.hash),/^#org-\d+$/);assert.equal(await p.evaluate(()=>history.length),3)});
test('直接打開團體連結；關於和意見表連結',async t=>{const p=await open(t,'#org-47',desk);
  assert.equal(await p.locator('.det h2').textContent(),'台灣石虎保育協會');
  await p.locator('.opn').waitFor();assert.ok(!/路|街|號\d*樓/.test(await p.locator('.det .addr').first().textContent()));
  await p.evaluate(()=>{location.hash='#fb-3'});await p.waitForSelector('#fbo');assert.equal(await p.locator('#fbo').inputValue(),D[3].n)});
test('詳細頁的每個欄位都有來源',async t=>{const p=await open(t,'#org-1',desk);await p.locator('.opn').waitFor();
  const n=await p.locator('.det dd').count(),m=await p.locator('.det dd small').count();assert.ok(m>=8);assert.ok(n-m<=1)});
test('搜尋：相近詞、標示原因、沒有結果時可以放寬',async t=>{const p=await open(t,'',desk);
  await p.fill('#q','無家者');await p.waitForFunction(()=>document.querySelector('.hit'));assert.match(await p.locator('.hit').first().textContent(),/街友/);
  await p.selectOption('#city','澎湖縣');await p.waitForSelector('[data-relax]');
  const b=p.locator('[data-relax=city]'),n=+/(\d+) 個/.exec(await b.textContent())[1];await b.click();assert.match(await sum(p),new RegExp(`^${n} 個`));
  await p.fill('#q','zzzz');await p.waitForSelector('[data-q]');await p.locator('[data-q=失智]').click();assert.equal(await p.inputValue('#q'),'失智');assert.ok(await p.locator('.item').count()>0)});
test('推薦問答：結果數和地圖上顯示的一樣，焦點不會跑到後面',async t=>{const p=await open(t,'',{wiz:true});
  await p.waitForSelector('#wcard h2');await p.locator('[data-wcat=動物]').click();await p.locator('[data-wcat=長者]').click();await p.locator('.wsubs summary').click();assert.ok(await p.locator('[data-wsub]').count()>5);await p.locator('[data-wsub]').first().click();await p.locator('[data-wsub]').first().click();
  for(let i=0;i<40;i++){await p.keyboard.press('Tab');assert.ok(await p.evaluate(()=>document.activeElement===document.body||!!document.activeElement.closest('#wiz')))}
  await p.locator('[data-wnext]').click();assert.ok(await p.locator('[data-wlocal]').isDisabled());await p.selectOption('#wcity','台北市');await p.locator('[data-wlocal]').click();
  await p.locator('[data-wnext]').click();await p.locator('[data-wway=inv]').click();await p.locator('[data-wcare=fin]').click();await p.locator('[data-wnext]').click();
  const n=+/(\d+) 個/.exec(await p.locator('#wq').textContent())[1],a=await p.locator('.wr h3').first().textContent();assert.ok(n>5);
  await p.locator('[data-wmore]').click();assert.notEqual(await p.locator('.wr h3').first().textContent(),a);
  await p.locator('[data-wall]').click();assert.match(await sum(p),new RegExp(`^${n} 個`));await p.locator('[data-only]').click();assert.match(await sum(p),new RegExp(`^${D.length} 個`))});
test('Esc 關閉問答後，後面的內容可以操作',async t=>{const p=await open(t,'',{wiz:true,...desk});await p.waitForSelector('#wcard h2');await p.keyboard.press('Escape');assert.ok(await p.locator('#wiz').isHidden());await p.locator('.item').first().click();assert.equal(await focus(p),'H2')});
test('鍵盤：跳過地圖、分類按鈕保留焦點、面板高度可調',async t=>{const p=await open(t);
  await p.keyboard.press('Tab');assert.equal(await focus(p),'A#skip');await p.keyboard.press('Enter');assert.equal(await focus(p),'INPUT#q');
  await p.locator('#tabs .tab').nth(2).focus();await p.keyboard.press('Enter');assert.equal(await p.evaluate(()=>document.activeElement.dataset.v),'長者');
  const h=()=>p.evaluate(()=>document.getElementById('panel').getBoundingClientRect().height);const a=await h();await p.locator('#grab').focus();await p.keyboard.press('Enter');await p.waitForTimeout(300);assert.notEqual(await h(),a)});
test('分享連結指到正式網站的團體頁',async t=>{const p=await open(t,'#org-5',desk);await p.locator('[data-share]').click();assert.equal(await p.inputValue('#shurl'),'https://twislandgood.org/org/5.html')});
for(const [w,h] of [[320,640],[390,844],[844,390],[768,1024],[1280,800]])test(`${w}x${h}：沒有橫向溢出，主要按鈕夠大`,async t=>{
  const p=await open(t,'',{viewport:{width:w,height:h}});
  const r=await p.evaluate(()=>{const b=document.getElementById('body');return {x:document.documentElement.scrollWidth-innerWidth,b:b.scrollWidth-b.clientWidth,bh:b.clientHeight,
    small:[...document.querySelectorAll('.head button,.head select,.head input,.head a,.tab,.zoom button')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<43.5).map(e=>e.id||e.textContent)}});
  assert.ok(r.x<=0&&r.b<=0,JSON.stringify(r));assert.deepEqual(r.small,[]);assert.ok(r.bh>=(h<700?120:150),'清單高度 '+r.bh);
  for(const u of ['org/47.html','org/96.html','guide/data.html']){await p.goto(U+u);assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),u)}});
});
