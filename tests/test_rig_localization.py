"""Offline SIM v0.4 compatibility tests; public fixtures are fictional."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import rig_codegen as rig
import native_case as native

ID = "beacon-offset-demo"
VERSION = "0.1.0"
FIX = ROOT / "simulator/rig-localization-example"
MEMBER = rig.member(ID, "helper")
RAW = (FIX / "feature/files" / MEMBER).read_bytes()
D = rig.validate(RAW, ID, VERSION)


def validate(d):
    return rig.validate(rig.BEGIN + json.dumps(d).encode("utf8") + rig.END, ID, VERSION)


class LocalizationContract(unittest.TestCase):
    def test_optional_compatible_shape(self):
        for flag in (False, True):
            for methods in ([], D["localization_methods"]):
                value = copy.deepcopy(D)
                value["requires_config"] = flag
                value["localization_methods"] = methods
                if not flag:
                    value["fields"] = []
                    value["objects"][0]["args"] = []
                self.assertEqual(validate(value), value)
        for mode in ("native-only", "ekf", "wall-reset", "mcl"):
            value = copy.deepcopy(D)
            value["localization_methods"] = [{"id":ID,"label":"OK","mode":mode}]
            self.assertEqual(validate(value), value)
        value = copy.deepcopy(D)
        del value["localization_methods"], value["requires_config"]
        self.assertEqual(validate(value), value)
        self.assertIsNone(rig.verify_members({}, ID, VERSION, "helper"))

    def test_malformed_descriptors_fail_closed(self):
        m = D["localization_methods"][0]
        samples = [
            {"requires_config": False}, {"requires_config": None}, {"requires_config":"false"},
            {"localization_methods":None}, {"localization_methods":{}}, {"localization_methods":[m,m]},
            {"localization_methods":[{**m,"id":ID+"-"+str(i)} for i in range(9)]},
            {"localization_methods":[{**m, "initialize":[{"object":"other","method":"enable","args":[]}]}]},
            {"localization_methods":[{**m, "initialize":[{"object":"beacon","method":"enable();","args":[]}]}]},
            {"localization_methods":[{**m, "initialize":[{"object":"beacon","method":"enable","args":[{"field":"other"}]}]}]},
            {"localization_methods":[{**m,"initialize":m["initialize"]*33}]},
        ]
        samples += [{"localization_methods":[{**m,field:value}]} for field,value in [
            ("id","odometry"),("id","other-feature-x"),("id",ID+"-bad_name"),("id",ID+"--a"),
            ("id",ID+"-"+"x"*80),("label","bad\nline"),("label",""),("label","   "),("label","x"*81),("label","*/"),
            ("mode","imaginary-mode"),("mode",None),("shell","not allowed")]]
        for case in samples:
            with self.subTest(case=case), self.assertRaises(ValueError):
                validate({**D,**case})

    def test_pin_and_deselection_fixtures(self):
        selected = native.validate(native.load(FIX/"case.json"))
        base = native.validate(native.load(FIX/"odometry-case.json"))
        self.assertEqual(selected["files"], base["files"])
        self.assertEqual(selected["config"]["rig_codegen"]["localization_choice"], D["localization_methods"][0]["id"])
        self.assertEqual(base["config"]["rig_codegen"]["localization_choice"], "odometry")
        self.assertEqual([v["expected"] for v in selected["observations"]],[1,23])
        self.assertEqual([v["expected"] for v in base["observations"]],[0,10])
        self.assertEqual(D["initialize"], [])
        with self.assertRaises(ValueError):
            native.request(selected, {"schema":3,"features":{}})
        for name in ["src/depot_config.cpp", "src/CHASSIS_CONFIG.CPP", "include/ROBOT_CONFIG.hpp",
                     "src/main.cpp", "include/robot.hpp"]:
            c = copy.deepcopy(selected); c["files"][name] = "// replacement"
            with self.subTest(name=name), self.assertRaises(ValueError):native.validate(c)

    def test_real_package_add_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            argv = [sys.executable, str(ROOT/"scripts/feature_release.py")]
            subprocess.run(argv + ["add", "--id", ID, "--version", VERSION,"--source",str(FIX/"feature"),"--out",tmp],check=True,capture_output=True)
            index = Path(tmp)/"feature-manifest-v3.json"
            subprocess.run(argv + ["check","--asset",str(Path(tmp)/(ID+"-"+VERSION+".zip")),"--index",str(index)],check=True,capture_output=True)
            row = json.loads(index.read_text())
            req = native.request(native.validate(native.load(FIX/"case.json")),row)
            self.assertEqual(req["features"][0]["sha256"], row["features"][ID][VERSION]["sha256"])
            self.assertIn(MEMBER, row["features"][ID][VERSION]["members"])
