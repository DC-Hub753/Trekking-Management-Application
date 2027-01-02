const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const handlers={},data=new Map();let online=true,requests=[];
const storage={addAll:async reqs=>{for(const req of reqs){
 assert.equal(req.credentials,'omit');
 assert.ok(req.url.includes('/offline.html')||req.url.includes('/static/pwa/'));
 data.set(new URL(req.url).pathname,new Response(req.url.endsWith('.png')?'icon':'offline fallback'));
}},match:async path=>data.get(path)?.clone()};
const context={URL,Response,Request:class extends Request{constructor(path,options){super(new URL(path,'http://localhost'),options)}},
 caches:{open:async()=>storage,keys:async()=>['treknow-offline-v1'],delete:async()=>true},
 fetch:async(req,options)=>{requests.push([req,options]);if(!online)throw Error('offline');return new Response('private live response');},
 self:{location:{origin:'http://localhost'},addEventListener:(name,fn)=>handlers[name]=fn,
 skipWaiting:async()=>{},clients:{claim:async()=>{}}}};
vm.runInNewContext(fs.readFileSync('static/pwa/sw.js','utf8'),context);
(async()=>{
 let ready;handlers.install({waitUntil:p=>ready=p});await ready;
 assert.equal(data.size,5);
 for(const path of ['/login','/admin/dashboard','/user/history','/staff/bookings','/bookings/1','/user/wishlist']){
  let answer;handlers.fetch({request:{url:'http://localhost'+path,method:'GET',mode:'navigate'},respondWith:p=>answer=p});
  assert.equal(await (await answer).text(),'private live response');
  assert.equal(requests.at(-1)[1].cache,'no-store');
 }
 online=false;
 let answer;handlers.fetch({request:{url:'http://localhost/admin/dashboard',method:'GET',mode:'navigate'},respondWith:p=>answer=p});
 assert.equal((await answer).status,503);
 assert.equal(await (await answer).text(),'offline fallback');
 for(const [method,mode,path] of [['POST','navigate','/user/book/1'],['POST','navigate','/bookings/1/payment'],['GET','cors','/api/private'],['GET','cors','/static/site.js']]){
  let intercepted=false;handlers.fetch({request:{url:'http://localhost'+path,method,mode},respondWith:()=>intercepted=true});
  assert.equal(intercepted,false);
 }
 assert.deepEqual([...data.keys()].sort(),['/offline.html','/static/pwa/apple-touch-icon.png','/static/pwa/icon-192.png','/static/pwa/icon-512.png','/static/pwa/icon-maskable-512.png'].sort());
 console.log('Service worker allowlist and network-only private/write requests verified.');
})().catch(e=>{console.error(e);process.exit(1)});
