"""대사 목록을 AI 목소리 A로 녹음해 mp3와 줄별 시간표(json)를 만든다. 클라우드 환경에서만 실행된다(목소리 키가 거기에만 있음)."""
import re,json,wave,os,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
from a import call
from mix import rd,tight,SR
V='ko-KR-Chirp3-HD-Sadaltager'
def narrate(L,name,pause=(),gap=.16,long=.32):
    """L: (자막용 대사, 읽는 글 또는 None, 속도). pause: 뒤에 길게 쉴 줄 번호(1부터)."""
    R=list(ThreadPoolExecutor(4).map(lambda x:call(V,x[1] or x[0],None,None,x[2]),L));t=0;o=[];T=[]
    for i,((s,_,_),(b,e)) in enumerate(zip(L,R),1):
        if not b:raise SystemExit(f'{i}번 줄 실패: {e}')
        x,sr=rd(b);x=tight(x,sr,.09);x=np.interp(np.arange(int(len(x)*SR/sr))*sr/SR,np.arange(len(x)),x)
        T.append({'n':i,'start':round(t,2),'end':round(t+len(x)/SR,2),'text':s})
        g=long if i in pause else gap;o+=[x,np.zeros(int(g*SR))];t+=len(x)/SR+g
    y=np.concatenate(o+[np.zeros(SR//2)]);y=np.tanh(y/np.sqrt((y[np.abs(y)>.01]**2).mean())*.15)
    w=wave.open(name+'.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype(np.int16).tobytes());w.close()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',name+'.wav','-b:a','192k',name+'-narration.mp3'],check=True);os.remove(name+'.wav')
    json.dump(T,open(name+'-timing.json','w'),ensure_ascii=False,indent=1)
    for r in T:print(r['n'],r['start'],r['end'],round(len(re.sub(r'[\s,.]','',r['text']))/(r['end']-r['start']),1),'자/초')
