import numpy as np
from PIL import Image,ImageFilter,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter as gf, median_filter
L=lambda n:np.asarray(Image.open(n).convert('RGB')).astype(np.float32)/255
now,col,aux,mk=L('s_now.png'),L('s_col.png'),L('s_aux.png'),L('s_mask.png')[...,0]
H,W=mk.shape;e,ao,dp=aux[...,0],aux[...,1],aux[...,2];Y,X=np.mgrid[0:H,0:W].astype(np.float32);rng=np.random.default_rng(3)
hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)/255
def fb(s,o=4):
    r=0
    for i in range(o):n=gf(rng.standard_normal((H,W)).astype(np.float32),s/2**i);r=r+n/n.std()/(1.6**i)
    return r/np.abs(r).max()
lum=lambda c:c@np.array([.3,.59,.11],np.float32)
mix=lambda a,b,t:a+(b-a)*(t[...,None] if np.ndim(t)==2 else t)
fine=gf(rng.standard_normal((H,W)).astype(np.float32),.8);fine/=fine.std();pap=fb(3)
sky=dp>.97; mask=gf(mk,.7)
def save(a,n):Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(n)
save(now,'y1.png')
# 2 종이 모형: 외곽선 없음, 무광, 얕은 초점
c=mix(lum(col)[...,None],col,.82);c=.17+.83*np.clip(c,0,1)**.86;c=c*mix(np.ones(3),hx('#d9b9a0'),ao*.5)
b1=np.stack([gf(c[...,i],5) for i in range(3)],-1);b2=np.stack([gf(c[...,i],13) for i in range(3)],-1)
t=np.clip((np.abs(Y/H-.47)-.24)/.27,0,1)*(1-mask);c=mix(c,b1,np.clip(t*2,0,1));c=mix(c,b2,np.clip(t*2-1,0,1))
c=mix(c,hx('#efe3d2')*(1-.10*(Y/H)[...,None]),sky*.72);save(c*(1+.022*fine[...,None]+.03*pap[...,None]),'y2.png')
# 3 목판화: 정해진 색 몇 개 + 먹선 + 하늘 번짐
pal=np.stack([hx(h) for h in['#20344f','#3d5f78','#7f9da3','#c2c5b4','#efe2c4','#e2b27c','#b9764f','#2f5a50','#6f8c62']])
cc=np.stack([median_filter(col[...,i],5) for i in range(3)],-1);q=((cc[:,:,None]-pal[None,None])**2*np.array([1.,1.1,1.])).sum(-1).argmin(-1);c=pal[q]
red=(col[...,0]-col[...,1:].max(-1))>.22;tw=mix(np.where(red[...,None],np.where((lum(col)>.33)[...,None],hx('#d8432a'),hx('#8f2a2c')),np.where((lum(col)>.62)[...,None],hx('#f6ead2'),hx('#8b93a5'))),hx('#d8432a'),0.);c=mix(c,tw,mask)
y=Y/H;s=mix(np.broadcast_to(hx('#2c5878'),c.shape),hx('#efdcb8'),np.clip(y/.17,0,1)**.8);s=mix(s,hx('#e58f68'),np.clip((y-.19)/.13,0,1));c=np.where((sky&(mk<.5))[...,None],s,c)
c=mix(c,hx('#1b2436'),np.clip(gf(e,.6)*1.15,0,1)*.88);g=fb(1.2,2);c=c*(1+.10*g[...,None]*np.array([1,1,1.]))+.012*fine[...,None];save(mix(c,hx('#efe2c4'),.06),'y3.png')
# 4 연필 선 + 설명한 것만 색
wob=fb(9,3)*1.6;yi=np.clip(Y+wob,0,H-1).astype(int);xi=np.clip(X+np.roll(wob,200,1),0,W-1).astype(int)
ee=e[yi,xi];ll=lum(col);pc=hx('#f3ecdd')*(1+.02*fine[...,None]+.035*pap[...,None]);ink=hx('#2b3a55')
ha=(np.sin((X+Y)*.78+wob*2)>.25)*np.clip((.52-ll)*2.2,0,1);hb=(np.sin((X-Y)*.78+wob*2)>.4)*np.clip((.30-ll)*3,0,1);tone=np.clip(.42-ll,0,1)*.35
fog=1-np.clip((dp-.42)/.45,0,1)*.62;a=np.clip(np.maximum(np.clip(ee*1.1,0,1)*.86,np.maximum(ha,hb)*.40)+tone,0,.95)*fog*np.clip(.72+.35*pap+.12*fine,0,1.1)
c=mix(pc,ink,np.where(sky,0,a));cw=now*1.0;cw=mix(lum(cw)[...,None],cw,1.12);c=mix(c,cw*(1+.05*pap[...,None]),mask);save(c,'y4.png')
F=ImageFont.truetype('node_modules/pretendard/dist/public/static/Pretendard-Bold.otf',30);w,h=540,960;S=Image.new('RGB',(w*4+30,h+58),'#ffffff');d=ImageDraw.Draw(S)
for i,n in enumerate(['1. 지금 (노을 3D)','2. 종이 모형','3. 목판화','4. 설명한 것만 색']):S.paste(Image.open(f'y{i+1}.png').resize((w,h),3),(i*(w+10),58));d.text((i*(w+10)+12,10),n,font=F,fill='#17213d')
S.save('styles.png')
