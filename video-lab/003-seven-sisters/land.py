"""실험 003-1: 사진에서 읽은 거리·높이로 세븐시스터즈 해안을 짓는다 -> land.npz
좌표: 카메라가 원점 위 45m, +y가 보는 방향(깊이), +x가 육지 쪽, z가 높이. 사진 픽셀 -> 거리 = 45*724/(y-168)"""
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.interpolate import PchipInterpolator as PI
_r=np.random.default_rng(4); L2=_r.uniform(-1,1,(256,256)); L3=_r.uniform(-1,1,(64,64,64))
def n2(x,y):
    c=[]; 
    for a in(x,y): i=np.floor(a); f=a-i; c.append(i+f*f*f*(f*(f*6-15)+10))
    return map_coordinates(L2,np.broadcast_arrays(*c),order=1,mode='grid-wrap')
def n3(x,y,z):
    c=[]
    for a in(x,y,z): i=np.floor(a); f=a-i; c.append(i+f*f*(3-2*f))
    return map_coordinates(L3,np.broadcast_arrays(*c),order=1,mode='grid-wrap')
def fbm(x,y,o=5,g=.5): return sum(g**k*n2(x*2**k+17.3*k,y*2**k-9.1*k) for k in range(o))
def rid(x,y,o=4): return sum(.5**k*(1-2*np.abs(n2(x*2**k+7.7*k,y*2**k+3.1*k))) for k in range(o))/1.9
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
ly=np.log
def curve(p): p=np.array(p,float); f=PI(ly(p[:,0]),p[:,1]); return lambda y:f(ly(np.clip(y,p[0,0],p[-1,0])))
foot=curve([(40,62),(90,84),(160,98),(254,106),(341,114),(464,117),(620,128),(802,134),(1000,128),(1187,114),(1450,66),(1746,0),(2400,-170),(3700,-511),(5200,-930)])
water=curve([(40,22),(90,34),(201,52),(336,79),(486,87),(693,83),(900,82),(1086,78),(1400,38),(1715,-36),(2400,-215),(3700,-545),(5200,-985)])
top=curve([(40,13),(110,15),(180,20),(254,27),(341,33),(410,43),(470,58),(560,62),(650,56),(760,38),(830,35),(950,52),(1130,86),(1220,84),(1370,60),(1480,57),(1620,66),(1760,60),(1920,54),(2150,76),(2350,84),(2600,74),(2850,90),(3300,120),(3800,128),(5200,120)])
def coast(ny=3300):
    y=np.concatenate([np.arange(46,560,.30),np.geomspace(560,5200,ny-1714)]); y=np.unique(y)
    u_b=np.linspace(0,1,90); u_f=np.linspace(0,1,260); u_g=np.concatenate([[0],np.geomspace(.25,900,210)])
    Y=y[:,None]; F=foot(Y)+3.0*fbm(Y/38,Y*0+2,3)+1.2*fbm(Y/9,Y*0+5,3); Wt=water(Y); H=top(Y)+1.2*n2(Y/21,Y*0)
    # 해변: 바다 밑 -25m에서 절벽 발치까지
    xb=(Wt-25)+(F-Wt+25)*u_b; zb=np.interp(u_b,[0,1],[0,1])[None]*0+ (xb-Wt)/np.maximum(F-Wt,1)*3.6; zb=np.where(xb<Wt,(xb-Wt)*.06,zb)
    berm=.28*np.sin((xb-Wt)/6.5+1.2*n2(Y/30,xb*0))*ss(4,12,xb-Wt); zb=zb+berm+.16*fbm(xb/3,Y/3,3)+.5*np.maximum(0,fbm(xb/5+9,Y/7,4)-.35)*ss(14,0,xb-Wt)*3
    # 절벽면: 세로 골, 튀어나온 버팀벽, 층리
    z0=3.6; zf=z0+(H-z0)*u_f; h=(H-z0); r=(zf-z0)
    sc=np.clip(h/45,.35,1.6)
    gul=(rid(Y/30+.02*zf,zf/260,3)*7.5+rid(Y/10+.012*zf,zf/80+4,4)*3.6)*sc+rid(Y/3.1,zf/26+9,3)*.95+fbm(Y/1.5,zf/3.2,4)*.55
    lay=.42*np.sign(np.sin(zf*2.1+.8*n2(Y/60,zf*0)))*np.clip(n2(Y/7,zf/2.2)+.35,0,1)
    blk=1.25*np.round(2.5*n3(Y/3.6,zf/5.2,zf*0+3.3))/2.5
    lean=r*.17+.9*np.sin(np.pi*u_f)*1.5; scree=4.5*np.exp(-r/(2.2+2.2*np.clip(n2(Y/17,Y*0+8)+.3,0,1)*2))*np.clip(n2(Y/22,Y*0+3)+.45,0,1)
    fade=ss(0,.05,u_f)
    xf=F+lean+(gul+lay+blk)*fade-scree*(1-ss(.3,.6,u_f))+scree[:,:1]*0
    edge=xf[:,-1:]
    zf=np.repeat(zf,1,0) if zf.shape==xf.shape else np.broadcast_to(zf,xf.shape).copy(); zf[:,0]-=2.2; xf[:,0]-=1.0      # 발치를 해변 밑으로 묻어 틈을 없앤다
    # 초지: 가장자리에서 안쪽 능선으로 올라간다
    d=u_g[None]; rg=np.interp(y,[40,200,500,900,1600,2600,5200],[24,70,104,112,112,122,128])[:,None]; Hs=np.maximum(rg,H-4)
    zg=H+(Hs-H)*ss(-60,430,d)-(Hs-H)*ss(-60,430,0)+ (3.2*fbm(Y/95,d/95,4)+.22*fbm(Y/5,d/5,3))*ss(0,25,d)+.10*fbm(Y/1.3,d/1.3,2)-.9*np.exp(-d/1.2)
    xg=edge+d
    X=np.concatenate([xb,xf,xg],1); Z=np.concatenate([zb,zf,zg],1); YY=np.repeat(Y,X.shape[1],1)
    YY[:,90:350]+=(.35*fbm(zf/3,Y/3,3))*fade
    kind=np.concatenate([np.zeros_like(xb),np.ones_like(xf),np.full_like(xg,2)],1)
    dist=np.concatenate([xb-Wt,np.full_like(xf,50),np.repeat(d,len(y),0)],1)       # 해변: 물에서의 거리, 초지: 절벽 끝에서의 거리
    rel=np.concatenate([xb*0,np.repeat(u_f[None],len(y),0),xg*0+1],1); cav=np.concatenate([xb*0,(gul-gul.mean())/gul.std(),xg*0],1)
    return X,YY,Z,kind,dist,rel,cav
