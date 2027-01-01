"""角色測試：舊貼紙轉給第一個角色、各自的貼紙、照片大頭貼、修改與刪除。加一個資料夾參數會存截圖。"""
import json,os,sys,tempfile
from playwright.sync_api import sync_playwright
shots=sys.argv[1] if len(sys.argv)>1 else None;K='snow-animal-puzzle-v1'
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':780});c.route('**/fonts.g*/**',lambda r:r.abort());errs=[]
    url='file://'+os.path.abspath('index.html');snap=lambda n,**k:shots and g.screenshot(path=f'{shots}/{n}.png',**k)
    g=c.new_page();g.on('pageerror',lambda e:errs.append(str(e)));g.goto(url)
    g.evaluate("k=>localStorage.setItem(k,JSON.stringify({penguin2:1,bear3:1,'t-fox2':1}))",K);g.reload();g.wait_for_timeout(300)
    assert '3 張' in g.inner_text('#keep');snap('u1',full_page=True)
    g.fill('#uname','<b>安</b>');g.click('#foods [data-f=strawberry]');g.click('#ok');cnt=lambda:(g.click('#toBook'),g.inner_text('#count'),g.click('#book .home'))[1]
    assert cnt()=='3 / 92';print('舊貼紙轉移 OK')
    g.click('#toWho');g.click('#addUser');assert g.is_hidden('#keep')
    f=tempfile.mktemp('.png');q=b.new_page(viewport={'width':900,'height':500});q.set_content('<body style="margin:0;background:linear-gradient(90deg,#e55,#5b5,#55e)">');q.screenshot(path=f);q.close()
    g.set_input_files('#photo',f);g.wait_for_selector('#pv canvas');g.fill('#zoom','2');bx=g.locator('#pv').bounding_box();g.mouse.move(bx['x']+70,bx['y']+70);g.mouse.down();g.mouse.move(bx['x']+120,bx['y']+90);g.mouse.up()
    g.fill('#uname','妹妹');snap('u2');g.click('#ok');assert cnt()=='0 / 92';print('照片角色 OK，從 0 張開始')
    snap('u3');u=g.evaluate("k=>JSON.parse(localStorage.getItem(k+'-users'))",K);print('照片大小',len(u['list'][1]['av'])//1024,'KB');assert u['list'][1]['av'].startswith('data:image/jpeg')
    g.reload();g.wait_for_selector('#people');assert g.inner_text('#people button:nth-child(1) b')=='<b>安</b>';snap('u4')
    g.click('#pen');g.click('#people button:nth-child(1)');g.fill('#uname','小安');g.click('#ok');assert g.inner_text('#people button:nth-child(1) b')=='小安' and g.inner_text('#people button:nth-child(1) small')=='3'
    g.click('#people button:nth-child(1)');assert cnt()=='3 / 92';print('改名後貼紙還在')
    g.click('#toWho');g.click('#pen');g.click('#people button:nth-child(2)');g.click('#kill');snap('u5',full_page=True);g.click('#no');g.click('#kill');g.click('#yes');assert g.locator('#people button').count()==2
    g.click('#pen');g.click('#people button:nth-child(1)');g.click('#kill');g.click('#yes');assert g.is_visible('#edit') and g.is_hidden('#toList') and g.is_hidden('#keep');g.click('#ok');assert cnt()=='0 / 92';print('刪除 OK，舊貼紙不會復活')
    g.set_viewport_size({'width':360,'height':700});assert g.evaluate('document.documentElement.scrollWidth')<=360;print('錯誤',errs);assert not errs
