"""Check every donation page, goods page and official site in data.json.
Writes a Markdown report to linkcheck.md and exits 0; prints DEAD=n for the workflow."""
import json, urllib.parse, urllib.request, urllib.error, ssl, socket, os, concurrent.futures as cf

D = json.load(open('data.json', encoding='utf-8'))
UA = {'User-Agent': 'Mozilla/5.0 (compatible; charity-map-linkcheck)'}

def check(url):
    for _ in range(2):
        try:
            req = urllib.request.Request(urllib.parse.quote(url, safe=':/?&=%#+,;@~'), headers=UA)
            with urllib.request.urlopen(req, timeout=25) as r:
                return r.status, ''
        except urllib.error.HTTPError as e:
            return e.code, ''
        except (ssl.SSLError, urllib.error.URLError) as e:
            reason = getattr(e, 'reason', e)
            if isinstance(reason, ssl.SSLError) or 'CERTIFICATE' in str(reason).upper():
                return 'ssl', str(reason)[:80]
            last = str(reason)[:80]
        except Exception as e:
            last = str(e)[:80]
    return 'down', last

jobs = []
for k, o in enumerate(D):
    for kind, u in (('捐款頁', o.get('d')), ('物資頁', (o.get('gd') or {}).get('u')), ('官網', o.get('w'))):
        if u: jobs.append((k, o['n'], kind, u))
with cf.ThreadPoolExecutor(8) as ex:
    res = list(ex.map(lambda j: (j, check(j[3])), jobs))

dead, warn = [], []
for (k, n, kind, u), (st, why) in res:
    if st in (404, 410, 'down') or (isinstance(st, int) and st >= 500):
        dead.append(f'| {k} | {n} | {kind} | {st} | {u} |')
    elif st == 'ssl' or st in (401, 403, 429):
        warn.append(f'| {k} | {n} | {kind} | {st} | {u} |')
hdr = '| # | 團體 | 連結 | 結果 | 網址 |\n|---|---|---|---|---|\n'
out = f'# 每月連結健檢\n\n共檢查 {len(jobs)} 個連結。\n\n## 可能失效（{len(dead)}）\n\n請用瀏覽器打開確認；確定失效就更新資料。\n\n' + (hdr + '\n'.join(dead) if dead else '沒有。') + \
      f'\n\n## 只是擋自動程式或憑證設定較舊（{len(warn)}，通常不用處理）\n\n' + (hdr + '\n'.join(warn) if warn else '沒有。') + '\n'
open('linkcheck.md', 'w', encoding='utf-8').write(out)
print(f'DEAD={len(dead)}')
gh = os.environ.get('GITHUB_OUTPUT')
if gh: open(gh, 'a').write(f'dead={len(dead)}\n')
