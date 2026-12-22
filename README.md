# 統計裁決者 Adjudicator

在 8×8 古代遺跡迷宮中，從一段主張判斷假設、組裝算式、查臨界值，再用拒絕域說明結論。這是一款單一母體平均數假設檢定教育遊戲。

國立政治大學統計學系｜115 學年度第 1 學期「程式設計與統計軟體」｜授課教師：吳漢銘
第 06 組（G06）個人專題｜郭恩宇獨立負責需求、統計設計、開發整合、驗證與文件。[GitHub 原始碼](https://github.com/salmonsasa/StatSoftware-Finalproject-115-Adjudicator)

[快速開始](#快速開始) · [AI 換題](#在自己的電腦用-ai-skill-換題) · [問題與成果](#問題與成果) · [遊戲規則](#遊戲規則) · [統計方法](#統計方法) · [資料與架構](#資料與架構) · [重現與驗收](#重現與驗收) · [公開範圍](#公開範圍)

## 快速開始

下載專案 ZIP 並解壓縮，雙擊根目錄的 [index.html](index.html)，或只下載該檔後用瀏覽器開啟。GitHub 程式碼預覽不是遊戲。無須安裝程式、連線、帳號或 API。若從課程成果網站 G06/index.htm 進入，請按「開始遊戲」。

首頁「遊戲說明」有圖文目錄及完整示範；開始冒險可跳過三張教學卡。局內說明只列操作，不給答案和站序。圖片可放大平移、左右鍵翻頁、Esc 縮圖或關閉。想自行探索，請先試玩再閱讀下方流程。

![迷宮、案件與調查筆記](docs/screenshots/maze.jpg)

## 在自己的電腦用 AI Skill 換題

本專案尚未串接 AI API。遊戲裡的「換題開新局」只會從已打包的題庫抽題。想玩全新的題目，可以在本機用 AI 工具讀取出題規則，再用 Python 驗證、R 計算答案，最後將新題包進離線遊戲。使用 AI 工具時可能需要網路、帳號或費用，遊戲本身不需要。

### 1. 準備一份練習副本

下載並解壓完整的原始碼 ZIP，另存一份練習用資料夾。若從成果網站開始，請下載「原始碼及環境」，單獨的遊戲 HTML 缺少建置工具。用編輯器開啟副本，確認根目錄有 Compute.R、scripts、data 和隱藏的 .claude 資料夾。以下操作只在副本進行，會替換整批六題。

建議安裝 Python 3.13 和 R 4.5.0，讓終端機能找到 Rscript。第一次請在副本根目錄執行以下指令，若 R 提示是否安裝 renv 或還原套件，確認專案路徑後再同意。

```sh
Rscript -e "renv::restore()"
```

### 2. 將以下提示貼給能讀取專案的 AI 工具

```text
請讀取本專案 .claude/skills/question-generator/SKILL.md，依規格製作六題新的校園情境題。
題號用 NEW01 到 NEW06，Z 和 t 分別搭配左尾、右尾、雙尾，每種組合一題。請提供清楚的中文主張、合理單位與不同難度，只用合成資料。
只將六題組成的 UTF-8 JSON 陣列寫入練習副本的 data/questions.json。
每題保留規格指定的 14 欄，不得加入答案、統計量或解析。不要更動其他檔案。
從專案根目錄執行 python3 .claude/skills/question-generator/Validate.py。
若失敗，只修正題目後重驗。最後回報題號、驗證結果與尚需人工檢查之處，不要透露答案。
```

若 AI 只能聊天，請先附上 SKILL.md 的內容，改請它只回傳 JSON 陣列。把從左方括號到右方括號的內容存入副本的 data/questions.json，不要包含 Markdown 圍欄。人工確認題意、單位和檢定方向相符，例如「有無改變」應涵蓋兩個方向。程式無法替你判讀所有語意。

### 3. 驗證並重新建置

在副本根目錄逐行執行。Windows 可將 python3 換成 py -3。第一行沒有輸出且正常結束就能繼續。若顯示題號和錯誤原因，修正後重跑第一行。

```sh
python3 .claude/skills/question-generator/Validate.py
python3 scripts/build_game.py --run-r
```

第二行會再次驗題，呼叫 R 重算 data/computed_questions.json，並重建副本根目錄的 index.html。看到「Built index.html successfully」才算完成。換題後不能省略 --run-r，否則舊答案會和新題不符。若找不到 Rscript，請確認 R 安裝及 PATH，再重開終端機。若缺少 jsonlite，請先完成套件還原。

### 4. 確認玩到新題

用瀏覽器重新開啟練習副本的 index.html，按「進階設定」，在「切換題目」中選擇 NEW01 至 NEW06 任一題。若選單原本就停在想玩的題號，關閉設定即可。接著按「開始冒險」，完成或跳過三張教學卡，在「傳聞案件」核對題號和主張。若仍看到 Q01，請核對開啟的檔案位置及建置結果。成果網站的遊戲按鈕仍會開啟原本的六題。

要回到原題，直接開啟原始資料夾的 index.html。正式驗收會核對固定題庫的雜湊，請在原版執行完整重現測試，保留原有快照。

## 問題與成果

會代公式，是否也能從題意決定檢定方向和步驟？作者開發前的便利樣本共 7 份複選回覆：建立假設與記統計量公式各 3 人（42.9%），流程 2 人（28.6%），p 值查表、下結論、無困難各 1 人（14.3%）。共 11 次勾選，分母均為 7；僅用於需求分析，非學習成效證據。

工程目標是六題裁決全數一致、數值誤差不超過 0.0001，並讓測試地圖都存在不提前踩站的路線。六題通過；[逐段檢查實驗](tests/maze_compare.cjs)固定種子 0–299，另用深度優先搜尋逐段封住未輪到的站：

| 地圖接受條件 | 可依序通行 | 被迫提前踩站 | 比例 |
|---|---:|---:|---:|
| 只驗起點連通 | 227 | 73 | 75.7% |
| 加驗各段順序 | 300 | 0 | 100% |

提高 **24.3 個百分點**，只衡量這批地形的可達性，不計幽魂、答題或勝率。未來應以新題前後測及玩家解釋評量學習遷移，並擴充雙樣本情境。

## 遊戲規則

單一模式，100 HP。方向鍵或觸控移動，查看調查筆記。站點沒有編號、鎖頭或下一站提示。走錯順序或一般檢定答錯扣 20 HP。未完成可點玩家格或在非控制項焦點按 Enter 重開；完成顯示綠勾，再經過不開窗。

1. **假設建立機**：依主張選虛無假設與對立假設。
2. **抽樣資訊包**：取得樣本摘要並存入筆記。
3. **統計量計算器**：選 Z 或 t，保留括號，點選或拖入數值、根號及運算符號。可復原、清空，未填完不扣血。
4. **臨界值對照表**：二擇一。Z 表以格內左側累積機率反查行列；t 表以自由度和單尾累積機率讀取臨界值。自行換算雙尾欄位。
5. **裁決庭**：依序確認拒絕域與臨界線、帶正負號的觀察統計量、最終裁決。每次錯扣 10 HP，保留已確認進度。

五隻幽魂是隨機遭遇，不是必經站。碰撞觸發觀念題，答錯扣 10 HP，作答後看詳解。HP 歸零失敗；勝敗皆可看解說、重試或開新局。

![玩家自行組裝統計量](docs/screenshots/formula.jpg)

## 統計方法

假定觀察獨立，母體常態或具合理近似。已知母體標準差 σ 時用 Z；未知時用樣本標準差 s，常態母體下用 t。分母為標準誤。

$$
Z=\frac{\bar x-\mu_0}{\sigma/\sqrt n},\qquad t=\frac{\bar x-\mu_0}{s/\sqrt n},\qquad df=n-1
$$

以虛無假設 H₀：μ = μ₀ 為計算基準，F 為相應累積分布函數，T 為觀察統計量。顯著水準 α 對應信心水準 1−α，不一定等於查表欄位。

| 對立假設 H₁ | 正臨界值大小 c | 拒絕域（依 R 實作） | p 值 |
|---|---|---|---|
| μ < μ₀ | F⁻¹(1−α) | T < −c | F(T) |
| μ > μ₀ | F⁻¹(1−α) | T > c | 1−F(T) |
| μ ≠ μ₀ | F⁻¹(1−α/2) | T < −c 或 T > c | 2 min(F(T), 1−F(T)) |

橫軸是統計量，尾端面積才是機率。查表取近似臨界值，R 用未取位的數值判定，結算才解釋 p 值。不拒絕 H₀ 不代表已證明 H₀ 正確。

## 資料與架構

```mermaid
flowchart LR
  A[固定合成題] --> B[Python 驗證]
  B --> C[R 計算]
  C --> D[Python 建置]
  E[觀念題與圖文素材] --> D
  D --> F[離線 HTML]
  C --> G[Python 獨立驗算]
```

| 檔案 | 來源、版本及用途 |
|---|---|
| [正式題](data/questions.json)／[示例](data/example_questions.json) | v1.1.0，6／2 題合成摘要，不是真實抽樣。id 題號；who、measure、unit、dec、claim 為對象、測量項目、單位、小數位與主張；test、h1、alpha 指定分布、尾向 lt/gt/ne、顯著水準；mu0、n、xbar 為基準、樣本數、平均；sigma 或 s 未使用者為 null。 |
| [Compute.R](Compute.R) → [答案](data/computed_questions.json) | v2.1.0，以 id 對應原題；se、df、stat、crit、p、decision 為標準誤、自由度、統計量、臨界值、p 值及裁決。雙尾兩界見 crit_cutoffs。含共用表與密度曲線。 |
| [觀念題](data/stats_concept_questions.json) | v1.0.0，自編 50 題，含主題、選項、答案與詳解。 |
| [迷宮結果](data/maze.csv) | v1.0.0，種子與兩法首個受阻站次；0 代表未受阻。 |
| [前端](src/game_template.html)／[指南](src/guide.json)／[素材](src/assets/) | 由 [建置程式](scripts/build_game.py) 內嵌，勿手改生成檔。 |

## 重現與驗收

在專案根目錄執行。macOS 15.6.1；建議 Python 3.13.0，本次 3.13.5，僅標準函式庫。單純重建只需 Python 和現有答案；重算另用 R 4.5.0、renv 1.3.1、jsonlite 2.0.0。

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 scripts/build_game.py
# 完整重跑
Rscript -e 'renv::restore()'
python3 scripts/check_reproducibility.py
python3 .claude/skills/question-generator/Validate.py
python3 scripts/build_game.py --run-r
python3 tests/test_pipeline.py
```

最小示例：在進階設定選 Q03，μ₀=3.2、平均 3.68 小時、σ=2、n=64，雙尾 α=0.05。標準誤 0.25，Z=1.92，查 0.975 得 ±1.96，p≈0.054858，不拒絕 H₀。上述管線測試本機約 7 秒，不含安裝。選配 Node、Chrome 與 Playwright 步驟見[重現指南](REPRODUCIBILITY.md)。首次下載環境可能需網路；無須付費 API，離線可直接使用已建置遊戲。

## 公開範圍

[出題技能](.claude/skills/question-generator/SKILL.md)供玩家或開發者在練習副本明確啟用，遊戲不會自行呼叫 AI。背景與圖塊由 ImageGen 生成，指南取自本遊戲實拍。公開瀏覽不等於取得再散布授權；作者仍須確認素材、參考圖與作品權利。受限資料不入庫，見[快照與取得方式](data/SNAPSHOTS.md)。

[測試報告](docs/TEST_REPORT.md) · [AI 協作](docs/AI_DISCLOSURE.md) · [交件稽核](docs/FINAL_AUDIT.md) · [變更紀錄](CHANGELOG.md)
