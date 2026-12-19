"""Start the extracted binaries on an isolated Xvfb and request normal WM close."""
import os, shutil, subprocess, tempfile, time, configparser
from pathlib import Path
from Xlib import X, display, protocol, error
from concurrent.futures import ThreadPoolExecutor

def launch(entry):
    config=configparser.ConfigParser(interpolation=None)
    config.read(entry)
    info=config['Desktop Entry']
    name=info['Name']
    conn=display.Display()
    proc=subprocess.Popen([info['Exec'].split()[0]])
    try:
        deadline=time.monotonic()+20
        while time.monotonic()<deadline and proc.poll() is None:
            for win in conn.screen().root.query_tree().children:
                try:
                    if win.get_attributes().map_state!=X.IsViewable: continue
                    prop=win.get_full_property(conn.intern_atom('_NET_WM_PID'),X.AnyPropertyType)
                    if prop is None or prop.value[0]!=proc.pid: continue
                    title=win.get_full_property(conn.intern_atom('_NET_WM_NAME'),X.AnyPropertyType)
                    if not title: continue
                    label=title.value.decode()
                    if name not in label and 'Welcome' not in name and not (name=='Mallow Browser' and 'Firefox' in label): continue
                    win.send_event(protocol.event.ClientMessage(window=win,client_type=conn.intern_atom('WM_PROTOCOLS'),data=(32,[conn.intern_atom('WM_DELETE_WINDOW'),X.CurrentTime,0,0,0])))
                    conn.flush()
                    if proc.wait(6)!=0: raise RuntimeError(name)
                    return f'PASS {name} — mapped and closed cleanly'
                except error.BadWindow: pass
            time.sleep(.08)
        raise RuntimeError(f'{name} did not map a window, exit={proc.poll()}')
    finally:
        if proc.poll() is None: proc.kill()
        proc.wait()
        conn.close()

with tempfile.TemporaryDirectory() as tmp:
    for deb in Path('releases').glob('*_0.3.1~alpha4_all.deb'):
        subprocess.run(['dpkg-deb','-x',deb,tmp],check=True)
    os.environ.update(HOME=tmp,XDG_DATA_HOME=tmp+'/data',XDG_CONFIG_HOME=tmp+'/config',PATH=tmp+'/usr/bin:'+os.environ['PATH'])
    entries=sorted(Path(tmp,'usr/share/applications').glob('mallow-*.desktop'))
    assert len(entries)==52
    if not shutil.which('firefox-esr'):
        print('SKIP Mallow Browser window: firefox-esr missing from PATH')
        entries=[p for p in entries if p.name!='mallow-browser.desktop']
    with ThreadPoolExecutor(3) as pool:
        for result in pool.map(launch,entries):
            print(result,flush=True)
