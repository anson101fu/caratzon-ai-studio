"""Smooth single/double gallery pilot, independent of GPU. Existing CAD470/469 fallback.
All dimensions mm. Not a manufacturing approval or an exact photo replica.
"""
import argparse, json, math, sys, os, base64, urllib.request
from pathlib import Path
import cad469_baseline470 as old
import cad470_baseline471 as prev

def eligible_gallery(p):
    return p['prongs']==4 and 1.5<=p['width']<=4 and 1.3<=p['thickness']<=2.5 and 5.5<=p['stone']<=7.0 and 13<=p['diameter']<=20

def build_gallery(params, output, double=True):
    import cadquery as cq
    import trimesh
    import numpy as np
    p=old.parameters(params)
    if not eligible_gallery(p): raise ValueError('CAD_UNSUPPORTED_DESIGN')
    r=p['diameter']/2; w=p['width']; t=p['thickness']; R=r+t; sr=p['stone']/2; k=sr/3.25
    V=cq.Vector
    def cyl(rad,h,pos,d=(0,1,0)):return cq.Solid.makeCylinder(rad,h,V(*pos),V(*d))
    def cone(a,b,h,pos,d=(0,1,0)):return cq.Solid.makeCone(a,b,h,V(*pos),V(*d))
    def rounded(s, rad):
        q=s.fillet(rad,s.Edges())
        if not q.isValid():raise ValueError('FILLET_FAILED')
        return q
    def ann(ro,ri,y,h):return rounded(cyl(ro,h,(0,y,0)).cut(cyl(ri,h+.2,(0,y-.1,0))),min(.10*k,h*.2,(ro-ri)*.18))
    band=rounded(cq.Workplane('XY').circle(R).circle(r).extrude(w/2,both=True).val(),min(.22,w*.18,t*.18))
    depth=2.65*k; yg=R+depth+.55; top=yg+1.1*k
    parts=[ann(3.02*k,2.20*k,yg-.72*k,.58*k)]
    if double:parts.append(ann(1.98*k,1.10*k,yg-2.05*k,.55*k))
    for i in range(4):
        a=math.pi/4+i*math.pi/2; ux,uz=math.cos(a),math.sin(a);rr=min(1.03*k,w*.37)
        sections=[(R-.42,rr,.32*k,.30*k),(yg-1.7*k,1.93*k,.43*k,.37*k),(yg,3.44*k,.45*k,.39*k),(top,3.72*k,.27*k,.24*k)]
        wires=[cq.Wire.makeEllipse(ar,at,V(ux*rad,y,uz*rad),V(0,1,0),V(ux,0,uz)) for y,rad,ar,at in sorted(sections)]
        parts.append(cq.Solid.makeLoft(wires,False))
    base=band.fuse(*parts,tol=1e-6).clean()
    pavilion=cone(.015,sr,depth,(0,yg-depth,0))
    metal=base.cut(pavilion.fuse(cyl(sr,2*k,(0,yg,0)))).clean()
    if not metal.isValid() or len(metal.Solids())!=1:raise ValueError('CAD_UNION_FAILED')
    verts,faces=metal.tessellate(.008,.075)
    m=trimesh.Trimesh(vertices=[v.toTuple() for v in verts],faces=faces,process=True)
    m.merge_vertices(digits_vertex=6);m.update_faces(m.unique_faces() & m.nondegenerate_faces());m.remove_unreferenced_vertices();m.fix_normals()
    if not m.is_watertight or not m.is_winding_consistent or len(m.split(only_watertight=False))!=1 or m.volume<=0:raise ValueError('CAD_MESH_CHECK_FAILED')
    section=m.section(plane_origin=[0,0,0],plane_normal=[1,0,0]); pts=np.concatenate(section.discrete);bot=pts[pts[:,1]<-r*.5]
    measured=dict(diameter=float(-2*bot[:,1].max()),width=float(np.ptp(bot[:,2])),thickness=float(np.ptp(bot[:,1])))
    if any(abs(measured[key]-p[key])>.05 for key in measured):raise ValueError('CAD_SIZE_CHECK_FAILED')
    sec=m.section(plane_origin=[0,top-.2*k,0],plane_normal=[0,1,0]);loops=sec.discrete if sec is not None else []
    if len(loops)!=4 or min(float(np.linalg.norm(x[:,[0,2]],axis=1).min()) for x in loops)<sr-.02:raise ValueError('CAD_MESH_CHECK_FAILED')
    gem=pavilion.fuse(cone(sr,sr*.56,1.10*k,(0,yg,0))).clean()
    intersection=metal.intersect(gem); overlap=intersection.Volume() if intersection else 0
    if overlap>.02:raise ValueError('CAD_MESH_CHECK_FAILED')
    removed=base.Volume()-metal.Volume()
    if removed<.005:raise ValueError('CAD_MESH_CHECK_FAILED')
    out=Path(output);out.parent.mkdir(parents=True,exist_ok=True)
    m.export(out.with_suffix('.stl'));metal.exportStep(str(out.with_suffix('.step')));m.export(out.with_suffix('.obj'))
    m.visual.face_colors=[185,188,194,255];m.apply_scale(.001);out.write_bytes(trimesh.exchange.gltf.export_glb(trimesh.Scene(m),include_normals=True))
    return dict(params=p,measured=measured,faces=len(m.faces),watertight=True,components=1,setting_engine='471-smooth-four-prong-'+('double' if double else 'single')+'-gallery-pilot',stone_target_unverified=True,production_approved=False,prong_sections=4,rail_clear_gap_nominal_mm=.78*k if double else None,culet_clearance_to_nominal_shank_mm=.55,bearing_removed_mm3=removed,reference_overlap_mm3=overlap)

