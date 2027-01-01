"""Build one static page per organisation (org/N.html), an index (org/index.html),
topic pages (guide/*.html, see guides.py) and sitemap.xml from data.json, so search engines can find each group.
Run from the repository root:  python3 tools/pages.py
N is the row index in data.json, the same number used by the map's #org-N links."""
import json, html, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guides, facts

BASE = 'https://twislandgood.org/'
D = json.load(open('data.json', encoding='utf-8'))
TODAY = facts.today_tw().isoformat()
F = facts.build(D)
os.makedirs('org', exist_ok=True)
e = lambda s: html.escape(str(s or ''), quote=True)

def short(n):
    return n.replace('財團法人', '').replace('社團法人', '')

CSS = """
:root{color-scheme:light;--ink:#3b2617;--hot:#b05524;--hott:#a34d1f;--line:#d9c7ad}
*{box-sizing:border-box}
body{margin:0;background:#f5ede0;color:var(--ink);font:16px/1.75 "Noto Sans TC","PingFang TC","Microsoft JhengHei",system-ui,sans-serif}
a{color:#8a3f17}
.wrap{max-width:760px;margin:0 auto;padding:28px 20px 60px}
.top{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:22px}
.brand{font:700 20px/1 "Noto Serif TC",serif;color:var(--ink);text-decoration:none}
.brand:before{content:"♥ ";color:var(--hot)}
h1{font:700 30px/1.35 "Noto Serif TC",serif;margin:0 0 10px}
h2{font:700 19px/1.4 "Noto Serif TC",serif;margin:28px 0 8px}
.tags{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 14px;padding:0;list-style:none}
.tags li{border:1px solid var(--line);border-radius:999px;padding:2px 12px;font-size:14px;background:#fbf6ec}
.lead{font-size:18px;margin:0 0 18px}
.cta{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0}
.btn{display:inline-block;padding:10px 22px;border-radius:999px;text-decoration:none;font-weight:700;border:1.5px solid var(--hot);color:var(--hott);background:#fffaf2}
.btn.main{background:var(--hot);color:#fff}
dl{display:grid;grid-template-columns:8em 1fr;gap:8px 14px;margin:0}
dt{color:#7a5a40}
dd{margin:0}
.box{margin:16px 0;padding:12px 16px;border-radius:14px;border:1.5px dashed #6b8e4e;background:#f1f5ea}
.box.inv{border-color:#c49f2e;background:#fdf6e3}
.note{font-size:14px;color:#7a5a40}
ul.list{padding-left:1.2em}
footer{margin-top:40px;border-top:1px solid var(--line);padding-top:14px;font-size:14px;color:#7a5a40}
:focus-visible{outline:3px solid #3b2617;outline-offset:3px;border-radius:4px}
.skip{position:absolute;left:-9999px}.skip:focus{left:12px;top:12px;z-index:9;background:#3b2617;color:#fff;padding:10px 16px;border-radius:10px}
.crumb{font-size:14px;margin:0 0 10px;color:#7a5a40}
.top a,.crumb a,footer a,.act a{display:inline-block;padding:6px 0}
dd small{display:block;font-size:13px;color:#7a5a40;line-height:1.5}
.open{margin:28px 0;padding:18px 20px 16px;border-radius:18px;background:#fbf6ec;border:1.5px solid #a0522d}
.open h2{margin:0 0 4px}
.open ul{list-style:none;margin:12px 0;padding:0;display:grid;gap:12px}
.open li{display:grid;grid-template-columns:7.5em minmax(0,1fr);gap:2px 14px;padding-top:12px;border-top:1px solid var(--line)}
.open li strong span{display:block;font-weight:500;font-size:13px}
.open .y span{color:#4c5a24}.open .n span{color:#7a5a40}
.open details{margin-top:8px}.open summary{cursor:pointer;font-weight:700;padding:8px 0}
.sim{display:grid;gap:10px;padding:0;margin:0;list-style:none}
.sim a{display:block;padding:12px 16px;border-radius:14px;background:#fbf6ec;border:1px solid var(--line);text-decoration:none;font-weight:700;color:var(--ink)}
.sim a:hover{border-color:var(--hot)}.sim span{display:block;font-weight:400;font-size:14px;color:#7a5a40}
.act{display:flex;flex-wrap:wrap;gap:4px 18px;margin:18px 0 0}
dd,.open li div{overflow-wrap:anywhere}
@media(max-width:520px){.wrap{padding:20px 16px 48px}h1{font-size:25px}dl{grid-template-columns:1fr;gap:2px}dt{margin-top:10px}.open li{grid-template-columns:1fr}.open li strong span{display:inline;margin-left:8px}.cta .btn{flex:1 1 40%;text-align:center}}
@media print{.cta,.act,.sim,.skip{display:none}body{background:#fff}}
"""

