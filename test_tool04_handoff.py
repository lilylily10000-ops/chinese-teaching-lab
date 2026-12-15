import io
import json
import unittest

from tools.shared.material_import import parse_material_file


class FakeUpload:
    def __init__(self, name, payload):
        self.name = name
        self._payload = payload if isinstance(payload, bytes) else payload.encode("utf-8")

    def getvalue(self):
        return self._payload


class Tool04HandoffTests(unittest.TestCase):
    def test_parses_tool04_json_backup_and_resolves_dataset_metadata(self):
        payload = {
            "schemaVersion": 2,
            "datasets": [{"id": "wordlist-2026", "source": "國家教育研究院", "version": "TBCL 2026"}],
            "records": [
                {"term": "搬家", "type": "詞彙", "level": "TBCL 3", "datasetId": "wordlist-2026", "meaning": "搬到新地方居住。"},
                {"term": "如果……就……", "type": "語法", "level": "TBCL 3", "datasetId": "wordlist-2026"},
            ],
        }
        records, datasets = parse_material_file(FakeUpload("tool04-export.json", json.dumps(payload)))
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0]["source"], "國家教育研究院")
        self.assertEqual(records[0]["version"], "TBCL 2026")
        self.assertEqual(records[1]["type"], "語法")
        self.assertEqual(len(datasets), 1)

    def test_parses_tool04_csv_export_with_bom_and_quoted_commas(self):
        csv_text = "\ufeffterm,type,level,meaning,example,source,version\n\"合約\",詞彙,TBCL 4,\"雙方訂立的文件，含逗號\",\"請先看合約。\",國教院,2026"
        records, datasets = parse_material_file(FakeUpload("tool04-export.csv", csv_text))
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["term"], "合約")
        self.assertIn("含逗號", records[0]["meaning"])
        self.assertEqual(records[0]["type"], "詞彙")
        self.assertEqual(datasets, [])

    def test_rejects_empty_and_unsupported_files(self):
        with self.assertRaisesRegex(ValueError, "空的"):
            parse_material_file(FakeUpload("empty.json", b""))
        with self.assertRaisesRegex(ValueError, "不支援"):
            parse_material_file(FakeUpload("materials.xlsx", b"not an xlsx"))
    
    def test_rejects_json_without_usable_records(self):
        with self.assertRaisesRegex(ValueError, "沒有找到"):
            parse_material_file(FakeUpload("bad.json", json.dumps({"records": [{"term": "", "type": "未知"}]})))


if __name__ == "__main__":
    unittest.main(verbosity=2)
