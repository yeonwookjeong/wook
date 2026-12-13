# 00시 일진 생성기 (데스크 j-글). 사용: python3 scripts/ilji/gen.py 2026-12-21 "그날의 한 줄 풍경" > j1221.json
# 기준: 2026-12-13 = 辛酉(60갑자 57번째). 관계 규칙은 기준표 v4와 같음. 문장 표(PH)는 관계별 고정 표현, 날짜로 돌려 씀.
# 00시 일진 생성기: 날짜 -> 일주 -> 띠별 관계 -> 문장 (v4 기준: 좋은 띠=육합/삼합(반합은 자오묘유 낄 때)/방합, 형파해 함께면 뺌; 조심=충)
import datetime,json,sys
ST="甲乙丙丁戊己庚辛壬癸"; STK="갑을병정무기경신임계"
BR="子丑寅卯辰巳午未申酉戌亥"; BRK="자축인묘진사오미신유술해"
ANI=["쥐","소","호랑이","토끼","용","뱀","말","양","원숭이","닭","개","돼지"]
WD="월화수목금토일"
def P(*a): return {frozenset(x) for x in a}
YUK=P((0,1),(2,11),(3,10),(4,9),(5,8),(6,7))
SAM=[{8,0,4},{11,3,7},{2,6,10},{5,9,1}]
BANG=[({2,3,4},"봄"),({5,6,7},"여름"),({8,9,10},"가을"),({11,0,1},"겨울")]
PA=P((0,9),(6,3),(1,4),(7,10),(2,11),(5,8))
HAE=P((0,7),(1,6),(2,5),(3,4),(8,11),(9,10))
WON=P((0,7),(1,6),(2,9),(3,8),(4,11),(5,10))
HYEONG=P((2,5),(5,8),(2,8),(1,10),(10,7),(1,7),(0,3))
JAHYEONG={4,6,9,11}
def rels(d,a):
    s=frozenset((d,a)); r=[]
    if a==d: return ["자형"] if d in JAHYEONG else ["같은띠"]
    if s in YUK: r.append("육합")
    for g in SAM:
        if d in g and a in g: r.append("삼합"); break
    for g,season in BANG:
        if d in g and a in g: r.append("방합:"+season)
    if (a-d)%12==6: r.append("충")
    if s in HYEONG: r.append("형")
    if s in PA: r.append("파")
    if s in HAE: r.append("해")
    if s in WON: r.append("원진")
    return r
def good(r):
    if any(x in r for x in ("형","파","해","충")): return False
    return any(x in r for x in ("육합","삼합")) or any(x.startswith("방합") for x in r)
def jo(w,a,b): c=ord(w[-1])-0xAC00; return w+(a if c>=0 and c%28 else b)
EL_S=["나무","나무","불","불","흙","흙","쇠","쇠","물","물"]; COL=["푸른","푸른","붉은","붉은","누런","누런","흰","흰","검은","검은"]
EL_B=["물","흙","나무","나무","흙","불","불","흙","쇠","쇠","흙","물"]
PH={
"육합":["{X} 짝을 맺는 날이라, 꺼낸 말을 받아 주는 사람이 있사옵니다.","{X} 손을 맞잡는 사이라, 혼자 끙끙대던 일에 거드는 손이 생기옵니다.","{X} 짝이 맞는 날이라, 먼저 건넨 연락에 반가운 답이 오옵니다."],
"삼합":["{X} 한 무리를 이루는 날이라, 혼자보다 여럿일 때 일이 술술 풀리옵니다.","{X} 한편이 되는 날이라, 모임에서 그대 말에 힘이 실리옵니다.","{X} 같은 무리라, 함께 하는 일에 박자가 척척 맞사옵니다."],
"방합":["같은 {S} 기운끼리 만나, 손에 익은 일에서 힘이 붙사옵니다.","{X} 같은 {S}에 속해, 익숙한 사람 곁에서 마음이 놓이옵니다.","같은 {S}의 띠라, 늘 하던 대로 해도 일이 매끄럽사옵니다."],
"충":["{X} 정면으로 맞서는 날이라, 대수롭지 않은 한마디에도 날이 서옵니다.","{X} 마주 부딪히는 자리라, 정해 둔 일정이 흔들리기 쉽사옵니다.","{X} 맞부딪히는 날이라, 몸도 마음도 쉬이 지치옵니다."],
"원진":["{X} 서로 꺼리는 사이라, 까닭 모를 서운함이 불쑥 올라오옵니다.","{X} 서로 꺼리는 사이라, 가까운 사람의 말투가 유난히 거슬리옵니다.","{X} 서로 꺼리는 사이라, 괜히 마음이 꼬이는 순간이 있사옵니다."],
"파":["{X} 깨지는 사이라, 잡아 둔 약속이 어그러지기 쉽사옵니다.","{X} 깨지는 자리라, 다 된 일에 작은 금이 가기 쉽사옵니다.","{X} 깨지는 사이라, 계획한 순서가 한 번쯤 뒤틀리옵니다."],
"형":["{X} 서로 찌르는 사이라, 바른말이 상처로 들리기 쉽사옵니다.","{X} 서로 찌르는 자리라, 서류와 규칙에서 작은 탈이 나기 쉽사옵니다.","{X} 서로 찌르는 사이라, 고집이 맞서 말이 길어지옵니다."],
"해":["{X} 서로 걸리는 사이라, 남의 일에 휘말리기 쉽사옵니다.","{X} 서로 걸리는 자리라, 도와준 일이 생색으로 남기 쉽사옵니다."],
"방합해":["같은 {S}이나 서로 걸리는 사이라, 남의 일에 휘말리기 쉽사옵니다.","같은 {S}이면서 서로 걸리는 사이라, 가까운 사람 일에 발이 묶이기 쉽사옵니다."],
"육합파":["{X} 짝이면서도 깨지는 사이라, 반가운 만남 끝에 작은 어긋남이 남사옵니다."],
"반합":["{X} 한 무리의 끝자락에 서는 사이라, 크게 기대지는 못해도 거드는 손은 있사옵니다."],
"같은띠":["제 띠의 날이라, 촉이 밝아 남보다 먼저 알아채는 일이 많사옵니다."],
"자형":["제 띠가 겹치는 날이라, 한 생각을 붙들고 오래 맴돌게 되옵니다.","제 띠가 겹치는 날이라, 스스로에게 유난히 엄격해지옵니다."],
"없음":["오늘 {Y} 얽힌 데가 없어, 제 걸음대로 가는 날이옵니다.","{Y} 오가는 기운이 없어, 하던 대로 흘러가는 날이옵니다."],
}
def key(r,d,a):
    seas=next((x.split(":")[1] for x in r if x.startswith("방합")),None)
    has=lambda k: k in r
    if not r: return "없음",None
    if has("같은띠") or has("자형"): return r[0],None
    if has("충"): return "충",None
    if has("육합") and has("파"): return "육합파",None
    if has("육합"): return "육합",None
    if has("삼합"): return ("삼합",None) if (d in (0,3,6,9) or a in (0,3,6,9)) else ("반합",None)
    if seas and has("해"): return "방합해",seas
    if seas: return "방합",seas
    if has("원진"): return "원진",None
    if has("형"): return "형",None
    if has("파"): return "파",None
    if has("해"): return "해",None
