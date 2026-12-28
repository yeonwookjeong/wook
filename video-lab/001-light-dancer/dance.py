"""실험 001: 모션캡처 무용수 + 빛의 궤적.  사용: python dance.py 출력폴더 폭 샘플수 프레임,프레임.. | 시작:끝"""
import sys,os,math,time,numpy as np,bpy
from mathutils import Vector
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter1d
from bvh import load
out,W,SPP,fr=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
A,N=100,128                      # 클립에서 쓸 구간 (24fps, 5.3초)
SUB=4                            # 궤적은 96fps로 촘촘하게
HERE=os.path.dirname(os.path.abspath(__file__))
names,par,PH=load(HERE+'/data/05_09.bvh',fps=24*SUB)
PH=gaussian_filter1d(PH,1.5,axis=0)
PH=PH[A*SUB:A*SUB+N*SUB+1]; ix={n:i for i,n in enumerate(names)}
c=(PH[:,0,:2].min(0)+PH[:,0,:2].max(0))/2; PH=PH-np.array([c[0],c[1],0])
J=lambda P,n:P[ix[n]]
def body(P,h=.012):
    """뼈를 굵기가 변하는 캡슐로 감싸고 부드럽게 녹여 붙인 몸"""
    prim=[]                       # (a,b,ra,rb)
    def cap(a,b,ra,rb): prim.append((a,b,ra,rb))
    mix=lambda a,b,t:a*(1-t)+b*t
    pel,lb,sp1,nk,hd,he=[J(P,n) for n in('Hips','Spine','Spine1','Neck1','Head','Head_end')]
    side=J(P,'RightArm')-J(P,'LeftArm'); side/=np.linalg.norm(side)
    hs=J(P,'RightUpLeg')-J(P,'LeftUpLeg'); hs/=np.linalg.norm(hs)
    for s in(-1,1):
        cap(pel+hs*s*.055,lb+side*s*.035,.090,.076)
        cap(lb+side*s*.035,sp1+side*s*.062,.076,.088)
        cap(sp1+side*s*.062,mix(sp1,nk,.55)+side*s*.075,.088,.050)
    cap(mix(sp1,nk,.4),hd,.052,.043)
    up=he-hd; up/=np.linalg.norm(up); cap(hd+up*.055,hd+up*.135,.070,.088)
    for S in('Left','Right'):
        hip,kn,an,to,te=[J(P,S+n) for n in('UpLeg','Leg','Foot','ToeBase','ToeBase_end')]
        cap(hip,kn,.080,.050); cap(kn,mix(kn,an,.32),.047,.053); cap(mix(kn,an,.32),an,.053,.030)
        cap(an,to,.031,.027); cap(to,te,.027,.016)
        sh,el,wr,fi,fe=[J(P,S+n) for n in('Arm','ForeArm','Hand','HandIndex1','HandIndex1_end')]
        cap(sh,el,.047,.033); cap(el,mix(el,wr,.3),.034,.035); cap(mix(el,wr,.3),wr,.035,.021)
        cap(wr,fi,.021,.022); cap(fi,fi+(fi-wr)*.9,.021,.009)
    pts=np.array([q for p in prim for q in p[:2]]); lo=pts.min(0)-.14; n=np.ceil((pts.max(0)+.14-lo)/h).astype(int)
    F=np.full(n,.3,np.float32); k=.034
    for a,b,ra,rb in prim:       # 각 캡슐 주변만 계산
        l=np.maximum(((np.minimum(a,b)-.17-lo)/h).astype(int),0); u=np.minimum(((np.maximum(a,b)+.17-lo)/h).astype(int)+1,n)
        g=[(lo[d]+h*np.arange(l[d],u[d])).astype(np.float32) for d in range(3)]
        X,Y,Z=g[0][:,None,None]-a[0],g[1][None,:,None]-a[1],g[2][None,None,:]-a[2]; d=b-a
        t=np.clip((X*d[0]+Y*d[1]+Z*d[2])/(d@d+1e-9),0,1)
        s=np.sqrt((X-t*d[0])**2+(Y-t*d[1])**2+(Z-t*d[2])**2)-(ra+(rb-ra)*t)
        sl=tuple(slice(l[i],u[i]) for i in range(3)); f=F[sl]
        q=np.maximum(k-np.abs(f-s),0)/k; F[sl]=np.minimum(f,s)-q*q*k*.25
    v,f,_,_=marching_cubes(F,0); return v*h+lo,f[:,::-1]
