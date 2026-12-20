# StatSoftware-Finalproject-115-Adjudicator（假設檢定 8×8 迷宮闖關遊戲）

本專案為國立政治大學統計學系「115 學年度第 1 學期 程式設計與統計軟體」期末專題作品（Adjudicator），將單母體平均數假設檢定（$z$ 檢定與 $t$ 檢定）的完整推理流程結合 8×8 迷宮闖關遊戲，讓使用者在離線網頁中實際完成「建立假設 → 收集樣本資訊 → 計算統計量 → 查臨界值 → 觀察密度曲線與拒絕域並下裁決」五階段挑戰，同時透過「統計幽魂」觀念題檢核常見統計迷思。

> **即時示範入口**：完成建置後，直接以瀏覽器開啟 [index.html](index.html) 即可完全離線遊玩（無需後端伺服器、無外部 CDN／API、無付費限制）。

---

## 1. 專題問題與功能範圍

### 專題問題
初學者在做單母體假設檢定時，常遇到「套用公式但未判斷對立假設方向（左尾／右尾／雙尾）」、「混淆已知母體標準差 $\sigma$（$z$ 檢定）與樣本標準差 $s$（$t$ 檢定）」、「雙尾檢定查表忘記將單尾機率 $\times 2$」及「分不清 $p$ 值與拒絕域面積」等問題。本專案針對此學習痛點，建構「**Python 題庫驗證與建置 + R 確定性統計運算 + 純靜態離線 HTML5 互動迷宮**」的可重現教學遊戲系統。

### 功能範圍
1. **R 與 Python 雙語言協作管線**：
   - **Python（`3.13.0`）**：題庫欄位與防答案洩漏驗證（[.claude/skills/question-generator/Validate.py](.claude/skills/question-generator/Validate.py)）、環境與雜湊快照檢核（[scripts/](scripts/)）、將 R 計算結果與觀念題嵌入靜態網頁（[scripts/build_game.py](scripts/build_game.py)）、獨立數理交叉驗證與端對端測試（[tests/test_pipeline.py](tests/test_pipeline.py)）。
   - **R（`4.5.0`）**：讀取通過驗證的題庫，以 [Compute.R](Compute.R) 確定性計算標準誤 `se`、自由度 `df`、檢定統計量 `stat`、臨界值 `crit`、`p` 值、檢定決策 `decision`、中文結論 `conclusion`，另產出兩張共用臨界值查詢表和 161 點密度曲線。
2. **假設檢定 8×8 迷宮闖關遊戲（[src/game_template.html](src/game_template.html) → [index.html](index.html)）**：
   - **種子迷宮產生器**：使用可重現的種子 PRNG（支援顯示、重玩同種子或切換新種子）以 Randomized DFS 搭配額外迴路生成 8×8 迷宮，並以 BFS 驗證起點至 5 個工作站與 5 隻「統計幽魂」皆可達；另分段封鎖未輪到的站點，確認不必被迫扣血。
   - **回合制移動與防跳關規則**：玩家初始 100 HP，透過方向鍵、WASD 或點擊相鄰通道移動；每走 1 步幽魂同步移動 1 步（開啟題目視窗時凍結地圖）。必須依序造訪 5 個工作站（跳關扣 20 HP）：
     1. **假設建立機**：判斷左尾（`<`）、右尾（`>`）或雙尾（`!=`）。
     2. **抽樣資訊包**：蒐集 $n$、$\bar{x}$ 與 $\sigma$ 或 $s$ 至線索面板。
     3. **統計量計算器**：選分布，依固定括號填入四個資料、三個運算符及一元運算。可拖放、點選、鍵盤操作、復原或清空。
     4. **臨界值表**：單尾查 c = 1 − α，雙尾查 c = 1 − α/2。Z 表反查最接近的左累積機率（萬分位同距皆可），t 表按 df 和單尾累積機率欄取值。
     5. **裁決庭**：先確認尾向與拒絕域，再定位帶符號統計量，最後裁決。每次有效答錯扣 10 HP，保留已確認階段。
   - **統計幽魂挑戰**：碰撞幽魂後抽出不重複之自編統計觀念題（共 50 題），答錯扣 10 HP 並顯示詳解，答對不扣血並顯示詳解後幽魂消失；HP 歸零進入 Game Over 畫面並可重試本題或開新局。

---

## 2. 成員與責任（交件前請填寫組別與姓名）

