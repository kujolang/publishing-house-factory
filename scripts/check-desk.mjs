import assert from 'node:assert/strict';
import {chromium} from '../.runtime/reader/node_modules/playwright/index.mjs';
const [port,run,prefix]=process.argv.slice(2);
const browser=await chromium.launch({channel:'chrome',headless:true});
try{
for(const width of [1440,390]){
 const page=await browser.newPage({viewport:{width,height:width===390?844:1000}});
 const errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 page.setDefaultTimeout(10000);
 await page.goto('http://127.0.0.1:'+port);
 await page.locator('#run-picker').selectOption(run);
 await page.locator('.rail mark').first().waitFor();
 assert.match(await page.locator('.rail mark').first().textContent(),/24 people/);
 assert.match(await page.locator('.compare del').first().textContent(),/42 people/);
 await page.screenshot({path:prefix+'-'+width+'.png'});
 await page.getByLabel('Filter by channel').selectOption('post');
 const first=page.locator('.line').first();
 await first.focus();await first.press('Enter');
 assert(await page.locator('.rail:focus').count());
 await page.locator('.rail button').first().click();
 assert(await page.locator('.line:focus').count());
 for(const id of ['tab-outputs','tab-reviews','tab-floor']){
  await page.locator('#'+id).click();
  if(id==='tab-reviews'){
    await page.getByText('article · primary',{exact:true}).waitFor();
    await page.getByText('radio · adaptations',{exact:true}).waitFor();
  }
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),id+' overflow at '+width);
 }
 await page.route('**/api/desk/*',route=>route.fulfill({json:{hashStatus:'unverified'}}));
 await page.waitForFunction(()=>document.getElementById('status').textContent==='Verification failed');
 assert.equal(await page.locator('.line').count(),0);
 assert.deepEqual(errors,[]);
 console.log('PASS',width);
 await page.close();
}
}finally{await browser.close()}
