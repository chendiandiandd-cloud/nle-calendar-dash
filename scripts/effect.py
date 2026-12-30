from functools import lru_cache
import io
import json
from PIL import Image, ImageOps, ImageFont,ImageDraw

@lru_cache(maxsize=1)
def timing(assets):
    return json.loads((assets/'plan.json').read_text(encoding='utf8'))

@lru_cache(maxsize=12)
def layer(assets,offset,count):
    with (assets/'layers.dat').open('rb') as f:
        f.seek(offset)
        return Image.open(io.BytesIO(f.read(count))).convert('RGBA')

def stamp(canvas,assets,ref):
    if ref:
        o,n,x,y=ref
        pix=layer(assets,o,n)
        canvas.paste(pix,(x,y),pix)

def title(canvas,assets,t,x,y,size,limit,color,angle=0):
    if not t.strip():return
    font=ImageFont.truetype(str(assets/'font.ttf'),size*3)
    l,b,r,h=font.getbbox(t)
    alpha=Image.new('L',(max(1,r-l),max(1,h-b)))
    ImageDraw.Draw(alpha).text((-l,-b),t,255,font=font)
    sc=min(1/3,limit/alpha.width)
    alpha=alpha.resize((max(1,round(alpha.width*sc)),max(1,round(alpha.height*sc))),Image.Resampling.LANCZOS)
    if angle:alpha=alpha.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
    l=round(x-alpha.width/2);b=round(y-alpha.height/2)
    canvas.paste(color,(l,b,l+alpha.width,b+alpha.height),alpha)

_cache={}
def render(f,images,cfg,assets):
    r=timing(assets)[f]
    src=images[r['slot']]
    if id(src) not in _cache:_cache[id(src)]=ImageOps.fit(src,(640,480),centering=(.5,.38))
    out=_cache[id(src)].copy()
    t=cfg['words']
    if t==['october','Remember','xoxo']:
        stamp(out,assets,r['art'])
    else:
        stamp(out,assets,r['bare'])
        title(out,assets,t[0],516,240,24,218,'white')
        if r.get('mark') in ('Remember','xoxo'):
            k=1 if r['mark']=='Remember' else 2
            width=min(205,max(60,r['x']*1.78))
            title(out,assets,t[k],max(width/2+6,r['x']),236,45 if k==1 else 64,width,'#eb2473',13)
    return out
