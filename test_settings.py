import tempfile, unittest
from pathlib import Path
from settings import normalize, read, save, render, write_layout
class SettingsTests(unittest.TestCase):
    def test_invalid_source(self):
        for url in ("http://reactive.fugi.tech/group/demo","https://reactive.fugi.tech.invalid/group/demo","https://reactive.fugi.tech@invalid/group/demo","https://reactive.fugi.tech:99/group/demo"):
            self.assertEqual(normalize({"url":url})["url"], "")
    def test_bounds(self):
        self.assertEqual(normalize({"height":"0","width":"NaN","opacity":"nan"})["height"],160)
        self.assertEqual(normalize({"width":"NaN"})["width"],700)
        self.assertEqual(normalize({"opacity":"nan"})["opacity"],1.0)
    def test_private(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"config.ini"
            save(p,{"url":"https://reactive.fugi.tech/group/example", "monitor":"DP-example","height":220})
            self.assertEqual(p.stat().st_mode & 0o777,0o600)
            self.assertEqual(read(p)["height"],220)
            self.assertEqual(read(p)["monitor"],"DP-example")
    def test_render(self):
        self.assertEqual(render('url: SOURCE_URL; width: VIEW_WIDTH', {"url":"https://reactive.fugi.tech/group/example"}),'url: "https://reactive.fugi.tech/group/example"; width: 700')
        with self.assertRaises(ValueError):render("SOURCE_URL",{})
    def test_live_layout_private_and_no_source(self):
        import json
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"layout.json"
            write_layout(p,{"url":"https://reactive.fugi.tech/group/example","width":420,"height":120})
            self.assertEqual(p.stat().st_mode & 0o777,0o600)
            data=json.loads(p.read_text())
            self.assertEqual(data["width"],420)
            self.assertNotIn("url",data)
            write_layout(p,{"width":640})
            self.assertEqual(json.loads(p.read_text())["width"],640)
if __name__ == "__main__": unittest.main()

