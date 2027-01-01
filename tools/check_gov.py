"""比對政府公開名冊，把「哪一筆、哪一天、比對到什麼」寫進 checks.json。

  python3 tools/check_gov.py                     # 下載兩份名冊再比對
  python3 tools/check_gov.py --moi a.csv --mof b.csv --date 2027-01-02   # 用已下載的檔案

checks.json 只記錄「值」和「比對日期」。網頁只在 data.json 的值和這裡相同時才顯示比對日期，
所以之後有人改了愛心碼或統編、卻沒有重新比對，畫面不會冒用舊的日期。
名冊裡的理事長等個人姓名不會寫進任何檔案。"""
import argparse, csv, datetime, io, json, os, re, sys, unicodedata, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOI = 'https://opdadm.moi.gov.tw/api/v1/no-auth/resource/api/dataset/DA99D92C-531A-40B2-AFF6-D5C1C7AEE022/resource/6CD84A67-522B-4811-96B8-3E7942AE3C1B/download'
MOF = 'https://dataset.einvoice.nat.gov.tw/ods/portal/ODS303W/download/3886F055-EB77-4DF9-98E2-F3F49A7D3434/1/8B227A99-042A-4903-8B34-5715442A227D/0/?fileType=csv'


def norm(s):
    """名稱比對用：全形轉半形、臺→台、去掉空白和法人前綴。"""
    s = unicodedata.normalize('NFKC', s or '').replace('臺', '台')
    return re.sub(r'^(財團法人|社團法人)', '', re.sub(r'\s', '', s))


def roc(d):
    """民國日期 1070208 → 2018-02-08；格式不對就回空字串。"""
    m = re.fullmatch(r'(\d{2,3})(\d\d)(\d\d)', (d or '').strip())
    if not m:
        return ''
    try:
        return datetime.date(int(m[1]) + 1911, int(m[2]), int(m[3])).isoformat()
    except ValueError:
        return ''


def compare(data, moi, mof):
    """回傳 (每個團體比對到的值, 不一致的說明)。moi / mof 是 csv 列的 list。"""
    by_seq = {r[0].strip(): r for r in moi if len(r) > 2}
    by_code = {r[2].strip(): r for r in mof if len(r) > 4}
    by_tid = {r[4].strip().zfill(8): r for r in mof if len(r) > 4 and r[4].strip()}
    got, bad = {}, []
    for k, o in enumerate(data):
        g, who = {}, f'{k} {o["n"]}'
        if o.get('seq'):
            r = by_seq.get(o['seq'])
            if not r:
                bad.append(f'{who}：內政部名冊找不到序號 {o["seq"]}')
            elif norm(r[1]) != norm(o['n']):
                bad.append(f'{who}：內政部名冊序號 {o["seq"]} 的名稱是「{r[1].strip()}」')
            else:
                g['seq'] = o['seq']
                if roc(r[2]):
                    g['est'] = roc(r[2])
        if o.get('inv'):
            r = by_code.get(o['inv'])
            if not r:
                bad.append(f'{who}：財政部清單找不到愛心碼 {o["inv"]}')
            elif o.get('tid') and r[4].strip().zfill(8) != o['tid']:
                bad.append(f'{who}：愛心碼 {o["inv"]} 在財政部清單的統編是 {r[4].strip()}，不是 {o["tid"]}')
            elif not o.get('tid') and norm(r[1]) != norm(o['n']):
                bad.append(f'{who}：愛心碼 {o["inv"]} 在財政部清單屬於「{r[1].strip()}」')
            else:
                g['inv'] = o['inv']
        if o.get('tid'):
            if o['tid'] in by_tid:
                g['tid'] = o['tid']
            else:
                bad.append(f'{who}：財政部清單找不到統編 {o["tid"]}')
        if g:
            got[str(k)] = g
    return got, bad


def load(path, url):
    if path:
        raw = open(path, 'rb').read()
    else:
        raw = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=120).read()
    return list(csv.reader(io.StringIO(raw.decode('utf-8-sig'))))


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--moi'); a.add_argument('--mof')
    a.add_argument('--date', default=(datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=8)).date().isoformat())
    a = a.parse_args()
    moi, mof = load(a.moi, MOI), load(a.mof, MOF)
    if len(moi) < 10000 or len(mof) < 1000:
        sys.exit(f'名冊筆數異常（內政部 {len(moi)}、財政部 {len(mof)}），不更新 checks.json')
    data = json.load(open(os.path.join(ROOT, 'data.json'), encoding='utf-8'))
    got, bad = compare(data, moi, mof)
    out = {'moi': {'u': 'https://data.gov.tw/dataset/13603', 'd': a.date}, 'mof': {'u': 'https://data.gov.tw/dataset/31868', 'd': a.date}, 'o': got}
    with open(os.path.join(ROOT, 'checks.json'), 'w', encoding='utf-8') as f:
        f.write(json.dumps(out, ensure_ascii=False, separators=(',', ':')).replace('},"', '},\n"') + '\n')
    print(f'比對 {len(data)} 個團體：內政部名冊 {sum("seq" in g for g in got.values())}、愛心碼 {sum("inv" in g for g in got.values())}、統編 {sum("tid" in g for g in got.values())}')
    print(f'不一致 {len(bad)} 項' + ''.join('\n- ' + b for b in bad))


if __name__ == '__main__':
    main()
