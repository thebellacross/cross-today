import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import {mkdirSync,readFileSync,writeFileSync} from 'node:fs';
const home=process.env.TEST_SITE||'http://127.0.0.1:8769/';
const out=process.env.TEST_OUTPUT||'.state/listener-privacy-2026-12-01/listener-preview';mkdirSync(out,{recursive:true});
let proxy;const raw=process.env.HTTPS_PROXY||process.env.https_proxy;
if(raw){const u=new URL(raw);proxy={server:u.origin,bypass:'127.0.0.1,localhost'};if(u.username)proxy.username=decodeURIComponent(u.username);if(u.password)proxy.password=decodeURIComponent(u.password);}
const browser=await chromium.launch({channel:'chrome',headless:true,proxy});
try{
 const page=await browser.newPage({viewport:{width:1512,height:982}}),errors=[];page.on('pageerror',e=>errors.push(e.message));
 async function first(){
  await page.locator('#play:not([disabled])').waitFor({timeout:60000});
  await page.waitForFunction(()=>document.querySelector('#tracks li:first-child')?.classList.contains('current')&&document.querySelector('#audio').readyState>0);
  assert.ok((await page.locator('#track-count').innerText()).startsWith('1 /'));
  assert.equal(await page.locator('#audio').evaluate(a=>a.currentTime),0);assert.equal(await page.locator('#audio').evaluate(a=>a.paused),true);
  assert.equal(new URL(page.url()).searchParams.has('track'),false);
 }
 for(const suffix of ['#014','#015','#6','?track=6#015']){await page.goto(home+suffix,{waitUntil:'domcontentloaded'});await first();}
 await page.locator('#previous').click();await page.waitForFunction(()=>document.querySelector('#tracks li:last-child').classList.contains('current'));
 await page.reload({waitUntil:'domcontentloaded'});await first();
 await page.locator('#previous').click();await page.locator('#share').click();
 const shared=await page.locator('#share-url').inputValue();assert.equal(new URL(shared).searchParams.has('track'),false);
 await page.goto(shared,{waitUntil:'domcontentloaded'});await first();
 await page.locator('#score-section details').first().waitFor({timeout:45000});
 await page.locator('#score-section details summary').first().click();
 const details=page.locator('#score-section details').first(),text=await details.innerText();
 assert.ok(/\d+:\d+–\d+:\d+ · .+\[.+s\]/.test(text));
 assert.ok(!/foreground|countervoice|interweave|introduce|rejoin|recurring theme|Development:/i.test(text));
 const download=await Promise.all([page.waitForEvent('download'),details.getByRole('button',{name:'Download score',exact:true}).click()]);
 const path=await download[0].path(),data=JSON.parse(readFileSync(path));
 assert.deepEqual(Object.keys(data.track).sort(),['duration','events','n','title']);
 for(const event of data.track.events)assert.ok(Object.keys(event).every(k=>['start','duration','tail_seconds','active_until','name','segment_start','segment_end','technique'].includes(k)));
 await page.screenshot({path:out+'/score.png'});
 await page.goto(home+'#014',{waitUntil:'domcontentloaded'});await first();await page.locator('#grooves[data-ready=true]').waitFor({timeout:60000});await page.screenshot({path:out+'/home.png'});
 assert.deepEqual(errors,[]);const result={site:home,first_track_on_open:true,first_track_on_refresh:true,previous_day_hash:true,old_track_parameter_ignored:true,playlist_at_first_track:true,shared_album_starts_first:true,public_score_download_allowlist:true,errors};writeFileSync(out+'/results.json',JSON.stringify(result,null,2));console.log(JSON.stringify(result));
}finally{await browser.close();}
