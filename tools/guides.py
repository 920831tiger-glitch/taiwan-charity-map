"""Topic pages (guide/*.html) for people arriving from search engines.
Called by pages.py. Invoice codes, addresses and links come from data.json;
the donation rules written here were read on each group's official page on CHECKED.
Update CHECKED only after re-reading those pages and the MOF code list."""
import html, json, os

CHECKED = '2026-12-23'
MOF = 'https://data.gov.tw/dataset/31868'
TAX = 'https://www.etax.nat.gov.tw/etwmain/tax-info/understanding/tax-knowledge/10rovPO'
EINV = 'https://www.einvoice.nat.gov.tw/portal/btc/btc603w'
EINV_DOC = 'https://www.einvoice.nat.gov.tw/static/ptl/ein_upload/download/16.pdf'
TVBS = 'https://news.tvbs.com.tw/life/3092716'

e = lambda s: html.escape(str(s or ''), quote=True)
CITY = ['基隆市', '台北市', '新北市', '桃園市', '新竹市', '新竹縣', '苗栗縣', '台中市', '彰化縣', '南投縣', '雲林縣',
        '嘉義市', '嘉義縣', '台南市', '高雄市', '屏東縣', '宜蘭縣', '花蓮縣', '台東縣', '澎湖縣', '金門縣', '連江縣']
REGION = [('北部', CITY[:6]), ('中部', CITY[6:11]), ('南部', CITY[11:16]), ('東部與離島', CITY[16:])]
CATS = ['兒童與青少年', '長者', '身心障礙', '醫療與疾病', '弱勢家庭與貧困', '婦女與性別', '動物', '環境與生態', '教育與文化', '災害與人道救援']

CSS = """<style>
.crumb{font-size:14px;color:#7a5a40;margin:0 0 8px}
.jump{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0;padding:0;list-style:none}
.jump a{display:inline-block;padding:6px 14px;border:1px solid var(--line);border-radius:999px;background:#fffaf2;text-decoration:none;font-size:15px}
.codes{list-style:none;margin:0;padding:0}
.codes li{display:grid;grid-template-columns:1fr auto;gap:2px 16px;align-items:center;padding:10px 0;border-bottom:1px solid var(--line)}
.codes b{font-size:22px;letter-spacing:.04em;color:#8a3f17;font-variant-numeric:tabular-nums;user-select:all}
.card{margin:12px 0;padding:14px 18px;border-radius:14px;border:1px solid var(--line);background:#fffaf2}
.card h3{font:700 17px/1.45 "Noto Serif TC",serif;margin:0 0 4px}
.card p{margin:4px 0}
.act{font-size:15px}
.no{border-color:#c98f7a;background:#fbeee7}
h2{scroll-margin-top:12px}
table{border-collapse:collapse;width:100%;margin:8px 0;background:#fffaf2}
th,td{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top;font-size:15px}
th{background:#f1e6d4;white-space:nowrap}
.more{list-style:none;padding:0;margin:0}
.more li{padding:10px 0;border-bottom:1px solid var(--line)}
</style>"""

