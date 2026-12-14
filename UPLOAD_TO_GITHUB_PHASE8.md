# 第八階段｜把專案放進 GitHub Repository

## 先注意公開範圍

- GitHub Free 的 GitHub Pages 要求 Repository 為 Public。
- GitHub Pages 網站會公開在網路上；請勿放入密碼、API Key、學生姓名、聯絡方式、私人照片或其他個人資料。
- 本專案已在 `.gitignore` 排除 Excel 原始檔、ZIP、環境檔、Secrets 與 Python 快取；不要移除這些保護設定。

## 建立 Repository

1. 開啟 https://github.com/new 並登入 GitHub。
2. Repository name 輸入 `chinese-teaching-lab`。
3. 若使用 GitHub Free，選擇 Public。
4. 不需要另外勾選 Add README、.gitignore 或 License，因為專案已經包含 README 與 `.gitignore`。
5. 按 Create repository。

## 上傳專案（含隱藏檔案）

建議使用 GitHub Desktop，以確保 `.github/`、`.streamlit/`、`.nojekyll` 這些隱藏項目也會一併上傳：

1. 下載並解壓縮 `chinese-teaching-lab-phase8-deployment-ready-v1.zip`。
2. GitHub Desktop 登入同一個 GitHub 帳號。
3. 選 File → Add Local Repository；若資料夾尚未是 Repository，選 Create a New Repository，Local Path 指向解壓縮後的 `chinese-teaching-lab/` 資料夾。
4. 確認 Repository 根目錄直接有 `index.html`、`README.md`、`.github/`、`.streamlit/`、`css/`、`js/`、`tools/`、`data/`。
5. Summary 輸入 `Deploy Chinese Teaching Lab Phase 8`，按 Commit to main。
6. 按 Publish repository，選擇剛建立的 `chinese-teaching-lab`；若使用 GitHub Free + Pages，確認 Repository 為 Public。

## 啟用 GitHub Pages

1. 在 GitHub 開啟 Repository → Settings → Pages。
2. Build and deployment 的 Source 選 `GitHub Actions`。
3. 開啟 Actions，確認 `Deploy Chinese Teaching Lab to GitHub Pages` 工作流程完成。
4. 從 Settings → Pages 的 Visit site 取得正式網站網址。

## 接著部署 Streamlit 三個 App

前往 https://share.streamlit.io/，連接同一個 GitHub 帳號。部署者需要對 Repository 有管理員權限。分別建立三個 App，Branch 選 `main`，Main file path 如下：

| 工具 | Main file path |
|---|---|
| Tool 06 | `tools/character-analyzer/app.py` |
| Tool 07 | `tools/listening-generator/app.py` |
| Tool 08 | `tools/sentence-diagnosis/app.py` |

每個 App 的依賴檔已放在各自資料夾，版本為 `streamlit==1.68.0`。建立成功後，複製三個 `https://...streamlit.app` 實際網址，更新 `js/deployment-links.js` 對應欄位，再 commit/push 一次；首頁 Tool 06–08 才會連到正式 App。
