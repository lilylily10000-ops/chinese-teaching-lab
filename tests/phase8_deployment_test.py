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

    def test_homepage_streamlit_links_route_to_config_or_guide(self):
        page = (ROOT / "index.html").read_text(encoding="utf-8")
        js = (ROOT / "js/deployment-links.js").read_text(encoding="utf-8")
        for key in ("characterAnalyzer", "listeningGenerator", "sentenceDiagnosis"):
            self.assertIn(f'data-streamlit-app="{key}"', page)
            self.assertIn(f'{key}: ""', js)
        self.assertNotIn('href="tools/character-analyzer/README.txt"', page)
        self.assertNotIn('href="tools/listening-generator/README.txt"', page)
        self.assertNotIn('href="tools/sentence-diagnosis/README.txt"', page)
        self.assertIn('deployment.html#', js)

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
