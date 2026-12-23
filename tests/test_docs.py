import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "research-draw"


class DocsTest(unittest.TestCase):
    def test_local_links_exist(self):
        for doc in [ROOT / "README.md", SKILL / "SKILL.md", *(SKILL / "references").glob("*.md")]:
            text = doc.read_text(encoding="utf-8")
            for link in re.findall(r"\]\(([^)]+)\)", text):
                if link.startswith("http"):
                    continue
                path, _, anchor = link.partition("#")
                target = (doc.parent / path) if path else doc
                self.assertTrue(target.exists(), f"{doc.name}: {link}")
                if anchor:
                    heads = [re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-")
                             for h in re.findall(r"^#+ (.+)$", target.read_text(encoding="utf-8"), re.M)]
                    self.assertIn(anchor, heads, f"{doc.name}: {link}")

    def test_manifests_agree(self):
        files = ["plugin.json", ".claude-plugin/plugin.json", ".codex-plugin/plugin.json"]
        data = [json.loads((ROOT / f).read_text(encoding="utf-8")) for f in files]
        for key in ("name", "version", "description"):
            self.assertEqual(len({d[key] for d in data}), 1, key)


if __name__ == "__main__":
    unittest.main()
