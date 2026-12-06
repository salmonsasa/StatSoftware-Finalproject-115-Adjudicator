# statsoftware-finalproject-115-adjudicator

假設檢定互動遊戲（Adjudicator）專案：由題目生成／驗證（Python + Skill）與統計檢定計算（R）組成。

## 專案結構

- [Compute.R](Compute.R)：R 假設檢定統計量、臨界值與 p 值計算核心。
- [.claude/skills/question-generator/](.claude/skills/question-generator/SKILL.md)：題目生成技能規範與 [Validate.py](.claude/skills/question-generator/Validate.py)。
- [REPRODUCIBILITY.md](REPRODUCIBILITY.md)：R（`renv` / `sessionInfo`）、Python（`.venv` / `requirements.txt`）、相對路徑與亂數規範。
- [data/SNAPSHOTS.md](data/SNAPSHOTS.md)：資料快照清單（版本、日期、SHA-256 雜湊）與受限資料／公開示例說明。
- [config/reproducibility.json](config/reproducibility.json)：種子、抽樣次數與 RNG 方法紀錄檔。
- [scripts/](scripts/)：環境快照更新與驗證腳本（皆須於專案根目錄執行）。

## 快速啟動與環境還原

所有指令請於**專案根目錄**執行（僅使用相對路徑）：

### 1. 還原 R 環境
```r
# 於專案根目錄開啟 R（.Rprofile 會自動載入 renv/activate.R）
renv::restore()
```
目前記錄 R 版本為 `4.5.0`，完整套件與 `sessionInfo()` 見 [docs/R_session_info.txt](docs/R_session_info.txt)。

### 2. 建立 Python 虛擬環境（不上傳 `.venv`）
```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

### 3. 驗證環境、RNG 與資料快照
```bash
.venv/bin/python scripts/check_reproducibility.py
.venv/bin/python scripts/snapshot_manifest.py --verify
Rscript scripts/record_r_env.R
```

## 持續維護清單（每次改動後）

1. **改動 R 套件**：執行 `renv::snapshot()` 更新 [renv.lock](renv.lock)，再執行 `Rscript scripts/record_r_env.R` 更新 [docs/R_session_info.txt](docs/R_session_info.txt)。
2. **改動 Python 套件**：執行 `.venv/bin/python -m pip freeze > requirements.txt` 保持版本明確（`==`）。
3. **新增或調整亂數模擬**：同步更新 [config/reproducibility.json](config/reproducibility.json) 中的種子、次數與演算法方法。
4. **新增或更新資料檔案**：執行 `.venv/bin/python scripts/snapshot_manifest.py --update`，並同步更新 [data/SNAPSHOTS.md](data/SNAPSHOTS.md) 的版本、日期與取得說明。
