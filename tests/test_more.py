import os,subprocess,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from apps import tasks

class LocalChecks(unittest.TestCase):
    @unittest.skipUnless(os.getenv('MALLOW_TEST_SCANNER')=='yes','local test backend only')
    def test_scanner_discovery(self):
        self.assertIn('test:0',tasks.scanners())

    def test_play_and_preview(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)
            tasks.web(path,'Mallow preview')
            tasks.beat('K.H.','120',str(path/'beat.wav'))
            children=[]
            real=subprocess.Popen
            def observe(*args,**kwargs):
                if args[0][0]=="ffplay":kwargs["stderr"]=subprocess.DEVNULL
                child=real(*args,**kwargs)
                children.append(child)
                return child
            with patch.dict(os.environ,{'SDL_AUDIODRIVER':'dummy'}),patch.object(subprocess,'Popen',observe):
                try:
                    tasks.play(path/'beat.wav')
                    self.assertEqual(children[-1].wait(10),0)
                    url=tasks.preview(path/'index.html')
                    self.assertIn('Mallow preview',tasks.api(url,'GET',''))
                finally:
                    for child in children:
                        if child.poll() is None:child.terminate()
                        child.wait()
