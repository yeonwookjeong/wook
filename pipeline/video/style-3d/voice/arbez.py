import re,json,wave,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
from a import call
from mix import rd,tight,SR
V='ko-KR-Chirp3-HD-Sadaltager'
# (자막용 대사, 읽는 글, 속도)
L=[("이 계단은 프랑스에서 시작해서, 스위스에서 끝납니다.",None,1.1),
("일곱 번째 칸부터, 나라가 바뀝니다.",None,1.12),
("대체 누가 이렇게 지었을까요?",None,1.12),
("1862년, 두 나라가 국경을 새로 긋기로 합니다.","천팔백육십이 년, 두 나라가 국경을 새로 긋기로 합니다.",1.15),
("조건이 하나 있었습니다. 이미 서 있는 건물은, 건드리지 않는다.",None,1.15),
("그러자 땅 주인은, 국경이 지나갈 자리에 서둘러 건물부터 올립니다.",None,1.15),
("프랑스 쪽엔 술집, 스위스 쪽엔 가게를 열었죠.",None,1.15),
("나중엔 호텔이 되면서, 침대까지 반으로 갈립니다.",None,1.15),
("그런데 전쟁이 터지고, 독일군이 프랑스를 점령합니다.",None,1.12),
("독일군은 1층까지 들어올 수 있었습니다.","독일군은 일 층까지 들어올 수 있었습니다.",1.12),
("하지만 위층은 스위스. 이 계단을 끝까지 오를 수 없었습니다.",None,1.08),
("호텔 주인은 바로 그 위층에, 쫓기던 사람들을 숨겨 줍니다.",None,1.1),
("꼼수로 지은 건물이, 사람을 살린 겁니다.",None,1.08),
("그리고 지금도, 국경 위에서 하룻밤 잘 수 있습니다.",None,1.12),
("바로 프랑스와 스위스 사이,",None,1.1),("아르베 호텔입니다.",None,1.05)]
R=list(ThreadPoolExecutor(4).map(lambda x:call(V,x[1] or x[0],None,None,x[2]),L));t=0;o=[];T=[]
for i,((s,_,_),(b,e)) in enumerate(zip(L,R)):
    if not b:raise SystemExit(e)
    x,sr=rd(b);x=tight(x,sr,.09);x=np.interp(np.arange(int(len(x)*SR/sr))*sr/SR,np.arange(len(x)),x)
    g=.14 if i<14 and i not in(7,10,12) else .30 if i in(7,10,12) else .10;T.append({'n':i+1,'start':round(t,2),'end':round(t+len(x)/SR,2),'text':s});o+=[x,np.zeros(int(g*SR))];t+=len(x)/SR+g
y=np.concatenate(o+[np.zeros(SR//2)]);y=np.tanh(y/np.sqrt((y[np.abs(y)>.01]**2).mean())*.15)
w=wave.open('arbez-narration.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype(np.int16).tobytes());w.close()
json.dump(T,open('arbez-timing.json','w'),ensure_ascii=False,indent=1)
for r in T:print(r['n'],r['start'],r['end'],round(len(re.sub(r'[\s,.]','',r['text']))/(r['end']-r['start']),1),'자/초')
