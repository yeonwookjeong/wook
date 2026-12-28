"""실험 002-4: 물리 결과(풀려난 조각, 땅에 닿은 조각)로 충돌음과 붕괴음을 합성한다"""
import numpy as np,wave
from scipy.signal import butter,sosfilt
from smap import _s,_r,simt,NF_
d=np.load('sim.npz'); P=d['P'];ta=d['ta'];HIT=float(d['HIT']); SR=48000; n=int(NF_/24*SR); T=np.arange(n)/SR; rng=np.random.default_rng(2)
sim=np.interp(T,np.arange(len(_s))/24,_s); rt=np.interp(T,np.arange(len(_r))/24,_r); wall=lambda s:np.interp(s,_s,np.arange(len(_s))/24)
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x); lp=lambda x,a:sosfilt(butter(2,a,'low',fs=SR,output='sos'),x)
low=(P[:,:,2]<.7)&(np.arange(len(P))[:,None]/96>ta[None]+.15); land=low.argmax(0)/96; land=land[low.any(0)]
def dens(ev,w): h,_=np.histogram(ev,np.arange(0,3.9,.02)); return np.interp(sim,np.arange(len(h))*.02+.01,np.convolve(h,np.hanning(w)/np.hanning(w).sum(),'same'))
br,gd=dens(ta[ta<3.8],7),dens(land,9); br/=br.max();gd/=gd.max()
N=lambda:rng.normal(size=n); th=wall(HIT); u=np.maximum(T-th,0); on=T>=th
y=bp(N(),500,1600)*np.clip(1-np.abs(T-th)/th,0,1)**3*(~on)*1.1                         # 날아오는 바람 소리
y+=on*(np.sin(2*np.pi*(38*u+30*(1-np.exp(-u*9))/9*3))*np.exp(-u*2.6)*1.5+bp(N(),120,2500)*np.exp(-u*13)*2.0+lp(N(),180)*np.exp(-u*2)*3)
y+=lp(N(),110)*np.sqrt(gd+.4*br)*on*7+bp(N(),180,900)*(gd**.8+.5*br)*on*1.3            # 무너지는 저음과 콘크리트
L,Rr=y.copy(),y.copy()
ev=np.r_[ta[(ta<3.8)],land]; ev=rng.choice(ev,900)                                     # 조각 하나하나의 부딪힘
for e in ev:
    a=int(wall(e+rng.random()*.05)*SR); m=int(SR*rng.uniform(.015,.07)); 
    if a+m>=n: continue
    f=rng.uniform(300,3200)*(.45+.55*min(1,rt[a])); q=np.arange(m)/SR; c=(np.sin(2*np.pi*f*q)*.5+rng.normal(size=m)*.5)*np.exp(-q*90)*rng.gamma(1.2,.16); p=rng.random(); L[a:a+m]+=c*p; Rr[a:a+m]+=c*(1-p)
mix=np.stack([L,Rr],1); mix*=np.minimum(1,np.minimum(T/.1,(T[-1]-T)/.45))[:,None]; mix=np.tanh(mix/np.percentile(np.abs(mix),99.5)*1.3)*.85
w=wave.open('a.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype('<i2').tobytes());w.close()
for a in range(8): print(a/2,'초 음량',np.sqrt((mix[int(a*SR/2):int((a+1)*SR/2)]**2).mean()).round(2),end=' | ')
