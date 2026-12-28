"""실험 003-4: 파도와 바람 소리 합성 -> a.wav"""
import numpy as np,wave
from scipy.signal import butter,sosfilt
from cam import NF
SR=48000; n=int(NF/24*SR); T=np.arange(n)/SR; r=np.random.default_rng(9); f=lambda a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),r.normal(size=n+SR))[SR:]
near=.45+.55*np.clip(T/T[-1],0,1)**1.2; out=[]
for c in(0,1):                       # 화면의 파도와 같은 6.5초 주기. 바다가 있는 왼쪽이 조금 더 크다
    y=0
    for off,g in((0,1),(2.6,.7),(4.4,.5)):
        q=((T+off+c*.12)/6.5)%1; e=np.where(q<.22,(q/.22)**2,np.exp(-(q-.22)*4.2)); y=y+g*e*(f(250,1400)*1.0+f(1500,6500)*.55*np.exp(-((q-.32)/.2)**2))
    w=f(90,420)*(.5+.3*np.sin(T*1.3+c)+.2*np.sin(T*2.9+2*c)); out.append((y*near*(1.1-.35*c)+f(40,160)*.5*near+w*.8*(1.1-.5*T/T[-1])))
m=np.stack(out,1); m*=np.minimum(1,np.minimum(T/.3,(T[-1]-T)/.6))[:,None]; m=np.tanh(m/np.percentile(np.abs(m),99.7)*.9)*.6
w=wave.open('a.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m*32767).astype('<i2').tobytes()); w.close()
