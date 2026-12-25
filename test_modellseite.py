"""Run: python -m unittest. Needs no Bambu Studio."""
import json, pathlib, subprocess, sys, tempfile, unittest
import make_3mf

HERE = pathlib.Path(__file__).parent
TEXT = '# {t}\n\n**{s}:** Short text.\n\n**Tags:** desk mount, Größe\n\n---\n\nIntro & more.\n\n## Parts\n\n- **One**: two\n'


class Build(unittest.TestCase):
    def run_build(self, de, en):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d)
            (p / 'Beschreibung_DE.md').write_text(de, encoding='utf-8')
            (p / 'Description_EN.md').write_text(en, encoding='utf-8')
            r = subprocess.run([sys.executable, HERE / 'build.py', d], capture_output=True, text=True)
            f = p / 'Texte_zum_Kopieren.html'
            return r, f.read_text(encoding='utf-8') if f.exists() else ''

    def test_good(self):
        r, page = self.run_build(TEXT.format(t='Halter', s='Kurzbeschreibung'), TEXT.format(t='Mount', s='Summary'))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('deskmount groesse', page)
        self.assertIn('data-v="desk mount"', page)
        self.assertIn('Intro &amp; more.', page)

    def test_bad(self):
        r, page = self.run_build(TEXT.format(t='x' * 51, s='Kurzbeschreibung'), TEXT.format(t='Mount', s='Summary') + '\nExtra\n')
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('max 50', r.stderr)
        self.assertIn('differ in structure', r.stderr)
        self.assertEqual(page, '')


class Make3mf(unittest.TestCase):
    def test_flat(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d)
            (p / 'machine').mkdir()
            for n, v in {'base': {'a': 1, 'b': 1}, 'inc': {'name': 'inc', 'c': 3},
                         'top': {'name': 'top', 'inherits': 'base', 'include': ['inc'], 'b': 2}}.items():
                (p / 'machine' / f'{n}.json').write_text(json.dumps(v), encoding='utf-8')
            r = make_3mf.flat(p, 'machine', 'top')
            self.assertEqual((r['a'], r['b'], r['c'], r['name'], r['inherits']), (1, 2, 3, 'top', ''))
            with self.assertRaises(SystemExit):
                make_3mf.flat(p, 'machine', 'missing')

    def test_offsets(self):
        self.assertEqual([make_3mf.plate_offset(i, 3, 100, 50) for i in range(3)], [(0, 0), (120, 0), (0, -60)])

    def test_stage_rejects_bad_input(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as w:
            (pathlib.Path(d) / 'a.stl').write_bytes(b'x')
            for parts in ([{'file': 'missing.stl'}], [{'file': 'a.stl', 'name': '../a'}], [{'file': 'a.stl'}] * 2, []):
                with self.subTest(parts=parts), self.assertRaises(SystemExit):
                    make_3mf.stage({'plates': [{'name': 'P', 'parts': parts}]}, pathlib.Path(d), pathlib.Path(w))


if __name__ == '__main__':
    unittest.main()
