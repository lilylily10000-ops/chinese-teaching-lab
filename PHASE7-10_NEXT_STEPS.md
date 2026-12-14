# 第七至第十階段｜後續執行與驗收規劃

## 第七階段｜正式教材資料建置

**狀態：已完成**

- 已讀取使用者上傳的國教院 TBCL 2026 詞表及語法點表 XLSX。
- 已匯入主詞表 13,290 筆、附錄一 73 筆、附錄二 146 筆、語法點 496 筆，共 14,005 筆。
- 已建立 `data/official-dataset.json`、`data/tbcl-dataset-manifest.json` 及 `data/record-schema.json`。
- 已完成來源列追溯、分級分布、空值／重複檢查，並串接 Tool 04、Tool 01、Tool 02。
- Phase 7 測試 7 項及 Phase 6 回歸測試 16 項通過；Tool 01／02／03／05 的生成／複製／下載測試通過。
- 詳細資料及限制請見 `PHASE7_IMPORT_REPORT.md`。

## 第八階段｜平台正式部署

### HTML 工具（01–05）
1. 將專案推送至 GitHub Repository。
2. 在 Repository Settings → Pages 啟用 GitHub Pages，來源選 `main` 分支與專案根目錄。
3. 上線後確認 `data/official-dataset.json` 可由網站讀取；檢查 Tool 04 狀態顯示正式資料載入完成。
4. 測試首頁及 Tool 01–05 相對路徑、localStorage 自訂資料共享、CSV／JSON 匯入匯出與手機版版面。

### Python 工具（06–08）
分別建立三個 Streamlit Cloud App，Main file path：
- `tools/character-analyzer/app.py`
- `tools/listening-generator/app.py`
- `tools/sentence-diagnosis/app.py`

部署完成後，將三個實際 App URL 回填首頁工具卡片。尚未取得 GitHub／Streamlit 帳號授權或正式 URL 前，不得填入虛構網址。

### 第八階段驗收證據
- GitHub Repository 與 Pages 正式網址。
- 三個 Streamlit App 正式網址與啟動截圖。
- 八個工具的實際開啟、輸入、生成、複製、下載及錯誤處理截圖。
- 官方 JSON 能從部署網站載入的檢查紀錄。

## 第九階段｜實際教學情境測試

建議使用「週末活動選擇」設計一份完整華語課程案例。需記錄：
1. 學生程度、課程目標、先備詞彙／語法及課程時間。
2. Tool 04 官方資料查詢結果及來源、版次、原始級別。
3. Tool 01 生詞簡報、Tool 02 語法簡報、Tool 03 視覺提示詞、Tool 05 A／B 資訊差工作單。
4. Tool 06 漢字辨識、Tool 07 聽力教材、Tool 08 句型診斷產出。
5. 教師人工核對、課堂觀察、學生理解情形及修正紀錄。

所有提示詞、聽力題目草稿及規則式句型診斷均須由教師核對，不可直接視為正式測驗或自動評分結果。

## 第十階段｜成果整理與作業驗收

- 八大工具操作手冊：用途、輸入欄位、操作步驟、複製／下載、限制與錯誤排除。
- 平台介紹與實際系統架構圖：靜態 HTML／JavaScript、Streamlit App、官方 JSON 資料檔及部署方式。
- 真實操作截圖：首頁、八個工具、資料匯入、複製、下載、資料品質檢查及錯誤提示。
- 資料來源及版本紀錄、測試案例、測試結果、教學情境及反思。
- 已完成／未完成項目表。未實際部署或測試的功能不得標示為通過。

## 全案完成判準

- 第七階段：正式原始資料可追溯、筆數可核對、資料匯入功能完成。
- 第八階段：公開網址可開啟，八個工具部署及基本操作通過。
- 第九階段：完整課程案例及教師檢核紀錄完成。
- 第十階段：操作手冊、平台介紹、真實成果截圖與報告完成。
