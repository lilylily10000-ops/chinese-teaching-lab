# Chinese Teaching Lab｜華語教學智慧備課平台

## 十個工具與目前功能

### HTML／JavaScript（GitHub Pages 可直接執行）
1. 生詞簡報提示詞產生器：生詞、程度、已學詞彙／語法、情境、例句數與句長限制。
2. 語法點簡報提示詞產生器：語法功能、結構、例句、常見錯誤與簡報教學流程。
3. 生詞示意圖／影片提示詞產生器：依生詞、視覺風格、畫面比例與情境產生圖像提示詞。
4. 教材比對資料庫：查詢紀錄模板與 TBCL、國教院、TOCFL、CEFR 官方參考入口。
5. Information Gap 工作單產生器：產生 A／B 不同資訊、口語任務及教師檢核項目。

### Python／Streamlit（需個別部署）
6. 漢字拆解與形近字辨識：內建常見字形觀察提示、教師補充欄與選字練習。
7. 華語聽力教材產生器：貼上課文或情境，產生逐字稿區、理解題草稿與 TXT 下載。
8. 華語句型診斷與修正：以明確規則提示部分常見語序、量詞與關聯詞問題，並可下載教師回饋紀錄。

### 其他互動工具與生成式 AI
9. 拼音查詢與手寫練習：提供繁體字／拼音查找、瀏覽器朗讀及自由手寫練習。
10. AI 情境式華語口說陪伴：支援 A1–C1、六種生活情境、角色扮演、對話紀錄與學習報告。此工具可連接獨立生成式 AI 後端；尚未設定後端時會保留規則式示範對話。

## GitHub Pages 部署
1. 將專案上傳至 GitHub Repository。
2. 若使用 GitHub Free，Repository 需設為 Public 才能使用 GitHub Pages；Pages 網站內容會公開在網路上。
3. Settings → Pages → Build and deployment → Source 選擇 GitHub Actions。
4. 推送至 main 後，GitHub Actions 會自動組裝 `_site/` 並部署。

## Streamlit Cloud 部署（工具 06–08）
Tool 06–08 已分別部署至 Streamlit Community Cloud，且使用者已確認三個網址均可開啟。若日後需要重新部署，每個工具仍需分別建立一個 App：

| 工具 | 目前雲端入口 |
|---|---|
| Tool 06 漢字拆解 | https://chinese-teaching-lab-cu4u3bx4cqwxk2gpbzzu9p.streamlit.app/ |
| Tool 07 聽力教材 | https://chinese-teaching-lab-5it8sdked4k7yshyfmm3wc.streamlit.app/ |
| Tool 08 句型診斷 | https://chinese-teaching-lab-5ux8vxvc66gcp76bdp4g7v.streamlit.app/ |

重新部署步驟：
1. 將 Repository 推送至 GitHub。
2. 前往 https://share.streamlit.io/。
3. New app，選擇 Repository 與分支。
4. Main file path 分別填入：
   - tools/character-analyzer/app.py
   - tools/listening-generator/app.py
   - tools/sentence-diagnosis/app.py
5. 部署完成後，複製三個 Streamlit 網址，填入 `js/deployment-links.js` 的 `window.CTL_STREAMLIT_URLS`。

### Tool 04 教材資料帶入 Tool 06–08
1. 在 Tool 04 匯入或整理完教材資料後，按「匯出跨工具 JSON／備份」；也可按「匯出目前資料」下載 CSV。
2. 開啟 Tool 06、07 或 08，在「Tool 04 教材資料串接」區塊上傳該 JSON／CSV。
3. Tool 06 會列出含有輸入漢字的教材詞彙；Tool 07 可將選定詞彙／語法參照附入聽力教材；Tool 08 可將選定參照附入句型診斷紀錄。
4. Streamlit 匯入僅作本次 App 工作階段使用；不同 Streamlit App 不會共用上傳狀態。若重開或換另一個 App，請重新上傳。
5. 匯入器支援 Tool 04 JSON 備份與 UTF-8 CSV，檔案上限 40 MB；匯入內容仍需由教師檢查。

**網域差異：** Tool 01、02、10 與 Tool 04 位於同一個 GitHub Pages 網域，可透過瀏覽器資料共享；Tool 06–08 為不同的 Streamlit 子網域，不能直接讀取 Tool 04 的 localStorage，因此使用檔案匯出／上傳完成跨網域交接。

