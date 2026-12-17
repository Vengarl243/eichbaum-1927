const {chromium}=require('../work/node_modules/playwright');
(async()=>{
const browser=await chromium.launch({executablePath:process.env.HOME+'/.cache/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-linux64/chrome-headless-shell',args:['--enable-unsafe-swiftshader']});
try {
 const p=await browser.newPage({viewport:{width:390,height:844},offline:true});p.on('pageerror',console.error);p.on('console',m=>console.log(m.text().slice(0,200)));
 await p.goto('file://'+require('path').resolve('../Edition/Eichbaum_1927_Edition.html'));await p.waitForSelector('#load',{state:'detached',timeout:120000});await p.waitForTimeout(500);
 for(const i of []){
 await p.keyboard.press(String(i));await p.waitForTimeout(350);await p.screenshot({path:'screen'+i+'.jpg',quality:85});console.log(i,await p.locator('#caption').textContent())}
 await p.screenshot({path:'mobile.jpg'});
}finally{await browser.close()}})()
