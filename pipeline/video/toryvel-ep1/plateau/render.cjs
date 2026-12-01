const { chromium } = require('playwright');const fs=require('fs');
(async()=>{fs.rmSync('frames',{recursive:true,force:true});fs.mkdirSync('frames');
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const p=await b.newPage({viewport:{width:540,height:960}});
 await p.goto('http://localhost:8765/fly.html');await p.waitForFunction(()=>window.renderAt,null,{timeout:60000});
 const n=240;for(let i=0;i<n;i++){await p.evaluate(t=>window.renderAt(t),i/30);await p.screenshot({path:`frames/f${String(i).padStart(4,'0')}.png`});if(i%30==0)console.log('frame',i);}
 await b.close();console.log('done');})();
