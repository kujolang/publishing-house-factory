// Optional offline reader qualification. Install the test dependencies in .runtime/reader.
import { chromium } from '../.runtime/reader/node_modules/playwright/index.mjs';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const [file,destination]=process.argv.slice(2);
const input=fs.readFileSync(file).toString('base64');
const browser=await chromium.launch({channel:'chrome',headless:true});
try {
 for (const size of [100,160]) {
  const page=await browser.newPage({viewport:{width:840,height:740}});
  await page.route('https://reader.invalid/',route=>route.fulfill({contentType:'text/html',body:'<!doctype html><div id="reader"></div>'}));
  await page.goto('https://reader.invalid/');
  await page.context().setOffline(true);
  for(const lib of ['jszip/dist/jszip.min.js','epubjs/dist/epub.min.js'])await page.addScriptTag({path:'.runtime/reader/node_modules/'+lib});
  const toc=await page.evaluate(async ({input,size})=>{
    const book=ePub(Uint8Array.from(atob(input),c=>c.charCodeAt(0)).buffer);
    const view=book.renderTo('reader',{width:810,height:700,spread:'none',flow:'scrolled-doc'});
    view.themes.fontSize(size+'%');
    await book.ready;
    const toc=(await book.loaded.navigation).toc;
    window.visit=i=>view.display(toc[i].href);
    await window.visit(0);
    return toc.map(x=>x.label);
  },{input,size});
  assert(toc.length>=2);
  for(const [i,label] of toc.entries()){
    if(i)await page.evaluate(i=>window.visit(i),i);
    const chapter=page.frameLocator('iframe').first();
    await chapter.getByRole('heading',{name:label,exact:true}).waitFor({timeout:6000});
    await page.screenshot({path:destination+'-'+size+'-'+i+'.png'});
    const info=await chapter.locator('body').evaluate(body=>({font:getComputedStyle(body).fontSize,width:body.scrollWidth,viewport:body.clientWidth,images:[...body.querySelectorAll('img')].map(img=>[img.naturalWidth,img.getAttribute('alt')])}));
    console.log(JSON.stringify({size,label,...info}));
    assert(info.width<=info.viewport+1);
    assert(info.images.every(([w,alt])=>w>0&&alt!==null));
  }
  await page.close();
 }
}finally{await browser.close()}
