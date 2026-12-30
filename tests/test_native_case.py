import copy, importlib.util, pathlib, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location("native_case",ROOT/"scripts/native_case.py"); n=importlib.util.module_from_spec(s);s.loader.exec_module(n)
class NativeCaseTests(unittest.TestCase):
    def setUp(self):self.c=n.validate(n.load(ROOT/"simulator/native-example/case.json"))
    def test_actual_report_required(self):
        r={"runtime":"sandboxed-wasm32-cpp","stdout_truncated":False,"virtual_stdout":"AERO_PROOF inside 1\nAERO_PROOF reversed_bounds 0\n"};n.verify(self.c,r)
        for bad in [dict(r,runtime="preview"),dict(r,stdout_truncated=True),dict(r,virtual_stdout=""),dict(r,virtual_stdout=r["virtual_stdout"]+"AERO_PROOF inside 1\n"),dict(r,virtual_stdout=r["virtual_stdout"].replace("inside 1","inside nan"))]:
            with self.assertRaises(ValueError):n.verify(self.c,bad)
    def test_exact_pin(self):
        sha="c"*64;idx={"schema":3,"features":{"number-window-demo":{"0.1.0":{"sha256":sha}}}};self.assertEqual(n.request(self.c,idx)["features"][0]["sha256"],sha)
        with self.assertRaises(ValueError):n.request(self.c,{"schema":3,"features":{}})
    def test_invalid_and_traversal(self):
        for k in ["../x.cpp","src/CON.hpp","src/Main.cpp"]:
            sample=copy.deepcopy(self.c);sample["files"][k]="oops"
            with self.assertRaises(ValueError):n.validate(sample)
if __name__=="__main__":unittest.main()