> [!NOTE]
> 請於定稿前將下表之 `[待填寫]` 替換為實際組別、成員姓名／經核准之公開署名，並確保與成果網站（`index.htm`）、書面報告、簡報及附錄 D 同意書一致（請勿公開完整學號或私人聯絡資訊）。

| 組別 | 成員姓名／公開署名 | 工作角色 | 主要負責項目與檔案 | 交叉審查人 |
|---|---|---|---|---|
| `[待填寫組別]` | `[成員 A 待填寫]` | 問題與統計設計 | 假設檢定題庫情境設計、[Compute.R](Compute.R)、統計公式與數值檢核 | `[成員 B 待填寫]` |
| `[待填寫組別]` | `[成員 B 待填寫]` | 資料與程式實作 | [.claude/skills/question-generator/](.claude/skills/question-generator/SKILL.md)、[scripts/build_game.py](scripts/build_game.py)、環境鎖定與資料快照 | `[成員 C 待填寫]` |
| `[待填寫組別]` | `[成員 C 待填寫]` | 遊戲介面與前端互動 | [src/game_template.html](src/game_template.html)、8×8 迷宮 PRNG、PDF 互動圖表與無障礙對比 | `[成員 D 待填寫]` |
| `[待填寫組別]` | `[成員 D 待填寫]` | 測試、AI 協作與整合文件 | [tests/test_pipeline.py](tests/test_pipeline.py)、端對端試玩驗證、[README.md](README.md)、[REPRODUCIBILITY.md](REPRODUCIBILITY.md) 與報告媒體 | `[成員 A 待填寫]` |

---

## 3. 資料來源與授權

| 資料檔案 | 來源與性質 | 數量／內容 | 授權與隱私說明 |
|---|---|---|---|
| `data/questions.json` | 專案合成校園與日常生活情境（透過 `question-generator` skill 生成並固定快照，不依賴外部網路 API） | 6 題假設檢定題庫（涵蓋 `z`／`t` 檢定、`lt`／`gt`／`ne` 與三種難度） | 原創合成資料，無真實個資（PII）；可依專案公開範圍重製與教學使用 |
| [data/stats_concept_questions.json](data/stats_concept_questions.json) | 團隊自編統計學觀念題庫 | 50 題四選一單選題（含 `topic`、`options`、`answer`、`explanation`） | 原創教學題庫，無版權爭議或外部受限內容 |
| [data/example_questions.json](data/example_questions.json) | 公開合成示例 | 兩題示例 | 歷史 test.json 目前缺檔，未變更 manifest |
| `data/computed_questions.json` | 由 [Compute.R](Compute.R) 依 `data/questions.json` 確定性計算產出 | 完整統計解答、共用表格 與 `pdf_curve` | 衍生計算結果，由 R 腳本 100% 重建 |

> 完整資料快照版本、產生日期、SHA-256 雜湊與「資料不能公開時之取得程序」請見 [data/SNAPSHOTS.md](data/SNAPSHOTS.md) 與 [data/manifest.json](data/manifest.json)。

---

## 4. 作業系統、版本與環境建立

### 開發與驗證環境
- **作業系統**：macOS Sequoia 15.6.1（`aarch64-apple-darwin20`）；純靜態遊戲輸出 [index.html](index.html) 亦可於 Windows / Linux / 行動裝置現代瀏覽器開啟。
- **R 版本**：`4.5.0`（2025-04-11），鎖定檔見 [renv.lock](renv.lock)，完整套件與 `sessionInfo()` 見 [docs/R_session_info.txt](docs/R_session_info.txt)（主要使用 `jsonlite 2.0.0` 與基礎 `stats` 套件）。
- **Python 版本**：`3.13.0`，虛擬環境規範見 [requirements.txt](requirements.txt)（所有專案腳本僅使用 Python 3.13.0 標準函式庫，不上傳 `.venv/`）。

> 所有指令皆須於**專案根目錄（`.`）**執行，嚴禁寫死絕對路徑。

### 步驟 1：還原 R 環境（`renv::restore()`）
專案根目錄的 [.Rprofile](.Rprofile) 會自動載入 [renv/activate.R](renv/activate.R)。首次複製專案後於根目錄執行：
```bash
Rscript -e 'renv::restore(prompt = FALSE)'
```
（或於互動式 R 工作階段中執行 `renv::restore()`）。

### 步驟 2：建立 Python 虛擬環境（`.venv` + `requirements.txt`）
```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

---

## 5. 完整安裝與執行順序

請依下列順序從專案根目錄執行完整資料管線：

```bash
# 1. 驗證輸入題庫欄位與防答案洩漏規則（Validate.py）
.venv/bin/python .claude/skills/question-generator/Validate.py

