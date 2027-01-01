# 島嶼善行｜台灣公益團體地圖

依服務對象（兒少、長者、身障、動物……）找公益團體的互動地圖。每筆資料都附官方來源、捐款連結、勸募許可與發票愛心碼。

- 網站：https://twislandgood.org/
- 資料：`data/taiwan_orgs.csv`
- 網站檔案：`index.html`、`data.json`（由 `tools/build.py` → `tools/data2.py` 產生）、`counties.json`、`lib/`

新增團體時請一律加在清單最後面，因為分享連結 `#org-N` 用的是順序編號。

## 改資料或程式之後

```
python3 tools/check_gov.py     # 下載內政部、財政部名冊比對，更新 checks.json（改了序號、愛心碼、統編時）
python3 tools/csp.py index.html  # 改了 index.html 的程式時，更新安全設定的雜湊
python3 tools/pages.py         # 重新產生 org/、guide/、facts.json、sitemap.xml
python3 tools/check_data.py --base origin/main   # 檢查資料、產出檔和編號
python3 -m unittest discover -s tests && node --test tests/find.test.cjs
node --test tests/site.test.cjs   # 需要 playwright，用瀏覽器走一遍主要流程
```

- `data/extra.json`（可以沒有）：查證過的補充欄位，例如年報、定期定額、志工頁，每項都要有來源網址和日期。格式由 `check_data.py` 檢查。
- `checks.json` 只在值沒有改變時才算數，改了愛心碼卻沒重新比對，頁面不會顯示比對日期。

聯絡信箱：contact@twislandgood.org
