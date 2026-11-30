"""Read-only benchmark inspection. STL samples in mm; GLB in metres.
Never infer actual customer stone size from arbitrary input GLB bounds.
"""
import json,sys,struct,gc
from pathlib import Path
import trimesh
ROOT=Path(__file__).resolve().parent

def inspect(p):
    if p.suffix.lower()=='.glb':
        with p.open('rb') as f:
            magic,version,total=struct.unpack('<4sII',f.read(12)); assert magic==b'glTF' and version==2 and total==p.stat().st_size
            n,typ=struct.unpack('<I4s',f.read(8)); assert typ==b'JSON'; j=json.loads(f.read(n))
        acc=j['accessors']; primitives=[v for m in j['meshes'] for v in m['primitives']]; tris=sum(acc[v['indices']]['count']//3 if 'indices' in v else acc[v['attributes']['POSITION']]['count']//3 for v in primitives if v.get('mode',4)==4)
        return dict(file=p.name,mesh_objects=len(j['meshes']),triangles=tris,node_names=[n.get('name','') for n in j.get('nodes',[])],geometry_verified_from_header_only=True,physical_size_verified=False)
    m=trimesh.load(p,force='mesh'); res=dict(file=p.name,triangles=len(m.faces),watertight=bool(m.is_watertight),winding_consistent=bool(m.is_winding_consistent),connected_components=len(m.split(only_watertight=False)),bounds_mm=m.extents.tolist());del m;gc.collect();return res
if __name__=='__main__':
    files=sorted((ROOT/'models').glob('*.stl'))+sorted((ROOT/'models').glob('*.glb'))
    rows=[inspect(p) for p in files]
    for arg in sys.argv[1:]: rows.append(inspect(Path(arg)))
    print(json.dumps(rows,indent=2));(ROOT/'export_inspection.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
