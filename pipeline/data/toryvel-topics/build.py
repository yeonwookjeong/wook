"""topics.txt를 page/topics.json으로 바꾼다."""
import json,re
old=json.load(open('old/topics.json'))
S={ # 2026-12-28에 검색으로 확인한 것: (상태, 출처)
'세븐시스터즈':('일부',['https://assets.sussexwildlifetrust.org.uk/Files/information-about-the-seven-sisters-and-seaford-head.pdf','https://pmc.ncbi.nlm.nih.gov/articles/PMC5127313/','https://esurf.copernicus.org/articles/11/429/2023/']),
'블루라군':('확인',['https://www.bluelagoon.com/stories/is-blue-lagoon-man-made','https://en.wikipedia.org/wiki/Blue_Lagoon_(geothermal_spa)']),
'리스본':('일부',['https://lisbonquake.com/en-GB/scanner/gaiola-pombalina','https://en.wikipedia.org/wiki/Gaiola_(construction)']),
'시라카와고':('확인',['https://www.mlit.go.jp/tagengo-db/common/001548801.docx','https://www.mlit.go.jp/tagengo-db/common/001780408.docx']),
'곤돌라':('확인',['https://www.traveller.com.au/why-does-the-venetian-gondola-looks-lopsided-h1la7s','https://iscc.marinersmuseum.org/watercraft/gondola/']),
'에그타르트':('일부',['https://en.wikipedia.org/wiki/Pastel_de_nata','https://www.irishtimes.com/life-and-style/food-and-drink/who-invented-the-portuguese-custard-tart-1.3561637']),
'타워브리지':('확인',['https://www.towerbridge.org.uk/discover/history/bus-jump','https://en.wikipedia.org/wiki/Albert_Gunter']),
'로크포르':('일부',['https://www.tourisme-occitanie.com/fr/fiche/patrimoine-naturel/fleurines-de-roquefort-et-rocher-du-combalou-roquefort-sur-soulzon_TFOPNAMIP0120000077/','https://showcaves.com/english/fr/region/Roquefort.html']),
'색을 바꾸는 도시':('일부',['https://www.city.kyoto.lg.jp/tokei/cmsfiles/contents/0000101/101621/sikisaiH280519syusei.pdf','https://japanfs.org/en/news/archives/news_id026587.html']),
'비트라':('확인',['https://design-museum.de/en/information/vitra-campus.html','https://www.dezeen.com/2022/05/24/vitra-fire-station-zaha-hadid-deconstructivism/amp/']),
'풍차':('일부',['https://www.dutchnews.nl/2018/05/10-things-you-should-know-about-dutch-windmills','https://www.museum.de/audioguide/431/17/EN']),
'137년':('확인',['https://www.smithsonianmag.com/smart-news/la-sagrada-familia-receives-building-permit-137-years-after-construction-began-180972390/','https://www.npr.org/2019/06/09/731115388/not-too-little-too-late-unfinished-gaud-basilica-gets-permit-137-years-later'])}
out=[];cat='';used=set()
for l in open('topics.txt'):
    l=l.rstrip('\n')
    if not l or l[0]=='#':continue
    if l[0]=='@':cat=l[1:];n=0;continue
    p=l.split('|');assert len(p)==8,(len(p),l[:60])
    rec,t,pl,h,st,sc,see,note=p;n+=1;chk,src='미확인',[]
    m=re.match(r'src:(\d+) ?',note)
    if m:o=old[int(m[1])];chk,src=o['check'],o['src'];note=note[m.end():]
    for k,(a,b) in S.items():
        if k in t:assert not src;chk,src=a,b;used.add(k)
    if '도쿄타워' in t:chk='확인';o=[x for x in old if x['title']=='도쿄타워 속 한국전쟁 탱크'][0];src=o['src']
    out.append(dict(id=f'{cat[:2].strip()}{n:02d}',cat=cat,title=t,place=pl,hook=h,story=st,scene=sc,see=see,note=note,check=chk,src=src,pick=int(rec=='*')))
assert used==set(S),set(S)-used
assert len({x['id'] for x in out})==len(out),'번호 겹침'
json.dump(out,open('page/topics.json','w'),ensure_ascii=False,indent=0)
from collections import Counter
print(len(out),Counter(x['cat'] for x in out),Counter(x['check'] for x in out),sum(x['pick'] for x in out))