## 重要限制
- 前五項在瀏覽器本機產生內容，不需要 API Key；不會自動呼叫大型語言模型。
- Tool 04 已於第七階段載入國教院 TBCL 2026 主詞表、兩份附錄及獨立語法點表。資料分級應搭配詞義、語境與教學目標判讀，不可只憑詞表命中率決定教材程度。
- 工具 06 的字形拆解僅為教學提示，不是完整字源分析。
- 工具 07 產生的題目是草稿，教師需核對答案及干擾選項。
- 工具 08 使用規則式檢查，不是完整中文文法判分器。
- Tool 06–08 可匯入 Tool 04 的 JSON／CSV 教材資料包；匯入結果僅供教學參考，不會自動改寫官方資料庫，也不會自動判定學生程度。
- 不要把 AI API 金鑰寫進前端 HTML／JavaScript。
- Tool 10 的正式生成式 AI 後端位於 `workers/tool10-ai/`；使用 Cloudflare Rate Limiting binding（匿名瀏覽器識別碼＋較寬鬆的 IP 層級限制）、輸入驗證與上游逾時處理。Cloudflare 限流是區域近似值，不是嚴格全球費用上限。API 帳戶、Secret、費用與部署由家長／教師等成年管理者管理；部署後再填入 `js/ai-config.js`。部署步驟見 `docs/TOOL10_AI_BACKEND_SETUP.md`。

## 第二階段更新：Tool 01、02 教學提示詞產生器（V2）

### Tool 01｜生詞簡報提示詞產生器
新增課程程度、例句數量、已學詞彙／語法、課文原文、Spiral Review 滾動複習、語用要求、教學深度與簡報頁數等設定。產生的提示詞會要求 AI 逐詞分析詞性、核心詞義、語法位置、常見搭配、語用情境、易混淆用法，並安排理解、操練、溝通產出與品質檢核。

### Tool 02｜語法點簡報提示詞產生器
新增語法功能、句型結構、使用條件、語用情境、已學語言材料、教材原文、常見偏誤、例句數量及練習類型等設定。產生的提示詞以 Form–Meaning–Use（形式—意義—使用）為核心，要求呈現語序、句型成分、使用條件、正反例、偏誤修正，以及由理解到溝通產出的教學流程。

### 共通功能
- 產生完整、可複製的教學提示詞。
- 可複製到剪貼簿，或下載 UTF-8 TXT 檔。
- 若輸入課文原文，提示詞會明確要求保留原文，不得擅自改寫。
- 明確限制不得任意增加目標生詞／目標語法點，並要求輸出教師需確認事項。
- 本版本產生的是 AI 指令文字，不會直接呼叫外部 AI，也不會自動產生 PowerPoint 檔。


## 第三階段更新：Tool 05 Information Gap 工作單產生器（V2）

Tool 05 已由簡單的 A／B 欄位分配，升級為具備情境資料集、互補資訊、口語支架及教師答案表的雙人資訊差工作單產生器。

### 支援情境
- 租屋／找房子：租金、距離、交通、設備、寵物與入住日期。
- 週末活動／旅行：地點、時間、交通、費用、活動內容與注意事項。
- 課程／社團選擇：課程名稱、時間、地點、費用、內容與先備條件。
- 校園生活／服務資訊：服務地點、開放時間、費用、項目與使用規定。
- 自訂一般情境：使用通用方案資料，教師可再依輸入情境調整。

### 輸出內容
1. 教師設定與共同任務。
2. 學生 A 卷與學生 B 卷：每人只看到部分欄位，另一半必須向夥伴詢問。
3. 提問、確認、比較及說明理由的口語句型支架。
4. 共同決策紀錄表。
5. 完整教師答案表。
6. 教學流程、評量觀察項目及 Information Gap 品質檢核。

### 使用提醒
目前內建資料是可直接示範與修改的教學情境資料，並非即時資料庫。自訂情境時，教師應依班級需求檢查資訊是否合理、唯一且互補；尤其要確認兩位學生都必須提問與回答，才能完成共同任務。


