"""실험 002-2: sim.npz를 카메라·조명과 함께 그린다.  python shot.py 출력폴더 폭 샘플수 프레임목록|시작:끝"""
import sys,os,math,time,numpy as np,bpy
from mathutils import Vector
from smap import simt,rate,NF_
out,W,SPP,fr=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
d=np.load('sim.npz'); P,Q,V,off,Fc,ta,cen,kind,ball,FPS,HIT,R=[d[k] for k in('P','Q','V','off','Fc','ta','cen','kind','ball','fps','HIT','R')]
pid=np.repeat(np.arange(len(cen)),np.diff(off)); FV=Fc.ravel(); VID=FV; PF=pid[Fc[:,0]]
def rot(q,v): u=q[:,1:]; return v+2*np.cross(u,np.cross(u,v)+q[:,:1]*v)
def pose(t):
    k=min(t*FPS,len(P)-1.001); a=int(k); w=k-a; q0,q1=Q[a],Q[a+1]; sg=np.sign((q0*q1).sum(1,keepdims=True)); q=q0*(1-w)+q1*sg*w; q/=np.linalg.norm(q,axis=1,keepdims=True)
    return P[a]*(1-w)+P[a+1]*w,q
def verts(t): p,q=pose(t); return p[pid]+rot(q[pid],V)
def bpos(t): k=min(t*FPS,len(ball)-1.001); a=int(k); return ball[a]*(1-k+a)+ball[a+1]*(k-a)
# 작은 파편: 풀려난 조각에서 튀어나와 포물선으로 떨어진다 (공식으로만 계산하므로 어느 프레임이든 같은 값)
rng=np.random.default_rng(3); src=rng.choice(np.where(ta<3.8)[0],9000); c0=cen[src]+rng.normal(0,.12,(9000,3)); t0=ta[src]+rng.random(9000)*.12
o=c0-np.array([0,0,9.5]); near=np.exp(-np.linalg.norm(c0-bpos(HIT+.05),axis=1)/2.2)[:,None]
v0=o/np.linalg.norm(o,axis=1,keepdims=True)*rng.gamma(2,1.6,(9000,1))*(.35+2.6*near)+rng.normal(0,.9,(9000,3)); sz=.012+.045*rng.random(9000)**3
TET=np.array([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]],float); TF=np.array([[0,1,2],[0,3,1],[0,2,3],[1,3,2]]); sh=TET[None]*rng.uniform(.4,1.2,(9000,4,3)); ax=rng.normal(size=(9000,3)); ax/=np.linalg.norm(ax,axis=1)[:,None]; sp=rng.uniform(2,14,9000)
def chips(t):
    a=t-t0; m=a>0; a=a[m][:,None]; p=c0[m]+v0[m]*a-np.array([0,0,4.9])*a*a; g=p[:,2]<.03
    p[g,2]=.03; an=sp[m]*a[:,0]; an[g]=1; q=np.concatenate([np.cos(an/2)[:,None],ax[m]*np.sin(an/2)[:,None]],1)
    v=p[:,None]+rot(np.repeat(q,4,0),(sh[m]*sz[m][:,None,None]).reshape(-1,3)).reshape(-1,4,3); return v.reshape(-1,3),(TF[None]+4*np.arange(len(p))[:,None,None]).reshape(-1,3),m
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
def mat(name,col,rough,em=None,st=0,noise=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); I=b.inputs
    I['Base Color'].default_value=(*col,1); I['Roughness'].default_value=rough
    if em: I['Emission Color'].default_value=(*em,1); I['Emission Strength'].default_value=st
    if noise:
        g=nt.nodes.new('ShaderNodeAttribute'); g.attribute_name='rest'; L=nt.links.new; fac=[]
        for sc,de in((.7,6),(9,8)):
            n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc; n.inputs['Detail'].default_value=de; L(g.outputs['Vector'],n.inputs['Vector']); fac.append(n.outputs[0])
        r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].position=.68
        r.color_ramp.elements[0].color=(*[c*.45 for c in col],1); r.color_ramp.elements[1].color=(*[c*1.25 for c in col],1); L(fac[0],r.inputs[0]); L(r.outputs[0],I['Base Color'])
        bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.35; bu.inputs['Distance'].default_value=.03; L(fac[1],bu.inputs['Height']); L(bu.outputs[0],I['Normal'])
    return m
conc=mat('conc',(.33,.32,.31),.85,noise=1); inner=mat('inner',(.42,.38,.34),.95); orb=mat('orb',(0,0,0),1,(1,.36,.08),60)
gr=mat('gr',(.035,.037,.042),.22,noise=1); city=mat('city',(.02,.022,.028),.9); win=mat('win',(0,0,0),1,(1,.62,.28),1.6)
def mesh(name,v,f,mats,mi=None,rest=None,vel=None,smooth=False):
    old=bpy.data.objects.get(name)
    if old: m_=old.data; bpy.data.objects.remove(old); bpy.data.meshes.remove(m_)
    me=bpy.data.meshes.new(name); n=len(f); k=f.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); me.loops.add(n*k); me.loops.foreach_set('vertex_index',np.asarray(f,np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(0,n*k,k,dtype=np.int32))
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index',mi.astype(np.int32))
    me.polygons.foreach_set('use_smooth',np.full(n,smooth))
    for nm,a in(('rest',rest),('velocity',vel)):
        if a is not None: me.attributes.new(nm,'FLOAT_VECTOR','POINT').data.foreach_set('vector',np.asarray(a,np.float32).ravel())
    me.update(); me.validate(); o=bpy.data.objects.new(name,me); S.collection.objects.link(o); return o
def box(lo,hi):
    v=np.array([[x,y,z] for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2])],float); return v,np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])