def head(title, desc, path, extra=''):
    return f"""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="../favicon.ico" sizes="any"><link rel="icon" href="../fav.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="../apple-touch-icon.png">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src 'self'; script-src https://static.cloudflareinsights.com; connect-src https://cloudflareinsights.com; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{BASE}{path}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{BASE}thumb.jpg">
<meta property="og:url" content="{BASE}{path}">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<style>{CSS}</style>{extra}
</head><body><a class="skip" href="#main">跳到主要內容</a><div class="wrap">
<header class="top"><a class="brand" href="../">島嶼善行</a><a href="./">全部團體列表</a></header>
"""

FOOT = """<footer>資料由島嶼善行整理，捐款前請到團體官網確認最新資訊。<a href="../guide/data.html">資料從哪裡來</a><br>
<a href="../">回到地圖</a> · <a href="./">全部團體列表</a> · 申請收錄或更新資料：<a href="mailto:contact@twislandgood.org">contact@twislandgood.org</a> · 追蹤 <a href="https://www.threads.com/@twislandgood" rel="noopener">Threads @twislandgood</a></footer></div><script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{"token": "6d94d6ad04ec4279b04513b9605f6251"}'></script></body></html>
"""

def opened(f):
    li = ''.join(f'<li class="{"y" if x["ok"] else "n"}"><strong>{e(x["t"])}<span>{"查得到" if x["ok"] else "還沒找到"}</span></strong><div>{e(x["v"])}' +
                 (f' <a href="{e(x["h"])}" rel="noopener">{"到衛福部系統查" if x["h"] == facts.SASW else "看公開資料"}</a>' if x.get('h') else '') + '</div></li>' for x in f['open'][:3])
    return f'''<section class="open" aria-labelledby="op"><h2 id="op">捐款前可以看的公開資料</h2>
<p class="note">這裡只整理查得到什麼，不是評分，也不代表團體好壞。{e(f["open"][3]["v"])}</p><ul>{li}</ul>
<details><summary>募款的錢，可以花多少在募款上？</summary><p>依<a href="{facts.LAW}" rel="noopener">公益勸募條例</a>第 17 條，辦理公開勸募的必要支出有上限：募得 1,000 萬元以下，最多 15%；超過的部分，比例更低。活動結束後 30 天內，團體要公開募得金額和收支報告（第 18 條）。這是公開勸募的規定，不包含團體其他的收入和支出。</p></details></section>'''


def similar(k, n=3):
    """同細項（沒有就同分類）裡排在後面的 n 個，到底後從頭接，讓每個團體出現的次數接近。"""
    o = D[k]
    out = []
    for key, vals in (('c2', o['c2']), ('c1', o['c1'])):
        for c in vals:
            ks = [j for j, x in enumerate(D) if c in x[key]]
            i = ks.index(k)
            for j in ks[i + 1:] + ks[:i]:
                if j not in out and len(out) < n:
                    out.append(j)
    return out


