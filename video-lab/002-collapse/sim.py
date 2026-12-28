"""실험 002-1: 건물을 보로노이 조각으로 쪼개고 블렌더 강체 물리로 무너뜨려 sim.npz에 저장"""
import bpy,sys,time,numpy as np
from scipy.spatial import Voronoi,ConvexHull
DENS=float(sys.argv[1]) if len(sys.argv)>1 else 40; T=float(sys.argv[2]) if len(sys.argv)>2 else 5.2
rng=np.random.default_rng(7); FPS=96; FL=3.0; NF=5; W=2.6; TH=.3
HIT=.55; R=1.15                                    # 구체가 외벽에 닿는 시각(초), 반지름
def ball(t):
    """구체 경로: 날아와 박히고, 잠깐 멈췄다가 층을 뚫고 떨어진다"""
    t=np.asarray(t,float); u=t-HIT; a=np.array([-2.9,-1.5,10.6]); d=np.array([3.0,1.3,-1.1])
    p=np.where((u<0)[...,None],a+u[...,None]*np.array([21,8,-7.]),a+d*(1-np.exp(-np.maximum(u,0)*7))[...,None])
    f=np.maximum(u-.65,0); z=np.maximum(p[...,2]-.5*5.2*f**2,R*.8); return np.concatenate([p[...,:2],z[...,None]],-1)
boxes=[]                                           # (lo,hi,종류)
def add(lo,hi,k): boxes.append((np.array(lo,float),np.array(hi,float),k))
for f in range(NF):
    z=f*FL; add([-W,-W,z+FL-.25],[W,W,z+FL],1)
    for ax in(0,1):
        for s in(-1,1):
            L=W if ax==0 else W-TH                 # 모서리가 겹치지 않게
            edges=np.linspace(-L,L,4); w=(edges[1]-edges[0]); lo_,hi_=(s*W-TH,s*W) if s>0 else (-W,-W+TH)
            def bx(a,b,z0,z1): add(*(([a,lo_,z0],[b,hi_,z1]) if ax==0 else ([lo_,a,z0],[hi_,b,z1])),0)
            m=.38 
            for e in edges: bx(max(e-m/2,-L),min(e+m/2,L),z,z+FL-.25)
            for a,b in zip(edges[:-1],edges[1:]): bx(a+m/2,b-m/2,z,z+.95); bx(a+m/2,b-m/2,z+2.3,z+FL-.25)
for s in(-1,1):                                    # 옥상 난간
    add([-W,s*W-(TH if s>0 else 0),FL*NF],[W,s*W+(TH if s<0 else 0),FL*NF+.7],0)
    add([s*W-(TH if s>0 else 0),-W+TH,FL*NF],[s*W+(TH if s<0 else 0),W-TH,FL*NF+.7],0)
V=[];F=[];cen=[];kind=[]
for lo,hi,k in boxes:
    n=max(3,rng.poisson(np.prod(hi-lo)*DENS)); s=lo+(hi-lo)*rng.random((n,3))
    q=rng.random(n)<.45; s[q]=s[q]*.6+s[rng.integers(0,n,q.sum())]*.4   # 크고 작은 조각이 섞이게
    al=[s]
    for d in range(3):
        for b in(lo,hi): m=s.copy(); m[:,d]=2*b[d]-m[:,d]; al.append(m)   # 거울 씨앗으로 상자 면에 딱 맞게 자른다
    vo=Voronoi(np.concatenate(al))
    for i in range(n):
        v=vo.vertices[vo.regions[vo.point_region[i]]]
        try: h=ConvexHull(v,qhull_options='QJ')
        except Exception: continue
        if h.volume<2e-5: continue
        c=v[h.vertices].mean(0); t=h.simplices.copy(); nr=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]])
        fl=np.einsum('ij,ij->i',nr,v[t[:,0]]-c)<0; t[fl]=t[fl][:,::-1]
        V.append(v-c);F.append(t);cen.append(c);kind.append(k)
cen=np.array(cen);N=len(V);print('조각',N,flush=True)
# 각 조각이 풀려나는 시각. 물리가 시작되기 전까지는 제자리에 고정
ts=np.arange(0,T,1/FPS); bp=ball(ts); ta=np.full(N,1e9); no=rng.random(N)
for t,b in zip(ts,bp):
    d=np.linalg.norm(cen-b,axis=1); hit=(d<R+.35+.55*no)&(ta>1e8); ta[hit]=t
