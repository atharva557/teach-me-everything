"""Checks for scripts/build.py. Run from the repo root:

    python -m unittest discover -s tests

Each test copies the example book, adds a few lines of text to one topic and
runs build.py --check on the copy. Nothing in the repo is changed.
Set TME_SKILL to a skill folder to test another copy, such as one in development.
"""
import json, os, re, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

SKILL = Path(os.environ.get('TME_SKILL') or Path(__file__).resolve().parent.parent / 'teach-me-everything').resolve()
BUILD = SKILL / 'scripts' / 'build.py'
EXAMPLE = SKILL / 'examples' / 'algorithms-basics'
TEMPLATE = (SKILL / 'assets' / 'template.html').read_text(encoding='utf-8')
READER_TOOLS = ('search', 'listen', 'backup', 'shortcuts')
HAS_V13 = 'high-contrast' in BUILD.read_text(encoding='utf-8')


def build_with(key_points=(), meta=None, features=None):
    """Check a copy of the example book with extra keyPoints, meta fields and features; return (exit code, output)."""
    with tempfile.TemporaryDirectory() as tmp:
        book = Path(tmp) / 'book'
        shutil.copytree(EXAMPLE, book)
        topic = book / 'topics' / '03-insertion-sort.json'
        data = json.loads(topic.read_text(encoding='utf-8'))
        data['keyPoints'] += list(key_points)
        topic.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
        if meta or features:
            bj = book / 'book.json'
            b = json.loads(bj.read_text(encoding='utf-8'))
            b['meta'].update(meta or {})
            b.setdefault('features', {}).update(features or {})
            bj.write_text(json.dumps(b, ensure_ascii=False), encoding='utf-8')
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



class GlanceName(unittest.TestCase):
    """meta.glanceName renames the one-page summary."""

    def test_a_short_name_passes(self):
        code, out = build_with(meta={'glanceName': 'Formula sheet'})
        self.assertEqual(code, 0, out)
        self.assertNotIn('glanceName', out)

    def test_an_empty_name_fails(self):
        code, out = build_with(meta={'glanceName': '  '})
        self.assertNotEqual(code, 0, out)
        self.assertIn('glanceName must be a non-empty string', out)

    def test_a_long_name_warns(self):
        code, out = build_with(meta={'glanceName': 'Everything you need on the night before the exam'})
        self.assertEqual(code, 0, out)
        self.assertIn('glanceName is', out)

@unittest.skipUnless(HAS_V13, 'this copy of the skill is older than v1.3')
class Looks(unittest.TestCase):
    """meta.look: build.py and the engine must know the same eight."""

    def looks(self):
        return re.findall(r"'([\w-]+)'", re.search(r'(?m)^LOOKS = \((.*?)\)', BUILD.read_text(encoding='utf-8'))[1])

    def test_build_and_engine_agree(self):
        table = re.search(r'const LOOKS = \{(.*?)\};', TEMPLATE, re.S)[1]
        self.assertEqual(re.findall(r"(?m)^\s*'?([\w-]+)'?: \{label:", table), self.looks())
        self.assertEqual(len(self.looks()), 8)

    def test_every_look_passes(self):
        for look in self.looks():
            code, out = build_with(meta={'look': look})
            self.assertEqual(code, 0, out)

    def test_an_unknown_look_fails(self):
        code, out = build_with(meta={'look': 'neon'})
        self.assertNotEqual(code, 0, out)
        self.assertIn('look must be one of', out)

    def test_every_look_has_print_colours(self):
        page = TEMPLATE[TEMPLATE.index('@media print'):]
        self.assertIn(':root[data-look][data-theme]{', page)


@unittest.skipUnless(HAS_V13, 'this copy of the skill is older than v1.3')
class ReaderTools(unittest.TestCase):
    """search, listen, backup and shortcuts are on by default and can be switched off."""

    def test_on_by_default_in_the_engine(self):
        defaults = re.search(r'const F = Object\.assign\(\{(.*?)\}', TEMPLATE)[1]
        for name in READER_TOOLS:
            self.assertIn(name + ':true', defaults)

    def test_switching_them_off_passes(self):
        code, out = build_with(features={name: False for name in READER_TOOLS})
        self.assertEqual(code, 0, out)
        self.assertNotIn('unknown feature', out)

    def test_a_misspelt_feature_warns(self):
        code, out = build_with(features={'serach': False})
        self.assertEqual(code, 0, out)
        self.assertIn('unknown feature "serach"', out)

    def test_the_engine_makes_no_network_calls(self):
        for pattern in (r'(?<![\w$.])fetch\s*\(', 'XMLHttpRequest', 'WebSocket', 'sendBeacon', 'EventSource', r'<script[^>]+src='):
            self.assertIsNone(re.search(pattern, TEMPLATE), pattern)

    def test_listen_uses_only_voices_on_the_device(self):
        self.assertIn('x.localService &&', TEMPLATE)