for k, o in enumerate(D):
    name = short(o['n'])
    cats = '、'.join(o['c2'] or o['c1'])
    where = o['city'] + o['town']
    title = f"{name}｜捐款方式與資料查證｜島嶼善行"
    desc = f"{o['n']}（{where}）：{o['i']}。服務對象：{'、'.join(o['c1'])}。附捐款連結" + ('、發票愛心碼' if o.get('inv') else '') + ('、物資需求' if o.get('gd') else '') + '與官方資料來源。'
    ld = {"@context": "https://schema.org", "@type": "NGO", "name": o['n'], "url": o['w'],
          "description": o['i'], "address": {"@type": "PostalAddress", "streetAddress": o['a'], "addressRegion": o['city'], "addressCountry": "TW"}}
    extra = '\n<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    f = F[k]
    dl = ''.join('<dt>' + e(r['l']) + '</dt><dd>' + (f'<a href="{e(r["h"])}" rel="noopener">{e(r["v"])}</a>' if r.get('h') else e(r['v'])) +
                 '<small>來源：' + (f'<a href="{e(r["u"])}" rel="noopener">{e(r["s"])}</a>' if r.get('u') and not r.get('h') else e(r['s'])) +
                 (f'・{e(r["d"])} 查證' if r.get('d') else '') + '</small></dd>' for r in f['rows'])
    if o['note']:
        dl += f'<dt>備註</dt><dd>{e(o["note"])}</dd>'
    tags = ''.join(f'<li>{e(c)}</li>' for c in o['c1'] + o['c2'])
    inv = f'<div class="box inv"><strong>發票愛心碼 {e(o["inv"])}</strong><br>結帳時說「要捐發票」並報這組號碼，就能把發票捐給這個團體（財政部受捐贈機關或團體清單）。<br><a href="../guide/{"animal-invoice-codes" if "動物" in o["c1"] else "invoice-codes"}.html">看更多團體的愛心碼</a></div>' if o.get('inv') else ''
    gd = f'<div class="box"><strong>可以捐物資</strong><br>{e(o["gd"]["s"])}<br><a href="{e(o["gd"]["u"])}" rel="noopener">看官方物資需求</a><br><span class="note">需求會變動，寄出前請先看官網最新公告或聯繫團體。</span><br><a href="../guide/{"animal-supplies" if "動物" in o["c1"] else "donate-goods"}.html">看更多收物資的團體</a></div>' if o.get('gd') else ''
    src = ''.join(f'<li><a href="{e(s)}" rel="noopener">{e(s)}</a></li>' for s in o['src'])
    near = ''.join(f'<li><a href="{j}.html">{e(short(D[j]["n"]))}<span>{e(D[j]["city"] + D[j]["town"])}・{e(D[j]["i"])}</span></a></li>' for j in similar(k))
    page = head(title, desc, f'org/{k}.html', extra) + f"""<main id="main">
<p class="crumb"><a href="./">全部團體</a> › <a href="./#{e(o['c1'][0])}">{e(o['c1'][0])}</a></p>
<h1>{e(o['n'])}</h1>
<ul class="tags">{tags}</ul>
<p class="lead">{e(o['i'])}</p>
<p class="note">{e(where)}・{'全國服務' if o['ar'] == '全國' else '在地服務：' + e(o['ar'])}</p>
<div class="cta">{f'<a class="btn main" href="{e(o["d"])}" rel="noopener">前往捐款</a>' if o['d'] else ''}<a class="btn" href="{e(o['w'])}" rel="noopener">看官網</a><a class="btn" href="../#org-{k}">在地圖上看</a></div>
{'' if o['d'] else '<p class="note">我們還沒找到官網的線上捐款頁，請到官網查看捐款方式。</p>'}
{opened(f)}
{inv}{gd}
<h2>基本資料</h2><dl>{dl}</dl>
<h2>資料來源</h2><ul class="list">{src}</ul>
<p class="act"><a href="../#fb-{k}">資料有誤或想補充</a><a href="../guide/data.html">我們怎麼查證</a></p>
<h2>也在做類似的事</h2><ul class="sim">{near}</ul>
<p class="note">依編號輪流列出同類團體，和推薦程度無關。</p>
</main>
""" + FOOT
    open(f'org/{k}.html', 'w', encoding='utf-8').write(page)

# index grouped by first category
groups = {}
for k, o in enumerate(D):
    groups.setdefault(o['c1'][0], []).append((k, o))
body = ''
for c, items in groups.items():
    li = ''.join(f'<li><a href="{k}.html">{e(short(o["n"]))}</a>　<span class="note">{e(o["city"] + o["town"])}・{e(o["i"])}</span></li>' for k, o in items)
    body += f'<h2 id="{e(c)}">{e(c)}（{len(items)}）</h2><ul class="list">{li}</ul>'
idx = head('全部公益團體列表｜島嶼善行', f'台灣 {len(D)} 個公益團體，依服務對象分類，附捐款連結、發票愛心碼、物資需求與官方資料來源。', 'org/') + \
      f'<main id="main"><h1>全部公益團體列表</h1><p class="lead">共 {len(D)} 個團體，依服務對象分類。每一筆都附官方資料來源。也可以看<a href="../guide/">主題整理</a>：捐發票、捐物資、捐食物。</p>{body}</main>' + FOOT
open('org/index.html', 'w', encoding='utf-8').write(idx)

