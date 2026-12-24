import csv,json,re,shutil
rows=list(csv.DictReader(open('/mnt/project-files/charity-map/taiwan_orgs.csv',encoding='utf-8-sig')))
T=json.load(open('/mnt/project-files/charity-map/tools/towns.json'))
GD=json.load(open('/mnt/project-files/charity-map/tools/goods.json',encoding='utf-8'))
# 會址以外也有服務據點的縣市（官網服務據點頁）
SV=json.load(open('/mnt/project-files/charity-map/tools/svc.json',encoding='utf-8'))
TID=json.load(open('/mnt/project-files/charity-map/tools/tid.json',encoding='utf-8'))
out=[];bad=[]
for r in rows:
    a=r['地址'].replace('臺','台')
    m=re.match(r'(?:\d+)?(..[市縣])(.{1,3}?[區鄉鎮市])',a)
    ll=T.get(m.group(1)+m.group(2)) if m else None
    if not ll: bad.append(a)
    out.append({'n':r['名稱'],'t':r['組織類型'],'c1':r['第一層分類'].split(';'),'c2':[x for x in r['第二層細項'].split(';') if x],
      'a':r['地址'],'city':m.group(1) if m else '','town':m.group(2) if m else '','ll':ll,'i':r['簡介'],'w':r['官網'],'d':r['捐款頁'],'reg':r['立案字號'],'per':r['公益勸募許可文號'],
      'seq':r['內政部名冊序號'],'st':r['立案狀態'],'src':[x for x in r['資料來源'].split(';') if x],'v':r['最後查證日期'],'fin':r.get('財務公開連結',''),'ar':r['服務地區'],'inv':r.get('發票捐贈碼',''),'note':r['備註'],'gd':GD.get(r['名稱']),'sv':SV.get(r['名稱']),'tid':TID.get(r['名稱'],'')})
json.dump(out,open('/mnt/project-files/charity-map/site/data.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
pass
print(len(out),bad)
