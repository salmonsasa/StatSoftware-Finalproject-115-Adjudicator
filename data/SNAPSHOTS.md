# 資料快照與受限資料說明（Data Snapshots）

本文件與 [manifest.json](manifest.json) 共同記錄本專案所有資料檔案的**版本、下載/產生日、存取權限與 SHA-256 雜湊**，確保資料異動可追蹤、可驗證。

## 1. 目前資料快照清單

| 相對路徑 | 版本 | 下載／產生日 | 存取級別 | 位元組 | SHA-256 雜湊 | 說明 |
|---|---|---|---|---:|---|---|
| `test.json` | `v1.0.0` | `2026-12-06` | 公開（合成） | `220` | `40dcd7bb2630ff24de7e6b9de21555fbc6f4306218de9f5f326e2a2f59ad6403` | 專案內建單題情境測試檔（`seed=20261128`） |
| `data/example_questions.json` | `v1.1.0` | `2026-12-20` | 公開（合成） | `809` | `77b39c0a4d982b273bf3ed5565e7666f5e1a3d24046c66013ceea7fe3bec89c5` | 公開示例題庫，通過 `Validate.py` 欄位規則且不含答案與個資 |
| `data/questions.json` | `v1.1.0` | `2026-12-20` | 公開（合成） | `2459` | `b951e589af5fc5ba6c02df11b391ee21f8d2d91394e3ef1b215798ead735994a` | `question-generator` 產出之固定合成題庫快照（`Q01`–`Q06`，涵蓋 `z`/`t` 與 `lt`/`gt`/`ne`） |
| `data/computed_questions.json` | `v2.1.0` | `2026-12-20` | 公開（衍生計算） | `111869` | `6eab00f5ded6cc524e18e61966d07d35f5615306157313dd12cf7c1947a352d3` | Compute.R 產出六題臨界值法解答、161 點密度曲線、共用 Z 左累積表與 t 單尾分位數表 |
| [data/maze.csv](maze.csv) | v1.0.0 | 2026-12-20 | 公開（實驗） | 2352 | `d9f3ffdf8a14b578a4935d5f99ef99188e1f6b05c7f06d2075ae2e57b20c8369` | G06，種子 0–299，地形依序可達性 |
| `data/stats_concept_questions.json` | `v1.0.0` | `2026-12-13` | 公開（AI 生成、人工驗證） | `30151` | `912f6446b88e4db831b20af593ec5b5dc5e61140e8e3065c1c2d68c09b12c3c0` | 50 題統計觀念題由 Claude Sonnet 5.5 生成，郭恩宇確認與驗證（含 `topic`、`options`、`answer`、`explanation`） |

> 完整機器可讀中繼資料位於 [manifest.json](manifest.json)。

## 2. 受限資料政策、公開示例與取得說明

1. **受限資料不得直接上傳至 GitHub**
   - 本專案嚴禁包含真實個人資料（PII）或未經授權之受限原始資料。
   - 若後續研究或題庫設計需引用外部受限資料集（例如課程內部問卷原始檔、授權調查資料或外部 API 下載之原始表單），受限原始檔必須存放於受 `.gitignore` 排除的本機目錄（或受權限控管之雲端儲存），不得直接 commit。
2. **公開示例（Public Example）**
   - 所有受限或外部資料結構，皆須於倉庫中提供一份去識別化或合成的公開示例檔案。
   - 目前對應的公開示例為 [example_questions.json](example_questions.json)，包含 1 題 `t` 檢定與 1 題 `z` 檢定合成情境，欄位完全相容 `.claude/skills/question-generator/Validate.py`，可供開發與測試腳本直接執行。

## 3. 後續改動更新流程

本版以 `python3 tests/test_pipeline.py` 核對 data/ 的四份快照。只更新確實變更的項目及本表，純搬移保留版本、日期、大小與雜湊。

2026-12-20：公開示例補齊主張，與正式題庫統一為 14 欄（兩者 v1.1.0）。衍生檔隨來源重建為 v2.1.0；統計量、分位數表、密度曲線及裁決不變。觀念題庫僅搬移。

補充實驗於 2026-12-20 產生並驗證，獨立於四份 JSON。從根目錄執行 `node tests/maze_compare.cjs`，將標準輸出另存並與 [maze.csv](maze.csv) 逐位元組比對。每列依序為種子、基準法與現行法首次受阻站次，0 表示通行。此檔是重現實驗的必要資料，不是遊戲相依項目。

重跑不需個別問卷。若需非公開資料，先向作者及提供者確認用途與授權，未獲准前僅使用公開彙總或合成示例。
