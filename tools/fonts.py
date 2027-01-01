"""Small cuts of Earendil's Niphra fonts (SIL Open Font License, no reserved name) for the first look: what English needs, in the weights the page uses. The whole files stay for everything else (unicode-range in style.css). Run from the base folder: uv run --with fonttools --with brotli python tools/fonts.py"""
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset
ascii_=list(range(0x20,0x7f)); marks=[0xa0,0xb7,0xd7,0x2013,0x2014,0x2018,0x2019,0x201c,0x201d,0x2026]
for src,out,wght,chars in (('NiphraSerif','serif',400,ascii_+marks),('NiphraSerif-Italic','italic',400,[ord(c) for c in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ’ ']),('NiphraSans-latin','sans',(400,600),ascii_+marks+[0x2192,0x2197]),('NiphraMono-latin','mono',400,ascii_+marks)):
    f=TTFont(f'site/{src}.woff2'); o=subset.Options(); o.layout_features=['kern','liga','calt','ccmp','locl','mark','lnum','tnum','zero']; o.flavor='woff2'; o.name_IDs=['*']; o.notdef_outline=True
    s=subset.Subsetter(o); s.populate(unicodes=chars); s.subset(f); instancer.instantiateVariableFont(f,{'wght':wght},inplace=True); f.flavor='woff2'; f.save(f'site/niphra-{out}.woff2')
    import os; print(out,os.path.getsize(f'site/{src}.woff2'),'->',os.path.getsize(f'site/niphra-{out}.woff2'))
