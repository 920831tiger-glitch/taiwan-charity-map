"""把每個團體的欄位整理成「值、來源、日期」，以及透明度區塊的內容。

pages.py 會呼叫 build()，結果用在 org/N.html，也寫成 facts.json 給地圖的詳細頁使用，
兩邊的文字因此一定相同。這裡只陳述查得到什麼，不計分，也不比較團體。"""
import datetime, json, os, re

MOI, MOF = '內政部全國性人民團體名冊', '財政部受捐贈機關或團體捐贈碼清單'
SASW = 'https://sasw.mohw.gov.tw/app39/'
LAW = 'https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=D0050138'
STALE_DAYS = 180

# 來源不是團體官網的欄位。依 data.json 備註整理，改備註時要一起改。
OTHER_SRC = {
    '財團法人瑪利亞社會福利基金會': {'reg': 'Yahoo 公益平台'},
    '財團法人中華民國佛教慈濟慈善事業基金會': {'reg': '慈濟永續報告網站'},
    '社團法人台灣失智症協會': {'reg': '協會提供，並與 Yahoo 公益平台相同'},
    '財團法人現代婦女教育基金會': {'a': 'Benevity 公益平台'},
    '台灣動物不再流浪協會': {'a': '捐款平台'},
    '社團法人臺南市貓狗流浪終點協會': {'a': '臺南市政府社會局人民團體資料'},
    '財團法人新竹市杜華神父社會福利基金會': {'a': '天主教新竹教區網站'},
}
# 備註寫明地址取自內政部名冊的團體
MOI_ADDR = re.compile(r'地址(完整)?(取自|為)內政部名冊|未列地址，取自內政部名冊')


def today_tw():
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=8)).date()


def permits(o, today, ext=None):
    """[(文號, 核准年份或 None, 官網寫的期間迄日)]。勸募期間最長一年（公益勸募條例第 12 條）。"""
    out = []
    end = re.search(r'勸募許可期間到 (\d{4}-\d\d-\d\d)', o.get('note', ''))
    for no in [x for x in (o.get('per') or '').split(';') if x]:
        m = re.search(r'第(1\d\d)\d{5,}號', no)
        y = int(m[1]) + 1911 if m else None
        e = ext['e'] if ext and no in ext.get('v', '').split(';') and ext.get('e') else (end[1] if end and ';' not in o['per'] else '')
        out.append((no, y, e))
    return out


def permit_note(ps, today):
    """整組文號的一句提醒，只看最新的一個。"""
    iso = today.isoformat()
    ends = [e for _, _, e in ps if e]
    if ends and max(ends) < iso and all(e for _, _, e in ps):
        return f'勸募期間到 {max(ends)}，已經結束，還沒查到新文號。'
    if ends and max(ends) >= iso:
        return f'勸募期間到 {max(ends)}。'
    y = max([y for _, y, _ in ps if y] or [0])
    if not y or y >= today.year:
        return ''
    if today.year - y >= 2:
        return f'勸募期間最長一年，這{"些" if len(ps) > 1 else "個"}文號很可能已經到期。'
    return f'勸募期間最長一年，{y} 年核准的文號不一定還在期間內。'


