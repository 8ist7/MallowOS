import configparser, hashlib, json, os, sqlite3, subprocess, tempfile, threading, unittest, wave, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch
from http.server import BaseHTTPRequestHandler, HTTPServer
from email import message_from_bytes
from PIL import Image
from apps import tasks as t

class Suite(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.base=Path(td.name)
        old=os.getcwd()
        os.chdir(td.name)
        self.addCleanup(os.chdir,old)
        self.env=patch.dict(os.environ,{'XDG_DATA_HOME':td.name,'XDG_CONFIG_HOME':td.name})
        self.env.start()
        self.addCleanup(self.env.stop)
        Path('hello.txt').write_text('नमस्ते World')
        Path('out').mkdir()
        Image.new('RGB',(70,30),'red').save('image.jpg')

    def test_office_board(self):
        t.document('A & B','x.odt')
        with zipfile.ZipFile('x.odt') as z:
            self.assertEqual(z.read('mimetype'),b'application/vnd.oasis.opendocument.text')
            self.assertIn('A & B',list(ET.fromstring(z.read('content.xml')).itertext()))
        t.board('A & B','<sample>|two','board.svg')
        self.assertIn('<sample>',list(ET.parse('board.svg').getroot().itertext()))

    def test_calendar_mail(self):
        t.calendar('A;B','2028-02-29','day.ics')
        self.assertIn(b'DTSTART;VALUE=DATE:20280229\r\nSUMMARY:A\\;B',Path('day.ics').read_bytes())
        with self.assertRaises(ValueError): t.calendar('A','2027-02-29','no')
        t.letter('test@example.invalid','test','body','hello.txt','msg.eml')
        msg=message_from_bytes(Path('msg.eml').read_bytes())
        self.assertEqual(msg.get_payload()[1].get_payload(decode=True),Path('hello.txt').read_bytes())
        with self.assertRaises(ValueError): t.letter('a\nBcc: b','s','b','hello.txt','bad')

    def test_scan_pdf_print(self):
        t.scan('image.jpg','0','scan.pdf')
        t.testpage('print.pdf')
        t.merge('scan.pdf','print.pdf','both.pdf')
        self.assertRegex(t.run('/usr/bin/pdfinfo','both.pdf'),r'Pages:\s+2\b')
        with self.assertRaises(ValueError): t.merge('hello.txt','print.pdf','bad.pdf')
        self.assertFalse(Path('bad.pdf').exists())

    @unittest.skipUnless(os.getenv('MALLOW_TEST_SCANNER')=='yes','Requires configured virtual SANE test backend')
    def test_virtual_scanner(self):
        t.acquire('test:0','sample.png')
        with Image.open('sample.png') as im: im.verify()

    def test_image_search(self):
        t.photo('image.jpg','new.png','90')
        with Image.open('new.png') as im: self.assertEqual(im.size,(30,70))
        t.photo('image.jpg','other.png')
        with self.assertRaises(FileExistsError): t.photo('image.jpg','other.png')
        Path('.hidden.txt').write_text('world')
        Path('link.txt').symlink_to('hello.txt')
        self.assertEqual(t.search('.','WORLD'),'hello.txt')

    def test_translation(self):
        self.assertIn('hola',t.translate('eng-spa','Hello world').lower())
        self.assertIn('world',t.translate('spa-eng','Hola mundo').lower())
        with self.assertRaises(ValueError): t.translate('bad','x')

    def test_audio(self):
        t.beat('K.H.K.H.','120','loop.wav')
        with wave.open('loop.wav') as w:self.assertGreater(w.getnframes(),20000)
        t.voice('loop.wav','filtered.wav')
        t.voice('loop.wav','quiet.wav','-6')
        self.assertIn('pcm_s16le',t.probe('filtered.wav'))
        t.playlist('.','songs.m3u8')
        self.assertIn('loop.wav',Path('songs.m3u8').read_text())
        with self.assertRaises(ValueError): t.beat('bad','90','x')

    def test_video(self):
        t.run('ffmpeg','-v','error','-f','lavfi','-i','testsrc2=size=128x96:duration=2','source.mkv')
        t.trim('source.mkv','0.5','0.6','trim.webm')
        self.assertIn('vp9',t.probe('trim.webm'))
        t.run('ffmpeg','-v','error','-xerror','-i','trim.webm','-f','null','-')
        self.assertAlmostEqual(float(t.run('ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','trim.webm')),.6,delta=.06)

    def test_capture(self):
        t.capture('screen.png')
        with Image.open('screen.png') as im:self.assertGreater(im.width,100)

    def test_verify_drop_space(self):
        self.assertEqual(t.verify('hello.txt'),hashlib.sha256(Path('hello.txt').read_bytes()).hexdigest())
        t.manifest('hello.txt','receipt.json')
        dst=t.store('hello.txt')
        self.assertEqual(Path(dst).read_bytes(),Path('hello.txt').read_bytes())
        self.assertIn('Matches',t.validate_download(dst,'receipt.json'))
        with self.assertRaises(ValueError):t.validate_download('image.jpg','receipt.json')
        with self.assertRaises(FileExistsError):t.store('hello.txt')
        with self.assertRaises(ValueError):t.send('hello.txt','-')

    def test_remote_chat_meet(self):
        t.remote('example.invalid','example.remmina')
        config=configparser.ConfigParser()
        config.read('example.remmina')
        self.assertEqual(config['remmina']['protocol'],'RDP')
        with self.assertRaises(ValueError):t.remote('foo\nx=1','bad')
        addr='01'*32+'00'*6
        self.assertIn('01'*32,t.tox(addr))
        with self.assertRaises(ValueError):t.tox(addr[:-1]+'1')

    def test_sync(self):
        Path('src').mkdir()
        p=Path('src/x')
        p.write_bytes(b'')
        self.assertIn('x',t.sync('src','out'))
        self.assertFalse(Path('out/x').exists())
        t.sync('src','out','COPY')
        p.write_text('version2')
        t.sync('src','out','COPY')
        self.assertEqual(Path('out/x').read_bytes(),b'')
        self.assertEqual(next(Path('out').glob('x.conflict-*')).read_text(),'version2')
        self.assertEqual(t.sync('src','out','COPY'),'No changes')

    def test_network_loopback(self):
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args): pass
            def do_GET(self):
                data={'/empty':b'','/broken':b'x'}.get(self.path,'नमस्ते'.encode())
                self.send_response(200)
                self.send_header('Content-Length',str(20 if self.path=='/broken' else len(data)))
                self.end_headers()
                self.wfile.write(data)
            def do_POST(self):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(self.rfile.read(int(self.headers['Content-Length'])))
        with HTTPServer(('127.0.0.1',0),Handler) as server:
            th=threading.Thread(target=server.serve_forever,daemon=True)
            th.start()
            try:
                url='http://127.0.0.1:'+str(server.server_port)
                self.assertIn('42',t.api(url,'POST','{"id":42}'))
                t.download(url,'नमस्ते.txt')
                self.assertEqual(Path('नमस्ते.txt').read_text(),'नमस्ते')
                t.download(url+'/empty','empty')
                self.assertEqual(Path('empty').stat().st_size,0)
                with self.assertRaises(ValueError): t.download(url+'/broken','broken')
                self.assertFalse(Path('broken').exists())
                with self.assertRaises(ValueError): t.download('file:///etc/passwd','no')
            finally:
                server.shutdown()
                th.join()

    def test_browser_web(self):
        t.bookmark('<sample>','https://example.invalid/','b.html')
        self.assertIn('&lt;sample&gt;',Path('b.html').read_text())
        with self.assertRaises(ValueError): t.bookmark('X','javascript:1','bad')
        t.web('out','A & B')
        with subprocess.Popen(['/usr/bin/python3',str(Path(t.__file__).with_name('preview.py')),'out/index.html'],stdout=subprocess.PIPE,text=True) as p:
            try:
                url=p.stdout.readline().strip()
                self.assertIn('A &amp; B',t.api(url,'GET',''))
                with self.assertRaises(OSError):t.api(url+'/../hello.txt','GET','')
            finally:p.terminate()

    def test_code_lab_db(self):
        Path('ok.py').write_text('def example(): pass')
        self.assertIn('example',t.syntax('ok.py'))
        with self.assertRaises(SyntaxError): t.syntax('hello.txt')
        self.assertIn('Correct',t.lesson('600'))
        self.assertIn('Try again',t.lesson('777'))
        Path('in.csv').write_text('a,b\n1,म\n')
        t.db('in.csv','new.sqlite')
        con=sqlite3.connect('new.sqlite')
        try:self.assertEqual(con.execute('SELECT * FROM records').fetchall(),[('1','म')])
        finally:con.close()

    def test_auto_backup_undo_explorer_rescue_shield(self):
        t.workflow('hello.txt','target','PLAN')
        self.assertFalse(Path('target').exists())
        t.workflow('hello.txt','target','COPY')
        t.shield('target',t.digest('hello.txt'))
        with self.assertRaises(ValueError): t.shield('target','0'*64)
        snap=t.backup('target','out')
        Path('target').write_text('changed')
        self.assertIn('changed',t.compare(snap,'target'))
        t.copy(snap,'restore')
        t.verify('restore','hello.txt')
        with self.assertRaises(FileExistsError):t.copy(snap,'target')
        Path('out').chmod(0o500)
        try:
            with self.assertRaises(PermissionError):t.copy(snap,'out/blocked')
        finally:Path('out').chmod(0o700)

    def test_vault(self):
        secret='temporary example secret'
        t.vault('hello.txt','encrypted',secret)
        with self.assertRaises(ValueError): t.vault('encrypted','bad',secret+'x','DECRYPT')
        t.vault('encrypted','plain',secret,'DECRYPT')
        t.verify('plain','hello.txt')
        data=Path('encrypted').read_bytes()
        Path('encrypted').write_bytes(data[:-1]+bytes([data[-1]^1]))
        with self.assertRaises(ValueError):t.vault('encrypted','bad',secret,'DECRYPT')
        self.assertFalse(Path('bad').exists())

    def test_vm(self):
        t.disk('1','test.qcow2')
        info=json.loads(t.run('qemu-img','info','--output=json','test.qcow2'))
        self.assertEqual(info['virtual-size'],1024**3)
        self.assertEqual(info['format'],'qcow2')

    def test_local_diagnostics(self):
        self.assertIn('MemTotal',t.monitor())
        self.assertIn('PID',t.processes())
        self.assertIn('dpkg',t.packages('dpkg'))
        self.assertIn('org.gnome.desktop.interface',t.settings())
        self.assertIn('/bin/sh',t.shells())
        self.assertIn('MemAvailable',t.capacity())
        with self.assertRaises(ValueError):t.ask('image.jpg','sample')
        self.assertTrue(t.audit())
        self.assertIn('NAME',t.rescue())
        self.assertTrue(t.cast())
        Path('autostart').mkdir()
        Path('autostart/item.desktop').touch()
        self.assertIn('item.desktop',t.startup())
        Path('kdeconnect/device1').mkdir(parents=True)
        self.assertIn('device1',t.paired())
        self.assertTrue(t.games(''))
        with self.assertRaises(ValueError):t.game('missing example game')
