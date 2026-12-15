# Tool 10 安全修正版套用與驗收指南

這份修正應套用在最新專案 ZIP 的專案根目錄，不是直接上傳到 Cloudflare 的部署 ZIP。

## 本次修正檔案

- 新增／更新 `workers/tool10-ai/src/index.js`：請求驗證、固定情境、雙層限流、逾時與安全錯誤處理。
- 更新 `workers/tool10-ai/wrangler.toml`：宣告兩個 Cloudflare Rate Limiting bindings。
- 新增 `workers/tool10-ai/tests/worker.test.mjs`：15 項 Worker 測試。
- 更新 `docs/TOOL10_AI_BACKEND_SETUP.md`：正式部署文件。
- 更新 `cloudflare/tool10-worker/README.md`：標示舊副本，避免誤部署。
- 更新兩份相同的 Tool 10 前端頁面：傳送匿名瀏覽器 UUID，讓同一校園網路的學生不必全部共用 12 次／分鐘的 IP 限制。
- 補回 `.gitignore`、`.github/workflows/pages.yml`、`.streamlit/config.toml` 等 ZIP 中遺漏的隱藏設定。

## Cloudflare 部署前必要確認

1. 確認正式 Worker 目錄只有使用 `workers/tool10-ai/`。
2. 在 Cloudflare 帳戶內確認 namespace ID `2026121601` 與 `2026121602` 都沒有被其他 Rate Limiting binding 使用；若已使用，請成年管理者改成其他未使用的正整數。
3. 確認 Wrangler CLI 為 4.36.0 或更新版本。
4. API 帳戶、費用、Secret 與部署都由家長／教師等成年管理者管理。不要把 API 金鑰寫入任何專案檔案。

## 執行測試

在專案根目錄執行：

```bash
node --test workers/tool10-ai/tests/worker.test.mjs
python -m unittest discover -s tests -p '*_test.py' -v
bash scripts/build-pages.sh
```

## 限制

- 本次只是整理及測試程式，沒有部署 Worker，沒有設定 API Secret，也沒有呼叫真實 OpenAI API。
- Rate Limiting 是 Cloudflare 各地點內的近似限制，不是全球嚴格費用上限。
- 匿名瀏覽器 UUID 只用於一般學生分流限流，不是登入驗證；清除瀏覽器資料可重設此識別碼。
- 若多人共用同一網路，IP 層級上限仍可能在大量同時使用時影響整個網路；需依課堂規模再調整。