@unittest.skipUnless(HAS_V13, 'this copy of the skill is older than v1.3')
class Offline(unittest.TestCase):
    """A book carries its fonts and math, and asks other sites for nothing."""

    def html(self, change=lambda book: None):
        with tempfile.TemporaryDirectory() as tmp:
            book = Path(tmp) / 'book'
            shutil.copytree(EXAMPLE, book)
            path = book / 'book.json'
            data = json.loads(path.read_text(encoding='utf-8'))
            change(data)
            path.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
            if data.get('order') == []:  # a tiny book of its own, not the example's topics
                shutil.rmtree(book / 'topics')
                shutil.rmtree(book / 'widgets', ignore_errors=True)
            r = subprocess.run([sys.executable, str(BUILD), str(book), '--lenient'], capture_output=True, text=True, encoding='utf-8', errors='replace')
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            return (book / 'index.html').read_text(encoding='utf-8')

    def small(self, text):
        def change(book):
            for key in ('test', 'bank', 'glanceExtra'):
                book.pop(key, None)
            book.update(order=[], topics=[{'id': 'one', 'title': 'One', 'blocks': [{'type': 'text', 'text': text}]}])
            book['features'] = {'test': False, 'examples': False, 'quizzes': False}
        return self.html(change)

    LOADS = re.compile(r'<(?:script|link|img)\b[^>]*(?:src|href)="https?://|url\(["\']?(?:https?:)?//', re.I)

    def test_everything_is_inside(self):
        html = self.html()
        self.assertIsNone(self.LOADS.search(html))
        self.assertIn('<script id="katexJs">', html)
        self.assertIn('Khan Academy', html)  # KaTeX's licence must travel with it
        self.assertIn('font-family:"Plus Jakarta Sans"', html)
        self.assertNotIn('font-family:"Archivo"', html)

    def test_no_katex_without_formulas(self):
        self.assertNotIn('<script id="katexJs">', self.small('It costs \\$5, and `$x$` is code.'))
        self.assertIn('<script id="katexJs">', self.small('Here is $x^2$.'))

    def test_accents_and_cyrillic_only_when_used(self):
        self.assertNotIn('U+400-52F', self.small('Plain English.'))
        self.assertIn('U+400-52F', self.small('Привет'))

    def test_all_look_fonts(self):
        self.assertIn('font-family:"Archivo"', self.html(lambda b: b.setdefault('features', {}).update(allLookFonts=True)))

    def test_switched_off_links_to_the_web(self):
        html = self.html(lambda b: b.setdefault('features', {}).update(offline=False))
        self.assertIn('cdn.jsdelivr.net/npm/katex@', html)
        self.assertIn('fonts.googleapis.com', html)
        self.assertNotIn('font/woff2;base64', html)
        self.assertLess(len(html), 400_000)

    def test_every_font_and_licence_is_there(self):
        fonts = SKILL / 'assets' / 'fonts'
        faces = json.loads((fonts / 'fonts.json').read_text(encoding='utf-8'))
        for face in faces:
            for part in face['parts'].values():
                self.assertEqual((fonts / part['file']).read_bytes()[:4], b'wOF2')
            self.assertNotIn(face['family'], ('Lora', 'Cabin Sketch', 'Playfair Display'))  # reserved names, see OFL.txt
        self.assertIn('SIL OPEN FONT LICENSE', (fonts / 'OFL.txt').read_text(encoding='utf-8'))
        self.assertIn('MIT License', (SKILL / 'assets' / 'katex' / 'LICENSE').read_text(encoding='utf-8'))


@unittest.skipUnless(HAS_V13, 'this copy of the skill is older than v1.3')
class CodeFences(unittest.TestCase):
    """``` in a question or a problem is a code block."""

    def test_code_in_a_fence_is_not_markup(self):
        code, out = build_with(["Run:\n\n```python\ndf[['a', 'b']]  # costs $5\n```\n\nThen stop."])
        self.assertEqual(code, 0, out)
        self.assertNotIn('code fence', out)

    def test_an_open_fence_warns(self):
        code, out = build_with(["Run:\n\n```\nx = 1"])
        self.assertEqual(code, 0, out)
        self.assertIn('code fence that is not closed', out)


class SkillFile(unittest.TestCase):
    """Limits of the shared SKILL.md format, which Codex and Gemini CLI read too."""

    def test_name_and_description(self):
        text = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        name, description = (re.search(rf'(?m)^{key}: (.*)$', text)[1] for key in ('name', 'description'))
        self.assertRegex(name, r'^[a-z0-9]+(-[a-z0-9]+)*$')
        self.assertLessEqual(len(name), 64)
        self.assertLessEqual(len(description), 1024)
        self.assertEqual(name, SKILL.name)


if __name__ == '__main__':
    unittest.main()
