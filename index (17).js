const ALLOWED_ORIGIN = "https://lilylily10000-ops.github.io";
const MAX_BODY_BYTES = 18000;
const MAX_MESSAGE_CHARS = 1200;
const MAX_HISTORY_ITEMS = 10;

function json(data, status = 200, origin = ALLOWED_ORIGIN) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
      "Access-Control-Allow-Origin": origin,
      "Vary": "Origin"
    }
  });
}

function corsHeaders(origin) {
  return {
    "Access-Control-Allow-Origin": origin,
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Max-Age": "86400",
    "Vary": "Origin"
  };
}

function cleanText(value, max) {
  return typeof value === "string" ? value.trim().slice(0, max) : "";
}

function extractText(data) {
  if (typeof data.output_text === "string" && data.output_text.trim()) {
    return data.output_text.trim();
  }
  const parts = [];
  for (const item of data.output || []) {
    for (const content of item.content || []) {
      if (content.type === "output_text" && typeof content.text === "string") {
        parts.push(content.text);
      }
    }
  }
  return parts.join("\n").trim();
}

export default {
  async fetch(request, env) {
    const origin = request.headers.get("Origin") || "";
    if (origin !== ALLOWED_ORIGIN) {
      return json({ error: "不允許的來源。" }, 403);
    }

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: corsHeaders(origin) });
    }

    const url = new URL(request.url);
    if (url.pathname !== "/chat" || request.method !== "POST") {
      return json({ error: "找不到此服務路徑。" }, 404, origin);
    }

    if (!env.OPENAI_API_KEY) {
      return json({ error: "後端尚未設定 OPENAI_API_KEY，請由管理者完成設定。" }, 503, origin);
    }

    const declaredLength = Number(request.headers.get("Content-Length") || 0);
    if (declaredLength > MAX_BODY_BYTES) {
      return json({ error: "訊息內容太長，請縮短後再試。" }, 413, origin);
    }

    let body;
    try {
      const raw = await request.text();
      if (new TextEncoder().encode(raw).byteLength > MAX_BODY_BYTES) {
        return json({ error: "訊息內容太長，請縮短後再試。" }, 413, origin);
      }
      body = JSON.parse(raw);
    } catch {
      return json({ error: "請求格式不正確。" }, 400, origin);
    }

    const message = cleanText(body?.message, MAX_MESSAGE_CHARS);
    if (!message) return json({ error: "請先輸入一句中文，再送出。" }, 400, origin);

    const allowedScenarios = new Set(["restaurant", "housing", "clinic", "transport", "job", "culture"]);
    const scenario = allowedScenarios.has(body.scenario) ? body.scenario : "culture";
    const scenarioTitle = cleanText(body.scenarioTitle, 50) || "生活情境";
    const partnerRole = cleanText(body.partnerRole, 40) || "對話夥伴";
    const level = ["A1", "A2", "B1", "B2", "C1"].includes(body.level) ? body.level : "A2";
    const task = cleanText(body.task, 300);

    const history = Array.isArray(body.history) ? body.history.slice(-MAX_HISTORY_ITEMS) : [];
    const input = [
      {
        role: "developer",
        content: [
          "你是繁體中文華語教學口說練習的情境對話夥伴。",
          "請全程使用自然、友善、適合青少年與初學者的繁體中文回覆。",
          "依照 CEFR 程度調整句長與詞彙；A1/A2 使用簡短句子，B1-C1 可增加自然追問。",
          "你正在進行「" + scenarioTitle + "」情境，扮演「" + partnerRole + "」。",
          "本次任務：" + (task || "自然地完成生活情境對話") + "。",
          "每次回覆以 1 至 3 句為主，先回應學習者的意思，再自然提出一個延續對話的問題。",
          "若學習者有明顯但不影響理解的語法或用詞錯誤，在回覆最後簡短提供「小提醒：...」，不要羞辱或過度糾正。",
          "若對方只輸入單字，提供可直接模仿的完整句型。",
          "不要要求或鼓勵學習者提供真實姓名、地址、電話、帳號、病歷或其他敏感個人資料。",
          "若學習者偏離情境，友善地引導回本次口說任務。"
        ].join("\n")
      }
    ];

    for (const item of history) {
      if (!item || !["user", "assistant"].includes(item.role)) continue;
      const content = cleanText(item.content, MAX_MESSAGE_CHARS);
      if (content) input.push({ role: item.role, content });
    }
    input.push({ role: "user", content: message });

    try {
      const response = await fetch("https://api.openai.com/v1/responses", {
        method: "POST",
        headers: {
          "Authorization": "Bearer " + env.OPENAI_API_KEY,
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          model: env.OPENAI_MODEL || "gpt-6.2-sol",
          input,
          max_output_tokens: 350,
          reasoning: { effort: "low" },
          store: false
        })
      });

      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        // Do not expose provider response bodies or secret-related details to the browser.
        return json({ error: response.status === 429
          ? "目前 AI 使用量較高，請稍後再試。"
          : "AI 服務暫時無法回覆，請稍後再試或通知管理者。" }, 502, origin);
      }

      const reply = extractText(data);
      if (!reply) return json({ error: "AI 暫時沒有產生文字回覆，請再試一次。" }, 502, origin);
      return json({ reply }, 200, origin);
    } catch {
      return json({ error: "目前無法連線到 AI 服務，請稍後再試。" }, 502, origin);
    }
  }
};
