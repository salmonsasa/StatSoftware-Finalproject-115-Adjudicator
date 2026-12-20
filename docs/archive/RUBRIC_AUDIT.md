> 封存：2026-12-13 初版（4b08e8c）。下列玩法、角色、待辦與測試僅供回溯，不是現行規範。請見[交件稽核](../FINAL_AUDIT.md)。
> 本文為舊版稽核紀錄。2026-12-19 改採臨界值法，現行規則見 [README](../../README.md)，畫面見[截圖目錄](../screenshots/)。歷史 test.json 缺檔，快照驗證未全數通過。

# 期末報告規範稽核報告（Rubric Audit）

本稽核報告依據《115-1 程式設計與統計軟體 分組期末報告指引 v1.1》（重點涵蓋 P.3、P.6、P.8、P.10、P.11、P.12、P.14–16、P.22）對目前倉庫內之程式碼、資料管線、離線遊戲作品、自動化測試與瀏覽器端對端試玩結果進行逐項檢核，並明確區分 **已實作並驗證（Implemented / Verified）**、**文件收尾待更新（Pending Docs Pass）** 與 **團隊人工交付待辦項目（Remaining Manual Team Deliverables）**。

---

## 1. 自動化驗證與實機試玩摘要

| 驗證項目 | 執行工具／腳本 | 實測結果 | 狀態 |
|---|---|---|---|
| 題庫欄位與防答案外洩驗證 | `.venv/bin/python .claude/skills/question-generator/Validate.py` | exit 0；`data/questions.json`（`Q01`–`Q06`）通過全部 14 個必填欄位與型別／範圍檢查，`errs == []` | **Verified** |
| 獨立數理交叉檢核 | `.venv/bin/python tests/test_pipeline.py` | Python 標準函式庫（`math.erf` 常態 CDF、複合 Simpson 數值積分 Student-$t$ CDF、二分法反函數）獨立重算 `Q01`–`Q06` 之 `se`、`df`、`stat`、`crit`、`p`、`decision`、查表矩陣／候選列與 161 點 `pdf_curve`，與 R 輸出誤差皆 `<= 4.90e-7`（遠小於 `1e-4` 門檻） | **Verified** |
| 邊界與異常案例測試 | `.venv/bin/python tests/test_pipeline.py` | 於隔離暫存目錄執行 `Validate.py`：正常案例通過、邊界 `n = 4` 通過；異常案例（`xbar == mu0`、夾帶答案欄位 `p`、缺必填欄位 `alpha`、無效 `test`/`h1`/`alpha`/非正標準差）均準確觸發錯誤訊息；0.661s 全部通過 | **Verified** |
| 離線單檔網頁完整性 | `.venv/bin/python tests/test_pipeline.py` | `index.html`（154,852 bytes）HTML 解析正常，完整內嵌 6 題假設檢定題庫與 50 題觀念題，`http://` / `https://` 外部 `<script>`／`<link>`／URL 數量為 0 | **Verified** |
| 實機瀏覽器端對端試玩 | Google Chrome 158 Headless（CDP 連線 `file://.../index.html`） | 0 個 JS console/page error；8×8 迷宮（64 格）與 BFS 可達渲染；鍵盤方向鍵／點擊移動；跳關扣 20 HP；第 1–5 站含選錯扣 20 HP 復原、公式籌碼填槽、`z` 表（`Q01`）與 `t` 表（`Q02`）查表、PDF 滑動／SVG 拖曳與最終裁決皆通關至 Victory；碰撞幽魂觸發觀念題、答錯扣 10 HP 且幽魂消失；HP 歸零觸發 Game Over 並驗證重試開新局復原至 100 HP | **Verified** |

---

## 2. 指引逐頁逐項稽核清單

### A. 專題範圍與最低工具證據（指引 P.3、P.6）

