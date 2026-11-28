"""Exercise the short launcher without starting the app or making model calls."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import pytest

ROOT=Path(__file__).resolve().parents[1]

@pytest.mark.skipif(os.name=='nt', reason='POSIX launcher; Windows has a separate cmd entry point')
@pytest.mark.parametrize('args,tail',[
    (['catch-up','4'],['workshop.py','catch-up','4']),
    (['finish','5','--no-browser'],['workshop.py','finish','5','--no-browser']),
    (['python','-c','print("a b")'],['python','-c','print("a b")']),
    (['fault','off'],['workshop.py','fault','off']),
])
def test_forwarding_from_another_directory(tmp_path,args,tail):
    project=tmp_path/'project with spaces';(project/'bin').mkdir(parents=True)
    shutil.copy(ROOT/'bin/make',project/'bin/make')
    fake=tmp_path/'fake-bin';fake.mkdir()
    uv=fake/'uv'
    uv.write_text('#!'+sys.executable+'\nimport os,json,sys\nprint(json.dumps({"cwd":os.getcwd(),"args":sys.argv[1:]}))\nsys.exit(23)\n')
    uv.chmod(0o755)
    run=subprocess.run([str(project/'bin/make'),*args],cwd=tmp_path,env={**os.environ,'PATH':str(fake)+os.pathsep+os.environ['PATH']},capture_output=True,text=True)
    assert run.returncode==23
    record=json.loads(run.stdout)
    assert record['cwd']==str(project)
    assert record['args']==['run','--locked',*tail]

def test_profiles_select_local_launcher():
    settings=json.loads((ROOT/'.vscode/settings.json').read_text())
    for platform in ['osx','linux','windows']:
        assert settings['terminal.integrated.defaultProfile.'+platform]=='Workshop'
        profile=settings['terminal.integrated.profiles.'+platform]['Workshop']
        assert profile['env']['PATH'].startswith('${workspaceFolder}')
    assert '-NoProfile' in settings['terminal.integrated.profiles.windows']['Workshop']['args']
