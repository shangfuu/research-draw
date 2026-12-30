import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "research-draw"
sys.path.insert(0, str(SKILL / "scripts"))
from figlib import Figure, runs


class FigureTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.stem = str(Path(self.dir.name) / "figure")

    def load(self):
        return ET.parse(self.stem + ".svg").getroot(), ET.parse(self.stem + ".drawio").getroot()

    def test_labels_stay_editable_in_both_files(self):
        fig = Figure(600, 200)
        fig.node("a", 40, 60, 160, 80, "**Encoder**", "blue", 28)
        fig.node("b", 380, 60, 160, 80, "*F*_{low}", "green", 28)
        fig.edge("a", "b")
        fig.save(self.stem)
        svg, drawio = self.load()
        self.assertIn("Encoder", "".join(svg.itertext()))
        self.assertTrue(any("Encoder" in c.get("value", "") for c in drawio.iter("mxCell")))
        ids = {c.get("id") for c in drawio.iter("mxCell")}
        edges = [c for c in drawio.iter("mxCell") if c.get("edge") == "1"]
        self.assertEqual(len(edges), 1)
        self.assertIn(edges[0].get("source"), ids)
        self.assertIn(edges[0].get("target"), ids)

    def test_colliding_labels_are_reported(self):
        def warnings(x):
            fig = Figure(600, 200)
            fig.text("a", 40, 60, 160, 40, "First label", 28)
            fig.text("b", x, 60, 160, 40, "Second label", 28)
            return [w for w in fig.check() if w.startswith("OVERLAP")]

        self.assertTrue(warnings(80))
        self.assertEqual(warnings(380), [])

    def test_example_builds_from_another_directory(self):
        script = SKILL / "examples" / "figure.py"
        subprocess.run([sys.executable, str(script)], cwd=self.dir.name, check=True, capture_output=True)
        svg, drawio = self.load()
        self.assertIn("Gaussian head", "".join(svg.itertext()))
        self.assertGreater(len(list(drawio.iter("mxCell"))), 20)

    def test_teaser_example_has_no_module_boxes(self):
        script = SKILL / "examples" / "teaser.py"
        subprocess.run([sys.executable, str(script)], cwd=self.dir.name, check=True, capture_output=True)
        root = ET.parse(Path(self.dir.name) / "teaser.svg").getroot()
        self.assertIn("One photo", "".join(root.itertext()))
        self.assertGreaterEqual(sum(e.tag.endswith("}image") for e in root.iter()), 5)

    def test_contrast_example_builds_without_warnings(self):
        script = SKILL / "examples" / "teaser_contrast.py"
        run = subprocess.run([sys.executable, str(script)], cwd=self.dir.name, check=True, capture_output=True, text=True)
        self.assertIn("0 warnings", run.stdout)

    def test_2d_method_example_builds_without_warnings(self):
        script = SKILL / "examples" / "figure_nsa.py"
        run = subprocess.run([sys.executable, str(script)], cwd=self.dir.name, check=True, capture_output=True, text=True)
        self.assertIn("0 warnings", run.stdout)
        root = ET.parse(Path(self.dir.name) / "figure_nsa.svg").getroot()
        self.assertIn("Token Compression", "".join(root.itertext()))

    def test_2d_teaser_example_builds_without_warnings(self):
        script = SKILL / "examples" / "teaser_searchr1.py"
        run = subprocess.run([sys.executable, str(script)], cwd=self.dir.name, check=True, capture_output=True, text=True)
        self.assertIn("0 warnings", run.stdout)
        root = ET.parse(Path(self.dir.name) / "teaser_searchr1.svg").getroot()
        self.assertIn("Search-R1", "".join(root.itertext()))

    def test_text_partly_on_a_cut_out_picture_is_reported(self):
        from PIL import Image
        from figlib import png
        cut = Image.new("RGBA", (200, 200))
        cut.paste((200, 30, 30, 255), (0, 0, 200, 100))         # only the top half shows something

        def warnings(y):
            fig = Figure(600, 400)
            fig.node("p-img", 100, 50, 300, 300, img=png(cut))
            fig.text("t", 100, y, 300, 40, "A caption", 30)
            return [w for w in fig.check() if w.startswith("COVER")]

        self.assertTrue(warnings(180))
        self.assertEqual(warnings(80), [])
        self.assertEqual(warnings(280), [])

    def test_chinese_labels_are_measured_one_em_wide(self):
        self.assertAlmostEqual(Figure(100, 100).measure("更新方式", 20)[0], 80)

    def test_bold_and_colour_nest_either_way(self):
        self.assertEqual(runs("**[[red|new]]**"), runs("[[red|**new**]]"))


if __name__ == "__main__":
    unittest.main()
