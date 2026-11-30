"""Run with the existing CAD464 environment Python. No internet or GPU."""
import json, shutil, os, sys, tempfile
from pathlib import Path
root=Path(sys.argv[1]);src=Path(__file__).resolve().parent
if not (root/'bridge.py').is_file() or not (root/'CAD464_ENV'/'READY.txt').is_file():raise SystemExit('ERROR: missing existing Bridge/CAD464 READY.txt')
active=root/'cad464.py';baseline=src/'cad469_baseline470.py';candidate=src/'cad470_candidate.py'
def normalized(p):return p.read_bytes().replace(b'\r\n',b'\n')
if not active.is_file() or normalized(active)!=normalized(baseline):raise SystemExit('ERROR: active cad464.py is not the expected CAD469 baseline. No change made.')
import cad470_candidate as engine
out=Path(tempfile.mkdtemp(prefix='caratzon470-'))
cases=[('gallery',dict(diameter=16.5,width=2.5,thickness=1.5,stone=6.5,prongs=4),True,'470-four-prong-double-gallery-pilot'),('gallery_small',dict(diameter=14,width=2,thickness=1.5,stone=5.5,prongs=4),True,'470-four-prong-double-gallery-pilot'),('six',dict(diameter=13.8,width=2.5,thickness=1.5,stone=4.1,prongs=6),True,'469-round-bearing-pilot'),('narrow',dict(diameter=16.5,width=.5,thickness=1.5,stone=6.5,prongs=4),True,'469-round-bearing-pilot')]
try:
 for name,p,g,expected in cases:
  stats=engine.route(p,g,out/(name+'.glb'))
  if stats['setting_engine']!=expected or not stats['watertight'] or stats['components']!=1:raise RuntimeError('TEST FAILED: '+name)
  print(name,json.dumps(stats),flush=True)
 print('CAD470 PILOT SAMPLE TESTS PASSED',flush=True)
 backup=root/'cad464.pre470.bak';dep=root/'cad469_baseline470.py'
 if normalized(active)!=normalized(baseline):raise RuntimeError('Active module changed during test; no replacement')
 if backup.exists() and normalized(backup)!=normalized(active):raise RuntimeError('Existing backup mismatch; no replacement')
 if dep.exists() and normalized(dep)!=normalized(baseline):raise RuntimeError('Existing baseline mismatch; no replacement')
 if not backup.exists():shutil.copyfile(active,backup)
 if not dep.exists():shutil.copyfile(baseline,dep)
 tmp=root/'cad464.install470.tmp';shutil.copyfile(candidate,tmp);os.replace(tmp,active)
 print('CAD470 PILOT INSTALLED. Existing Bridge may remain open.',flush=True)
finally:shutil.rmtree(out,ignore_errors=True)
