const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']}); const p=await b.newPage({viewport:{width:3072,height:1024}});
p.on('pageerror',e=>console.log('err',e.message)); await p.goto('file://'+__dirname+'/'+process.argv[2]); await p.waitForFunction('window.ok');
await p.screenshot({path:process.argv[3]}); await b.close();})();
