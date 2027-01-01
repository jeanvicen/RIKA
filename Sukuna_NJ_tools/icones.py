"""Ícones, roda, selo e capa, desenhados do zero."""
# ícones, roda, selo e capa da versão NJ, desenhados do zero
import math
from PIL import Image,ImageDraw,ImageFilter,ImageFont,ImageChops
from base import *
from modelos import CORES
U=512; C=256
def pol(a,r,x=C,y=C): a=math.radians(a); return (x+math.cos(a)*r,y+math.sin(a)*r)
def lam(d,x,y,a,L,w,f=255,curva=.18):  # lâmina: fina nas pontas, curva
    ca,sa=math.cos(math.radians(a)),math.sin(math.radians(a)); up=[];dn=[]
    for i in range(25):
        t=i/24*2-1; b=curva*L*(1-t*t); h=w*(1-abs(t)**1.7)
        for l,k in((up,1),(dn,-1)): u,v=t*L,-b+k*h; l.append((x+u*ca-v*sa,y+u*sa+v*ca))
    d.polygon(up+dn[::-1],fill=f)
def simb(k):
    m=Image.new('L',(U,U));d=ImageDraw.Draw(m)
    if k=='desmantelar': [lam(d,C+(i-1.5)*52,C+(i-1.5)*18,-62,128-abs(i-1.5)*14,15) for i in range(4)]
    elif k=='fatiar':
        d.ellipse((136,136,376,376),fill=255); q=Image.new('L',(U,U),0); lam(ImageDraw.Draw(q),C,C,-45,230,22,255,.0); m=ImageChops.subtract(m,q); a=m.crop((0,0,U,U)); d=ImageDraw.Draw(m); d.ellipse((206,206,306,306),fill=0); lam(d,C,C,-45,215,9,255,0)
    elif k=='trono':  # coroa sobre caveira
        d.rounded_rectangle((166,200,346,330),60,fill=255); d.rectangle((204,318,308,376),fill=255); [d.ellipse((x,246,x+48,300),fill=0) for x in(192,272)]; d.polygon([(256,296),(242,322),(270,322)],fill=0); [d.rectangle((x,344,x+7,378),fill=0) for x in(226,252,278)]
        d.polygon([(160,190),(146,104),(200,148),(256,92),(312,148),(366,104),(352,190)],fill=255)
    elif k=='teia':
        for a in range(0,360,45): d.line([(C,C),pol(a+10,70),pol(a-4,120),pol(a+6,166)],fill=255,width=13,joint='curve')
        for r,w in((62,9),(112,8)): d.line([pol(a+(10 if r<80 else -4),r-(8 if a%90 else 0)) for a in range(0,361,45)],fill=255,width=w)
    elif k=='flecha':
        d.arc((120,110,360,400),-75,75,fill=255,width=20); d.line([(270,112),(190,256),(270,398)],fill=255,width=7); d.line([(120,256),(360,256)],fill=255,width=14); d.polygon([(420,256),(338,212),(356,256),(338,300)],fill=255)
        [d.polygon([(x,250),(x-34,210-h),(x+6,226)],fill=255) or d.polygon([(x,262),(x-34,302+h),(x+6,286)],fill=255) for x,h in((168,10),(214,-6))]
    elif k=='corte':
        d.pieslice((120,106,392,378),180,360,fill=255); d.pieslice((132,142,404,414),0,180,fill=255); lam(d,C,C+4,-8,216,22,0,0); lam(d,C,C+4,-8,216,8,255,0)
    elif k=='eclipse':
        for a in range(0,360,30): q=150 if a%60 else 186; d.polygon([pol(a-9,92),pol(a,q),pol(a+9,92)],fill=255)
        d.ellipse((152,152,360,360),fill=255); d.ellipse((178,166,346,334),fill=0)
    elif k=='chute':
        for i in range(3): y=188+i*74; w=124-i*22; d.polygon([(C,y-78),(C+w,y+18),(C+w,y+52),(C,y-36),(C-w,y+52),(C-w,y+18)],fill=255)
    elif k=='trovao':
        d.polygon([(300,92),(176,274),(246,274),(206,420),(344,222),(272,222)],fill=255); lam(d,140,210,-68,64,9); lam(d,376,300,-68,64,9)
    elif k=='sangue':
        d.polygon([(256,96),(334,230),(178,230)],fill=255); d.ellipse((164,190,348,374),fill=255); d.rectangle((242,238,270,330),fill=0); d.rectangle((210,270,302,298),fill=0); d.arc((116,130,396,410),20,160,fill=255,width=14)
    return m
def selo(m,cor,fundo=(14,6,12)):
    im=Image.new('RGBA',(U,U)); d=ImageDraw.Draw(im)
    hx=lambda r,o=30:[pol(a+o,r) for a in range(0,360,60)]
    d.polygon(hx(250),fill=(8,3,6,255)); d.polygon(hx(238),fill=cor+(255,)); d.polygon(hx(222),fill=fundo+(255,))
    for a in range(0,360,60): x,y=pol(a+30,236); d.polygon([pol(q+a+30,26,x,y) for q in(0,90,180,270)],fill=(255,240,222,255))
    g=Image.new('RGBA',(U,U),cor+(0,)); g.putalpha(m.filter(ImageFilter.GaussianBlur(26)).point(lambda v:int(min(255,v*1.1)))); im.alpha_composite(g)
    b=m.filter(ImageFilter.MaxFilter(13)); k=Image.new('RGBA',(U,U),(10,2,6,255)); k.putalpha(b); im.alpha_composite(k)
    t=Image.new('RGBA',(U,U)); px=ImageDraw.Draw(t)
    for y in range(U): v=max(0,min(1,(y-90)/330)); px.line([(0,y),(U,y)],fill=tuple(int(255*(1-v*.75)+c*v*.75) for c in cor)+(255,))
    t.putalpha(m); im.alpha_composite(t); return im