def one(k, o, chk, extra, today):
    """回傳 {'rows': [...], 'open': [...]}。
    rows：{l 欄位, v 值, h 連結, s 來源, u 來源網址, d 日期}；open：{ok 是否找到, t 標題, v 說明, h 連結}"""
    g = chk['o'].get(str(k), {})
    ext = (extra.get(str(k)) or {})
    if ext and ext.get('n') != o['n']:
        raise ValueError(f'extra.json 編號 {k} 的名稱是 {ext.get("n")}，資料檔是 {o["n"]}')
    alt = OTHER_SRC.get(o['n'], {})
    web, v = o['w'], o['v']
    hit = lambda f: bool(o.get(f)) and g.get(f) == o.get(f)   # 值改過就不沿用舊的比對日期
    rows = []

    def add(l, val, s='團體官網', u=None, d=None, h=''):
        if val:
            rows.append({a: b for a, b in (('l', l), ('v', val), ('h', h), ('s', s), ('u', web if u is None else u), ('d', v if d is None else d)) if b})

    def official(field, l, val, s):
        src, c = (MOI, chk['moi']) if field == 'seq' else (MOF, chk['mof'])
        add(l, val, src if hit(field) else s, c['u'], c['d'] if hit(field) else '')

    add('組織類型', o['t'])
    add('服務地區', '全國' if o['ar'] == '全國' else o['ar'])
    if o.get('sv'):
        add('服務據點', '、'.join(o['sv']['c']), '官網據點頁', o['sv']['u'])
    ea = ext.get('addr')
    if alt.get('a'):
        add('地址', o['a'], alt['a'], '')
    elif MOI_ADDR.search(o['note']):
        add('地址', o['a'], MOI, chk['moi']['u'])
    elif ea:
        add('地址', o['a'], '團體官網', ea['u'], ea.get('d', ''))
    else:
        add('地址', o['a'])
    er = ext.get('reg')
    if o['reg']:
        if er and er.get('v') == o['reg']:
            add('立案字號', o['reg'], er.get('s') or '團體官網', er['u'], er.get('d', ''))
        else:
            add('立案字號', o['reg'], alt.get('reg', '團體官網'), '' if alt.get('reg') else None)
    elif er:
        add('立案字號', er['v'], er.get('s') or '團體官網', er['u'], er.get('d', ''))
    if o['seq']:
        official('seq', '內政部名冊', f'序號 {o["seq"]}', MOI)
        if hit('seq') and g.get('est'):
            add('成立日期', g['est'], MOI, chk['moi']['u'], chk['moi']['d'])
    if o.get('tid'):
        official('tid', '統一編號', o['tid'], MOF)
    if o.get('inv'):
        official('inv', '發票愛心碼', o['inv'], MOF)
    ep = ext.get('permit') or {}
    ps = permits(o, today, ep)
    for no, y, _ in ps:
        mine = no in ep.get('v', '').split(';')
        add('勸募文號', no + (f'（{y} 年核准）' if y else ''), u=ep['u'] if mine else None, d=ep.get('d') if mine else None)
    add('捐款頁', '官網捐款頁' if o['d'] else '', u=o['d'], h=o['d'])
    for f, l, t in (('recurring', '定期定額', '定期定額說明'), ('volunteer', '志工', '志工資訊'), ('visit', '參訪', '參訪資訊')):
        x = ext.get(f)
        if x:
            over = x.get('e') and x['e'] < today.isoformat()   # 招募已截止就只留連結
            add(l, t if over else x.get('s') or t, '團體官網', x['u'], x.get('d', ''), x['u'])
    if o.get('gd'):
        add('物資捐贈', '官方物資需求頁', u=o['gd']['u'], h=o['gd']['u'], d=o['gd'].get('d'))
    if o.get('fin'):
        add('財務公開', '財報或徵信頁', u=o['fin'], h=o['fin'])
    rp = ext.get('report')
    if rp:
        add('年度報告', (f'{rp["y"]} 年　' if rp.get('y') else '') + (rp.get('s') or '年度報告'), '團體官網', rp['u'], rp.get('d', ''), rp['u'])

    op = []
    reg = ([f'內政部全國性人民團體名冊序號 {o["seq"]}'] if o['seq'] else []) + ([f'立案字號 {o["reg"]}'] if o['reg'] else [f'團體官網寫的立案字號 {er["v"]}'] if er else []) + \
          ([f'統一編號 {o["tid"]}，列在財政部受捐贈清單'] if o.get('tid') else [])
    op.append({'ok': bool(reg), 't': '立案', 'v': '；'.join(reg) + '。' if reg else '還沒找到可以對照的政府資料，仍在查證。'})
    if ps:
        op.append({'ok': True, 't': '公開勸募文號', 'v': '、'.join(no + (f'（{y} 年核准）' if y else '') for no, y, _ in ps) + '。' + permit_note(ps, today) + '最新狀態可以到衛福部系統查。', 'h': SASW})
    else:
        op.append({'ok': False, 't': '公開勸募文號', 'v': '我們在官網上沒有看到文號。沒有列出，不代表違規，可以到衛福部系統用團體名稱查。', 'h': SASW})
    if o.get('fin'):
        op.append({'ok': True, 't': '錢怎麼用', 'v': '官網有公開財報或捐款徵信，可以直接看。', 'h': o['fin']})
    elif rp:
        op.append({'ok': True, 't': '錢怎麼用', 'v': '官網有公開年度報告。我們沒有另外找到財報或徵信頁。', 'h': rp['u']})
    else:
        op.append({'ok': False, 't': '錢怎麼用', 'v': '我們在官網上沒有找到財報或徵信頁。可以寫信或打電話問團體。'})
    days = (today - datetime.date.fromisoformat(v)).days
    op.append({'ok': days <= STALE_DAYS, 't': '最後查證', 'v': f'{v} 核對官網資料。' + ('距今超過半年，捐款前請再看一次官網。' if days > STALE_DAYS else '')})
    return {'rows': rows, 'open': op, **({'gd': {a: o['gd'][a] for a in ('u', 's')}} if (o.get('gd') or {}).get('d') else {})}


def build(data, root='.', today=None):
    chk = json.load(open(os.path.join(root, 'checks.json'), encoding='utf-8'))
    p = os.path.join(root, 'data', 'extra.json')
    extra = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
    for k, x in extra.items():   # 資料檔還沒有物資頁、但已查證到的，補進來
        if x.get('goods') and not data[int(k)].get('gd'):
            data[int(k)]['gd'] = {a: x['goods'][a] for a in ('u', 's', 'd')}
    out = [one(k, o, chk, extra, today or today_tw()) for k, o in enumerate(data)]
    with open(os.path.join(root, 'facts.json'), 'w', encoding='utf-8') as f:
        f.write('[' + ',\n'.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in out) + ']\n')
    return out