# 2. 執行 R 統計計算核心，產出 data/computed_questions.json
Rscript Compute.R

# 3. 驗證資料與建置自給自足的靜態網頁 index.html
.venv/bin/python scripts/build_game.py
# （亦可加上 --run-r 一次執行 R 計算與建置：.venv/bin/python scripts/build_game.py --run-r）

# 4. 執行自動化測試與獨立數理交叉檢核
.venv/bin/python tests/test_pipeline.py
```

最後直接於瀏覽器開啟 [index.html](index.html)（或執行 `open index.html`）即可開始遊戲。

---

## 6. 最小示例：輸入、預期輸出、容差與執行時間

### 最小示例輸入
- 單題情境輸入範例：[test.json](test.json)（便當店午間取餐排隊時間，`test = "t"`, `h1 = "lt"`, `alpha = 0.05`, `mu0 = 12.0`, `n = 49`, `xbar = 10.9`, `s = 3.5`）。
- 題庫格式公開示例：[data/example_questions.json](data/example_questions.json)（包含 `PUB-EX-01` 與 `PUB-EX-02` 兩題合成情境，結構與 `data/questions.json` 完全一致且不含答案欄位）。

### 預期輸出與數值／互動容差
1. **R 計算輸出（`data/computed_questions.json`）**：
   - 根物件 questions 保存原題、se、df、stat、crit、crit_cutoffs、cumulative、p、decision、conclusion 和 pdf_curve；tables 保存 z（35×10）、columns 和 t（199×11）。
   - 若以歷史 test.json 對應參數（`n = 49`, `xbar = 10.9`, `mu0 = 12.0`, `s = 3.5`, `h1 = "lt"`, `alpha = 0.05`）計算，理論值為：`se = 0.5`、`df = 48`、`stat = -2.2`、`crit ≈ -1.677224`、`p ≈ 0.016316`、`decision = "reject"`。
2. **數值驗證容差（`tests/test_pipeline.py`）**：
   - Python 標準函式庫（常態 CDF 採 `math.erf`、Student-$t$ CDF 採數值積分／正則化不完全貝塔函數）獨立重算 `se`、`df`、`stat`、`crit`、`p` 後，與 R 輸出比對容差皆須 **$\le 1\times 10^{-4}$**，且 `decision` 必須完全一致。
3. **遊戲互動（裁決庭 PDF 滑動標記容差）**：
   - 座標容差 ±0.02，方向鍵或按鈕步進 0.01。通過才校準，雙尾觀察值也須符號正確。嚴格超界才拒絕，p 僅在結算交叉說明。

### 舊版實測紀錄（非本版驗收）
- `.venv/bin/python .claude/skills/question-generator/Validate.py`：約 `0.07s`（exit 0）。
- `.venv/bin/python tests/test_pipeline.py`：實測 `0.641s` 全部通過（`Q01`–`Q06` 6 題統計量、臨界值、$p$ 值、查表資料與 161 點 PDF 曲線與 R 誤差皆 $< 10^{-4}$，實測上限 $\le 4.90\times 10^{-7}$；`Validate.py` 正常／`n=4` 邊界／異常案例皆符合預期；[index.html](index.html) 154,852 bytes 內嵌 6 題情境與 50 題觀念題、外部 URL 數量為 `0`）。
- `Rscript scripts/record_r_env.R` 與 `Rscript -e 'renv::status()'`：合計約 `24s`（含 `renv` 沙盒啟動約 `10s`/次），輸出 `No issues found -- the project is in a consistent state.`。
- 單次執行 `Rscript Compute.R` 與 `.venv/bin/python scripts/build_game.py` 亦於本機數秒至十數秒內完成（視 `renv` 沙盒檢查時間而定）。

---

## 7. 完整重跑方式與離線執行說明

### 完整重跑（從環境檢查到網頁建置與驗證）
```bash
# 檢查 Python / R 環境與 RNG 記錄
.venv/bin/python scripts/check_reproducibility.py
Rscript scripts/record_r_env.R
Rscript -e 'renv::status()'

# 下方管線測試會核對本版四份資料的 SHA-256、版本和大小

