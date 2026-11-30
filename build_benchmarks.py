"""Independent CARATZON benchmark fixtures, millimetres. Not manufacturing approval.
Requires cadquery, numpy, trimesh. No GPU or paid API. No changes to Bridge.
"""
import math,json,sys
from pathlib import Path
import cadquery as cq
import numpy as np
import trimesh
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'models'; OUT.mkdir(exist_ok=True)
V=cq.Vector

def cyl(r,h,p,d=(0,1,0)): return cq.Solid.makeCylinder(r,h,V(*p),V(*d))
def cone(a,b,h,p,d=(0,1,0)): return cq.Solid.makeCone(a,b,h,V(*p),V(*d))
def tube(a,b,r1,r2):
    a=np.array(a); b=np.array(b); u=b-a; l=np.linalg.norm(u); u=u/l
    return cyl(r1,float(l+.10),a-.05*u,u) if abs(r1-r2)<1e-9 else cone(r1,r2,float(l+.10),a-.05*u,u)
def ann(ro,ri,y,h): return cyl(ro,h,(0,y,0)).cut(cyl(ri,h+.2,(0,y-.1,0)))
def mesh(shape):
    v,f=shape.tessellate(.012,.10); m=trimesh.Trimesh(vertices=[q.toTuple() for q in v],faces=f,process=True); m.merge_vertices(digits_vertex=5);m.update_faces(m.unique_faces() & m.nondegenerate_faces());m.remove_unreferenced_vertices();m.fix_normals();return m

def output(name,shape,stats,gem=None):
    if not shape.isValid() or len(shape.Solids())!=1: raise RuntimeError(name+' invalid solid')
    m=mesh(shape); comps=len(m.split(only_watertight=False)); assert m.is_watertight and m.is_winding_consistent and comps==1 and m.volume>0,(name,comps)
    m.export(OUT/(name+'.stl')); shape.exportStep(str(OUT/(name+'.step')))
    m.visual.face_colors=[185,190,198,255]
    scene=trimesh.Scene(); mg=m.copy();mg.apply_scale(.001);scene.add_geometry(mg,node_name='METAL',geom_name='METAL');scene.export(OUT/(name+'.glb'))
    if gem is not None:
        g=mesh(gem);g.visual.face_colors=[121,189,221,255];g.apply_scale(.001);scene.add_geometry(g,node_name='GEM_REFERENCE',geom_name='GEM_REFERENCE');scene.export(OUT/(name+'_with_reference_stone.glb'))
    stats.update(case=name,faces=len(m.faces),watertight=True,components=comps,bounds_mm=m.extents.tolist(),production_approved=False)
    print(json.dumps(stats),flush=True);return stats