## Tool 04 資料庫使用提醒
Tool 04 Phase 7 已內建國教院正式資料：TBCL 2026 主詞表 13,290 詞、附錄一 73 筆、附錄二 146 筆，以及獨立語法點表 496 筆。正式資料由專案中的 `data/official-dataset.json` 載入；Tool 04 與 Tool 01／02 均可讀取。教材覆蓋率僅代表目前資料集的命中情形，不代表教材程度適切度。請透過 GitHub Pages 或 localhost 開啟，不建議直接以 `file://` 開啟。
官方下載：https://coct.naer.edu.tw/page.jsp?ID=41


## 第五階段更新：整合平台與資料品質升級（Phase 5）

### 1. 平台導覽整合
- HTML 工具頁加入一致的工具導覽列，可在平台首頁、Tool 01–05、09 間切換。
- 首頁新增「整合備課工作區」，以教材分析 → 教學設計 → 課堂互動 → 學習回饋呈現工作流程。
- 統一工具頁頁尾識別與 Phase 5 視覺元件。

### 2. Tool 04 → Tool 01／02 資料串接
- Tool 04 內建官方資料由 `data/official-dataset.json` 提供；使用者另行匯入的資料存於 localStorage（鍵值 `ctl_material_dataset_v2`）。
- Tool 01／02 可搜尋並勾選資料，帶入目標生詞、目標語法、已學詞彙與教材參考資訊。
- 同一個網站來源（例如 GitHub Pages 網域）下的工具頁可共享資料；請使用 localhost 或正式網站網址開啟，不建議直接以 `file://` 開啟。
- 若瀏覽器清除網站資料，localStorage 內容可能消失；請定期使用 Tool 04 的 JSON 備份或 CSV 匯出。

### 3. 資料品質檢查
- CSV 匯入會檢查項目名稱、類型、TBCL 1–7 格式與同批重複資料。
- 自訂匯入資料會檢查項目名稱、類型、程度格式、來源及版本；語法點缺少例句時會提醒。系統不會自動補造資料，也不會將示範資料標成官方資料。
- 匯入時會略過與既有資料相同的「項目＋類型＋程度」組合，避免重複堆疊。
- 新增 JSON 備份匯出；保留 CSV 範本、CSV 匯入及 CSV 匯出。

### 4. 操作體驗
- Tool 01／02 提供共享教材資料搜尋、篩選、勾選與帶入。
- 匯入狀態、資料品質結果、重複資料與欄位錯誤會顯示在 Tool 04。
- 匯入資料保留來源與版本欄位；匯入後請抽查程度與來源資訊。

### 5. 目前整合範圍與限制
- Tool 01–05、09 為同一網站來源的 HTML／JavaScript 工具；Tool 04 與 Tool 01／02 的共享資料流程已完成。Tool 09 使用 TBCL 詞彙資料提供拼音／繁體字檢索、瀏覽器朗讀及自由手寫練習。
- Tool 06–08 仍是獨立 Streamlit App，需分別部署；Tool 09 為額外新增的第九個 HTML 工具。本次未建立跨網域 API 或資料庫，因此不會自動與瀏覽器 localStorage 同步。
- Phase 5 當時使用的示範資料已由 Phase 7 正式資料集取代。若內建 JSON 無法載入（例如直接以 `file://` 開啟或離線），頁面才會退回示範資料；請確認狀態訊息顯示「正式資料載入完成」。資料品質檢查不能替代教師核對詞義、語境及課程適切性。
- Python／Streamlit 工具的原始程式未在本階段改寫；本階段不依賴 Python 資料分析環境。


## 第六階段更新：八大工具功能測試（Phase 6）

### 1. HTML／JavaScript 工具（01–05）
- Tool 01–03、05：確認表單欄位、提示詞／工作單生成邏輯、複製與 TXT 下載事件；複製或下載空白結果時會顯示提醒。
- Tool 04：新增「複製已選取資料」；空白覆蓋率輸入會顯示提示；尚未分析時不允許下載空白分析結果；CSV 若含未成對雙引號會拒絕匯入並顯示錯誤。
- 匯出檔案的 Object URL 延後釋放，降低瀏覽器尚未開始下載就撤銷連結的風險。

### 2. Python／Streamlit 工具（06–08）
- Tool 06：單字觀察紀錄提供可複製程式碼區塊與 TXT 下載，空白漢字輸入會提醒。
- Tool 07：修正逐字稿與題目匯出的換行；新增混合題型輪替；重新產生教材時清除舊編輯狀態；逐字稿空白時會顯示錯誤；完整教材提供可複製區塊與 TXT 下載。
- Tool 08：診斷規則會依照勾選的檢查面向執行；修正診斷紀錄換行，並提供可複製區塊與 TXT 下載；空白句子會顯示錯誤。
- Tool 06 不再使用未被程式引用的 pandas 套件。

