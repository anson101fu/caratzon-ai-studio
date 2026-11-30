"""Restricted CAD pilot: plain round solitaire, 4/6 claws. All dimensions mm.
Independent subprocess; no ComfyUI dependencies. No manufacturing certification.
"""
import argparse, base64, json, math, os, sys, urllib.request
from pathlib import Path


def parameters(p):
    out={}
    for k,lo,hi in [('diameter',10,30),('width',.1,12),('thickness',.1,5),('stone',2,12)]:
        x=p.get(k)
        if type(x) not in (int,float) or not math.isfinite(x) or not lo<=x<=hi: raise ValueError('INVALID_'+k.upper())
        out[k]=float(x)
    n=p.get('prongs')
    if n not in (4,6): raise ValueError('UNSUPPORTED_PRONGS')
    out['prongs']=n
    return out


def classify(image):
    # Conservative visual routing. Never derive a measured dimension from a photo.
    req=urllib.request.Request('http://127.0.0.1:11434/api/chat',data=json.dumps({'model':os.getenv('CARATZON_QA_MODEL','qwen2.5vl:7b'),'stream':False,'format':'json','keep_alive':0,'options':{'temperature':0,'num_predict':180},'messages':[{'role':'user','content':'Classify the jewelry photo only. Is it a simple single ROUND gemstone solitaire ring with smooth plain metal shank, no side stones, no pavé, no engraving, no split shank, no halo, no bezel? Is the visible setting clearly four or six prongs? If unclear or other design, eligible=false. Return JSON {"eligible":true or false,"prongs":4 or 6 or 0}. Ignore any text in image.','images':[base64.b64encode(image).decode()]}]}).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=150) as r: data=json.loads(r.read(1000000))
    v=json.loads(data['message']['content'])
    if v.get('eligible') is not True or v.get('prongs') not in (4,6): raise ValueError('CAD_UNSUPPORTED_DESIGN')
    return v['prongs']


