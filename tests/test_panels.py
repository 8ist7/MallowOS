"""Exercise one real GTK task per panel. External devices are never contacted."""
import sys, tempfile, time, os, unittest, threading, inspect
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import patch
from PIL import Image
from gi.repository import GLib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'apps'))
import panel, tasks

class Local(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'hello')

class Windows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        server=HTTPServer(('127.0.0.1',0),Local)
        cls.addClassCleanup(server.server_close)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        cls.addClassCleanup(server.shutdown)
        url='http://127.0.0.1:'+str(server.server_port)
        folder=tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        old=os.getcwd()
        cls.addClassCleanup(os.chdir,old)
        os.chdir(folder.name)
        env=patch.dict(os.environ,{'XDG_DATA_HOME':folder.name,'XDG_CONFIG_HOME':folder.name})
        env.start()
        cls.addClassCleanup(env.stop)
        Path('a.txt').write_text('hello')
        Path('song').mkdir()
        Path('dest').mkdir()
        Path('source.py').write_text('pass')
        Path('in.csv').write_text('a,b\n1,2')
        Image.new('RGB',(32,32),'blue').save('i.jpg')
        tasks.scan('i.jpg','0','s.pdf')
        tasks.beat('K.H.','120','song/song.wav')
        tasks.run('ffmpeg','-v','error','-f','lavfi','-i','testsrc2=size=128x96:duration=1','video.mkv')
        tox='01'*32+'00'*6
        cls.samples={
          'Drop':('verify','a.txt'),'PDF':('merge','s.pdf','s.pdf','m.pdf'),
          'Office':('document','test','doc.odt'),'Mail':('letter','test@example.invalid','subject','message','a.txt','m.eml'),
          'Calendar':('calendar','Event','2028-01-01','e.ics'),'Board':('board','Plan','a|b','b.svg'),
          'Convert':('photo','i.jpg','convert.png'),'Search':('search','.','hello'),
          'Scan':('scan','i.jpg','0','doc.pdf'),'Print':('testpage','print.pdf'),
          'Translate':('translate','eng-spa','Hello'),'Studio':('trim','video.mkv','0','0.4','export.webm'),
          'Capture':('capture','desktop.png'),'Play':('probe','song/song.wav'),
          'Music':('playlist','song','playlist.m3u8'),'Photos':('photo','i.jpg','photo.png','90'),
          'Beat':('beat','KH','110','beat.wav'),'Voice':('voice','song/song.wav','voice.wav'),
          'Cast':('cast',),'Games':('games',''),'Chat':('tox',tox),'Connect':('paired',),
          'Verify':('manifest','a.txt','manifest.json'),'Space':('store','a.txt'),'Download':('download',url,'save.txt'),
          'Meet':('tox',tox),'Remote':('remote','example.invalid','rdp.remmina'),
          'Sync':('sync','song','dest','COPY'),'Browser':('bookmark','A','https://example.invalid','bm.html'),
          'Code':('syntax','source.py'),'Terminal':('shells',),'Lab':('lesson','600'),
          'DB':('db','in.csv','sqlite.db'),'Web':('web','dest','Website'),'Auto':('workflow','a.txt','job','COPY'),
          'API':('api',url,'GET',''),'XRay':('processes',),'AI':('capacity',),'VM':('disk','1','vm.qcow2'),
          'Shield':('shield','a.txt',tasks.digest('a.txt')),'Vault':('vault','a.txt','encrypted','temporary testing secret'),
          'Undo':('compare','a.txt','source.py'),'Fix':('audit',),'Backup':('backup','a.txt','dest'),
          'Monitor':('monitor',),'Privacy':('startup',),'Store':('packages','dpkg'),'Settings':('settings',),
          'Rescue':('rescue',),'Explorer':('copy','a.txt','copied.txt')}
        assert set(cls.samples)==set(tasks.actions)==set(panel.desktops)-{'Notes'}

    def exercise(self,app):
        w=panel.Panel(app)
        self.addCleanup(w.destroy)
        w.show_all()
        fn,*args=self.samples[app]
        for idx,(_,fields,action) in enumerate(tasks.actions[app]):
            inspect.signature(action).bind(*fields)
            if action.__name__==fn and len(args)==len(fields): index=idx
        w.select.set_active(index)
        if any('(optional)' not in f for f in w.fields):
            w.go.clicked()
            self.assertIn('required',w.result.get_text(*w.result.get_bounds(),True))
        for entry,value in zip(w.entries,args): entry.set_text(value)
        w.go.clicked()
        deadline=time.monotonic()+20
        while w.busy and time.monotonic()<deadline:
            GLib.MainContext.default().iteration(False)
            time.sleep(.004)
        self.assertFalse(w.busy)
        result=w.result.get_text(*w.result.get_bounds(),True)
        self.assertFalse(result.startswith(('Error:','Fill in','No output')),result)
        self.assertTrue(result)

for key in tasks.actions:
    setattr(Windows,'test_'+key,lambda self,name=key:self.exercise(name))
