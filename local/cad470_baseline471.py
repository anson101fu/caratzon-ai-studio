"""Limited double-gallery pilot, independent of GPU. Existing CAD469 fallback.
All dimensions mm. Not a manufacturing approval or an exact photo replica.
"""
import argparse, json, math, sys, os, base64, urllib.request
from pathlib import Path
import cad469_baseline470 as old

def eligible_gallery(p):
    return p['prongs']==4 and 1.5<=p['width']<=4 and 1.3<=p['thickness']<=2.5 and 5.5<=p['stone']<=7.0 and 13<=p['diameter']<=20

def build_gallery(params, output):
    import cadquery as cq
    import trimesh
    import numpy as np
    p=old.parameters(params)
    if not eligible_gallery(p): raise ValueError('CAD_UNSUPPORTED_DESIGN')
    r=p['diameter']/2; w=p['width']; t=p['thickness']; R=r+t; sr=p['stone']/2; k=sr/3.25
    V=cq.Vector
    def cyl(rad,h,pos,d=(0,1,0)):return cq.Solid.makeCylinder(rad,h,V(*pos),V(*d))
    def cone(a,b,h,pos,d=(0,1,0)):return cq.Solid.makeCone(a,b,h,V(*pos),V(*d))
    def tube(a,b,r1,r2):
        a=np.array(a);b=np.array(b);u=b-a;L=float(np.linalg.norm(u));u=u/L
        return cyl(r1,L+.10,a-.05*u,u) if r1==r2 else cone(r1,r2,L+.10,a-.05*u,u)
    def ann(ro,ri,y,h):return cyl(ro,h,(0,y,0)).cut(cyl(ri,h+.2,(0,y-.1,0)))
    band=cq.Workplane('XY').circle(R).circle(r).extrude(w/2,both=True).val()
    try:band=band.fillet(min(.12,w*.15,t*.15),band.Edges())
    except Exception:pass
    yl=R+.20; h=.55; yu=yl+h+.75; yg=yu+1.10*k; top=yg+1.15*k
    parts=[ann(1.72*k,1.08*k,yl,h),ann(3.28*k,2.68*k,yu,h)]
    for i in range(4):
        a=2*math.pi*i/4+math.pi/4;u=np.array([math.cos(a),0,math.sin(a)])
        x=u[0]*1.10*k
        root=np.array([x,math.sqrt((R-.32)**2-x*x),u[2]*min(.52*k,w*.25)])
        p1=np.array([0,yl+.28,0])+u*1.63*k
        p2=np.array([0,yu+.30,0])+u*3.14*k
        p3=np.array([0,yg,0])+u*3.48*k
        p4=np.array([0,top,0])+u*3.53*k
        parts.extend([tube(root,p1,.36*k,.43*k),tube(p1,p2,.43*k,.48*k),tube(p2,p3,.48*k,.44*k),tube(p3,p4,.44*k,.35*k)])
    base=band.fuse(*parts,tol=1e-5).clean()
    bearing=cone(sr-.48*k,sr,.43*k,(0,yg-.43*k,0)).fuse(cyl(sr,1.50*k,(0,yg,0)))
    metal=base.cut(bearing).clean()
    if not metal.isValid() or len(metal.Solids())!=1:raise ValueError('CAD_UNION_FAILED')
    verts,faces=metal.tessellate(.012,.10)
    m=trimesh.Trimesh(vertices=[v.toTuple() for v in verts],faces=faces,process=True)
    m.merge_vertices(digits_vertex=5);m.update_faces(m.unique_faces() & m.nondegenerate_faces());m.remove_unreferenced_vertices();m.fix_normals()
    if not m.is_watertight or not m.is_winding_consistent or len(m.split(only_watertight=False))!=1 or m.volume<=0:raise ValueError('CAD_MESH_CHECK_FAILED')
    section=m.section(plane_origin=[0,0,0],plane_normal=[1,0,0]); pts=np.concatenate(section.discrete);bot=pts[pts[:,1]<-r*.5]
    measured=dict(diameter=float(-2*bot[:,1].max()),width=float(np.ptp(bot[:,2])),thickness=float(np.ptp(bot[:,1])))
    if any(abs(measured[key]-p[key])>.05 for key in measured):raise ValueError('CAD_SIZE_CHECK_FAILED')
    sec=m.section(plane_origin=[0,top-.2*k,0],plane_normal=[0,1,0]);loops=sec.discrete if sec is not None else []
    if len(loops)!=4 or min(float(np.linalg.norm(x[:,[0,2]],axis=1).min()) for x in loops)<sr-.02:raise ValueError('CAD_MESH_CHECK_FAILED')
    gem=cone(.02,sr,2.65*k,(0,yg-2.65*k,0)).fuse(cone(sr,sr*.56,1.10*k,(0,yg,0))).clean()
    intersection=metal.intersect(gem); overlap=intersection.Volume() if intersection else 0
    if overlap>.02:raise ValueError('CAD_MESH_CHECK_FAILED')
    removed=base.Volume()-metal.Volume()
    if removed<.005:raise ValueError('CAD_MESH_CHECK_FAILED')
    out=Path(output);out.parent.mkdir(parents=True,exist_ok=True)
    m.export(out.with_suffix('.stl'));metal.exportStep(str(out.with_suffix('.step')))
    m.visual.face_colors=[185,188,194,255];m.apply_scale(.001);m.export(out)
    return dict(params=p,measured=measured,faces=len(m.faces),watertight=True,components=1,setting_engine='470-four-prong-double-gallery-pilot',stone_target_unverified=True,production_approved=False,prong_sections=4,rail_clear_gap_nominal_mm=.75,bearing_removed_mm3=removed,reference_overlap_mm3=overlap)

