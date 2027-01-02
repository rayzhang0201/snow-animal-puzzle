/* 由 src/build.py 產生，請改 src/sw.js */
const CACHE='snow-puzzle-8ee3964c',FILES=["index.html", "huninn.woff2", "manifest.webmanifest", "icon-180.png", "icon-512.png"];
/* 圖示少了沒關係；其他檔案要齊全才換新版，否則繼續用舊版 */
const fill=async()=>{const c=await caches.open(CACHE);await Promise.all(FILES.map(async f=>{if(await c.match(f))return;const r=c.add(new Request(f,{cache:'reload'}));return f.endsWith('.png')?r.catch(()=>{}):r}))};
self.addEventListener('install',e=>e.waitUntil(fill().then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('snow-puzzle-')&&x!==CACHE).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
/* 先用手機裡的檔案，沒有才上網 */
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;
 e.respondWith(caches.open(CACHE).then(c=>c.match(e.request.mode==='navigate'?'index.html':e.request,{ignoreSearch:true})).then(r=>r||fetch(e.request)))});
