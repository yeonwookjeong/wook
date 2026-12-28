"""빛 번짐·비네트·필름 입자를 얹고, 동작 속도로 소리를 합성해 MP4로 묶는다."""
import glob,subprocess,numpy as np,wave
from PIL import Image
from scipy.ndimage import gaussian_filter,gaussian_filter1d
from scipy.signal import butter,sosfilt
from bvh import load
fs=sorted(glob.glob('full/*.png')); N=len(fs); W,H=1080,1920; SR=48000
n,_,P=load('data/05_09.bvh',fps=96); P=gaussian_filter1d(P,3,axis=0)[400:400+N*4+1]
def sp(j): return np.linalg.norm(np.diff(P[:,n.index(j)],axis=0),axis=1)*96
T=np.arange(int(N/24*SR))/SR; at=lambda a:np.interp(T,np.arange(len(a))/96,gaussian_filter1d(a,4))
rng=np.random.default_rng(1); mix=np.zeros((len(T),2))
for f,a in((55,.20),(82.4,.13),(110,.10),(164.8,.06),(247,.035)):    # 낮게 깔리는 화음
    for c,d in((0,-.15),(1,.15)): mix[:,c]+=a*np.sin(2*np.pi*(f+d)*T+f)*(1+.25*np.sin(2*np.pi*.23*T+f))
for j,c,f in(('LeftHand',0,900),('RightHand',1,1100),('LeftToeBase',0,350),('RightToeBase',1,420)):
    v=at(sp(j)); g=np.clip((v-.6)/4.5,0,1)**1.6
    z=sosfilt(butter(2,[f*.6,f*1.7],'band',fs=SR,output='sos'),rng.normal(size=len(T)))
    y=z*g*.55+np.sin(2*np.pi*np.cumsum(f*.5+f*.12*np.clip(v,0,5))/SR)*g*.05
    mix[:,c]+=y; mix[:,1-c]+=y*.35
mix*=np.minimum(1,np.minimum(T/.4,(T[-1]-T)/.7))[:,None]; mix=np.tanh(mix/np.abs(mix).max()*1.2)*.75
w=wave.open('a.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype('<i2').tobytes()); w.close()
yy,xx=np.mgrid[0:H,0:W]; vig=(1-.35*(((xx/W-.5)*1.5)**2+((yy/H-.5)*1.3)**2))[...,None]
p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 24 -i - -i a.wav -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709 -c:a aac -b:a 192k -movflags +faststart -shortest out.mp4'.split(),stdin=subprocess.PIPE)
for i,f in enumerate(fs):
    im=Image.open(f).convert('RGB'); a=np.asarray(im,np.float32)/255
    s=np.asarray(im.resize((270,480),Image.BOX),np.float32)/255
    m=np.clip((s.max(2)-.6)/.3,0,1)[...,None]; mean=s.mean(2,keepdims=True); h=np.clip(mean+(s-mean)*3,0,1)*m
    b=sum(k*np.stack([gaussian_filter(h[...,c],r) for c in range(3)],-1) for r,k in((2,.5),(7,.8),(22,1.1)))
    B=np.stack([np.asarray(Image.fromarray(b[...,c].astype(np.float32)).resize((W,H),Image.BICUBIC)) for c in range(3)],-1)
    A=np.asarray(im.resize((W,H),Image.LANCZOS),np.float32)/255
    o=1-(1-A)*(1-np.clip(B,0,1)); o=o*vig+np.random.default_rng(i).normal(0,.008,(H,W,1))
    o*=min(1,(i+1)/8,(N-i)/10); p.stdin.write((np.clip(o,0,1)*255+.5).astype(np.uint8).tobytes())
    if i in(30,76,100): Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).save(f'chk{i}.png')
p.stdin.close(); p.wait()