FLAVOR={}
def build(date,i,flavor):
    db=i%12; X=ANI[db]; Xg=jo(X,"과","와"); Xs=X
    groups={}; order=[]
    for a in range(12):
        r=rels(db,a); k,s=key(r,db,a)
        groups.setdefault((k,s),[]).append(a)
    n=date.toordinal()
    def line(k,s): v=PH[k]; return v[n%len(v)].replace("{X}",Xg).replace("{S}",s or "").replace("{Y}",jo(X,"과","와"))
    good=[g for g in groups if g[0] in ("육합","삼합","방합")]; bad=[g for g in groups if g[0]=="충"]
    rank=["육합","삼합","방합","충","원진","형","육합파","파","방합해","해","반합","같은띠","자형","없음"]
    def ent(g): return ", ".join(ANI[a]+"띠" for a in groups[g])+"\n"+line(*g)
    p2=[ent(g) for g in sorted(good+bad,key=lambda g:rank.index(g[0]))]
    rest=[g for g in groups if g not in good+bad]
    p3=[ent(g) for g in sorted(rest,key=lambda g:rank.index(g[0]))]
    goodA=[ANI[a]+"띠" for g in sorted(good,key=lambda g:rank.index(g[0])) for a in groups[g]]
    badA=[ANI[a]+"띠" for g in bad for a in groups[g]]
    nm=STK[i%10]+BRK[db]
    p1=f"{date.month}월 {date.day}일 {WD[date.weekday()]}요일, {nm}일이옵니다.\n하늘은 {EL_S[i%10]}, 땅은 {EL_B[db]}인 {COL[i%10]} {X}의 날이지요.\n{flavor}\n\n오늘 {Xs}{'과' if jo(X,'과','와').endswith('과') else '와'} 손잡는 띠는 {', '.join(goodA)}.\n{Xg} 정면으로 맞서는 띠는 {', '.join(badA)}이옵니다."
    jid=f"j{date.month:02d}{date.day:02d}"
    why="엔진: "+str(date)+" 일주 "+ST[i%10]+BR[db]+". 기준표 v4: 좋은 띠 = 육합, 삼합(반합은 자오묘유가 낄 때만), 방합, 단 형/파/해가 함께면 뺌. 조심할 띠 = 충. 관계: "+"; ".join(ANI[a]+" "+("/".join(x.split(':')[0] for x in rels(db,a)) or "-") for a in range(12))
    return jid,{"ch":"threads","due":f"{date.month}/{date.day} ({WD[date.weekday()][0]}) 00:00, 자정 일진","extra":f"사진 1장: 그날 일주 그림 ({COL[i%10]} {X})\n4단: 1단 제목 / 2단 좋은 띠와 맞서는 띠 / 3단 나머지 띠 / 4단 링크","kind":"오늘 일진, 띠별 한 줄 (매일 자정 시리즈)","labels":["1/4","2/4","3/4","4/4"],"link":"본문에 링크","p1":p1,"p2":"\n\n".join(p2),"p3":"\n\n".join(p3),"p4":f"띠는 내 여덟 글자 가운데 한 글자, 날의 바깥 기운만 본 것이옵니다.\n내 사주 전체로 보는 오늘의 운세는 여기서 확인하시옵소서 👇\nhttps://www.hundosaju.com/?utm_source=threads&utm_medium=post&utm_campaign={jid}","status":"wait","title":f"오늘 일진, {date.month}/{date.day} {ST[i%10]+BR[db]}일","why":why,"review":"관계형 새 형식(12/12 확정). 띠마다 그날 동물과의 관계를 이유로, 조언 없이 장면 한 문장."}
if __name__=="__main__":
    d=datetime.date.fromisoformat(sys.argv[1]); i=(57+(d-datetime.date(2026,12,13)).days)%60
    jid,doc=build(d,i,sys.argv[2] if len(sys.argv)>2 else "")
    doc["id"]=jid; print(json.dumps(doc,ensure_ascii=False,indent=1))
