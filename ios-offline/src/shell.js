/* 離線外殼：下載遊戲到手機、顯示進度、告訴大人現在能不能離線。遊戲本身不知道有這一段。 */
{
const V='__VERSION__',FILES=__SIZES__,NAME='snow-puzzle-'+V,WAIT=20000;/* FILES：檔名 → 大小 */
const bar=document.getElementById('net'),app=navigator.standalone===true||matchMedia('(display-mode: standalone)').matches,sw=navigator.serviceWorker;
const el=(t,p)=>Object.assign(document.createElement(t),p);
const show=(t,b,f)=>{bar.hidden=false;bar.replaceChildren(el('span',{textContent:t}));if(b)bar.append(el('button',{textContent:b,onclick:f}))};
const progress=(t,n)=>{let u=bar.querySelector('u');if(!u){bar.hidden=false;bar.replaceChildren(el('span'),el('i'));bar.lastChild.append(u=el('u'))}bar.firstChild.textContent=t;u.style.width=n+'%'};
const get=k=>{try{return localStorage.getItem(k)}catch(e){}},set=(k,v)=>{try{localStorage.setItem(k,v)}catch(e){}};
const need=Object.keys(FILES).filter(f=>!f.endsWith('.png')),abs=f=>new URL(f,location).href,sleep=t=>new Promise(r=>setTimeout(r,t));
/* 真的去看檔案在不在手機裡 */
const saved=async()=>{if(!await caches.has(NAME))return false;const c=await caches.open(NAME);return(await Promise.all(need.map(f=>c.match(abs(f))))).every(Boolean)};
const ready=()=>{if(!app)return show('下載好了。請按 Safari 的分享鈕，選「加入主畫面」，再從主畫面打開一次');
 if(get('snow-puzzle-seen')!==V)show('可以離線玩了！版本 '+V,'知道了',()=>{set('snow-puzzle-seen',V);bar.hidden=true});else bar.hidden=true};
/* 下載一個檔案；超過 20 秒沒有任何資料就放棄 */
const grab=async(f,tick)=>{const a=new AbortController();let t;const alive=()=>{clearTimeout(t);t=setTimeout(()=>a.abort(),WAIT)};alive();
 try{const r=await fetch(abs(f),{cache:'reload',signal:a.signal});if(!r.ok)throw Error(f+' '+r.status);
  const parts=[];if(r.body?.getReader){const d=r.body.getReader();for(;;){const{done,value}=await d.read();if(done)break;alive();parts.push(value);tick(value.length)}}else{parts.push(await r.arrayBuffer());tick(FILES[f])}
  return new Blob(parts,{type:r.headers.get('content-type')||''})}finally{clearTimeout(t)}};
const download=async()=>{const all=Object.values(FILES).reduce((a,b)=>a+b,0),c=await caches.open(NAME);let got=0;
 const tick=n=>{got+=n;const p=Math.min(99,Math.floor(got/all*100));progress(`正在下載離線檔 ${p}%，請先不要關網路`,p)};tick(0);
 for(const f of Object.keys(FILES)){if(await c.match(abs(f))){tick(FILES[f]);continue}
  let b;try{b=await grab(f,tick)}catch(e){if(need.includes(f))throw e;continue}/* 圖示少了不影響離線 */
  if(f==='index.html'&&!(await b.text()).includes(V))throw Error('網站正在換新版');
  await c.put(abs(f),new Response(b,{headers:{'content-type':b.type}}))}};
const install=async()=>{
 try{if(!await saved())await download();progress('下載完成，正在安裝',100);
  const r=await sw.register('sw.js',{updateViaCache:'none'});
  for(let i=0;!r.active;i++){if(i>WAIT/250)throw Error('安裝沒有完成');await sleep(250)}
  ready();return r}
 catch(e){show(`下載失敗，請確認網路。（${e.name==='AbortError'?'網路太久沒有回應':e.message}）`,'重試',()=>e.message==='網站正在換新版'?location.reload():install())}};
if(!sw||!self.caches)show('這個網址不能離線使用，請用 https 網址，以 Safari 打開');
else(async()=>{
 const had=!!sw.controller;let r;
 if(had&&await saved()){ready();try{r=await sw.register('sw.js',{updateViaCache:'none'})}catch(e){}}else r=await install();
 if(had)sw.addEventListener('controllerchange',()=>show('有新版本了','更新',()=>location.reload()));
 if(r&&had){const watch=()=>{const w=r.installing;if(!w)return;show('發現新版本，正在下載。可以先繼續玩');w.addEventListener('statechange',()=>{if(w.state==='redundant')show('新版下載失敗，先用原本的版本。下次連網會再試','知道了',()=>{bar.hidden=true})})};r.addEventListener('updatefound',watch);watch()}
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)r?.update().catch(()=>{})});
 navigator.storage?.persist?.().catch(()=>{});
})();
}
