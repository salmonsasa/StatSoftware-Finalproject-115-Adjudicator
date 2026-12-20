---
name: question-generator

description: 隨機產生假設檢定遊戲的題目輸入（情境、[μ₀, n, x̄, σ, α] for z-test、[μ₀, n, x̄, s, α] for t-test），輸出 data/questions.json。只產生題目條件，不計算統計量、p 值或決策。僅在開發者明確要求準備題庫時使用。
---

# 假設檢定題目生成（question-generator）

## 用途

草擬固定題庫的合成條件與場景。答案一律交給 R 計算，這個技能不得自行算答案，避免 AI 算錯後被當成標準答案。

## 使用時機

- 開發或改版時，由作者指定主題並要求準備候選題。遊玩時只讀取已嵌入的固定題庫。

## 不適用時機

- 要產生答案、解說或批改結果（由 R 與 Python 負責）。

## 輸入欄位

| 欄位 | 說明 | 預設 |
|---|---|---|
| `seed` | 記錄用的種子或批次編號 | 日期，例如 20261218 |
| `themes` | 情境主題清單（校園、生活） | 咖啡店、圖書館、宿舍、捷運、自習室、便當店 |

## 執行步驟

1. 每次產生一組 6 題的 JSON 陣列，挑選校園／日常生活合成情境（不得含真實人物或可識別個人資料），合理設定 `mu0`、`n`、`xbar`、`sigma` 或 `s`，讓數字貼近真實資料（例如餐點排隊時間 10–15 分鐘），並涵蓋 `z` 與 `t` 檢定及三種對立假設方向（`lt`、`gt`、`ne`）。
2. 讓題目有難易變化：涵蓋明顯拒絕 $H_0$、明顯不拒絕 $H_0$、以及接近 $\alpha$ 邊界的三個難度層級；單尾檢定時 `xbar - mu0` 的方向須與 `h1` 一致，且 `|stat| <= 3.3`、`xbar != mu0`。**不要在輸出中寫統計量或結論。**
3. 依下列 JSON 陣列格式寫入 `data/questions.json`（必須加上非空且清楚的 `claim` 中文敘述讓玩家判斷左尾／右尾／雙尾）。
4. 執行驗證：`python3 .claude/skills/question-generator/Validate.py`（相對路徑，從專案根目錄執行）。失敗就依錯誤訊息修正後重驗，不得略過。

## 輸出格式

`data/questions.json` 為非空 JSON 陣列，每題僅可包含 `Validate.py` 規定的全部 14 個必填欄位（`id`, `who`, `measure`, `unit`, `dec`, `test`, `h1`, `alpha`, `mu0`, `n`, `xbar`, `sigma`, `s`, `claim`）

```json
[
  {
    "id": "Q01",
    "who": "學餐便當店",
    "measure": "午間取餐排隊時間",
    "unit": "分鐘",
    "dec": 2,
    "test": "z",
    "h1": "lt",
    "alpha": 0.05,
    "mu0": 12.0,
    "n": 49,
    "xbar": 10.94,
    "sigma": 2.8,
    "s": null,
    "claim": "學餐便當店宣稱重新規劃動線後，午間取餐平均排隊時間已短於過去的 12.0 分鐘。"
  }
]
```

欄位限制：`test` ∈ `{z, t}`；`h1` ∈ `{gt, lt, ne}`；`alpha` ∈ `{0.1, 0.05, 0.01}`；`n` 為 4–200 的整數；`z` 檢定須提供正的 `sigma`（`s` 為 `null`），`t` 檢定須提供正的 `s`（`sigma` 為 `null`）；`xbar != mu0`。

## 禁止事項

- 不得輸出 `stat`、`crit`、`p`、`decision`、`df` 等答案欄位（驗證會拒絕）。
- 不得在對話中告訴使用者「這題會拒絕／不拒絕」。
- 不得省略驗證步驟，也不得為通過驗證而改動驗證腳本。
- 不得使用真實人物或可識別個人的資料。

## 驗證方式（測試案例）

現行驗證由 `validate()` 回傳錯誤清單；命令列成功退出 0，有錯逐項輸出至 stderr 並退出 1。以下為歷史紀錄。

| 編號 | 輸入 | 預期 | 實際 | 判定 |
|---|---|---|---|---|
| S01 正常 | `data/questions.json`（6 題完整情境） | 驗證通過（exit 0，`errs == []`） | `.venv/bin/python .claude/skills/question-generator/Validate.py` exit 0，`errs = []` | 通過 |
| S02 異常 | 暫存異常樣本（含答案欄位 `p`、`xbar == mu0`、缺必填欄位） | 偵測 3 項錯誤並拒絕 | `errs` 回報 `不能包含答案欄位 ['p']`、`xbar 不可等於 mu0`、`缺少欄位 [...]`（暫存檔已清除） | 通過 |

## 失敗處理

- 驗證失敗：依錯誤訊息逐項修正；同一份連續失敗 3 次，停止並回報給作者，不自行放寬規則。

## 放置與啟用

- 本資料夾放在 `.claude/skills/question-generator/`（驗證腳本為 `.claude/skills/question-generator/Validate.py`）。
- 明確請開發工具讀取本文件，提供 themes 與批次識別 seed（不保證生成可重現）。先在副本驗證，再由郭恩宇審閱語意與單位；核准後執行 `python3 scripts/build_game.py --run-r` 和 `python3 tests/test_pipeline.py`。不依賴自動載入。
- AI 輸出不保證可重現，產生後的 `data/questions.json` 必須提交到 GitHub 作為固定快照。

## 使用紀錄（至少兩次，含一個異常案例）

| 日期 | 輸入 | 結果 | 人工判斷與後續 | 對應 commit |
|---|---|---|---|---|
| 2026-12-09 | `data/questions.json`（6 題校園合成題庫 `Q01`–`Q06`） | exit 0，`Validate.py` 的 `errs = []` | 檢查 6 題皆符合必填欄位、無答案外洩、涵蓋 z/t 與 lt/gt/ne 及三難度，交由 `Compute.R` 計算 | 紀錄收錄於 4b08e8c，非操作日期 |
| 2026-12-09 | 暫存異常樣本 `BAD-01`（含 `p` 與 `xbar == mu0`）與 `BAD-02`（缺 12 個必填欄位） | `Validate.py` 檢查出 3 筆錯誤訊息（`['p']`、`xbar 不可等於 mu0`、缺欄位）；另注意 `Validate.py` 本身僅收集 `errs` 未 `sys.exit(1)` | 確認錯誤分類準確；測試完畢已清理暫存檔，並於下游 `tests/test_pipeline.py` 納入邊界與失敗測試 | 紀錄收錄於 4b08e8c，非操作日期 |