| 規範項目 | 稽核內容與對應檔案 | 狀態 |
|---|---|---|
| 遊戲與教育核心（P.3 / P.6） | 聚焦單母體假設檢定（$z$ / $t$ 檢定）與統計迷思診斷，具明確機率密度機制、BFS 可達演算法、數值驗證與 50 題觀念題；使用原創合成情境，無挪用外部受版權角色或音樂 | **Implemented / Verified** |
| R 與 Python 雙語言任務（P.3） | R（[Compute.R](../../Compute.R)）負責確定性檢定計算、查表資料與 161 點 PDF 曲線；Python（[Validate.py](../../.claude/skills/question-generator/Validate.py)、[scripts/build_game.py](../../scripts/build_game.py)、[tests/test_pipeline.py](../../tests/test_pipeline.py)）負責欄位防呆、單檔打包與獨立數理交叉驗證 | **Implemented / Verified** |
| AI agent workflow（P.3） | 已透過協調者與專責分工（題庫/R、前端、測試稽核、文件）完成規劃、實作、交叉審查與修正 | **Implemented / Verified**（團隊需於書面報告／網站補齊人工決策點摘要） |
| AI skill 與兩次使用案例（P.3 / P.8） | [.claude/skills/question-generator/SKILL.md](../../.claude/skills/question-generator/SKILL.md) 含用途、時機、輸入輸出、禁止事項、失敗處理，並已填寫 2 筆實測紀錄（正常 `data/questions.json` 與暫存異常樣本） | **Implemented / Verified** |
| Vibe Coding 與演化紀錄（P.3） | 具備初始原型（`test.json`、`Compute.R` 初版）至完整 6 題＋遊戲化介面之 Git 版本演進與人工驗證紀錄 | **Implemented / Verified**（團隊可補充文字化迭代摘要） |
| GitHub repo 與成員貢獻（P.3 / P.9） | 已有持續 commit、`.gitignore` 排除 `.venv/` 與本機套件快取 | **Remaining Manual Team Deliverables**（成員個人帳號 commit、issue／分工確認與交件前提交所有修改） |

### B. AI 協作流程、揭露與技能測試（指引 P.8、P.22 附錄 B）

| 規範項目 | 稽核內容與對應檔案 | 狀態 |
|---|---|---|
| 可重用 skill 規範與正常／異常測試（P.8） | [.claude/skills/question-generator/SKILL.md](../../.claude/skills/question-generator/SKILL.md) 明確禁止產出答案欄位，並有正常／邊界（`n=4`）／異常（`xbar==mu0`、夾帶 `p`、缺欄位）實測紀錄 | **Implemented / Verified** |
| AI 使用揭露與 Prompt 品質評量（P.8 / P.22） | 工具與任務脈絡可追蹤，核心數理與遊戲流程皆經獨立程式與實機瀏覽器驗證 | **Remaining Manual Team Deliverables**（依附錄 B 格式整理完整 Prompt 評量表 0–10 分、AI 建議採納／修改／拒絕理由與除錯紀錄至報告與公開網站） |
| AI 輸出驗證與 GitHub 檢核表（P.22） | 「計算有獨立答案」、「測試含邊界與失敗」、「無資料洩漏」、「README 可操作」已於技術面落實 | **Implemented / Verified**（交件前仍須人工逐格勾選「交件版本已標記」、「非主要作者重跑通過」等項目） |

### C. 可重現分析、GitHub 管理與測試驗收（指引 P.10、P.11）

| 規範項目 | 稽核內容與對應檔案 | 狀態 |
|---|---|---|
| README 必備內容（P.10） | [README.md](../../README.md) 已涵蓋問題、範圍、成員分工表範本、示範入口、[index.html](../../index.html) 離線說明、OS／R／Python 版本、安裝與執行順序、最小示例、容差、重跑方式與已知問題 | **Pending Docs Pass**（`@docs-worker` 將依實測更新執行秒數與最終資訊；成員姓名／組別待團隊填入） |
| R 環境固定（P.10） | [renv.lock](../../renv.lock)、[.Rprofile](../../.Rprofile)、[renv/activate.R](../../renv/activate.R)、[renv/settings.json](../../renv/settings.json)、[docs/R_session_info.txt](../../docs/R_session_info.txt) 皆已存在 | **Pending Docs Pass**（待 `@docs-worker` 重跑 `Rscript scripts/record_r_env.R` 與 `renv::status()` 確認最新狀態） |
| Python 環境固定（P.10） | [requirements.txt](../../requirements.txt) 已建立（明訂純標準函式庫無第三方套件），[.gitignore](../../.gitignore) 已排除 `.venv/` | **Implemented / Verified** |
| 相對路徑與亂數紀錄（P.10） | [Compute.R](../../Compute.R)、[scripts/build_game.py](../../scripts/build_game.py)、[tests/test_pipeline.py](../../tests/test_pipeline.py) 均僅使用專案相對路徑；[config/reproducibility.json](../../config/reproducibility.json) 與 [REPRODUCIBILITY.md](../../REPRODUCIBILITY.md) 記錄跨語言種子差異 | **Pending Docs Pass**（`@docs-worker` 將補齊迷宮 `mulberry32` 種子與新管線腳本紀錄） |
| 資料快照與 SHA-256（P.10） | [data/manifest.json](../../data/manifest.json) 與 [data/SNAPSHOTS.md](../../data/SNAPSHOTS.md) 已追蹤 `test.json`、`data/example_questions.json`；目前 `snapshot_manifest.py --verify` 顯示 `data/questions.json` 尚待 `--update` 鎖定雜湊，且需納入 `data/computed_questions.json` 與 `data/stats_concept_questions.json` | **Pending Docs Pass**（`@docs-worker` 執行 `snapshot_manifest.py --update` 與 `--verify` 后即完成） |
| 獨立計算、邊界／失敗測試與驗證表格（P.11） | [tests/test_pipeline.py](../../tests/test_pipeline.py) 涵蓋已知答案／獨立計算法、正常、邊界 `n=4` 與多項失敗情境，另有實機瀏覽器試玩驗證 | **Implemented / Verified**（團隊需將試用者操作觀察紀錄補入報告測試表） |
| 交件標籤與非主要作者獨立重跑（P.10） | 尚未建立 `final-v1.0` tag / release，亦未有非主要作者於全新目錄獨立重跑紀錄 | **Remaining Manual Team Deliverables** |

