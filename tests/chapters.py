"""分集測試：第一集的進度和獎品不受影響，第二集依序解鎖並拿到超級獎品。加一個資料夾參數會存截圖。"""
import json,os,sys
from playwright.sync_api import sync_playwright
sys.path.insert(0,os.path.dirname(__file__))
shots=sys.argv[1] if len(sys.argv)>1 else None;K='snow-animal-puzzle-v1'
POS='''([k,n])=>{const s=document.querySelector('#stage'),m=s.getScreenCTM(),e=s.querySelector(`[data-k="${k}"]`);if(e.classList.contains('lock')||e.style.display=='none')return null;const t=new DOMMatrix(e.style.transform),f=(x,y)=>{const p=new DOMPoint(x,y).matrixTransform(m);return[p.x,p.y]};return[f(t.e,t.f),f(20+(k%n+.5)*400/n,12+((k/n|0)+.5)*400/n)]}'''
B1='penguin bear fox whale owl seal'.split();A1='walrus hare narwhal mammoth leopard'.split();B2='husky panda squirrel hedgehog cat otter'.split();A2='moose swan octopus stego turtle'.split()
with sync_playwright() as p:
    g=p.chromium.launch().new_page(viewport={'width':390,'height':780});errs=[];g.on('pageerror',lambda e:errs.append(str(e)));g.route('**/fonts.g*/**',lambda r:r.abort())
    snap=lambda n,**k:shots and g.screenshot(path=f'{shots}/{n}.png',**k);shut=lambda i:'shut' in (g.get_attribute('#card-'+i,'class') or '')
    def solve(n):
        for _ in range(4):
            for k in range(n*n):
                q=g.evaluate(POS,[k,n])
                if q:g.mouse.move(*q[0]);g.mouse.down();g.mouse.move(*q[1]);g.mouse.up()
        g.wait_for_selector('#win:not([hidden])');return g.inner_text('#win p')
    g.goto('file://'+os.path.abspath('index.html'))
    g.evaluate("([k,d])=>{localStorage.setItem(k+'-users',JSON.stringify({cur:'a',old:true,list:[{id:'a',name:'小安',av:'f:apple'}]}));localStorage.setItem(k+':a',JSON.stringify(d))}",[K,{**{i+'2':1 for i in B1},**{i+'5':1 for i in A1}}]);g.reload();g.wait_for_timeout(1500)
    snap('c1',full_page=True);g.click('#mode-adv');assert not shut('prize1') and not any(map(shut,A1)) and all(map(shut,A2)) and shut('prize2');snap('c2',full_page=True);print('第一集進度保留，第二集鎖著')
    g.click('#card-prize1');g.wait_for_timeout(300);snap('c3');g.click('#party .home');g.click('#mode-basic')
    for i in B2:
        g.click('#card-'+i);t=solve(2);print(i,t)
        if i!='otter':g.click('#win .home')
    g.click('#next');assert not shut('moose') and shut('swan')
    for j,i in enumerate(A2):
        n=6 if j%2 else 5;g.click(f'#size{n}');g.click('#card-'+i);g.wait_for_timeout(200);snap('s-'+i);print(i,solve(n));g.wait_for_timeout(2100);snap('w-'+i)
        if i!='turtle':g.click('#win .home');assert not shut(A2[j+1])
    g.click('#next');g.wait_for_timeout(400);snap('c4');g.click('#party .home');g.click('#toBook');assert g.inner_text('#count')=='22 / 92';snap('c5',full_page=True);print('第二集獎品 OK，22 / 92；錯誤',errs);assert not errs
