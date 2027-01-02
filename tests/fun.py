"""貼紙場景、動物動作、學習卡測試。加一個資料夾參數會存截圖。"""
import json,os,sys
from playwright.sync_api import sync_playwright
shots=sys.argv[1] if len(sys.argv)>1 else None;K='snow-animal-puzzle-v1'
POS='''([k,n])=>{const s=document.querySelector('#stage'),m=s.getScreenCTM(),e=s.querySelector(`[data-k="${k}"]`);if(e.classList.contains('lock')||e.style.display=='none')return null;const t=new DOMMatrix(e.style.transform),f=(x,y)=>{const p=new DOMPoint(x,y).matrixTransform(m);return[p.x,p.y]};return[f(t.e,t.f),f(20+(k%n+.5)*400/n,12+((k/n|0)+.5)*400/n)]}'''
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':760},has_touch=True);errs=[];g=c.new_page();g.on('pageerror',lambda e:errs.append(str(e)));c.route('**/fonts.g*/**',lambda r:r.abort())
    snap=lambda n:shots and g.screenshot(path=f'{shots}/{n}.png')
    g.add_init_script("window.SAID=[];speechSynthesis.speak=u=>SAID.push(u.lang+':'+u.text)")
    g.goto('file://'+os.path.abspath('index.html'))
    A='penguin bear fox whale owl seal walrus hare narwhal mammoth leopard husky panda squirrel hedgehog cat otter moose swan octopus stego turtle'.split();ADV='walrus hare narwhal mammoth leopard moose swan octopus stego turtle'.split()
    full={i+('5' if i in ADV else '2'):1 for i in A if i!='penguin'};full['bear3']=1
    g.evaluate("([k,d])=>{localStorage.setItem(k+'-users',JSON.stringify({cur:'a',old:true,list:[{id:'a',name:'小安',av:'f:apple'},{id:'b',name:'小美',av:'f:peach'}]}));localStorage.setItem(k+':a',JSON.stringify(d))}",[K,full]);g.reload();g.click('#people button:nth-child(1)')
    # 完成畫面
    g.click('#card-penguin')
    for k in range(4):
        q=g.evaluate(POS,[k,2]);g.mouse.move(*q[0]);g.mouse.down();g.mouse.move(*q[1]);g.mouse.up()
    g.wait_for_selector('#win:not([hidden])');g.wait_for_timeout(1750);assert 'go-spin' in g.get_attribute('#win .act','class');snap('f1')
    g.click('#en');assert g.evaluate('SAID.at(-1)')=='en-US:Penguin';g.click('#fact');assert '很會游泳' in g.inner_text('#win p');g.click('#win .pic');snap('f2');print('完成畫面：會動、中英文、小知識 OK')
    bx=g.locator('#next').bounding_box();assert bx['y']+bx['height']<=760
    g.click('#win .home');g.click('#home .toScene');assert g.locator('#tray button').count()==29
    items=lambda:g.evaluate("k=>{const s=JSON.parse(localStorage.getItem(k+':a:scene'));return s?s.items[s.bg]||[]:[]}",K)
    def drag(a,to):
        g.mouse.move(*a);g.mouse.down();g.mouse.move(a[0]+(to[0]-a[0])/2,a[1]+(to[1]-a[1])/2);g.mouse.move(*to);g.mouse.up()
    mid=lambda q:(lambda r:(r['x']+r['width']/2,r['y']+r['height']/2))(g.locator(q).bounding_box())
    drag(mid('#tray button[data-k=penguin]'),(110,400));assert items()[0]['k']=='penguin'
    drag(mid('#tray button[data-k=bear]'),(280,380));drag(mid('#tray button[data-k=bear]'),(200,250));drag(mid('#tray button[data-k=bear]'),(200,300));assert len(items())==3;print('拖曳 OK，貼紙張數有上限')
    g.click('#tools [data-a=big]');g.click('#tools [data-a=flip]');assert items()[2]['s']==1.2 and items()[2]['f']==-1
    e=mid('.it[data-i="0"]');drag(e,(e[0]+30,e[1]-60));assert items()[-1]['k']=='penguin';drag(mid('.it[data-i="0"]'),(200,730));assert len(items())==2;print('放大、翻轉、移動、收回 OK')
    g.touchscreen.tap(*mid('#tray button[data-k=fox]'));g.wait_for_timeout(300);assert len(items())==3 and 'en-US:Arctic fox' in g.evaluate('SAID');snap('f3')
    for n,s in enumerate(['sea','wood','space']):
        g.click(f'#places [data-s={s}]');assert items()==[]
        for j,k in enumerate({'sea':['whale','turtle','octopus'],'wood':['owl','hedgehog','moose'],'space':['cat','panda','stego']}[s]):
            g.evaluate("k=>document.querySelector(`#tray [data-k=${k}]`).scrollIntoView({inline:'center'})",k);g.wait_for_timeout(60);drag(mid(f'#tray button[data-k={k}]'),(90+j*105,330-j%2*90))
        g.mouse.click(20,200);snap('f4'+s)
    g.reload();g.click('#people button:nth-child(1)');g.click('#home .toScene');assert len(items())==3 and g.locator('.it').count()==3;g.click('#scene .home')
    g.click('#toWho');g.click('#people button:nth-child(2)');g.click('#home .toScene');assert g.locator('.it').count()==0 and g.locator('#tray button').count()==7;print('重開保留，角色之間分開 OK');g.click('#scene .home')
    g.click('#toWho');g.click('#people button:nth-child(1)');g.click('#toBook');g.click('#album button[data-id=walrus]');assert '海象的長牙' in g.evaluate('SAID.at(-1)');print('貼紙簿點選會唸 OK')
    g.click('#wipe');snap('k1');g.click('#askNo');assert g.inner_text('#count')=='23 / 92'
    st=lambda:g.evaluate("k=>[localStorage.getItem(k+':a'),localStorage.getItem(k+':a:scene')]",K);o=st()
    g.click('#wipe');g.click('#askYes');assert g.inner_text('#count')=='0 / 92' and g.is_disabled('#wipe');snap('k2');g.click('#undo button');assert st()==o and g.inner_text('#count')=='23 / 92'
    g.click('#wipe');g.click('#askYes');g.click('#book .home');g.click('#mode-adv');assert 'shut' in g.get_attribute('#card-walrus','class');g.click('#mode-basic');g.reload();g.click('#people button:nth-child(1)');g.click('#toBook');assert g.inner_text('#count')=='0 / 92' and g.is_hidden('#undo')
    g.evaluate("([k,o])=>{localStorage.setItem(k+':a',o[0]);localStorage.setItem(k+':a:scene',o[1])}",[K,o]);g.reload();g.click('#people button:nth-child(1)')
    g.click('#home .toScene');n=g.locator('.it').count();assert n==3;g.click('#sweep');g.click('#askNo');assert g.locator('.it').count()==3;g.click('#sweep');g.click('#askYes');assert g.locator('.it').count()==0 and g.is_disabled('#sweep');snap('k3')
    g.click('#places [data-s=sea]');assert g.locator('.it').count()==3;g.click('#scene .home');g.click('#toBook');print('貼紙簿清除、復原，場景清空 OK')
    snap('f5');g.set_viewport_size({'width':360,'height':640});g.click('#book .home');assert g.evaluate('document.documentElement.scrollWidth')<=360;g.click('#home .toScene');assert g.evaluate('document.documentElement.scrollWidth')<=360;snap('f6')
    g.set_viewport_size({'width':1024,'height':700});g.wait_for_timeout(200);snap('f7')
    # 每隻動物的動作與特效都跑一次
    for i in A:g.evaluate("i=>{document.querySelector(`#tray [data-k=${i}]`).dispatchEvent(new MouseEvent('click',{bubbles:true,detail:0}))}",i)
    g.wait_for_timeout(300);print('錯誤',errs);assert not errs
