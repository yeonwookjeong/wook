"""실험 002-3: 깊이를 보고 가려지는 먼지, 빛 번짐, 색 보정.  python post.py exr폴더 png폴더 프레임목록|all"""
import os
for v in('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'): os.environ[v]='1'
import sys,math,numpy as np,OpenEXR
from multiprocessing import Pool
from PIL import Image
from scipy.ndimage import gaussian_filter,zoom,median_filter
from smap import simt,NF_
d=np.load('sim.npz'); P=d['P'];ta=d['ta'];cen=d['cen'];ball=d['ball'];R=float(d['R']); FPS=96; HIT=float(d['HIT'])
rng=np.random.default_rng(5); DW,DH=720,1280
def noise(n,s):
    a=sum(gaussian_filter(rng.normal(size=(n,n)),n/k)*n/k for k in(6,12,24,48)); a=(a-a.mean())/a.std(); y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j]; r=np.hypot(x,y); return (np.clip(1-r**2,0,1)**1.3*np.clip(.62+.42*a,0,1.5)).astype(np.float32)
SPR=[noise(128,k) for k in range(12)]
MIP=[[s if m==0 else zoom(s,1/2**m,order=1) for m in range(4)] for s in SPR]
A=np.where(ta<3.75)[0]; near=np.linalg.norm(cen[A]-ball[int(HIT*FPS)+4],axis=1); pr=.32+.6*np.exp(-near/2)
a1=A[rng.random(len(A))<pr]
low=(P[:,:,2]<.7)&(np.arange(len(P))[:,None]/FPS>ta[None]+.15); land=np.where(low.any(0),low.argmax(0)/FPS,9); a2=np.where(land<3.8)[0]; a2=a2[rng.random(len(a2))<.55]
src=np.concatenate([a1,a2]); g=np.r_[np.zeros(len(a1)),np.ones(len(a2))].astype(bool); t0=np.r_[ta[a1],land[a2]]+rng.random(len(src))*.1
n=len(src); r0=rng.uniform(.18,.5,n); gr=rng.uniform(.55,1.25,n); op=rng.uniform(.10,.24,n); dr=rng.normal(0,.35,(n,3)); sid=rng.integers(0,12,n); flip=rng.integers(0,8,n)
im=np.linalg.norm(cen[src]-ball[int(HIT*FPS)+4],axis=1); bl=np.exp(-im/1.6)*(~g)*6
def view(i):
    import shot_cam; return shot_cam.cam(i)
def dust(i,Z):
    t=simt(i); p0,f,r,u,F=view(i); a=t-t0; m=np.where(a>0)[0]; a=a[m]; s=src[m]; G=g[m]
    lag=np.where(G,t0[m],t0[m]+(1-np.exp(-1.5*a))/1.5); k=np.clip(lag*FPS,0,len(P)-1.001); k0=k.astype(int); w=(k-k0)[:,None]
    x=P[k0,s]*(1-w)+P[k0+1,s]*w; e=(1-np.exp(-2.2*a))/2.2
    rad=x*[1,1,0]; rad/=np.linalg.norm(rad,axis=1)[:,None]+.3
    out=cen[s]-ball[int(HIT*FPS)]; out/=np.linalg.norm(out,axis=1)[:,None]
    x=x+dr[m]*a[:,None]+out*(bl[m]*e)[:,None]+rad*(G*7*e)[:,None]; x[:,2]+=.25*a+G*.35*a
    rs=r0[m]*(1+G*.6)+gr[m]*np.sqrt(a)*(1+G*.35); al=op[m]*np.minimum(1,a/.05)*np.exp(-a*.42)*(1+.35*G)
    x[:,2]=np.maximum(x[:,2],rs*.35); q=x-p0; z=q@f; sx=DW/2+F*(q@r)/z*DH; sy=DH/2-F*(q@u)/z*DH; sr=rs/z*F*DH
    b=ball[min(int(t*FPS),len(ball)-1)]; D2=((x-b)**2).sum(1); fl=1+1.6*math.exp(-abs(t-HIT-.03)*22)
    L=np.array([1.,.40,.13])*(fl*5.5/(D2+1.4))[:,None]+np.array([.055,.080,.125])*(.75+.5*np.clip(x[:,2]/14,0,1))[:,None]
    C=np.zeros((DH,DW,3),np.float32);T=np.ones((DH,DW),np.float32)
    for j in np.argsort(z):                       # 앞에서 뒤로 쌓는다
        if z[j]<1.5 or sr[j]<1: continue
        x0,x1=int(max(0,sx[j]-sr[j])),int(min(DW,sx[j]+sr[j]+1)); y0,y1=int(max(0,sy[j]-sr[j])),int(min(DH,sy[j]+sr[j]+1))
        if x1<=x0 or y1<=y0: continue
        lv=min(3,max(0,int(math.log2(128/max(sr[j],1))))) if sr[j]<128 else 0; tx=MIP[sid[m[j]]][lv]; N=tx.shape[0]; fl_=flip[m[j]]
        ix=np.clip(((np.arange(x0,x1)-sx[j]+sr[j])/(2*sr[j])*N).astype(int),0,N-1); iy=np.clip(((np.arange(y0,y1)-sy[j]+sr[j])/(2*sr[j])*N).astype(int),0,N-1)
        if fl_&1: ix=N-1-ix
        if fl_&2: iy=N-1-iy
        t_=(tx.T if fl_&4 else tx)[np.ix_(iy,ix)]; sl=(slice(y0,y1),slice(x0,x1))
        o=np.clip(t_*al[j]*1.5*np.clip((Z[sl]-z[j])/(rs[j]*.9)+.5,0,1),0,.95); C[sl]+=(T[sl]*o)[...,None]*L[j].astype(np.float32); T[sl]*=1-o
    return C,T
