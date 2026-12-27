import sys,io,wave,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'.')
from a import call
SR=48000;D=18.4;N=int(SR*D);S3='../s3/'
# (목표 시작, 최대 끝, 문장, [자막 번호와 글자 비중])
S=[(0.0,3.05,"방송국마다 철탑을 하나씩 세우면, 도시는 철탑 숲이 됩니다.",[(0,14),(1,10)]),
(3.1,7.55,"그래서 하나로 합치기로 했는데, 도시 끝까지 전파가 닿으려면 훨씬 더 높아야 했습니다.",[(2,13),(3,12),(4,10)]),
(7.65,10.2,"하지만 전쟁에 진 나라엔, 좋은 강철이 귀했습니다.",[(5,10),(6,10)]),
(10.3,14.75,"그래서 고철이 된 미군 탱크를, 녹여 썼다는 증언이 남아 있는, 삼백삼십삼 미터 철탑.",[(7,12),(8,12),(9,9)]),
(14.85,16.0,"바로 일본 도쿄의,",[(10,7)]),(16.05,17.6,"도쿄타워입니다.",[(11,7)])]
def rd(b):
    w=wave.open(io.BytesIO(b));return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768,w.getframerate()
def tight(x,sr,keep=.07):
    n=sr//100;e=np.sqrt((x[:len(x)//n*n].reshape(-1,n)**2).mean(1));q=e<max(.004,e.max()*.02);k=np.where(~q)[0];o=[];c=0
    for i in range(max(0,k[0]-1),min(len(q),k[-1]+4)):
        c=c+1 if q[i] else 0
        if c*.01<=keep:o.append(x[i*n:(i+1)*n])
    return np.concatenate(o)
def fit(x,sr,mx):
    t=len(x)/sr;r=max(1.0,t/mx);r=min(r,1.35)
    p=subprocess.run(["ffmpeg","-loglevel","error","-f","f32le","-ar",str(sr),"-ac","1","-i","-","-af",f"atempo={r:.4f}","-ar",str(SR),"-f","f32le","-"],input=x.astype(np.float32).tobytes(),capture_output=True).stdout
    return np.frombuffer(p,np.float32),r
rng=np.random.default_rng(1)
def sfx():
    o=np.zeros(N+SR*3,np.float32)
    def add(t,x,g):i=max(0,int(t*SR));o[i:i+len(x)]+=g*x[:len(o)-i]
    T=lambda d:np.arange(int(d*SR))/SR
    def lpn(d,f0,f1):# 필터를 움직이는 바람 소리
        t=T(d);x=rng.standard_normal(len(t));y=np.zeros(len(t));a=1-np.exp(-2*np.pi*np.linspace(f0,f1,len(t))/SR);s=0
        for i in range(len(t)):s+=a[i]*(x[i]-s);y[i]=s
        y/=np.abs(y).max()+1e-9;return y*np.sin(np.pi*t/d)**1.5
    def thud(f=70,d=.35,m=.4):t=T(d);return np.sin(2*np.pi*(f*t+f*.6*.05*(1-np.exp(-t/.05))))*np.exp(-t/.09)+m*rng.standard_normal(len(t))*np.exp(-t/.02)
    def clank(f,d=.3):t=T(d);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t/(.07/k**.5)) for k in(1,2.76,5.4))/3
    for i,t in enumerate([0,.02,.3,.6,.85,1.06,1.2,1.3]):add(t,thud(90+i*9),.26);add(t+.03,clank(520+i*60),.10)
    for i in range(30):add(1.55+i*.035,clank(500+rng.random()*600,.15),.05)
    for t,d,g in[(1.4,.95,.22),(3.1,1.0,.24),(5.0,.8,.14),(6.75,.8,.22),(8.6,.7,.15),(11.6,1.1,.2),(13.3,1.8,.22)]:add(t,lpn(d,500,2600),g)
    for t0,s,n in[(5.15,.34,5),(7.55,.2,5)]:
        for i in range(n):t=T(.5);add(t0+i*s,np.sin(2*np.pi*880*t)*np.exp(-t/.12),.055)
    t=T(.6);add(6.95,np.sin(2*np.pi*(180*t+500*t*t))*np.sin(np.pi*t/.6),.10)
    add(9.3,lpn(1.25,1500,220),.42);add(9.35,thud(48,.8,.2),.36)
    for i in range(26):add(9.55+rng.random()*.85,clank(260+rng.random()*900,.2),.075)
    for i in range(12):add(10.15+((i*5)%12)*.075+.42,thud(58,.4,.5),.30)
    for i in range(34):add(12.3+i*.036,clank(420+i*22,.14),.055)
    t=T(2.2);add(15.55,sum(np.sin(2*np.pi*f*t) for f in(523.25,659.25,783.99))/3*np.minimum(t/.02,1)*np.exp(-t/.8),.16)
    # 낮은 박동
    t=np.arange(N)/SR
    for b in np.arange(0,15.4,.5):add(b,thud(52,.22,.03),.13)
    pad=sum(np.sin(2*np.pi*f*t) for f in(110,164.8,220))/3*(.8+.2*np.sin(2*np.pi*.25*t));o[:N]+=.045*pad
    return o[:N]
def one(v):
    nm,full=v;y=np.zeros(N,np.float32);cap=[];rp=[]
    R=list(ThreadPoolExecutor(3).map(lambda s:call(full,s[2],None,None,1.15),S));cur=0
    for (t0,t1,tx,cs),(b,e) in zip(S,R):
        if not b:raise SystemExit(e)
        x,sr=rd(b);x=tight(x,sr);t=t0;x,r=fit(x,sr,t1-t);i=int(t*SR);y[i:i+len(x)]+=x[:N-i];d=len(x)/SR;rp.append(f"{t:.1f}+{d:.2f}s x{r:.2f}");w=sum(c for _,c in cs);a=t
        for q,c in cs:cap.append([q,a]);a+=d*c/w
    y/=np.sqrt((y[np.abs(y)>.01]**2).mean())/.16
    env=np.convolve(np.abs(y),np.ones(2400)/2400,'same');m=y+FX*(1-.45*np.clip(env/.08,0,1));m=np.tanh(m*1.05)*.93
    w=wave.open(nm+'.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((m*32767).astype(np.int16).tobytes());w.close()
    inp=[];f='';l='0:v'
    for k,(q,a) in enumerate(cap):
        e=cap[k+1][1] if k+1<len(cap) else D;inp+=['-loop','1','-framerate','30','-t',str(D),'-i',f'{S3}q{q}.png'];f+=f"[{l}][{k+2}]overlay=enable='gte(t,{a:.3f})*lt(t,{e:.3f})'[o{k}];";l=f'o{k}'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','base.mp4','-i',nm+'.wav',*inp,'-filter_complex',f+f'[{l}]scale=720:-2[z]','-map','[z]','-map','1:a','-t',str(D),'-c:v','libx264','-preset','veryfast','-crf','23','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',nm+'.mp4'],check=True)
    return nm+' '+' | '.join(rp)
FX=sfx()
if __name__=='__main__':
    V=[('A_Sadaltager','ko-KR-Chirp3-HD-Sadaltager'),('B_Puck','ko-KR-Chirp3-HD-Puck'),('C_Kore','ko-KR-Chirp3-HD-Kore')]
    for r in ThreadPoolExecutor(3).map(one,V):print(r)