# 完整重建與測試管線
.venv/bin/python .claude/skills/question-generator/Validate.py
Rscript Compute.R
.venv/bin/python scripts/build_game.py
.venv/bin/python tests/test_pipeline.py
```

### 離線執行、網路／API 依賴與費用說明
- **完全離線可玩**：建置完成後的 [index.html](index.html) 將全部題庫、R 計算結果、50 題觀念題、CSS 與 Vanilla JS 內嵌於單一 HTML 檔中，**零外部 `<script>`、`<link>`、CDN、字型或網路 API 請求**，可直接透過 `file://` 協定在無網路環境運行，無任何付費或流量限制。
- **需要網路的步驟（僅限首次環境建置）**：僅初次在新機器執行 `renv::restore()` 下載 R `jsonlite` 套件時需要網路連線；若無網路，亦可透過教師提供之離線套件快取或直接開啟已提交於 repo 的 [index.html](index.html) 進行示範與試玩。

---

## 8. 測試方法、資料取得與已知問題

### 測試方法
1. **題庫與管線自動化測試（`tests/test_pipeline.py`）**：
   - 以 Python 獨立計算每題 `se`、`df`、`stat`、`crit`、`p` 與 `decision`，比對 `data/computed_questions.json`（容差 `1e-4`）。
   - 驗證 `Validate.py` 之正常案例、邊界案例（例如 `n = 4`）與異常拒絕案例（`xbar == mu0`、夾帶答案欄位 `p`、缺少必要欄位）。
   - 驗證 [index.html](index.html) 內嵌題庫與 50 題觀念題完整性，且無任何 `http://` / `https://` 外部腳本或樣式相依。
2. **環境與快照測試**：
   - `.venv/bin/python scripts/check_reproducibility.py`（已通過：`data/example_questions.json PASSED`）
   - `.venv/bin/python scripts/snapshot_manifest.py --verify`（目前 test.json 缺檔，其他四筆通過）
   - `Rscript -e 'renv::status()'`（已通過：`No issues found -- the project is in a consistent state.`）
3. **實機瀏覽器端對端試玩與規範稽核**：
   - 舊版經 Google Chrome 158 Headless（CDP 連線 `file://.../index.html`）實機端對端試玩，0 個 JS console/page error，完整通過 8×8 迷宮移動、跳關 `-20 HP`、第 1–5 站含錯誤扣血與復原、$z$/$t$ 查表、PDF 曲線拖曳與裁決通關（Victory）、幽魂觀念題扣血與消失、HP 歸零 Game Over 與重試開新局。詳細逐項稽核報告見 [docs/archive/RUBRIC_AUDIT.md](docs/archive/RUBRIC_AUDIT.md)。

### 資料不能公開時的取得程序與合成示例
- 本專案目前所有內建題庫皆為去識別化合成資料與自編觀念題，無不可公開之個資或受限資料。
- 若未來擴充需引用課程或機構受限原始資料，規範如下：受限原始檔不得上傳至 GitHub（需置於 `.gitignore` 排除路徑），並須於倉庫內保留結構相容之公開合成示例（即 [data/example_questions.json](data/example_questions.json)）與 SHA-256 雜湊清單（[data/manifest.json](data/manifest.json)）。完整申請流程與驗證指令見 [data/SNAPSHOTS.md](data/SNAPSHOTS.md)。

### 已知問題與限制
1. **題目固定快照與跨語言 RNG 差異**：因 AI 產題不具確定性，且 R 與 Python 即使使用相同 `Mersenne-Twister` 種子亦不會產生相同隨機序列（詳見 [REPRODUCIBILITY.md](REPRODUCIBILITY.md)），跨語言流程須以已驗證之 `data/questions.json` 固定快照交接。
2. **第 4 站 $z$ 表查表範圍限制**：互動式標準常態分布表涵蓋 $|z| \in [0.00, 3.49]$，另依遊戲出題規範要求所有題目之檢定統計量皆滿足 $|stat| \le 3.3$。
3. **單一母體假設範圍**：目前遊戲核心僅涵蓋單母體平均數之 $z$ 檢定與 $t$ 檢定（`alpha` 支援 `0.1`、`0.05`、`0.01`），尚未包含雙樣本檢定、變異數檢定或卡方檢定。
4. **團體交件待補項目**：正式組別名稱、成員署名、書面報告、簡報、5–7 分鐘 MP4 影片連結與附錄 D 授權同意書須於最終交件前由組員手動補齊。

---

## 9. 專案檔案結構與持續維護清單

