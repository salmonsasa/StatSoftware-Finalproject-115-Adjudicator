# 可重現性與環境管理指南（Reproducibility Guide）

本文件規範專案在 **R、Python、前端迷宮 PRNG、路徑與亂數、資料快照** 五個面向的標準做法；**後續任何程式碼、套件或資料異動時，請同步更新對應設定與紀錄檔**。

---

## 1. R 環境（`renv` 與 `sessionInfo`）

- **鎖定檔與啟動檔**：
  - 套件版本鎖定於 [renv.lock](renv.lock)。
  - 專案啟動自動載入設定位於 [.Rprofile](.Rprofile) 與 [renv/activate.R](renv/activate.R)（搭配 [renv/settings.json](renv/settings.json)）。
  - 本機套件快取目錄（`renv/library/`、`renv/local/`、`renv/staging/` 等）已於 [.gitignore](.gitignore) 排除，不進版控。
- **R 版本與 `sessionInfo()`**：
  - 目前記錄版本：`R version 4.5.0 (2025-04-11)`（`aarch64-apple-darwin20`）。
  - 完整 `sessionInfo()`、attached 套件（`jsonlite 2.0.0`）與 RNG 設定已保存於 [docs/R_session_info.txt](docs/R_session_info.txt)。
- **R 計算核心（[Compute.R](Compute.R)）**：
  - 由 `data/questions.json` 讀入題目，以確定性計算（`pnorm`／`qnorm`／`dnorm` 與 `pt`／`qt`／`dt`，不含任何亂數抽樣）輸出每題之 `se`、`df`、`stat`、`crit`、`p`、`decision`、`conclusion`、`cumulative`、`crit_cutoffs` 與 161 點 `pdf_curve` 至 `data/computed_questions.json`（`jsonlite::toJSON(..., auto_unbox = TRUE, pretty = TRUE, digits = 15)`）。
- **還原與持續更新指令（`renv::restore()`）**：

```r
# 新環境／協作者複製專案後，於專案根目錄啟動 R 並執行：
renv::restore()

# 若後續新增、移除或升級 R 套件，請更新鎖定檔並重新輸出 sessionInfo：
renv::snapshot()
```

```bash
# 於專案根目錄更新 docs/R_session_info.txt 與檢查 renv 狀態
Rscript scripts/record_r_env.R
Rscript -e 'renv::status()'
```

---

## 2. Python 環境（`.venv` 與 `requirements.txt`）

- **虛擬環境**：使用專案根目錄下的 `.venv`（Python `3.13.0`）。
- **版本控管**：[.gitignore](.gitignore) 已明確排除 `.venv/`、`venv/` 與 `__pycache__/`，**絕對不上傳 `.venv`**。
- **版本明確的 `requirements.txt`**：
  - 所有第三方套件皆須在 [requirements.txt](requirements.txt) 中以 `==` 明確釘選版本（目前專案腳本皆僅使用 Python 3.13.0 標準函式庫）。
- **Python 管線與驗證腳本**：
  - [.claude/skills/question-generator/Validate.py](.claude/skills/question-generator/Validate.py)：驗證 `data/questions.json` 14 個必要欄位、型別、範圍與防答案外洩（禁止 `stat`、`crit`、`p`、`decision`、`df`）。
  - [scripts/build_game.py](scripts/build_game.py)：驗證並讀取 `data/computed_questions.json` 與 [data/stats_concept_questions.json](data/stats_concept_questions.json)，安全轉義後注入 [src/game_template.html](src/game_template.html) 產出單檔離線網頁 [index.html](index.html)（支援 `--run-r` 在原題驗證後才呼叫 `Rscript Compute.R`）。
  - [tests/test_pipeline.py](tests/test_pipeline.py)：以 Python 標準函式庫獨立重算（`math.erf` 常態 CDF、2000 步複合 Simpson 數值積分 Student-$t$ CDF、二分法反函數）驗證 `Q01`–`Q06` 容差 $\le 1\times 10^{-4}$；並於隔離暫存目錄執行 `Validate.py` 正常／邊界（`n=4`）／失敗案例測試，及驗證 [index.html](index.html) 零外部 URL。
- **建立／還原與持續更新指令**：

```bash
# 1. 建立虛擬環境（首次）
python3 -m venv .venv

# 2. 依 requirements.txt 安裝明確版本套件
.venv/bin/python -m pip install -r requirements.txt

# 3. 後續若安裝或更新套件，務必重新匯出明確版本：
.venv/bin/python -m pip freeze > requirements.txt
```

---

## 3. 相對路徑與亂數紀錄（Paths & RNG）

