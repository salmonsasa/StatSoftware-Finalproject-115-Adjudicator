# 資料快照與受限資料說明（Data Snapshots）

本文件與 [manifest.json](manifest.json) 共同記錄本專案所有資料檔案的**版本、下載/產生日、存取權限與 SHA-256 雜湊**，確保資料異動可追蹤、可驗證。

## 1. 目前資料快照清單

| 相對路徑 | 版本 | 下載／產生日 | 存取級別 | 位元組 | SHA-256 雜湊 | 說明 |
|---|---|---|---|---:|---|---|
| `test.json` | `v1.0.0` | `2026-12-06` | 公開（合成） | `220` | `40dcd7bb2630ff24de7e6b9de21555fbc6f4306218de9f5f326e2a2f59ad6403` | 專案內建單題情境測試檔（`seed=20261128`） |
| `data/example_questions.json` | `v1.0.0` | `2026-12-06` | 公開（合成） | `687` | `b995c63be673f277bd0eb5e8a219fe041fad83bd321065ae521579f416ae08cd` | 公開示例題庫，通過 `Validate.py` 欄位規則且不含答案與個資 |
| `data/questions.json` | `pending` | `N/A` | 公開（合成） | `0` | `（尚未產生）` | 由 `question-generator` 產出後再執行 `--update` 鎖定雜湊 |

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