def gallery(n):
    r=8.25;w=2.5;t=1.7;R=r+t;s=6.5;sr=s/2
    band=cq.Workplane('XY').circle(R).circle(r).extrude(w/2,both=True).val()
    try: band=band.fillet(.12,band.Edges())
    except Exception: pass
    yl=R+.20; yu=yl+1.30; h=.55; yg=yu+1.10; top=yg+1.15
    # two coaxial rails, nominal clear gap .75 mm; independent solids before fusion
    lower=ann(1.72,1.08,yl,h); upper=ann(3.28,2.68,yu,h)
    parts=[lower,upper]
    for i in range(n):
        a=2*math.pi*i/n+math.pi/n+(0.07 if n==6 else 0);u=np.array([math.cos(a),0,math.sin(a)])
        root=np.array([u[0]*1.10,math.sqrt((R-.32)**2-(u[0]*1.10)**2),u[2]*.52])
        p1=np.array([0,yl+.28,0])+u*1.63
        p2=np.array([0,yu+.30,0])+u*3.14
        p3=np.array([0,yg,0])+u*3.48
        p4=np.array([0,top,0])+u*3.53
        parts.extend([tube(root,p1,.36,.43),tube(p1,p2,.43,.48),tube(p2,p3,.48,.44),tube(p3,p4,.44,.35)])
    base=band.fuse(*parts,tol=1e-5).clean()
    bearing=cone(sr-.48,sr,.43,(0,yg-.43,0)).fuse(cyl(sr,1.50,(0,yg,0)))
    metal=base.cut(bearing).clean()
    # stone reference is an idealised envelope, not actual customer stone
    pavilion=cone(.02,sr,2.65,(0,yg-2.65,0));crown=cone(sr,sr*.56,1.10,(0,yg,0));gem=pavilion.fuse(crown).clean()
    # exact mesh cross-section measurements and prong count near tips
    m=mesh(metal); cross=m.section(plane_origin=[0,0,0],plane_normal=[1,0,0]);pts=np.concatenate(cross.discrete); bot=pts[pts[:,1]<-r*.5]
    measured=dict(diameter=float(-2*bot[:,1].max()),width=float(np.ptp(bot[:,2])),thickness=float(np.ptp(bot[:,1])))
    section=m.section(plane_origin=[0,top-.2,0],plane_normal=[0,1,0]);count=len(section.discrete) if section is not None else 0
    assert count==n,(count,n)
    gap=yu-(yl+h); assert gap>=.6
    inter=metal.intersect(gem);vol=inter.Volume() if inter else 0
    return output(f'double_gallery_{n}prong',metal,dict(target_mm=dict(diameter=2*r,width=w,thickness=t,stone=s),measured_bottom_mm=measured,prong_tip_sections=count,rail_clear_gap_nominal_mm=gap,stone_metal_intersection_mm3=vol,bearing_removed_mm3=base.Volume()-metal.Volume(),stone_reference='idealised round envelope; not measured from photo'),gem)

def coupon(name,t_shape):
    # 1.2 mm round melee, 1.9 mm pitch: discrete pilot holes and conical divots.
    pitch=1.9;dia=1.2;pilot=.65;h=1.5;w=2.4
    if t_shape:
        pts=[(-pitch,0),(0,0),(pitch,0),(0,pitch),(0,2*pitch)]
        b=cq.Workplane('XY').box(2*pitch+w,w,h,centered=(True,True,False)).val().fuse(cq.Workplane('XY').box(w,2*pitch+w,h,centered=(True,True,False)).translate((0,pitch,0)).val()).clean()
    else:
        pts=[(pitch*i,0) for i in range(-2,3)];b=cq.Workplane('XY').box(4*pitch+w,w,h,centered=(True,True,False)).val()
    # individual bead pairs, no attempt to infer real prong arrangement from the user photo.
    beads=[]; cutters=[]
    for x,y in pts:
        for sy in (-1,1): beads.append(cq.Solid.makeSphere(.27,V(x,y+sy*.71,h-.04)))
        cutters.append(cyl(pilot/2,h+.2,(x,y,-.1),(0,0,1)).fuse(cone(pilot/2,dia/2,.55,(x,y,h-.55),(0,0,1))))
    b=b.fuse(*beads).clean(); shape=b.cut(*cutters).clean()
    m=mesh(shape);sec=m.section(plane_origin=[0,0,h-.8],plane_normal=[0,0,1]); loops=sec.discrete; assert len(loops)==len(pts)+1,(name,len(loops))
    return output(name,shape,dict(stone_diameter_mm=dia,pilot_diameter_mm=pilot,seat_count=len(pts),section_inner_loops=len(loops)-1,nominal_stone_gap_mm=pitch-dia,nominal_pilot_web_mm=pitch-pilot,nominal_metal_below_seat_mm=h-.55,fixture_only=True))

if __name__=='__main__':
    results=[]
    for name,fn in [('double_gallery_4prong',lambda:gallery(4)),('double_gallery_6prong',lambda:gallery(6)),('five_stone_row_coupon',lambda:coupon('five_stone_row_coupon',False)),('T_stone_layout_coupon',lambda:coupon('T_stone_layout_coupon',True))]:
        try: results.append(fn())
        except Exception as e: results.append(dict(case=name,error=repr(e),production_approved=False)); print(name,repr(e),flush=True)
    (ROOT/'benchmark_report.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