rest=cen[pid]+V
# 바깥면과 깨진 단면을 구분: 단면은 더 밝고 거칠다
fn=np.cross(rest[Fc[:,1]]-rest[Fc[:,0]],rest[Fc[:,2]]-rest[Fc[:,0]]); fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-12; mi=(np.abs(fn).max(1)<.9995).astype(int)
g=np.array([[-80,-60,0],[80,-60,0],[80,120,0],[-80,120,0]],float); mesh('ground',g,np.array([[0,1,2,3]]),[gr],rest=g)
r2=np.random.default_rng(11)                      # 주변 건물 실루엣과 불 켜진 창
for x0,x1,y0,y1,h in((-19,-8.5,4,16,13),(8.2,17,2,14,10),(-9,-2,24,34,19),(1.5,12,26,36,23),(-30,-20,14,30,21),(18,30,16,30,18)):
    mesh(f'c{x0}',*box((x0,y0,0),(x1,y1,h)),[city])
    for i in range(int((x1-x0)/1.5)):
        for j in range(int(h/2.8)):
            if r2.random()<.13: mesh(f'w{x0}{i}{j}',*box((x0+.5+i*1.5,y0-.03,1+j*2.8),(x0+1.3+i*1.5,y0,2.2+j*2.8)),[win])
def light(kind,loc,to,power,col,size=1):
    l=bpy.data.lights.new('l',kind); l.energy=power; l.color=col
    if kind=='AREA': l.size=size
    o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); o.visible_camera=False; o.visible_glossy=False; return o
light('AREA',(-14,-16,20),(0,0,7),5200,(.42,.60,1),7); light('AREA',(13,14,17),(0,0,8),7000,(.50,.68,1),6)
BL=light('POINT',(0,0,0),(0,0,-1),9000,(1,.42,.13)); BL.data.shadow_soft_size=float(R)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.012,.019,.034,1)
cam=bpy.data.cameras.new('c'); cam.lens=30; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; C=bpy.data.objects.new('c',cam); S.collection.objects.link(C); S.camera=C
S.render.engine='CYCLES'; cy=S.cycles; cy.samples=SPP; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=4; cy.adaptive_threshold=.04; cy.sample_clamp_indirect=6
S.render.fps=24; S.render.use_motion_blur=True; S.render.motion_blur_shutter=.5
S.render.resolution_x=W; S.render.resolution_y=W*16//9; S.view_layers[0].use_pass_z=True
im=S.render.image_settings
try: im.media_type='MULTI_LAYER_IMAGE'
except Exception: pass
im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; im.exr_codec='ZIP'
uu,vv=np.mgrid[0:32,0:17]; th,ph=uu*np.pi/16,vv*np.pi/16; sv=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],-1).reshape(-1,3)*(float(R)*.93); i_,j_=np.mgrid[0:32,0:16]; sf=np.stack([i_*17+j_,i_*17+j_+1,((i_+1)%32)*17+j_+1,((i_+1)%32)*17+j_],-1).reshape(-1,4)
def campos(i):
    u=i/(NF_-1); s=u*u*(3-2*u); t=simt(i); sk=.10*math.exp(-max(0,t-HIT)*3)*(t>HIT)+.05*min(1,max(0,(t-2.2)))*math.exp(-max(0,t-3.0)*2)
    n=[math.sin(i*2.3+k*1.7)+.6*math.sin(i*3.9+k) for k in range(3)]
    p=Vector((3.4-2.2*s,-17.5+1.6*s,1.5)); q=Vector((0,0,8.3-3.0*max(0,min(1,(u-.45)/.5))**1.5)); return p+Vector([sk*a for a in n]),q+Vector([sk*a for a in n[::-1]])
fs=range(*map(int,fr.split(':'))) if ':' in fr else map(int,fr.split(','))
if __name__=='__main__':
  for i in fs:
    fn_=f'{out}/{i:04d}.exr'
    if os.path.exists(fn_): continue
    c0_=time.time(); t=simt(i); h=1/24; e=.004*1; va=verts(t); vb=verts(min(t+rate(i)*e,3.85)); vel=(vb-va)/e
    mesh('tower',va,Fc,[conc,inner],mi,rest,vel)
    cv,cf,m=chips(t)
    if len(cv):
        cw=chips(t+rate(i)*e); keep=np.repeat(m[cw[2]],4); mesh('chips',cv,cf,[inner],None,None,(cw[0][keep]-cv)/e)
    b=bpos(t); mesh('orb',sv+b,sf,[orb],None,None,np.repeat(((bpos(t+rate(i)*e)-b)/e)[None],len(sv),0),True); BL.location=b
    BL.data.energy=9000*(1+1.6*math.exp(-abs(t-HIT-.03)*22))
    p,q=campos(i); C.location=p; C.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler()
    S.frame_set(i+1); S.render.filepath=fn_; bpy.ops.render.render(write_still=True); print(i,round(t,3),round(time.time()-c0_,1),flush=True)
