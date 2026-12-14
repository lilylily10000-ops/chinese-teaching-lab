import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_HTML = ROOT / "tools" / "material-database" / "index.html"
IMPORTER_JS = ROOT / "tools" / "material-database" / "tbcl-import.js"
INTEGRATION_JS = ROOT / "js" / "integration.js"
MANIFEST = ROOT / "data" / "tbcl-dataset-manifest.json"


class Phase7DatabaseTests(unittest.TestCase):
    def test_schema_and_source_manifest_are_valid_json(self):
        schema = json.loads((ROOT / "data" / "record-schema.json").read_text(encoding="utf-8"))
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(schema["title"], "Chinese Teaching Lab TBCL Record")
        self.assertEqual(manifest["status"], "official-data-imported")
        self.assertEqual(len(manifest["datasets"]), 2)
        self.assertTrue(all(x["status"] == "imported-and-verified" for x in manifest["datasets"]))

    def test_tool04_accepts_official_workbook_formats(self):
        html = DB_HTML.read_text(encoding="utf-8")
        self.assertIn(".xlsx,.xls,.ods,.csv", html)
        self.assertIn("normalizeWorkbook", html)
        self.assertIn("ctl_material_dataset_v2", html)
        self.assertIn("official-dataset.json", html)
        self.assertIn("relatedTerms", html)

    def test_tool01_and_02_read_schema_v2_with_legacy_fallback(self):
        js = INTEGRATION_JS.read_text(encoding="utf-8")
        self.assertIn("ctl_material_dataset_v2", js)
        self.assertIn("ctl_material_dataset_v1", js)
        self.assertIn("official-dataset.json", js)

    def test_official_source_data_counts_and_traceability(self):
        payload = json.loads((ROOT / "data" / "official-dataset.json").read_text(encoding="utf-8"))
        self.assertEqual(len(payload["records"]), 14005)
        by_id = {d["id"]: d for d in payload["datasets"]}
        self.assertEqual(by_id["naer-tbcl-wordlist-2026-revised"]["mainWordCount"], 13290)
        self.assertEqual(by_id["naer-tbcl-wordlist-2026-revised"]["appendixAffixoidCount"], 73)
        self.assertEqual(by_id["naer-tbcl-wordlist-2026-revised"]["appendixExtendedWordCount"], 146)
        self.assertEqual(by_id["naer-tbcl-grammar-points-1120104"]["recordCount"], 496)
        self.assertTrue(all(r.get("sourceSheet") and r.get("sourceRow") and r.get("originalCells") for r in payload["records"]))
        v_down = [r for r in payload["records"] if r["type"] == "語法" and r["term"] == "V下"]
        self.assertEqual({r["level"] for r in v_down}, {"TBCL 3", "TBCL 4*"})
        self.assertEqual(payload["quality"]["errors"], 0)
        self.assertEqual(payload["quality"]["warnings"], 0)

    def test_importer_javascript_syntax(self):
        subprocess.run(["node", "--check", str(IMPORTER_JS)], check=True, capture_output=True, text=True)

    def test_main_html_inline_script_syntax(self):
        html = DB_HTML.read_text(encoding="utf-8")
        scripts = re.findall(r"<script>(.*?)</script>", html, flags=re.S)
        self.assertTrue(scripts)
        for script in scripts:
            with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as f:
                f.write(script)
                tmp = f.name
            try:
                subprocess.run(["node", "--check", tmp], check=True, capture_output=True, text=True)
            finally:
                Path(tmp).unlink(missing_ok=True)

    def test_normalizer_keeps_original_source_row_and_appends(self):
        code = r'''
const assert = require('node:assert/strict');
require(process.argv[2]);
const I = globalThis.TBCLImporter;
const wb = {SheetNames:['主詞表','附錄一類詞綴參考表'],Sheets:{'主詞表':{},'附錄一類詞綴參考表':{}}};
const rows = {
 '主詞表':[
  ['TBCL 2026 revised'],
  ['詞語','級別','注音','拼音','參考詞（異形詞）'],
  ['學校','第1級','ㄒㄩㄝˊ ㄒㄧㄠˋ','xué xiào','校園'],
  ['學生','','ㄒㄩㄝˊ ㄕㄥ','xué shēng','']
 ],
 '附錄一類詞綴參考表':[
  ['序號','類詞綴','等級','說明','相關詞彙'],
  ['1','～店','基礎 第3級','表示商店類型','書店、咖啡店']
 ]
};
const parsed = I.normalizeWorkbook(wb, {
 filename:'TBCL華語文詞表2026修訂版.xlsx',
 sheetToRows: sheet => rows[sheet === wb.Sheets['主詞表'] ? '主詞表' : '附錄一類詞綴參考表']
});
assert.equal(parsed.kind, 'wordlist');
assert.equal(parsed.records.length, 3);
assert.equal(parsed.records[0].level, 'TBCL 1');
assert.equal(parsed.records[1].level, 'TBCL 1');
assert.equal(parsed.records[2].category, '附錄一：類詞綴參考表');
assert.equal(parsed.records[2].meaning, '表示商店類型');
assert.equal(parsed.records[2].relatedTerms, '書店、咖啡店');
assert.equal(parsed.records[0].sourceSheet, '主詞表');
assert.equal(parsed.records[0].sourceRow, 3);
assert.equal(parsed.records[0].originalRow['詞語'], '學校');
assert.equal(I.normalizeLevel('第1*級'), 'TBCL 1*');
const grammarWb = {SheetNames:['語法點表'],Sheets:{'語法點表':{}}};
const grammarRows = {'語法點表':[
 ['序號','語法點名稱','等別','級別','語法點例句'],
 ['1','繫動詞','基礎','第1級','我是學生。'],
 ['2','V了1','基礎','第2級','我昨天買了書。']
]};
const grammar = I.normalizeWorkbook(grammarWb, {
 filename:'臺灣華語文能力基準語法點表_112-01-04.xlsx',
 sheetToRows: () => grammarRows['語法點表']
});
assert.equal(grammar.kind, 'grammar');
assert.equal(grammar.records.length, 2);
assert.equal(grammar.records[0].type, '語法');
assert.equal(grammar.records[0].example, '我是學生。');
console.log('phase7 workbook normalization tests passed');
'''
        with tempfile.NamedTemporaryFile("w", suffix=".cjs", encoding="utf-8", delete=False) as f:
            f.write(code)
            tmp = f.name
        try:
            subprocess.run(["node", tmp, str(IMPORTER_JS)], check=True, capture_output=True, text=True)
        finally:
            Path(tmp).unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
