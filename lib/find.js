/* 搜尋和推薦問答的計算，不碰畫面，所以可以單獨測試（tests/find.test.cjs）。
   兩者都只看「符合幾個條件」，同分時用每日輪換，不偏好任何團體。 */
(function(root){
'use strict';
/* 同一行裡的詞互相找得到；只放意思確實相通的詞 */
const SYN=[
 ['狗','犬','狗狗','毛孩','浪浪'],['貓','喵','貓咪','毛孩','浪浪'],['流浪動物','浪浪','流浪犬貓','流浪貓','流浪狗','流浪貓狗','流浪犬'],
 ['結紮','絕育','TNR'],['領養','認養','送養'],
 ['街友','無家者','遊民','流浪漢'],['老人','長者','長輩','銀髮','獨老','高齡'],['失智','阿茲海默'],['長照','長期照顧','日照'],['送餐','共餐'],
 ['小孩','兒童','孩子','兒少','孩童','青少年'],['孤兒','育幼院','兒少安置'],['家扶','兒童暨家庭扶助'],['早療','早期療育','發展遲緩'],['課輔','課後輔導','課後'],['偏鄉','偏遠'],
 ['身障','身心障礙','殘障'],['智能障礙','心智障礙','唐氏症','智能與發展障礙'],['聾','聽障','聽損','聾啞'],['盲','視障','失明'],['自閉','自閉症','星兒'],['輪椅','肢體障礙','脊髓損傷','肢障'],['燒傷','燙傷','燒燙傷','顏損'],
 ['癌','癌症','腫瘤','抗癌'],['憂鬱','憂鬱症','心理健康','自殺防治','精神'],['罕病','罕見疾病'],['愛滋','HIV','感染者'],['安寧','臨終','善終'],
 ['窮','貧困','弱勢','清寒','低收入'],['食物','食物銀行','剩食','惜食'],['急難','急難救助'],
 ['家暴','家庭暴力','性侵','受暴'],['女性','婦女','性別'],
 ['環保','環境','減塑','回收'],['海洋','淨灘','海廢','海龜','鯨豚'],['鯨豚','海豚','鯨魚'],['鳥','鳥類','野鳥'],['樹','森林','種樹','棲地'],['暖化','氣候','能源','減碳'],
 ['教育','學習','助學'],['救災','災害','地震','風災','急難救助'],['國外','國際','海外'],['義診','偏鄉醫療']
];
const norm=s=>String(s??'').normalize('NFKC').toLowerCase().replace(/臺/g,'台');
const words=q=>norm(q).split(/[\s,，、;；]+/).filter(Boolean);
const SYNN=SYN.map(g=>g.map(norm));
const alts=w=>{const a=new Set([w]);for(const g of SYNN)if(g.includes(w))g.forEach(x=>a.add(x));return [...a]};
const FIELDS=[['名稱',5,o=>o.n],['細項',4,o=>o.c2.join(' ')],['服務對象',3,o=>o.c1.join(' ')],['簡介',2,o=>o.i],['地點',2,o=>[o.city+o.town,o.a,o.sv?o.sv.c.join(' '):''].join(' ')],['愛心碼',5,o=>o.inv||'',1],['統一編號',5,o=>o.tid||'',1]];
const idx=new WeakMap();
const index=o=>{let x=idx.get(o);if(!x){x=FIELDS.map(([l,w,f,exact])=>({l,w,exact,t:norm(f(o))}));idx.set(o,x)}return x};
/* 每個詞都要找到；回傳 null 或 {s:吻合程度, hit:[[在哪裡, 找到的詞, 是不是相近詞]]} */
function search(o,q){
  const ws=words(q);let s=0;const hit=[];
  for(const w of ws){let best=null;
    for(const a of alts(w))for(const f of index(o)){
      if(f.exact?f.t!==a:!f.t.includes(a))continue;
      if(a!==w&&f.l==='地點')continue;   /* 「森林→樹」不要找到樹林區 */
      const v=f.w+(a===w?1:0);if(!best||v>best.v)best={v,l:f.l,a,near:a!==w}}
    if(!best)return null;s+=best.v;hit.push([best.l,best.a,best.near])}
  return {s,hit};
}
const hsh=(k,seed)=>{let h=(k+1)*2654435761^seed;h=Math.imul(h^(h>>>16),2246822507);h=Math.imul(h^(h>>>13),3266489909);return (h^(h>>>16))>>>0};
const inCity=(o,c)=>o.city===c||!!(o.sv&&o.sv.c.includes(c));
const WAYS={d:o=>!!o.d,inv:o=>!!o.inv,gd:o=>!!o.gd};
const CARES={per:[o=>!!o.per,'官網列有勸募文號'],fin:[o=>!!o.fin,'官網有財報或徵信頁'],gov:[o=>!!(o.reg||o.seq||o.tid),'有政府資料可對照']};
/* W={cats,subs,city,local,ways,cares}。cats/subs/ways/local 是一定要符合；city/cares 是優先。 */
function recommend(D,W,seed){
  const subs=W.subs||[],out=[];
  for(const o of D){
    const cats=W.cats.filter(c=>o.c1.includes(c));
    if(W.cats.length&&!cats.length)continue;
    if(subs.length){const need=W.cats.filter(c=>D.some(x=>x.c1.includes(c)&&x.c2.some(s=>subs.includes(s))));
      const free=cats.filter(c=>!need.includes(c));
      if(!free.length&&!o.c2.some(s=>subs.includes(s)))continue}
    if(W.city&&W.local&&!inCity(o,W.city))continue;
    if(W.ways.length&&!W.ways.some(w=>WAYS[w](o)))continue;
    let s=0;const yes=[],no=[];
    yes.push(...(subs.length&&o.c2.some(x=>subs.includes(x))?o.c2.filter(x=>subs.includes(x)):cats));
    if(W.city){if(o.city===W.city){s+=2;yes.push('會址在'+W.city)}else if(inCity(o,W.city)){s+=2;yes.push(W.city+'有服務據點')}else if(o.ar==='全國'){s+=1;yes.push('全國服務')}}
    for(const c of W.cares){const [f,l]=CARES[c];if(f(o)){s++;yes.push(l)}else no.push(l)}
    out.push({o,s,yes,no,cats});
  }
  out.sort((a,b)=>b.s-a.s||hsh(a.o.k,seed)-hsh(b.o.k,seed));
  if(W.cats.length<2)return out;
  /* 選了好幾種對象：每種輪流取一個，不會全部都是同一種 */
  const left=new Set(out),res=[];
  while(left.size)for(const c of W.cats)for(const r of left)if(r.cats.includes(c)){res.push(r);left.delete(r);break}
  return res;
}
const Find={norm,words,alts,search,hsh,inCity,recommend,WAYS,CARES};
if(typeof module==='object'&&module.exports)module.exports=Find;else root.Find=Find;
})(globalThis);
