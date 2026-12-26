"""Run: python -m unittest. Needs no Bambu Studio."""
import json, pathlib, subprocess, sys, tempfile, unittest
import make_3mf

HERE = pathlib.Path(__file__).parent
TEXT = '# {t}\n\n**{s}:** Short text.\n\n**Tags:** desk mount, Größe\n\n**Category:** Tools > Organizers\n\n---\n\nIntro & more.\n\n## Parts\n\n- **One**: two\n'


def german(text):
    return text.replace('**Category:** Tools > Organizers', '**Kategorie:** Werkzeuge > Organisatoren')


class Build(unittest.TestCase):
    def run_build(self, de, en):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d)
            (p / 'Beschreibung_DE.md').write_text(german(de), encoding='utf-8')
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
        for n in ('5 / 50', '6 / 50', '11 / 119', '2 / 10'):
            self.assertIn(f'>{n}<', page)
        english = page.split('<main id="en"')[1].split('</main>')[0]
        for word in ('Kopieren', 'Beschreibung', 'Titel', 'Tags für'):
            self.assertNotIn(word, english)
        self.assertEqual(page.count('makerworld.com/en/exclusive-model-policy'), 2)

    def test_bad(self):
        r, page = self.run_build(TEXT.format(t='x' * 51, s='Kurzbeschreibung'), TEXT.format(t='Mount', s='Summary') + '\nExtra\n')
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('max 50', r.stderr)
        self.assertIn('differ in structure', r.stderr)
        self.assertEqual(page, '')

    def test_category_and_boost(self):
        de, en = TEXT.format(t='Halter', s='Kurzbeschreibung'), TEXT.format(t='Mount', s='Summary')
        cat = '**Category:** Tools > Organizers'
        boost = cat + '\n\n**Boost:** Like & boost.'
        r, page = self.run_build(de, en)
        self.assertIn('>Werkzeuge &gt; Organisatoren<', page)
        self.assertIn('>Tools &gt; Organizers<', page)
        self.assertNotIn('Boost text', page)
        r, page = self.run_build(de.replace(cat, boost), en.replace(cat, boost))
        self.assertIn('id="eno">Like &amp; boost.<', page)
        self.assertIn('id="deo">Like &amp; boost.<', page)
        for new, msg in (('', 'need one category'), ('**Category:** Tools > Nope', 'not in CATEGORIES.md'),
                         ('**Category:** Household > Office', 'different categories'), (boost, 'Only one language')):
            with self.subTest(msg=msg):
                r, page = self.run_build(de, en.replace(cat, new))
                self.assertIn(msg, r.stderr)
                self.assertEqual(page, '')

    def test_print_profiles(self):
        de, en = TEXT.format(t='Halter', s='Kurzbeschreibung'), TEXT.format(t='Mount', s='Summary')
        one = '\n---\n\n# A1 & mini\n\n4 plates.\n'
        two = one + '\n# Big\n\n- 2 plates\n'
        r, page = self.run_build(de + two, en + two)
        self.assertEqual(r.returncode, 0, r.stderr)
        for s in ('id="ent1">A1 &amp; mini<', 'id="enp1"><p>4 plates.</p><', 'id="dep2"><ul><li>2 plates</li></ul><', 'Druckprofil 2: Titel'):
            self.assertIn(s, page)
        for d, e, msg in ((two, one, 'differ in structure'), ('\n---\n\nno title\n',) * 2 + ('needs a # title',), ('\n---\n\n# Empty\n',) * 2 + ('has no description',)):
            with self.subTest(msg=msg):
                r, page = self.run_build(de + d, en + e)
                self.assertIn(msg, r.stderr)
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

    def test_printers_and_profiles(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d)
            for f, v in {'machine/One 0.4 nozzle': {'nozzle_diameter': ['0.4']}, 'machine/Two 0.4 nozzle': {'nozzle_diameter': ['0.4', '0.4']},
                         'filament/PA-PET @base': {'name': 'PA/PET', 'compatible_printers': ['One 0.4 nozzle']},
                         'filament/PETG': {'inherits': 'PA/PET', 'instantiation': 'true'},
                         'filament/Other': {'compatible_printers': ['Two 0.4 nozzle'], 'instantiation': 'true'}}.items():
                (p / f).parent.mkdir(exist_ok=True)
                (p / f'{f}.json').write_text(json.dumps(v), encoding='utf-8')
            conf = p / 'BambuStudio.conf'
            models = [{'vendor': 'BBL', 'model': m, 'nozzle_diameter': '0.2;0.4'} for m in ('One', 'Two')]
            conf.write_text(json.dumps({'models': models}) + '\n# MD5 checksum 123\n', encoding='utf-8')
            self.assertEqual(make_3mf.printers(conf, p), ['One 0.4 nozzle'])
            self.assertEqual(make_3mf.profiles(p, 'filament', 'One 0.4 nozzle'), ['PETG'])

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
