import ast
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Phase8DeploymentTests(unittest.TestCase):
    def test_pages_workflow_uses_pages_artifact_and_restricted_static_build(self):
        workflow = (ROOT / ".github/workflows/pages.yml").read_text(encoding="utf-8")
        self.assertIn("actions/configure-pages@v5", workflow)
        self.assertIn("actions/upload-pages-artifact@v3", workflow)
        self.assertIn("actions/deploy-pages@v4", workflow)
        self.assertIn("bash scripts/build-pages.sh", workflow)
        self.assertIn("pages: write", workflow)
        self.assertIn("id-token: write", workflow)

    def test_static_build_script_contains_required_assets(self):
        script = (ROOT / "scripts/build-pages.sh").read_text(encoding="utf-8")
        for required in ("index.html", "deployment.html", "css", "js", "tools", "data", ".nojekyll"):
            self.assertIn(required, script)
        self.assertNotIn('"$ROOT/tools" "$SITE/"', script)
        for folder in ("vocabulary-prompt", "grammar-prompt", "visual-generator", "material-database", "information-gap"):
            self.assertIn(folder, script)
        self.assertNotIn("character-analyzer", script)
        self.assertNotIn("listening-generator", script)
        self.assertNotIn("sentence-diagnosis", script)

    def test_homepage_streamlit_links_use_confirmed_live_app_urls(self):
        page = (ROOT / "index.html").read_text(encoding="utf-8")
        js = (ROOT / "js/deployment-links.js").read_text(encoding="utf-8")
        expected = {
            "characterAnalyzer": "https://chinese-teaching-lab-cu4u3bx4cqwxk2gpbzzu9p.streamlit.app/",
            "listeningGenerator": "https://chinese-teaching-lab-5it8sdked4k7yshyfmm3wc.streamlit.app/",
            "sentenceDiagnosis": "https://chinese-teaching-lab-5ux8vxvc66gcp76bdp4g7v.streamlit.app/",
        }
        for key, url in expected.items():
            self.assertIn(f'data-streamlit-app="{key}"', page)
            self.assertIn(f'{key}: "{url}"', js)
            self.assertIn(url, page + js)
        self.assertEqual(page.count('data-streamlit-app='), 3)
        self.assertNotIn('href="tools/character-analyzer/README.txt"', page)
        self.assertNotIn('href="tools/listening-generator/README.txt"', page)
        self.assertNotIn('href="tools/sentence-diagnosis/README.txt"', page)

    def test_streamlit_apps_have_entrypoints_and_local_pinned_dependencies(self):
        apps = (
            "character-analyzer",
            "listening-generator",
            "sentence-diagnosis",
        )
        for app in apps:
            folder = ROOT / "tools" / app
            entrypoint = folder / "app.py"
            requirements = folder / "requirements.txt"
            self.assertTrue(entrypoint.is_file(), app)
            self.assertTrue(requirements.is_file(), app)
            ast.parse(entrypoint.read_text(encoding="utf-8"))
            self.assertRegex(requirements.read_text(encoding="utf-8"), r"(?m)^streamlit==\d+\.\d+\.\d+$")

    def test_streamlit_tools_accept_tool04_json_and_csv_handoff(self):
        helper = (ROOT / "tools/shared/material_import.py").read_text(encoding="utf-8")
        self.assertIn("MAX_UPLOAD_BYTES", helper)
        self.assertIn("json.loads", helper)
        self.assertIn("csv.DictReader", helper)
        for app in ("character-analyzer", "listening-generator", "sentence-diagnosis"):
            source = (ROOT / "tools" / app / "app.py").read_text(encoding="utf-8")
            self.assertIn("parse_material_file", source)
            self.assertIn('type=["json", "csv"]', source)

    def test_shared_streamlit_config_and_gitignore(self):
        config = (ROOT / ".streamlit/config.toml").read_text(encoding="utf-8")
        ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("primaryColor", config)
        self.assertIn("secrets.toml", ignore)
        self.assertIn("*.xlsx", ignore)
        self.assertIn("__pycache__", ignore)

    def test_static_build_does_not_publish_python_app_directories(self):
        import subprocess
        subprocess.run(["bash", "scripts/build-pages.sh"], cwd=ROOT, check=True, capture_output=True, text=True)
        site_tools = ROOT / "_site" / "tools"
        self.assertTrue((site_tools / "vocabulary-prompt/index.html").is_file())
        self.assertTrue((site_tools / "material-database/index.html").is_file())
        for private_app in ("character-analyzer", "listening-generator", "sentence-diagnosis"):
            self.assertFalse((site_tools / private_app).exists(), private_app)

    def test_deployment_guide_mentions_all_three_entrypoints(self):
        guide = (ROOT / "deployment.html").read_text(encoding="utf-8")
        for app in ("character-analyzer", "listening-generator", "sentence-diagnosis"):
            self.assertIn(f"tools/{app}/app.py", guide)
        self.assertIn("14,005", guide)


if __name__ == "__main__":
    unittest.main(verbosity=2)
