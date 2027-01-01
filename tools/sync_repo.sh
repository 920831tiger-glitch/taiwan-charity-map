#!/bin/bash
# 把專案檔案裡的「團體資料」複製到 repo，重新產生頁面，再跑檢查。
# 程式（index.html、lib/、pages.py、facts.py、guides.py、csp.py、check_*.py）以 repo 為準，這裡不會蓋掉。
# 用法：bash sync_repo.sh [repo 路徑]
set -e
R=${1:-/home/user/taiwan-charity-map}; S=/mnt/project-files/charity-map
cp $S/site/{data.json,spotlight.json} $R/
cp $S/tools/{build.py,data2.py,fin.json,inv.json,goods.json,svc.json} $R/tools/
cp $S/taiwan_orgs.csv $R/data/
cd $R
/usr/bin/python3 -I tools/csp.py index.html
/usr/bin/python3 -I tools/pages.py
/usr/bin/python3 -I tools/check_data.py | sed -n '1,/^## 提醒/p'
