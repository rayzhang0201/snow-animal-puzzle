"""離線版測試：下載一次 → 關掉伺服器並斷網 → 重開，三種模式都要能玩、貼紙要保留；再測下載失敗重試與新版更新。
先 git add 再執行（只拿 git 追蹤的檔案來測，才抓得到漏傳）。加一個資料夾參數會存截圖。"""
import http.server,threading,shutil,tempfile,os,sys,subprocess
from playwright.sync_api import sync_playwright
d=tempfile.mkdtemp();site=d+'/ios-offline';shots=sys.argv[1] if len(sys.argv)>1 else None
for f in subprocess.check_output(['git','ls-files','ios-offline'],text=True).split():
    if '/src/' not in f:os.makedirs(os.path.dirname(f'{d}/{f}'),exist_ok=True);shutil.copy(f,f'{d}/{f}')
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory=d,**k)
    def log_message(s,*a):pass
def serve(port=0):
    s=http.server.ThreadingHTTPServer(('127.0.0.1',port),Q);threading.Thread(target=s.serve_forever,daemon=True).start();return s
POS='''([k,n])=>{const s=document.querySelector('#stage'),m=s.getScreenCTM(),e=s.querySelector(`[data-k="${k}"]`);if(e.classList.contains('lock')||e.style.display=='none')return null;const t=new DOMMatrix(e.style.transform),f=(x,y)=>{const p=new DOMPoint(x,y).matrixTransform(m);return[p.x,p.y]};return[f(t.e,t.f),f(20+(k%n+.5)*400/n,12+((k/n|0)+.5)*400/n)]}'''
def solve(g,n):
    for _ in range(4):
        for k in range(n*n):
            q=g.evaluate(POS,[k,n])
            if q:g.mouse.move(*q[0]);g.mouse.down();g.mouse.move(*q[1]);g.mouse.up()
    g.wait_for_selector('#win:not([hidden])');return g.inner_text('#win p')
bar=lambda g,t:g.wait_for_function("t=>document.getElementById('net').textContent.includes(t)",arg=t,timeout=30000)
snap=lambda g,n:shots and g.screenshot(path=f'{shots}/{n}.png')
s=serve();port=s.server_port;url=f'http://127.0.0.1:{port}/ios-offline/'
with sync_playwright() as p:
    ctx=p.chromium.launch_persistent_context(tempfile.mkdtemp(),viewport={'width':390,'height':760});errs=[];ext=[]
    ctx.on('request',lambda r:None if r.url.startswith((url,'data:')) else ext.append(r.url))
    def page():
        g=ctx.new_page();g.on('pageerror',lambda e:errs.append(str(e)));g.goto(url);return g
    g=page();bar(g,'下載好了');g.wait_for_timeout(300);snap(g,'off1');print('下載完成')
    b=p.chromium.launch();x=b.new_page();os.rename(site+'/huninn.woff2',site+'/x');x.goto(url);bar(x,'下載失敗');os.rename(site+'/x',site+'/huninn.woff2');x.click('#net button');bar(x,'下載好了');print('缺檔 → 重試成功');b.close()
    g.close();s.shutdown();s.server_close();ctx.set_offline(True)
    g=page();assert g.evaluate("document.fonts.load('20px Huninn','冰').then(f=>f.length)")==1,'字型沒載入'
    g.fill('#uname','小安');g.click('#foods [data-f=onigiri]');g.click('#ok')
    for i in 'penguin bear fox whale owl seal'.split():
        g.click('#card-'+i);solve(g,2)
        if i!='seal':g.click('#win .home')
    g.click('#next');g.click('#card-walrus');g.wait_for_timeout(300);snap(g,'off2');print('進階：',solve(g,5));g.click('#win .home')
    g.click('#mode-time');g.click('#card-fox');g.wait_for_timeout(3000);print('限時：',solve(g,2));g.close()
    g=page();g.click('#toBook');assert g.inner_text('#count')=='8 / 46',g.inner_text('#count');print('斷網重開，貼紙保留 8 張')
    g.click('#book .home');g.click('#toWho');g.click('#addUser');g.fill('#uname','小美');g.click('#ok');g.click('#toBook');assert g.inner_text('#count')=='0 / 46';print('新角色從 0 張開始');g.close()
    g=page();g.click('#people button:nth-child(1)');g.click('#toBook');assert g.inner_text('#count')=='8 / 46';print('換回第一個角色，貼紙還在');g.close()
    old=open('ios-offline/sw.js').read().split('snow-puzzle-')[1][:8]
    for f in('index.html','sw.js'):
        t=open(f'{site}/{f}').read();assert old in t;open(f'{site}/{f}','w').write(t.replace(old,'newver01'))
    ctx.set_offline(False);s=serve(port);g=page();bar(g,'有新版本');g.click('#net button');bar(g,'下載好了');g.click('#people button:nth-child(1)')
    assert g.evaluate("caches.keys().then(k=>k.join())")=='snow-puzzle-newver01';g.click('#toBook');assert g.inner_text('#count')=='8 / 46';print('更新正常，貼紙還在')
    # 模擬從主畫面打開（沒有下載列）
    g.evaluate("document.getElementById('net').hidden=true;document.querySelector('#book .home').click()");snap(g,'off3')
    print('錯誤',errs,'連到外面',ext);assert not errs and not ext
