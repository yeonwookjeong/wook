"""BVH -> 관절 월드 좌표 (미터, z가 위). 의존성은 numpy 하나."""
import numpy as np, re
def load(path, fps=24, leg=0.87):
    tok=open(path).read().split(); i=0; names=[];par=[];off=[];ch=[];stack=[];cur=None
    while tok[i]!='MOTION':
        t=tok[i]
        if t in('ROOT','JOINT','End'):
            names.append(tok[i+1] if t!='End' else names[-1]+'_end'); par.append(stack[-1] if stack else -1)
            off.append([0,0,0]); ch.append([]); cur=len(names)-1; i+=2
        elif t=='{': stack.append(cur); i+=1
        elif t=='}': stack.pop(); i+=1
        elif t=='OFFSET': off[cur]=[float(x) for x in tok[i+1:i+4]]; i+=4
        elif t=='CHANNELS': n=int(tok[i+1]); ch[cur]=tok[i+2:i+2+n]; i+=2+n
        else: i+=1
    nf=int(tok[i+2]); dt=float(tok[i+5]); D=np.array(tok[i+6:],float).reshape(nf,-1)
    P=np.zeros((nf,len(names),3)); R=[None]*len(names); k=0
    for j in range(len(names)):
        r=np.tile(np.eye(3),(nf,1,1)); tr=np.tile(np.array(off[j],float),(nf,1))
        for c in ch[j]:
            v=D[:,k]; k+=1
            ax='XYZ'.index(c[0])
            if c.endswith('position'): tr[:,ax]=v if par[j]<0 else tr[:,ax]+v
            else:
                a=np.radians(v); m=np.tile(np.eye(3),(nf,1,1)); b,d=(ax+1)%3,(ax+2)%3
                m[:,b,b]=m[:,d,d]=np.cos(a); m[:,b,d]=-np.sin(a); m[:,d,b]=np.sin(a); r=r@m
        if par[j]<0: P[:,j]=tr; R[j]=r
        else: P[:,j]=P[:,par[j]]+np.einsum('nij,nj->ni',R[par[j]],tr); R[j]=R[par[j]]@r
    ix={n:a for a,n in enumerate(names)}
    L=sum(np.linalg.norm(P[0,ix[a]]-P[0,ix[b]]) for a,b in [('LeftUpLeg','LeftLeg'),('LeftLeg','LeftFoot'),('RightUpLeg','RightLeg'),('RightLeg','RightFoot')])/2
    P=P*leg/L; P=np.stack([P[...,0],-P[...,2],P[...,1]],-1)
    T=np.arange(1,nf-1,1/(fps*dt)); a=T.astype(int); w=(T-a)[:,None,None]
    P=P[a]*(1-w)+P[np.minimum(a+1,nf-1)]*w
    P[...,2]-=np.percentile(P[...,2].min(1),2)
    return names,par,P