def icones(): return {k: selo(simb(k), c) for k, c in CORES.items()}
def trava():
    m = Image.new('L', (U, U)); d = ImageDraw.Draw(m); d.rounded_rectangle((170, 240, 342, 380), 22, fill=255); d.arc((196, 140, 316, 300), 180, 360, fill=255, width=30); d.rectangle((196, 218, 226, 250), fill=255); d.rectangle((286, 218, 316, 250), fill=255); d.ellipse((236, 280, 276, 320), fill=0); d.rectangle((248, 300, 264, 350), fill=0); return selo(m, (92, 84, 96))
def telas(ic):
    for k, im in {**ic, 'trava': trava()}.items(): img(f'{RP}/textures/{NS}/roda/{k}.png', im.resize((128, 128), Image.LANCZOS)); img(f'{RP}/textures/{NS}/itens/poder_{k}.png', im.resize((64, 64), Image.LANCZOS)) if k != 'trava' else None
    # roda: dez fatias em lâmina
    W=1760; im=Image.new('RGBA',(W,W)); d=ImageDraw.Draw(im); M=W/2
    for i in range(10):
        a=-90+i*36; pts=[pol(a+t,860,M,M) for t in range(-16,17,2)]+[pol(a+t,330,M,M) for t in range(14,-15,-2)]
        d.polygon(pts,fill=(30,8,18,190) if i%2 else (44,10,22,190)); d.line(pts+[pts[0]],fill=(190,36,54,230),width=8)
        d.polygon([pol(a-5,868,M,M),pol(a,812,M,M),pol(a+5,868,M,M)],fill=(240,196,120,255))
    d.ellipse((M-318,M-318,M+318,M+318),fill=(20,5,12,225),outline=(210,40,58,255),width=10); d.ellipse((M-292,M-292,M+292,M+292),outline=(240,196,120,200),width=4)
    img(f'{RP}/textures/{NS}/roda/fundo.png', im.resize((512,512),Image.LANCZOS))
    # selo da Sentença
    m=Image.new('L',(U,U)); d=ImageDraw.Draw(m); d.ellipse((16,16,496,496),outline=255,width=12); d.ellipse((52,52,460,460),outline=255,width=5)
    for i in(-1,0,1): lam(d,C+i*92,C,-62,232 if i==0 else 176,19,255,.10)
    for a in range(0,360,60): d.polygon([pol(a+q,w) for q,w in((-4,222),(0,254),(4,222),(0,192))],fill=255)
    o=Image.new('RGBA',(U,U),(255,255,255,0)); o.putalpha(ImageChops.lighter(m,m.filter(ImageFilter.GaussianBlur(10)).point(lambda v:v//2))); img(f'{RP}/textures/{NS}/vfx/selo.png', o.resize((256,256),Image.LANCZOS))
    # capa: quatro olhos, coroa de lâminas e o @
    m=Image.new('L',(U,U)); d=ImageDraw.Draw(m)
    for s in(-1,1):
        f=lambda P:[(C+s*x,y) for x,y in P]
        d.polygon(f([(22,262),(128,206),(150,222),(112,268),(40,280)]),fill=255); d.polygon(f([(34,308),(112,290),(122,304),(88,328),(46,328)]),fill=255)
    for i in range(5): x=C+(i-2)*58; h=[70,100,138,100,70][i]; d.polygon([(x-20,192),(x,192-h),(x+20,192)],fill=255)
    im=Image.new('RGBA',(U,U),(22,5,12,255)); v=Image.new('RGBA',(U,U),(150,12,34,0)); z=Image.new('L',(U,U)); ImageDraw.Draw(z).ellipse((60,20,452,412),fill=190); v.putalpha(z.filter(ImageFilter.GaussianBlur(70))); im.alpha_composite(v)
    g=Image.new('RGBA',(U,U),(255,40,60,0)); g.putalpha(m.filter(ImageFilter.GaussianBlur(16))); im.alpha_composite(g); t=Image.new('RGBA',(U,U),(255,236,220,255)); t.putalpha(m); im.alpha_composite(t); d=ImageDraw.Draw(im)
    for s in(-1,1): [d.ellipse((C+s*x-r,y-r,C+s*x+r,y+r),fill=(214,14,34,255)) for x,y,r in((92,244,15),(80,310,11))]
    import glob
    F=sorted(f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'Bold' in f and 'Oblique' not in f and 'Italic' not in f and 'Mono' not in f)
    f=lambda n:ImageFont.truetype(F[0],n); d.text((C,392),'SUKUNA',font=f(82),fill=(255,240,226,255),anchor='mm'); d.text((C,456),'@0neajx',font=f(42),fill=(255,110,130,255),anchor='mm'); d.rectangle((6,6,505,505),outline=(214,30,54,255),width=10)
    im=im.resize((256,256),Image.LANCZOS)
    for p in (BP, RP): img(p + '/pack_icon.png', im)
