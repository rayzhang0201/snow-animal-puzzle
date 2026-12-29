"""把拼圖打包成 iPhone 離線版。改完遊戲後執行：python3 ios-offline/src/build.py"""
import os,re,hashlib,json
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));ROOT=os.path.dirname(HERE);SRC=os.path.join(HERE,'src')
rd=lambda *p:open(os.path.join(*p),encoding='utf-8').read()
def used_chars():
    return {c for c in rd(ROOT,'index.html')+rd(SRC,'shell.js') if c.isprintable() and not c.isspace() or c==' '}
def one(h,a,b):
    assert h.count(a)==1,('主程式改過，找不到',a);return h.replace(a,b)
def main():
    h=rd(ROOT,'index.html')
    h=re.sub(r'<link[^>]+fonts\.googleapis[^>]+>\n','',h);h=re.sub(r'<meta name="claude:search"[^>]*>\n','',h)
    h=one(h,'width=device-width,initial-scale=1','width=device-width,initial-scale=1,viewport-fit=cover')
    h=one(h,'</head>',rd(SRC,'head.html')+'</head>');h=one(h,'<main id="home">','<div id="net" hidden></div>\n<main id="home">')
    h=one(h,'</body>','<script>\n'+rd(SRC,'shell.js')+'</script>\n</body>')
    assert not re.search(r'(src|href)="https?:',h),'還有連到外面的檔案'
    files=['index.html','huninn.woff2','manifest.webmanifest','icon-180.png','icon-512.png']
    d=hashlib.sha256(h.encode()+rd(SRC,'sw.js').encode())
    for f in files[1:]:d.update(open(os.path.join(HERE,f),'rb').read())
    v=d.hexdigest()[:8];w=lambda n,t:open(os.path.join(HERE,n),'w',encoding='utf-8').write(t)
    h=h.replace('__VERSION__',v);size={f:os.path.getsize(os.path.join(HERE,f)) for f in files[1:]}
    n=len(h.replace('__SIZES__','').encode())+len(json.dumps({'index.html':100000,**size}))
    w('index.html',h.replace('__SIZES__',json.dumps({'index.html':n,**size})));w('sw.js',rd(SRC,'sw.js').replace('__VERSION__',v).replace('__FILES__',json.dumps(files)))
    print('版本',v,'大小',sum(os.path.getsize(os.path.join(HERE,f)) for f in files)//1024,'KB')
    try:
        from fontTools.ttLib import TTFont
        miss=used_chars()-{chr(c) for c in TTFont(os.path.join(HERE,'huninn.woff2')).getBestCmap()}
        if miss:print('這些字會改用手機內建字型：',''.join(sorted(miss)))
    except ImportError:pass
if __name__=='__main__':main()
