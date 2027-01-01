"""資料檢查。上線前、改完資料後執行：

  python3 tools/check_data.py                      # 檢查目前的檔案
  python3 tools/check_data.py --base origin/main   # 再和另一個版本比對編號有沒有變動
  python3 tools/check_data.py --report check.md    # 另存一份報告

「錯誤」會讓指令失敗（結束碼 1），一定要修；「提醒」是需要人看的事，不會失敗。
這裡不連網。連結是否失效由 tools/linkcheck.py 檢查，名冊比對由 tools/check_gov.py 負責。"""
import argparse, collections, csv, datetime, io, json, os, re, subprocess, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import facts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATS = ['兒童與青少年', '長者', '身心障礙', '醫療與疾病', '弱勢家庭與貧困', '婦女與性別', '動物', '環境與生態', '教育與文化', '災害與人道救援']
CITIES = '台北市 新北市 桃園市 台中市 台南市 高雄市 基隆市 新竹市 嘉義市 新竹縣 苗栗縣 彰化縣 南投縣 雲林縣 嘉義縣 屏東縣 宜蘭縣 花蓮縣 台東縣 澎湖縣 金門縣 連江縣'.split()
STATUS = ['已立案', '未立案', '確認中']
# 應團體要求，只能寫到鄉鎮市區的地址。整個網站都不可以出現更細的內容。
ADDR_ONLY = {47: ('台灣石虎保育協會', '苗栗縣苗栗市')}
MOBILE = re.compile(r'(?<!\d)09\d{2}[-\s]?\d{3}[-\s]?\d{3}(?!\d)')
CSV_COLS = {'n': '名稱', 't': '組織類型', 'a': '地址', 'ar': '服務地區', 'i': '簡介', 'w': '官網', 'd': '捐款頁', 'reg': '立案字號', 'per': '公益勸募許可文號',
            'seq': '內政部名冊序號', 'st': '立案狀態', 'v': '最後查證日期', 'note': '備註', 'fin': '財務公開連結', 'inv': '發票捐贈碼'}


def tid_ok(t):
    """統一編號檢查碼（財政部規則：加權後各位數相加，能被 5 整除；第 7 碼是 7 時另加 1 也算）。"""
    if not re.fullmatch(r'\d{8}', t):
        return False
    s = sum(sum(divmod(int(c) * w, 10)) for c, w in zip(t, (1, 2, 1, 2, 1, 2, 4, 1)))
    return s % 5 == 0 or (t[6] == '7' and (s + 1) % 5 == 0)


def url_ok(u):
    return bool(re.fullmatch(r'https?://[^\s<>"\']+\.[^\s<>"\']+', u))


