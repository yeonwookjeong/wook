import math,numpy as np
from smap import simt,NF_
HIT=.55
def cam(i):
    """shot.py의 campos와 같은 카메라: 위치, 앞, 오른쪽, 위, 초점비"""
    u=i/(NF_-1); s=u*u*(3-2*u); t=simt(i); sk=.10*math.exp(-max(0,t-HIT)*3)*(t>HIT)+.05*min(1,max(0,(t-2.2)))*math.exp(-max(0,t-3.0)*2)
    n=np.array([math.sin(i*2.3+k*1.7)+.6*math.sin(i*3.9+k) for k in range(3)])
    p=np.array([3.4-2.2*s,-17.5+1.6*s,1.5])+sk*n; q=np.array([0,0,8.3-3.0*max(0,min(1,(u-.45)/.5))**1.5])+sk*n[::-1]
    f=q-p; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); return p,f,r,np.cross(r,f),30/36
