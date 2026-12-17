const {chromium,devices}=require('../work/node_modules/playwright');
(async()=>{
const browser=await chromium.launch({executablePath:process.env.HOME+'/.cache/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-linux64/chrome-headless-shell',args:['--enable-unsafe-swiftshader']});
try{
 const c=await browser.newContext({...devices['Pixel 7']});const p=await c.newPage();
 p.on('pageerror',e=>console.log('PAGEERROR',e.message));p.on('console',m=>console.log('console',m.text().slice(0,200)));
 const t=Date.now();await p.goto('https://vengarl243.github.io/eichbaum-1927/');
 await p.waitForTimeout(400);await p.screenshot({path:'gh-loading.jpg',quality:80});
 await p.waitForSelector('#load',{state:'detached',timeout:180000});console.log('loaded in',Date.now()-t,'ms');
 await p.waitForTimeout(800);await p.screenshot({path:'gh0.jpg',quality:80});
 for(const i of [2,4,8,9]){await p.locator('nav button').nth(i-1).tap({timeout:8000});await p.waitForTimeout(800);await p.screenshot({path:'gh'+i+'.jpg',quality:80})}
}finally{await browser.close()}})()
