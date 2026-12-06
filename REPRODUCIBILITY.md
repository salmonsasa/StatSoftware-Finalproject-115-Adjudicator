# 可重現性與環境管理指南（Reproducibility Guide）

本文件規範專案在 **R、Python、路徑與亂數、資料快照** 四個面向的標準做法；**後續任何程式碼、套件或資料異動時，請同步更新對應設定與紀錄檔**。

---

## 1. R 環境（`renv` 與 `sessionInfo`）

- **鎖定檔與啟動檔**：
  - 套件版本鎖定於 [renv.lock](renv.lock)。
  - 專案啟動自動載入設定位於 [.Rprofile](.Rprofile) 與 [renv/activate.R](renv/activate.R)（搭配 [renv/settings.json](renv/settings.json)）。
  - 本機套件快取目錄（`renv/library/`、`renv/local/`、`renv/staging/` 等）已於 [.gitignore](.gitignore) 排除，不進版控。
- **R 版本與 `sessionInfo()`**：
  - 目前記錄版本：`R version 4.5.0 (2025-04-11)`（`aarch64-apple-darwin20`）。
  - 完整 `sessionInfo()`、attached 套件（`jsonlite 2.0.0`）與 RNG 設定已保存於 [docs/R_session_info.txt](docs/R_session_info.txt)。
- **還原與持續更新指令（`renv::restore()`）**：

```r
# 新環境／協作者複製專案後，於專案根目錄啟動 R 並執行：
renv::restore()

# 若後續新增、移除或升級 R 套件，請更新鎖定檔並重新輸出 sessionInfo：
renv::snapshot()
```

```bash
# 於專案根目錄更新 docs/R_session_info.txt
Rscript scripts/record_r_env.R
```

---

## 2. Python 環境（`.venv` 與 `requirements.txt`）

- **虛擬環境**：使用專案根目錄下的 `.venv`（Python `3.13.0`）。
- **版本控管**：[.gitignore](.gitignore) 已明確排除 `.venv/`、`venv/` 與 `__pycache__/`，**絕對不上傳 `.venv`**。
- **版本明確的 `requirements.txt`**：
  - 所有第三方套件皆須在 [requirements.txt](requirements.txt) 中以 `==` 明確釘選版本（目前專案腳本皆僅使用 Python 3.13.0 標準函式庫）。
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
- 所有 R 與 Python 腳本一律從**專案根目錄（`.`）**執行，並**僅使用相對路徑**（例如 `data/example_questions.json`、`config/reproducibility.json`）。
- 嚴禁寫死本機絕對路徑（例如 `/Users/...`）或於分析腳本內呼叫 `setwd()`。

### 亂數種子、次數與方法紀錄
所有種子、抽樣／模擬次數與演算法皆集中記錄於 [config/reproducibility.json](config/reproducibility.json)：

| 語言 | 預設種子 | 次數 / 樣本數 | 演算法與呼叫方式 | 備註 |
|---|---:|---:|---|---|
| **R (`4.5.0`)** | `20261128` | 單題測試 `n = 49`；檢查腳本 `draws = 5` | `set.seed(seed, kind = "Mersenne-Twister", normal.kind = "Inversion", sample.kind = "Rejection")` | `Compute.R` 僅做確定性檢定計算，無亂數抽樣 |
| **Python (`3.13.0`)** | `20261128` | 檢查腳本 `draws = 5` | `random.Random(seed).gauss(0.0, 1.0)`（`MT19937`） | 跨語言不可期望相同序列 |

> **重要警告：跨語言同種子不保證同序列**
> 即使 R 與 Python 皆使用 Mersenne Twister（`MT19937`）且設定完全相同的整數種子（例如 `20261128`），兩者在種子初始化（seed initialization）、32-bit 整數轉浮點精度、以及常態／抽樣轉換演算法（例如 R 的 Inversion / Rejection 與 Python 的 Ziggurat / Box-Muller 或 NumPy PCG64）皆不相同，因此**跨語言同種子不會產生相同的亂數序列**。跨語言流程（如 Python 產題、R 計算答案）必須透過已固定之 JSON 資料快照交接，不可依賴各自以相同種子重抽。

執行驗證腳本以確認環境與 RNG 狀態：

```bash
.venv/bin/python scripts/check_reproducibility.py
Rscript scripts/record_r_env.R
```

---

## 4. 資料快照（Data Snapshots）

- 完整版本、下載／產生日期、SHA-256 雜湊與受限資料說明請見 [data/SNAPSHOTS.md](data/SNAPSHOTS.md) 與 [data/manifest.json](data/manifest.json)。
- 驗證與更新資料雜湊：

```bash
.venv/bin/python scripts/snapshot_manifest.py --verify
.venv/bin/python scripts/snapshot_manifest.py --update
```