### D. 成果網站、報告、簡報、影片、倫理與提交結構（指引 P.12、P.14–16）

| 規範項目 | 稽核內容 | 狀態 |
|---|---|---|
| 互動遊戲作品檔案 `index.html`（P.12） | [index.html](../../index.html) 已建置完成，UTF-8、100% 離線可用、電腦與行動端版面自適應、具圖案與文字替代／無障礙標籤 | **Implemented / Verified** |
| 課程規定之成果網站首頁 `GXX/index.htm`（P.12 / P.16） | 指引規定組別成果包入口須為 `組別/index.htm`（含專題摘要 150–250 字、成員分工、作品展示連結至遊戲 `index.html`、報告與媒體連結、GitHub repo、合作歷程、AI 協作、公開與引用） | **Remaining Manual Team Deliverables**（目前倉庫根目錄之 `index.html` 為遊戲本體；交件前須依教師網頁樣版製作組別總入口 `index.htm` 並串接相對路徑） |
| 書面報告 `GXX_Report.docx` / `.pdf`（P.13 / P.16） | 建議正文 8–12 頁（摘要、動機、資料蒐集、方法假設、系統流程、結果、測試與 AI 驗證、限制反思、分工、參考資料與附錄） | **Remaining Manual Team Deliverables** |
| 專題簡報 `GXX_Slides.pptx` / `.pdf`（P.13 / P.16） | 建議 10–14 張 16:9 主投影片，字體 >= 24pt、高對比非僅靠紅綠區分、完成無障礙檢查 | **Remaining Manual Team Deliverables** |
| 5–7 分鐘專題影片 MP4 + 字幕／文字稿（P.14 / P.16） | 1920×1080（最低 1280×720）MP4 上傳教師指定雲端硬碟、校對過中文字幕與 SRT／文字稿、每位成員可辨識貢獻、無個資／通知彈窗、片尾列 AI 與素材授權 | **Remaining Manual Team Deliverables** |
| 學術倫理、個資與附錄 D 公開同意書（P.15 / P.24） | 倉庫內之題庫與觀念題均為合成與自編資料，無真實個資（PII）；`.env`／憑證／私密反思均未混入 repo | **Partially Verified / Remaining Manual Team Deliverables**（技術無個資已確認；每位成員仍須填寫簽署附錄 D 同意書並交至教師私密收件區） |
| 提交結構、ZIP 與跨帳號權限確認（P.12 / P.16） | 完整成果目錄（`GXX/index.htm`、`assets/`、`report/`、`slides/`、`media/`、`docs/`、`repro/`、`GXX_manifest.csv`）、`115-1_StatSoft_GXX_Final_v1.zip`、個人反思（800–1200 字）、保密組內互評、雲端影片跨帳號觀看權限測試 | **Remaining Manual Team Deliverables** |

---

## 3. 建議交件前執行順序（給團隊與文件收尾）

1. `@docs-worker` 完成 `data/manifest.json`（`--update` + `--verify`）、[data/SNAPSHOTS.md](../../data/SNAPSHOTS.md)、[config/reproducibility.json](../../config/reproducibility.json)、[REPRODUCIBILITY.md](../../REPRODUCIBILITY.md)、[docs/R_session_info.txt](../../docs/R_session_info.txt) 與 [README.md](../../README.md) 實測秒數更新。
2. 全組補齊組別代碼、成員分工姓名、會議決策紀錄、Prompt 評量與除錯表（附錄 B）、書面報告、簡報與 5–7 分鐘影片及字幕。
3. 依教師網頁樣版建立 `組別/index.htm`，以相對路徑整合遊戲 [index.html](../../index.html)、報告、簡報、影片與 GitHub repo 連結。
4. 由非主要作者於全新資料夾 clone repo，依 [README.md](../../README.md) 重跑完整管線與 `tests/test_pipeline.py` 並留存驗收紀錄；建立 `final-v1.0` tag／release 與 `115-1_StatSoft_GXX_Final_v1.zip`。
5. 每位成員將個人反思（800–1200 字）、組內貢獻回饋與簽署後之附錄 D 同意書繳交至教師私密收件區（切勿 commit 至公開 GitHub repo）。