- [Compute.R](Compute.R)：R 假設檢定統計量、查表矩陣與 PDF 曲線計算核心。
- [.claude/skills/question-generator/](.claude/skills/question-generator/SKILL.md)：題目生成技能規範與 [Validate.py](.claude/skills/question-generator/Validate.py)。
- [src/game_template.html](src/game_template.html) / [index.html](index.html)：迷宮遊戲前端模板與編譯後單檔離線網頁。
- [scripts/](scripts/)：`build_game.py`、`check_reproducibility.py`、`snapshot_manifest.py`、`record_r_env.R`。
- [REPRODUCIBILITY.md](REPRODUCIBILITY.md) 與 [config/reproducibility.json](config/reproducibility.json)：R / Python 環境、相對路徑與亂數／迷宮種子紀錄。
- [data/SNAPSHOTS.md](data/SNAPSHOTS.md) 與 [data/manifest.json](data/manifest.json)：資料快照清單（版本、日期、SHA-256 雜湊）與受限資料規範。
- [docs/R_session_info.txt](docs/R_session_info.txt)：R 版本、`RNGkind()` 與完整 `sessionInfo()`。
- [docs/archive/RUBRIC_AUDIT.md](docs/archive/RUBRIC_AUDIT.md)：依據課程期末報告指引之逐項稽核與實機試玩紀錄。

### 持續維護清單（每次改動後）
1. **改動 R 套件**：執行 `renv::snapshot()` 更新 [renv.lock](renv.lock)，再執行 `Rscript scripts/record_r_env.R` 更新 [docs/R_session_info.txt](docs/R_session_info.txt)。
2. **改動 Python 套件**：執行 `.venv/bin/python -m pip freeze > requirements.txt` 保持版本明確（`==`）。
3. **新增或調整亂數模擬**：同步更新 [config/reproducibility.json](config/reproducibility.json) 中的種子、次數與演算法方法。
4. **新增或更新資料檔案**：只更新有異動的快照條目（純搬移只換路徑），並同步更新 [data/SNAPSHOTS.md](data/SNAPSHOTS.md) 的版本、日期與取得說明。

### 離線改版操作及回歸測試

地圖清單按位置排列，一般檢定答錯或踏入錯站扣 20 HP，不提供解題提示。關閉未完成挑戰後可點玩家格，或在焦點不在控制項時按 Enter 原地重開。完成後以綠勾標記，再經過不開窗。勝敗均展示完整解法，查表為近似值，判定依 R 結果。

原題必填非空 claim，不接受額外欄位。驗證失敗逐項寫入 stderr 並退出 1。使用 Python 3 執行 `python3 scripts/build_game.py`，僅當來源變動需要重算時加 `--run-r`。建置會比對全部來源欄位，驗證完成才替換產物。執行 `python3 tests/test_pipeline.py` 測試隔離副本（找不到 Rscript 時跳過 R 測試）。瀏覽器開啟 index.html 後可在開發者主控台執行 [test_game.js](tests/test_game.js)；測試會重新開始目前遊戲。

首頁提供可跳過的三頁說明；遊戲中可重看。設定內可換題、重玩或調整種子。手機可展開調查筆記。
[遺跡背景](src/assets/images/gate.jpg)及[九格圖塊](src/assets/images/tiles.jpg)為本次 ImageGen 原創素材，建置時以 data URI 內嵌，遊戲執行不需網路。見[實玩截圖](docs/screenshots/)。

### 圖文遺跡指南
首頁「遊戲說明」可讀快速上手、各站操作，或主動開啟含完整闖關順序的示範。開始冒險仍可跳過三張短教學。局內「說明」僅提供中性操作參考，結算可回看完整指南。點圖放大、拖曳平移，Esc 先縮圖再關閉；左右鍵翻頁。頁面與素材對照見 [guide.json](src/guide.json)，每個頁面鍵對應 [原圖](docs/screenshots/)及[內嵌圖](src/assets/guide/)的同名 JPG。

### 交件驗收
- [測試報告](docs/TEST_REPORT.md) · [Python 管線](tests/test_pipeline.py) · [遊戲回歸](tests/test_game.js) · [Playwright](tests/browser.cjs)
- 從專案根目錄執行 `python3 scripts/check_reproducibility.py`、`python3 scripts/build_game.py --run-r`、`python3 tests/test_pipeline.py`。只玩遊戲不必安裝任何工具。
- 選配瀏覽器測試需要 Node.js、Chrome 和 Playwright。可用 `npm install --prefix "$TMPDIR/adjudicator-dev" playwright@1.66.1`，再執行 `NODE_PATH="$TMPDIR/adjudicator-dev/node_modules" node tests/browser.cjs`。設定 CAPTURE=1 可重新擷取指南驗收圖，驗收圖不嵌回遊戲。
