"""Tests use only self-contained synthetic Wasm; never execute it."""
from pathlib import Path
import copy
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("simulation_release",ROOT/"scripts/simulation_release.py")
sdk=importlib.util.module_from_spec(spec);spec.loader.exec_module(sdk)
EX=ROOT/"simulator/example"
D=(EX/"descriptor.json").read_bytes();W=(EX/"adapter.wasm").read_bytes()

class SimSDKTests(unittest.TestCase):
    def setUp(self):self.d=sdk.decode(D)
    def reject_descriptor(self,change):
        d=copy.deepcopy(self.d);change(d)
        with self.assertRaises(sdk.Error):sdk.validate_descriptor(d)
    def test_synthetic(self):
        self.assertTrue(sdk.inspect_wasm(W,sdk.validate_descriptor(self.d)))
        rec,b=sdk.validate_candidate(D,W,"1.2.3","a"*64,"1.0.0")
        self.assertEqual((rec,b),sdk.validate_candidate(D,W,"1.2.3","a"*64,"1.0.0"))
        self.assertEqual(rec["feature_id"],"number-window-demo")
        self.assertEqual(rec["sha256"],sdk.digest(b))
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            self.assertEqual(set(z.namelist()),{"descriptor.json","module.wasm"})
            for f in z.infolist():
                self.assertEqual(f.compress_type,zipfile.ZIP_STORED)
                self.assertEqual(sdk.digest(z.read(f)),rec["members"][f.filename])
    def test_manifest_rejects_unknown_bad_types(self):
        for k,v in [("schema_version",True),("mode","builtin"),("feature_id","../private"),("source_url","x")]:
            self.reject_descriptor(lambda d:d.update({k:v}))
        for k,v in [("type","string"),("default",True),("default",1e20),("min",3)]:
            self.reject_descriptor(lambda d:d["config"]["multiplier"].update({k:v}))
        for k,v in [("name","call"),("name",'system("x")'),("args",["string"]),("config",["unknown"]),("context",["secret"]),("output","shell"),("args",["number"]*17)]:
            self.reject_descriptor(lambda d:d["commands"][0].update({k:v}))
        self.reject_descriptor(lambda d:d["commands"].append(d["commands"][0]))
    def test_abi_mismatch_and_start_imports(self):
        d=sdk.validate_descriptor(self.d)
        for b in (W[:-1],b"\x00asm",W+b"\x08\x01\x00",W[:8]+b"\x02\x01\x01"+W[8:],W+b"\xff\x00"):
            with self.assertRaises(sdk.Error):sdk.inspect_wasm(b,d)
        for k,v in [("output","drive"),("export","nonexistent"),("args",[]),("context",["x"])]:
            q=copy.deepcopy(d);q["commands"][0][k]=v
            with self.assertRaises(sdk.Error):sdk.inspect_wasm(W,sdk.validate_descriptor(q))
    def test_pins_and_json_rejections(self):
        for v,h,sv in [("latest","a"*64,"1.0.0"),("1.0.0","else","1.0.0"),("1.0.0","a"*64,"v1")]:
            with self.assertRaises(sdk.Error):sdk.validate_candidate(D,W,v,h,sv)
        for raw in (b'{"a":1,"a":2}',b'{"x":NaN}',b"\xff"):
            with self.assertRaises(sdk.Error):sdk.decode(raw)
    def test_cli_pack(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"private"
            cmd=[sys.executable,str(ROOT/"scripts/simulation_release.py"),"pack",
                "--manifest",str(EX/"descriptor.json"),"--wasm",str(EX/"adapter.wasm"),
                "--feature-version","1.0.0","--feature-sha256","b"*64,"--simulation-version","1.0.0","--out",str(out)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(set(p.name for p in out.iterdir()),{"candidate.json","simulation.zip"})
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
    def test_required_submission_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp);native=base/"native.zip";native.write_bytes(sdk.zip_bytes({"synthetic.hpp":b"// synthetic"}))
            nh=sdk.digest(native.read_bytes());index=base/"index.json"
            index.write_bytes(sdk.encoded({"schema":3,"features":{"number-window-demo":{"1.0.0":{"size":native.stat().st_size,"sha256":nh}}}}))
            candidate=base/"simulation";candidate.mkdir()
            args=(index,native,"number-window-demo","1.0.0",candidate)
            with self.assertRaises(sdk.Error):sdk.submission_check(*args)
            rec,b=sdk.validate_candidate(D,W,"1.0.0",nh,"1.0.0")
            (candidate/"candidate.json").write_bytes(sdk.encoded(rec));(candidate/"simulation.zip").write_bytes(b)
            self.assertTrue(sdk.submission_check(*args))
            check=[sys.executable,str(ROOT/"scripts/simulation_release.py"),"submission-check",
                   "--feature-index",str(index),"--feature-zip",str(native),"--feature-id","number-window-demo",
                   "--feature-version","1.0.0","--simulation-candidate",str(candidate)]
            self.assertEqual(subprocess.run(check,capture_output=True).returncode,0)
            bad,blob=sdk.validate_candidate(D,W,"1.0.0","f"*64,"1.0.0")
            (candidate/"candidate.json").write_bytes(sdk.encoded(bad));(candidate/"simulation.zip").write_bytes(blob)
            with self.assertRaises(sdk.Error):sdk.submission_check(*args)
            self.assertNotEqual(subprocess.run(check,capture_output=True).returncode,0)
            (candidate/"candidate.json").write_bytes(sdk.encoded(rec));(candidate/"simulation.zip").write_bytes(b[:-1])
            with self.assertRaises(sdk.Error):sdk.submission_check(*args)
            (candidate/"simulation.zip").write_bytes(b);native.write_bytes(b"different native package")
            with self.assertRaises(sdk.Error):sdk.submission_check(*args)

if __name__=="__main__":unittest.main()
