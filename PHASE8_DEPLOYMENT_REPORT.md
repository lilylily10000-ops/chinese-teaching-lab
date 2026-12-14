# Chinese Teaching Lab｜Phase 8 部署準備與驗收報告

## 狀態

**部署設定完成；尚未發布到使用者的 GitHub／Streamlit 帳號。** 本次輸出是 deployment-ready package，不是已公開上線版本。GitHub Repository 建立、推送、Pages 啟用及 Streamlit 三個 App 建立仍需要帳號端操作。

## 部署架構

- GitHub Pages：Tool 01–05，使用 `.github/workflows/pages.yml` 自動建置與部署。
- Streamlit Community Cloud：Tool 06–08，三個獨立 App，共用同一個 Repository。
- Tool 04 正式資料：`data/official-dataset.json`，14,005 筆，連同資料版本清冊一起部署到 Pages。
- 根目錄 `.streamlit/config.toml`：三個 Streamlit App 共用森林綠主題。
- 每個 Streamlit App 的 `requirements.txt` 固定為 `streamlit==1.68.0`。

## 本階段設定變更

1. 新增 GitHub Actions Pages 工作流程：checkout → configure pages → 建置 `_site/` → upload-pages-artifact → deploy-pages。
2. 靜態建置只輸出 HTML、CSS、JS、五個 HTML 工具及正式資料，不將 Python 原始碼及測試資料放到 Pages 成品中。
3. 加入 `.nojekyll`，避免 GitHub Pages 忽略底線開頭路徑。
4. 新增 `deployment.html` 與 `DEPLOYMENT_GUIDE_PHASE8.md`。
5. 首頁 Tool 06–08 使用 `js/deployment-links.js` 設定實際 Streamlit URL；未填網址時會導向部署說明，不會連到 README 或失效網址。
6. 每個 Streamlit App 各自保留入口程式旁的 `requirements.txt`，符合 Community Cloud 多 App 同 Repository 的依賴檔配置。
7. 更新 README，修正 Pages 使用 GitHub Actions 的部署來源說明，並統一 Streamlit URL 設定方式。
8. `.gitignore` 排除 secrets、環境檔、原始 XLSX／ODS、ZIP、Python 快取及靜態建置目錄。

## 測試結果

本次重新執行：

- Phase 6 Python 測試：13 項通過。
- Phase 7 Python 測試：7 項通過。
- Phase 8 部署設定測試：7 項通過。
- Tool 01、02、03、05 的 Node 生成／複製／下載及空白輸出測試：4 個工具各通過。
- Python 三個 App：`compileall` 語法編譯通過。
- 靜態網站建置：成功產生 `_site/`。
- 靜態成品檢查：五個 HTML 工具與正式資料存在；三個 Python App 目錄未被納入 Pages 成品。
- ZIP 完整性：通過。

以上屬於程式、自動化及靜態建置檢查，不等同真實瀏覽器 E2E 或雲端部署成功。

## 尚待使用者帳號端完成

1. 建立或選擇 GitHub Repository，將 ZIP 內 `chinese-teaching-lab/` 的所有內容（含隱藏資料夾）上傳至 Repository 根目錄。
2. Settings → Pages → Source 選擇 GitHub Actions。
3. Actions workflow 成功後，取得 GitHub Pages 網址。
4. 在 Streamlit Community Cloud 建立三個 App，分別指定：
   - `tools/character-analyzer/app.py`
   - `tools/listening-generator/app.py`
   - `tools/sentence-diagnosis/app.py`
5. 將三個實際 HTTPS 網址填入 `js/deployment-links.js`，再推送更新。
6. 以桌面及手機瀏覽器完成真實輸入、生成、複製、下載與錯誤測試。

## 官方文件

- GitHub Pages publishing source: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
- Streamlit Community Cloud deploy: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
- Streamlit Community Cloud file organization: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization
- Streamlit dependencies: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies
- Streamlit 1.68.0 release: https://pypi.org/project/streamlit/1.68.0/
