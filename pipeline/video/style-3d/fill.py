import numpy as np,subprocess
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter as gf
L=lambda n:np.asarray(Image.open(n).convert('RGB')).astype(np.float32)/255
H,W=1920,1080;Y,X=np.mgrid[0:H,0:W].astype(np.float32);rng=np.random.default_rng(3)
def N(s):n=gf(rng.standard_normal((H,W)).astype(np.float32),s);return n/n.std()
fine=N(.8);pap=np.clip((N(3)+N(1.5)*.6)/5,-1,1);wob=(N(9)+N(4)*.5)*.7;edge=N(26)
hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)/255
mix=lambda a,b,t:a+(b-a)*(t[...,None] if np.ndim(t)==2 else t);lum=lambda c:c@np.array([.3,.59,.11],np.float32)
yi=np.clip(Y+wob,0,H-1).astype(int);xi=np.clip(X+np.roll(wob,200,1),0,W-1).astype(int)
def pencil(col,aux):
    e,dp=aux[...,0][yi,xi],aux[...,2];l=lum(col);pc=hx('#f3ecdd')*(1+.02*fine[...,None]+.035*pap[...,None])
    ha=(np.sin((X+Y)*.78+wob*2)>.25)*np.clip((.52-l)*2.2,0,1);hb=(np.sin((X-Y)*.78+wob*2)>.4)*np.clip((.30-l)*3,0,1)
    a=np.clip(np.maximum(np.clip(e*1.1,0,1)*.86,np.maximum(ha,hb)*.40)+np.clip(.42-l,0,1)*.35,0,.95)*(1-np.clip((dp-.42)/.45,0,1)*.62)*np.clip(.72+.35*pap+.12*fine,0,1.1)
    return mix(pc,hx('#2b3a55'),np.where(dp>.97,0,a))
MP=pencil(L('s_Mcol.png'),L('s_Maux.png'));P=pencil(L('s_col.png'),L('s_aux.png'))
mm=gf(L('s_Mmask.png')[...,0],.7);tm=gf(L('s_mask.png')[...,0],.7);Mn,now,dk,ph=L('s_Mnow.png'),L('s_now.png'),L('s_dark.png'),L('end2.png')
P=mix(P,mix(P,hx('#2b3a55'),.22),tm)
C={n:np.asarray(Image.open(n+'.png').convert('RGBA')).astype(np.float32)/255 for n in('k1','k2','c1','c2')}
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
R=np.hypot((X-533)*1.15,Y-1050)
def fr(t):
    A=mix(MP,Mn,mm)
    if t<2.6:
        drain=ss(1.5,1.95,t);A=mix(MP,Mn,mm*(1-drain));f=ss(0,60,Y+edge*14-(1980-ss(1.75,2.55,t)*2000));f=f if t>1.75 else 0*Y;c=mix(A,P,f)
    else:
        f=ss(0,34,Y+edge*7-(1500-ss(3.1,5.1,t)*1450))if t>3.1 else 0*Y;c=mix(P,now,tm*f)
        if t>5.2:
            r=ss(5.2,6.6,t)**1.3*1750;g=ss(-90,0,r-R+edge*38);full=mix(now,dk,float(ss(5.9,6.9,t)));c=mix(c,full,g)
        if t>7.2:
            z=1+.035*(1-np.cos(np.pi*min((t-7.2)/3.3,1)))/2;w,h=W/z,H/z;q=np.asarray(Image.fromarray((ph*255).astype(np.uint8)).transform((W,H),Image.AFFINE,(1/z,0,(W-w)*.494,0,1/z,(H-h)*.45),Image.BICUBIC)).astype(np.float32)/255;c=mix(c,q,float(np.clip((t-7.2)/.333,0,1)))
    k='k1' if .1<t<1.5 else 'k2' if 1.8<t<3.1 else 'c1' if 6.7<t<7.65 else 'c2' if t>=7.65 else None
    if k:c=c*(1-C[k][...,3:])+C[k][...,:3]*C[k][...,3:]
    return (np.clip(c,0,1)*255).astype(np.uint8)
if __name__=='__main__':
    F=ImageFont.truetype('node_modules/pretendard/dist/public/static/Pretendard-Bold.otf',30);S=Image.new('RGB',(3*550-10,2*(960+58)),'#fff');d=ImageDraw.Draw(S)
    for i,(t,n) in enumerate([(0,'1. 시작: 문제만 색'),(3.05,'2. 설명 전: 전부 연필 선'),(4.1,'3. 설명 중: 아는 만큼 색'),(5.19,'4. 탑 설명 끝'),(6.05,'5. 도시로 색이 번짐'),(9,'6. 실제 사진')]):
        x,y=i%3*550,i//3*1018;S.paste(Image.fromarray(fr(t)).resize((540,960),3),(x,y+58));d.text((x+12,y+10),n,font=F,fill='#17213d')
    S.save('stages.png')
    p=subprocess.Popen('ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -c:v libx264 -preset fast -crf 19 -pix_fmt yuv420p fill-test.mp4'.split(),stdin=subprocess.PIPE)
    with Pool(4) as o:
        for f in o.imap(fr,[i/30 for i in range(282)],chunksize=4):p.stdin.write(f.tobytes())
    p.stdin.close();p.wait()
