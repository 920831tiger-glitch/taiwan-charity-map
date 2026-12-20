const {chromium}=require('/opt/node-tools/node_modules/playwright-core');
(async()=>{const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'});
const p=await b.newPage({viewport:{width:1300,height:800}});
await p.goto('http://127.0.0.1:8765/index.html');await p.waitForTimeout(2500);
await p.locator('#poster').screenshot({path:'/tmp/work/thumb_new.png'});await b.close();})();
