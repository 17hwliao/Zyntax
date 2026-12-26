import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills/personal-frontend"
SCRIPT = SKILL / "scripts/check_visual_gate.py"
SPEC = importlib.util.spec_from_file_location("visual_gate", SCRIPT)
gate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gate)

CSS = """
:root { --pf-ground:#000; --pf-surface:#111; --pf-primary:red; --pf-text:white;
        --pf-border:#444; --pf-focus:orange; }
.pf-button--primary, .pf-button--secondary, .pf-button--ghost,
.pf-button--danger, .pf-icon-button { padding:1rem }
button:hover, button:active, button:focus-visible,
button[aria-disabled="true"] { outline:1px solid red }
.pf-route-mask { display:grid }
@media(prefers-reduced-motion:reduce) { button { transition:none } }
"""
JS = """
main.inert = true;
const controller = new AbortController();
if (soundEnabled && !document.hidden && now - lastHover >= 90) new AudioContext();
"""


class VisualGateTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="zyntax-visual-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def scan(self, css=CSS, js=JS, extra="", single=False):
        (self.root / "style.css").write_bytes(css.encode())
        (self.root / "view.tsx").write_bytes((js + extra).encode())
        return {row["check_id"]: row["status"] for row in gate.check(self.root, single_view=single)}

    def test_pop_zine_gate_and_shared_scripts(self):
        assets = SKILL / "assets"
        root = assets / "starter-pop-zine"
        results = gate.check(root, assets / "tokens-pop-zine.css")
        self.assertEqual([item["status"] for item in results], ["pass"] * 5, results)
        html = (root / "index.html").read_text(encoding="utf-8")
        for script in ("folded-frame.js", "route-transition.js"):
            self.assertIn(f'src="../starter/{script}"', html)
        self.assertNotIn("unsafe-inline", html)
        source = (assets / "starter/folded-frame.js").read_text(encoding="utf-8")
        self.assertEqual(source.count("new ResizeObserver("), 1)
        for part in ("window.PersonalFrontendFold", "requestAnimationFrame(",
                     "cancelAnimationFrame(", "getBoundingClientRect(", "observer.disconnect()",
                     "bubble-left", "bubble-right", "panel", "ribbon"):
            self.assertIn(part, source)
        self.assertNotIn('preserveAspectRatio="none"', source)
        self.assertNotIn("innerHTML", source)

    @unittest.skipUnless(shutil.which("node"), "optional JavaScript syntax checker")
    def test_native_javascript_syntax(self):
        for path in ("starter/folded-frame.js", "starter-pop-zine/pop-zine.js"):
            with self.subTest(path=path):
                subprocess.run(["node", "--check", SKILL / "assets" / path], check=True, timeout=15)

    def test_starter_json(self):
        for token_file in ("assets/tokens.css", "assets/tokens-pop-zine.css"):
            with self.subTest(tokens=token_file):
                result = subprocess.run([sys.executable, "-B", SCRIPT, "--target", SKILL / "assets/starter",
                                         "--tokens", SKILL / token_file, "--json"],
                                        capture_output=True, timeout=15)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual([c["status"] for c in json.loads(result.stdout)], ["pass"] * 5)

    def test_five_gates_and_single_view(self):
        self.assertEqual(list(self.scan().values()), ["pass"] * 5)
        result = self.scan(js="", single=True)
        self.assertEqual(result["pixel-transition"], "na")
        self.assertEqual(result["button-sound"], "fail")
        self.assertEqual(list(result.values()).count("na"), 1)

    def test_each_missing_feature(self):
        for name, features in {
            "semantic-tokens": ["--pf-" + t for t in gate.TOKENS],
            "five-buttons": ["--primary,", "--secondary,", "--ghost,", "--danger,",
                             "pf-icon-button", ":hover", ":active", "aria-disabled"],
            "pixel-transition": ["pf-route-mask", "prefers-reduced-motion", "inert", "AbortController"],
            "button-sound": ["soundEnabled", "document.hidden", "90", "AudioContext"],
        }.items():
            for feature in features:
                with self.subTest(feature=feature):
                    result = self.scan(CSS.replace(feature, "unused"), JS.replace(feature, "unused"))
                    self.assertEqual([k for k, v in result.items() if v == "fail"], [name])
        result = self.scan(CSS.replace(":focus-visible", ":focus"))
        self.assertEqual(result["semantic-tokens"], "fail")
        self.assertEqual(result["five-buttons"], "fail")
        hidden = self.scan(CSS.replace("outline:1px solid red", "outline:none"))
        self.assertEqual(hidden["semantic-tokens"], "fail")

    def test_unsafe_sinks_and_independent_links(self):
        safe = '<a rel="noreferrer noopener" target="_blank">ok</a>'
        for bad in ("x.innerHTML = data", "x.outerHTML+=data", "<div v-html='x'>",
                    "<div dangerouslySetInnerHTML={{__html:x}} />",
                    "<a target='_blank' rel='noopener'>", '<a TARGET=_blank rel="noreferrer">',
                    '<a target={"_blank"}\n rel="noopeners noreferrer">'):
            with self.subTest(bad=bad):
                self.assertEqual(self.scan(extra=safe + bad)["surface-hygiene"], "fail")
        self.assertEqual(self.scan(extra=safe + "/* el.innerHTML = x */")["surface-hygiene"], "pass")

    def test_ignore_build_and_comment_only_evidence(self):
        (self.root / "node_modules").mkdir()
        (self.root / "node_modules/lib.js").write_bytes(b"el.innerHTML = x")
        self.assertEqual(self.scan(js="/*" + JS + "*/")["surface-hygiene"], "pass")
        self.assertEqual(self.scan(js="// new AudioContext()")["button-sound"], "fail")

    def test_template_literals_and_hover_throttle_variants(self):
        tpl = "const note = `path // keep`; x.innerHTML = data;"
        self.assertEqual(self.scan(extra=tpl)["surface-hygiene"], "fail")
        for expr in (
            "if (soundEnabled && !document.hidden && now - lastHover >= 100) new AudioContext();",
            "const HOVER_COOLDOWN_MS = 120; if (soundEnabled && !document.hidden) new AudioContext();",
            "const play = throttle(onHover, 120); if (soundEnabled && !document.hidden) new AudioContext();",
        ):
            with self.subTest(expr=expr):
                self.assertEqual(self.scan(js=expr, single=True)["button-sound"], "pass")

    def test_cli_fails_missing_inputs_or_empty_directory(self):
        for args in ([], ["--tokens", self.root / "absent.css"]):
            proc = subprocess.run([sys.executable, "-B", SCRIPT, "--target", self.root, *args],
                                  capture_output=True, timeout=10)
            self.assertEqual(proc.returncode, 1)
            self.assertNotIn(b"Traceback", proc.stderr)
