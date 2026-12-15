# Chinese Teaching Lab｜Phase 8 部署指南

## 部署架構

- GitHub Pages：Tool 01–05、09（純 HTML／CSS／JavaScript）。
- Streamlit Community Cloud：Tool 06–08（三個獨立 App，共用同一個 Repository）。
- Tool 04 官方資料：`data/official-dataset.json`（14,005 筆，隨 GitHub Pages 靜態檔部署）。Tool 09 使用其中 13,509 筆詞彙／附錄記錄查字；其中 13,436 筆有拼音欄位可供拼音檢索。

## GitHub Pages

本專案已附 `.github/workflows/pages.yml`。此工作流程會在 `main` 分支更新或手動觸發時：

1. 取出 Repository。
2. 建立 `_site/` 靜態網站資料夾。
3. 複製首頁、部署指南、`css/`、`js/`、`tools/`、`data/`。
4. 加入 `.nojekyll` 並將 `_site/` 部署至 GitHub Pages。

若使用 GitHub Free，Repository 必須設為 Public 才能使用 GitHub Pages；GitHub Pages 網站內容會公開在網路上。上傳 ZIP 內最內層 `chinese-teaching-lab/` 的所有內容到 GitHub Repository 根目錄。確認 `.github/`、`.nojekyll`、`.streamlit/` 等隱藏項目也有一併上傳。接著在 Repository → Settings → Pages，將 Source 設為 GitHub Actions。最後在 Actions 頁面確認部署工作流程成功。

## Streamlit Community Cloud

建立三個 App，Branch 都選 `main`，入口檔如下：

| 工具 | Main file path | Requirements |
|---|---|---|
| Tool 06 漢字拆解與形近字辨識 | `tools/character-analyzer/app.py` | `tools/character-analyzer/requirements.txt` |
| Tool 07 華語聽力教材產生器 | `tools/listening-generator/app.py` | `tools/listening-generator/requirements.txt` |
| Tool 08 華語句型診斷與修正 | `tools/sentence-diagnosis/app.py` | `tools/sentence-diagnosis/requirements.txt` |

每個 requirements 檔獨立放在其 App 入口程式旁。三個 App 的 `requirements.txt` 已固定為 Streamlit 1.68.0（PyPI 於 2026-12-01 發布的目前最新版本）。Python 版本請於建立 App 的 Advanced settings 選擇 3.12 或 Community Cloud 當時仍支援的穩定版本。根目錄 `.streamlit/config.toml` 為三個 App 共用的主題設定。三個 App 目前不需要 Secrets。

## 首頁連結設定

部署成功後，編輯 `js/deployment-links.js`：

```js
window.CTL_STREAMLIT_URLS = {
  characterAnalyzer: "https://實際Tool06網址.streamlit.app",
  listeningGenerator: "https://實際Tool07網址.streamlit.app",
  sentenceDiagnosis: "https://實際Tool08網址.streamlit.app"
};
```

請用 Streamlit 實際建立 App 後顯示的網址取代範例，勿自行猜測。更新 `main` 後，GitHub Pages 會重新部署；首頁三張卡片將自動切換為「開啟工具」。網址尚未填寫時，卡片會先連到 `deployment.html` 對應操作說明。

## 上線前與上線後檢查

- Repository 根目錄可見 `index.html`、`css/`、`js/`、`tools/`、`data/`、`.github/`。
- GitHub Actions 工作流程成功，Pages 網址可開啟。
- Tool 04 顯示 14,005 筆正式資料且可搜尋。
- Tool 01／02 可查詢並帶入正式教材資料。
- Tool 06–08 分別部署成功，且輸入、產生、複製及下載測試通過。
- 首頁 Tool 06–08 已連到實際 Streamlit 網址。
- 桌面與手機版瀏覽器均完成操作檢查。

## 安全與公開範圍

GitHub Pages 是公開網站。上傳前請確認 Repository 不含密碼、API Key、私人個資或不應公開的內容。本專案 `.gitignore` 已排除 `.streamlit/secrets.toml`、環境檔、原始 XLSX／ODS、ZIP 及 Python 快取。不要把密鑰、學生姓名、聯絡方式或其他私人資料寫入 HTML、JavaScript 或公開 Repository。GitHub Pages 網站會公開在網路上。

## 官方參考

- GitHub Pages publishing source: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
- Streamlit deployment: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
- Streamlit app file organization: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization
- Streamlit dependencies: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies
