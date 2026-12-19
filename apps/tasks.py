"""Local tasks for MallowOS developer builds. No shell parsing or background listeners."""
import csv, datetime, difflib, hashlib, html, io, json, math, os, re, shutil
import sqlite3, stat, struct, subprocess, tempfile, uuid, wave, zipfile
from email.message import EmailMessage
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from PIL import Image, ImageOps

actions = {}
def task(app, label, *fields):
    def register(fn):
        actions.setdefault(app, []).append((label,fields,fn))
        return fn
    return register

def src(name):
    p=Path(name).expanduser()
    if p.is_symlink() or not p.is_file():
        raise ValueError("Select a regular file, without links.")
    return p.absolute()

def out(name):
    if not str(name).strip():
        raise ValueError("Enter a new output path.")
    p=Path(name).expanduser().absolute()
    if p.exists() or p.is_symlink():
        raise FileExistsError("Choose a different destination. Existing files are protected.")
    return p

def write(name,data):
    p=out(name)
    with tempfile.NamedTemporaryFile(dir=p.parent) as f:
        f.write(data)
        f.flush()
        os.link(f.name,p)
    return str(p)

def run(*args,stdin=None,timeout=60):
    r=subprocess.run(args,input=stdin,capture_output=True,timeout=timeout)
    if r.returncode:
        raise ValueError((r.stderr or r.stdout).decode(errors='replace')[:1000] or f'{args[0]} failed')
    return r.stdout.decode(errors='replace')

def produce(dest,suffix,command):
    p=out(dest)
    with tempfile.TemporaryDirectory(dir=p.parent) as td:
        tmp=Path(td)/('result'+suffix)
        run(*command,tmp,timeout=300)
        if tmp.stat().st_size==0:
            raise ValueError('Empty result')
        os.link(tmp,p)
    return str(p)

def digest(p):
    with src(p).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

@task('Drop','Calculate SHA-256 before sending','File')
@task('Backup','Verify a backup against its original','File','File to compare')
def verify(a,b=None):
    h=digest(a)
    if b and digest(b)!=h:
        raise ValueError('Contents differ')
    return h

@task('Drop','Send to a previously paired KDE Connect device','File','Device ID')
def send(a,device):
    if not re.fullmatch('[a-zA-Z0-9_-]{4,128}',device):
        raise ValueError('Invalid device ID')
    return run('kdeconnect-cli','--device',device,'--share',src(a)) or 'Requested transfer. Verify receipt on the other device.'

@task('Connect','List known device IDs')
@task('Drop','List known device IDs')
def devices():
    return run('kdeconnect-cli','--list-devices','--id-only') or 'No devices reported'

@task('PDF','Merge two PDFs in order','File first','File second','New PDF')
def merge(a,b,d):
    return produce(d,'.pdf',['pdfunite',src(a),src(b)])

@task('Office','Create an OpenDocument text document','Text','New ODT')
def document(text,d):
    mime='application/vnd.oasis.opendocument.text'
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:
        z.writestr('mimetype',mime)
        z.writestr('content.xml',f'<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" office:version="1.3"><office:body><office:text><text:p>{html.escape(text)}</text:p></office:text></office:body></office:document-content>')
        z.writestr('META-INF/manifest.xml',f'<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.3"><manifest:file-entry manifest:full-path="/" manifest:media-type="{mime}"/><manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/></manifest:manifest>')
    return write(d,buf.getvalue())

@task('Mail','Save unsent message with attachment','Recipient','Subject','Message','File attachment','New EML')
def letter(to,subject,text,file,d):
    msg=EmailMessage()
    msg['To']=to
    msg['Subject']=subject
    msg.set_content(text)
    p=src(file)
    msg.add_attachment(p.read_bytes(),maintype='application',subtype='octet-stream',filename=p.name)
    return write(d,msg.as_bytes())

@task('Calendar','Export all-day event','Event','Date YYYY-MM-DD','New ICS')
def calendar(title,date,d):
    day=datetime.date.fromisoformat(date)
    if not title or len(title.encode())>60 or not title.isprintable():
        raise ValueError('Enter a short single-line title')
    title=re.sub(r'([\\;,])',r'\\\1',title)
    rows=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//MallowOS//Calendar//EN','BEGIN:VEVENT',f'UID:{uuid.uuid4()}@mallow.local',datetime.datetime.now(datetime.timezone.utc).strftime('DTSTAMP:%Y%m%dT%H%M%SZ'),f'DTSTART;VALUE=DATE:{day:%Y%m%d}','SUMMARY:'+title,'END:VEVENT','END:VCALENDAR','']
    return write(d,'\r\n'.join(rows).encode())

@task('Board','Create a titled SVG board from a list','Title','Items separated by |','New SVG')
def board(title,items,d):
    lines=items.split('|')
    content=''.join(f'<rect fill="#f7eaff" x="20" y="{80+i*70}" width="740" height="58" rx="12"/><text x="42" y="{116+i*70}">{html.escape(s)}</text>' for i,s in enumerate(lines))
    return write(d,f'<svg xmlns="http://www.w3.org/2000/svg" width="780" height="{100+70*len(lines)}" font-size="22"><text x="30" y="48">{html.escape(title)}</text>{content}</svg>'.encode())

@task('Convert','Convert image to PNG','File','New PNG')
@task('Photos','Export rotated PNG without source metadata','File','New PNG','Clockwise degrees')
def photo(a,d,angle='0'):
    with Image.open(src(a)) as im:
        im=ImageOps.exif_transpose(im).convert('RGBA').rotate(-int(angle),expand=True)
        im.info.clear()
        buf=io.BytesIO()
        im.save(buf,'PNG')
        return write(d,buf.getvalue())

@task('Scan','Deskew manually and export grayscale PDF','File image','Counterclockwise degrees','New PDF')
def scan(a,angle,d):
    with Image.open(src(a)) as im:
        buf=io.BytesIO()
        ImageOps.grayscale(im).rotate(float(angle),expand=True,fillcolor=255).save(buf,'PDF',resolution=150)
        return write(d,buf.getvalue())

@task('Scan','List SANE scanners')
def scanners():
    return run('scanimage','-L')

@task('Print','Read CUPS printers and job status')
def printers():
    return run('lpstat','-t')

@task('Print','Generate a printer test page','New PDF')
def testpage(d):
    from PIL import ImageDraw
    page=Image.new('RGB',(1240,1754),'white')
    pen=ImageDraw.Draw(page)
    pen.text((90,100),'MallowOS  /  Print test',fill='black',font_size=66)
    for i,c in enumerate(['cyan','magenta','yellow','black','gray']):
        pen.rectangle((90,300+i*240,1150,480+i*240),fill=c)
    buf=io.BytesIO()
    page.save(buf,'PDF',resolution=150)
    return write(d,buf.getvalue())

@task('Translate','Translate offline with Apertium','Direction eng-spa or spa-eng','Text')
def translate(mode,text):
    if mode not in ('eng-spa','spa-eng'):
        raise ValueError('Unsupported language pair')
    return run('apertium','-u',mode,stdin=text.encode())

@task('Search','Search visible text files in one selected folder','Folder','Phrase')
def search(folder,q):
    if not q.strip():
        raise ValueError('Enter a phrase')
    hits=[]
    for p in Path(folder).iterdir():
        if p.name.startswith('.') or p.is_symlink() or not p.is_file(): continue
        if p.suffix.lower() in ('.txt','.md','.csv','.py') and p.stat().st_size<=2000000:
            if q.casefold() in p.read_text(errors='replace').casefold():
                hits.append(p.name)
    return '\n'.join(sorted(hits)) or 'No matches'

def ff(a,*options):
    return ['ffmpeg','-nostdin','-v','error','-protocol_whitelist','file','-i',src(a),*options]

@task('Studio','Trim video and export to VP9 WebM','File video','Start seconds','Duration seconds','New WebM')
def trim(a,start,duration,d):
    if not (0<=float(start)<86400 and 0<float(duration)<=86400):
        raise ValueError('Invalid time range')
    return produce(d,'.webm',ff(a,'-ss',start,'-t',duration,'-c:v','libvpx-vp9','-c:a','libopus'))

@task('Voice','Reduce noise and export PCM WAV','File recording','New WAV')
@task('Convert','Extract PCM audio as WAV','File media','New WAV','Gain in dB')
def voice(a,d,gain=None):
    effect='afftdn' if gain is None else f'volume={float(gain)}dB'
    return produce(d,'.wav',ff(a,'-vn','-af',effect,'-c:a','pcm_s16le'))

@task('Capture','Capture X11 desktop in 3 seconds','New PNG')
def capture(d):
    import time
    from PIL import ImageGrab
    if os.getenv('XDG_SESSION_TYPE')=='wayland' or os.getenv('WAYLAND_DISPLAY'):
        raise ValueError('Use GNOME screenshot controls on Wayland.')
    time.sleep(3)
    buf=io.BytesIO()
    ImageGrab.grab(xdisplay=os.environ['DISPLAY']).save(buf,'PNG')
    return write(d,buf.getvalue())

@task('Play','Inspect streams and duration','File media')
def probe(a):
    return run('ffprobe','-protocol_whitelist','file','-v','error','-show_streams','-show_format',src(a))

@task('Music','Build an M3U8 playlist from one folder','Folder','New M3U8')
def playlist(folder,d):
    entries=[str(p.absolute()) for p in sorted(Path(folder).iterdir()) if not p.is_symlink() and p.is_file() and p.suffix.lower() in ('.mp3','.flac','.ogg','.wav','.m4a') and '\n' not in str(p) and '\r' not in str(p)]
    if not entries: raise ValueError('No music found')
    return write(d,('#EXTM3U\n'+'\n'.join(entries)+'\n').encode())

@task('Beat','Render a drum loop as WAV','Pattern K kick H hat . rest','Tempo BPM','New WAV')
def beat(pattern,bpm,d):
    if not re.fullmatch('[KH.]{1,64}',pattern) or not 40<=int(bpm)<=240:
        raise ValueError('Use up to 64 steps and 40–240 BPM.')
    buf=io.BytesIO()
    with wave.open(buf,'wb') as w:
        w.setparams((1,2,22050,0,'NONE',''))
        for step in pattern:
            for i in range(int(22050*15/int(bpm))):
                t=i/22050
                x={'K':math.sin(380*t)*math.exp(-21*t),'H':math.sin(17777*t)*math.exp(-65*t),'.':0}[step]
                w.writeframesraw(struct.pack('<h',int(27000*x)))
    return write(d,buf.getvalue())

@task('Cast','Check available wireless interfaces for Miracast')
def cast():
    return '\n'.join(p.name for p in Path('/sys/class/net').glob('*') if (p/'wireless').exists()) or 'No wireless interface detected. Miracast requires Wi-Fi Direct.'

@task('Games','Search installed desktop games','Name filter (optional)')
def games(q):
    import gi
    gi.require_version('Gio','2.0')
    from gi.repository import Gio
    return '\n'.join(sorted(a.get_name() for a in Gio.AppInfo.get_all() if a.should_show() and 'Game' in (getattr(a,'get_categories',lambda:None)() or '').split(';') and q.casefold() in a.get_name().casefold())) or 'No matching installed games'

@task('Chat','Check Tox address checksum before adding in qTox','Public Tox ID')
@task('Meet','Check Tox call contact before adding in qTox','Public Tox ID')
def tox(address):
    raw=bytes.fromhex(address)
    if len(raw)!=38 or not any(raw[:32]): raise ValueError('Invalid Tox ID')
    check=[0,0]
    for i,x in enumerate(raw[:-2]): check[i%2]^=x
    if bytes(check)!=raw[-2:]: raise ValueError('Checksum mismatch')
    return 'Public key (verify with contact separately)\n'+raw[:32].hex().upper()

@task('Connect','Check local KDE Connect pairing records')
def paired():
    base=Path(os.getenv('XDG_CONFIG_HOME',Path.home()/'.config'))/'kdeconnect'
    return '\n'.join(sorted(p.name for p in base.glob('*') if p.is_dir() and not p.is_symlink())) or 'No local device folders. Open KDE Connect to pair.'

@task('Space','Import a file into local storage','File')
def store(a):
    p=src(a)
    base=Path(os.getenv('XDG_DATA_HOME',Path.home()/'.local/share'))/'mallow-space'
    base.mkdir(parents=True,mode=0o700,exist_ok=True)
    if base.is_symlink() or base.stat().st_mode & 0o077:
        raise ValueError('Storage folder must be private')
    return copy(p,base/p.name)

def http(url,method='GET',text=''):
    parts=urlsplit(url)
    if not parts.hostname or parts.username is not None or not (parts.scheme=='https' or (parts.scheme=='http' and parts.hostname in ('localhost','127.0.0.1','::1'))):
        raise ValueError('Use HTTPS or local loopback HTTP without credentials')
    if method not in ('GET','POST','PUT','PATCH','HEAD'): raise ValueError('Unsupported method')
    from urllib.request import build_opener, HTTPRedirectHandler
    class NoRedirect(HTTPRedirectHandler):
        def redirect_request(self,*args): return None
    req=Request(url,method=method,data=text.encode() if method in ('POST','PUT','PATCH') else None,headers={'Content-Type':'application/json'})
    return build_opener(NoRedirect).open(req,timeout=15)

@task('Download','Download without redirects to a new file','URL','New file')
def download(url,d):
    p=out(d)
    with http(url) as r,tempfile.NamedTemporaryFile(dir=p.parent) as f:
        if r.status!=200: raise ValueError('Expected a full response')
        shutil.copyfileobj(r,f)
        if r.headers.get('Content-Length') and int(r.headers['Content-Length'])!=f.tell():
            raise ValueError('Transfer interrupted')
        f.flush()
        os.link(f.name,p)
    return digest(p)

@task('API','Send JSON request without redirects','URL','Method','JSON body (optional)')
def api(url,method,text):
    if text: json.loads(text)
    with http(url,method.upper(),text) as r:
        return f'HTTP {r.status}\n'+r.read(65536).decode(errors='replace')

@task('Remote','Create interactive Remmina RDP profile without credentials','Hostname','New .remmina profile')
def remote(host,d):
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9.-]{0,252}',host): raise ValueError('Invalid hostname')
    return write(d,f'[remmina]\nname={host}\nprotocol=RDP\nserver={host}\n'.encode())

@task('Explorer','Copy a file without replacing anything','File','New file')
@task('Space','Export a selected file','File','New file')
@task('Rescue','Recover a readable file to a separate location','File','New file')
@task('Undo','Snapshot or restore to a new location','File','New file')
@task('Backup','Restore into a new file','File','New file')
def copy(a,d):
    p=out(d)
    with src(a).open('rb') as f,tempfile.NamedTemporaryFile(dir=p.parent) as tmp:
        shutil.copyfileobj(f,tmp)
        tmp.flush()
        if digest(tmp.name)!=digest(a): raise ValueError('Verification failed')
        os.link(tmp.name,p)
    return str(p)

@task('Sync','Preview one-way folder sync without deletions','Folder source','Folder destination')
@task('Sync','Copy changes and preserve conflicts','Folder source','Folder destination','Type COPY')
def sync(a,b,commit=None):
    if commit not in (None,'COPY'): raise ValueError('Type COPY')
    source,dest=Path(a).resolve(strict=True),Path(b).resolve(strict=True)
    if not dest.is_dir() or source==dest: raise ValueError('Choose two different folders')
    log=[]
    for p in sorted(source.iterdir()):
        if p.name.startswith('.') or not p.is_file() or p.is_symlink(): continue
        t=dest/p.name
        if t.is_symlink(): raise ValueError('Link destination blocked')
        if t.exists():
            if digest(p)==digest(t): continue
            t=dest/(p.name+'.conflict-'+digest(p))
            if t.exists() and digest(t)==digest(p): continue
        if commit: copy(p,t)
        log.append(str(t))
    return '\n'.join(log) or 'No changes'

@task('Browser','Export a bookmark to browser import HTML','Title','HTTPS URL','New HTML')
def bookmark(title,url,d):
    if urlsplit(url).scheme!='https' or not urlsplit(url).hostname: raise ValueError('Use HTTPS')
    return write(d,f'<!DOCTYPE NETSCAPE-Bookmark-file-1>\n<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">\n<TITLE>Bookmarks</TITLE>\n<H1>Bookmarks</H1>\n<DL><p>\n<DT><A HREF="{html.escape(url)}">{html.escape(title)}</A>\n</DL><p>'.encode())

@task('Code','Check Python syntax without running code','File Python')
def syntax(a):
    import ast
    tree=ast.parse(src(a).read_bytes())
    return 'Syntax valid\n'+'\n'.join(f'{n.lineno}  {n.name}' for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.ClassDef)))

@task('Terminal','List supported local login shells')
def shells():
    return '\n'.join(x for x in Path('/etc/shells').read_text().splitlines() if x.startswith('/') and os.access(x,os.X_OK))

@task('Lab','Practice permissions on a disposable file','Octal mode to allow owner read/write only')
def lesson(mode):
    if not re.fullmatch('[0-7]{3}',mode): raise ValueError('Enter three octal digits')
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)/'lesson'
        p.touch()
        p.chmod(int(mode,8))
        return stat.filemode(p.stat().st_mode)+(' Correct' if mode=='600' else ' Try again. Read = 4, write = 2, owner first.')

@task('DB','Import CSV into new SQLite table records','File CSV','New SQLite')
def db(a,d):
    p=out(d)
    with src(a).open(encoding='utf-8-sig',newline='') as f,tempfile.TemporaryDirectory(dir=p.parent) as td:
        rows=csv.reader(f)
        cols=next(rows,[])
        if not cols or any(not s for s in cols): raise ValueError('Missing header')
        names=','.join('"'+s.replace('"','""')+'" TEXT' for s in cols)
        tmp=Path(td)/'data'
        con=sqlite3.connect(tmp)
        try:
            con.execute('CREATE TABLE records('+names+')')
            con.executemany('INSERT INTO records VALUES ('+','.join('?' for _ in cols)+')',rows)
            con.commit()
        finally: con.close()
        os.link(tmp,p)
    return str(p)

@task('Web','Create static HTML starter in selected folder','Folder','Page title')
def web(folder,title):
    title=html.escape(title)
    return write(Path(folder)/'index.html',f'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{title}</title><h1>{title}</h1>'.encode())

@task('Auto','Preview or execute a verified copy workflow','File','New file','Mode PLAN or COPY')
def workflow(a,d,mode):
    if mode=='PLAN': return f'{src(a)} → {out(d)}\nSHA-256 {digest(a)}'
    if mode!='COPY': raise ValueError('Use PLAN or COPY')
    return copy(a,d)

@task('XRay','Inspect process tree for current user')
def processes():
    return run('ps','-u',str(os.getuid()),'--forest','-o','pid,ppid,pcpu,rss,comm')

@task('AI','Ask local llama.cpp without tools or downloads','File GGUF model','Question')
def ask(model,question):
    p=src(model)
    with p.open('rb') as f:
        if f.read(4)!=b'GGUF': raise ValueError('Select a trusted GGUF model')
    return run('llama-cli','-m',p,'-p',question,'-n','256','--no-conversation',timeout=300)

@task('AI','Inspect CPU and available memory for local inference')
def capacity():
    return str(os.cpu_count())+' logical CPUs\n'+next(x for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:'))+'\nRuntime: '+str(shutil.which('llama-cli') or 'llama-cli absent')

@task('VM','Create a new sparse virtual disk','Size GiB','New QCOW2')
def disk(size,d):
    if not 1<=int(size)<=512: raise ValueError('Choose 1–512 GiB')
    p=out(d)
    with tempfile.TemporaryDirectory(dir=p.parent) as td:
        tmp=Path(td)/'vm'
        run('qemu-img','create','-f','qcow2',tmp,str(int(size))+'G')
        run('qemu-img','check','-f','qcow2',tmp)
        os.link(tmp,p)
    return str(p)

@task('Shield','Compare file with trusted SHA-256','File','Expected SHA-256')
def shield(a,h):
    if digest(a)!=h.lower(): raise ValueError('Mismatch. Do not use this file until verified.')
    return 'Digest matches. This does not establish publisher identity.'

@task('Vault','Encrypt a small file using Scrypt and AES-GCM','File','New encrypted file','Password')
@task('Vault','Decrypt to a new file','File encrypted','New plaintext file','Password','Type DECRYPT')
def vault(a,d,password,opening=None):
    from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.exceptions import InvalidTag
    if len(password)<12 or opening not in (None,'DECRYPT'): raise ValueError('Use at least 12 characters and confirm decryption.')
    p=src(a)
    if p.stat().st_size>32*1024**2+(48 if opening else 0): raise ValueError('32 MiB limit')
    raw=p.read_bytes()
    header=raw[:32] if opening else b'MLV1'+os.urandom(28)
    if not header.startswith(b'MLV1') or len(header)!=32: raise ValueError('Invalid format')
    key=Scrypt(salt=header[4:20],length=32,n=2**16,r=8,p=1).derive(password.encode())
    cipher=AESGCM(key)
    try:
        data=cipher.decrypt(header[20:],raw[32:],header) if opening else header+cipher.encrypt(header[20:],raw,header)
    except InvalidTag: raise ValueError('Incorrect password or modified data')
    return write(d,data)

@task('Undo','Compare two text configurations','File prior','File current')
def compare(a,b):
    return ''.join(difflib.unified_diff(src(a).read_text().splitlines(True),src(b).read_text().splitlines(True),str(a),str(b))) or 'No differences'

@task('Fix','Audit Debian package state without changes')
@task('Shield','Check incomplete package installations')
def audit():
    return run('dpkg','--audit') or 'dpkg reported no incomplete packages'

@task('Backup','Create a versioned, verified backup','File','Folder destination')
def backup(a,folder):
    p=src(a)
    return copy(p,Path(folder)/(p.name+'.'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')))

@task('Monitor','Read load, memory and disk use')
@task('Fix','Check available storage and memory')
def monitor():
    usage=shutil.disk_usage(Path.home())
    return f'Load averages {os.getloadavg()}\nHome disk free {usage.free} of {usage.total} bytes\n'+'\n'.join(Path('/proc/meminfo').read_text().splitlines()[:5])

@task('Privacy','List system and user autostart entries')
def startup():
    dirs=[Path('/etc/xdg/autostart'),Path(os.getenv('XDG_CONFIG_HOME',Path.home()/'.config'))/'autostart']
    return '\n'.join(str(x) for d in dirs for x in sorted(d.glob('*.desktop'))) or 'No autostart entries found'

@task('Store','Search locally installed Debian packages','Search term')
def packages(q):
    if not q: raise ValueError('Enter a package name')
    return '\n'.join(x for x in run('dpkg-query','-W').splitlines() if q.casefold() in x.casefold()) or 'No results'

@task('Settings','Read GNOME interface preferences')
def settings():
    return run('gsettings','list-recursively','org.gnome.desktop.interface')

@task('Rescue','List block devices without mounting')
def rescue():
    return run('lsblk','-o','NAME,SIZE,TYPE,RO,FSTYPE,MOUNTPOINTS')

@task('Scan','Acquire a page with SANE','SANE device name','New PNG')
def acquire(device,d):
    p=out(d)
    with tempfile.NamedTemporaryFile(dir=p.parent) as f:
        subprocess.run(['scanimage','--device-name',device,'--format=png'],stdout=f,stderr=subprocess.PIPE,timeout=120,check=True)
        with Image.open(f.name) as im:
            if im.format!='PNG': raise ValueError('Invalid scan format')
            im.verify()
        os.link(f.name,p)
    return str(p)

@task('Verify','Create a transfer manifest to verify downloaded files','File','New JSON')
def manifest(a,d):
    p=src(a)
    return write(d,json.dumps(dict(filename=p.name,bytes=p.stat().st_size,sha256=digest(p)),ensure_ascii=False).encode())

@task('Verify','Check a download using a trusted manifest','File downloaded','File JSON')
def validate_download(a,receipt):
    p=src(a)
    meta=json.loads(src(receipt).read_text())
    if meta['bytes']!=p.stat().st_size or meta['sha256']!=digest(p):
        raise ValueError('Size or hash mismatch')
    return 'Matches '+meta['filename']

@task('Play','Play local media in FFplay (Q to stop)','File')
def play(a):
    subprocess.Popen(['ffplay','-autoexit','-protocol_whitelist','file',str(src(a))])
    return 'Player process started. Press Q in the player to quit.'

@task('Web','Preview a single HTML page on loopback for 60 seconds','File HTML')
def preview(a):
    import sys
    p=src(a)
    if p.suffix.lower() not in ('.htm','.html'): raise ValueError('Select HTML')
    proc=subprocess.Popen([sys.executable,'-E','-s',str(Path(__file__).with_name('preview.py')),str(p)],stdout=subprocess.PIPE,text=True)
    url=proc.stdout.readline().strip()
    if not url: raise ValueError('Preview failed to start')
    proc.stdout.close()
    import threading
    threading.Thread(target=proc.wait,daemon=True).start()
    return url

@task('Terminal','Start a terminal in the selected folder','Folder')
def terminal(folder):
    p=Path(folder).resolve(strict=True)
    if not p.is_dir(): raise ValueError('Choose a directory')
    return run('gnome-terminal','--working-directory',p) or 'Requested new terminal'

@task('Games','Launch an installed game by exact desktop name','Game name')
def game(title):
    from gi.repository import Gio
    for app in Gio.AppInfo.get_all():
        if app.should_show() and app.get_name()==title and 'Game' in (getattr(app,'get_categories',lambda:None)() or '').split(';'):
            app.launch([],None)
            return 'Requested '+title
    raise ValueError('Choose a title from Search installed desktop games')
