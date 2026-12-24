"""Build one static page per organisation (org/N.html), an index (org/index.html),
topic pages (guide/*.html, see guides.py) and sitemap.xml from data.json, so search engines can find each group.
Run from the repository root:  python3 tools/pages.py
N is the row index in data.json, the same number used by the map's #org-N links."""
import json, html, os, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import guides

BASE = 'https://twislandgood.org/'
D = json.load(open('data.json', encoding='utf-8'))
TODAY = datetime.date.today().isoformat()
os.makedirs('org', exist_ok=True)
e = lambda s: html.escape(str(s or ''), quote=True)

def short(n):
    return n.replace('財團法人', '').replace('社團法人', '')

CSS = """
:root{color-scheme:light;--ink:#3b2617;--hot:#bc5e2b;--line:#d9c7ad}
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
.btn{display:inline-block;padding:10px 22px;border-radius:999px;text-decoration:none;font-weight:700;border:1.5px solid var(--hot);color:var(--hot);background:#fffaf2}
.btn.main{background:var(--hot);color:#fff}
dl{display:grid;grid-template-columns:8em 1fr;gap:8px 14px;margin:0}
dt{color:#7a5a40}
dd{margin:0;word-break:break-all}
.box{margin:16px 0;padding:12px 16px;border-radius:14px;border:1.5px dashed #6b8e4e;background:#f1f5ea}
.box.inv{border-color:#c49f2e;background:#fdf6e3}
.note{font-size:14px;color:#7a5a40}
ul.list{padding-left:1.2em}
footer{margin-top:40px;border-top:1px solid var(--line);padding-top:14px;font-size:14px;color:#7a5a40}
@media(max-width:520px){dl{grid-template-columns:1fr}dt{margin-top:6px}}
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
</head><body><div class="wrap">
<div class="top"><a class="brand" href="../">島嶼善行</a><a href="./">全部團體列表</a></div>
"""

FOOT = """<footer>資料由島嶼善行整理，皆附官方來源；捐款前仍建議到團體官網確認最新資訊。<br>
<a href="../">回到地圖</a> · <a href="./">全部團體列表</a> · 申請收錄或更新資料：<a href="mailto:contact@twislandgood.org">contact@twislandgood.org</a> · 追蹤 <a href="https://www.threads.com/@twislandgood" rel="noopener">Threads @twislandgood</a></footer></div><script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{"token": "6d94d6ad04ec4279b04513b9605f6251"}'></script></body></html>
"""

for k, o in enumerate(D):
    name = short(o['n'])
    cats = '、'.join(o['c2'] or o['c1'])
    where = o['city'] + o['town']
    title = f"{name}｜捐款方式與資料查證｜島嶼善行"
    desc = f"{o['n']}（{where}）：{o['i']}。服務對象：{'、'.join(o['c1'])}。附捐款連結" + ('、發票愛心碼' if o.get('inv') else '') + ('、物資需求' if o.get('gd') else '') + '與官方資料來源。'
    ld = {"@context": "https://schema.org", "@type": "NGO", "name": o['n'], "url": o['w'],
          "description": o['i'], "address": {"@type": "PostalAddress", "streetAddress": o['a'], "addressRegion": o['city'], "addressCountry": "TW"}}
    extra = '\n<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    rows = [('組織類型', e(o['t'])), ('立案狀態', e(o['st'])), ('服務地區', '全國' if o['ar'] == '全國' else '在地・' + e(o['ar'])),
            ('服務據點', '、'.join(e(c) for c in o['sv']['c']) + f'（<a href="{e(o["sv"]["u"])}" rel="noopener">官網據點列表</a>）' if o.get('sv') else ''),
            ('地址', e(o['a'])), ('官網', f'<a href="{e(o["w"])}" rel="noopener">{e(o["w"])}</a>'),
            ('立案字號', e(o['reg']) or ('官網未列；已列於財政部受捐贈團體清單' if o.get('tid') else '')), ('統一編號', e(o.get('tid')) + ('（財政部受捐贈團體清單）' if o.get('tid') else '')), ('勸募許可', e(o['per'])),
            ('財務公開', f'<a href="{e(o["fin"])}" rel="noopener">{e(o["fin"])}</a>' if o.get('fin') else ''),
            ('最後查證', e(o['v'])), ('備註', e(o['note']))]
    dl = ''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in rows if b)
    tags = ''.join(f'<li>{e(c)}</li>' for c in o['c1'] + o['c2'])
    inv = f'<div class="box inv"><strong>發票愛心碼 {e(o["inv"])}</strong><br>結帳時說「要捐發票」並報這組號碼，就能把發票捐給這個團體（財政部受捐贈機關或團體清單）。<br><a href="../guide/{"animal-invoice-codes" if "動物" in o["c1"] else "invoice-codes"}.html">看更多團體的愛心碼</a></div>' if o.get('inv') else ''
    gd = f'<div class="box"><strong>可以捐物資</strong><br>{e(o["gd"]["s"])}<br><a href="{e(o["gd"]["u"])}" rel="noopener">看官方物資需求</a><br><span class="note">需求會變動，寄出前請先看官網最新公告或聯繫團體。</span><br><a href="../guide/{"animal-supplies" if "動物" in o["c1"] else "donate-goods"}.html">看更多收物資的團體</a></div>' if o.get('gd') else ''
    src = ''.join(f'<li><a href="{e(s)}" rel="noopener">{e(s)}</a></li>' for s in o['src'])
    page = head(title, desc, f'org/{k}.html', extra) + f"""<main>
<h1>{e(o['n'])}</h1>
<ul class="tags">{tags}</ul>
<p class="lead">{e(o['i'])}</p>
<div class="cta"><a class="btn main" href="{e(o['d'] or o['w'])}" rel="noopener">前往捐款</a><a class="btn" href="../#org-{k}">在地圖上看</a></div>
{inv}{gd}
<h2>基本資料</h2><dl>{dl}</dl>
<h2>資料來源</h2><ul class="list">{src}</ul>
<p class="note">同類型團體：<a href="./#{e(o['c1'][0])}">{e(o['c1'][0])}</a>（{e(cats)}）・所在地：{e(where)}</p>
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
      f'<main><h1>全部公益團體列表</h1><p class="lead">共 {len(D)} 個團體，依服務對象分類。每一筆都附官方資料來源。也可以看<a href="../guide/">主題整理</a>：捐發票、捐物資、捐食物。</p>{body}</main>' + FOOT
open('org/index.html', 'w', encoding='utf-8').write(idx)

urls = [BASE, BASE + 'org/'] + [BASE + p for p in guides.build(D, head, FOOT, short, BASE)] + [f'{BASE}org/{k}.html' for k in range(len(D))]
open('sitemap.xml', 'w', encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    ''.join(f'<url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in urls) + '</urlset>\n')
print(len(D), 'pages')
