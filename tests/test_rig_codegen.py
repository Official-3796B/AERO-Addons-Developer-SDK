"""Offline, fictional contract and exact generated-proof fixtures."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import feature_release as release
import native_case as native
import rig_codegen as rig

FIX = ROOT / "simulator/rig-example"
ID = "number-window-demo"
VER = "0.1.0"
MEMBER = rig.member(ID, "helper")
RAW = (FIX/"feature/files"/MEMBER).read_bytes()
GOOD = rig.validate(RAW, ID, VER)
CASE = native.validate(native.load(FIX/"case.json"))


def encode(d):
    return rig.BEGIN + json.dumps(d).encode("utf-8") + rig.END


class RigContractTest(unittest.TestCase):
    def test_fictional_feature_real_pack_verify_and_case(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            args = [sys.executable, str(ROOT/"scripts/feature_release.py")]
            subprocess.run(args + ["add", "--id", ID, "--version", VER, "--source", str(FIX/"feature"),
                                   "--out", str(out)], capture_output=True, check=True)
            index = out / "feature-manifest-v3.json"
            subprocess.run(args+["check", "--index", str(index), "--asset", str(out/(ID+"-"+VER+".zip"))],
                           capture_output=True, check=True)
            req=native.request(CASE, json.loads(index.read_text()))
            self.assertIs(req["generate_rig"], True)
            self.assertNotIn("src/main.cpp", req["files"])
        report={"runtime":"sandboxed-wasm32-cpp","stdout_truncated":False,
                "virtual_stdout":"AERO_PROOF above 1\nAERO_PROOF below 0\n"}
        with self.assertRaises(ValueError):native.verify(CASE,report)
        native.verify(CASE,dict(report,rig_codegen_verified=True))
        with self.assertRaises(ValueError):native.verify(CASE,dict(report,rig_codegen_verified=True),True)
        native.verify(CASE,dict(report,rig_codegen_verified=True,rig_arm_linked=True),True)

    def test_no_raw_code_or_invalid_values(self):
        bads=[
            (("fields",0,"default"),"1;custom()"), (("fields",0,"default"),True),
            (("fields",0,"default"),1000000001), (("fields",0,"default"),float("nan")),
            (("fields",0,"key"),"x__x"), (("fields",0,"key"),"import"), (("fields",0,"label"),"a\nb"),
            (("fields",0,"label"),"*/ ignored"), (("fields",0,"label"),"??/"),
            (("objects",0,"type"),"pluslib_extensions::number_window_demo::"+"A::"*11+"B"), (("fields",1,"default"),1),
            (("objects",0,"type"),"foreign::Window"), (("objects",0,"type"),"lemlib::addons::other::Thing"),
            (("objects",0,"type"),"pluslib_extensions::number_window_demo::std::Thing<>"),
            (("objects",0,"args"),[{"field":"missing"}]), (("objects",0,"args"),[{"text":"external"}]),
            (("initialize",0,"object"),"undefined"), (("initialize",0,"method"),"reset();side"),
            (("objects",0,"name"),"operator"), (("version",),"9.9.9"), (("feature_id",),"other"),
            (("schema",),True), (("fields",),[GOOD["fields"][0]]*33),
            (("objects",0,"args"),[{"field":"threshold"}]*17),
        ]
        for keys,value in bads:
            d=copy.deepcopy(GOOD);target=d
            for key in keys[:-1]:target=target[key]
            target[keys[-1]]=value
            with self.subTest(path=keys,value=value),self.assertRaises(ValueError):rig.validate(encode(d),ID,VER)
        for name in ["fields","objects"]:
            d=copy.deepcopy(GOOD);d[name].append(copy.deepcopy(d[name][0]))
            with self.assertRaises(ValueError):rig.validate(encode(d),ID,VER)

    def test_bad_bytes_paths_and_generated_file_overwrite(self):
        for b in [RAW.replace(b'"schema": 1', b'"schema": 1, "schema": 1'), RAW+b"void extra();",
                  b"x"*17000, RAW.replace(b"/*AERO",b"//AERO"),RAW.replace(b"Window",b"\xff")]:
            with self.assertRaises(ValueError):rig.validate(b,ID,VER)
        for bad in ["foo/rig_codegen.hpp",MEMBER.upper()]:
            with self.assertRaises(ValueError):rig.verify_members({bad:RAW},ID,VER,"helper")
            with self.assertRaises(ValueError):rig.verify_members({MEMBER:RAW,bad:RAW},ID,VER,"helper")
        for raw in [False, 1]:
            c=copy.deepcopy(CASE);c["generate_rig"]=raw
            with self.assertRaises(ValueError):native.validate(c)
        c=copy.deepcopy(CASE);c["files"]["src/main.cpp"]="void autonomous(){}"
        with self.assertRaises(ValueError):native.validate(c)

    def test_reserved_saved_keys_and_namespace(self):
        blocked = ("__proto__", "constructor", "prototype", "password", "passphrase", "token",
                   "access_token", "refresh_token", "secret", "credentials", "api_key", "module_bytes",
                   "binary", "module.wasm", "sim_plugins")
        self.assertEqual(rig.RESERVED_SAVE_KEYS, set(blocked))
        for key in blocked:
            for spelling in (key, key.upper(), key.title()):
                d=copy.deepcopy(GOOD);d["fields"][0]["key"]=spelling
                # Keep references consistent so only the reserved key policy can reject an otherwise valid field.
                d["objects"][0]["args"]=[{"field":spelling}]
                with self.subTest(spelling=spelling),self.assertRaises(ValueError):
                    rig.validate(encode(d),ID,VER)
        for name in ("constructor","prototype","password","access-token","api-key","module-bytes",
                     "refresh-token","sim-plugins","binary","secret","passphrase","credentials",
                     "class","contract-assert"):
            d={"schema":1,"feature_id":name,"version":VER,"fields":[],"objects":[],"initialize":[]}
            with self.subTest(name=name),self.assertRaises(ValueError):rig.validate(encode(d),name,VER)
            with self.assertRaises(ValueError):release.slug(name)
        for key in ("id","type","port","token_count","threshold","constructor_weight"):
            d=copy.deepcopy(GOOD);d["fields"][0]["key"]=key
            d["objects"][0]["args"]=[{"field":key}]
            self.assertEqual(rig.validate(encode(d),ID,VER),d)

    def test_optional_and_native_additive(self):
        self.assertIsNone(rig.verify_members({"include/x.h":b"ok"},ID,VER,"helper"))
        d=copy.deepcopy(GOOD)
        d["objects"][0]["type"]="lemlib::addons::number_window_demo::Window"
        self.assertEqual(rig.verify_members({rig.member(ID,"native-additive"):encode(d)},ID,VER,"native-additive"),d)

if __name__=="__main__":unittest.main()
