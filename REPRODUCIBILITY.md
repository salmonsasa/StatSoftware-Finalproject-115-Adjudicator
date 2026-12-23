# 重現指南｜G06

從 [GitHub](https://github.com/salmonsasa/StatSoftware-Finalproject-115-Adjudicator) 解壓縮至新目錄，進入含 [Compute.R](Compute.R) 的根目錄，包含隱藏啟動檔。報告基準 26a578b；含實驗的提交 be45785。正式交件須另記最終 SHA。重建會替換產物，請用副本。

| 目的 | 環境與操作 |
|---|---|
| 玩家 | 瀏覽器開啟 [index.html](index.html)，不需安裝或網路。 |
| 建置 | 建議 Python 3.13.0；本輪 macOS 15.6.1 arm64 使用 3.13.5。依 [README](README.md#重現與驗收) 建立並啟用虛擬環境；Windows 可用 .venv/Scripts/Activate.ps1。[requirements.txt](requirements.txt) 無第三方套件。已有答案用 python3 scripts/build_game.py。 |
| 重算 | R 4.5.0，由 [.Rprofile](.Rprofile) 啟動 renv 1.3.1，依 [鎖定檔](renv.lock) 還原 jsonlite 2.0.0。執行 README 完整流程，先驗來源再呼叫 R。環境疑義用 `Rscript -e 'renv::status()'`。 |
| 自動檢查 | [環境檢查](scripts/check_reproducibility.py)核對示例與 RNG；[管線測試](tests/test_pipeline.py)另驗正式題、數值、四份 JSON 及離線產物。缺 Rscript 時 R 子測試會跳過，不能算完整驗收。 |
| 選配 | Node 26.14.0 可重跑迷宮；[瀏覽器測試](tests/browser.cjs)另需 Playwright 1.66.1 及 Chrome（實測 159.0.8154.108）。 |

首次取得原始碼、R 套件或開發工具可能需網路；本次沿用本機已安裝環境，不等於從空快取驗證安裝。僅變更套件時更新鎖定檔；[環境紀錄](docs/R_session_info.txt)為 2026-12-13 歷史輸出，需更新時才執行 [紀錄腳本](scripts/record_r_env.R)。

## 選配測試（macOS／Linux）

```sh
work=$(mktemp -d)
node tests/maze_compare.cjs > "$work/maze.csv"
cmp "$work/maze.csv" data/maze.csv
# 若尚無 Playwright，在專案外安裝
npm install --prefix "$work" playwright@1.66.1
NODE_PATH="$work/node_modules" node tests/browser.cjs
```

請只在信任的版本執行：實驗讀取前端的迷宮函式，在記憶體移除逐段檢查作對照，不寫回前端。預期 cmp 無輸出且退出 0。瀏覽器測試載入[遊戲回歸](tests/test_game.js)，不需自行貼入主控台。設定 CAPTURE=1 會覆寫指南驗收截圖。

## 固定與隨機部分

[設定](config/reproducibility.json)的 R 與 Python 示範各用 20261128 抽 5 次常態；同種子不保證跨語言同序列。正式計算、建置與獨立驗算不抽樣，靠[資料快照](data/SNAPSHOTS.md)交接。六題誤差門檻 1e-4，裁決須相同；不同平台浮點輸出不一定逐位元組相同。

初始地圖 20261209。mulberry32 以種子加 7919 倍嘗試序號生成，最多 15 次後用備援圖；幽魂移動種子為地圖種子加 1013 倍回合。隨機選題、隨機換種子與幽魂抽題另用 Math.random()。重現請記錄題號、地圖種子、動作及遭遇。實驗直接呼叫產生器，包含 0；遊戲開局會正規化種子，不能用介面輸入 0 代替實驗。

交件前由外部同學從固定版重跑並記錄測試者、日期、環境、SHA、指令、預期、實際與修正，勿用[本機驗收](docs/TEST_REPORT.md)代替。

## 成果授權

© 2026 郭恩宇。專題影片採 CC BY-NC 4.0 授權，其餘公開成果採 MIT License。第三方內容依原授權，私密資料不在公開授權範圍內。詳見 [LICENSE](LICENSE)。
