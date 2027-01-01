"""Cloth in a washing drum, solved in the DRUM's frame: the collider never moves,
gravity turns instead. usage: sim.py NAME"""
import bpy,sys,math,numpy as np,random,time
from mathutils import Vector
name=sys.argv[1]; SEED=int(sys.argv[2]) if len(sys.argv)>2 else 0
G=35.; W=3.1; R=2.3; Y0,Y1=-1.75,1.35
cfg=dict(tumble=dict(n=170,cent=lambda f:0, w=lambda f:W if f>25 else 0),
         lump=dict(n=150,cent=lambda f:0 if f<60 else min(1,(f-60)/35)*150,w=lambda f:0 if f<20 else min(1,(f-20)/25)*1.3),
         ring=dict(n=48,cent=lambda f:0,w=lambda f:0))[name]
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene; s.render.fps=24; s.frame_start=1; s.frame_end=cfg['n']
# drum interior: thick shell with lifters, normals inward
def mesh(n,v,f):
    m=bpy.data.meshes.new(n); m.from_pydata(v,[],f); m.update(); o=bpy.data.objects.new(n,m); s.collection.objects.link(o); return o
N=72; v=[];f=[]
def rad(a):
    # lifter bumps at 3 angles
    r=R
    for k in range(3) if name!='ring' else []:
        d=(a-k*2*math.pi/3+math.pi)%(2*math.pi)-math.pi
        r-= .42*math.exp(-(d/.11)**2)
    return r
ys=np.linspace(Y0,Y1,8)
for y in ys:
    for i in range(N):
        a=2*math.pi*i/N; v.append((rad(a)*math.cos(a),y,rad(a)*math.sin(a)))
for j in range(len(ys)-1):
    for i in range(N):
        a=j*N+i;b=j*N+(i+1)%N; f.append((a,b,b+N,a+N))
c0=len(v); v.append((0,Y0,0)); c1=len(v); v.append((0,Y1,0))
for i in range(N):
    f.append((c0,(i+1)%N,i)); k=(len(ys)-1)*N; f.append((c1,k+i,k+(i+1)%N))
d=mesh('drum',v,f)
bpy.context.view_layer.objects.active=d; d.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=True); bpy.ops.object.mode_set(mode='OBJECT')
d.modifiers.new('c','COLLISION'); d.collision.thickness_outer=.05; d.collision.thickness_inner=.3; d.collision.cloth_friction=45; d.collision.use_culling=True
random.seed(4)
sizes=[(3.6,2.5),(3.0,2.4),(3.3,2.2),(2.6,2.6),(2.3,2.0)] if name!='ring' else [(3.3,2.9)]
cl=[];VV=[];FF=[];OFF=[0]
for i,(a,b) in enumerate(sizes):
    nx,ny=int(a*11),int(b*11); vv=[];ff=[]
    for q in range(ny+1):
        for p in range(nx+1):
            x=(p/nx-.5)*a; y=(q/ny-.5)*b
            if name=='ring':
                k=SEED*1.7
                vv.append((x*.56+.2*math.sin(y*5+k),y*.8-.2+.14*math.sin(x*6+k*2),-1.5+.22*math.sin(x*9+k)*math.cos(y*4+k*3)+.16*math.sin(x*3.1+y*6.3+k)))
            else:
                # loosely gathered, stacked low in the drum
                z=-.9+i*.42+.14*math.sin(x*5+i)*math.cos(y*6+i)
                lim=.55
                vv.append((x*lim+.25*math.sin(i*2.1)+.12*math.sin(z*9+y*8), y*.62-.2+.1*math.sin(x*8+i), z+.1*math.sin(x*11+y*3)))
    for q in range(ny):
        for p in range(nx):
            k=q*(nx+1)+p; ff.append((k,k+1,k+nx+2,k+nx+1))
    FF+=[tuple(z+len(VV) for z in q) for q in ff]; VV+=vv; OFF.append(len(VV))
o=mesh('cloth',VV,FF); m=o.modifiers.new('cl','CLOTH'); st=m.settings
st.quality=7; st.mass=.35; st.tension_stiffness=18;st.compression_stiffness=18;st.shear_stiffness=6;st.bending_stiffness=.6
st.tension_damping=8;st.compression_damping=8;st.shear_damping=8;st.bending_damping=.6; st.air_damping=1
cs=m.collision_settings; cs.use_self_collision=True; cs.self_distance_min=.06; cs.distance_min=.05; cs.collision_quality=2; cs.self_friction=8
st.shrink_min=-.12 if name!='ring' else 0
m.point_cache.frame_end=cfg['n']; cl.append(o)
bpy.ops.object.effector_add(type='FORCE',rotation=(math.pi/2,0,0)); e=bpy.context.object
e.field.shape='LINE'; e.field.falloff_power=0
th=0; TH=[0]
for fr in range(1,cfg['n']+1):
    th+=cfg['w'](fr)/24; TH.append(th)
    # world drum angle th about +Y; gravity in drum frame
    g=Vector((math.sin(th)*G,0,-math.cos(th)*G)) if name!='ring' else Vector((0,0,-70))
    s.gravity=g; s.keyframe_insert('gravity',frame=fr)
    e.field.strength=cfg['cent'](fr); e.field.keyframe_insert('strength',frame=fr)
out=[]; t=time.time()
for fr in range(1,cfg['n']+1):
    s.frame_set(fr); dg=bpy.context.evaluated_depsgraph_get(); fv=[]
    for o in cl:
        me=o.evaluated_get(dg).data; a=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',a); fv.append(a.reshape(-1,3))
    out.append(fv)
    if fr%5==0 or fr<3:
        al=np.concatenate(fv); r=np.hypot(al[:,0],al[:,2]); print(fr,round(time.time()-t,1),'cm',al.mean(0).round(2),'rmax',r.max().round(2),'rmean',r.mean().round(2),flush=True)
grids=[(int(a*11)+1,int(b*11)+1) for a,b in sizes]
np.savez_compressed(f'sim/{name}{SEED if name=="ring" else ""}.npz',th=np.array(TH[1:],'f4'),grids=np.array(grids),**{f'c{i}':np.array([o[i] for o in out],'f2') for i in range(1)},off=np.array(OFF))
