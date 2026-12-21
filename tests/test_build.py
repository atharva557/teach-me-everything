"""Checks for scripts/build.py. Run from the repo root:

    python -m unittest discover -s tests

Each test copies the example book, adds a few lines of text to one topic and
runs build.py --check on the copy. Nothing in the repo is changed.
"""
import json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / 'teach-me-everything'
BUILD = SKILL / 'scripts' / 'build.py'
EXAMPLE = SKILL / 'examples' / 'algorithms-basics'


def build_with(key_points):
    """Build a copy of the example book with extra keyPoints; return (exit code, output)."""
    with tempfile.TemporaryDirectory() as tmp:
        book = Path(tmp) / 'book'
        shutil.copytree(EXAMPLE, book)
        topic = book / 'topics' / '03-insertion-sort.json'
        data = json.loads(topic.read_text(encoding='utf-8'))
        data['keyPoints'] += key_points
        topic.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
        r = subprocess.run([sys.executable, str(BUILD), str(book), '--check'],
                           capture_output=True, text=True, encoding='utf-8', errors='replace')
        return r.returncode, r.stdout + r.stderr


class InlineCodeIsNotMarkup(unittest.TestCase):
    """Issue #1: `df[['col1', 'col2']]` was read as a link to a topic named "'col1', 'col2'"."""

    def test_brackets_inside_backticks_pass(self):
        code, out = build_with([
            "Select columns with `df[['col1', 'col2']]`.",
            "A regex class like `[^abc]` is code, not a citation.",
            "Escaped dollars stay text: \\$5, and `x[[1]]` is code.",
            "A link that is real still works: [[growth-rates]].",
        ])
        self.assertEqual(code, 0, out)
        self.assertNotIn('ERROR', out)

    def test_real_bad_links_still_fail(self):
        code, out = build_with([
            "Bad link [[no-such-topic]].",
            "Bad citation [^no-such-source].",
            "Code `[[fine]]` next to a bad link [[also-missing]].",
        ])
        self.assertNotEqual(code, 0, out)
        self.assertIn('link to unknown topic "no-such-topic"', out)
        self.assertIn('citation to unknown source "no-such-source"', out)
        self.assertIn('link to unknown topic "also-missing"', out)
        self.assertNotIn('"fine"', out)


if __name__ == '__main__':
    unittest.main()