### 3. 自動化測試
在專案根目錄執行：

```bash
python -m unittest discover -s tests -p 'phase6_test.py' -v
```

測試涵蓋：八個工具入口、HTML 本機資源路徑、表單欄位、JavaScript 語法、提示詞生成、複製／下載事件、CSV 解析與資料品質檢查、聽力題型生成、句型診斷規則，以及三個 Streamlit 工具的輸入／輸出／錯誤流程。

### 4. 驗收邊界
- 本次自動化測試共 16 項通過。Streamlit 工具以測試替身執行應用程式邏輯，並非真正啟動 Streamlit 伺服器。
- 尚未完成真實瀏覽器的剪貼簿權限、實際檔案下載及不同裝置版面測試；環境目前沒有可用的 Playwright 瀏覽器執行檔。
- Tool 06–08 已部署至 Streamlit Community Cloud，使用者已確認三個公開入口均可開啟；本次整合未代替逐項功能驗收，仍建議測試各工具的輸入、產生與下載流程。
- Tool 04 在第七階段已改為載入正式 TBCL 詞表與語法點資料；尚未部署的雲端服務不應標示為已驗收。


## 第七階段更新：正式教材資料建置（Phase 7）

### 1. 已匯入的官方資料
- 詞彙資料來源：國教院《TBCL華語文詞表2026修訂版》，公告日期 2026-11-30，版本仍獨立標示為 2026 修訂版。
- 主詞表：13,290 筆；附錄一類詞綴參考表：73 筆；附錄二延伸詞語參考表：146 筆。官方公告的 13,290 筆指主詞表，不含附錄參考資料。
- 語法點資料來源：國教院《臺灣華語文能力基準語法點表》，原始檔名標示 112-01-04，共 496 筆。此資料集獨立保留原始日期，不會誤標為 2026 修訂版。
- 官方文件下載頁：https://coct.naer.edu.tw/page.jsp?ID=41 。下載頁將 2026 詞表及語法點表標示為 CC BY 姓名標示授權；再利用時仍須保留來源與授權資訊。

### 2. 實際匯入與資料品質
- 本次已讀取使用者上傳的兩份官方 XLSX 原始檔，將四張工作表轉成 `data/official-dataset.json`。
- 主詞表 13,290 筆，詞語欄位無空值、無重複詞；等級欄位全部有值。異形詞欄位有 13,128 筆留白，依原始檔保留，不自行補造。
- 附錄一 73 筆、附錄二 146 筆，保留各自的工作表分類、原始欄位及資料內容。
- 語法點表 496 筆，語法點、等別、級別及例句欄位均無空值。語法點名稱「V下」出現兩次，分別屬於 TBCL 3 與 TBCL 4*，例句不同，故保留為不同分級／用法紀錄，而非刪除其中一筆。
- 資料品質檢查：必要欄位錯誤 0；格式警告 0；資料筆數合計 14,005（包含 219 筆附錄及 496 筆語法點）。
- 每筆資料保留來源工作表名稱、Excel 原始列號、原始欄位值陣列及穩定 recordId；各工作表標題列保留於 manifest，便於還原欄位意義。

### 3. Tool 04 及共享資料升級
- Tool 04 啟動時會從 `data/official-dataset.json` 載入正式資料，並自動補上資料集來源、版本、公告／文件日期、授權及來源網址。
- 為避免 14,005 筆完整資料超出 localStorage 容量，內建官方資料以靜態 JSON 隨專案提供；localStorage 僅保存使用者另行匯入的自訂資料。
- Tool 01／02 的教材資料串接也會讀取同一份官方 JSON，再合併使用者自訂資料；搜尋結果最多顯示前 100 筆，需以關鍵字縮小結果，避免一次建立大量 DOM 節點。
- Tool 04 搜尋同樣限制畫面最多顯示前 100 筆，但統計數字仍是完整資料集筆數。
- 匯入器增加「類詞綴」欄位識別、說明欄、相關詞彙欄及附錄二類型欄位；保留拼音、注音、異形詞、等級星號與原始列。
- 「重設內建資料」會還原專案內建的官方資料；如要使用內建 JSON，需透過 GitHub Pages 或 localhost 開啟。直接使用 `file://` 可能受到瀏覽器 fetch 安全限制。

