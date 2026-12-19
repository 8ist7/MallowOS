#!/usr/bin/python3
"""Open the dedicated profile without changing any existing Firefox settings."""
import os,sys,json
from pathlib import Path
from urllib.parse import urlsplit

def open_args(root,url=None,private=False):
    if url:
        p=urlsplit(url)
        if p.scheme not in ('http','https') or not p.hostname or p.username is not None or any(ord(c)<33 for c in url):
            raise ValueError("Only HTTP and HTTPS addresses without credentials are supported.")
        p.port
    home=Path(__file__).resolve().with_name('index.html').as_uri()
    profile=root/'mallow-browser'/'profile'
    profile.mkdir(mode=0o700,parents=True,exist_ok=True)
    if profile.is_symlink() or profile.stat().st_uid!=os.getuid() or profile.stat().st_mode & 0o077:
        raise ValueError('A private profile directory is required.')
    prefs=profile/'user.js'
    if not prefs.exists():
        with prefs.open('x') as f:
            for k,v in {'browser.startup.homepage':home,'browser.startup.page':1,'browser.shell.checkDefaultBrowser':False,'browser.search.suggest.enabled':False,'browser.urlbar.suggest.searches':False}.items():
                f.write('user_pref('+json.dumps(k)+', '+json.dumps(v)+');\n')
    return ['firefox-esr','--profile',str(profile),'--private-window' if private else '--new-tab',url or home]

if __name__=='__main__':
    os.umask(0o077)
    root=Path(os.getenv('XDG_CONFIG_HOME') or Path.home()/'.config')
    args=open_args(root,sys.argv[1] if len(sys.argv)>1 else None,Path(sys.argv[0]).name=='mallow-browser-private')
    os.execvp(args[0],args)
