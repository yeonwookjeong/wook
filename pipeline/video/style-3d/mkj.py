s=open('h.html').read()
def rp(a,b):
    global s
    assert a in s,a[:70]; s=s.replace(a,b,1)
# 도시 높이: 이야기 동안은 낮게, 마지막에 자라남
rp("const J=await","const uG={value:-600};const grow=(m)=>{m.onBeforeCompile=(o=>s=>{o&&o(s);s.uniforms.uG=uG;s.vertexShader='uniform float uG;attribute float fl;\\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\\nfloat gd=length(position.xz),gg=mix(.10,1.,smoothstep(gd,gd+420.,uG));if(position.y>11.)transformed.y=11.+(position.y-11.)*gg;if(fl>.5)transformed.y*=smoothstep(gd,gd+420.,uG);')})(m.onBeforeCompile);return m};const city=[];\nconst J=await")
rp("m.castShadow=m.receiveShadow=true;S.add(m)}\n// 먼 도시와","m.castShadow=m.receiveShadow=true;grow(m.material);m.customDepthMaterial=grow(new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,side:T.DoubleSide}));m.frustumCulled=false;city.push(m);S.add(m)}\n// 먼 도시와")
rp("for(let i=0;i<120;i++){const a=R()*6.283,d=rr(76,100);","const TA=AZ-54*Math.PI/180;for(let i=0;i<120;i++){const a=R()*6.283,d=rr(76,100);if(Math.cos(a-(Math.PI/2-TA))>.72)continue;")
rp("const quad=(k,a,b,c,d,n,u,v,col)=>{const q=Q3[k]||(Q3[k]={p:[],n:[],u:[],c:[]});","let FL=0;const quad=(k,a,b,c,d,n,u,v,col)=>{const q=Q3[k]||(Q3[k]={p:[],n:[],u:[],c:[],f:[]});")
rp("q.c.push(col.r,col.g,col.b)}};","q.c.push(col.r,col.g,col.b);q.f.push(FL)}};")
rp("o.addScaledVector(az,d/2);const c=new T.Color(col)","o.addScaledVector(az,d/2);{const tc=V(Math.sin(AZ-54*Math.PI/180)*130,0,Math.cos(AZ-54*Math.PI/180)*130);FL=o.distanceTo(tc)<92?1:0}const c=new T.Color(col)")
rp("g.setAttribute('color',new T.Float32BufferAttribute(q.c,3));const m=","g.setAttribute('color',new T.Float32BufferAttribute(q.c,3));g.setAttribute('fl',new T.Float32BufferAttribute(q.f,1));const m=")
# 후처리: 연필 + 색 가면
rp("ot:{value:0}","ot:{value:0},mk:{value:null},iv:{value:new T.Matrix4()},cp0:{value:new T.Vector3()},rad:{value:-400},tm:{value:0}")
rp("uniform float k,dk,ot;","uniform float k,dk,ot,rad,tm;uniform sampler2D mk;uniform mat4 iv;uniform vec3 cp0;float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}")
i=s.index("uniform float k,dk,ot,rad");
# h()가 vn보다 먼저 와야 하므로 이름을 바꾼다
s=s[:i]+s[i:].replace("float vn(vec2 p)","float h2(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5);}float vn(vec2 p)",1).replace("mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y)","mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+1.),f.x),f.y)",1)
rp("void main(){vec3 col=texture2D(c,u).rgb;float d=D(u);vec2 o=px*k*1.05;","void main(){vec2 u0=u;float bt=floor(tm*8.);vec2 jt=(vec2(vn(gl_FragCoord.xy/(26.*k)+bt*7.3),vn(gl_FragCoord.xy/(26.*k)+bt*3.1+40.))-.5)*px*k*2.6;float mm=texture2D(mk,u0).r;vec4 wp4=iv*vec4(u0*2.-1.,texture2D(z,u0).r*2.-1.,1.);vec3 wpp=wp4.xyz/wp4.w;vec3 dr=normalize(wpp-cp0);if(D(u0)>30000.)wpp=cp0+dr*1300.;float sp1=smoothstep(-70.,0.,rad-min(length(wpp),2700.)+(vn(gl_FragCoord.xy/(60.*k))-.5)*160.);mm=max(mm,sp1);vec2 u=mm>.5?u0:u0+jt;vec3 col=texture2D(c,u).rgb;float d=D(u);vec2 o=px*k*1.05;")
rp("smoothstep(1500.,5000.,d)*.75","smoothstep(420.,2200.,d)*.8")
rp("if(ot<.5)col=mix(col,col*vec3(.22,.20,.36),e*.78);","""vec3 raw=col;col=mix(col,col*vec3(.22,.20,.36),e*.78);""")
rp("gl_FragColor=vec4(col,1.);}`});const MG","""{float l=dot(pow(raw,vec3(1./2.2)),vec3(.3,.59,.11));vec2 gp1=gl_FragCoord.xy/k;float gr=vn(gp1*.7)+vn(gp1*.33)*.7+vn(gp1*1.6)*.5;gr=gr/1.1-1.;float fg=1.-clamp((log(d/50.)/6.5-.42)/.45,0.,1.)*.62;float hs=sin((gp1.x+gp1.y)*.72+vn(gp1*.03+bt)*5.);float ha=smoothstep(.0,.5,hs)*clamp((.50-l)*2.2,0.,1.);float a=clamp(max(e0*.92,ha*.34)+clamp(.46-l,0.,1.)*.62,0.,.95)*fg*clamp(.86+.30*gr,0.,1.1);a=max(a,texture2D(mk,u).g*(.34+.3*clamp(.6-l,0.,1.))*(1.-mm));if(d>30000.)a=0.;vec3 pp=vec3(.953,.925,.867)*(1.+.045*gr);vec3 pc=mix(pp,vec3(.16,.22,.34),a);col=mix(pc,col,smoothstep(.2,.8,mm));}gl_FragColor=vec4(col,1.);}`});const MG""")