### 4. 資料檔案
- `data/official-dataset.json`：正式詞表、附錄及語法點資料，合計 14,005 筆。
- `data/tbcl-dataset-manifest.json`：版本、來源、工作表、欄位標題、各級筆數及資料品質統計。
- `data/record-schema.json`：資料欄位結構，包含 relatedTerms、datasetId、originalCells 等欄位。

### 5. 測試與驗收界線
- 已完成官方資料實際筆數、工作表名稱、分級分布、空值／重複檢查及來源列追溯盤點。
- 自動化測試會驗證 14,005 筆資料集計數、主詞表 13,290 筆、兩份附錄 219 筆、語法點 496 筆、V下的兩個分級紀錄、匯入器欄位辨識及 JavaScript 語法。
- `artifact_tool` 匯入 XLSX 在目前執行環境逾時；因此，本次對上傳 XLSX 的唯讀盤點使用 XLSX 內建 Open XML 結構，沒有修改原始活頁簿。專案產出的是 JSON 教材資料庫，不是改寫後的 XLSX。
- 尚未完成 GitHub Pages 實際部署、Chrome／Edge 瀏覽器實機驗收及跨裝置測試；這些屬於第八階段與後續驗收範圍。

### 6. 第七階段測試
在專案根目錄執行：

```bash
python -m unittest discover -s tests -p 'phase7_test.py' -v
```

測試涵蓋官方資料筆數與來源追溯、Tool 04 資料載入、Tool 01／02 正式資料橋接、匯入器對主詞表／附錄／語法點表欄位的辨識，以及 HTML／JavaScript 語法。


第七階段驗收命令及本次結果：

```bash
python -m unittest discover -s tests -p 'phase7_test.py' -v
python -m unittest discover -s tests -p 'phase6_test.py' -v
for id in 01 02 03 05; do TOOL_ID=$id node tests/generator-actions.test.js js/tool-app.js; done
```

本次 Phase 7 測試 7 項通過；Phase 6 回歸測試 16 項通過；Tool 01、02、03、05 的生成／複製／下載／空白輸出錯誤處理腳本各通過。以上是程式與測試替身測試，並不等同真實瀏覽器、雲端部署或教室使用驗收。


## 第八階段更新：平台正式部署準備（Phase 8）

### 部署架構
- GitHub Pages：Tool 01–05、09，使用 `.github/workflows/pages.yml` 自動部署。
- Streamlit Community Cloud：Tool 06–08，分別建立三個 App，入口程式位於 `tools/*/app.py`。
- 三個 Streamlit App 使用各自資料夾內的 `requirements.txt`；共用主題設定位於 `.streamlit/config.toml`。
- GitHub Pages 工作流程只複製靜態網站必要檔案至 `_site/`，不把 Python 原始碼、測試檔或報告放進 Pages 成品。

### 正式部署前仍需帳號操作
本版已完成部署設定檔與操作指南，但尚未連結使用者 GitHub／Streamlit 帳號、建立 Repository、授權 Community Cloud 或產生公開網址。因此，本版本是「部署準備版」，不是已公開上線版。

詳細步驟請查看 `deployment.html` 或 `DEPLOYMENT_GUIDE_PHASE8.md`。Streamlit App 部署完成後，把三個實際 HTTPS 網址填入 `js/deployment-links.js`，首頁 Tool 06–08 會自動連結雲端 App。

第八階段設定檢查：

```bash
python -m unittest discover -s tests -p 'phase8_deployment_test.py' -v
bash scripts/build-pages.sh
```


## 第九階段更新：十項工具整合

- 首頁 Tool 06–08 卡片已標示為線上工具，並連結到目前確認可開啟的 Streamlit App。
- HTML 工具頁新增 Tool 01–10 切換選單；Tool 09 的頁首也已納入相同導覽。
- Tool 06–08 加入一致的森林綠平台橫幅與跨工具入口。
- Tool 10 目前仍以規則式示範對話運作；生成式 AI 後端尚未設定，不應將示範模式視為已連接 AI。
- 這次整合更新的是入口、導覽與介面識別，不代表所有工具都已完成完整的跨工具資料自動傳送。各工具的輸出仍需依其現有匯出／匯入功能操作。
