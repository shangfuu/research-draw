import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "paper-figure"
sys.path.insert(0, str(SKILL / "scripts"))
from discuss import build


class DiscussTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.dir.cleanup)
        env = {"PYTHONPATH": str(SKILL / "scripts")}
        script = Path(cls.dir.name) / "idea.py"
        script.write_text((SKILL / "examples" / "idea.py").read_text(encoding="utf-8"), encoding="utf-8")
        subprocess.run([sys.executable, str(script)], cwd=cls.dir.name, env=env, check=True, capture_output=True)
        cls.example = json.loads((SKILL / "examples" / "idea.json").read_text(encoding="utf-8"))

    def setUp(self):
        self.spec = copy.deepcopy(self.example)

    def build(self):
        return build(self.spec, self.dir.name)

    def test_page_has_every_point_and_no_network_request(self):
        page = self.build()
        for point in self.spec["points"]:
            self.assertIn(f'id="p{point["id"]}"', page)
        for request in ("<link", "<script src", "@import", 'href="http', "fetch("):
            self.assertNotIn(request, page)

    def test_marker_without_point_is_rejected(self):
        self.spec["points"].pop()
        with self.assertRaisesRegex(SystemExit, r"figures only: \[3\]"):
            self.build()

    def test_text_cannot_become_markup(self):
        self.spec["title"] = "</script><b>x"
        self.spec["points"][0]["title"] = "<img src=x>"
        page = self.build()
        self.assertNotIn("</script><b>", page)
        self.assertNotIn("<img src=x>", page)

    def test_chinese_interface(self):
        self.spec["lang"] = "zh-TW"
        self.assertIn("複製回覆", self.build())


if __name__ == "__main__":
    unittest.main()
