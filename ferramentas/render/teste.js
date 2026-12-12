const {chromium}=require('playwright'); const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--allow-file-access-from-files']});
const p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('console',m=>console.log('page:',m.text())); p.on('pageerror',e=>console.log('err',e.message));
await p.goto('file://'+__dirname+'/teste.html'); await p.waitForFunction('window.ready');
const t=Date.now(); for(let i=0;i<10;i++){const d=await p.evaluate(i=>window.frame(i),i); if(i==9) fs.writeFileSync('/tmp/claude-0/s/194477316692/scratchpad/t.jpg',Buffer.from(d.split(',')[1],'base64'));}
console.log('ms/frame',(Date.now()-t)/10, await p.evaluate(()=>{const g=document.createElement('canvas').getContext('webgl2');return g.getParameter(g.RENDERER)}));
await b.close();})();
