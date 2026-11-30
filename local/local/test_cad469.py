"""Offline sample validation; no GPU or network calls."""
import json
from pathlib import Path
import numpy as np
import trimesh
from cad469_candidate import build

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'CAD469_TEST'
OUT.mkdir(exist_ok=True)
cases=[('four_prong',dict(diameter=16.5,width=2.5,thickness=1.5,stone=6.5,prongs=4)),('six_prong',dict(diameter=13.8,width=2.5,thickness=1.5,stone=4.1,prongs=6)),('narrow_shank',dict(diameter=16.5,width=.5,thickness=1.5,stone=6.5,prongs=4))]
results=[]
for name,p in cases:
    target=OUT/(name+'.glb')
    stats=build(p,target)
    mesh=trimesh.load(target.with_suffix('.stl'),force='mesh')
    section=mesh.section(plane_origin=[0,mesh.bounds[1,1]-.3,0],plane_normal=[0,1,0])
    loops=section.discrete if section is not None else []
    if len(loops)!=p['prongs']: raise RuntimeError('PRONG_COUNT_FAILED: '+name)
    clearance=min(float(np.linalg.norm(x[:,[0,2]],axis=1).min()) for x in loops)
    if clearance<p['stone']/2-.02: raise RuntimeError('PRONG_ENTRY_CLEARANCE_FAILED: '+name)
    if not mesh.is_watertight or len(mesh.split(only_watertight=False))!=1: raise RuntimeError('MESH_FAILED: '+name)
    stats.update(sample=name,prong_sections=len(loops),entry_radius_section_mm=clearance)
    results.append(stats)
    print(json.dumps(stats),flush=True)
(OUT/'report.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print('CAD469 SAMPLE TESTS PASSED',flush=True)
