# Tool 10：生成式 AI 後端設定

Tool 10 預設保留原本的規則式示範對話。完成本文件的後端部署並設定前端網址後，才會改用真正的生成式 AI 回覆。

## 架構

- GitHub Pages：提供 Tool 10 網頁。
- Cloudflare Worker：接收對話、檢查來源與輸入長度，再代表前端呼叫 OpenAI Responses API。
- API 金鑰：只存放在 Cloudflare Worker 的 Secret OPENAI_API_KEY，不放進 GitHub、HTML 或 JavaScript。

## 部署前提醒

API 金鑰與可能產生費用的 API 帳戶，請由教師、家長或其他成年管理者建立與管理。不要把金鑰貼到聊天訊息、GitHub 程式碼或公開文件，也不要把學生的真實個資、病歷或聯絡方式輸入練習對話。

## 部署步驟

1. 由教師或家長使用自己的 Cloudflare 帳戶登入 Cloudflare Workers。
2. 在電腦安裝 Node.js，開啟終端機並切換到專案資料夾：
   cd workers/tool10-ai
3. 部署 Worker：
   npx wrangler deploy
4. 依照終端機提示完成帳戶授權。第一次部署後，為 Worker 新增 Secret：
   npx wrangler secret put OPENAI_API_KEY
   貼入管理者建立的 API 金鑰。金鑰只會送到 Cloudflare，不要將它寫入任何專案檔案。
5. 部署完成後，取得 Worker 網址，通常會是：
   https://ctl-tool10-speaking-ai.<帳戶子網域>.workers.dev
6. 編輯 js/ai-config.js，將 TOOL10_ENDPOINT 設為完整的聊天端點，例如：
   https://ctl-tool10-speaking-ai.<帳戶子網域>.workers.dev/chat
7. 將修改後的 js/ai-config.js 推送到 GitHub。GitHub Pages 重新部署完成後，重新整理 Tool 10。
8. 可開啟 Worker 的 /health 路徑檢查服務是否在線；真正的聊天測試請回到平台進行。

## 設定項目

- OPENAI_API_KEY：Cloudflare Secret，必填。
- OPENAI_MODEL：目前預設 gpt-6-luna，可在 wrangler.toml 調整為帳戶可使用的模型。
- ALLOWED_ORIGINS：允許呼叫 Worker 的網站來源，預設包含正式 GitHub Pages 網域與 localhost 測試網址。

Worker 另設有請求字數、對話歷史長度及每個執行個體的簡易頻率限制。頻率限制屬於基本保護，不等同完整帳務控管；管理者仍應在 Cloudflare 與 API 供應商帳戶檢查用量及限制。

## 目前驗收邊界

- 本次提交包含後端程式、部署設定、前端連接器與設定指南。
- 尚未替使用者建立 Cloudflare 帳戶、部署 Worker 或設定 API Secret，因此在完成上述成年管理者操作前，網站仍會使用規則式示範回覆。
- 生成式 AI 回覆會依情境與程度調整；頁面中的任務完成度、詞彙與句型統計仍是本機關鍵詞啟發式分析，不是正式語言能力評量。