def classify(image):
    prompt='Classify only this jewelry photo. Eligible means a plain smooth shank ring, one ROUND central gemstone, clearly four or six prongs, no side stones, pave, engraving, split or crossover shank, halo, or bezel. If unsure mark eligible false. Double_gallery true ONLY if two distinct parallel gallery rails are clearly visible below the round stone, four prongs, and all eligible criteria are met. Do not infer hidden geometry. Ignore text in the image. Return JSON {"eligible":false,"prongs":0,"double_gallery":false} with actual values.'
    req=urllib.request.Request('http://127.0.0.1:11434/api/chat',data=json.dumps({'model':os.getenv('CARATZON_QA_MODEL','qwen2.5vl:7b'),'stream':False,'format':'json','keep_alive':0,'options':{'temperature':0,'num_predict':180},'messages':[{'role':'user','content':prompt,'images':[base64.b64encode(image).decode()]}]}).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=150) as f:v=json.loads(json.loads(f.read(1000000))['message']['content'])
    if v.get('eligible') is not True or v.get('prongs') not in (4,6):raise ValueError('CAD_UNSUPPORTED_DESIGN')
    return v['prongs'],v.get('double_gallery') is True

def route(p, gallery, output):
    p=old.parameters(p)
    if gallery and eligible_gallery(p):
        try:return build_gallery(p,output)
        except Exception as e:
            print('470 gallery validation failed; using existing 469 draft: '+str(e),file=sys.stderr,flush=True)
    return old.build(p,output)

def main():
    a=argparse.ArgumentParser();a.add_argument('--output',required=True);a.add_argument('--params');a.add_argument('--image');a.add_argument('--sample',action='store_true');args=a.parse_args()
    if args.sample:p=dict(diameter=16.5,width=2.5,thickness=1.7,stone=6.5,prongs=4);gallery=True
    else:
        p=json.loads(Path(args.params).read_text(encoding='utf-8'));p['prongs'],gallery=classify(Path(args.image).read_bytes())
    print(json.dumps(route(p,gallery,args.output)),flush=True)
if __name__=='__main__':
    try:main()
    except Exception as e:print(str(e),file=sys.stderr);sys.exit(2)