def check(D, today, chk=None, extra=None):
    """只看資料本身。回傳 (錯誤, 提醒)，每項是文字。"""
    err, warn = [], []
    dup = lambda key: [v for v, n in collections.Counter(o.get(key) for o in D if o.get(key)).items() if n > 1]
    for key, l in (('n', '名稱'), ('tid', '統一編號'), ('inv', '發票愛心碼'), ('seq', '內政部名冊序號')):
        err += [f'{l}重複：{v}' for v in dup(key)]
    for k, o in enumerate(D):
        e = lambda m: err.append(f'{k} {o.get("n", "")}：{m}')
        w = lambda m: warn.append(f'{k} {o.get("n", "")}：{m}')
        for key, l in (('n', '名稱'), ('t', '組織類型'), ('c1', '服務對象'), ('a', '地址'), ('i', '簡介'), ('w', '官網'), ('st', '立案狀態'), ('src', '資料來源'), ('v', '最後查證日期'), ('ar', '服務地區')):
            if not o.get(key):
                e(f'缺少{l}')
        for c in o.get('c1') or []:
            if c not in CATS:
                e(f'沒有「{c}」這個服務對象分類')
        if o.get('st') not in STATUS:
            e(f'立案狀態「{o.get("st")}」不在 {"、".join(STATUS)} 之中')
        if o.get('city') not in CITIES:
            e(f'縣市「{o.get("city")}」不對')
        if o.get('ar') not in ['全國'] + CITIES:
            e(f'服務地區「{o.get("ar")}」要寫全國或縣市名稱')
        ll = o.get('ll')
        if not ll:
            e('沒有座標，地圖會略過這一筆，後面的編號也會跟著錯')
        elif not (118 <= ll[0] <= 122.2 and 21.8 <= ll[1] <= 26.5):
            e(f'座標 {ll} 不在台灣')
        links = [('官網', o.get('w')), ('捐款頁', o.get('d')), ('財務公開', o.get('fin')), ('物資頁', (o.get('gd') or {}).get('u')), ('據點頁', (o.get('sv') or {}).get('u'))] + [('資料來源', s) for s in o.get('src') or []]
        for l, u in links:
            if u and not url_ok(u):
                e(f'{l}網址格式不對：{u}')
            elif u and u.startswith('http://'):
                w(f'{l}不是 https：{u}')
        if o.get('inv') and not re.fullmatch(r'\d{3,7}', o['inv']):
            e(f'發票愛心碼「{o["inv"]}」應該是 3 到 7 位數字')
        if o.get('tid') and not tid_ok(o['tid']):
            e(f'統一編號 {o["tid"]} 的檢查碼不對')
        for no in [x for x in (o.get('per') or '').split(';') if x]:
            if not re.fullmatch(r'[\u4e00-\u9fff]+第\d{7,10}[A-Z]?號', no):
                e(f'勸募文號「{no}」格式不對')
        try:
            d = datetime.date.fromisoformat(o.get('v') or '')
            if d > today:
                e(f'最後查證日期 {d} 是未來的日期')
            elif (today - d).days > facts.STALE_DAYS:
                w(f'最後查證是 {d}，已經超過 {facts.STALE_DAYS} 天')
        except ValueError:
            e(f'最後查證日期「{o.get("v")}」不是 YYYY-MM-DD')
        ps = facts.permits(o, today, ((extra or {}).get(str(k)) or {}).get('permit'))
        n = facts.permit_note(ps, today)
        if '已經結束' in n or '很可能' in n:
            w(f'勸募文號可能過期，要找新文號：{o["per"]}')
        for v in (o.get('a'), o.get('i'), o.get('note'), (o.get('gd') or {}).get('s')):
            if v and MOBILE.search(v):
                w('文字裡有手機號碼，確認是不是團體公開的聯絡電話')
            if v and unicodedata.normalize('NFC', v) != v:
                e('文字有組合字元，搜尋會找不到')
        if not o.get('d'):
            w('還沒有捐款頁')
        if not (o.get('reg') or o.get('seq') or o.get('tid')):
            w('還沒有可對照的政府資料')
        if chk:
            g = chk['o'].get(str(k), {})
            for key, l in (('seq', '內政部名冊序號'), ('inv', '發票愛心碼'), ('tid', '統一編號')):
                if o.get(key) and g.get(key) != o[key]:
                    w(f'{l} {o[key]} 還沒有和政府名冊比對成功，請執行 tools/check_gov.py')
    for k, (name, area) in ADDR_ONLY.items():
        if k < len(D):
            if D[k]['n'] != name:
                err.append(f'編號 {k} 應該是{name}，編號可能被重排')
            elif D[k]['a'] != area:
                err.append(f'{k} {name}：地址只能寫「{area}」')
    for k, x in (extra or {}).items():
        if not k.isdigit() or int(k) >= len(D) or x.get('n') != D[int(k)]['n']:
            err.append(f'extra.json 編號 {k} 和名稱「{x.get("n")}」對不起來')
            continue
        for f, v in x.items():
            if f == 'n':
                continue
            if not isinstance(v, dict) or not url_ok(v.get('u', '')):
                err.append(f'extra.json {k} 的 {f} 沒有正確的來源網址')
            elif not re.fullmatch(r'\d{4}-\d\d-\d\d', v.get('d', '')) or v['d'] > today.isoformat():
                err.append(f'extra.json {k} 的 {f} 查證日期不對')
        if int(k) in ADDR_ONLY and 'addr' in x:
            err.append(f'extra.json {k} 不可以有 addr')
    return err, warn


def stable(D, old):
    """編號就是順序：舊的每一筆都要在原來的位置，只能加在最後。"""
    err = [f'編號 {k} 原本是「{o["n"]}」，現在是「{D[k]["n"] if k < len(D) else "沒有資料"}」' for k, o in enumerate(old) if k >= len(D) or D[k]['n'] != o['n']]
    return err[:10] + ([f'另外還有 {len(err) - 10} 個編號變動'] if len(err) > 10 else [])


