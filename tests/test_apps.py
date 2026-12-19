import os, tempfile, unittest
from pathlib import Path
from apps import notes, welcome
from gi.repository import Gtk,GLib

class Apps(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        notes.ROOT=Path(tmp.name)/"notes"
        welcome.flag=Path(tmp.name)/"welcome"
        self.w=notes.Notes()
        self.w.show_all()
        self.addCleanup(self.w.destroy)

    def test_roundtrip(self):
        w=self.w
        w.name.set_text("नमस्ते")
        w.buf.set_text("One\n# Two")
        w.store()
        w.new()
        w.new(title="नमस्ते")
        self.assertEqual(w.text(),"One\n# Two")
        w.buf.set_text("three")
        w.store()
        self.assertEqual(notes.read("नमस्ते")[0],"three")
        for q,n in [("four",0),("THREE",1)]:
            w.query.set_text(q)
            w.refresh()
            self.assertEqual(len(w.items.get_children()),n)

    def test_invalid(self):
        for title in ("","../escape",".hidden","a/b"):
            with self.assertRaises(ValueError):
                notes.save(title,"x")
        notes.save("a","")
        with self.assertRaises(FileExistsError):
            notes.save("a","lost")
        notes.target("link").symlink_to(notes.target("a"))
        with self.assertRaises(ValueError):
            notes.read("link")
        with self.assertRaises(GLib.Error):
            notes.save("a","lost","wrong-version")
        self.assertEqual(notes.read("a")[0],"")

    def test_permission(self):
        if os.getuid()==0:
            self.skipTest("Run tests unprivileged")
        notes.ROOT.chmod(0o500)
        try:
            self.w.name.set_text("blocked")
            self.w.store()
            self.assertIn("Permission",self.w.status.get_text())
        finally:
            notes.ROOT.chmod(0o700)

    def test_welcome(self):
        w=welcome.window()
        w.show_all()
        for b in w.get_child().get_children():
            if isinstance(b,Gtk.Button) and b.get_label()=="Finish setup":
                b.clicked()
        self.assertTrue(welcome.flag.exists())
