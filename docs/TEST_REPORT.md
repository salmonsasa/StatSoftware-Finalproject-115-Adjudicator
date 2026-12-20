# 統計裁決者｜圖文指南與交件驗收

> 以下原始環境與四份 JSON 為指南版歷史驗收；本次實測見[交件重跑](#交件重跑)。
2026-12-20 · macOS 15.6.1 arm64，Python 3.13.0，R 4.5.0，renv 1.3.1，jsonlite 2.0.0，Node 26.14.0，Playwright 1.66.1，Chrome 159.0.8154.108。

## 執行與結果

由根目錄執行。Playwright 是選配的開發工具，安裝方式見 [README](../README.md)。本機使用 /usr/local/bin 下的 Python、Node、Rscript。測試透過 NODE_PATH 指向暫存安裝，正式頁不使用 Node。

```sh
python3 scripts/check_reproducibility.py
python3 scripts/build_game.py --run-r
python3 scripts/build_game.py
python3 tests/test_pipeline.py
CAPTURE=1 node tests/browser.cjs
git diff --check
```

- 第一階段：檢視原有 12 張 JPG，透過離線 Chrome 重新操作並補拍。首次驗收發現連續翻閱時 Esc 未穩定縮圖，修正後桌機與觸控模擬逐頁通過，才開始搬移。原 HTML 1,676,654 bytes，第一階段 4,879,270 bytes，最終壓縮及欄位移除後 3,512,303 bytes。
- 第二階段：兩份來源題庫共用 14 欄驗證。函式與實際 CLI 測試含缺主張、空白主張、未知欄、答案欄、型別、統計範圍。隔離副本測 R 直入非法題、過期來源、圖片遺失與舊產物保護。沿用專案 jsonlite library，本次未跳過 R。
- 正式六題交叉驗證通過（容差 1e-4）；Z 表全格、t 表 df 1、2、3、10、198、199 和正式 t 題 df 核對。另測 54 組分布、尾向、α 與 df 組合，及臨界點兩側各一題。與搬移前比較，除移除的來源欄位外，全部統計結果、表格與曲線相同。
- [資料快照](../data/SNAPSHOTS.md)：限定四份，版本、檔案大小、SHA-256 均通過。示例與原題 v1.1.0、衍生 v2.1.0、觀念題純搬移 v1.0.0。未全面更新或驗收整份清單。
- [Playwright](../tests/browser.cjs) 以 file://、離線模式在 1360×960 和 390×844 各跑六題。首頁、三卡跳過、局內目錄、鍵盤與觸控翻頁、圖片解碼、縮放、捲動位置、焦點、狀態不變、無額外請求及無殘留佔位符均通過。24 張圖各嵌入一次。局內只開放操作參考，裁決後兩頁只截取按鈕區，避免透露座標。
- [遊戲回歸](../tests/test_game.js) 由 Playwright 載入，使用瀏覽器內 DOM 操作完成 Z／t、裁決三階段、幽魂、HP、重玩、300 組種子與完成站通行；另用隔離狀態測負號、近界及死亡。遊戲流程不是每一步都以硬體輸入測試。
- 未測實體手機、Safari、Firefox 或螢幕閱讀器。局內資訊限制適用於 UI，不防止檢視離線檔原始碼。

## 指南驗收畫面

| 功能 | 桌機 | 手機尺寸 |
|---|---|---|
| 首頁目錄 | [桌機](screenshots/guide-index.jpg) | [觸控模擬](screenshots/guide-index-mobile.jpg) |
| 快速上手 | [桌機](screenshots/guide-quick.jpg) | [觸控模擬](screenshots/guide-quick-mobile.jpg) |
| 操作圖文 | [桌機](screenshots/guide-reference.jpg) | [觸控模擬](screenshots/guide-reference-mobile.jpg) |
| 完整流程 | [桌機](screenshots/guide-walkthrough.jpg) | [觸控模擬](screenshots/guide-walkthrough-mobile.jpg) |
| 局內目錄 | [桌機](screenshots/guide-field.jpg) | [觸控模擬](screenshots/guide-field-mobile.jpg) |
| 放大平移 | [桌機](screenshots/guide-zoom.jpg) | [觸控模擬](screenshots/guide-zoom-mobile.jpg) |

## 逐頁素材對照

由 [共用頁面資料](../src/guide.json) 決定內容與頁序。同一頁可跨目錄重用。主線 Q03／種子 102，t 分支 Q02／101。手機、設定等獨立操作圖另取局。上述驗收截圖不嵌回指南。

| 主題 | 實拍原圖 | 離線圖 | 入口 |
|---|---|---|---|
| 開始冒險 | [home.jpg](screenshots/home.jpg) | [壓縮版](../src/assets/guide/home.jpg) | 快速 |
| 閱讀案件與探索 | [departure.jpg](screenshots/departure.jpg) | [壓縮版](../src/assets/guide/departure.jpg) | 快速、操作、完整 |
| 行動操作與筆記 | [mobile.jpg](screenshots/mobile.jpg) | [壓縮版](../src/assets/guide/mobile.jpg) | 快速、操作 |
| 進階設定 | [settings.jpg](screenshots/settings.jpg) | [壓縮版](../src/assets/guide/settings.jpg) | 快速、操作 |
| 假設建立機 | [hypothesis.jpg](screenshots/hypothesis.jpg) | [壓縮版](../src/assets/guide/hypothesis.jpg) | 操作 |
| 抽樣資訊包 | [sample.jpg](screenshots/sample.jpg) | [壓縮版](../src/assets/guide/sample.jpg) | 快速、操作 |
| 統計量計算器 | [calculator.jpg](screenshots/calculator.jpg) | [壓縮版](../src/assets/guide/calculator.jpg) | 操作 |
| 臨界值表 · Z | [z-blank.jpg](screenshots/z-blank.jpg) | [壓縮版](../src/assets/guide/z-blank.jpg) | 操作 |
| 臨界值表 · t | [t-blank.jpg](screenshots/t-blank.jpg) | [壓縮版](../src/assets/guide/t-blank.jpg) | 操作 |
| 裁決庭 · 建立拒絕域 | [boundary.jpg](screenshots/boundary.jpg) | [壓縮版](../src/assets/guide/boundary.jpg) | 操作 |
| 裁決庭 · 標出本題統計量 | [observation.jpg](screenshots/observation.jpg) | [壓縮版](../src/assets/guide/observation.jpg) | 操作 |
| 裁決庭 · 作出裁決 | [decision.jpg](screenshots/decision.jpg) | [壓縮版](../src/assets/guide/decision.jpg) | 快速、操作 |
| 幽魂遭遇 | [ghost.jpg](screenshots/ghost.jpg) | [壓縮版](../src/assets/guide/ghost.jpg) | 操作 |
| 示範 · 建立假設 | [established.jpg](screenshots/established.jpg) | [壓縮版](../src/assets/guide/established.jpg) | 完整 |
| 示範 · 取得樣本 | [collected.jpg](screenshots/collected.jpg) | [壓縮版](../src/assets/guide/collected.jpg) | 完整 |
| 示範 · 核對筆記 | [notes.jpg](screenshots/notes.jpg) | [壓縮版](../src/assets/guide/notes.jpg) | 完整 |
| 示範 · 組裝算式 | [formula.jpg](screenshots/formula.jpg) | [壓縮版](../src/assets/guide/formula.jpg) | 完整 |
| 示範 · Z 查表 | [z-read.jpg](screenshots/z-read.jpg) | [壓縮版](../src/assets/guide/z-read.jpg) | 完整 |
| 另一分支 · t 查表 | [t-read.jpg](screenshots/t-read.jpg) | [壓縮版](../src/assets/guide/t-read.jpg) | 完整 |
| 示範 · 拒絕域 | [region.jpg](screenshots/region.jpg) | [壓縮版](../src/assets/guide/region.jpg) | 完整 |
| 示範 · 觀察值 | [stat.jpg](screenshots/stat.jpg) | [壓縮版](../src/assets/guide/stat.jpg) | 完整 |
| 示範 · 最終判斷 | [verdict.jpg](screenshots/verdict.jpg) | [壓縮版](../src/assets/guide/verdict.jpg) | 完整 |
| 勝利與重玩 | [summary.jpg](screenshots/summary.jpg) | [壓縮版](../src/assets/guide/summary.jpg) | 快速、完整 |
| 失敗與重試 | [defeat.jpg](screenshots/defeat.jpg) | [壓縮版](../src/assets/guide/defeat.jpg) | 快速、完整 |

## 乾淨副本

只複製原始程式、素材、文件、設定、來源題庫與快照中繼資料，不複製生成 HTML 或衍生答案。使用專案 renv library 重跑上列建置、Python 與瀏覽器測試，以 cmp 比對兩個產物，並檢查範圍內的本機 Markdown 路徑。

結果：首次將平台子目錄當作 renv 根目錄時找不到 jsonlite。改在暫存副本連結專案的 renv/library，重跑後兩種建置與正式 HTML、R 結果逐位元相同；兩種視窗各六題通過。納入範圍的本機 Markdown 連結無缺檔。

## 交件重跑

2026-12-20，be45785 隔離副本，macOS 15.6.1 arm64、Python 3.13.5（無專案虛擬環境）、R 4.5.0、renv 1.3.1、jsonlite 2.0.0、Node 26.14.0、Playwright 1.66.1、Chrome 159.0.8154.108。沿用現有 R library 與暫存 NODE_PATH。以下共用上述日期與環境，從根目錄執行。

| 命令或檢查 | 預期 | 實際 | 判定 |
|---|---|---|---|
| `python3 scripts/check_reproducibility.py` | 示例及環境紀錄可讀 | 兩題通過、示範抽樣 5 次 | PASS |
| `python3 .claude/skills/question-generator/Validate.py` | 6 題合法 | 退出 0 | PASS |
| `python3 scripts/build_game.py` | 可用既有結果 | 6 題、50 觀念題 | PASS |
| `python3 scripts/build_game.py --run-r` | 重建可重現 | cmp 比對 HTML 與衍生 JSON 均相同 | PASS |
| `python3 tests/test_pipeline.py` | 未取位值誤差 ≤ 1e-4、裁決相同，非法值阻擋 | 6 題、Z 全表、t 抽查、54 組與近界、缺圖與錯題均通過；約 7.14 秒 | PASS |
| `node tests/browser.cjs` | 離線兩尺寸可完成 | 1360×960、390×844 觸控模擬各 6 局，指南、扣血、幽魂、裁決、重玩與 24 圖通過 | PASS |
| `node tests/maze_compare.cjs` | 與附件及倉庫 CSV 相同 | 300 列逐位元組一致 | PASS |
| 本機 Markdown 路徑、大小寫與錨點；五份資料大小及 SHA-256 | 無失效引用，限定資料均一致 | 見[快照](../data/SNAPSHOTS.md)，JSON 四份及 CSV 一份 | PASS |
| 全新安裝、非作者重跑、實體手機、其他瀏覽器、螢幕閱讀器 | 另行取得證據 | 沿用本機依賴，無外部測試者或裝置紀錄 | SKIP |

### 補充實驗

核對附件與 be45785 的腳本及 CSV 相同後，在隔離副本執行。腳本讀取可信模板，以相同的 0–299 種子分別生成兩批圖，再用獨立 DFS 檢查。僅驗起點連通：227 張通行、73 張受阻（75.7% 通行）；逐段驗證：300 張通行、0 張受阻（100%）。種子 2 在基準法第一段受阻。差異 24.3 個百分點只適用地形，並非玩家或教學成效。

### 六題對照

以下依 R 輸出取位展示；驗算使用原始精度。標準差欄 Z 用 σ、t 用 s。

| 題 | 分布與尾向 | n | μ₀ | 平均 | 標準差 | α | 統計量 | 臨界值 | p | 裁決 H₀ |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Q01 | Z 左 |49|12|10.94|2.8|.05|−2.65|−1.644854|.004025|拒絕|
| Q02 | t 右 |25|5|5.27|1.5|.05|0.90|1.710882|.188531|不拒絕|
| Q03 | Z 雙 |64|3.2|3.68|2|.05|1.92|±1.959964|.054858|不拒絕|
| Q04 | t 左 |16|15|14.08|2|.05|−1.84|−1.753050|.042820|拒絕|
| Q05 | Z 右 |100|360|362.9|20|.01|1.45|2.326348|.073529|不拒絕|
| Q06 | t 雙 |36|100|94.5|12|.10|−2.75|±1.689572|.009368|拒絕|
