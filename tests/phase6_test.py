from __future__ import annotations

import ast
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]


class ProjectStructureTests(unittest.TestCase):
    def test_eight_tools_are_listed(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        soup = BeautifulSoup(html, "html.parser")
        cards = soup.select(".tool-card")
        self.assertEqual(len(cards), 10)

    def test_local_html_assets_exist(self):
        pages = [ROOT / "index.html", *ROOT.glob("tools/*/index.html")]
        for page in pages:
            soup = BeautifulSoup(page.read_text(encoding="utf-8"), "html.parser")
            for tag, attr in (("script", "src"), ("link", "href")):
                for node in soup.find_all(tag):
                    ref = node.get(attr)
                    if not ref or ref.startswith(("http://", "https://", "//", "#", "data:")):
                        continue
                    path = (page.parent / ref.split("#", 1)[0]).resolve()
                    self.assertTrue(path.exists(), f"Missing local asset {ref} referenced by {page.relative_to(ROOT)}")

    def test_all_five_html_tools_have_generator_controls(self):
        tool_ids = {"01", "02", "03", "05"}
        pages = list(ROOT.glob("tools/*/index.html"))
        found = set()
        for page in pages:
            soup = BeautifulSoup(page.read_text(encoding="utf-8"), "html.parser")
            main = soup.select_one("main[data-tool]")
            if not main:
                continue
            tool_id = main.get("data-tool")
            if tool_id in tool_ids:
                found.add(tool_id)
                self.assertIsNotNone(soup.select_one("form#generatorForm"), page)
                self.assertIsNotNone(soup.select_one("textarea#result"), page)
                self.assertIsNotNone(soup.select_one("button#copyResult"), page)
                self.assertIsNotNone(soup.select_one("button#downloadResult"), page)
        self.assertEqual(found, tool_ids)

    def test_material_database_has_copy_import_export_and_quality_controls(self):
        html = (ROOT / "tools/material-database/index.html").read_text(encoding="utf-8")
        for marker in ["copySelected", "importCsv", "exportJson", "exportAll", "qualityCheck", "runCoverage"]:
            self.assertIn(marker, html)
        self.assertIn("請先輸入至少一個生詞", html)
        self.assertIn("CSV 的雙引號沒有成對", html)

    def test_python_tools_have_inputs_copyable_output_download_and_empty_input_handling(self):
        expected = [
            "tools/character-analyzer/app.py",
            "tools/listening-generator/app.py",
            "tools/sentence-diagnosis/app.py",
        ]
        for relative in expected:
            source = (ROOT / relative).read_text(encoding="utf-8")
            self.assertTrue("st.text_input" in source or "st.text_area" in source, relative)
            self.assertIn("st.code(", source, f"copyable output missing in {relative}")
            self.assertIn("st.download_button(", source, f"download missing in {relative}")
            self.assertIn("st.error(", source, f"error state missing in {relative}")

    def test_inline_javascript_is_syntactically_valid(self):
        pages = [ROOT / "index.html", *ROOT.glob("tools/*/index.html")]
        for page in pages:
            soup = BeautifulSoup(page.read_text(encoding="utf-8"), "html.parser")
            for index, script in enumerate(soup.find_all("script")):
                if script.get("src") or not script.string and not script.get_text(strip=True):
                    continue
                with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tmp:
                    tmp.write(script.string or script.get_text())
                    temp_path = Path(tmp.name)
                try:
                    result = subprocess.run(["node", "--check", str(temp_path)], capture_output=True, text=True)
                    self.assertEqual(result.returncode, 0, f"{page.relative_to(ROOT)} inline script {index}: {result.stderr}")
                finally:
                    temp_path.unlink(missing_ok=True)


class PromptGeneratorTests(unittest.TestCase):
    def test_generator_copy_download_and_empty_output_handlers(self):
        import os
        harness = ROOT / "tests/generator-actions.test.js"
        source = ROOT / "js/tool-app.js"
        for tool_id in ("01", "02", "03", "05"):
            env = dict(os.environ, TOOL_ID=tool_id)
            result = subprocess.run(["node", str(harness), str(source)], capture_output=True, text=True, cwd=ROOT, env=env)
            self.assertEqual(result.returncode, 0, f"Tool {tool_id}: {result.stderr}")

    def test_generator_outputs_for_tools_01_02_03_05(self):
        source = (ROOT / "js/tool-app.js").read_text(encoding="utf-8")
        pre_event = source.split("form.addEventListener('submit'", 1)[0]
        harness = pre_event + "\nglobalThis.__api = { makePrompt };\n"
        js = r'''
const vm = require('vm');
const fs = require('fs');
const src = fs.readFileSync(process.argv[1], 'utf8');
const doc = {
  querySelector: () => ({ dataset: { tool: '01' } }),
  getElementById: () => ({ addEventListener: () => {}, value: '', scrollTop: 0 })
};
const ctx = { document: doc, console, Blob, URL, setTimeout, alert: () => {}, navigator: {} };
vm.createContext(ctx);
vm.runInContext(src, ctx);
const data = (obj) => ({ get: (key) => obj[key] ?? '' });
const cases = [
  ['01', {words:'搬家、合約', level:'TBCL 3', count:'3', source:'我正在找房子。'}],
  ['02', {grammar:'如果……就……', level:'TBCL 3', source:'如果下雨，我就在家。'}],
  ['03', {words:'搬家', kind:'情境圖', style:'Q版插畫', level:'初級', ratio:'16:9'}],
  ['05', {topic:'週末活動', scenario:'outing', level:'初級', items:'4', target:'比較與說明理由'}]
];
for (const [id, input] of cases) {
  const result = ctx.__api.makePrompt(id, data(input));
  if (typeof result !== 'string' || result.length < 100) throw new Error('Tool '+id+' produced no usable output');
  if (id === '01' && !result.includes('搬家')) throw new Error('Tool 01 missing input');
  if (id === '02' && !result.includes('如果')) throw new Error('Tool 02 missing input');
  if (id === '03' && !result.includes('Q版插畫')) throw new Error('Tool 03 missing input');
  if (id === '05' && (!result.includes('學生 A 卷') || !result.includes('學生 B 卷') || !result.includes('教師答案表'))) throw new Error('Tool 05 missing worksheet sections');
}
'''
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tmp:
            tmp.write(harness)
            harness_path = Path(tmp.name)
        try:
            result = subprocess.run(["node", "-e", js, str(harness_path)], capture_output=True, text=True, cwd=ROOT)
            self.assertEqual(result.returncode, 0, result.stderr)
        finally:
            harness_path.unlink(missing_ok=True)

    def test_tool04_csv_parser_and_quality_checker(self):
        source = (ROOT / "tools/material-database/index.html").read_text(encoding="utf-8")
        quality_start = source.index("function qualityCheck(data)")
        quality_end = source.index("function renderSearch()", quality_start)
        parse_start = source.index("function parseCSV(text)")
        parse_end = source.index('$("importCsv")', parse_start)
        snippet = source[quality_start:quality_end] + source[parse_start:parse_end]
        harness = snippet + "\nglobalThis.__api={qualityCheck,parseCSV};\n"
        js = r'''
const vm = require('vm'); const fs = require('fs');
const src=fs.readFileSync(process.argv[1],'utf8');
const ctx={document:{getElementById:()=>null}, console}; vm.createContext(ctx); vm.runInContext(src,ctx);
const good='term,type,level,source,version,meaning,example\n"帶有,逗號",詞彙,TBCL 2,NAER,2026,說明,例句';
const parsed=ctx.__api.parseCSV(good);
if(parsed.length!==1 || parsed[0].term!=='帶有,逗號') throw new Error('Quoted CSV parsing failed');
const valid=ctx.__api.qualityCheck([{term:'學習',type:'詞彙',level:'TBCL 2',source:'NAER',version:'2026',meaning:'學習',example:'我學習中文。'}]);
if(valid.errors.length!==0 || valid.warnings.length!==0) throw new Error('Valid record rejected');
const invalid=ctx.__api.qualityCheck([{term:'',type:'錯誤',level:'TBCL 9'},{term:'重複',type:'詞彙',level:'TBCL 1'},{term:'重複',type:'詞彙',level:'TBCL 1'}]);
if(invalid.errors.length<4) throw new Error('Invalid data was not detected');
let threw=false; try{ctx.__api.parseCSV('term,type\n"broken,詞彙');}catch(e){threw=true;}
if(!threw) throw new Error('Malformed CSV was not rejected');
'''
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tmp:
            tmp.write(harness)
            harness_path = Path(tmp.name)
        try:
            result = subprocess.run(["node", "-e", js, str(harness_path)], capture_output=True, text=True, cwd=ROOT)
            self.assertEqual(result.returncode, 0, result.stderr)
        finally:
            harness_path.unlink(missing_ok=True)


class PythonLogicTests(unittest.TestCase):
    def _load_function(self, relative: str, function_name: str, globals_: dict):
        path = ROOT / relative
        tree = ast.parse(path.read_text(encoding="utf-8"))
        node = next(item for item in tree.body if isinstance(item, ast.FunctionDef) and item.name == function_name)
        module = ast.Module(body=[node], type_ignores=[])
        exec(compile(module, str(path), "exec"), globals_)
        return globals_[function_name]

    def test_listening_sentence_split(self):
        fn = self._load_function("tools/listening-generator/app.py", "sentences_from", {"re": re})
        self.assertEqual(fn("你好。今天下雨！你去哪裡？"), ["你好。", "今天下雨！", "你去哪裡？"])
        self.assertEqual(fn("   "), [])

    def test_listening_question_generation_modes_and_empty_script(self):
        namespace = {"re": re}
        self._load_function("tools/listening-generator/app.py", "sentences_from", namespace)
        fn = self._load_function("tools/listening-generator/app.py", "generate_questions", namespace)
        mixed = fn("今天星期六。我要去圖書館。", "混合題型", 3)
        self.assertEqual(len(mixed), 3)
        self.assertIn("A.", mixed[0])
        self.assertIn("是／否", mixed[1])
        self.assertIn("請說明", mixed[2])
        self.assertEqual(fn("   ", "選擇題", 5), [])

    def test_sentence_diagnosis_respects_focus(self):
        fn = self._load_function("tools/sentence-diagnosis/app.py", "analyze", {"re": re})
        sentence = "我昨天去學校了圖書館。"
        self.assertIn("語序線索", [x[0] for x in fn(sentence, ["語序"])])
        self.assertIn("未發現所選規則可辨識的明顯線索", [x[0] for x in fn(sentence, ["量詞"])])
        self.assertIn("量詞搭配線索", [x[0] for x in fn("我想買一個水。", ["量詞"])])
        self.assertIn("程度副詞搭配線索", [x[0] for x in fn("這部電影非常很好看。", ["詞語搭配"])])

    def test_python_apps_compile(self):
        files = list(ROOT.glob("tools/*/app.py"))
        self.assertEqual(len(files), 3)
        for path in files:
            compile(path.read_text(encoding="utf-8"), str(path), "exec")


if __name__ == "__main__":
    unittest.main(verbosity=2)


class FakeContainer:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class FakeSessionState(dict):
    pass


class FakeStreamlit:
    """Small test double for exercising app logic without a Streamlit server."""
    def __init__(self, inputs=None):
        self.inputs = inputs or {}
        self.session_state = FakeSessionState()
        self.codes = []
        self.downloads = {}
        self.errors = []
        self.warnings = []
        self.successes = []

    def set_page_config(self, **kwargs): pass
    def title(self, *args, **kwargs): pass
    def caption(self, *args, **kwargs): pass
    def info(self, *args, **kwargs): pass
    def subheader(self, *args, **kwargs): pass
    def divider(self, *args, **kwargs): pass
    def markdown(self, *args, **kwargs): pass
    def write(self, *args, **kwargs): pass
    def metric(self, *args, **kwargs): pass
    def file_uploader(self, label, **kwargs): return self.inputs.get(label)
    def expander(self, *args, **kwargs): return FakeContainer()
    def container(self, *args, **kwargs): return FakeContainer()

    def tabs(self, labels):
        return [FakeContainer() for _ in labels]

    def columns(self, count):
        if isinstance(count, int):
            return [self for _ in range(count)]
        return [FakeContainer() for _ in count]

    def form(self, *args, **kwargs):
        return FakeContainer()

    def text_input(self, label, value="", **kwargs):
        return self.inputs.get(label, value)

    def text_area(self, label, value="", key=None, **kwargs):
        result = self.inputs.get(label, self.session_state.get(key, value))
        if key:
            self.session_state[key] = result
        return result

    def selectbox(self, label, options, **kwargs):
        return self.inputs.get(label, options[0])

    def multiselect(self, label, options, default=None, **kwargs):
        return self.inputs.get(label, default or [])

    def slider(self, label, min_value, max_value, value, **kwargs):
        return self.inputs.get(label, value)

    def radio(self, label, options, **kwargs):
        return self.inputs.get(label, options[0])

    def button(self, label, **kwargs):
        return self.inputs.get(label, False)

    def form_submit_button(self, label, **kwargs):
        return self.inputs.get(label, True)

    def code(self, body, **kwargs):
        self.codes.append(str(body))

    def download_button(self, label, data, **kwargs):
        self.downloads[label] = data

    def error(self, message): self.errors.append(str(message))
    def warning(self, message): self.warnings.append(str(message))
    def success(self, message): self.successes.append(str(message))


class StreamlitAppSmokeTests(unittest.TestCase):
    def _run_app(self, relative, inputs):
        import runpy
        import sys
        fake = FakeStreamlit(inputs)
        old = sys.modules.get("streamlit")
        sys.modules["streamlit"] = fake
        try:
            runpy.run_path(str(ROOT / relative), run_name="__main__")
        finally:
            if old is None:
                sys.modules.pop("streamlit", None)
            else:
                sys.modules["streamlit"] = old
        return fake

    def test_tool06_input_copyable_output_download_and_empty_input_error(self):
        app = self._run_app("tools/character-analyzer/app.py", {
            "輸入一個漢字": "清", "教師可補充／修正部件（選填）": "氵＋青",
            "自訂形近字（用頓號分隔）": "清、晴", "選擇答案": "晴", "檢查答案": True,
        })
        self.assertTrue(any("部件提示：氵＋青" in code for code in app.codes))
        self.assertIn("下載單字觀察紀錄", app.downloads)
        self.assertTrue(app.successes)

        empty = self._run_app("tools/character-analyzer/app.py", {"輸入一個漢字": ""})
        self.assertIn("請輸入一個漢字。", empty.warnings)

    def test_tool07_generate_copyable_download_and_empty_source_error(self):
        app = self._run_app("tools/listening-generator/app.py", {
            "課文／情境資料": "今天星期六。我要去圖書館。",
            "題型": "混合題型", "題目數量": 3,
        })
        self.assertTrue(app.successes)
        self.assertIn("下載聽力教材 TXT", app.downloads)
        self.assertTrue(any("A." in code and "是／否" in code and "請說明" in code for code in app.codes))

        empty = self._run_app("tools/listening-generator/app.py", {"課文／情境資料": ""})
        self.assertIn("請先貼上課文或輸入情境資料。", empty.errors)
        self.assertNotIn("下載聽力教材 TXT", empty.downloads)

    def test_tool08_diagnosis_copyable_download_and_empty_sentence_error(self):
        app = self._run_app("tools/sentence-diagnosis/app.py", {
            "輸入學生句子": "我昨天去學校了圖書館。",
            "希望檢查的面向": ["語序"],
        })
        self.assertIn("下載診斷紀錄 TXT", app.downloads)
        self.assertTrue(any("語序線索" in code for code in app.codes))

        empty = self._run_app("tools/sentence-diagnosis/app.py", {"輸入學生句子": ""})
        self.assertTrue(any("請先輸入一個句子" in error for error in empty.errors))
        self.assertNotIn("下載診斷紀錄 TXT", empty.downloads)
