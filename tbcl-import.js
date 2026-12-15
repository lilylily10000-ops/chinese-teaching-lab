/* TBCL workbook normalizer for Chinese Teaching Lab Phase 7.
 * Keeps the original row so official source values remain auditable.
 */
(function (root) {
  "use strict";

  const OFFICIAL_DOWNLOAD_PAGE = "https://coct.naer.edu.tw/page.jsp?ID=41";
  const ALIASES = {
    term: ["詞語", "詞彙", "詞目", "詞條", "詞", "類詞綴", "語法點", "語法點名稱", "項目", "term", "word", "grammarpoint"],
    level: ["級別", "級數", "等級", "程度", "級", "level", "tbcllevel"],
    band: ["等別", "能力等別", "分級等別", "band"],
    pos: ["詞性", "詞類", "pos"],
    meaning: ["釋義", "詞義", "解釋", "說明", "功能", "語意功能", "meaning", "definition"],
    relatedTerms: ["相關詞彙", "相關詞語", "關聯詞彙", "relatedterms"],
    example: ["例句", "語法點例句", "例示", "示例", "用例", "example"],
    pinyin: ["拼音", "漢語拼音", "pinyin"],
    zhuyin: ["注音", "注音符號", "zhuyin"],
    variant: ["參考詞（異形詞）", "參考詞(異形詞)", "異形詞", "參考詞", "variant"],
    category: ["類別", "分類", "詞類別", "類型", "category"],
    note: ["備註", "附註", "note"]
  };

  function cleanHeader(value) {
    return String(value ?? "").trim().toLowerCase().replace(/[\s\r\n　:：()（）\[\]【】]/g, "");
  }

  const NORMALIZED_ALIASES = Object.fromEntries(
    Object.entries(ALIASES).map(([key, values]) => [key, values.map(cleanHeader)])
  );

  function normalizeLevel(value) {
    const text = String(value ?? "").trim().replace(/＊/g, "*");
    if (!text) return "未標示";
    const digit = text.match(/(?:tbcl\s*)?(?:第\s*)?([1-7])\s*(\*)?\s*(?:級|級別)?/i);
    if (digit) return `TBCL ${digit[1]}${digit[2] || ""}`;
    const chinese = { 一: "1", 二: "2", 三: "3", 四: "4", 五: "5", 六: "6", 七: "7" };
    const cn = text.match(/第?([一二三四五六七])\s*(\*)?\s*級/);
    if (cn) return `TBCL ${chinese[cn[1]]}${cn[2] || ""}`;
    return text;
  }

  function findHeader(rows) {
    let best = null;
    const scanLimit = Math.min(rows.length, 20);
    for (let i = 0; i < scanLimit; i += 1) {
      const cells = rows[i].map(cleanHeader);
      const matches = {};
      let score = 0;
      for (const [field, aliases] of Object.entries(NORMALIZED_ALIASES)) {
        const index = cells.findIndex((cell) => aliases.includes(cell));
        if (index >= 0) {
          matches[field] = index;
          score += field === "term" ? 5 : field === "level" ? 3 : 1;
        }
      }
      if (matches.term !== undefined && score > (best?.score ?? 0)) {
        best = { rowIndex: i, indexes: matches, score };
      }
    }
    return best;
  }

  function detectKind(filename, workbookSheetNames, requestedKind) {
    if (requestedKind === "wordlist" || requestedKind === "grammar") return requestedKind;
    const probe = `${filename} ${workbookSheetNames.join(" ")}`.toLowerCase();
    return /語法|grammar/.test(probe) ? "grammar" : "wordlist";
  }

  function normalizeWorkbook(workbook, options = {}) {
    if (!workbook || !Array.isArray(workbook.SheetNames) || !workbook.Sheets) {
      throw new Error("無法讀取活頁簿，請確認檔案是有效的 XLSX／XLS／ODS。");
    }
    const filename = options.filename || "official-source.xlsx";
    const kind = detectKind(filename, workbook.SheetNames, options.kind || "auto");
    const isWordlist = kind === "wordlist";
    const sourceName = "國家教育研究院";
    const version = isWordlist
      ? "TBCL華語文詞表2026修訂版"
      : "臺灣華語文能力基準語法點表（文件日期112-01-04）";
    const publicationDate = isWordlist ? "2026-11-30" : "112-01-04（原檔標示）";
    const records = [];
    const parsedSheets = [];
    const skippedSheets = [];
    const retrievedAt = new Date().toISOString();

    for (const sheetName of workbook.SheetNames) {
      const sheet = workbook.Sheets[sheetName];
      if (!sheet) continue;
      const rows = options.sheetToRows
        ? options.sheetToRows(sheet)
        : (root.XLSX && root.XLSX.utils
          ? root.XLSX.utils.sheet_to_json(sheet, { header: 1, defval: "", raw: false })
          : []);
      if (!rows.length) {
        skippedSheets.push({ sheet: sheetName, reason: "工作表沒有可讀取的資料列" });
        continue;
      }
      const header = findHeader(rows);
      if (!header) {
        skippedSheets.push({ sheet: sheetName, reason: "前 20 列未找到可辨識的詞語／語法點欄位" });
        continue;
      }
      const headers = rows[header.rowIndex].map((h) => String(h ?? "").trim());
      const sheetCategory = /附錄\s*一|附錄一/.test(sheetName)
        ? "附錄一：類詞綴參考表"
        : /附錄\s*二|附錄二/.test(sheetName)
          ? "附錄二：延伸詞語參考表"
          : isWordlist ? "主詞表／詞彙表" : "語法點表";
      let lastLevel = "";
      let lastBand = "";
      let sheetCount = 0;

      for (let rowIndex = header.rowIndex + 1; rowIndex < rows.length; rowIndex += 1) {
        const cells = rows[rowIndex] || [];
        const term = String(cells[header.indexes.term] ?? "").trim();
        if (!term) continue;
        const value = (field) => {
          const index = header.indexes[field];
          return index === undefined ? "" : String(cells[index] ?? "").trim();
        };
        const raw = {};
        headers.forEach((h, i) => {
          if (h) raw[h] = cells[i] ?? "";
        });
        const rawLevel = value("level");
        const rawBand = value("band");
        if (rawLevel) lastLevel = rawLevel;
        if (rawBand) lastBand = rawBand;
        const normalizedLevel = normalizeLevel(rawLevel || lastLevel);
        const type = isWordlist ? "詞彙" : "語法";
        const sourceSheetRow = rowIndex + 1;
        const record = {
          term,
          type,
          level: normalizedLevel,
          levelOriginal: rawLevel || lastLevel || "",
          band: rawBand || lastBand || "",
          pos: value("pos"),
          meaning: value("meaning"),
          example: value("example"),
          pinyin: value("pinyin"),
          zhuyin: value("zhuyin"),
          variant: value("variant"),
          relatedTerms: value("relatedTerms"),
          category: value("category") ? `${sheetCategory}｜${value("category")}` : sheetCategory,
          note: value("note"),
          source: sourceName,
          version,
          publicationDate,
          retrievedAt,
          sourceUrl: OFFICIAL_DOWNLOAD_PAGE,
          license: "CC BY（依國教院文件下載頁標示）",
          sourceSheet: sheetName,
          sourceRow: sourceSheetRow,
          recordId: `${kind}|${sheetName}|${sourceSheetRow}`,
          originalRow: raw,
          originalCells: cells.slice()
        };
        records.push(record);
        sheetCount += 1;
      }
      parsedSheets.push({ sheet: sheetName, headerRow: header.rowIndex + 1, records: sheetCount });
    }

    if (!records.length) {
      const details = skippedSheets.map((x) => `${x.sheet}：${x.reason}`).join("；");
      throw new Error(`沒有從活頁簿辨識到資料列。${details ? `跳過工作表：${details}` : "請確認欄位標題。"}`);
    }

    return {
      kind,
      records,
      parsedSheets,
      skippedSheets,
      dataset: {
        source: sourceName,
        version,
        publicationDate,
        retrievedAt,
        sourceUrl: OFFICIAL_DOWNLOAD_PAGE,
        license: "CC BY（依國教院文件下載頁標示）",
        filename,
        recordCount: records.length,
        kind
      }
    };
  }

  function qualityCheck(records) {
    const errors = [];
    const warnings = [];
    const seen = new Set();
    records.forEach((r, i) => {
      const row = i + 1;
      if (!String(r.term ?? "").trim()) errors.push(`第 ${row} 筆缺少項目名稱`);
      if (!(["詞彙", "語法"].includes(r.type))) errors.push(`第 ${row} 筆類型不是詞彙或語法`);
      const level = String(r.level ?? "");
      if (level !== "未標示" && !/^TBCL [1-7]\*?$/.test(level) && level) {
        warnings.push(`第 ${row} 筆程度格式需人工確認：${level}`);
      }
      const key = [r.source, r.version, r.sourceSheet, r.term, r.type, level, r.pos].join("|");
      if (seen.has(key)) warnings.push(`第 ${row} 筆可能重複：${r.term}（${r.sourceSheet || "未標示工作表"}）`);
      seen.add(key);
      if (!r.source || !r.version || !r.sourceSheet || !r.sourceRow) {
        warnings.push(`第 ${row} 筆來源追溯欄位不完整`);
      }
      if (r.type === "語法" && !r.example) warnings.push(`第 ${row} 筆語法點沒有例句`);
    });
    return { errors, warnings };
  }

  root.TBCLImporter = { normalizeLevel, findHeader, normalizeWorkbook, qualityCheck, OFFICIAL_DOWNLOAD_PAGE };
})(typeof window !== "undefined" ? window : globalThis);
