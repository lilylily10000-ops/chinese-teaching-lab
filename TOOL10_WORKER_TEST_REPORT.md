# Tool 10 Worker 安全修正版測試報告

日期：2026-12-16

## 測試結果

| 項目 | 結果 |
|---|---:|
| Worker Node 測試 | 15/15 通過 |
| Worker ES module 語法檢查 | 通過 |
| Wrangler TOML 結構檢查 | 通過 |
| Tool 10 前端 inline JavaScript 語法檢查 | 通過 |

執行命令：

```bash
node --test workers/tool10-ai/tests/worker.test.mjs
node --input-type=module --check < workers/tool10-ai/src/index.js
```

TOML 結構確認兩個唯一 Rate Limiting binding：`TOOL10_CLIENT_RATE_LIMITER`（12 次／60 秒）及 `TOOL10_IP_RATE_LIMITER`（600 次／60 秒）。namespace ID 必須由帳戶管理者在 Cloudflare 帳戶內確認唯一。

## 測試涵蓋

1. `/health` 回應與 `no-store` 標頭。
2. 允許來源的 CORS preflight。
3. 未授權 Origin 與缺少 Origin 的拒絕處理。
4. 錯誤路徑、HTTP 方法及 Content-Type。
5. 無效 JSON、`null`、陣列輸入。
6. `Content-Length` 和實際串流大小限制。
7. 缺少任一 Rate Limiting binding 時 fail-closed。
8. Rate Limiting 回傳拒絕時的 429。
9. 缺少 API Secret 時的安全錯誤。
10. 無效匿名 client ID 退回 IP key。
11. 成功呼叫 Responses API 的 payload、模型、歷史清理、server-owned scenario，以及雙層限流 key。
12. 不向前端暴露供應商錯誤本文。
13. 供應商 429 的一般化錯誤回應。
14. 超過訊息字數上限時的拒絕處理。
15. 上游 API abort 時的逾時回應。

## 驗收邊界

以上是以 Node.js 模擬 Cloudflare Worker Request／Response 與上游 API 的自動化測試。沒有使用真實 API 金鑰、沒有發出真實 OpenAI API 請求、沒有部署 Cloudflare Worker，也沒有執行正式瀏覽器 E2E。這些項目必須由成年帳戶管理者完成部署後再驗收。

## 限流與課堂網路提醒

每個瀏覽器會在自己的 localStorage 保存隨機 UUID，作為 12 次／60 秒的單瀏覽器限流 key；IP 層級 600 次／60 秒是較寬鬆的濫用保護。若瀏覽器無法儲存 UUID，會退回以 IP 共享 key。Cloudflare Rate Limiting 是每個 Cloudflare 地點的近似計數，不是嚴格全球配額或 API 費用上限；仍需由成年管理者設定供應商預算與用量通知。
