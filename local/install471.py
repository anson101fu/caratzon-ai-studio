"""Offline, reversible installer for exact CAD469 or CAD470 baseline."""
import os,sys,json,tempfile,shutil,time
from pathlib import Path
root=Path(sys.argv[1]);src=Path(__file__).resolve().parent
active=root/'cad464.py';backup=root/'cad464.pre471.bak';candidate=src/'cad471_candidate.py'
def norm(p):return p.read_bytes().replace(b'\r\n',b'\n')
def atomic_copy(src,dst):
    tmp=dst.with_name(dst.name+'.471tmp');shutil.copyfile(src,tmp);os.replace(tmp,dst)
if not (root/'bridge.py').is_file() or not (root/'CAD464_ENV'/'READY.txt').is_file():raise SystemExit('ERROR: missing existing Bridge or CAD464 READY.txt')
if len(sys.argv)>2 and sys.argv[2]=='rollback':
    if not active.is_file() or norm(active)!=norm(candidate) or not backup.is_file():raise SystemExit('ERROR: active module/backup mismatch; no rollback')
    atomic_copy(backup,active);print('CAD471 ROLLED BACK',flush=True);sys.exit(0)
if not active.is_file():raise SystemExit('ERROR: cad464.py missing')
initial=norm(active)
if initial==norm(candidate):print('CAD471 ALREADY INSTALLED');sys.exit(0)
if initial not in [norm(src/'cad470_baseline471.py'),norm(src/'cad469_baseline470.py')]:raise SystemExit('ERROR: active cad464.py differs from known CAD469/470. No change made.')
if backup.exists() and norm(backup)!=initial:raise SystemExit('ERROR: existing backup differs; no change made')
for name in ['cad470_baseline471.py','cad469_baseline470.py']:
    dst=root/name
    if dst.exists() and norm(dst)!=norm(src/name):raise SystemExit('ERROR: dependency mismatch: '+name)
import cad471_candidate as c
cases=[('single',16.5,2.5,1.5,6.5,4,False,'471-smooth-four-prong-single-gallery-pilot'),('small',14,2,1.5,5.5,4,False,'471-smooth-four-prong-single-gallery-pilot'),('double',16.5,2.5,1.5,6.5,4,True,'471-smooth-four-prong-double-gallery-pilot'),('six',13.8,2.5,1.5,4.1,6,False,'469-round-bearing-pilot'),('narrow',16.5,.5,1.5,6.5,4,False,'469-round-bearing-pilot')]
with tempfile.TemporaryDirectory(prefix='cad471-') as td:
    for name,d,w,t,s,n,g,expected in cases:
        print('Testing '+name,flush=True);start=time.monotonic()
        stats=c.route(dict(diameter=d,width=w,thickness=t,stone=s,prongs=n),g,Path(td)/(name+'.glb'))
        print(json.dumps(dict(case=name,seconds=round(time.monotonic()-start,2),**stats)),flush=True)
        if stats.get('setting_engine')!=expected or not stats.get('watertight') or stats.get('components')!=1:raise SystemExit('TEST FAILED: '+name+'; no change made')
    if norm(active)!=initial:raise SystemExit('ERROR: active module changed during tests')
    if not backup.exists():atomic_copy(active,backup)
    for name in ['cad470_baseline471.py','cad469_baseline470.py']:
        if not (root/name).exists():atomic_copy(src/name,root/name)
    atomic_copy(candidate,active)
    print('CAD471 SAMPLE TESTS PASSED',flush=True)
    print('CAD471 INSTALLED. Existing Bridge may remain open.',flush=True)
