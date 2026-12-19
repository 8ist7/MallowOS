import unittest,json,re
from pathlib import Path

class Distribution(unittest.TestCase):
    def test_roster(self):
        names=[row.split()[0] for row in Path('apps/engines').read_text().splitlines()]
        self.assertEqual(len(set(names)),51)
        self.assertEqual(names,re.findall(r'^## \d\d Mallow(\w+)',Path('status/feature-matrix.md').read_text(),re.M))
        self.assertEqual(names,list(json.loads(Path('apps/desktop.json').read_text())))

    def test_engine_inventory(self):
        inventory={row.split()[0] for row in Path('status/engine-packages.txt').read_text().splitlines()}
        for row in Path('apps/engines').read_text().splitlines():
            for engine in row.split()[1:]:
                if engine!='-':self.assertIn(engine,inventory)

    def test_independent_file_verifier(self):
        from apps.tasks import actions
        self.assertEqual([fn.__name__ for _,_,fn in actions['Verify']],['manifest','validate_download'])
        self.assertIn('Verify -',Path('apps/engines').read_text().splitlines())
        self.assertEqual(json.loads(Path('apps/desktop.json').read_text())['Verify'],[])
        for p in Path('apps').rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts:
                self.assertNotIn('mallow'+'share',p.read_text().lower(),p)