def head_h(x,y):
    """사진 맨 앞의 어두운 언덕"""
    E=np.interp(x,[-60,-14,-7,-3.2,0,6,14,30,60],[-6,7,14,21,25,26.5,26,31,44])+1.5*fbm(x/4,y*0+3,3)
    s=y-E; base=43.2-.0045*np.maximum(y,0)**2-.050*np.maximum(y,0)-.016*np.maximum(-x,0)**1.55+.006*np.maximum(x-6,0)**1.6
    g=base+.32*fbm(x/3.2,y/3.2,4)+.13*fbm(x/.75,y/.75,4)
    k=np.maximum(s,0); return np.maximum(g-2.6*np.minimum(k,1.5)-(3.0+.6*fbm(x/3,y/3,3))*np.maximum(k-.6,0),-2),s
def headland():
    a=np.concatenate([-np.geomspace(90,.5,330),np.linspace(-.45,.45,20),np.geomspace(.5,90,330)]); b=np.concatenate([np.linspace(-14,1,60),np.linspace(1.03,34,1000),np.linspace(34.1,70,240)])
    X,Y=np.meshgrid(a,b,indexing='ij'); X=X*np.clip((np.abs(Y)+7)/32,.25,1); Z,s=head_h(X,Y); return X,Y,Z,s
def far():
    y0=4600; u=np.linspace(0,1,500); v=np.linspace(0,1,60); U,V=np.meshgrid(u,v,indexing='ij'); X=-1840+1500*U
    h=(np.interp(U,[0,.03,.2,.45,.75,1],[25,78,118,128,122,105])+5*fbm(U*9,U*0,3)); c=np.interp(U,[0,.1,.35,.6,1],[1,.85,.6,.45,.3])*h*.62
    Z=np.where(V<.4,c*V/.4,c+(h-c)*ss(.4,1,V)); Y=y0+np.where(V<.4,V*30,12+(V-.4)*1500)+14*rid(U*60,V*.7); return X,Y,Z,(V<.4)
def grid(n,m,flip=False):
    i,j=np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij'); q=np.stack([i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j],-1).reshape(-1,4); return q[:,::-1] if flip else q
if __name__=='__main__':
    import time; t=time.time(); X,Y,Z,k,d,r,c=coast(); print(X.shape,np.isfinite(X).all(),time.time()-t)
    hx,hy,hz,hs=headland(); fx,fy,fz,fc=far(); f=np.float32; st=lambda *a:np.stack(a,-1).reshape(-1,3).astype(f)
    np.savez('land.npz',cv=st(X,Y,Z),cs=X.shape,k=k.ravel().astype(f),d=d.ravel().astype(f),r=r.ravel().astype(f),c=c.ravel().astype(f),hv=st(hx,hy,hz),hs=hx.shape,he=hs.ravel().astype(f),fv=st(fx,fy,fz),fs=fx.shape,fc=fc.ravel().astype(f)); print(time.time()-t)
