const { chromium } = require(process.env.HOME + '/tools/node_modules/playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'});const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
await p.setContent('<html></html>');await p.addScriptTag({path:'/tmp/hum/hum2.js'});const o=await p.evaluate(()=>window.OUT);for(const k in o)fs.writeFileSync('/tmp/hum/'+k+'.png',Buffer.from(o[k].split(',')[1],'base64'));await b.close();})();