ENG=r"""
// ===== 이어진 한 장면 =====
MG.visible=false;
const uF={value:-10},MV='uniform float uF;varying float wy;varying float cc;\n#ifdef USE_INSTANCING\nattribute float cm;\n#endif\nvoid main(){vec4 p=vec4(position,1.);cc=1.;\n#ifdef USE_INSTANCING\np=instanceMatrix*p;cc=cm;\n#endif\nvec4 w=modelMatrix*p;wy=w.y;gl_Position=projectionMatrix*viewMatrix*w;}';
const mT=new T.ShaderMaterial({uniforms:{uF},vertexShader:MV,fragmentShader:'uniform float uF;varying float wy;varying float cc;void main(){gl_FragColor=vec4(smoothstep(uF+3.,uF-3.,wy)*cc,1.,0.,1.);}'});
const m1=new T.MeshBasicMaterial({color:'#fff',fog:false}),m0=new T.MeshBasicMaterial({color:'#000',fog:false,side:T.DoubleSide}),m0c=grow(new T.MeshBasicMaterial({color:'#000',fog:false,side:T.DoubleSide})),nmc=grow(new T.MeshNormalMaterial({side:T.DoubleSide}));
const TI=tower.children.filter(o=>o.isInstancedMesh),TB=tower.children.filter(o=>!o.isInstancedMesh).map(o=>[o,o.position.y,o.scale.clone()]);
TI.forEach(m=>{m.geometry=m.geometry.clone();m.geometry.setAttribute('cm',new T.InstancedBufferAttribute(new Float32Array(m.count).fill(1),1));m.userData.d=m.userData.m0.map(([M,y,j],i)=>{const p=V(),q=new T.Quaternion(),c=V();M.decompose(p,q,c);return{p,q,c,y,j,r:R(),a:R()*6.283,ax:V(R()-.5,R()-.5,R()-.5).normalize()}})});
const cl=x=>Math.min(1,Math.max(0,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},bk=(x,c=1.6)=>{x=cl(x);return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)},io=x=>{x=cl(x);return x*x*x*(x*(x*6-15)+10)},lp=(a,b,u)=>a+(b-a)*u;
const pol=(o,r,y=0)=>V(Math.sin(AZ+o*Math.PI/180)*r,y,Math.cos(AZ+o*Math.PI/180)*r);
// 방송국 철탑: 뼈대 하나를 여러 개로
const mastG=(()=>{const P=[],N=[],C=[],u=new T.BoxGeometry(1,1,1).toNonIndexed(),pa=u.attributes.position,na=u.attributes.normal,o=new T.Object3D(),q=V();const add=(a,b,t,c)=>{o.position.copy(a).lerp(b,.5);o.up.set(0,1,.01);o.lookAt(b);o.scale.set(t,t,a.distanceTo(b)+t*.4);o.updateMatrix();const k=new T.Color(c);for(let i=0;i<pa.count;i++){q.fromBufferAttribute(pa,i).applyMatrix4(o.matrix);P.push(q.x,q.y,q.z);q.fromBufferAttribute(na,i).applyQuaternion(o.quaternion);N.push(q.x,q.y,q.z);C.push(k.r,k.g,k.b)}};
 const n=9,H=120,c=(k,i)=>{const w=(1-k/n)*9+.8;return V([w,w,-w,-w][i],H*.84*k/n,[w,-w,-w,w][i])};for(let k=0;k<n;k++){const m=k%3==2?'#fffaf0':'#f4562c';for(let i=0;i<4;i++){const j=(i+1)%4;add(c(k,i),c(k+1,i),1.5,m);add(c(k,i),c(k+1,j),.8,m);add(c(k,j),c(k+1,i),.8,m);add(c(k+1,i),c(k+1,j),.8,m)}}add(V(0,H*.84,0),V(0,H,0),1.2,'#f4562c');add(V(0,H*.84,0),V(0,H*.84+2,0),6,'#fffaf0');
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('normal',new T.Float32BufferAttribute(N,3));g.setAttribute('color',new T.Float32BufferAttribute(C,3));return g})();
const mm0=new T.MeshLambertMaterial({vertexColors:true}),MS=[];
[[60,185,-.25],[78,95,-.05],[38,170,.3],[58,60,.6],[24,105,.85],[80,120,1.06],[10,190,1.2],[95,60,1.3]].forEach(([o,r,t])=>MS.push([o,r,t]));for(let i=0;i<30;i++)MS.push([rr(-150,210),rr(70,470),1.55+i*.035]);
const masts=MS.map(([o,r,t],i)=>{const m=new T.Mesh(mastG,mm0);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;const p=pol(o,r);S.add(m);return{m,p,t,h:rr(.72,1.12),q:3.15+R()*.55}});
// 전파
const rings=[...Array(5)].map(()=>{const m=new T.Mesh(new T.TorusGeometry(1,.011,6,120),new T.MeshBasicMaterial({color:'#12a3b8',fog:false}));m.rotation.x=Math.PI/2;m.visible=false;m.frustumCulled=false;S.add(m);return m});
// 전차
const og=L('#77824a'),od=L('#4d5638'),ob=L('#363d33');
const tanks=[...Array(12)].map((_,i)=>{const g=new T.Group(),b=(w,h,d,x,y,z,m)=>{const o=new T.Mesh(box,m);o.scale.set(w,h,d);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;g.add(o);return o};
 b(1.7,2.4,12,-3.1,1.3,0,ob);b(1.7,2.4,12,3.1,1.3,0,ob);b(5,2,11,0,2.4,0,og);b(8.2,.6,11.2,0,3,0,og);b(4.6,2.1,5,0,4.3,-.6,og);b(3.4,.7,3.6,0,5.6,-.8,od);b(.8,.8,7.5,0,4.5,5,od);b(1.3,1.1,1.2,0,4.5,8.6,ob);for(let k=0;k<5;k++)for(const s of[-1,1]){const w=new T.Mesh(new T.CylinderGeometry(1,1,.5,10),od);w.rotation.z=Math.PI/2;w.position.set(s*4.05,1.25,-4.4+k*2.2);g.add(w)}
 const c=i%4,ro=(i/4)|0,f=pol(-54,60+ro*19),sd=pol(-54+90,(c-1.5)*17+(ro%2?4:-4));const p=f.add(sd).setY(.5);g.rotation.y=AZ-54*Math.PI/180+rr(-.25,.25)+.5;g.scale.setScalar(1.12);g.visible=false;S.add(g);return{g,p,t:10.15+((i*5)%12)*.075,q:11.75+((i*7)%12)*.06}});
const tk=new Set(),bs=new Set(tower.children);tanks.forEach(k=>k.g.traverse(o=>tk.add(o)));masts.forEach(k=>tk.add(k.m));rings.forEach(k=>tk.add(k));
// 카메라: [시각, 방위차, 거리, 높이, 볼 높이, 화각]
const K=[[0,70,330,30,58,50],[.9,57,300,40,60,50],[1.5,50,312,60,58,50],[2.3,33,560,255,30,50],[3.1,27,585,268,28,50],[3.95,9,265,95,58,52],[4.9,0,248,92,66,52],[5.6,-15,430,190,62,52],[6.7,-22,452,205,66,52],[7.45,-41,300,70,168,62],[8.5,-47,292,64,176,62],[9.15,-62,205,58,74,60],[9.95,-66,200,56,66,60],[10.6,-58,205,70,8,56,58],[11.55,-51,192,64,10,56,58],[12.5,-28,335,130,150,62],[13.4,-14,372,175,150,58],[16,-8,380,185,150,56]];
K.forEach(k=>{if(k.length<7)k.push(0)});const M=K.map((k,i)=>k.map((v,c)=>{if(!i||i==K.length-1)return 0;const a=(v-K[i-1][c])/(k[0]-K[i-1][0]),b=(K[i+1][c]-v)/(K[i+1][0]-k[0]);return a*b<=0?0:2*a*b/(a+b)}));
const pose=t=>{t=Math.min(t,K[K.length-1][0]-.001);let i=0;while(K[i+1][0]<=t)i++;const h=K[i+1][0]-K[i][0],u=(t-K[i][0])/h,u2=u*u,u3=u2*u;const v=K[i].map((a,c)=>(2*u3-3*u2+1)*a+(u3-2*u2+u)*h*M[i][c]+(-2*u3+3*u2)*K[i+1][c]+(u3-u2)*h*M[i+1][c]);const p=pol(v[1],v[2],v[3]);const sh=t>9.35&&t<10.1?(10.1-t)*2.2:0;const g=pol(-54,v[6]);return[p.x+Math.sin(t*71)*sh,p.y+Math.sin(t*93)*sh,p.z,g.x,v[4]+Math.sin(t*83)*sh,g.z,v[5]]};
const O4=new T.Matrix4(),pp=V(),qq=new T.Quaternion(),sc=V(),q2=new T.Quaternion();
window.at=t=>{
 uG.value=t<13.3?-600:lp(-60,3200,Math.pow(cl((t-13.3)/1.7),1.6));post.uniforms.rad.value=t<13.3?-400:lp(-70,3300,Math.pow(cl((t-13.3)/1.55),1.8));post.uniforms.tm.value=t;
 // 철탑이 솟고, 가운데로 빨려 들어감
 for(const k of masts){const up=bk((t-k.t)/.42,2.2),gn=io((t-k.q)/.62),v=t>k.t&&gn<1;k.m.visible=v;if(!v)continue;k.m.position.copy(k.p).multiplyScalar(1-gn);k.m.position.y=Math.sin(gn*Math.PI)*70;const s=1-gn*.75;k.m.scale.set(s,Math.max(.01,up*k.h*s),s);k.m.rotation.set(0,k.t*9+gn*5,Math.sin(gn*Math.PI)*.5)}
 // 탑: 낮은 연필 탑 -> 쭉 늘어남
 const st=bk((t-6.95)/.6,1.9);tower.scale.set(lp(.66,1,st),lp(.42,1,st),lp(.66,1,st));tower.visible=t>3.6;
 const fillA=lp(-10,118,ss(8.55,9.3,t));uF.value=t<11.7?fillA:lp(118,420,ss(11.7,13.2,t));
 const pA=cl((t-3.6)/1.15);
 TI.forEach((m,mi)=>{const A=m.geometry.attributes.cm.array;m.userData.d.forEach((b,i)=>{const f=b.y/333;pp.copy(b.p);qq.copy(b.q);sc.copy(b.c);let c=1;
  if(t<9.3){const u=(pA*1.2-f-.05*b.j)/.16;if(u<=0)sc.set(0,0,0);else if(u<1){pp.y+=(1-bk(u))*60;pp.x*=1+(1-u)*2;pp.z*=1+(1-u)*2;sc.multiplyScalar(Math.min(1,u*3))}}
  else if(b.y>112){const T0=11.95+(f-.33)*1.25+b.j*.22,v=(t-T0)/.6;
   if(v>=1){}
   else if(v>0){const k=tanks[(i*7+mi)%12].p,e=io(v);pp.set(lp(k.x,b.p.x,e),lp(4,b.p.y,e)+Math.sin(e*Math.PI)*34,lp(k.z,b.p.z,e));q2.setFromAxisAngle(b.ax,(1-e)*9);qq.premultiply(q2);sc.multiplyScalar(Math.min(1,v*4))}
   else{const u=Math.max(0,t-9.3-(1-f)*.12-b.r*.28);c=0;const y=b.p.y-.5*330*u*u;pp.x+=Math.sin(b.a)*u*46;pp.z+=Math.cos(b.a)*u*46;pp.y=Math.max(1.2,y);q2.setFromAxisAngle(b.ax,Math.min(u,1.1)*7*(b.r+.3));qq.premultiply(q2);sc.multiplyScalar(1-ss(10.35,10.75,t))}}
  A[i]=c;O4.compose(pp,qq,sc);m.setMatrixAt(i,O4)});m.instanceMatrix.needsUpdate=true;m.geometry.attributes.cm.needsUpdate=true});
 TB.forEach(([o,y,s])=>{if(y<30)return;const f=y/333;let v=1,d=0;if(t<9.3){const u=(pA*1.2-f)/.16;v=cl(u*3);d=(1-bk(u))*70}else{const u=(t-(11.95+(f-.33)*1.25))/.5;if(u>0){v=cl(u*3);d=(1-bk(u))*80}else{const w=Math.max(0,t-9.3);d=-.5*330*w*w;v=y+d<4?0:1}}o.visible=v>0;o.position.y=y+d;o.scale.copy(s).multiplyScalar(Math.max(.01,v))});
 // 전파: 낮을 땐 가까이서 끊기고, 높아지면 끝까지
 rings.forEach((m,i)=>{let u,Rm,y;if(t<7.3){u=(t-5.15-i*.34)/.95;Rm=215;y=142}else{u=(t-7.55-i*.2)/1.05;Rm=1500;y=322}m.visible=u>0&&u<1;if(m.visible){const e=t<7.3?1-Math.pow(1-u,2):u*u*.8+u*.2,r=6+Rm*e,w=1-ss(.7,1,u);m.position.y=y;m.scale.set(r,r,Math.max(.05,w)*Math.min(r,260))}});
 // 전차
 for(const k of tanks){const u=(t-k.t)/.42,v=cl((t-k.q)/.32);k.g.visible=u>0&&v<1;if(!k.g.visible)continue;const y=u<1?(1-u*u)*95:Math.abs(Math.sin(cl((u-1)/.9)*Math.PI))*3.2*(1-cl((u-1)/.9));k.g.position.copy(k.p);k.g.position.y=.5+y;const sq=u>1&&u<1.5?1-.22*Math.sin((u-1)*2*Math.PI):1;k.g.scale.set(1.12*(1+v*.3),1.12*sq*(1-v)+.001,1.12*(1+v*.3))}
 const u=io((t-13.15)/1.95);mix(u,pose(t));dark(io((t-14.2)/.9));
 return go2()};
const MR=new T.WebGLRenderTarget(W,H,{samples:0});post.uniforms.mk.value=MR.texture;
const go2=()=>{cam.updateMatrixWorld();post.uniforms.iv.value.copy(cam.projectionMatrix).multiply(cam.matrixWorldInverse).invert();post.uniforms.cp0.value.copy(cam.position);
 r.setRenderTarget(A);r.render(S,cam);const sv=[],fg=S.fog;S.fog=null;S.traverse(o=>{if(o.isMesh)sv.push([o,o.material])});r.shadowMap.autoUpdate=false;
 for(const[o]of sv)o.material=city.includes(o)?nmc:(o===lv||o===sky||rings.includes(o))?flat:nm;r.setRenderTarget(N);r.render(S,cam);
 for(const[o]of sv)o.material=city.includes(o)?m0c:tk.has(o)?m1:bs.has(o)&&!(o.position.y<30&&!o.isInstancedMesh)?mT:m0;r.setRenderTarget(MR);r.render(S,cam);
 for(const[o,m]of sv)o.material=m;S.fog=fg;r.shadowMap.autoUpdate=true;r.setRenderTarget(null);r.render(F2,FC);return 1};
window.ok=1;"""
i=s.rindex('window.ok=1;');s=s[:i]+ENG+s[i+12:]
open('j.html','w').write(s)