def data_page():
    """guide/data.html：資料從哪裡來、查了多少、還缺什麼。數字全部由資料算出。"""
    chk = json.load(open('checks.json', encoding='utf-8'))
    n = len(D)
    got = lambda key: sum(key in g for g in chk['o'].values())
    found = lambda i: sum(x['open'][i]['ok'] for x in F)
    lk = lambda ks: '、'.join(f'<a href="../org/{k}.html">{e(short(D[k]["n"]))}</a>' for k in ks) or '沒有'
    rows = [('立案', found(0), '內政部名冊序號、官網上的立案字號，或財政部清單上的統一編號，至少一項'),
            ('公開勸募文號', found(1), '官網上列出的文號，不代表目前仍在勸募期間'),
            ('財報、捐款徵信或年度報告', found(2), '官網上有公開頁面；我們沒有審核內容'),
            ('官網捐款頁', sum(bool(o['d']) for o in D), '只收官網連過去的捐款頁'),
            ('發票愛心碼', sum(bool(o['inv']) for o in D), '逐筆比對財政部清單')]
    days = {}
    for k, o in enumerate(D):
        days.setdefault(o['v'], []).append(k)
    recent = ''.join(f'<li><strong>{e(d)}</strong>　{len(ks)} 個' + (f'：{lk(ks)}' if len(ks) <= 12 else '（第一批整理）') + '</li>' for d, ks in sorted(days.items(), reverse=True))
    body = f'''<main id="main"><p class="crumb"><a href="../">首頁</a> › <a href="./">主題整理</a></p><h1>資料從哪裡來</h1>
<p class="lead">這個網站收錄 {n} 個公益團體。這一頁說明每項資料怎麼查、查到多少，還有哪些沒查到。</p>
<h2>查到多少</h2><div class="tw"><table><thead><tr><th scope="col">項目</th><th scope="col">查到</th><th scope="col">怎麼算</th></tr></thead><tbody>{"".join(f'<tr><th scope="row">{a}</th><td>{b} / {n}</td><td>{c}</td></tr>' for a, b, c in rows)}</tbody></table></div>
<p class="note">沒查到，只表示我們還沒在公開資料裡找到，不代表團體有問題。</p>
<h2>來源</h2><ul class="list">
<li><strong>團體官網：</strong>簡介、地址、捐款頁、物資需求、財務資料、勸募文號。每個團體頁都寫了查證日期。</li>
<li><strong><a href="{e(chk['moi']['u'])}" rel="noopener">{facts.MOI}</a>：</strong>比對全國性協會的名稱和序號，{got('seq')} 個相符，比對日期 {e(chk['moi']['d'])}。地方性協會和基金會不在這份名冊裡。</li>
<li><strong><a href="{e(chk['mof']['u'])}" rel="noopener">{facts.MOF}</a>：</strong>比對愛心碼 {got('inv')} 個、統一編號 {got('tid')} 個，比對日期 {e(chk['mof']['d'])}。</li></ul>
<h2>我們沒有做的事</h2><ul class="list"><li>不評分，也不排名。清單每天輪換順序，搜尋時才依關鍵字吻合程度排列。</li>
<li>沒有審核財報內容，也沒有實地訪查。</li>
<li>沒有辦法即時知道勸募文號是否到期，請到<a href="{facts.SASW}" rel="noopener">衛福部公益勸募管理系統</a>查最新狀態。</li></ul>
<h2>還在找資料的團體</h2><p>還沒找到可以對照的政府資料：{lk([k for k in range(n) if not F[k]['open'][0]['ok']])}。</p>
<p>還沒找到線上捐款頁：{lk([k for k, o in enumerate(D) if not o['d']])}。</p>
<h2>最近查證</h2><ul class="list">{recent}</ul>
<h2>發現錯誤</h2><p>請<a href="../#about">填意見表</a>或寄信到 <a href="mailto:contact@twislandgood.org">contact@twislandgood.org</a>，附上資料來源，我們查證後更新。</p></main>
'''
    css = '<style>.tw{overflow-x:auto}table{border-collapse:collapse;width:100%}th,td{text-align:start;padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}thead th{font-size:14px;color:#7a5a40}td:nth-child(2){white-space:nowrap}</style>'
    h = head('資料從哪裡來：查證方式與來源｜島嶼善行', f'{n} 個公益團體的資料怎麼查、查到多少、還缺什麼，以及各項官方來源和比對日期。', 'guide/data.html', css)
    with open('guide/data.html', 'w', encoding='utf-8') as fp:
        fp.write(h.replace('<a href="./">全部團體列表</a>', '<a href="./">主題整理</a>') + body + FOOT.replace('href="./"', 'href="../org/"'))


data_page()
urls = [BASE, BASE + 'org/', BASE + 'guide/data.html'] + [BASE + p for p in guides.build(D, head, FOOT, short, BASE)] + [f'{BASE}org/{k}.html' for k in range(len(D))]
open('sitemap.xml', 'w', encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    ''.join(f'<url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls) + '</urlset>\n')
print(len(D), 'pages')
