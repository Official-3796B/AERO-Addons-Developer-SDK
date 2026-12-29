"""Tests use only entirely synthetic source and local scratch metadata."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "feature_release.py"
sys.path.insert(0, str(ROOT / "scripts"))
import feature_release as sdk


class DeveloperSDK(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.features = self.root / "contribution" / "extensions"
        self.empty = ROOT / sdk.INDEX
        self.index = self.empty

    def tearDown(self):
        self.tmp.cleanup()

    def run_sdk(self, *args, ok=True):
        result = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
        return result

    def init(self, value, kind="helper", req=(), con=()):
        path = self.features / value
        args = ["init", "--id", value, "--kind", kind, "--name", f"Fictional {value}", "--description", "Synthetic development test.", "--out", path]
        for k, values in (("--requires", req), ("--conflicts", con)):
            for item in values:
                args += [k, item]
        self.run_sdk(*args)
        return path

    def add(self, value, tag="0.1.0", prior=None, external=False, ok=True, suffix=""):
        out = self.root / f"{value}-{tag}{suffix}"
        args = ["add", "--index", prior or self.index, "--id", value, "--version", tag,
                "--source", self.features / value, "--out", out]
        if external:
            args.append("--allow-external")
        self.run_sdk(*args, ok=ok)
        if ok:
            self.index = out / sdk.INDEX
        return out

    def check(self, *args, ok=True):
        self.run_sdk("check", "--index", self.index, *args, ok=ok)

    def test_determinism_and_tree(self):
        self.init("number-window-demo")
        first = self.add("number-window-demo")
        self.check("--asset", first / "number-window-demo-0.1.0.zip", "--prior", self.empty,
                   "--verify-tree", self.root / "contribution")
        second = self.add("number-window-demo", prior=self.empty, suffix="-repeat")
        for name in (sdk.INDEX, "number-window-demo-0.1.0.zip"):
            self.assertEqual((first / name).read_bytes(), (second / name).read_bytes())
        self.assertEqual(json.loads(self.empty.read_text()), {"schema":3,"features":{}})

    def test_header_and_native_host_compilation(self):
        cxx = shutil.which("c++")
        if not cxx:
            self.skipTest("host C++ compiler not installed")
        helper = self.init("number-window-demo")
        native = self.init("sample-mean-demo", "native-additive")
        test = self.root / "test.cpp"
        test.write_text('#include "pluslib_extensions/number-window-demo/api.hpp"\n'
                        '#include "pluslib/addons/sample-mean-demo/api.hpp"\n'
                        'static_assert(pluslib_extensions::feature_number_window_demo::midpoint(2.0,6.0)==4.0);\n'
                        'int main(){return lemlib::addons::feature_sample_mean_demo::midpoint(3.0,7.0)==5.0 ? 0 : 1;}\n')
        output = self.root / "host-test"
        native_root = native / "files/overlay/sample-mean-demo"
        subprocess.run([cxx, "-std=c++17", "-Wall", "-Werror", "-Wextra", "-I", str(helper / "files/include"),
                        "-I", str(native_root / "include"), str(test),
                        str(native_root / "src/lemlib/addons/sample-mean-demo/midpoint.cpp"),
                        "-o", str(output)], check=True, capture_output=True, text=True)
        subprocess.run([str(output)], check=True)
        self.add("number-window-demo")
        self.add("sample-mean-demo")
        self.check("--verify-tree", self.root / "contribution")

    def test_native_relationships_and_selection(self):
        for value in ("sample-mean-demo", "alternate-demo"):
            self.init(value, "native-additive")
            self.add(value)
        self.init("sample-filter-demo", "native-additive", ["sample-mean-demo"], ["alternate-demo"])
        self.add("sample-filter-demo")
        self.check("--select", "sample-mean-demo:0.1.0", "--select", "sample-filter-demo:0.1.0")
        self.check("--select", "sample-filter-demo:0.1.0", ok=False)
        self.check("--select", "sample-mean-demo:0.1.0", "--select", "sample-filter-demo:0.1.0",
                   "--select", "alternate-demo:0.1.0", ok=False)
        self.check("--select", "alternate-demo:0.1.0", "--select", "sample-filter-demo:0.1.0",
                   "--select", "sample-mean-demo:0.1.0", ok=False)

    def test_external_and_cycle(self):
        self.init("sample-filter-demo", "native-additive", ["sample-mean-demo"])
        self.add("sample-filter-demo", ok=False)
        self.add("sample-filter-demo", external=True)
        self.check(ok=False)
        self.check("--allow-external")
        self.init("sample-mean-demo", "native-additive", ["sample-filter-demo"])
        self.add("sample-mean-demo", external=True, ok=False)

    def test_helper_require_and_wrong_kind(self):
        result = self.run_sdk("init", "--id", "example-a", "--kind", "helper", "--name", "Example", "--description",
                              "Fake test.", "--requires", "example-b", "--out", self.root / "helper", ok=False)
        self.assertIn("relationship", result.stderr.lower())
        self.init("example-a")
        self.add("example-a")
        self.init("example-b", "native-additive", ["example-a"])
        self.add("example-b", ok=False)

    def test_append_only_versions(self):
        folder = self.init("number-window-demo")
        first = self.add("number-window-demo")
        header = folder / "files/include/pluslib_extensions/number-window-demo/api.hpp"
        header.write_text(header.read_text() + "\n// Compatible illustrative update.\n")
        self.add("number-window-demo", suffix="-overwrite", ok=False)
        second = self.add("number-window-demo", "0.1.1")
        self.check("--prior", first / sdk.INDEX, "--asset", first / "number-window-demo-0.1.0.zip",
                   "--asset", second / "number-window-demo-0.1.1.zip", "--verify-tree", self.root / "contribution")
        parsed = json.loads(self.index.read_text())
        parsed["features"]["number-window-demo"].pop("0.1.0")
        bad = self.root / "removes-old.json"
        bad.write_text(json.dumps(parsed))
        self.run_sdk("check", "--index", bad, "--prior", first / sdk.INDEX, ok=False)

    def test_rejected_source_paths(self):
        folder = self.init("number-window-demo")
        out = folder / "files/overwrite.cpp"
        out.write_text("// not allowed")
        self.add("number-window-demo", ok=False)
        out.unlink()
        header = folder / "files/include/pluslib_extensions/number-window-demo/api.hpp"
        for invalid in ("CON.hpp", "API.hpp"):
            bad = header.with_name(invalid)
            if bad.exists():   # case-insensitive filesystems reject this collision before packaging
                continue
            bad.write_text("// bad")
            self.add("number-window-demo", ok=False, suffix=invalid)
            bad.unlink()
        link = header.with_name("linked.hpp")
        try:
            link.symlink_to(header)
        except OSError:
            self.skipTest("symlink creation denied")
        self.add("number-window-demo", ok=False, suffix="-linked")

    def test_malformed_recipe_and_missing_guide(self):
        folder = self.init("number-window-demo")
        recipe = folder / "feature.json"
        original = recipe.read_text()
        row = json.loads(original)
        row["download_url"] = "https://example.invalid/"
        recipe.write_text(json.dumps(row))
        self.add("number-window-demo", ok=False)
        recipe.write_text(original)
        (folder / "README.md").unlink()
        self.add("number-window-demo", ok=False, suffix="-no-guide")

    def test_tampered_archive_and_record(self):
        self.init("number-window-demo")
        first = self.add("number-window-demo")
        path = first / "number-window-demo-0.1.0.zip"
        data = bytearray(path.read_bytes())
        data[-1] ^= 1
        path.write_bytes(data)
        self.check("--asset", path, ok=False)
        d = json.loads(self.index.read_text())
        d["features"]["number-window-demo"]["0.1.0"]["metadata"]["requires"] = []
        self.index.write_text(json.dumps(d))
        self.check(ok=False)

    def test_duplicate_keys_and_invalid_version(self):
        x = self.root / "duplicated.json"
        x.write_text('{"schema":3,"schema":3,"features":{}}')
        self.run_sdk("check", "--index", x, ok=False)
        self.init("number-window-demo")
        self.add("number-window-demo", "0.0.0", ok=False)

    def test_empty_default_index(self):
        self.check()
        self.assertFalse(json.loads(self.empty.read_text())["features"])


if __name__ == "__main__":
    unittest.main()