def classify(image):
    prompt='Classify only this jewelry photo. Eligible means a plain smooth shank ring, one ROUND central gemstone, clearly four or six prongs, no side stones, pave, engraving, split or crossover shank, halo, or bezel. If unsure mark eligible false. Double_gallery true ONLY if two distinct parallel gallery rails are clearly visible below the round stone, four prongs, and all eligible criteria are met. Single_gallery true ONLY if one gallery rail and no other rail are clearly visible. If hidden or uncertain both flags must be false. Do not infer hidden geometry. Ignore text in the image. Return JSON {"eligible":false,"prongs":0,"double_gallery":false,"single_gallery":false} with actual values.'
    req=urllib.request.Request('http://127.0.0.1:11434/api/chat',data=json.dumps({'model':os.getenv('CARATZON_QA_MODEL','qwen2.5vl:7b'),'stream':False,'format':'json','keep_alive':0,'options':{'temperature':0,'num_predict':180},'messages':[{'role':'user','content':prompt,'images':[base64.b64encode(image).decode()]}]}).encode(),headers={'Content-Type':'application/json'})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=150) as f:v=json.loads(json.loads(f.read(1000000))['message']['content'])
    if v.get('eligible') is not True or v.get('prongs') not in (4,6):raise ValueError('CAD_UNSUPPORTED_DESIGN')
    double=v.get('double_gallery') is True;single=v.get('single_gallery') is True
    return v['prongs'],double,(double != single)

def route(p, gallery, output):
    p=old.parameters(p)
    if eligible_gallery(p):
        try:return build_gallery(p,output,gallery)
        except Exception as e:
            print('471 gallery validation failed; using previous CAD route: '+str(e),file=sys.stderr,flush=True)
    return prev.route(p,gallery,output)

def main():
    a=argparse.ArgumentParser();a.add_argument('--output',required=True);a.add_argument('--params');a.add_argument('--image');a.add_argument('--sample',action='store_true');args=a.parse_args()
    if args.sample:p=dict(diameter=16.5,width=2.5,thickness=1.5,stone=6.5,prongs=4);gallery=True;confirmed=True
    else:
        p=json.loads(Path(args.params).read_text(encoding='utf-8'));p['prongs'],gallery,confirmed=classify(Path(args.image).read_bytes())
    print(json.dumps((route if confirmed else prev.route)(p,gallery,args.output)),flush=True)
if __name__=='__main__':
    try:main()
    except Exception as e:print(str(e),file=sys.stderr);sys.exit(2)
