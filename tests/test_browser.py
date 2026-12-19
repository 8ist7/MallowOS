import tempfile,unittest
from pathlib import Path
from apps.browser.launch import open_args
class Browser(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root=Path(td.name)
    def test_profile(self):
        args=open_args(self.root)
        self.assertEqual(args[:2],['firefox-esr','--profile'])
        self.assertTrue(args[-1].endswith('index.html'))
        profile=Path(args[2])
        self.assertEqual(profile.stat().st_mode & 0o777,0o700)
        prefs=profile/'user.js'
        self.assertIn('browser.startup.homepage',prefs.read_text())
        prefs.write_text('custom')
        self.assertEqual(open_args(self.root,'https://example.org/',True)[-2:],['--private-window','https://example.org/'])
        self.assertEqual(prefs.read_text(),'custom')
    def test_bad_uri(self):
        for url in ['--no-sandbox','file:///etc/passwd','data:text/html,abc','javascript:1','https://a@b.org/','https://','https://a.com:bad/']:
            with self.assertRaises(ValueError):open_args(self.root,url)
    def test_unsafe_profile(self):
        profile=self.root/'mallow-browser'/'profile'
        profile.mkdir(parents=True)
        profile.chmod(0o755)
        with self.assertRaises(ValueError):open_args(self.root)
