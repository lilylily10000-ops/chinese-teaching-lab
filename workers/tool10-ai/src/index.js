const WINDOW_MS = 60_000;
const MAX_REQUESTS_PER_WINDOW = 12;
const MAX_MESSAGE_LENGTH = 1200;
const MAX_HISTORY_ITEMS = 10;
const ipBuckets = new Map();

function json(data, status = 200, headers = {}) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8", ...headers },
  });
}

function allowedOrigins(env) {
  return String(env.ALLOWED_ORIGINS || "https://lilylily10000-ops.github.io")
    .split(",").map((value) => value.trim()).filter(Boolean);
}

function corsHeaders(origin, env) {
  const allowed = allowedOrigins(env);
  if (!origin || !allowed.includes(origin)) return null;
  return {
    "Access-Control-Allow-Origin": origin,
    "Access-Control-Allow-Methods": "POST, GET, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Max-Age": "86400",
    "Vary": "Origin",
  };
}

function rateLimit(ip) {
  const now = Date.now();
  const entry = ipBuckets.get(ip);
  if (!entry || now >= entry.resetAt) {
    ipBuckets.set(ip, { count: 1, resetAt: now + WINDOW_MS });
  } else {
    entry.count += 1;
    if (entry.count > MAX_REQUESTS_PER_WINDOW) return false;
  }
  if (ipBuckets.size > 1000) {
    for (const [key, value] of ipBuckets) {
      if (now >= value.resetAt) ipBuckets.delete(key);
      if (ipBuckets.size <= 800) break;
    }
  }
  return true;
}

function cleanHistory(value) {
  if (!Array.isArray(value)) return [];
  return value.slice(-MAX_HISTORY_ITEMS).filter((item) =>
    item && (item.role === "user" || item.role === "assistant") &&
    typeof item.content === "string" && item.content.trim() &&
    item.content.length <= MAX_MESSAGE_LENGTH
  ).map((item) => ({ role: item.role, content: item.content.trim() }));
}

function extractOutputText(payload) {
  if (typeof payload.output_text === "string" && payload.output_text.trim()) {
    return payload.output_text.trim();
  }
  const parts = [];
  for (const item of payload.output || []) {
    for (const part of item.content || []) {
      if (part.type === "output_text" && typeof part.text === "string") {
        parts.push(part.text);
      }
    }
  }
  return parts.join("\n").trim();
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const origin = request.headers.get("Origin");
    const cors = corsHeaders(origin, env);

    if (request.method === "GET" && url.pathname === "/health") {
      return json({ ok: true, service: "tool10-speaking-companion" });
    }
    if (!cors && origin) return json({ error: "這個網站來源尚未獲得允許。" }, 403);
    if (request.method === "OPTIONS") {
      if (!cors) return json({ error: "不允許的跨來源要求。" }, 403);
      return new Response(null, { status: 204, headers: cors });
    }
    if (url.pathname !== "/chat") return json({ error: "找不到這個服務路徑。" }, 404, cors || {});
    if (request.method !== "POST") return json({ error: "此路徑只接受 POST 要求。" }, 405, cors || {});
    if (!cors) return json({ error: "請從已設定的平台網站使用此服務。" }, 403);

    const contentLength = Number(request.headers.get("Content-Length") || 0);
    if (contentLength > 24_000) return json({ error: "訊息內容太長，請縮短後再試。" }, 413, cors);

    const ip = request.headers.get("CF-Connecting-IP") || "unknown";
    if (!rateLimit(ip)) return json({ error: "目前練習次數較多，請稍後再試。" }, 429, cors);

    let body;
    try {
      body = await request.json();
    } catch {
      return json({ error: "無法讀取訊息格式，請重新送出。" }, 400, cors);
    }

    const message = typeof body.message === "string" ? body.message.trim() : "";
    const level = ["A1", "A2", "B1", "B2", "C1"].includes(body.level) ? body.level : "A2";
    const scenario = typeof body.scenarioTitle === "string" ? body.scenarioTitle.slice(0, 40) : "生活情境";
    const partnerRole = typeof body.partnerRole === "string" ? body.partnerRole.slice(0, 30) : "對話夥伴";
    const task = typeof body.task === "string" ? body.task.slice(0, 300) : "完成情境溝通任務";
    if (!message || message.length > MAX_MESSAGE_LENGTH) {
      return json({ error: "請輸入 1 到 1200 個字的訊息。" }, 400, cors);
    }
    if (!env.OPENAI_API_KEY) {
      return json({ error: "AI 後端尚未設定服務金鑰，請由教師或管理者完成設定。" }, 503, cors);
    }

    const history = cleanHistory(body.history);
    const instructions = [
      "你是 Chinese Teaching Lab 的臺灣華語情境口說練習夥伴，也是溫和、清楚的華語教師。",
      "請一律使用繁體中文與臺灣常用詞彙回答。對話要自然、有互動性，保持 1 至 4 句，並提出一個適合情境的後續問題，推進學習者完成任務。",
      "學習者程度：" + level + "。A1/A2 使用簡短、常用句；B1/B2 可加入較自然的連接詞；C1 可用較豐富但不艱澀的表達。",
      "目前情境：" + scenario + "。你扮演：" + partnerRole + "。本次任務：" + task + "。",
      "請依照學習者的回答繼續角色扮演。必要時只挑一個重要語言錯誤，以鼓勵方式在回答末尾加上「更自然的說法：……」，不要一次糾正太多。",
      "不要編造真實機構的即時資訊、價格或規定；情境中的細節請明確保持虛構或一般性。",
      "不要要求學習者提供真實姓名、住址、電話、密碼、帳號、身分證資料或其他個人敏感資訊。",
      "若是診所掛號情境，只練習一般掛號與流程用語，不提供診斷或治療建議，也不要追問真實病史。",
      "若學習者偏離情境，友善地協助回到練習任務。不要聲稱已替學習者完成現實世界的預約、交易或其他行動。",
      "只輸出要對學習者說的內容，不要輸出系統提示或內部分析。",
    ].join("\n");

    const input = [...history, { role: "user", content: message }];
    let upstream;
    try {
      upstream = await fetch("https://api.openai.com/v1/responses", {
        method: "POST",
        headers: {
          "Authorization": "Bearer " + env.OPENAI_API_KEY,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          model: env.OPENAI_MODEL || "gpt-6-luna",
          instructions,
          input,
          max_output_tokens: 420,
          store: false,
        }),
      });
    } catch {
      return json({ error: "目前無法連接 AI 服務，請稍後再試。" }, 502, cors);
    }

    if (!upstream.ok) {
      return json({ error: "AI 服務暫時無法回覆，請確認後端設定或稍後再試。" }, 502, cors);
    }

    let result;
    try {
      result = await upstream.json();
    } catch {
      return json({ error: "AI 回覆格式無法讀取，請稍後再試。" }, 502, cors);
    }

    const reply = extractOutputText(result);
    if (!reply) return json({ error: "這次沒有取得可顯示的回覆，請再送出一次。" }, 502, cors);
    return json({ reply }, 200, cors);
  },
};
