"""Static website reproducibility and internal links; no network/browser dependencies."""
import importlib.util
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import unittest

ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/"docs"
spec=importlib.util.spec_from_file_location("build_docs",ROOT/"scripts/build_docs.py")
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class Page(HTMLParser):
    def __init__(self,raw):
        super().__init__(convert_charrefs=True)
        self.ids=[]
        self.links=[]
        self.current=[]
        self.h1=0
        self.feed(raw)
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        for field in ("href","src"):
            if attrs.get(field):
                self.links.append(attrs[field])
        if attrs.get("aria-current")=="page":
            self.current.append(attrs.get("href"))
        if tag=="h1":
            self.h1+=1


class Docs(unittest.TestCase):
    def test_static_pages_are_generated(self):
        self.assertEqual(set(p.stem for p in DOCS.glob("*.html")),set(module.ORDER))
        for key in module.ORDER:
            with self.subTest(page=key):
                self.assertEqual((DOCS/f"{key}.html").read_text(),module.render(key))
                parsed=Page(module.render(key))
                self.assertEqual(parsed.h1,1)
                self.assertEqual(len(parsed.ids),len(set(parsed.ids)))
                self.assertEqual(parsed.current,[f"{key}.html",f"{key}.html"])
                self.assertIn("main",parsed.ids)

    def test_all_local_links_and_anchors(self):
        pages={p.resolve():Page(p.read_text()) for p in DOCS.glob("*.html")}
        for path,doc in pages.items():
            for href in doc.links:
                parts=urlsplit(href)
                if parts.scheme:
                    self.assertEqual(parts.scheme,"https")
                    self.assertEqual(parts.netloc,"github.com")
                    continue
                dest=(path.parent/parts.path).resolve() if parts.path else path
                self.assertTrue(dest.is_file(),(path.name,href))
                if parts.fragment:
                    self.assertIn(dest,pages)
                    self.assertIn(parts.fragment,pages[dest].ids,(path.name,href))

    def test_documentation_examples_and_no_live_inputs(self):
        payload="".join(p.read_text() for p in DOCS.glob("*.html"))
        for marker in ["number-window-demo","sample-mean-demo","alternate-demo","sample-filter-demo",
                       "Private contribution review request","--allow-external","--verify-tree",
                       "Tuning &amp; calibration","arm-none-eabi-g++","src/main.cpp"]:
            self.assertIn(marker,payload)
        self.assertNotIn("http://",payload)
        self.assertNotIn("raw.githubusercontent.com",payload)

if __name__=="__main__":
    unittest.main()
