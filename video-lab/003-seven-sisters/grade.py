"""실험 003-3: 바다 안개, 빛 번짐, 사진의 바랜 색감, 필름 입자.  python grade.py exr폴더 png폴더 [프레임,프레임]"""
import os
for v in('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'): os.environ[v]='1'
import sys,glob,numpy as np,OpenEXR
from multiprocessing import Pool
from PIL import Image
from scipy.ndimage import gaussian_filter
from cam import NF
def rs(a,h,w,f=Image.LANCZOS): return np.stack([np.asarray(Image.fromarray(a[...,c].astype(np.float32)).resize((w,h),f)) for c in range(a.shape[2])],-1)
def one(a):
    f,dst=a; i=int(os.path.basename(f)[:4]); ch={}
    for p in OpenEXR.File(f).parts:
        for k,c in p.channels.items(): ch[k]=c.pixels
    x=ch['ViewLayer.Combined'][...,:3].astype(np.float32); Z=ch['ViewLayer.Depth.Z'].astype(np.float32); Z=Z if Z.ndim==2 else Z[...,0]; sky=Z>8e4
    h=1-np.exp(-(np.minimum(Z,3e4)/5200)**1.05); h=np.where(sky,0,h)[...,None]; x=x*(1-h)+np.array([.80,.83,.82])*.93*h
    H,W=1080,1920; x=np.maximum(rs(x,H,W),0); s=rs(x,270,480,Image.BOX); b=np.maximum(s-.8,0); bl=sum(k*np.stack([gaussian_filter(b[...,c],r) for c in range(3)],-1) for r,k in((3,.10),(18,.10))); x=x+rs(bl,H,W,Image.BICUBIC)
    x=x*1.0; x=np.where(x<.6,x,.6+.4*(1-np.exp(-(x-.6)/.4))); x=np.clip(x,0,1)**(1/2.2)
    x=x+.22*(x-.5)*(1-np.abs(2*x-1)); l=x.mean(2,keepdims=True); x=l+(x-l)*.88; x=.012+x*.98; x+=np.array([.010,.004,-.008])*l+np.array([-.006,.002,.004])*(1-l)
    x+=gaussian_filter(np.random.default_rng(i).normal(0,.012,(H,W)),.7)[...,None]; Image.fromarray((np.clip(x,0,1)*255+.5).astype(np.uint8)).save(f'{dst}/{i:04d}.png',compress_level=1); return i
if __name__=='__main__':
    os.makedirs(sys.argv[2],exist_ok=True); fs=sorted(g for g in glob.glob(sys.argv[1]+'/*.exr') if '.part' not in g)
    if len(sys.argv)>3: q=set(map(int,sys.argv[3].split(','))); fs=[f for f in fs if int(os.path.basename(f)[:4]) in q]
    with Pool(4) as p: print('색 보정',len(p.map(one,[(f,sys.argv[2]) for f in fs],chunksize=1)),'장')