up=cen[:,2]>8.2; ta[up]=np.minimum(ta[up],HIT+.35+np.abs(cen[up,2]-10)*.07+np.linalg.norm(cen[up,:2]-[0,-.4],axis=1)*.10+no[up]*.22)
zt=np.interp(-cen[:,2],-bp[ts>HIT][:,2],ts[ts>HIT]); lw=~up
ruin=.7+1.1*np.sin(cen[:,0]*2.1+1)+3.2*np.clip((cen[:,1]+cen[:,0]*.4)/3,0,1)+.6*no      # 뒤쪽에 남는 폐허의 높이
g=lw&(cen[:,2]>ruin); ta[g]=np.minimum(ta[g],zt[g]+.05+np.linalg.norm(cen[g,:2],axis=1)*.09+no[g]*.25)
S=bpy.context.scene
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
S.render.fps=FPS; S.frame_start=1; S.frame_end=int(T*FPS)
bpy.ops.rigidbody.world_add(); rw=S.rigidbody_world; rw.collection=bpy.data.collections.new('rb'); S.collection.children.link(rw.collection)
rw.substeps_per_frame=3; rw.solver_iterations=8; rw.point_cache.frame_end=S.frame_end
def mk(name,v,f,loc,typ,shape):
    me=bpy.data.meshes.new(name); me.from_pydata(np.asarray(v).tolist(),[],np.asarray(f).tolist()); o=bpy.data.objects.new(name,me); o.location=loc; rw.collection.objects.link(o)
    r=o.rigid_body; r.type=typ; r.collision_shape=shape; r.friction=.75; r.restitution=.06; r.use_margin=True; r.collision_margin=.004; return o
g=np.array([[x,y,z] for x in(-40,40) for y in(-40,40) for z in(-.5,.5)],float); mk('gr',g,ConvexHull(g).simplices,(0,0,-.5),'PASSIVE','BOX')
ob=[]
for i in range(N):
    o=mk(f'p{i}',V[i],F[i],cen[i],'ACTIVE','CONVEX_HULL'); r=o.rigid_body; r.mass=max(.05,ConvexHull(V[i],qhull_options='QJ').volume*2400); r.linear_damping=.02; r.angular_damping=.08
    r.kinematic=True
    if ta[i]<T:
        k=max(2,int(ta[i]*FPS)+1); r.keyframe_insert('kinematic',frame=1); r.kinematic=False; r.keyframe_insert('kinematic',frame=k)
    ob.append(o)
import math
u_,v_=np.mgrid[0:12,0:8]; sp=np.stack([np.cos(u_*np.pi/6)*np.sin((v_+.5)*np.pi/8),np.sin(u_*np.pi/6)*np.sin((v_+.5)*np.pi/8),np.cos((v_+.5)*np.pi/8)],-1).reshape(-1,3)*R
B=mk('ball',sp,ConvexHull(sp).simplices,bp[0],'PASSIVE','SPHERE'); B.rigid_body.kinematic=True; B.rigid_body.friction=.2
for k,b in enumerate(bp): B.location=b; B.keyframe_insert('location',frame=k+1)
P=np.zeros((len(ts),N,3),np.float32);Q=np.zeros((len(ts),N,4),np.float32); t0=time.time()
for k in range(len(ts)):
    S.frame_set(k+1); dg=bpy.context.evaluated_depsgraph_get()
    for i,o in enumerate(ob):
        m=o.evaluated_get(dg).matrix_world; P[k,i]=m.translation; Q[k,i]=m.to_quaternion()
    if k%48==0: print(k,round(time.time()-t0),'s 최고속도',np.abs(np.diff(P[max(0,k-1):k+1],axis=0)).max()*FPS if k else 0,flush=True)
off=np.cumsum([0]+[len(v) for v in V]); fo=np.cumsum([0]+[len(f) for f in F])
np.savez('sim.npz',P=P,Q=Q,V=np.concatenate(V),off=off,Fc=np.concatenate([f+off[i] for i,f in enumerate(F)]),fo=fo,cen=cen,kind=kind,ta=ta,ball=bp,fps=FPS,HIT=HIT,R=R)
print('done',round(time.time()-t0))