def tube(path,rad,m=8):
    """점 목록을 굵기가 변하는 관으로"""
    T=np.gradient(path,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9
    u=np.cross(T,[.3,.2,.93]); u/=np.linalg.norm(u,axis=1)[:,None]+1e-9; w=np.cross(T,u)
    a=np.arange(m)*2*np.pi/m
    v=(path[:,None]+rad[:,None,None]*(np.cos(a)[None,:,None]*u[:,None]+np.sin(a)[None,:,None]*w[:,None])).reshape(-1,3)
    n=len(path); i,j=np.meshgrid(np.arange(n-1),np.arange(m),indexing='ij'); j2=(j+1)%m
    return v,np.stack([i*m+j,i*m+j2,(i+1)*m+j2,(i+1)*m+j],-1).reshape(-1,4)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
def mat(name,**kw):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for k,v in kw.items(): b.inputs[k.replace('_',' ')].default_value=v
    return m
skin=mat('body',Base_Color=(.30,.29,.30,1),Metallic=.0,Roughness=.42,Coat_Weight=.5,Coat_Roughness=.22)
floor=mat('floor',Base_Color=(.012,.013,.017,1),Roughness=.16)
gold=mat('gold',Base_Color=(0,0,0,1),Emission_Color=(1,.30,.045,1),Emission_Strength=4.5)
blue=mat('blue',Base_Color=(0,0,0,1),Emission_Color=(.05,.25,1,1),Emission_Strength=4.5)
def obj(name,v,f,m,smooth=True):
    o=bpy.data.objects.get(name)
    if o: d=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
    me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],f.tolist()); me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); S.collection.objects.link(o)
obj('floor',np.array([[-30,-30,0],[30,-30,0],[30,30,0],[-30,30,0]],float),np.array([[0,1,2,3]]),floor,False)
LK=bpy.data.collections.new('lit'); S.collection.children.link(LK)   # 조명은 몸만 비춘다(바닥에 조명판이 비치지 않게)
def area(loc,to,size,power,col):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=size; l.energy=power; l.color=col
    o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); o.visible_camera=False; o.light_linking.receiver_collection=LK
area((-2.6,2.2,2.4),(0,0,1.1),(.5,2.6),150,(.55,.78,1)); area((2.7,1.8,2.2),(0,0,1.1),(.5,2.6),130,(1,.72,.5)); area((.6,-3.0,4.2),(0,0,1),(1.6,1.6),38,(.9,.93,1))
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.004,.005,.008,1)
cam=bpy.data.cameras.new('c'); cam.lens=50; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; C=bpy.data.objects.new('c',cam); S.collection.objects.link(C); S.camera=C
S.render.engine='CYCLES'; cy=S.cycles; cy.samples=SPP; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=5; cy.adaptive_threshold=.03; cy.sample_clamp_indirect=4
S.render.resolution_x=W; S.render.resolution_y=W*16//9; S.render.use_persistent_data=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
S.render.image_settings.file_format='PNG'
TR=gaussian_filter1d(PH,5,axis=0)   # 궤적용: 손떨림을 걷어낸 곡선
pc=gaussian_filter1d(PH[:,0],60,axis=0)
fs=range(*map(int,fr.split(':'))) if ':' in fr else map(int,fr.split(','))
for i in fs:                     # 프레임 번호 말고는 아무것도 보지 않는다
    fn=f'{out}/{i:04d}.png'
    if os.path.exists(fn): continue
    t0=time.time(); s=i*SUB; v,f=body(PH[s]); obj('body',v,f,skin); LK.objects.link(bpy.data.objects['body'])
    for S_ in('Left','Right'):
        for kind,m,r,life in((('hand'),gold,.0085,1.9),(('foot'),blue,.0065,1.5)):
            L=int(life*24*SUB); a=max(0,s-L); q=TR[a:s+1]+(PH[s]-TR[s])*np.exp(-np.arange(s-a,-1,-1)/6)[:,None,None]
            if kind=='hand': pp=q[:,ix[S_+'HandIndex1']]+(q[:,ix[S_+'HandIndex1']]-q[:,ix[S_+'Hand']])*.95
            else: pp=q[:,ix[S_+'ToeBase_end']]
            nm=S_+kind
            if len(pp)<4: continue
            age=(s-np.arange(a,s+1))/L; vv,ff=tube(pp,r*(1-age)**1.3+.0002); obj(nm,vv,ff,m)
    u=i/(N-1); th=math.radians(-24+48*(u*u*(3-2*u))); d=5.0-.45*u
    tgt=Vector((pc[s,0],pc[s,1],.98)); C.location=tgt+Vector((d*math.sin(th),-d*math.cos(th),-.22)); C.rotation_euler=(tgt-C.location).to_track_quat('-Z','Y').to_euler()
    S.render.filepath=fn; bpy.ops.render.render(write_still=True); print(i,round(time.time()-t0,1),flush=True)
