import json,subprocess,base64,sys
def call(voice,text,model=None,prompt=None,rate=1.0):
    v={"languageCode":"ko-KR","name":voice};inp={"text":text}
    if model:v["modelName"]=model
    if prompt:inp["prompt"]=prompt
    b={"input":inp,"voice":v,"audioConfig":{"audioEncoding":"LINEAR16","sampleRateHertz":24000,"speakingRate":rate}}
    r=subprocess.run(["curl","-sS","-m","50","-X","POST","https://texttospeech.googleapis.com/v1/text:synthesize","-H","Content-Type: application/json","-d",json.dumps(b)],capture_output=True,text=True)
    try:d=json.loads(r.stdout)
    except Exception:return None,(r.stdout+r.stderr)[:300]
    return (base64.b64decode(d["audioContent"]),None) if "audioContent" in d else (None,json.dumps(d)[:350])
if __name__=='__main__':
    t="방송국마다 철탑을 하나씩 세우면, 도시는 철탑 숲이 됩니다."
    for n,a in {"chirp":("ko-KR-Chirp3-HD-Sadaltager",t,None,None,1.2),"gflash":("Sadaltager",t,"gemini-2.5-flash-tts","빠르고 또렷한 유튜브 지식 쇼츠 내레이션. 친구에게 신기한 이야기를 들려주듯 생동감 있게.",1.0),"gpro":("Sadaltager",t,"gemini-2.5-pro-tts","빠르고 또렷한 유튜브 지식 쇼츠 내레이션. 친구에게 신기한 이야기를 들려주듯 생동감 있게.",1.0)}.items():
        d,e=call(*a);print(n,len(d) if d else e)
        if d:open(n+'.wav','wb').write(d)
