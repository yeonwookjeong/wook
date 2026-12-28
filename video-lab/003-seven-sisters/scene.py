"""실험 003-2: 세븐시스터즈를 그린다.
python scene.py --out 폴더 --width 1280 --spp 24 --frames 0:120 | 0,40,80   (맥은 그래픽 칩을 자동으로 쓴다)"""
import argparse,os,sys,math,time,platform,numpy as np,bpy
from mathutils import Vector
from land import n2,n3,fbm,rid,ss,foot,water,top,head_h,grid
from cam import cam,NF
ap=argparse.ArgumentParser(); ap.add_argument('--out',default='exr'); ap.add_argument('--width',type=int,default=1280); ap.add_argument('--spp',type=int,default=24); ap.add_argument('--frames',default=f'0:{NF}'); ap.add_argument('--cpu',action='store_true'); A=ap.parse_args()
os.makedirs(A.out,exist_ok=True); D=np.load('land.npz'); rng=np.random.default_rng(12)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
def mesh(name,v,f,m,attrs={},smooth=True):
    me=bpy.data.meshes.new(name); n,k=f.shape; me.vertices.add(len(v)); me.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); me.loops.add(n*k); me.loops.foreach_set('vertex_index',np.asarray(f,np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(0,n*k,k,dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.full(n,smooth)); me.materials.append(m)
    for nm,a in attrs.items():
        a=np.asarray(a,np.float32)
        if a.ndim==1: me.attributes.new(nm,'FLOAT','POINT').data.foreach_set('value',a)
        else: me.attributes.new(nm,'FLOAT_COLOR','POINT').data.foreach_set('color',np.concatenate([a,np.ones((len(a),1),np.float32)],1).ravel())
    me.update(); o=bpy.data.objects.new(name,me); S.collection.objects.link(o); return o
def mat(name,rough=.9,bumps=(),mottled=.25,spec=.2):
    """정점 색 + 얼룩 + 여러 크기의 요철"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec
    c=N('ShaderNodeAttribute'); c.attribute_name='col'; g=N('ShaderNodeNewGeometry'); nz=N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=bumps[0][0]*.6 if bumps else 1; nz.inputs['Detail'].default_value=7; L(g.outputs['Position'],nz.inputs['Vector'])
    mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=1-mottled; mr.inputs[4].default_value=1+mottled; L(nz.outputs[0],mr.inputs[0])
    mx=N('ShaderNodeVectorMath'); mx.operation='SCALE'; L(c.outputs['Color'],mx.inputs[0]); L(mr.outputs[0],mx.inputs['Scale']); L(mx.outputs[0],b.inputs['Base Color']); pr=None
    for sc,di,st in bumps:
        t=N('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc; t.inputs['Detail'].default_value=6; L(g.outputs['Position'],t.inputs['Vector']); u=N('ShaderNodeBump'); u.inputs['Distance'].default_value=di; u.inputs['Strength'].default_value=st; L(t.outputs[0],u.inputs['Height'])
        if pr: L(pr.outputs[0],u.inputs['Normal'])
        pr=u
    if pr: L(pr.outputs[0],b.inputs['Normal'])
    return m,b
C=lambda *a:np.array(a,np.float32)
mix=lambda a,b,t:a+(b-a)*np.clip(t,0,1)[:,None]
# ---------- 해안 ----------
v=D['cv'];k=D['k'];d=D['d'];r=D['r'];cv=D['c']; x,y,z=v.T.astype(float); n=len(v); col=np.zeros((n,3),np.float32)
b=k==0; X,Y,dd=x[b],y[b],d[b]; q=fbm(X/9,Y/16,4); c=mix(np.tile(C(.23,.19,.150),(b.sum(),1)),C(.36,.315,.26),.5+.9*q); c=mix(c,C(.43,.40,.355),ss(.55,1,dd/np.maximum(foot(Y)-water(Y),1))*(.55+.6*fbm(X/6,Y/9,3)))
c=mix(c,C(.095,.085,.068),ss(9,1,dd+3*n2(Y/14,X/9))*.85); plat=np.clip((fbm(X/7+40,Y/12,4)-.05)*3,0,1)*ss(26,2,dd)*ss(480,640,Y); c=mix(c,C(.050,.052,.036),plat); col[b]=c
f=k==1; X,Y,Zz,rr=x[f],y[f],z[f],r[f]; g=cv[f]; c=np.tile(C(.70,.665,.595),(f.sum(),1)); c=mix(c,C(.70,.60,.44),(fbm(Y/19,Zz/16,4)-.02)*1.3); c=mix(c,C(.60,.61,.55),(fbm(Y/11+30,Zz/22,4)-.08)*1.2)
c=mix(c,C(.33,.31,.275),np.clip((np.sin(Zz*2.1+.8*n2(Y/60,Zz*0))-.86)*7,0,1)*np.clip(.35+n2(Y/9,Zz/3),0,1)*.55); c=mix(c,C(.40,.36,.29),np.clip(g*.5+.15,0,1)*.62)
c=mix(c,C(.45,.33,.19),np.clip(fbm(Y/2.4,Zz/40,3)*1.6-.25,0,1)*ss(.45,1,rr)*.8); c=mix(c,C(.24,.17,.095),ss(.965,.995,rr+.018*n2(Y/3,Y*0))); c=mix(c,C(.40,.40,.31),ss(.10,0,rr)*.6); col[f]=c
G=k==2; X,Y,dd=x[G],y[G],d[G]
def turf(X,Y):
    c=np.tile(C(.060,.082,.030),(len(X),1)); c=mix(c,C(.125,.130,.052),.35+1.1*fbm(X/55,Y/55,5)); c=mix(c,C(.030,.045,.019),(fbm(X/8+50,Y/8,5)-.02)*1.5); return mix(c,C(.165,.145,.075),(fbm(X/4,Y/4+9,3)-.25)*1.1)
c=turf(X,Y); c=mix(c,C(.42,.38,.29),ss(1.0,.25,np.abs(dd-9-4*n2(Y/45,Y*0)))*ss(-.35,.2,n2(Y/25,Y*0+4))*.75); c=mix(c,C(.24,.18,.10),ss(.9,.1,dd)); col[G]=c
m_land,_=mat('coast',.92,((.8,.6,.6),(3.5,.16,.7),(14,.04,.7)),.30)
mesh('coast',v,grid(*D['cs']),m_land,{'col':col})
# ---------- 앞 언덕 ----------
v=D['hv'];X,Y,Zz=v.T.astype(float);he=D['he']; bare=np.clip((fbm(X/3.4+5,Y/3.4,5)-.16)*3.0,0,1)*(.6+.4*np.clip(.5+2*fbm(X/.7,Y/.7+3,4),0,1))
c=mix(turf(X*3,Y*3)*.85,C(.17,.145,.105),bare*.85); c=mix(c,C(.62,.585,.52),ss(1.0,3.0,he+.8*n2(X/2,Y/2))); c=mix(c,C(.42,.39,.33),np.clip((fbm(X/1.6,Y/1.6+70,4)-.28)*3,0,1)*.7)
m_h,_=mat('head',.95,((3,.10,.5),(16,.03,.6),(70,.006,.6)),.3); mesh('head',v,grid(*D['hs'],True),m_h,{'col':c})
# ---------- 먼 곶 ----------
v=D['fv'];X,Y,Zz=v.T.astype(float); c=mix(turf(X/4,Y/4),C(.74,.72,.66),D['fc']*(.75+.5*fbm(X/70,Zz/40,3))); mesh('far',v,grid(*D['fs']),m_land,{'col':c})
# ---------- 풀: 카메라 가까이 한 가닥씩 ----------
Nb=900000; rad=1.5+38*rng.random(Nb)**1.15; an=rng.uniform(-.62,.62,Nb); X,Y=rad*np.sin(an),rad*np.cos(an); hz,s=head_h(X,Y); den=np.clip(1-1.15*np.clip((fbm(X/3.4+5,Y/3.4,5)-.16)*3.0,0,1),.09,1); K=(s<.8)&(rng.random(Nb)<den); X,Y,hz=X[K],Y[K],hz[K]; m_=len(X)
tuft=np.clip(.55+1.3*fbm(X/.9,Y/.9,3),.22,1.6); L_=.062*tuft*rng.uniform(.6,1.5,m_); wd=(.0035+.00022*np.hypot(X,Y))*rng.uniform(.7,1.3,m_); a=rng.uniform(0,2*np.pi,m_); le=rng.normal(.45,.35,m_); ld=rng.normal(.4,.8,m_)
B=np.stack([X,Y,hz-.01],1); sd=np.stack([np.cos(a),np.sin(a),a*0],1)*wd[:,None]; dn=np.stack([np.cos(ld),np.sin(ld)*.6,a*0],1)*(le*L_)[:,None]; up=np.stack([a*0,a*0,L_],1)
V=np.stack([B-sd,B+sd,B+dn*.35+up*.6+sd*.7,B+dn*.35+up*.6-sd*.7,B+dn+up],1).reshape(-1,3); o=5*np.arange(m_)[:,None]; F3=np.concatenate([o+[0,1,2],o+[0,2,3],o+[3,2,4]])
c=turf(X*3,Y*3)*1.25; c=mix(c,C(.27,.225,.115),rng.random(m_)**2.2+.35*fbm(X/2,Y/2+30,3)); c5=np.repeat(c,5,0); c5*=np.tile([.45,.45,.95,.95,1.35],m_)[:,None]; m_g,_=mat('blade',.7,(),.0,.25); mesh('blades',V,F3,m_g,{'col':c5})
# ---------- 돌: 앞 언덕의 백악 자갈, 해변의 낙석 ----------
ph=(1+5**.5)/2; IV=np.array([[-1,ph,0],[1,ph,0],[-1,-ph,0],[1,-ph,0],[0,-1,ph],[0,1,ph],[0,-1,-ph],[0,1,-ph],[ph,0,-1],[ph,0,1],[-ph,0,-1],[-ph,0,1]])/1.9; IF=np.array([[0,11,5],[0,5,1],[0,1,7],[0,7,10],[0,10,11],[1,5,9],[5,11,4],[11,10,2],[10,7,6],[7,1,8],[3,9,4],[3,4,2],[3,2,6],[3,6,8],[3,8,9],[4,9,5],[2,4,11],[6,2,10],[8,6,7],[9,8,1]])
def rocks(name,P,s,c,m):
    n=len(P); w=IV[None]*rng.uniform(.65,1.25,(n,12,1))*(s[:,None]*rng.uniform(.6,1.25,(n,3)))[:,None]; a=rng.uniform(0,6.3,n); x,y=w[...,0]*np.cos(a)[:,None]-w[...,1]*np.sin(a)[:,None],w[...,0]*np.sin(a)[:,None]+w[...,1]*np.cos(a)[:,None]
    mesh(name,(np.stack([x,y,w[...,2]*.75],-1)+P[:,None]).reshape(-1,3),(IF[None]+12*np.arange(n)[:,None,None]).reshape(-1,3),m,{'col':np.repeat(c,12,0)},False)
m_r,_=mat('rock',.9,((9,.03,.4),),.15); n=260000; rad=2+34*rng.random(n); an=rng.uniform(-.6,.6,n); X,Y=rad*np.sin(an),rad*np.cos(an); hz,s=head_h(X,Y); K=(s<.9)&(rng.random(n)<.03+1.0*np.clip((fbm(X/3.4+5,Y/3.4,5)-.14)*3,0,1)+.5*ss(-4,0,s)*(X>3)); X,Y,hz=X[K],Y[K],hz[K]; n=len(X)
rocks('peb',np.stack([X,Y,hz+.004],1),.006+.042*rng.random(n)**9,mix(np.tile(C(.62,.59,.53),(n,1)),C(.26,.23,.19),rng.random(n)**1.4),m_r)
n=70000; Y=np.exp(rng.uniform(np.log(60),np.log(1500),n)); u=rng.random(n)**2.2; ft,wt=foot(Y),water(Y); X=ft-u*(ft-wt)*.8; hgt=(X-wt)/np.maximum(ft-wt,1)*3.6; cl=np.clip(n2(Y/17,Y*0+8)+.55,.05,1); s=(.09+1.5*rng.random(n)**9*(1-u))*cl*np.clip(Y/350,.8,2.2)
rocks('fall',np.stack([X,Y,hgt+.05*s],1),s,mix(np.tile(C(.72,.69,.61),(n,1)),C(.20,.18,.14),u*1.6+.5*rng.random(n)-.25),m_r)
# ---------- 바다 ----------
sy=np.unique(np.concatenate([np.arange(46,600,.55),np.geomspace(600,5200,900)])); so=np.concatenate([np.arange(-9,45,.28),np.geomspace(45,7000,230)]); SY=np.repeat(sy[:,None],len(so),1); SO=np.repeat(so[None],len(sy),0); SX=water(SY)-SO
sea=bpy.data.materials.new('sea'); sea.use_nodes=True; nt=sea.node_tree; N=nt.nodes.new; Lk=nt.links.new; bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); bs.inputs['IOR'].default_value=1.33
at=N('ShaderNodeAttribute'); at.attribute_name='col'; Lk(at.outputs['Color'],bs.inputs['Base Color']); fa=N('ShaderNodeAttribute'); fa.attribute_name='foam'; mr=N('ShaderNodeMapRange'); mr.inputs[3].default_value=.17; mr.inputs[4].default_value=.85; Lk(fa.outputs['Fac'],mr.inputs[0]); Lk(mr.outputs[0],bs.inputs['Roughness'])
ge=N('ShaderNodeNewGeometry'); WN=[]; pr=None
for sc,di,st,sp in((.035,2.0,.45,.12),(.16,.75,.60,.25),(.75,.18,.60,.6),(3.2,.03,.45,1.1)):
    mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(sc,sc*.45,sc); mp.inputs['Rotation'].default_value=(0,0,.35); t=N('ShaderNodeTexNoise'); t.noise_dimensions='4D'; t.inputs['Scale'].default_value=1; t.inputs['Detail'].default_value=3; Lk(ge.outputs['Position'],mp.inputs['Vector']); Lk(mp.outputs[0],t.inputs['Vector']); u=N('ShaderNodeBump'); u.inputs['Distance'].default_value=di; u.inputs['Strength'].default_value=st; Lk(t.outputs[0],u.inputs['Height'])
    if pr: Lk(pr.outputs[0],u.inputs['Normal'])
    pr=u; WN.append((t,mp,sp))
Lk(pr.outputs[0],bs.inputs['Normal'])
def seadata(t):
    """먼바다에서 밀려와 물가에서 부서지는 파도. 시각 t만으로 정해진다"""
    j=2.2*n2(SY/75,SO/90)+.7*n2(SY/19,SO/25); o=np.maximum(SO,-9); lam=15; ph=o/lam+t/6.5+j*.33; q=ph-np.floor(ph); near=ss(70,14,o); A_=.10+.42*ss(75,16,o)*ss(-3,7,o); cr=np.exp(-((q-.10)/.085)**2)+np.exp(-((q-1.10)/.085)**2)
    Z=A_*(cr-.3)*(.55+.6*n2(SY/33+np.floor(ph)*3.7,ph*0))+.10*math.sin(t*2*math.pi/6.5)*near
    br=np.clip(fbm(SX/2.6+t*.12,SY/3.4,4)*1.5+.42,0,1); gate=np.clip(1.3*n2(SY/41+np.floor(ph)*5.1,np.floor(ph)*1.3)+.75,0,1); foam=np.exp(-np.maximum(q-.08,0)*4.2)*(q>.03)*near*gate*br*1.35; foam=np.maximum(foam,ss(3.2,.2,np.abs(o-1.2*math.sin(t*.97)-j*.9))*br*.95); foam=np.clip(foam-.12,0,1)*1.1
    sl=np.clip((fbm(SX/160,SY/420,4)-.12)*1.6,0,1)*ss(20,160,o); c=mix(np.tile(C(.205,.265,.235),(SX.size,1)),C(.36,.375,.325),(ss(130,0,o)*.75).ravel()); c=mix(c,C(.255,.315,.285),sl.ravel()); return np.stack([SX,SY,Z],-1).reshape(-1,3),mix(c,C(.80,.81,.78),foam.ravel()),np.clip(foam,0,1).ravel()
V0,c0,f0=seadata(0.); Osea=mesh('sea',V0,grid(*SX.shape,True),sea,{'col':c0,'foam':f0})
B0=np.array([[-90000,-200,-.7],[90000,-200,-.7],[90000,90000,-.7],[-90000,90000,-.7]],float); mesh('deep',B0,np.array([[0,1,2,3]]),sea,{'col':np.tile(C(.215,.275,.245),(4,1)),'foam':np.zeros(4)})
# ---------- 사람과 갈매기 ----------
sph=[(i,j) for i in range(8) for j in range(5)]; SV=np.array([[math.cos(i*math.pi/4)*math.sin(j*math.pi/4),math.sin(i*math.pi/4)*math.sin(j*math.pi/4),math.cos(j*math.pi/4)] for i,j in sph]); SF=np.array([[i*5+j,i*5+j+1,((i+1)%8)*5+j+1,((i+1)%8)*5+j] for i in range(8) for j in range(4)])
PP=[(258,.62,0,.5),(259.2,.60,0,.5),(301,.45,1,-.6),(302,.47,2,-.6),(303.4,.45,3,-.6),(231,.70,1,.4),(344,.52,2,.7),(410,.4,0,-.4),(412,.42,3,-.4)]; PC=[C(.03,.035,.06),C(.22,.04,.035),C(.05,.05,.05),C(.10,.14,.20)]
def people(t):
    V,F,cc=[],[],[]
    for i,(y,u,kc,sp) in enumerate(PP):
        yy=y+sp*t*1.1; x=water(yy)+u*(foot(yy)-water(yy)); g=u*3.6; w=math.sin(t*6+i)*.16
        for (cx,cy,cz),(sx_,sy_,sz_),co in(((0,0,1.62),(.11,.12,.14),C(.42,.29,.22)),((0,0,1.18),(.22,.17,.36),PC[kc]),((.08,w,.45),(.09,.11,.46),C(.03,.03,.045)),((-.08,-w,.45),(.09,.11,.46),C(.03,.03,.045))): F.append(SF+40*len(V)); V.append(SV*[sx_,sy_,sz_]+[x+cx,yy+cy,g+cz]); cc.append(np.tile(co,(40,1)))
    return np.concatenate(V),np.concatenate(F),np.concatenate(cc)
BD=[(-14,95,47,1,.0),(-20,104,50,1,1.3),(6,150,52,-1,2.1),(30,190,56,-1,.7),(-48,170,43,1,3.0),(52,260,66,-1,4.0)]
def birds(t):
    V,F=[],[]
    for i,(x,y,z,dr,p) in enumerate(BD):
        g=.35+.38*math.sin(t*5.2+p)*max(0,math.sin(t*.9+p*2)); o=np.array([x+dr*6.5*t,y+130+1.5*t,z+.5*math.sin(t*.8+p)]); w=np.array([[0,.22,0],[0,-.20,0],[.42,.10,g*.45],[.40,-.16,g*.45],[.95,-.12,g*.45+.10-.25*g],[-.42,.10,g*.45],[-.40,-.16,g*.45],[-.95,-.12,g*.45+.10-.25*g],[0,.48,-.03],[0,-.5,.0]]); w=w[:,[1,0,2]]*[dr,1,1]
        F.append(np.array([[0,1,3],[0,3,2],[2,3,4],[0,6,1],[0,5,6],[5,7,6],[0,8,1],[1,9,0]])+10*i); V.append(w+o)
    return np.concatenate(V),np.concatenate(F)
v_,f_,c_=people(0); Opp=mesh('people',v_,f_,mat('cloth',.9)[0],{'col':c_}); v_,f_=birds(0); Obd=mesh('birds',v_,f_,mat('bird',.8)[0],{'col':np.tile(C(.75,.76,.76),(len(v_),1))},False)
def setv(o,v,**at):
    o.data.vertices.foreach_set('co',np.asarray(v,np.float32).ravel())
    for k_,a in at.items():
        a=np.asarray(a,np.float32)
        if a.ndim==1: o.data.attributes[k_].data.foreach_set('value',a)
        else: o.data.attributes[k_].data.foreach_set('color',np.concatenate([a,np.ones((len(a),1),np.float32)],1).ravel())
    o.data.update()
# ---------- 하늘과 해 ----------
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; N=nt.nodes.new; Lk=nt.links.new; bg=nt.nodes['Background']; tc=N('ShaderNodeTexCoord'); sx=N('ShaderNodeSeparateXYZ'); Lk(tc.outputs['Generated'],sx.inputs[0])
ra=N('ShaderNodeValToRGB'); ra.color_ramp.elements[0].color=(.80,.83,.82,1); ra.color_ramp.elements[1].color=(.56,.66,.72,1); ra.color_ramp.elements[1].position=.55; Lk(sx.outputs[2],ra.inputs[0])
ad=N('ShaderNodeMath'); ad.operation='ADD'; ad.inputs[1].default_value=.10; Lk(sx.outputs[2],ad.inputs[0]); dv=N('ShaderNodeVectorMath'); dv.operation='DIVIDE'; cb=N('ShaderNodeCombineXYZ'); [Lk(ad.outputs[0],cb.inputs[i]) for i in range(3)]; Lk(tc.outputs['Generated'],dv.inputs[0]); Lk(cb.outputs[0],dv.inputs[1]); mpw=N('ShaderNodeMapping'); mpw.inputs['Scale'].default_value=(.55,.9,0); Lk(dv.outputs[0],mpw.inputs['Vector'])
tn=N('ShaderNodeTexNoise'); tn.inputs['Scale'].default_value=1.0; tn.inputs['Detail'].default_value=9; tn.inputs['Roughness'].default_value=.55; Lk(mpw.outputs[0],tn.inputs['Vector']); r2=N('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position=.36; r2.color_ramp.elements[1].position=.66; Lk(tn.outputs[0],r2.inputs[0]); mx=N('ShaderNodeMix'); mx.data_type='RGBA'; Lk(r2.outputs[0],mx.inputs[0]); Lk(ra.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(.93,.93,.905,1); Lk(mx.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=.82
l=bpy.data.lights.new('sun','SUN'); l.energy=3.8; l.angle=math.radians(3); l.color=(1,.90,.74); so_=bpy.data.objects.new('sun',l); so_.rotation_euler=(-Vector((-.47,-.80,.44))).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(so_)
cd=bpy.data.cameras.new('c'); cd.sensor_fit='HORIZONTAL'; cd.sensor_width=36; cd.lens=724/600*36; cd.clip_end=1e5; cd.clip_start=.1; Cm=bpy.data.objects.new('c',cd); S.collection.objects.link(Cm); S.camera=Cm
# ---------- 렌더 설정: 그래픽 칩이 있으면 자동 사용 ----------
S.render.engine='CYCLES'; cy=S.cycles; dev='CPU'
if not A.cpu:
    pf=bpy.context.preferences.addons['cycles'].preferences
    for typ in('METAL','OPTIX','CUDA','HIP','ONEAPI'):
        try:
            pf.compute_device_type=typ; pf.get_devices(); g=[x for x in pf.devices if x.type==typ]
            if g:
                for x in pf.devices: x.use=x.type==typ
                cy.device='GPU'; dev=typ+' '+g[0].name; break
        except Exception: pass
print('렌더 장치:',dev,'|',platform.machine(),flush=True)
cy.samples=A.spp; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=4; cy.adaptive_threshold=.03; cy.sample_clamp_indirect=5
S.render.use_persistent_data=True; S.render.resolution_x=A.width; S.render.resolution_y=A.width*9//16; S.render.fps=24; S.render.use_motion_blur=False; S.view_layers[0].use_pass_z=True; im=S.render.image_settings
try: im.media_type='MULTI_LAYER_IMAGE'
except Exception: pass
im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; im.exr_codec='ZIP'
fs=list(range(*map(int,A.frames.split(':'))) if ':' in A.frames else map(int,A.frames.split(','))); T0=time.time(); done=0
for i in fs:
    fn=os.path.abspath(f'{A.out}/{i:04d}.exr')
    if os.path.exists(fn): continue                # 중간에 멈춰도 이어서 그린다
    t0=time.time(); t=i/24; v_,c_,f_=seadata(t); setv(Osea,v_,col=c_,foam=f_); setv(Opp,people(t)[0]); setv(Obd,birds(t)[0])
    for tx,mp,sp in WN: tx.inputs['W'].default_value=t*sp; mp.inputs['Location'].default_value=(t*sp*.5,t*sp*.15,0)
    mpw.inputs['Location'].default_value=(t*.006,t*.002,0); p,q=cam(i); Cm.location=p; Cm.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    S.render.filepath=fn+'.part.exr'; bpy.ops.render.render(write_still=True); os.replace(fn+'.part.exr',fn); done+=1; el=time.time()-T0; print(f'{i}번 {time.time()-t0:.1f}초 | 남은 시간 약 {el/done*(len(fs)-fs.index(i)-1)/60:.0f}분',flush=True)