### 相對路徑規範
- 所有 R 與 Python 腳本一律從**專案根目錄（`.`）**執行，並**僅使用相對路徑**（例如 `data/questions.json`、`data/computed_questions.json`、`config/reproducibility.json`）。
- 嚴禁寫死本機絕對路徑（例如 `/Users/...`）或於分析腳本內呼叫 `setwd()`。

### 亂數種子、次數與方法紀錄
所有種子、抽樣／模擬次數與演算法皆集中記錄於 [config/reproducibility.json](config/reproducibility.json)：

| 語言 / 模組 | 預設種子 | 次數 / 範圍 | 演算法與呼叫方式 | 備註 |
|---|---:|---:|---|---|
| **R (`4.5.0`)** | `20261128` | `Compute.R` 6 題確定性計算；`record_r_env.R` `draws = 5` | `set.seed(seed, kind = "Mersenne-Twister", normal.kind = "Inversion", sample.kind = "Rejection")` | `Compute.R` 僅做確定性檢定計算，無亂數抽樣 |
| **Python (`3.13.0`)** | `20261128` | 檢查腳本 `draws = 5`；`test_pipeline.py` 6 題確定性交叉驗證 | `random.Random(seed).gauss(0.0, 1.0)`（`MT19937`） | 跨語言不可期望相同序列 |
| **JavaScript (`index.html`)** | `20261209` | 8×8 迷宮（最多 15 次嘗試）；每回合最多 5 隻幽魂 | `mulberry32(seed + attempt * 7919)`（迷宮 DFS + 迴路 + 站點配置）與 `mulberry32(mazeSeed + turns * 1013)`（幽魂移動） | 每次生成皆經 BFS 驗證起點 `(0,0)` 至 5 工作站與 5 幽魂皆可達；點選「隨機新種子」或隨機換題時使用 `Math.random()` |

> **重要警告：跨語言同種子不保證同序列**
> 即使 R 與 Python 皆使用 Mersenne Twister（`MT19937`）且設定完全相同的整數種子（例如 `20261128`），兩者在種子初始化（seed initialization）、32-bit 整數轉浮點精度、以及常態／抽樣轉換演算法（例如 R 的 Inversion / Rejection 與 Python 的 Ziggurat / Box-Muller 或 NumPy PCG64）皆不相同，因此**跨語言同種子不會產生相同的亂數序列**。跨語言流程（如 Python 產題、R 計算答案、前端載入固定題庫）必須透過已固定之 JSON 資料快照交接，不可依賴各自以相同種子重抽。

執行驗證腳本以確認環境與 RNG 狀態：

```bash
.venv/bin/python scripts/check_reproducibility.py
Rscript scripts/record_r_env.R
Rscript -e 'renv::status()'
```

---

## 4. 資料快照（Data Snapshots）

- 目前納入追蹤之 5 份資料快照為：`test.json`、`data/example_questions.json`、`data/questions.json`、`data/computed_questions.json` 與 `data/stats_concept_questions.json`。 工作樹缺少 test.json，因此 --verify 會失敗；未更新清單。
- 完整版本、下載／產生日期、SHA-256 雜湊與受限資料說明請見 [data/SNAPSHOTS.md](data/SNAPSHOTS.md) 與 [data/manifest.json](data/manifest.json)。
- 執行 `python3 tests/test_pipeline.py` 核對本版四份資料的 SHA-256 與大小；只更新實際異動的條目。

## 古代遺跡版
使用 `python3 scripts/build_game.py --run-r` 從原題重建。R 在 questions 外只生成一份 tables：z 為 pnorm(0:349 / 100) 四位小數；t 為自由度 1–199 的 qt(c,df) 三位小數。表格顯示精度不參與最終裁決。重跑時請保留 src 內兩張 JPEG，預設建置不重算。Python 管線測試另以暫存題庫核對三種 α 與三個 df；瀏覽器回歸見 [test_game.js](tests/test_game.js)。舊版稽核不代表本版結果。

## 圖文指南版（2026-12-20）
正式題庫及兩題示例共用 [Validate.py](.claude/skills/question-generator/Validate.py) 的 validate，限定 14 個欄位。執行 [環境核對](scripts/check_reproducibility.py) 後再重建。建置從 [頁面索引](src/guide.json) 逐一驗證 [指南圖片](src/assets/guide/)，以頁面鍵去重，連同 [美術素材](src/assets/images/) 嵌入單檔。不要將指南自己的驗收截圖放入指南。隔離測試從專案 R 環境找出 jsonlite 的 library 傳入子程序。詳見[驗收紀錄](docs/TEST_REPORT.md)。
