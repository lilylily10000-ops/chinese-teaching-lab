# Chinese Teaching Lab 最新 ZIP 整合稽核

日期：2026-12-16

## 基準檔案

本次以使用者本回合上傳的 `chinese-teaching-lab-latest.zip` 為主要基準，保留其中的教學工具、資料集、原始碼、部署文件與測試內容。ZIP 原本沒有包含以下隱藏檔案／資料夾：

- `.github/workflows/pages.yml`
- `.streamlit/config.toml`
- `.gitignore`

以上三項由已連線 GitHub Repository 的 `main` 分支恢復；`.gitignore` 另外加上 `.env`、`.dev.vars`、`_site` 等本機敏感資料及建置輸出忽略規則。

## Tool 10 正式來源

正式 Worker 唯一部署來源：`workers/tool10-ai/`。

`cloudflare/tool10-worker/` 的程式保留在專案中供追溯，但 README 已標示為舊版副本，避免誤部署。

兩個 Tool 10 HTML 入口保持同步：

- `tools/material-database/speaking-companion.html`
- `tools/speaking-companion/index.html`

前端在連接 AI 後會於瀏覽器 localStorage 保存隨機匿名 UUID，作為個別瀏覽器的練習頻率 key；不包含姓名或聯絡資訊。清除網站資料會重設此 UUID。

## 安全與設定修改

- 驗證 CORS allowlist、HTTP 方法、Content-Type、JSON 物件、訊息長度與實際 Request Body bytes。
- 後端使用固定情境對照表，不信任瀏覽器傳入的情境標題、角色與任務文字。
- 缺少任一 Rate Limiting binding 或 binding 發生錯誤時 fail-closed。
- 每個匿名瀏覽器：12 次／60 秒；IP 層級粗略保護：600 次／60 秒。
- 對 OpenAI Responses API 請求設逾時，並避免將供應商原始錯誤本文傳回前端。
- `store: false` 保持於 Responses API payload。
- GitHub Actions 新增 Tool 10 Worker Node 測試，並以 `*.py` 執行完整 Python 測試模組。

## 實際執行的測試

| 測試 | 結果 |
|---|---:|
| Python 平台測試 | 35/35 通過 |
| Tool 10 Worker Node 測試 | 15/15 通過 |
| Worker ES module 語法 | 通過 |
| Wrangler TOML 解析與兩個 binding 結構 | 通過 |
| Tool 10 前端 inline JavaScript 語法 | 通過 |
| GitHub Pages 靜態建置 | 通過 |
| Tool 01／02／03／05 生成器腳本測試 | 全部通過 |

## 尚未完成的雲端操作

- 尚未對 GitHub Repository 推送／提交修改；目前 GitHub 連線只有讀取權限。
- 尚未建立或部署 Cloudflare Worker。
- 尚未設定 `OPENAI_API_KEY` Secret。
- 尚未發出真實 OpenAI API 請求或產生 API 費用。
- 尚未執行正式網站連接已部署 Worker 的 E2E 測試。

部署前，成年帳戶管理者必須確認 `wrangler.toml` 中 namespace ID `2026121601`、`2026121602` 在其 Cloudflare 帳戶內均為唯一值，並使用 Wrangler 4.36.0 或更新版本。

Cloudflare Rate Limiting API 是各 Cloudflare 地點內的近似計數，不是全球嚴格配額，也不是 API 帳務上限。匿名 UUID 不是登入或身份驗證，使用者清除網站資料即可重設；IP 限制也可能影響大量共用同一網路的使用者。仍須由成年管理者設定供應商費用預算與用量通知。