def rs(a,h,w,f=Image.BICUBIC): return np.stack([np.asarray(Image.fromarray(a[...,c].astype(np.float32)).resize((w,h),f)) for c in range(a.shape[2])],-1) if a.ndim==3 else np.asarray(Image.fromarray(a.astype(np.float32)).resize((w,h),f))
def one(a):
    i,src_,dst=a; f=OpenEXR.File(f'{src_}/{i:04d}.exr'); ch={}
    for p in f.parts:
        for k,c in p.channels.items(): ch[k]=c.pixels
    col=ch['ViewLayer.Combined'][...,:3].astype(np.float32); Z=ch['ViewLayer.Depth.Z'].astype(np.float32); Z=Z if Z.ndim==2 else Z[...,0]; Z=median_filter(np.minimum(Z,300),5)
    h,w=Z.shape; fog=1-np.exp(-np.maximum(Z-14,0)/70); col=col*(1-fog[...,None])+np.array([.020,.032,.055])*fog[...,None]*1.3
    C,T=dust(i,rs(Z,DH,DW,Image.NEAREST)); T=gaussian_filter(T,1.3); C=np.stack([gaussian_filter(C[...,c],1.3) for c in range(3)],-1); H,W=1920,1080
    col=np.maximum(rs(np.log1p(np.maximum(col,0)),H,W,Image.LANCZOS),0); col=np.expm1(np.minimum(col,6)); col=col*rs(T,H,W)[...,None]+rs(C,H,W)
    s=rs(np.minimum(col,14),480,270,Image.BOX); b=np.maximum(s-.55,0); bl=sum(k*np.stack([gaussian_filter(b[...,c],r) for c in range(3)],-1) for r,k in((2,.10),(8,.10),(28,.13),(70,.10)))*np.array([1.05,.62,.42])
    x=(col+rs(bl,H,W))*1.45; x=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14); x=np.clip(x,0,1)**(1/2.2)
    yy,xx=np.mgrid[0:H,0:W]; x*=(1-.30*(((xx/W-.5)*1.5)**2+((yy/H-.5)*1.4)**2))[...,None]; x+=np.random.default_rng(i).normal(0,.009,(H,W,1)); x*=min(1,(i+1)/5,(NF_-i)/8)
    Image.fromarray((np.clip(x,0,1)*255+.5).astype(np.uint8)).save(f'{dst}/{i:04d}.png',compress_level=1); return i
if __name__=='__main__':
    fs=range(NF_) if sys.argv[3]=='all' else map(int,sys.argv[3].split(',')); os.makedirs(sys.argv[2],exist_ok=True)
    with Pool(4) as p: print(p.map(one,[(i,sys.argv[1],sys.argv[2]) for i in fs],chunksize=1)[-1])
