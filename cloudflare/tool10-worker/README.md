# Tool 10 Cloudflare Worker 部署說明

這個 Worker 是 GitHub Pages 前端與 OpenAI Responses API 之間的安全後端。API 金鑰只存在 Cloudflare Worker Secret，不放在 GitHub 或瀏覽器。

## 需要由教師／家長協助

1. 登入 Cloudflare，建立一個 Worker，或使用 Wrangler 從本資料夾部署。
2. 在本資料夾執行 `npx wrangler deploy`。
3. 在 Cloudflare Worker 的 Settings → Variables and Secrets → Add → Secret，新增名稱 `OPENAI_API_KEY`，將 API 金鑰直接輸入 Cloudflare Secret 欄位，儲存並 Deploy。也可在終端機使用 `npx wrangler secret put OPENAI_API_KEY`，依提示輸入金鑰。
4. 記下 Worker 網址，格式類似 `https://ctl-tool10-speaking-ai.<帳號>.workers.dev`。
5. 由管理者編輯網站的 `js/ai-config.js`，將 `TOOL10_ENDPOINT` 設為 Worker 網址加上 `/chat`，例如 `https://ctl-tool10-speaking-ai.<帳號>.workers.dev/chat`，再提交 GitHub。
6. 重新開啟 Tool 10，確認頁面顯示已設定生成式 AI 後端網址，並用不含個人資料的測試句進行測試。

## 重要安全事項

- 不要把 API 金鑰貼到聊天、GitHub、網站 HTML/JavaScript、截圖或公開文件。
- 只由教師／家長管理 API 帳務、金鑰與使用額度；API 使用可能產生費用。
- 此 Worker 僅允許目前 GitHub Pages 網站來源，並限制單次輸入長度及對話歷史長度。CORS 不是完整的存取控制；正式公開使用前，管理者應在 Cloudflare 為此 Worker 設定 Rate Limiting，並在 API 供應商端設定預算／用量通知。
- 不要在練習中輸入真實姓名、地址、電話、帳號、病歷或其他敏感個人資料。
- 若要更換模型，管理者可在 Cloudflare Worker 的 Variables 將 `OPENAI_MODEL` 設為帳戶可用的模型 ID。預設值為 `gpt-6.2-sol`。

## 本機部署指令

在此資料夾開啟終端機：

```bash
npx wrangler deploy
npx wrangler secret put OPENAI_API_KEY
```

請注意：設定 Secret 後會建立新的 Worker 版本；也可以先在 Cloudflare Dashboard 建立 Secret，再部署。不要把 Secret 寫入 `wrangler.toml`。
