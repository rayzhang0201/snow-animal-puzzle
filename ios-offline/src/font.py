"""重做字型檔（只有新增了很多新字時才需要）。
先下載：npm pack @fontsource/huninn && tar xzf fontsource-huninn-*.tgz，再執行 python3 font.py package/files
需要 pip install fonttools brotli"""
import glob,os,sys,tempfile
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.merge import Merger
from build import used_chars,HERE
want={ord(c) for c in used_chars()};tmp=tempfile.mkdtemp();parts=[];seen=set()
for f in sorted(glob.glob(sys.argv[1]+'/huninn-*-400-normal*.woff2')):
    t=TTFont(f);u=(set(t.getBestCmap())&want)-seen
    if not u:continue
    seen|=u;o=subset.Options();o.layout_features=[];o.notdef_outline=True;s=subset.Subsetter(o);s.populate(unicodes=u);s.subset(t)
    for k in('GSUB','GPOS','GDEF','vhea','vmtx','VORG','DSIG'):
        if k in t:del t[k]
    t.flavor=None;p=f'{tmp}/{len(parts)}.ttf';t.save(p);parts.append(p)
m=Merger().merge(parts);m.flavor='woff2';out=os.path.join(HERE,'huninn.woff2');m.save(out)
print(len(seen),'字',os.path.getsize(out)//1024,'KB，字型沒有的字：',''.join(chr(c) for c in sorted(want-seen)))
