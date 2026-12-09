"""Cross-platform classroom launcher. Use the bundled make shortcut from the VS Code Workshop terminal."""
import argparse
import compileall
import getpass
import json
import os
from pathlib import Path
import secrets
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
import webbrowser

ROOT=Path(__file__).resolve().parent
WORK=ROOT/'workspace'
RUNTIME=ROOT/'.runtime'


def env_load():
    from dotenv import load_dotenv
    load_dotenv(ROOT/'.env',override=False)


def registry():
    try: return json.loads((RUNTIME/'server.json').read_text())
    except (FileNotFoundError,ValueError): return None


def stop():
    """Kill only the process whose PID, creation time AND command match our record."""
    import psutil
    item=registry()
    if not item: return
    try:
        p=psutil.Process(item['pid'])
        command=p.cmdline()
        owned=(abs(p.create_time()-item['created'])<0.05 and str(ROOT/'server.py') in command)
        if owned:
            children=p.children(recursive=True)
            for child in children: child.terminate()
            p.terminate()
            _,alive=psutil.wait_procs(children+[p],timeout=5)
            for child in alive: child.kill()
    except (psutil.NoSuchProcess,psutil.AccessDenied): pass
    (RUNTIME/'server.json').unlink(missing_ok=True)


def manifest(): return json.loads((ROOT/'checkpoints'/'manifest.json').read_text())


def catch_up(number, yes=False):
    source=ROOT/'checkpoints'/str(number)
    if not source.is_dir() or str(number) not in manifest(): raise SystemExit('Unknown checkpoint. Use: make list')
    if WORK.is_symlink(): raise SystemExit('Refusing to replace a symlinked workspace.')
    if WORK.exists() and not yes:
        answer=input(f'Save All in VS Code first. Back up workspace and load checkpoint {number}? [y/N] ')
        if answer.lower()!='y': return
    stop()
    # Stage and validate before changing the user's working directory.
    staged=ROOT/'.workspace-next'
    if staged.exists(): shutil.rmtree(staged)
    shutil.copytree(source,staged,ignore=shutil.ignore_patterns('__pycache__','state'))
    if not compileall.compile_dir(staged,quiet=1):
        shutil.rmtree(staged); raise SystemExit('Checkpoint failed syntax check; workspace was not replaced.')
    if WORK.exists():
        backup=ROOT/'backups'/(time.strftime('%Y%m%d-%H%M%S')+'-'+secrets.token_hex(3))
        backup.parent.mkdir(exist_ok=True)
        WORK.rename(backup)
        print('Previous work saved:',backup.relative_to(ROOT))
    staged.rename(WORK)
    print(f'Checkpoint {number}: {manifest()[str(number)]["title"]}')
    print('Edit workspace/. Then: make run')


def doctor():
    env_load()
    import importlib.metadata
    missing=[]
    print('Python:',sys.version.split()[0], '| executable:',sys.executable)
    for name in ['openai','langchain','fastapi','fastmcp']:
        try:print(name,importlib.metadata.version(name))
        except importlib.metadata.PackageNotFoundError:missing.append(name);print(name,'MISSING')
    configured=bool(os.getenv('OPENAI_API_KEY'))
    print('API key:', 'configured (not validated)' if configured else 'missing; run make configure')
    print('Workspace:', 'ready' if WORK.is_dir() else 'missing; run make catch-up 0')
    print('No live API request was made.')
    if WORK.is_dir():
        state=WORK/'state';state.mkdir(exist_ok=True)
        (state/'doctor.json').write_text(json.dumps({'status':'pass' if configured and not missing else 'fail','timestamp':time.time(),'detail':'Missing dependencies: '+', '.join(missing) if missing else 'Dependencies installed. Key present (not validated).' if configured else 'Run make configure.'}))


