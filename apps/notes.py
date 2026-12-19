#!/usr/bin/python3
import os
from pathlib import Path
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, Gio

ROOT = Path(os.getenv("XDG_DATA_HOME") or Path.home()/".local/share")/"mallow-notes"

def target(title):
    title = title.strip()
    if not title or len(title)>80 or "/" in title or not title.isprintable() or title.startswith("."):
        raise ValueError("Choose a visible name of 1–80 characters without slashes.")
    path = ROOT/(title+".md")
    if path.is_symlink():
        raise ValueError("Links cannot be edited.")
    return path

def save(title, body, previous=None):
    path = target(title)
    if previous is None:
        with path.open("xb") as f:
            f.write(body.encode())
    else:
        Gio.File.new_for_path(str(path)).replace_contents(body.encode(), previous, False, Gio.FileCreateFlags.PRIVATE, None)
    return read(title)[1]

def read(title):
    _, data, version = Gio.File.new_for_path(str(target(title))).load_contents(None)
    return data.decode(), version

class Notes(Gtk.Window):
    def __init__(self):
        super().__init__(title="Mallow Notes")
        ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.set_default_size(740,490)
        self.current = self.version = None
        box = Gtk.Box(orientation=1, spacing=10, margin=16)
        self.add(box)
        row = Gtk.Box(spacing=8)
        box.pack_start(row,False,False,0)
        self.name = Gtk.Entry(placeholder_text="Note title")
        row.pack_start(self.name,True,True,0)
        for label, action in [("New",self.new),("Save",self.store),("Export",self.export)]:
            b=Gtk.Button(label=label)
            b.connect("clicked",action)
            row.add(b)
        self.query = Gtk.SearchEntry(placeholder_text="Search titles and text")
        box.pack_start(self.query,False,False,0)
        body=Gtk.Box(spacing=12)
        box.add(body)
        self.items=Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        self.editor=Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR,left_margin=14,top_margin=12,right_margin=14)
        self.buf=self.editor.get_buffer()
        for child,expand in [(self.items,False),(self.editor,True)]:
            sc=Gtk.ScrolledWindow(min_content_width=190)
            sc.add(child)
            body.pack_start(sc,expand,True,0)
        self.status=Gtk.Label(label="Markdown · Ctrl+S to save locally",xalign=0,wrap=True)
        box.pack_end(self.status,False,False,0)
        self.query.connect("search-changed",self.refresh)
        self.connect("delete-event",lambda *_:not self.leave())
        self.connect("key-press-event",self.key)
        self.refresh()

    def key(self,_,e):
        if e.state & Gdk.ModifierType.CONTROL_MASK and e.keyval==Gdk.KEY_s:
            self.store()
            return True
        return False

    def leave(self):
        if not self.buf.get_modified() and self.name.get_text()==(self.current or ""):
            return True
        d=Gtk.MessageDialog(transient_for=self,modal=True,text="Discard unsaved changes?",buttons=Gtk.ButtonsType.YES_NO)
        result=d.run()
        d.destroy()
        return result==Gtk.ResponseType.YES

    def new(self,*_,title=None):
        if not self.leave():
            return
        try:
            data,self.version=read(title) if title else ("",None)
            self.current=title
            self.name.set_text(title or "")
            self.buf.set_text(data)
            self.buf.set_modified(False)
            self.status.set_text("Change the title to save a separate copy.")
        except Exception as err:
            self.status.set_text(str(err))

    def refresh(self,*_):
        for child in self.items.get_children():
            self.items.remove(child)
        q=self.query.get_text().casefold()
        for p in sorted(ROOT.glob("*.md")):
            try:
                if p.is_symlink() or not p.is_file():
                    continue
                if q not in p.stem.casefold() and q not in read(p.stem)[0].casefold():
                    continue
                b=Gtk.Button(label=p.stem)
                b.connect("clicked",lambda _,t=p.stem:self.new(title=t))
                self.items.add(b)
            except Exception as err:
                self.status.set_text(str(err))
        self.items.show_all()

    def text(self):
        return self.buf.get_text(*self.buf.get_bounds(),True)

    def store(self,*_):
        try:
            t=self.name.get_text().strip()
            self.version=save(t,self.text(),self.version if t==self.current else None)
            self.current=t
            self.name.set_text(t)
            self.buf.set_modified(False)
            self.status.set_text("Saved locally")
            self.refresh()
        except Exception as err:
            self.status.set_text(str(err))

    def export(self,*_):
        d=Gtk.FileChooserDialog(title="Export to a new file",transient_for=self,action=Gtk.FileChooserAction.SAVE)
        d.add_buttons("Cancel",Gtk.ResponseType.CANCEL,"Export",Gtk.ResponseType.OK)
        d.set_current_name("Note.md")
        try:
            if d.run()==Gtk.ResponseType.OK:
                with open(d.get_filename(),"x",encoding="utf8") as out:
                    out.write(self.text())
                self.status.set_text("Exported")
        except Exception as err:
            self.status.set_text(str(err))
        finally:
            d.destroy()

if __name__=="__main__":
    os.umask(0o077)
    w=Notes()
    w.connect("destroy",Gtk.main_quit)
    w.show_all()
    Gtk.main()
