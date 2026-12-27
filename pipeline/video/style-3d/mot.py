import subprocess,glob,numpy as np
from concurrent.futures import ThreadPoolExecutor
def go(f):
    a=np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",f,"-vf","fps=15,crop=iw:ih*0.6:0:0,scale=90:96,format=gray","-f","rawvideo","-"],capture_output=True).stdout,np.uint8).reshape(-1,96,90).astype(float)
    d=np.abs(np.diff(a,axis=0)).mean((1,2)); med=np.array([np.median(d[max(0,i-5):i+6]) for i in range(len(d))])
    cut=[i for i in range(1,len(d)-1) if d[i]>14 and d[i]>4*med[i]+3]
    st=d<.35; runs=[];c=0
    for v in st:
        if v:c+=1
        else:
            if c>=4:runs.append(c/15)
            c=0
    T=len(a)/15
    return f"{f[5:24]} {T:.0f}s 컷 {len(cut)}회(평균 {T/(len(cut)+1):.1f}s) 정지비율 {st.mean()*100:.0f}% 정지구간 {len(runs)}회 평균 {np.mean(runs) if runs else 0:.1f}s 컷시각 {[round(i/15,1) for i in cut][:22]}"
for r in ThreadPoolExecutor(4).map(go,sorted(glob.glob('vids/*.mp4'),key=lambda x:-int(x.split('/')[1].split('_')[0]))):print(r)
