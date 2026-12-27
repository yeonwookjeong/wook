import re,json,wave,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
from a import call
from mix import rd,tight,SR
V='ko-KR-Chirp3-HD-Sadaltager'
# (자막용 대사, 읽는 글, 속도)
L=[("방송국마다 철탑을 하나씩 세우면, 도시는 철탑 숲이 됩니다.","방송국마다 철탑을 하나씩 세우면, 도시는, 철탑 숲이 됩니다.",1.05),
("실제로 이 도시엔 방송국 세 곳이 세운 150미터 넘는 철탑이 셋이나 있었고, 방송국은 더 생길 참이었죠.","실제로 이 도시엔 방송국 세 곳이 세운 백오십 미터 넘는 철탑이 셋이나 있었고, 방송국은 더 생길 참이었죠.",1.15),
("그래서 탑 하나로 합치기로 합니다.",None,1.15),
("그런데 전파를 멀리 보내려면, 380미터는 돼야 한다고 봤습니다.","그런데 전파를 멀리 보내려면, 삼백팔십 미터는 돼야 한다고 봤습니다.",1.15),
("문제는 바람이었죠. 그 높이면 안테나가 몇 미터씩 흔들려서, 집집마다 TV 화면이 깨집니다.","문제는 바람이었죠. 그 높이면 안테나가 몇 미터씩 흔들려서, 집집마다 티비 화면이 깨집니다.",1.15),
("그래서 47미터를 잘라 냅니다.","그래서 사십칠 미터를 잘라 냅니다.",1.15),
("이번엔 태풍과 지진을 버텨야 했습니다. 그래서 용접 대신, 무겁지만 확실한 리벳으로 박아 올리죠.",None,1.15),
("그러자 이번엔 철이 문제였습니다. 4천 톤이 필요한데, 전쟁에 진 이 나라엔 좋은 강철이 귀했거든요.","그러자 이번엔 철이 문제였습니다. 사천 톤이 필요한데, 전쟁에 진 이 나라엔 좋은 강철이 귀했거든요.",1.15),
("그때 눈에 들어온 게, 한국전쟁이 끝나고 고철이 된 미군 탱크였습니다.",None,1.12),
("90대쯤을 녹여, 탑 위쪽 철골로 썼다고 하죠. 확실한 기록이 아니라, 해체업자 쪽 증언으로 전해지는 이야기입니다.","구십 대쯤을 녹여, 탑 위쪽 철골로 썼다고 하죠. 확실한 기록이 아니라, 해체업자 쪽 증언으로 전해지는 이야기입니다.",1.15),
("그렇게 탑이 하늘로 솟자, 이번엔 비행기가 문제였습니다.",None,1.15),
("원래는 은백색으로 칠할 계획이었는데, 너무 높아 위험하다며 항공업계가 눈에 띄는 색을 요구한 겁니다.",None,1.15),
("그래서 이 탑은, 주황과 흰색이 됐습니다.",None,1.12),
("철탑 숲을 막으려다, 바람에 깎이고, 비행기 때문에 색까지 바뀐 탑.",None,1.12),
("바로 일본 도쿄의,",None,1.1),("도쿄타워입니다.",None,1.05)]
R=list(ThreadPoolExecutor(4).map(lambda x:call(V,x[1] or x[0],None,None,x[2]),L));t=0;o=[];T=[]
for i,((s,_,_),(b,e)) in enumerate(zip(L,R)):
    if not b:raise SystemExit(e)
    x,sr=rd(b);x=tight(x,sr,.09);x=np.interp(np.arange(int(len(x)*SR/sr))*sr/SR,np.arange(len(x)),x)
    g=.14 if i<13 else .22 if i==13 else .10;T.append({'n':i+1,'start':round(t,2),'end':round(t+len(x)/SR,2),'text':s});o+=[x,np.zeros(int(g*SR))];t+=len(x)/SR+g
y=np.concatenate(o+[np.zeros(SR//2)]);y=np.tanh(y/np.sqrt((y[np.abs(y)>.01]**2).mean())*.15)
w=wave.open('v9-narration.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype(np.int16).tobytes());w.close()
json.dump(T,open('v9-timing.json','w'),ensure_ascii=False,indent=1)
for r in T:print(r['n'],r['start'],r['end'],round(len(re.sub(r'[\s,.]','',r['text']))/(r['end']-r['start']),1),'자/초')
