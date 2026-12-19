#!/usr/bin/python3
import json, os, sys, threading
from pathlib import Path
import gi
gi.require_version('Gtk','3.0')
from gi.repository import Gtk,Gio,GLib
from tasks import actions

ROOT=Path(__file__).parent
desktops=json.loads((ROOT/'desktop.json').read_text())

class Panel(Gtk.Window):
    def __init__(self,app):
        super().__init__(title='Mallow '+app)
        self.app=app
        self.busy=False
        self.closed=False
        self.set_default_size(680,530)
        frame=Gtk.Box(orientation=1,spacing=12,margin=22)
        self.add(frame)
        title=Gtk.Label(xalign=0)
        title.set_markup(f'<span size="xx-large" weight="bold">Mallow {app}</span>    Developer preview')
        frame.pack_start(title,False,False,0)
        self.tools=Gtk.Box(orientation=1,spacing=10)
        frame.pack_start(self.tools,False,False,0)
        links=Gtk.Box(spacing=6)
        self.tools.add(links)
        for key in desktops[app]:
            try: info=Gio.DesktopAppInfo.new(key)
            except TypeError: continue
            if info:
                button=Gtk.Button(label='Open '+info.get_display_name())
                button.connect('clicked',self.launch,info)
                links.add(button)
        self.select=Gtk.ComboBoxText()
        for label,_,_ in actions[app]:
            self.select.append_text(label)
        self.tools.add(self.select)
        self.inputs=Gtk.Box(orientation=1,spacing=6)
        self.tools.add(self.inputs)
        self.select.connect('changed',self.change)
        self.go=Gtk.Button(label='Run selected task')
        self.go.get_style_context().add_class('suggested-action')
        self.go.connect('clicked',self.execute)
        self.tools.add(self.go)
        self.view=Gtk.TextView(editable=False,wrap_mode=Gtk.WrapMode.WORD_CHAR,left_margin=10,right_margin=10,top_margin=10)
        self.result=self.view.get_buffer()
        scroll=Gtk.ScrolledWindow(min_content_height=110)
        scroll.add(self.view)
        frame.add(scroll)
        self.select.set_active(0)
        self.connect('delete-event',lambda *_:self.busy)
        self.connect('destroy',self.on_close)
        group=Gtk.AccelGroup()
        self.add_accel_group(group)
        key,mods=Gtk.accelerator_parse('<Control>Return')
        self.go.add_accelerator('clicked',group,key,mods,Gtk.AccelFlags.VISIBLE)

    def on_close(self,*_):
        self.closed=True

    def launch(self,b,info):
        try:
            info.launch([],None)
        except Exception as e:
            self.result.set_text(str(e))

    def change(self,*_):
        for row in self.inputs.get_children():
            row.destroy()
        _,self.fields,self.fn=actions[self.app][self.select.get_active()]
        self.entries=[]
        for name in self.fields:
            row=Gtk.Box(spacing=6)
            row.pack_start(Gtk.Label(label=name,xalign=0),False,False,0)
            e=Gtk.Entry(visibility=name!='Password')
            e.get_accessible().set_name(name)
            self.entries.append(e)
            row.pack_start(e,True,True,0)
            if name.split()[0] in ('Folder','New','File'):
                b=Gtk.Button(label='Browse…')
                b.connect('clicked',self.pick,name,e)
                row.add(b)
            self.inputs.add(row)
        self.inputs.show_all()
        self.result.set_text('Ctrl+Enter runs the selected task. Use trusted inputs. Output paths must be new.\n'+
            ('The selected action may communicate with other devices or services.' if self.app in ['API','Download','Drop','Connect','Print','Scan'] else 'External applications have their own network and privacy settings.'))

    def pick(self,_,name,e):
        action={'New':Gtk.FileChooserAction.SAVE,'Folder':Gtk.FileChooserAction.SELECT_FOLDER,'File':Gtk.FileChooserAction.OPEN}[name.split()[0]]
        d=Gtk.FileChooserDialog(transient_for=self,title=name,action=action)
        d.add_buttons('Cancel',Gtk.ResponseType.CANCEL,'Choose',Gtk.ResponseType.OK)
        if d.run()==Gtk.ResponseType.OK:
            e.set_text(d.get_filename())
        d.destroy()

    def execute(self,*_):
        if self.busy: return
        args=[e.get_text() for e in self.entries]
        for name,e in zip(self.fields,self.entries):
            if name=='Password': e.set_text('')
        if any(not val.strip() and '(optional)' not in name for name,val in zip(self.fields,args)):
            self.result.set_text('Fill in the required fields.')
            return
        self.busy=True
        self.tools.set_sensitive(False)
        self.result.set_text('Working…')
        def worker():
            try: answer=self.fn(*args)
            except Exception as err: answer='Error: '+(str(err) or type(err).__name__)
            GLib.idle_add(self.done,answer)
        threading.Thread(target=worker).start()

    def done(self,answer):
        self.busy=False
        if not self.closed:
            self.tools.set_sensitive(True)
            self.result.set_text(str(answer).replace('\x00','�')[:100000] or 'No output returned.')

if __name__=='__main__':
    os.umask(0o077)
    win=Panel(sys.argv[1])
    win.connect('destroy',Gtk.main_quit)
    win.show_all()
    Gtk.main()
