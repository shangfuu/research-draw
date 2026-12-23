import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "research-draw"
RUN = [sys.executable, str(SKILL / "scripts" / "scene.py")]
HAS_BLENDER = subprocess.run([*RUN, "--find"], capture_output=True).returncode == 0

SCENE = """
from scene import *
low = join([cube((0, 0, .2), (.4, .4, .4), mat('a', 'D8412F')), cone((0, 0, .4), .1, .1, .1, mat('b', 'FFFFFF'))], 'low')
far = clone(low, (1.2, 0, 3))
ring = lathe((-1.2, 0, 1), [(.3, 0), (.4, .1), (.3, .2), (.2, .1)], mat('c', '3B82D6'), closed=True)
settle([low, far, ring], (2, 2))
print('> rest', *(round(o.location.z, 2) for o in (low, far)))
stage((0, -.01, 8), (0, 0, 0), 50, (200, 200), floor=True)
shoot('shot.png', 4); masks('ids.png', [low, far, ring]); depth('depth.png', 7, 8)
look((0, -8, 1), (0, 0, .2)); masks('side.png', [ring, low, far])
"""


class SceneTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def run_scene(self, text):
        (self.dir / "my_scene.py").write_text(text, encoding="utf-8")
        return subprocess.run([*RUN, "my_scene.py"], cwd=self.dir, capture_output=True, text=True)

    def test_missing_blender_is_explained(self):
        # importing the module needs bpy, so run only its launcher part
        source = (SKILL / "scripts" / "scene.py").read_text(encoding="utf-8").split("\nif __name__")[0]
        names = {"__file__": str(SKILL / "scripts" / "scene.py"), "__name__": "launcher"}
        exec(compile(source, "scene.py", "exec"), names)
        names["find_blender"] = lambda: None
        self.assertEqual(names["launch"](["x.py"]), 1)
        self.assertEqual(names["launch"](["--find"]), 1)

    @unittest.skipUnless(HAS_BLENDER, "Blender is not installed")
    def test_picture_masks_depth_and_physics_agree(self):
        from PIL import Image
        done = self.run_scene(SCENE)
        self.assertEqual(done.returncode, 0, done.stdout)
        rest = [float(v) for v in done.stdout.split("> rest")[1].split()[:2]]
        for z in rest:
            self.assertAlmostEqual(z, .25, delta=.03)
        size = (round(200 * float(os.environ.get("SCALE", 1))),) * 2
        def load(name):
            with Image.open(self.dir / f"{name}.png") as im:
                return im.copy()
        shot, ids, depth, side = map(load, ("shot", "ids", "depth", "side"))
        self.assertEqual(shot.size, size)
        self.assertEqual(shot.mode, "RGBA")
        self.assertEqual({c[0] for _, c in ids.getcolors()}, {0, 1, 2, 3})
        self.assertEqual({c[0] for _, c in side.getcolors()}, {0, 1, 2, 3})
        self.assertLess(shot.getpixel((2, 2))[3], 20)
        mid = (size[0] // 2, size[1] // 2)
        self.assertEqual(ids.getpixel(mid)[0], 1)
        self.assertAlmostEqual(depth.getpixel(mid)[0] / 255, .5, delta=.03)
        self.assertEqual(depth.getpixel((2, 2))[0], 0)

    @unittest.skipUnless(HAS_BLENDER, "Blender is not installed")
    def test_wide_label_is_reduced_to_a_safe_size(self):
        from PIL import Image
        Image.new("RGB", (17000, 40), "red").save(self.dir / "wide.png")
        done = self.run_scene("from scene import *\nm = picture('w', 'wide.png')\nprint('> size', *D.images['wide.png'].size)\n"
                              "cube((0, 0, .5), (1, 1, 1), m); stage((0, -5, 1), (0, 0, .5), size=(60, 60)); shoot('s.png', 4)\n")
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertIn("> size 8192 19", done.stdout)
        with Image.open(self.dir / "s.png") as im:
            r, g, _, a = im.getpixel((30, 30))
        self.assertTrue(r > 90 and g < 60 and a == 255, (r, g, a))

    @unittest.skipUnless(HAS_BLENDER, "Blender is not installed")
    def test_error_in_a_scene_is_reported(self):
        done = self.run_scene("from scene import *\nraise ValueError('broken scene')\n")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("broken scene", done.stdout)


if __name__ == "__main__":
    unittest.main()