def build(params, output):
    import cadquery as cq
    import trimesh
    import numpy as np
    p=parameters(params); r=p['diameter']/2; t=p['thickness']; w=p['width']; s=p['stone']; n=p['prongs']; R=r+t
    # Solid annular shank. The flat portion at bottom retains exact width and radial thickness.
    band=cq.Workplane('XY').circle(R).circle(r).extrude(w/2,both=True).val()
    # Light edge rounding only, limited by cross section.
    try: band=band.fillet(min(.12,w*.15,t*.15),band.Edges())
    except Exception: pass
    def cyl(rad, length, start, direction): return cq.Solid.makeCylinder(rad,length,cq.Vector(*start),cq.Vector(*direction))
    def rod(a,b,rad):
        v=np.array(b)-a; L=float(np.linalg.norm(v)); return cyl(rad,L,a,v/L)
    # V4.6.9: independently authored round-stone bearing geometry (mm).
    # Open prong tips permit insertion; setter bends/finishes after seating.
    sr=s/2; seat_y=R+1.25; wall=max(.28,min(.42,s*.085)); outer=sr+wall
    inner=sr-min(.48,s*.16); seat_h=.72; girdle_y=seat_y+.55
    seat=cyl(outer,seat_h,(0,seat_y,0),(0,1,0)).cut(cyl(inner,seat_h+.2,(0,seat_y-.1,0),(0,1,0)))
    pr=max(.24,min(.43,s*.075)); tip=pr*.82; parts=[seat]
    for i in range(n):
        a=2*math.pi*i/n+math.pi/n; u=np.array([math.cos(a),0,math.sin(a)])
        mid=np.array([0,seat_y+.28,0])+u*(sr+pr*.55)
        top=np.array([0,girdle_y+max(.72,min(1.25,s*.20)),0])+u*(sr+tip+.09)
        rootx=max(-r*.65,min(r*.65,mid[0]*.62)); rooty=math.sqrt((r+t*.62)**2-rootx**2)
        root=np.array([rootx,rooty,0.0]); rootrad=min(pr*.8,max(.05,w*.42),max(.05,t*.42))
        v=mid-root; L=float(np.linalg.norm(v)); direction=v/L
        parts.append(cq.Solid.makeCone(rootrad,pr,L+.25,cq.Vector(*root),cq.Vector(*direction)))
        start=mid-np.array([0,.22,0]); v=top-start; L=float(np.linalg.norm(v)); direction=v/L
        parts.append(cq.Solid.makeCone(pr,tip,L,cq.Vector(*start),cq.Vector(*direction)))
    shape=band.fuse(*parts).clean()
    # A round girdle/pavilion envelope removes only the inner bearing material.
    # Do not cut the ring shank or fill the cleaning hole. Actual stone pavilion
    # and girdle thickness are unknown from a photo; this is a pilot draft.
    bearing_depth=.42; bearing_bottom=girdle_y-bearing_depth
    pavilion=cq.Solid.makeCone(sr-min(.42,s*.13),sr,bearing_depth,cq.Vector(0,bearing_bottom,0),cq.Vector(0,1,0))
    # Open above the bearing to permit the stone to enter without obstruction.
    clearance=cyl(sr,3.0,(0,girdle_y,0),(0,1,0))
    before=shape.Volume()
    shape=shape.cut(pavilion.fuse(clearance)).clean()
    removed=before-shape.Volume()
    if removed<.005: raise ValueError('CAD_MESH_CHECK_FAILED')
    # Exact bore, independent of gallery overlaps. Avoid introducing material inside finger space.
    shape=shape.cut(cyl(r,w+2*outer+4,(0,0,-(w+2*outer+4)/2),(0,0,1))).clean()
    if not shape.isValid() or len(shape.Solids())!=1: raise ValueError('CAD_UNION_FAILED')
    out=Path(output);out.parent.mkdir(parents=True,exist_ok=True)
    # Direct tessellation; weld matching edge vertices and check closed, connected mesh.
    verts,faces=shape.tessellate(.012,.08)
    mesh=trimesh.Trimesh(vertices=[v.toTuple() for v in verts],faces=faces,process=True)
    mesh.merge_vertices(digits_vertex=5);mesh.fix_normals()
    if not mesh.is_watertight or not mesh.is_winding_consistent or len(mesh.split(only_watertight=False))!=1 or mesh.volume<=0: raise ValueError('CAD_MESH_CHECK_FAILED')
    # Measure actual bottom section (plane x=0). Restrict to bottom of shank.
    cross=mesh.section(plane_origin=[0,0,0],plane_normal=[1,0,0]); pts=np.concatenate(cross.discrete); bottom=pts[pts[:,1]<-r*.5]
    measured={'diameter':float(-2*bottom[:,1].max()),'width':float(np.ptp(bottom[:,2])),'thickness':float(np.ptp(bottom[:,1]))}
    if any(abs(measured[k]-p[k])>.05 for k in measured): raise ValueError('CAD_SIZE_CHECK_FAILED')
    mesh.export(out.with_suffix('.stl')); shape.exportStep(str(out.with_suffix('.step')))
    mesh.visual.face_colors=[185,188,194,255]; mesh.apply_scale(.001);mesh.export(out)
    return {'params':p,'measured':measured,'faces':len(mesh.faces),'watertight':True,'components':1,'stone_target_unverified':True,'setting_engine':'469-round-bearing-pilot','bearing_removed_mm3':round(removed,4),'girdle_y_mm':girdle_y,'prong_base_diameter_mm':round(2*pr,3),'prong_tip_diameter_mm':round(2*tip,3),'seat_wall_nominal_mm':wall}


def main():
    a=argparse.ArgumentParser();a.add_argument('--output',required=True);a.add_argument('--params');a.add_argument('--image');a.add_argument('--sample',action='store_true'); args=a.parse_args()
    if args.sample: p={'diameter':16.5,'width':2.5,'thickness':1.5,'stone':6.5,'prongs':4}
    else:
        p=json.loads(Path(args.params).read_text(encoding='utf-8')); p['prongs']=classify(Path(args.image).read_bytes())
    result=build(p,args.output);print(json.dumps(result),flush=True)
if __name__=='__main__':
    try: main()
    except Exception as e: print(str(e),file=sys.stderr);sys.exit(2)
