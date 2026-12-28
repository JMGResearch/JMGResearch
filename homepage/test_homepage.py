"""Tests for the homepage. They need Python and git, and no internet:

    python3 -m unittest discover -s homepage
"""
import contextlib
import io
import json
import os
import re
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as xml

import build
import pictures

SVG = "{http://www.w3.org/2000/svg}"
PERSON = {f"GIT_{role}_{part}": value for role in ("AUTHOR", "COMMITTER")
          for part, value in (("NAME", "Test"), ("EMAIL", "test@example.invalid"))}


class Toolkit:
    """A made-up toolkit in a folder of its own."""

    def __init__(self, test):
        folder = tempfile.TemporaryDirectory()
        test.addCleanup(folder.cleanup)
        self.path, self.day = folder.name, 0
        self.git("init", "--quiet")

    def git(self, *command, **more):
        subprocess.run(["git", "-C", self.path, *command], check=True, env={**os.environ, **PERSON, **more})

    def commit(self, message, files):
        self.day += 1
        when = f"2026-01-{self.day:02}T12:00:00Z"
        for name, content in files.items():
            path = os.path.join(self.path, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as file:
                file.write(content)
        self.git("add", ".")
        self.git("-c", "commit.gpgsign=false", "commit", "--quiet", "--allow-empty", "-m", message,
                 GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when)


KIT = {"repo": "demo", "name": "demo", "icon": "pc", "for": "A PC", "what": "Looks at things", "runs": "Linux",
       "version": ("tool.py", r'^VERSION = "([\d.]+)"'), "tests": "tests.yml"}


class FactsTests(unittest.TestCase):
    def test_facts_come_from_the_files(self):
        kit = Toolkit(self)
        parts = [{"type": "indicator"}, {"type": "indicator"}, {"type": "malware"}]
        kit.commit("Demo 1.2.3: first", {
            "tool.py": 'VERSION = "1.2.3"\n',
            "tests/test_a.py": "class T:\n    def test_one(self): pass\n    def test_two(self): pass\n    def helper(self): pass\n",
            "tests/b.bats": "@test 'three' {\n}\n# @test 'not one' {\n",
            "tests/c.ps1": "function Test-That { }\nTest-That 'four' { 1 }\nforeach ($c in $x) { Test-That \"five: $c\" { 1 } }\n",
            "rules/r.yar": "rule a { condition: true }\nprivate rule b { condition: true }\n// rule c\n",
            "iocs/i.stix2": json.dumps({"objects": parts}),
            "iocs/optional/o.stix2": json.dumps({"objects": parts}),
            "tools/me_cleaner/other.py": "x = 1\n" * 1000,
        })
        facts = build.look_at(KIT, kit.path)
        self.assertEqual((facts["version"], facts["changed"]), ("1.2.3", "2026-01-01"))
        self.assertEqual(dict(facts["counts"]), {"tests": 5, "rules": 2, "indicators": 2})
        self.assertLess(facts["sizes"]["Python"], 500, "code by other people must not count")

    def test_a_version_that_moved_stops_everything(self):
        kit = Toolkit(self)
        kit.commit("Demo", {"tool.py": "RELEASE = 5\n"})
        with self.assertRaisesRegex(ValueError, "No version number in demo/tool.py"):
            build.look_at(KIT, kit.path)

    def test_news_are_the_two_newest_commits_with_a_version(self):
        kit = Toolkit(self)
        for message in ("Demo 1.0: starts", "Demo 1.1: walks", "README is shorter", "Works on Debian 12.5 again", "Demo 1.2"):
            kit.commit(message, {"tool.py": 'VERSION = "1.2"\n'})
        facts = build.look_at(KIT, kit.path)
        self.assertEqual([(entry["title"], entry["what"]) for entry in facts["news"]], [("Demo 1.2", ""), ("Demo 1.1", "walks")])
        lines = build.news([facts]).splitlines()
        self.assertRegex(lines[0], r"^- 2026-01-05 \*\*\[Demo 1\.2\]\(https://github\.com/JMGResearch/demo/commit/[0-9a-f]{40,64}\)\*\*$")
        self.assertTrue(lines[1].endswith("**: walks"))


class PageTests(unittest.TestCase):
    def test_text_from_a_commit_stays_text(self):
        shown = build.plain("<img src=x> [a](https://b.invalid) ![c](d) `e` | *f* www.g.invalid @h\x07\n#1")
        for active in ("<", "](", "://", "www.", "@", "\n", "\x07"):
            self.assertNotIn(active, shown)
        self.assertLessEqual(len(build.plain("a" * 500)), 140)

    def test_only_the_marked_part_changes(self):
        page = "above\n<!-- a -->\nold\n<!-- /a -->\nbelow <!-- b -->\n"
        filled = build.fill(page, "a", "new")
        self.assertEqual(filled, "above\n<!-- a -->\n\nnew\n\n<!-- /a -->\nbelow <!-- b -->\n")
        self.assertEqual(build.fill(filled, "a", "new"), filled)
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(build.fill(page, "b", "new"), page)
        self.assertIn("no place for: b", said.getvalue())

    def test_the_badges_keep_their_size_on_a_phone(self):
        kit = {"repo": "a", "name": "a", "tests": "a.yml", "version": "1", "changed": "2026-01-01"}
        heading = build.status([kit]).splitlines()[0].split("|")[2]
        self.assertGreaterEqual(heading.count("&nbsp;"), 30, "GitHub shrinks the badges to the width of this heading")

    def test_every_picture_on_the_page_exists(self):
        named = re.findall(r'(?:src|srcset)="(assets/[^"]+)"', build.read(build.TOP, "README.md"))
        self.assertGreaterEqual(len(named), 14)
        for path in named:
            self.assertTrue(os.path.isfile(os.path.join(build.TOP, path)), path)


class PictureTests(unittest.TestCase):
    def setUp(self):
        counts = {"tests": 98765, "rules": 4321, "indicators": 999999}
        sizes = {"PowerShell": 50, "Python": 30, "Shell": 19, "YARA": 1}
        self.kits = [{**kit, "version": "10.20.30", "counts": build.collections.Counter(counts),
                      "sizes": build.collections.Counter(sizes)} for kit in build.TOOLKITS]
        self.drawn = build.draw(self.kits)

    def test_pictures_stand_on_their_own(self):
        self.assertEqual(len(self.drawn), 2 * (3 + len(build.TOOLKITS)))
        for name, content in self.drawn.items():
            with self.subTest(name):
                tree = xml.fromstring(content)
                known = {part.get("id") for part in tree.iter(f"{SVG}path")}
                self.assertTrue(tree.find(f"{SVG}title").text)
                for part in tree.iter():
                    self.assertIn(part.tag.replace(SVG, ""), {"svg", "title", "style", "defs", "path", "use", "g", "rect"})
                    if part.get("href"):
                        self.assertIn(part.get("href")[1:], known)
                self.assertEqual(content.count("http"), 1, "only the name of the SVG format may look like an address")
                self.assertNotIn("url(", content)

    def test_drawing_twice_gives_the_same(self):
        self.assertEqual(self.drawn, build.draw(self.kits))

    def test_text_stays_inside_the_card(self):
        """Also with long versions and large numbers."""
        runs = []
        draw = pictures.Picture.text

        def watch(picture, words, x, y, color, size=pictures.SIZE, font="regular", right=False):
            width = pictures.text_width(words, size, font)
            runs.append((words, x - width if right else x, x if right else x + width, y, picture.height))
            draw(picture, words, x, y, color, size, font, right)

        pictures.Picture.text = watch
        self.addCleanup(setattr, pictures.Picture, "text", draw)
        build.draw(self.kits)
        self.assertGreater(len(runs), 40)
        for words, left, end, y, height in runs:
            self.assertGreaterEqual(left, pictures.MARGIN, words)
            self.assertLessEqual(end, pictures.WIDTH - pictures.MARGIN + 0.01, words)
            self.assertLess(y, height - 10, words)

    def test_text_that_does_not_fit_is_refused(self):
        with self.assertRaisesRegex(ValueError, "only 3 fit"):
            pictures.card({**self.kits[0], "what": "word " * 60}, "light")
        with self.assertRaisesRegex(ValueError, "do not fit next to each other"):
            pictures.card({**self.kits[0], "runs": "on many different systems, really a lot"}, "light")


if __name__ == "__main__":
    unittest.main()