def build(D, head, foot, short, base):
    os.makedirs('guide', exist_ok=True)
    foot = foot.replace('href="./"', 'href="../org/"').replace('全部團體列表</a> ·', '全部團體列表</a> · <a href="./">主題整理</a> ·', 1)
    coded = [k for k, o in enumerate(D) if o.get('inv')]
    goods = [k for k, o in enumerate(D) if o.get('gd')]
    animals = [k for k in coded if '動物' in D[k]['c1']]
    by_city = lambda ks: sorted(ks, key=lambda k: (CITY.index(D[k]['city']), k))
    link = lambda k: f'<a href="../org/{k}.html">{e(short(D[k]["n"]))}</a>'
    a = lambda u, t: f'<a href="{e(u)}" rel="noopener">{e(t)}</a>'

    def codes(ks):
        return '<ul class="codes">' + ''.join(
            f'<li><span>{link(k)}<br><span class="note">{e(D[k]["city"])}・{e(D[k]["i"])}</span></span><b>{e(D[k]["inv"])}</b></li>'
            for k in by_city(ks)) + '</ul>'

    def card(k, text, cls='', url=None):
        o = D[k]
        u = url or o['gd']['u']
        return (f'<div class="card {cls}"><h3>{link(k)}</h3><p class="note">{e(o["city"] + o["town"])}・{e(o["i"])}</p>'
                f'<p>{e(text)}</p><p class="act">{a(u, "看官方說明")}</p></div>')
    jump = lambda items: '<ul class="jump">' + ''.join(f'<li><a href="#{i}">{e(t)}</a></li>' for i, t in items) + '</ul>'

    ORDER = '同一段裡依縣市由北到南排列，順序和推薦程度無關。'
    BEFORE = ('<h2>寄出前先確認</h2><ul class="list"><li>需求每週都可能變。先看官網最新公告，或打電話問一聲再寄。</li>'
              '<li>附上姓名、電話和品項清單，團體才能開立捐物收據。</li>'
              f'<li>想用捐物報稅，請保留購買發票。捐給符合規定的公益團體，要選「列舉扣除」才適用，規定見{a(TAX, "財政部說明")}。二手物品不容易證明價值，先問團體怎麼開收據。</li></ul>')
    HOW = ('<h2>愛心碼怎麼用</h2><ul class="list">'
           '<li><strong>結帳時：</strong>跟店員說「要捐發票」，再報出愛心碼。</li>'
           '<li><strong>網購時：</strong>在發票選項選「捐贈發票」，輸入愛心碼。</li>'
           '<li><strong>用手機條碼存的發票：</strong>也能事後在電子發票平台捐出，但要在開獎前。已開獎，或開立時打了公司統編的發票不能捐。</li>'
           '<li><strong>中獎的話：</strong>獎金會歸收到發票的團體。</li></ul>'
           f'<p class="note">說明依據：{a(EINV_DOC, "財政部電子發票平台文件")}、{a(TVBS, "TVBS 整理")}。</p>')
    SRC_INV = (f'<h2>資料來源</h2><p>愛心碼逐筆以統一編號比對財政部{a(MOF, "受捐贈機關或團體捐贈碼清單")}，比對日期 {CHECKED}。'
               f'找不到想捐的團體，可以到財政部的{a(EINV, "捐贈碼查詢")}輸入名稱。</p>')
    late = '；' + '、'.join(short(D[k]['n']) for k in goods if D[k]['gd'].get('d')) + '的查看日期見各自的介紹頁' if any(D[k]['gd'].get('d') for k in goods) else ''
    SRC_GD = f'<p class="note">品項與規定取自各團體官網，查看日期 {CHECKED}{late}，連結附在每一則下方。</p>'

    # 1 all invoice codes
    secs = [(f'c{i}', c, [k for k in coded if c in D[k]['c1']]) for i, c in enumerate(CATS)]
    invoice = (f'<p class="lead">這裡整理了 {len(coded)} 個公益團體的發票愛心碼（捐贈碼），依服務對象分類。結帳時報出號碼，就能把發票捐出去。</p>'
               + jump([(i, f'{c} {len(ks)}') for i, c, ks in secs])
               + f'<p class="note">有些團體服務多種對象，會出現在不只一類。{ORDER}</p>' + HOW
               + ''.join(f'<h2 id="{i}">{e(c)}</h2>' + codes(ks) + ('<p><a href="animal-invoice-codes.html">只看動物團體，依救援類型分類</a></p>' if c == '動物' else '')
                         for i, c, ks in secs) + SRC_INV)

    # 2 animal invoice codes
    groups = [('收容與狗園', '長期照顧流浪犬貓，或收容難送養的老病動物。', [29, 101, 110, 111, 119, 122]),
              ('中途與認養', '讓流浪貓狗先有人照顧，再找到家。', [40, 104, 106, 112, 116]),
              ('絕育（TNR）', '捕捉、絕育再放回，從源頭減少流浪動物。', [30, 94, 107, 114, 115, 126]),
              ('救援與醫療', '傷病救援、虐待調查和疾病照護。', [39, 87, 108]),
              ('野生動物、鳥類與鯨豚', '野生動物救傷和棲地保育。', [34, 47, 56, 71, 78, 81]),
              ('政策倡議與教育', '推動動物福利的法規、教育和研究。', [31, 32, 121]),
              ('導盲犬與狗醫生', '訓練狗狗陪伴和協助需要的人。', [89, 100])]
    listed = [k for _, _, ks in groups for k in ks]
    assert sorted(listed) == animals, ('animal groups out of date', set(listed) ^ set(animals))
    animal = (f'<p class="lead">{len(animals)} 個動物團體的發票愛心碼，從流浪貓狗、TNR 絕育到野生動物救傷，依做的事情分類。</p>'
              + jump([(f'a{i}', f'{t} {len(ks)}') for i, (t, _, ks) in enumerate(groups)])
              + f'<p class="note">{ORDER}一個團體常同時做好幾件事，這裡只放在其中一類，完整介紹請點團體名稱。</p>'
              + ''.join(f'<h2 id="a{i}">{e(t)}</h2><p>{e(d)}</p>' + codes(ks) for i, (t, d, ks) in enumerate(groups)) + HOW
              + '<h2>不只發票</h2><p>有些團體也收飼料、尿布墊或二手籠具，請看<a href="animal-supplies.html">捐飼料與物資給流浪動物</a>。</p>' + SRC_INV)

    # 3 goods by region
    goods_secs = [(f'r{i}', r, by_city([k for k in goods if D[k]['city'] in cs])) for i, (r, cs) in enumerate(REGION)]
    goods_page = (f'<p class="lead">{len(goods)} 個在官網公布物資需求的公益團體，依所在地分區，附上規定和官方連結。</p>'
                  + jump([(i, f'{r} {len(ks)}') for i, r, ks in goods_secs])
                  + '<div class="box"><strong>依物品找</strong><br><a href="secondhand.html">二手衣、鞋包、家電</a>・<a href="food.html">食物與米</a>・<a href="animal-supplies.html">飼料與寵物用品</a></div>'
                  + '<p class="note">分區看的是團體會址。有些團體在其他縣市也有據點，寄送地址請以官網為準。</p>'
                  + ''.join(f'<h2 id="{i}">{r}</h2>' + ''.join(card(k, D[k]['gd']['s']) for k in ks) for i, r, ks in goods_secs) + BEFORE + SRC_GD)

    # 4 second-hand
    secondhand = (
        '<p class="lead">很多團體已經不收二手衣物，寄之前先看這頁。這裡整理官網寫明收或不收二手物的公益團體。</p>'
        + jump([('clothes', '衣服'), ('bags', '鞋子與包包'), ('home', '家電與用品'), ('pets', '寵物用品'), ('kids', '書與玩具'), ('no', '不收的團體')])
        + '<h2 id="clothes">二手衣</h2>'
        + card(70, '收輕薄的上衣、褲子、裙裝，大人小孩都可以，沒有個人資料的學校或公司制服也可以。不收內衣褲、襪子、冬衣、帽子、圍巾，以及破損或太短、太露的衣服。請先洗淨。')
        + card(67, '接受少量、七成新以上的二手衣，以寬鬆、有彈性的夏季休閒服為主。不建議捐牛仔褲、毛衣、厚外套、緊身衣和有拉鍊或扣子的褲子。請先清洗整理。')
        + '<h2 id="bags">鞋子與包包</h2>'
        + card(70, '收包覆性的布鞋、球鞋、皮鞋、短靴，最需要 12 歲以下童鞋；書包、後背包、側背包要放得下 A4 書本。不收拖鞋、涼鞋、高跟鞋、雨鞋、洞洞鞋、行李箱和環保袋。可親送林口倉庫（週一至週六，國定假日休），郵寄只在公告的募集期間收。')
        + card(8, '收九成新、乾淨無損的包包、飾品、配件，以及吊牌完整的玩偶。新北、台中、台南、高雄都有物資分享中心，出發前先打電話確認。')
        + '<h2 id="home">家電與用品</h2>'
        + card(8, '收功能正常、已清潔的電鍋、微波爐、小烤箱、吹風機，建議是 2021 年後製造的。鍋具和廚具要全新。')
        + card(83, '家電需全新或八成新，3C 產品不超過 3 年。請先提供照片，等團體評估。')
        + card(5, '二手只收清冊上標示可接受的設備，例如台中總會目前需要的無線拖地機、送餐台車。請先來電或填表。')
        + card(65, '印表機這類課輔班用得到的東西，可以線上填表，由協會問各地課輔班是否需要。有需求才會聯絡你。')
        + '<h2 id="pets">寵物用品</h2>'
        + card(39, '收二手貓籠、運輸籠、中型犬狗籠和洗淨的胸背帶，每項都有尺寸要求。籠子不能嚴重生鏽，要能正常開關。')
        + card(110, '收狀況良好的日用品和寵物用品，協會可能拿來義賣。寄送前先打 037-856203 確認。', url='https://lovedog.tw/medical-donate/supplies/')
        + '<h2 id="kids">書、玩具與嬰幼兒用品</h2>'
        + card(2, '近期需要約七成新的二手幼兒餐椅，請先寄照片給團體確認。不收二手衣物、玩偶，以及不能用的文具玩具。')
        + card(50, '需要兒童書籍和玩具，以有功能、能動手操作的為佳。官網沒有寫明是否收二手，請先電洽 05-632-0026。')
        + card(51, '持續募集幼兒圖書和衣物。官網沒有寫明是否收二手，請先來信詢問。')
        + '<h2 id="no">官網寫明不收或暫停的團體</h2><p>這些團體仍然需要其他物資，只是以下品項請不要寄。</p>'
        + '<table><tr><th>團體</th><th>不收或暫停</th></tr>'
        + ''.join(f'<tr><td>{link(k)}</td><td>{e(t)}<br>{a(D[k]["gd"]["u"], "官方說明")}</td></tr>' for k, t in [
            (2, '貼身衣物、二手衣物、二手玩偶、已拆封的奶粉尿布'), (5, '二手衣物、鞋襪，以及開封過的食品、尿布'),
            (83, '二手衣物、絨毛娃娃、超過 3 年的 3C 產品'), (69, '二手衣物、鞋、布偶'),
            (76, '暫停二手物資和衣物捐贈'), (66, '衣物、包、鞋、文具，目前暫停')]) + '</table>'
        + '<h2>怎麼判斷該不該捐</h2><p>想一想，這件東西你會不會送給朋友？會的話再捐。髒污、破損或缺零件的物品，團體還要花人力和費用處理，直接回收比較好。</p>'
        + BEFORE + SRC_GD)

    # 5 animal supplies
    sup = [(40, '最缺罐頭、公狗尿布和飼料（小顆粒、熟齡或高齡犬）。也收 L 號尿布墊、純水濕紙巾。寄送前請先聯絡協會。'),
           (39, '收犬貓主食罐、副食罐，要未開封且效期 6 個月以上。也收籠具、牽繩、狗屋，每項都有尺寸要求。頁面另列新北市瑞芳動物之家的需求和寄送地址。'),
           (110, '最需要貓飼料、犬貓罐頭和濕紙巾，也收未過期的狗狗皮膚、腸胃保健品。寄送前先打 037-856203 確認。'),
           (117, '園區每月約需 400 包飼料。可以向合作飼料廠訂購，匯款後到官網填「捐糧通知」；也可以自行購買，註明捐給金汪汪。'),
           (114, '物資可寄到台南市安平區平豐路 65 號，收件人寫協會全名。品項請先電洽 06-221-1108。'),
           (102, '官網「贊助物品」頁會公布募集的東西，上次募集已結束。想捐請先電洽 (05)226-9595。')]
    wild = [(56, '台東的野生動物醫院，需要照護用的設備和物資。寄送前先來信或來電，確認目前缺什麼。'),
            (78, '收 M、L 號寵物尿布墊、沒有脫線的毛巾和浴巾、幼鳥手餵飼料等。寄送前先聯絡確認。')]
    need = {40, 39, 110, 117, 114, 102, 56, 78}
    more = [k for k in goods if '動物' in D[k]['c1'] and D[k]['gd'].get('d')]   # 來自 data/extra.json，只有一句說明
    have = {k for k in goods if '動物' in D[k]['c1']} - set(more)
    assert need == have, ('animal supplies out of date', need ^ have)
    urls = {110: 'https://lovedog.tw/medical-donate/supplies/'}
    supplies = (f'<p class="lead">{len(need) + len(more)} 個收飼料、罐頭或照護用品的動物團體，以及它們目前缺什麼、不收什麼。</p>'
                + jump([('dogcat', '流浪貓狗'), ('wild', '野生動物'), ('tips', '挑飼料前先看')])
                + '<h2 id="dogcat">流浪貓狗</h2>' + ''.join(card(k, t, url=urls.get(k)) for k, t in sup) + ''.join(card(k, D[k]['gd']['s'] + '。') for k in more)
                + '<h2 id="wild">野生動物</h2>' + ''.join(card(k, t) for k, t in wild)
                + '<h2 id="tips">挑飼料前先看</h2><ul class="list"><li>先問缺哪一種。高齡犬、幼犬和生病的貓狗吃的不一樣。</li><li>不要寄開封過或過期的飼料、罐頭。</li><li>效期選 6 個月以上比較保險。</li></ul>'
                + '<h2>不方便寄東西</h2><p>結帳時捐發票也能幫忙，看<a href="animal-invoice-codes.html">動物團體的發票愛心碼</a>。</p>' + BEFORE + SRC_GD)

    # 6 food
    food = ('<p class="lead">家裡多的米、罐頭，或公司想捐的食品，可以交給食物銀行，也可以直接給需要的機構。先確認效期和包裝，再聯絡團體。</p>'
            + jump([('bank', '食物銀行'), ('org', '收食品的機構'), ('rule', '效期與包裝')])
            + '<h2 id="bank">食物銀行</h2>'
            + card(79, '收罐頭、調理包、沙拉油、醬油、米、麵條、泡麵、餅乾，以及偏鄉教室需要的堅果、穀片、保久乳。效期要剩一個月以上、未拆封、有完整中文標示。可在週一至週五 9:00 到 18:00 親送台中市南區；郵寄、冷藏冷凍食品或大量供品，請先電洽 (04)2378-0266。')
            + card(113, '想捐食物可以直接聯絡：0975-937-963。官網列的開放時間是每週一、三、五 15:00 到 16:30，出發前先打電話確認。')
            + (card(109, D[109]['gd']['s'] + '。') if D[109].get('gd') else '')
            + '<p>這幾個也做食物銀行，但我們沒有在官網首頁找到實物捐贈的規定，請先聯絡再寄：</p><ul class="list">'
            + ''.join(f'<li>{link(k)}<br><span class="note">{e(D[k]["city"])}・{e(D[k]["i"])}・{a(D[k]["w"], "官網")}</span></li>' for k in by_city([23, 105] + [109] * (not D[109].get('gd')))) + '</ul>'
            + '<h2 id="org">收食品的公益機構</h2>'
            + card(8, '收罐頭、泡麵、麵條、米、沙拉油、常溫調理包、沖泡飲和奶粉。要未拆封，效期 6 個月以上。')
            + card(2, '近期需要不辣的罐頭、調理包和家庭號麵條，保存期限一年以上。先填「我要捐贈」表單，等回覆再寄。')
            + card(73, '長期需要米（真空包裝，可保存半年以上）、糖和各式罐頭，供身心障礙者的廚房使用。')
            + card(5, '台中總會的餐食服務需要食用油、鹽、糖、紅豆、醋等，要未拆封、效期半年以上、可常溫保存。請先來電或填表。')
            + card(54, '收冷凍水餃、包子、肉鬆、魚罐頭、小包裝餅乾、蔬菜水果，可以少量多次捐。')
            + card(66, '需要早餐和午晚餐輪替的食材，例如饅頭、肉排、魚塊、優酪乳。可在購物網站訂購後直接宅配，需求每週更新。')
            + '<h2 id="rule">效期與包裝</h2><p>每個團體的標準不同，以下是官網寫明的規定。</p><table><tr><th>團體</th><th>效期至少</th></tr>'
            + ''.join(f'<tr><td>{link(k)}</td><td>{e(t)}</td></tr>' for k, t in [(79, '剩 1 個月以上'), (67, '零食、餅乾 3 個月以上'), (8, '超過 6 個月'), (5, '半年以上'), (2, '罐頭、調理包、麵條 1 年以上'), (83, '1 年以上')])
            + '</table><p>開封過、沒有標示效期，或拜拜後的肉品和隔夜菜，都不要寄。</p>' + BEFORE + SRC_GD)

    pages = [
        ('invoice-codes', f'發票愛心碼一覽：{len(coded)} 個公益團體', f'{len(coded)} 個台灣公益團體的發票愛心碼（捐贈碼），依兒童、長者、身心障礙、動物等分類，已比對財政部清單，附使用方法。', invoice),
        ('animal-invoice-codes', f'動物團體發票愛心碼：流浪貓狗、野生動物共 {len(animals)} 個', f'想把發票捐給動物？整理 {len(animals)} 個動物團體的發票愛心碼，包含流浪貓狗收容、中途認養、TNR 絕育與野生動物救傷，已比對財政部清單。', animal),
        ('donate-goods', f'物資捐贈可以捐去哪？{len(goods)} 個公益團體的需求', f'依北、中、南、東部與離島整理 {len(goods)} 個公布物資需求的公益團體，附收與不收的規定和官方連結。', goods_page),
        ('secondhand', '二手衣、二手物資可以捐去哪？先看誰收、誰不收', '二手衣、鞋子、包包、家電、籠具可以捐給哪些公益團體？整理官網寫明的規定，也列出不收二手物的團體。', secondhand),
        ('animal-supplies', f'捐飼料、罐頭給流浪動物：{len(need) + len(more)} 個團體的物資需求', f'{len(need) + len(more)} 個動物團體目前缺的飼料、罐頭、尿布墊和籠具，附規定、聯絡方式與官方連結。', supplies),
        ('food', '食物、米、罐頭可以捐去哪？食物銀行與收食品的團體', '家裡多的米、罐頭、泡麵可以捐給哪些食物銀行和公益機構？整理效期、包裝規定與聯絡方式。', food)]
    ld = lambda obj: '\n<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    fix = lambda h: h.replace('<a href="./">全部團體列表</a>', '<a href="./">主題整理</a>')
    for slug, title, desc, body in pages:
        path = f'guide/{slug}.html'
        crumb = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": base + p} for i, (n, p) in enumerate([('島嶼善行', ''), ('主題整理', 'guide/'), (title, path)])]}
        more = ''.join(f'<li><a href="{s}.html">{e(t)}</a></li>' for s, t, _, _ in pages if s != slug)
        out = (fix(head(f'{title}｜島嶼善行', desc, path, CSS + ld(crumb))) + f'<main id="main"><p class="crumb"><a href="../">首頁</a> › <a href="./">主題整理</a></p><h1>{e(title)}</h1>'
               + body + f'<h2>其他主題</h2><ul class="more">{more}</ul><div class="cta"><a class="btn main" href="../">打開公益地圖</a></div></main>\n' + foot)
        open(path, 'w', encoding='utf-8').write(out)
    body = ''.join(f'<li><a href="{s}.html"><strong>{e(t)}</strong></a><br><span class="note">{e(d)}</span></li>' for s, t, d, _ in pages)
    open('guide/index.html', 'w', encoding='utf-8').write(
        fix(head('主題整理：捐發票、捐物資、捐食物｜島嶼善行', '依你想捐的東西找公益團體：發票愛心碼、二手物資、飼料、食物，都附官方來源。', 'guide/', CSS))
        + f'<main id="main"><h1>主題整理</h1><p class="lead">手上有發票、二手物資或食物，想知道可以捐去哪？從這裡開始找。</p><ul class="more">{body}</ul></main>\n' + foot)
    return ['guide/'] + [f'guide/{s}.html' for s, *_ in pages]