def detailed(text, area):
    """鄉鎮市區後面緊接著里、路、街、巷或門牌號碼，就算詳細地址。"""
    return bool(re.search(re.escape(area) + r'[\u4e00-\u9fff\d－-]{1,12}[里路街巷弄號]', text))


def files(D, root):
    """產出檔有沒有跟資料一致。"""
    err, rd = [], lambda p: open(os.path.join(root, p), encoding='utf-8-sig').read()
    rows = list(csv.DictReader(io.StringIO(rd('data/taiwan_orgs.csv'))))
    if len(rows) != len(D):
        err.append(f'taiwan_orgs.csv 有 {len(rows)} 筆，data.json 有 {len(D)} 筆')
    for k, (r, o) in enumerate(zip(rows, D)):
        bad = [c for f, c in CSV_COLS.items() if r[c] != o[f]]
        if r['第一層分類'].split(';') != o['c1']:
            bad.append('第一層分類')
        if bad:
            err.append(f'{k} {o["n"]}：taiwan_orgs.csv 和 data.json 的{"、".join(bad)}不同，請重跑 data2.py')
    smap = rd('sitemap.xml')
    F = json.loads(rd('facts.json'))
    if len(F) != len(D):
        err.append('facts.json 筆數不對，請重跑 pages.py')
    for k, o in enumerate(D):
        p = f'org/{k}.html'
        if not os.path.exists(os.path.join(root, p)):
            err.append(f'缺少 {p}'); continue
        h = rd(p)
        want = [o['n'], o['i'], o['v'], o['a'], o['per'].split(';')[0], o.get('inv', '')]
        if any(x and x.replace('&', '&amp;') not in h for x in want):
            err.append(f'{p} 和資料不同步，請重跑 pages.py')
        if f'/{p}<' not in smap:
            err.append(f'sitemap.xml 沒有 {p}')
    n = len([f for f in os.listdir(os.path.join(root, 'org')) if re.fullmatch(r'\d+\.html', f)])
    if n != len(D):
        err.append(f'org/ 有 {n} 個團體頁，資料有 {len(D)} 筆')
    for s in json.loads(rd('spotlight.json')):
        if not 0 <= s['k'] < len(D):
            err.append(f'spotlight.json 的編號 {s["k"]} 不存在')
    # 地址限制：只看寫到這個團體的那幾行，避免誤判同一個鄉鎮的其他團體
    for k, (name, area) in ADDR_ONLY.items():
        if k >= len(D):
            continue
        text = {p: '\n'.join(l for l in rd(p).split('\n') if name in l) for p in ('data/taiwan_orgs.csv', 'tools/build.py', 'org/index.html', 'spotlight.json')}
        text['data.json'] = json.dumps(D[k], ensure_ascii=False)
        text['facts.json'] = json.dumps(F[k], ensure_ascii=False) if k < len(F) else ''
        text[f'org/{k}.html'] = rd(f'org/{k}.html').split('也在做類似的事')[0]
        err += [f'{p} 裡有 {name} 的詳細地址' for p, t in text.items() if detailed(t, area)]
    return err


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--base'); a.add_argument('--report')
    a = a.parse_args()
    rd = lambda p: json.load(open(os.path.join(ROOT, p), encoding='utf-8'))
    D, today = rd('data.json'), facts.today_tw()
    extra = rd('data/extra.json') if os.path.exists(os.path.join(ROOT, 'data/extra.json')) else {}
    err, warn = check(D, today, rd('checks.json'), extra)
    err += files(D, ROOT)
    if a.base:
        old = subprocess.run(['git', 'show', f'{a.base}:data.json'], cwd=ROOT, capture_output=True, text=True, check=True).stdout
        err += stable(D, json.loads(old))
    li = lambda L: ''.join(f'- {x}\n' for x in L) or '沒有。\n'
    out = f'# 資料檢查 {today}\n\n共 {len(D)} 個團體。\n\n## 錯誤（{len(err)}）\n\n{li(err)}\n## 提醒（{len(warn)}）\n\n{li(warn)}'
    if a.report:
        open(a.report, 'w', encoding='utf-8').write(out)
    print(out)
    sys.exit(1 if err else 0)


if __name__ == '__main__':
    main()
