"""Exercise the RC1 test bindings without a FreeCAD process or document."""

import ast
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import rc1_headless as suite  # noqa: E402
from tools.freecad_bridge import transition_migration  # noqa: E402


def assertions(source):
    return [
        ast.dump(node) for node in ast.walk(ast.parse(source)) if isinstance(node, ast.Assert)
    ]


class ReviewedSources(unittest.TestCase):
    def test_reviewed_sources(self):
        pin = json.loads((ROOT / "tools/development_addon/rc1_candidate.json").read_bytes())
        self.assertEqual(pin["manifest_sha256"], suite.RC1)
        self.assertEqual(
            list(suite.CASES), ["detection", "assessment", "migration", "persistence"]
        )
        for case, count in zip(suite.CASES, (25, 12, 44, 83), strict=True):
            name, _, marker = suite.CASES[case]
            original = (ROOT / "tests" / name).read_bytes()
            bound = suite._bind(case, ROOT / "tests")
            self.assertEqual(len(assertions(bound)), count)
            self.assertIn(marker.encode(), bound)
            before, after = assertions(original), assertions(bound)
            if case == "persistence":
                changes = [(a, b) for a, b in zip(before, after, strict=True) if a != b]
                self.assertEqual(len(changes), 1)
                self.assertIn("matched_profile_id", changes[0][0])
                self.assertIn(suite.PROFILE, changes[0][1])
            else:
                self.assertEqual(before, after)


class GuiMigration(unittest.TestCase):
    def test_host_binding_and_restoration(self):
        host = sys.modules["__main__"]
        gui = SimpleNamespace(ActiveDocument=None)
        app = SimpleNamespace(GuiUp=True)
        modules = {"FreeCAD": app, "FreeCADGui": gui}
        with TemporaryDirectory() as tmp, patch.dict(sys.modules, modules):
            fixture = Path(tmp) / "migration.py"
            # FreeCAD evaluates document callbacks in the current __main__.
            callback = (
                "import __main__\n"
                "exec('Gui.ActiveDocument = 1', vars(__main__))\n"
            )
            fixture.write_text(callback)
            result = transition_migration.run_gui_migration(fixture)
            self.assertIs(result["Gui"], gui)
            self.assertEqual(result["__name__"], "__main__")
            self.assertEqual(result["__file__"], str(fixture))
            self.assertEqual(gui.ActiveDocument, 1)
            self.assertIs(sys.modules["__main__"], host)

            fixture.write_text(callback + "raise AssertionError('fixture')\n")
            with self.assertRaisesRegex(AssertionError, "fixture"):
                transition_migration.run_gui_migration(fixture)
            self.assertIs(sys.modules["__main__"], host)

            app.GuiUp = False
            with self.assertRaisesRegex(RuntimeError, "GUI is required"):
                transition_migration.run_gui_migration(fixture)


class Binding(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.profile = self.root / "inputs"
        self.fixture = self.root / "fixture"
        self.fixture.write_bytes(b"synthetic input")
        self.fixture.chmod(0o400)
        self.install = self.root / "installed"
        self.install.mkdir()
        self.file = self.install / "payload"
        self.file.write_bytes(b"expected")
        manifest = json.dumps(
            {"files": {"payload": {"sha256": sha256(b"expected").hexdigest()}}}
        )
        (self.install / suite.MANIFEST).write_text(manifest)
        self.enterContext(
            patch.multiple(
                suite,
                B14=sha256(self.fixture.read_bytes()).hexdigest(),
                RC1=sha256(manifest.encode()).hexdigest(),
            )
        )

    def stage(self):
        suite.stage(self.install, self.fixture, self.profile)

    def test_reject_before_staging(self):
        with self.assertRaises(ValueError):
            suite.stage(self.install, self.file, self.profile)
        self.file.write_bytes(b"damaged")
        with self.assertRaises(ValueError):
            self.stage()
        self.assertFalse(self.profile.exists())
        name = suite.CASES["migration"][0]
        (self.root / name).write_bytes((ROOT / "tests" / name).read_bytes() + b"\n")
        with self.assertRaises(ValueError):
            suite._bind("migration", self.root)

    def test_staging(self):
        self.stage()
        with self.assertRaises(FileExistsError):
            self.stage()
        fixture = self.profile / suite.FIXTURE
        self.assertEqual(fixture.stat().st_mode & 0o777, 0o400)
        self.assertEqual(fixture.read_bytes(), self.fixture.read_bytes())
        driver = self.profile / "tests" / suite.CASES["migration"][0]
        self.assertIn("shutil.copyfile(B14_FIXTURE_PATH, b14_source)", driver.read_text())
        source = shutil.copyfile(fixture, self.root / "source")
        target = shutil.copy2(source, self.root / "target")
        target.write_bytes(b"saved copy")
        self.assertEqual(fixture.read_bytes(), b"synthetic input")

    def test_driver_output_and_path(self):
        path = self.root / "probe.py"
        original = sys.path[:]
        for count in (0, 1, 2):
            path.write_text('import sys\nsys.path.append("leak")\n' + 'print("OK")\n' * count)
            with redirect_stdout(StringIO()):
                if count == 1:
                    suite._run_case(path, "OK")
                else:
                    with self.assertRaises(RuntimeError):
                        suite._run_case(path, "OK")
            self.assertEqual(sys.path, original)

    def test_sequence_and_stop(self):
        self.stage()
        addon = self.profile / suite.ADDON
        documents = {}
        app = SimpleNamespace(GuiUp=False, listDocuments=documents.copy)
        evaluation = {"status": "qualified", "matched_profile_id": suite.PROFILE}
        qualification = {"compatibility_evaluation": evaluation}
        adapter = SimpleNamespace(_write_transition_payload=object())
        package = SimpleNamespace(api=object(), bootstrap=object(), __file__=addon / "payload")
        host = SimpleNamespace(transition_state=adapter, __file__=addon / "payload")
        modules = {"tracktemplate": package, "tracktemplate.adapters.freecad": host}
        calls = []

        def driver(path, marker):
            calls.append((path.name, marker))
            if len(calls) == 2 and leak:
                documents["unexpected"] = object()
            return dict(
                ROOT=addon,
                App=app,
                api=package.api,
                bootstrap=package.bootstrap,
                qualification=qualification,
                store=SimpleNamespace(qualified_profile_id=suite.PROFILE),
            )

        with (
            patch.dict(sys.modules, modules),
            patch.object(suite, "_run_case", driver),
            redirect_stdout(StringIO()),
        ):
            leak = False
            result = suite.run_checks(self.profile, app, qualification)
            self.assertEqual(result, list(suite.CASES))
            self.assertEqual(
                calls, [(name, marker) for name, _, marker in suite.CASES.values()]
            )
            calls.clear()
            leak = True
            with self.assertRaisesRegex(RuntimeError, "after assessment"):
                suite.run_checks(self.profile, app, qualification)
            self.assertEqual(len(calls), 2)
            documents.clear()
            package.__file__ = self.file
            with self.assertRaisesRegex(RuntimeError, "module origin"):
                suite.run_checks(self.profile, app, qualification)
            evaluation["matched_profile_id"] = "checkout"
            with self.assertRaisesRegex(RuntimeError, "RC1 Addon host"):
                suite.run_checks(self.profile, app, qualification)
            self.assertEqual(len(calls), 2)


if __name__ == "__main__":
    unittest.main()
