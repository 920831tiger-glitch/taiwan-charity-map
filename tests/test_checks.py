"""執行：python3 -m unittest discover -s tests
每一項都故意放進一個錯誤，確認檢查工具抓得到。"""
import copy, datetime, json, os, sys, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import check_data as C, check_gov as G, facts

D = json.load(open(os.path.join(ROOT, 'data.json'), encoding='utf-8'))
DAY = datetime.date(2027, 1, 2)
BASE = dict(n='社團法人測試協會', t='社團法人', c1=['動物'], c2=['鯨豚保育'], a='台北市中正區某路1號', city='台北市', town='中正區', ll=[121.5, 25.0], i='測試', w='https://a.org/', d='https://a.org/d',
            reg='', per='', seq='', st='已立案', src=['https://a.org/'], v='2026-12-20', fin='', ar='全國', inv='', note='', gd=None, sv=None, tid='')


def errs(**kw):
    return C.check([{**BASE, **kw}], DAY)[0]


class Check(unittest.TestCase):
    def test_good(self):
        self.assertEqual(errs(), [])

    def test_bad_values(self):
        for kw in (dict(n=''), dict(c1=['寵物']), dict(st='已立案？'), dict(city='台北縣'), dict(ar='北部'), dict(ll=None), dict(ll=[25.0, 121.5]), dict(w='www.a.org'), dict(d='javascript:alert(1)'),
                   dict(inv='12'), dict(tid='12345678'), dict(per='衛部救字1141364249'), dict(v='2026/12/20'), dict(v='2027-02-01'), dict(src=[])):
            with self.subTest(kw):
                self.assertTrue(errs(**kw))

    def test_duplicates(self):
        self.assertTrue(C.check([BASE, BASE], DAY)[0])

    def test_all_real_tids_pass(self):
        self.assertEqual([o['tid'] for o in D if o['tid'] and not C.tid_ok(o['tid'])], [])

    def test_order_is_fixed(self):
        self.assertEqual(C.stable(D + [BASE], D), [])
        self.assertTrue(C.stable(D[:-1], D))
        self.assertTrue(C.stable([D[1], D[0]] + D[2:], D))

    def test_hidden_address(self):
        x = copy.deepcopy(D); x[47]['a'] = '苗栗縣苗栗市某某路1號'
        self.assertTrue(C.check(x, DAY)[0])
        self.assertTrue(C.detailed('苗栗縣苗栗市某某路1號', '苗栗縣苗栗市'))
        self.assertFalse(C.detailed('"苗栗縣苗栗市","https://www.twlcat.org/"', '苗栗縣苗栗市'))

    def test_extra(self):
        ok = {'0': {'n': BASE['n'], 'report': {'u': 'https://a.org/r', 'd': '2027-01-02'}}}
        self.assertEqual(C.check([BASE], DAY, None, ok)[0], [])
        for bad in ({'0': {'n': '別的團體'}}, {'9': {'n': BASE['n']}}, {'0': {'n': BASE['n'], 'report': {'u': 'x', 'd': '2027-01-02'}}}, {'0': {'n': BASE['n'], 'report': {'u': 'https://a.org/r'}}}):
            with self.subTest(bad):
                self.assertTrue(C.check([BASE], DAY, None, bad)[0])

    def test_files_in_step(self):
        self.assertEqual(C.files(D, ROOT), [])
        x = copy.deepcopy(D); x[3]['i'] = '改過的簡介'
        self.assertEqual(len([e for e in C.files(x, ROOT) if e.startswith(('3 ', 'org/3.html'))]), 2)


class Facts(unittest.TestCase):
    def note(self, per, note='', ext=None, day=DAY):
        return facts.permit_note(facts.permits({'per': per, 'note': note}, day, ext), day)

    def test_permit_wording(self):
        self.assertIn('很可能', self.note('衛部救字第1141364249號'))
        self.assertIn('不一定', self.note('衛部救字第1151360354號'))
        self.assertNotIn('很可能', self.note('衛部救字第1151360354號'))
        self.assertEqual(self.note('衛部救字第1161360354號'), '')
        self.assertIn('已經結束', self.note('衛部救字第1141364249號', '勸募許可期間到 2026-12-31'))
        self.assertNotIn('已經結束', self.note('衛部救字第1141364249號', '勸募許可期間到 2026-12-31', day=datetime.date(2026, 12, 31)))
        self.assertIn('2027-06-30', self.note('衛部救字第1151360354號', ext={'v': '衛部救字第1151360354號', 'e': '2027-06-30'}))

    def test_closed_volunteer_call(self):
        chk = {'moi': {'u': 'm', 'd': '2027-01-02'}, 'mof': {'u': 'f', 'd': '2027-01-02'}, 'o': {}}
        ex = {'0': {'n': BASE['n'], 'volunteer': {'u': 'https://a.org/v', 's': '1/3 截止', 'd': '2027-01-02', 'e': '2027-01-03'}}}
        get = lambda day: next(r['v'] for r in facts.one(0, BASE, chk, ex, day)['rows'] if r['l'] == '志工')
        self.assertEqual(get(datetime.date(2027, 1, 3)), '1/3 截止')
        self.assertEqual(get(datetime.date(2027, 1, 4)), '志工資訊')

    def test_old_check_date_is_not_reused(self):
        chk = {'moi': {'u': 'm', 'd': '2027-01-02'}, 'mof': {'u': 'f', 'd': '2027-01-02'}, 'o': {'0': {'inv': '111'}}}
        row = lambda o: next(r for r in facts.one(0, o, chk, {}, DAY)['rows'] if r['l'] == '發票愛心碼')
        self.assertEqual(row({**BASE, 'inv': '111'}).get('d'), '2027-01-02')
        self.assertNotIn('d', row({**BASE, 'inv': '222'}))

    def test_every_row_has_source(self):
        chk = json.load(open(os.path.join(ROOT, 'checks.json'), encoding='utf-8'))
        for k, o in enumerate(D):
            f = facts.one(k, o, chk, {}, DAY)
            self.assertTrue(all(r.get('s') for r in f['rows']))
            self.assertEqual(len(f['open']), 4)


class Gov(unittest.TestCase):
    def test_compare(self):
        moi = [['9', '社團法人測試協會', '1070208', '', '某人', '1']]; mof = [['1', '測試協會', '111', '', '01013257', '臺北市']]
        got, bad = G.compare([{**BASE, 'seq': '9', 'inv': '111', 'tid': '01013257'}], moi, mof)
        self.assertEqual((got['0'], bad), ({'seq': '9', 'est': '2018-02-08', 'inv': '111', 'tid': '01013257'}, []))
        got, bad = G.compare([{**BASE, 'n': '別的協會', 'seq': '9', 'inv': '999', 'tid': '04140854'}], moi, mof)
        self.assertEqual((got, len(bad)), ({}, 3))


if __name__ == '__main__':
    unittest.main()
