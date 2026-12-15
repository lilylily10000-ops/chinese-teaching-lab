"""Shared import utilities for Tool 06–08.

Accepts the JSON data package exported by Tool 04 or its CSV export.
Records are treated as teacher-provided reference material, not as
automatically validated teaching content.
"""
from __future__ import annotations

import csv
import io
import json
from pathlib import Path
from typing import Any

MAX_UPLOAD_BYTES = 40 * 1024 * 1024
TYPE_ALIASES = {
    "詞彙": "詞彙",
    "詞語": "詞彙",
    "vocabulary": "詞彙",
    "word": "詞彙",
    "words": "詞彙",
    "語法": "語法",
    "語法點": "語法",
    "grammar": "語法",
    "grammar point": "語法",
}
FIELD_ALIASES = {
    "term": ("term", "詞語", "詞彙", "詞目", "項目", "語法點", "語法點名稱", "生詞"),
    "type": ("type", "類型", "資料類型"),
    "level": ("level", "程度", "級別", "等級"),
    "pos": ("pos", "詞性", "詞類", "功能"),
    "meaning": ("meaning", "釋義", "詞義", "說明"),
    "example": ("example", "例句", "語法點例句"),
    "source": ("source", "來源", "資料來源"),
    "version": ("version", "版本", "版次"),
    "pinyin": ("pinyin", "拼音"),
    "zhuyin": ("zhuyin", "注音"),
    "note": ("note", "備註"),
}


def _clean_type(value: Any) -> str:
    raw = str(value or "").strip()
    return TYPE_ALIASES.get(raw.casefold(), TYPE_ALIASES.get(raw, ""))


def _normalize_record(raw: dict[str, Any], metadata: dict[str, dict[str, Any]]) -> dict[str, Any] | None:
    term = str(raw.get("term") or raw.get("詞語") or raw.get("詞彙") or "").strip()
    kind = _clean_type(raw.get("type") or raw.get("類型"))
    if not term or not kind:
        return None

    dataset = metadata.get(str(raw.get("datasetId") or ""), {})
    record = dict(raw)
    record.update({
        "term": term,
        "type": kind,
        "level": str(raw.get("level") or raw.get("程度") or "未標示").strip(),
        "pos": str(raw.get("pos") or raw.get("詞性") or ""),
        "meaning": str(raw.get("meaning") or raw.get("釋義") or raw.get("詞義") or raw.get("說明") or ""),
        "example": str(raw.get("example") or raw.get("例句") or ""),
        "source": str(raw.get("source") or dataset.get("source") or "Tool 04 匯入資料"),
        "version": str(raw.get("version") or dataset.get("version") or "未標示版本"),
        "pinyin": str(raw.get("pinyin") or raw.get("拼音") or ""),
        "zhuyin": str(raw.get("zhuyin") or raw.get("注音") or ""),
        "note": str(raw.get("note") or raw.get("備註") or ""),
    })
    return record


def parse_material_file(uploaded_file: Any) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Parse a Tool 04 JSON package or CSV export into normalized records."""
    if uploaded_file is None:
        return [], []

    name = str(getattr(uploaded_file, "name", "materials.json"))
    suffix = Path(name).suffix.casefold()
    payload = uploaded_file.getvalue()
    if not isinstance(payload, (bytes, bytearray)):
        payload = str(payload).encode("utf-8")
    if not payload:
        raise ValueError("檔案是空的，請重新從 Tool 04 匯出資料。")
    if len(payload) > MAX_UPLOAD_BYTES:
        raise ValueError("檔案超過 40 MB，請在 Tool 04 篩選需要的教材資料後再匯出。")

    try:
        text = bytes(payload).decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("檔案不是 UTF-8 編碼。請從 Tool 04 重新匯出 JSON 或 CSV。") from exc

    datasets: list[dict[str, Any]] = []
    raw_records: list[dict[str, Any]] = []

    if suffix == ".json":
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ValueError(f"JSON 格式錯誤：{exc.msg}") from exc
        if isinstance(data, list):
            raw_records = [item for item in data if isinstance(item, dict)]
        elif isinstance(data, dict):
            raw_records = [item for item in data.get("records", []) if isinstance(item, dict)]
            datasets = [item for item in data.get("datasets", []) if isinstance(item, dict)]
        else:
            raise ValueError("JSON 根節點必須是資料清單或包含 records 的物件。")
    elif suffix == ".csv":
        reader = csv.DictReader(io.StringIO(text))
        if not reader.fieldnames:
            raise ValueError("CSV 缺少標題列。")
        header_map = {}
        aliases = {alias.casefold(): key for key, values in FIELD_ALIASES.items() for alias in values}
        for header in reader.fieldnames:
            header_map[header] = aliases.get(str(header or "").strip().casefold(), str(header or "").strip())
        for row in reader:
            raw_records.append({header_map.get(key, key): value for key, value in row.items() if key is not None})
    else:
        raise ValueError("檔案格式不支援，請上傳 Tool 04 匯出的 .json 或 .csv。")

    metadata = {
        str(item.get("id") or ""): item
        for item in datasets
        if item.get("id")
    }
    records = []
    for raw in raw_records:
        normalized = _normalize_record(raw, metadata)
        if normalized:
            records.append(normalized)

    if not records:
        raise ValueError("沒有找到可使用的詞彙或語法資料。請確認檔案來自 Tool 04，且包含 term/type 欄位。")

    return records, datasets
