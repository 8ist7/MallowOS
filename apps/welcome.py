#!/usr/bin/python3
import gi
import os
import shutil
import subprocess
from pathlib import Path
gi.require_version("Gtk","3.0")
from gi.repository import Gtk,Gio

flag=Path(os.getenv("XDG_CONFIG_HOME") or Path.home()/".config")/"mallow/welcomed"

def window():
    w=Gtk.Window(title="MallowOS · Developer alpha")
    box=Gtk.Box(orientation=1,spacing=14,margin=28)
    w.add(box)
    box.add(Gtk.Image.new_from_icon_name("mallow-welcome",Gtk.IconSize.DIALOG))
    title=Gtk.Label()
    title.set_markup('<span size="xx-large" weight="bold">Welcome to MallowOS</span>')
    box.add(title)
    box.add(Gtk.Label(label="Your notes stay on this computer. No Mallow account required.\nIn a live session, export your files before shutting down."))
    msg=Gtk.Label(wrap=True)
    def run(_,cmd):
        try:
            subprocess.Popen(cmd)
        except OSError as e:
            msg.set_text(str(e))
    schema="org.gnome.desktop.interface"
    if Gio.SettingsSchemaSource.get_default().lookup(schema,True) and "GNOME" in os.getenv("XDG_CURRENT_DESKTOP",""):
        settings=Gio.Settings.new(schema)
        toggle=Gtk.CheckButton(label="Prefer dark appearance")
        toggle.set_active(settings.get_string("color-scheme")=="prefer-dark")
        toggle.connect("toggled",lambda b:settings.set_string("color-scheme","prefer-dark" if b.get_active() else "default"))
        box.add(toggle)
    for label,cmd in [("Write a note",["mallow-notes"]),("Accessibility",["gnome-control-center","universal-access"]),("Privacy",["gnome-control-center","privacy"]),("Software & updates",["gnome-software"])]:
        if shutil.which(cmd[0]):
            b=Gtk.Button(label=label)
            b.connect("clicked",run,cmd)
            box.add(b)
    def finish(_):
        try:
            flag.parent.mkdir(parents=True,exist_ok=True)
            flag.touch()
            w.destroy()
        except OSError as err:
            msg.set_text(str(err))
    b=Gtk.Button(label="Finish setup")
    b.connect("clicked",finish)
    box.add(msg)
    box.add(b)
    return w

if __name__=="__main__":
    import sys
    if "--first-run" not in sys.argv or not flag.exists():
        w=window()
        w.connect("destroy",Gtk.main_quit)
        w.show_all()
        Gtk.main()
