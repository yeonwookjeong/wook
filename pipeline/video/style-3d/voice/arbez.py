import re,json,wave,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
from a import call
from mix import rd,tight,SR
V='ko-KR-Chirp3-HD-Sadaltager'
# (자막용 대사, 읽는 글, 속도)
L=[
('이 호텔 계단은, 프랑스에서 시작해 스위스에서 끝납니다.',None,1.14),
('침대도 반으로 갈려서, 머리는 스위스, 발은 프랑스에 두고 자죠.',None,1.14),
('그런데 한때는, 이 계단 한 칸에 사람 목숨이 걸려 있었습니다.',None,1.14),
('대체 누가, 국경 위에 건물을 지은 걸까요?',None,1.14),
('시작은, 땅 주인의 잔머리였습니다.',None,1.14),
('1862년, 두 나라가 국경을 새로 긋는데, 하필 이 남자 땅을 지나갑니다.','천팔백육십이 년, 두 나라가 국경을 새로 긋는데, 하필 이 남자 땅을 지나갑니다.',1.14),
('그런데 조약에, 이런 조건이 있었죠. 이미 서 있는 건물은, 건드리지 않는다.',None,1.14),
('그럼, 지금 지으면 되겠네?',None,1.14),
('국경이 확정되기 전에, 3층 건물을 후다닥 올려 버립니다.','국경이 확정되기 전에, 삼 층 건물을 후다닥 올려 버립니다.',1.14),
('프랑스 쪽엔 술집, 스위스 쪽엔 가게. 양쪽 손님을 다 받을 셈이었죠.',None,1.14),
('그런데 80년쯤 뒤, 프랑스에 걸쳐 지은 게 문제가 됩니다. 2차 대전이 터진 거죠.','그런데 팔십 년쯤 뒤, 프랑스에 걸쳐 지은 게 문제가 됩니다. 이차 대전이 터진 거죠.',1.14),
('프랑스를 점령한 독일군은, 이 호텔에도 들어올 수 있었죠.',None,1.14),
('위층까지 몇 칸만 더 가면 되는데, 못 올라갑니다. 일곱 번째 칸부터는, 중립국 스위스였다고 하거든요.',None,1.08),
('바로 그 위층에, 쫓기던 사람들이 숨어 있었습니다.',None,1.14),
('숨겨 준 건 주인 막스 아르베 부부였습니다.',None,1.08),
("훗날 이스라엘은, 그를 '열방의 의인'으로 기립니다.",'훗날 이스라엘은, 그를 열방의 의인으로 기립니다.',1.08),
('지금은 손님들이, 그 일곱 번째 칸을 아무렇지 않게 밟고 오르죠.',None,1.08),
('프랑스와 스위스 사이, 아르베 호텔입니다.',None,1.04),
]
R=list(ThreadPoolExecutor(4).map(lambda x:call(V,x[1] or x[0],None,None,x[2]),L));t=0;o=[];T=[]
for i,((s,_,_),(b,e)) in enumerate(zip(L,R)):
    if not b:raise SystemExit(e)
    x,sr=rd(b);x=tight(x,sr,.09);x=np.interp(np.arange(int(len(x)*SR/sr))*sr/SR,np.arange(len(x)),x)
    g=.32 if i in(3,9,13,15) else .16  # 15: 16줄 뒤 한 박자 쉬고 계단으로 돌아감;T.append({'n':i+1,'start':round(t,2),'end':round(t+len(x)/SR,2),'text':s});o+=[x,np.zeros(int(g*SR))];t+=len(x)/SR+g
y=np.concatenate(o+[np.zeros(SR//2)]);y=np.tanh(y/np.sqrt((y[np.abs(y)>.01]**2).mean())*.15)
w=wave.open('arbez-narration.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype(np.int16).tobytes());w.close()
json.dump(T,open('arbez-timing.json','w'),ensure_ascii=False,indent=1)
for r in T:print(r['n'],r['start'],r['end'],round(len(re.sub(r'[\s,.]','',r['text']))/(r['end']-r['start']),1),'자/초')