def configure():
    key=getpass.getpass('Paste your OWN OpenAI API key (hidden): ').strip()
    if not key: raise SystemExit('No changes made.')
    from dotenv import set_key
    path=ROOT/'.env'
    if path.is_symlink(): raise SystemExit('Refusing symlinked .env')
    if not path.exists(): shutil.copy(ROOT/'.env.example',path)
    set_key(path,'OPENAI_API_KEY',key)
    if os.name!='nt': path.chmod(0o600)
    print('Saved locally to ignored .env. Never share that file. No API request was made.')


def available_port(preferred):
    for port in range(preferred,preferred+30):
        with socket.socket() as sock:
            # Match the server's reuse semantics so TIME_WAIT does not move the preview.
            if os.name != "nt":
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try: sock.bind(('127.0.0.1',port)); return port
            except OSError: continue
    raise SystemExit('No free workshop port. Close unused workshop instances and retry.')


def run(no_browser=False):
    import psutil
    if not WORK.is_dir(): catch_up(0,True)
    RUNTIME.mkdir(exist_ok=True)
    previous=registry()
    stop()
    port=available_port(previous['port'] if previous else int(os.environ.get('WORKSHOP_START_PORT','8765')))
    env_load()
    token=secrets.token_urlsafe(24)
    environment={**os.environ,'WORKSHOP_ROOT':str(ROOT),'WORKSHOP_TOKEN':token,'WORKSHOP_PORT':str(port),'PYTHONUNBUFFERED':'1'}
    log=RUNTIME/'server.log'
    with log.open('w') as out:
        process=subprocess.Popen([sys.executable,str(ROOT/'server.py')],cwd=ROOT,env=environment,stdout=out,stderr=subprocess.STDOUT,
            start_new_session=os.name!='nt',creationflags=(subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS) if os.name=='nt' else 0)
    record={'pid':process.pid,'created':psutil.Process(process.pid).create_time(),'port':port,'token':token}
    (RUNTIME/'server.json').write_text(json.dumps(record))
    url=f'http://127.0.0.1:{port}'
    print('Starting workshop. The first start can take up to 90 seconds while packages load.', flush=True)
    deadline=time.monotonic()+90
    progress_at=time.monotonic()+10
    progress_shown=False
    while time.monotonic()<deadline:
        if process.poll() is not None:
            print(log.read_text()[-4500:]); raise SystemExit('App could not start. Fix the error and rerun the same command.')
        try:
            with urllib.request.urlopen(url+'/health',timeout=0.3) as response:
                status=json.load(response)
            if status.get('instance')==token: break
        except Exception:
            pass
        if not progress_shown and time.monotonic()>=progress_at:
            print('Still starting. Please keep this terminal open.', flush=True)
            progress_shown=True
        time.sleep(0.15)
    else: stop(); raise SystemExit('Startup timed out after 90 seconds. See .runtime/server.log')
    print('Workshop running:',url)
    print('Edit and save workspace/ files; rerun this same command to apply changes.')
    print('Stop: make stop | Diagnostics: make doctor')
    if previous and previous["port"] != port:
        print("The previous port is busy. Open the new URL above; the old tab cannot follow a changed port.")
    if status.get('load_error'): print('Your code needs a fix:',status['load_error'])
    # Existing preview detects instance change and refreshes; do not open duplicate tabs.
    if not no_browser and (previous is None or previous["port"] != port):
        if sys.platform=='darwin' and Path('/Applications/Dia.app').exists():
            subprocess.run(['open','-a','Dia',url],check=False)
        else: webbrowser.open(url)


