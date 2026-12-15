# Tool 10：生成式 AI 後端設定（安全修正版）

本文件對應正式 Worker 路徑：`workers/tool10-ai/`。不要從 `cloudflare/tool10-worker/` 部署舊版副本。

## 架構

- GitHub Pages：提供 Tool 10 網頁。
- Cloudflare Worker：接收對話、驗證來源與輸入、套用流量限制，再呼叫 OpenAI Responses API。
- API 金鑰：只存放在 Cloudflare Worker Secret `OPENAI_API_KEY`，不放入 GitHub、HTML 或 JavaScript。
- 模型：預設 `gpt-6-luna`，可由成年管理者依帳戶可用模型調整。

## 重要管理原則

API 帳戶、金鑰、費用與 Cloudflare 部署應由家長、教師或其他成年管理者建立及管理。API 使用可能產生費用。不要把金鑰貼到聊天、截圖、GitHub、公開文件或前端程式碼；也不要在口說練習中輸入學生真實姓名、地址、電話、帳號、病歷或其他敏感資料。

## 部署前核對

1. 確認目前使用專案 `main` 分支中的 `workers/tool10-ai/`。
2. 確認 `wrangler.toml` 中的 `namespace_id = "2026121601"` 與 `namespace_id = "2026121602"` 在該 Cloudflare 帳戶中尚未被其他 Rate Limiting binding 使用；若已使用，請由帳戶管理者改成另一個未使用的正整數。
3. 正式環境 `ALLOWED_ORIGINS` 僅列出正式 GitHub Pages 網域。不要把 `*` 設為允許來源。
4. `.gitignore` 必須排除 `.dev.vars`、`.dev.vars.*`、`.env` 及 `.env.*`。
5. 確認 Worker 使用的 Wrangler CLI 支援 Rate Limiting binding（Cloudflare 文件目前要求 Wrangler 4.36.0 或更新版本）。

## Cloudflare Rate Limiting

Worker 使用兩層 Cloudflare Rate Limiting binding：`TOOL10_CLIENT_RATE_LIMITER` 依瀏覽器產生的匿名 UUID 每 60 秒 12 次；`TOOL10_IP_RATE_LIMITER` 依 IP 每 60 秒 600 次，作為較寬鬆的濫用防護。這樣可降低同一所學校或校園 Wi-Fi 的所有學生共用一個低額 IP 配額的問題。若瀏覽器無法保存匿名 UUID，該瀏覽器會退回以 IP 作為 client key。

這些限制是防止一般濫用的第一層保護，不是嚴格全球配額：Cloudflare 說明此 Rate Limiting API 的計數是區域近似值，跨地點可能超過設定門檻。它也不是 API 帳務上限。管理者仍須在 API 供應商帳戶檢查用量、設定預算／通知；若未來需要嚴格跨地點總量限制，必須另行設計具一致性儲存的限流機制。

## 部署流程（由成年管理者操作）

1. 在終端機切換到專案目錄：
   `cd workers/tool10-ai`
2. 先確認 Wrangler 版本符合 Rate Limiting binding 的最低要求。
3. 由管理者登入 Cloudflare 並部署：
   `npx wrangler deploy`
4. 由管理者在 Cloudflare Worker Secret 設定 `OPENAI_API_KEY`。金鑰只輸入 Cloudflare Secret 欄位或 Wrangler 的安全提示，不寫入專案檔案。
5. 取得 Worker 網址，例如 `https://ctl-tool10-speaking-ai.<帳戶子網域>.workers.dev`。
6. 管理者編輯 `js/ai-config.js`，將 `TOOL10_ENDPOINT` 設為完整聊天端點：
   `https://ctl-tool10-speaking-ai.<帳戶子網域>.workers.dev/chat`
7. 更新 GitHub 後，等待 GitHub Pages 工作流程成功，再從正式網站測試。
8. 可用 `/health` 檢查 Worker 是否在線；這不代表 API Secret 已設定，也不代表 AI 對話已通過。

## 前端與後端資料格式

前端 POST 至 `/chat`，JSON 內容包含：

- `clientId`：由瀏覽器儲存的隨機匿名 UUID，僅用於每個瀏覽器的頻率限制，不含姓名或其他個資。
- `scenario`：六種固定情境之一（restaurant、housing、clinic、transport、job、culture）。
- `level`：A1、A2、B1、B2 或 C1。
- `message`：本輪學生輸入，最多 1,200 字元。
- `history`：最近最多 10 則 user／assistant 訊息。

後端只採用 `scenario` 代碼，再由伺服器內的情境對照表提供角色和任務；不信任瀏覽器送來的 `scenarioTitle`、`partnerRole` 或 `task` 文字。

成功回覆格式：`{"reply":"..."}`。錯誤回覆只提供一般化訊息，不轉送 OpenAI 的原始錯誤內容。

## 安全修正項目

- 以串流讀取限制實際 request body bytes，不只依賴可能缺失的 `Content-Length`。
- 驗證 Content-Type、JSON 物件格式、訊息長度及情境代碼。
- 允許來源採明確 allowlist；CORS 不是身份驗證，不能單獨當作安全邊界。
- 任一 Rate Limiting binding 缺失或故障時採 fail-closed，不向未受限制的 AI API 呼叫退回。
- Worker 對上游請求設逾時；不將供應商錯誤本文或 Secret 資訊暴露給瀏覽器。
- 回應加入 `Cache-Control: no-store`。
- AI 指令要求繁體中文、程度適配、保護個資，並維持適合未成年學習者的內容。

## 本機測試

在專案根目錄執行：

```bash
node --test workers/tool10-ai/tests/worker.test.mjs
```

測試涵蓋 health、CORS、路由與方法、錯誤 JSON、空值／陣列、Body 大小限制、雙層 Rate Limiting 與匿名 client ID、Secret 缺失、固定情境資料、Responses API 請求格式及供應商錯誤遮蔽。

## 尚未驗收的項目

- 尚未部署 Cloudflare Worker。
- 尚未設定真實 `OPENAI_API_KEY`。
- 尚未進行真實 OpenAI API 請求或費用測試。
- 尚未完成 Worker 上線後的瀏覽器端 E2E 測試。
- 尚未設定嚴格全球費用上限或登入驗證；目前設計是公開教學網站的基本流量保護。
