import numpy as np
from scipy.optimize import least_squares
def cam(p,X):
    hc,D,ph,f,cx,cy,asp,az,roll=p
    x,y,z=np.asarray(X,float).T
    # 카메라: 방위 az, 거리 D, 높이 hc
    c,s=np.cos(az),np.sin(az); r=x*c-z*s; d=D-(x*s+z*c); v=y-hc
    zc=d*np.cos(ph)-v*np.sin(ph); yc=v*np.cos(ph)+d*np.sin(ph)
    X_=r/zc; Y_=-yc/zc; cr,sr=np.cos(roll),np.sin(roll)
    return np.c_[cx+f*(cr*X_-sr*Y_), cy+f*asp*(sr*X_+cr*Y_)]
P=[(0,333,0),(0,273,0),(0,250,0),(0,157,0),(0,144,0)];U=[(588,143),(586,478),(586,585),(581,985),(580,1030)]
W=47
best=None
for az0 in np.arange(-3,3.2,.4):
  for D0 in (300,600,1200):
    def res(p):
        a=(cam(p,P)-U).ravel()/2.5
        # 옆쪽 두 다리: 어느 모서리인지는 화면 좌우 끝으로 고른다
        f=cam(p,[(W,0,W),(W,0,-W),(-W,0,-W),(-W,0,W)]); R=f[f[:,0].argmax()];L=f[f[:,0].argmin()]
        k=cam(p,[(a_,150,b_) for a_ in(-15,15) for b_ in(-15,15)])[:,0]
        n=f[f[:,1].argmax()];t=cam(p,[(a_,144,b_) for a_ in(-11.2,11.2) for b_ in(-11.2,11.2)]);tn=t[t[:,1].argmax(),0]
        hz=cam(p,[(-np.sin(p[7])*4e4,p[0]-60,-np.cos(p[7])*4e4)])[0,1]
        return np.r_[a,(R-(795,1470))/6,(L[0]-432)/8,(L[1]-1350)/20,(n[0]-622)/6,(tn-600)/5,(t[:,0].max()-637)/4,(t[:,0].min()-520)/4,(k.max()-655)/4,(k.min()-505)/4,(hz-601)/4,(p[6]-1)*4,(p[4]-667)/120,(p[5]-1000)/250]
    try:q=least_squares(res,[260,D0,.3,D0*4,667,1000,1,az0,0],x_scale=[50,200,.2,1000,100,200,.1,.5,.02],max_nfev=400)
    except Exception:continue
    if best is None or q.cost<best.cost:best=q
p=best.x;print('cost',best.cost);print('hc D pitch° f cx cy asp az° roll°',np.round([p[0],p[1],np.degrees(p[2]),p[3],p[4],p[5],p[6],np.degrees(p[7]),np.degrees(p[8])],2))
print(np.round(cam(p,P)));print(np.round(cam(p,[(W,0,W),(W,0,-W),(-W,0,-W),(-W,0,W)])))
np.save('p.npy',p)