def main():
    os.chdir(ROOT)
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    p=sub.add_parser('catch-up');p.add_argument('number',type=int);p.add_argument('--yes',action='store_true',help='Confirms files are saved and backup/replace is intended.')
    p=sub.add_parser('finish');p.add_argument('number',type=int);p.add_argument('--yes',action='store_true');p.add_argument('--no-browser',action='store_true')
    p=sub.add_parser('run');p.add_argument('--no-browser',action='store_true')
    for cmd in ['stop','doctor','configure','list','reset','cli','eval','benchmark','regression','cleanup-managed']: sub.add_parser(cmd)
    p=sub.add_parser('check');p.add_argument('--confirmations',action='store_true',help='Run the three approval/decline/duplicate checks against your workspace.')
    p=sub.add_parser('fault');p.add_argument('state',choices=['on','off'])
    args=parser.parse_args()
    if args.command=='catch-up':catch_up(args.number,args.yes)
    elif args.command=='finish':
        if not WORK.is_dir():raise SystemExit('Load the starting checkpoint first.')
        current=json.loads((WORK/'config.json').read_text())['checkpoint']
        if args.number not in ({current,current+1} | {1: {3},3: {5},6: {8},8: {10},10: {12}}.get(current,set())) or str(args.number) not in manifest():
            raise SystemExit(f'Current checkpoint: {current}. Finish {current+1}, or use catch-up for another session.')
        if current==args.number:
            print(f'Already at checkpoint {current}; restarting without replacing edits.')
        else:
            if not args.yes and input(f'Save All first. Back up your attempt, load official checkpoint {args.number}, and restart? [y/N] ').lower()!='y':return
            catch_up(args.number,True)
        run(args.no_browser)
    elif args.command=='run':run(args.no_browser)
    elif args.command=='stop':stop();print('Workshop stopped.')
    elif args.command=='doctor':doctor()
    elif args.command=='configure':configure()
    elif args.command=='list':
        for n,item in manifest().items():print(f'{n:>2}  {item["title"]}')
    elif args.command=='check':
        if not WORK.is_dir():raise SystemExit('Run catch-up 0 first.')
        if not compileall.compile_dir(WORK,quiet=1):raise SystemExit(1)
        env_load()
        print('Checking your workspace business rules (no live model requests).')
        tests=['verification','-q']
        if args.confirmations:
            tests=['verification/test_workshop.py','-k','decline_no_change or confirm_once_and_duplicate or unapproved_action_blocked','-v']
        raise SystemExit(subprocess.call([sys.executable,'-m','pytest',*tests],cwd=ROOT,env={**os.environ,'TEST_WORKSPACE':str(WORK)}))
    elif args.command=='reset':
        if input('Reset fictional bookings, quotes and local traces? Code is preserved. [y/N] ').lower()=='y':
            stop();shutil.rmtree(WORK/'state',ignore_errors=True);print('Data reset. Run again.')
    elif args.command=='regression':
        path=WORK/'regression.py'
        if not path.exists():raise SystemExit('Use check first. After the Day 3 demos, follow group-project/day-3-operating-steps.md to add this scorecard to your existing workspace. Instructor snapshots 21–22 also include it.')
        raise SystemExit(subprocess.call([sys.executable,str(path)],cwd=ROOT))
    elif args.command=='cleanup-managed':
        ledger=WORK/'state'/'managed_sessions.json'
        ids=json.loads(ledger.read_text()) if ledger.exists() else []
        if not ids:print('No managed sessions recorded in this workspace.');return
        if input(f'Delete {len(ids)} remote workshop test session(s)? [y/N] ').lower()!='y':return
        env_load()
        from openai import OpenAI
        from managed_cleanup import cleanup_sessions
        client=OpenAI(timeout=30,max_retries=0)
        remaining=cleanup_sessions(client,ids)
        ledger.write_text(json.dumps(remaining))
        print('Deleted',len(ids)-len(remaining),'workshop sessions.')
    elif args.command=='fault':
        (WORK/'state').mkdir(exist_ok=True)
        flag=WORK/'state'/'timeout.flag'
        if args.state=='on':flag.touch()
        else:flag.unlink(missing_ok=True)
        print('Simulated search timeout:',args.state)
    elif args.command in ['cli','eval','benchmark','regression','cleanup-managed']:
        env_load()
        sys.path.insert(0,str(WORK))
        if args.command=='cli':
            from runner import chat_cli
            chat_cli(WORK)
        else:
            from evaluate import evaluate
            evaluate(WORK,benchmark=args.command=='benchmark')

if __name__=='__main__': main()
