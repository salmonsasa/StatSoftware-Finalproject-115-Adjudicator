# 資料快照與受限資料說明（Data Snapshots）

本文件與 [manifest.json](manifest.json) 共同記錄本專案所有資料檔案的**版本、下載/產生日、存取權限與 SHA-256 雜湊**，確保資料異動可追蹤、可驗證。

## 1. 目前資料快照清單

| 相對路徑 | 版本 | 下載／產生日 | 存取級別 | 位元組 | SHA-256 雜湊 | 說明 |
|---|---|---|---|---:|---|---|
| `test.json` | `v1.0.0` | `2026-12-06` | 公開（合成） | `220` | `40dcd7bb2630ff24de7e6b9de21555fbc6f4306218de9f5f326e2a2f59ad6403` | 專案內建單題情境測試檔（`seed=20261128`） |
| `data/example_questions.json` | `v1.0.0` | `2026-12-06` | 公開（合成） | `687` | `b995c63be673f277bd0eb5e8a219fe041fad83bd321065ae521579f416ae08cd` | 公開示例題庫，通過 `Validate.py` 欄位規則且不含答案與個資 |
| `data/questions.json` | `v1.0.0` | `2026-12-13` | 公開（合成） | `2670` | `0e528bffe3935cd488e88f3b4c4fa0285af49509aad3c8a73eba7b41dcf48002` | `question-generator` 產出之固定合成題庫快照（`Q01`–`Q06`，涵蓋 `z`/`t` 與 `lt`/`gt`/`ne`） |
| `data/computed_questions.json` | `v1.0.0` | `2026-12-13` | 公開（衍生計算） | `85429` | `a9163a5970c2d7c6b92373060e09802eacd2cd4db45e3d07f324d2b9794d1093` | [Compute.R](../Compute.R) 依 `data/questions.json` 確定性計算產出之解答、查表矩陣與 161 點 PDF 曲線 |
| `stats_concept_questions.json` | `v1.0.0` | `2026-12-13` | 公開（自編教學題） | `30151` | `912f6446b88e4db831b20af593ec5b5dc5e61140e8e3065c1c2d68c09b12c3c0` | 團隊自編統計學觀念題 50 題（含 `topic`、`options`、`answer`、`explanation`） |

> 完整機器可讀中繼資料位於 [manifest.json](manifest.json)。

## 2. 受限資料政策、公開示例與取得說明

1. **受限資料不得直接上傳至 GitHub**
   - 本專案嚴禁包含真實個人資料（PII）或未經授權之受限原始資料。
   - 若後續研究或題庫設計需引用外部受限資料集（例如課程內部問卷原始檔、授權調查資料或外部 API 下載之原始表單），受限原始檔必須存放於受 `.gitignore` 排除的本機目錄（或受權限控管之雲端儲存），不得直接 commit。
2. **公開示例（Public Example）**
   - 所有受限或外部資料結構，皆須於倉庫中提供一份去識別化或合成的公開示例檔案。
   - 目前對應的公開示例為 [example_questions.json](example_questions.json)，包含 1 題 `t` 檢定與 1 題 `z` 檢定合成情境，欄位完全相容 `.claude/skills/question-generator/Validate.py`，可供開發與測試腳本直接執行。
3. **受限資料取得說明（若後續新增時依此格式填寫）**
   - **資料名稱與版本**：（例如：機構名稱 / 資料集名稱 / 版本號）
   - **取得管道與申請條件**：（例如：向課程助教／資料提供方申請存取權限、或自指定官方 portal 登入下載）
   - **下載後驗證方式**：取得檔案後放置於指定相對路徑，執行下述指令核對 [manifest.json](manifest.json) 內的 SHA-256 雜湊值確認檔案完整一致。

## 3. 後續改動更新流程

每當新增、下載或重新產生任何資料快照時，請於專案根目錄執行：

```bash
# 1. 更新 SHA-256 雜湊與檔案大小
.venv/bin/python scripts/snapshot_manifest.py --update

# 2. 驗證所有必要資料快照是否與 manifest.json 一致
.venv/bin/python scripts/snapshot_manifest.py --verify
```

並同步更新本文件表格中的「版本」、「下載／產生日」與「取得說明」。
