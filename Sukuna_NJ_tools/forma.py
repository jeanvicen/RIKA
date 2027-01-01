"""Forma Verdadeira: textura, modelo e panos."""
import json,math,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from base import RP
R=RP+'/'; T=R+'textures/njsukuna/'
rs=np.random.default_rng(7)
K=4; W,H=64,144; A=np.zeros((H*K,W*K,4),float)
def ruido(h,w,s,b): 
    n=rs.normal(size=(h,w)); n=np.asarray(Image.fromarray(np.clip(n*40+128,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(b)),float)-128; return n/ (abs(n).max()+1e-6)*s
pele=np.array([214,160,128.])
def rect(x,y,w,h): return slice(int(y*K),int((y+h)*K)),slice(int(x*K),int((x+w)*K))
def pinta(x,y,w,h,cor,v=.07,b=1.2,som=.18):
    s=rect(x,y,w,h); hh,ww=int(h*K),int(w*K); yy=np.linspace(0,1,hh)[:,None]
    c=np.array(cor,float)*(1+ruido(hh,ww,v,b)-som*(yy-.35))[...,None]; A[s]=np.dstack([np.clip(c,0,255),np.full((hh,ww),255)])
# corpo inteiro de pele com as faces do box UV (cabeça, tronco, braços) e calça larga nas pernas
def caixa(u,v,w,h,d,cor,**k):
    pinta(u+d,v,w*2,d,cor,**k); 
    for x,l in ((u,d),(u+d,w),(u+d+w,d),(u+2*d+w,w)): pinta(x,v+d,l,h,cor,**k)
caixa(0,0,8,8,8,pele); caixa(16,16,8,12,4,pele); caixa(40,16,4,12,4,pele); caixa(32,48,4,12,4,pele)
def sombra(cx,cy,rx,ry,q,anel=False):   # volume: escurece/clareia numa elipse (unidades)
    y0,y1,x0,x1=int((cy-ry*1.6)*K),int((cy+ry*1.6)*K),int((cx-rx*1.6)*K),int((cx+rx*1.6)*K)
    yy,xx=np.mgrid[max(0,y0):y1,max(0,x0):x1]; d=np.hypot((xx/K-cx)/rx,(yy/K-cy)/ry); f=np.exp(-((d-1)/.16)**2) if anel else np.clip(1-d,0,1)
    A[max(0,y0):y1,max(0,x0):x1,:3]*=(1+q*f)[...,None]
fx,fy=20,20     # frente do tronco: 8x12
for sx in (-1,1):
    sombra(fx+4+sx*1.9,fy+2.7,1.9,1.5,.16); sombra(fx+4+sx*1.9,fy+2.9,1.95,1.6,-.34,True)
    for k in range(3): sombra(fx+4+sx*1.0,fy+6.0+k*1.6,.95,.75,.14); sombra(fx+4+sx*1.0,fy+6.0+k*1.6,.98,.8,-.22,True)
    sombra(fx+4+sx*3.4,fy+7.5,.6,2.6,-.2)
bx=32
for sx in (-1,1): sombra(bx+4+sx*2,fy+3.4,1.8,2.6,.14); sombra(bx+4+sx*2,fy+3.4,1.85,2.7,-.26,True)
A[rect(bx+3.85,fy+.5,.3,11)][...,:3]*=.72
for u,v in ((40,20),(32,52)):
    for f in range(4): sombra(u+f*4+2,v+2.6,1.7,2.2,.12); sombra(u+f*4+2,v+6.2,1.6,.5,-.22); sombra(u+f*4+2,v+8.4,1.5,1.8,.1)
# rosto
def bloco(x,y,w,h,c): A[rect(x,y,w,h)]=(*c,255)
hx,hy=8,8
A[rect(hx,hy+3.0,8,.5)][...,:3]*=.7; A[rect(hx+3.6,hy+3.6,.8,2.0)][...,:3]*=1.1; A[rect(hx+3.5,hy+5.5,1,.3)][...,:3]*=.62
for ex in (1.2,4.8):
    bloco(hx+ex,hy+3.75,2,1.0,(20,6,8)); bloco(hx+ex+.25,hy+4.0,1.5,.6,(250,238,226)); bloco(hx+ex+.7,hy+3.9,.75,.75,(214,14,22)); bloco(hx+ex+.95,hy+4.0,.25,.6,(20,0,4))
    bloco(hx+ex-.05,hy+3.25,2.1,.35,(70,28,30))
bloco(hx+2.2,hy+6.35,3.6,.3,(92,30,30)); bloco(hx+5.4,hy+6.1,.5,.3,(92,30,30)); A[rect(hx+2.4,hy+6.7,3.2,.25)][...,:3]*=.8
import marcas
marcas.pinta(A,K,(20,6,10),pernas=False)
for u in (0,16):
    caixa(u,64,4,12,4,pele); marcas.braco(A,K,u,64,(20,6,10))
for f in range(8): sombra(f*4+2,70.8,1.7,2,.14); sombra(f*4+2,75.4,1.5,1.4,.12)
pinta(40,82,12,14,(64,6,14),.2,1.0,.5)   # boca por dentro
pinta(10,82,15,4.5,(226,200,176),.08,.8,.3); pinta(10,86.5,15,4.5,(226,200,176),.08,.8,-.3)
for k in range(8): bloco(10.6+k*1.8,84.4,1.2,2.1,(246,236,214)); bloco(10.6+k*1.8,86.5,1.2,2.0,(246,236,214))   # dentes
# calça larga (pano branco com dobras)
def pano(x,y,w,h,cor,n=5,v=.05):
    pinta(x,y,w,h,cor,v,1.4,.22); s=rect(x,y,w,h); hh,ww=int(h*K),int(w*K); xx=np.linspace(0,1,ww)[None]; yy=np.linspace(0,1,hh)[:,None]
    A[s][...,:3]*=1; q=A[s]; q[...,:3]=np.clip(q[...,:3]*(1+.17*np.sin(xx*6.283*n+1.6*np.sin(yy*3))*(.35+.65*yy))[...,None],0,255)
for u,v in ((0,16),(16,48)):
    pano(u+4,v,8,4,(226,220,212),2); pano(u,v+4,16,12,(226,220,212),8)
# azulejos de material: 16x16 cada
Y0,Y1,Y2=96,112,128
TI={}
def tile(n,i,y,f): x=(i%4)*16; TI[n]=(x,y); f(x,y)
tile('pele',0,Y0,lambda x,y:pinta(x,y,16,16,pele,.08,1.6,.12))
def cab(x,y):
    pinta(x,y,16,16,(206,118,122),.1,.8,.55); s=rect(x,y,16,16); xx=np.arange(64)[None]; A[s][...,:3]; q=A[s]; q[...,:3]=np.clip(q[...,:3]*(1+.22*np.sin(xx*1.9+np.sin(np.arange(64)[:,None]*.2)*2))[...,None],0,255)
tile('cabelo',1,Y0,cab)
def mask(x,y):
    pinta(x,y,16,16,(120,76,60),.12,1.4,.25); s=rect(x,y,16,16); q=A[s]; yy,xx=np.mgrid[0:64,0:64]; q[...,:3]=np.clip(q[...,:3]*(1-.42*(np.sin(yy*.62+np.sin(xx*.16)*3.2)>.55))[...,None],0,255)
tile('mascara',2,Y0,mask); tile('pano',3,Y0,lambda x,y:pano(x,y,16,16,(230,224,215),4))
def obi(x,y):
    pano(x,y,16,16,(34,24,40),3); s=rect(x,y,16,16); q=A[s]; yy,xx=np.mgrid[0:64,0:64]; g=((xx+yy)%16<2)|((xx-yy)%16<2); q[...,:3]=np.where(g[...,None],q[...,:3]*.4+np.array([150,26,36.])*.6,q[...,:3])
tile('obi',0,Y1,obi); tile('ouro',1,Y1,lambda x,y:pinta(x,y,16,16,(214,166,66),.16,1.0,.5)); tile('preto',2,Y1,lambda x,y:pinta(x,y,16,16,(26,12,16),.2,1.0,.3))
tile('verm',3,Y1,lambda x,y:pano(x,y,16,16,(150,20,30),3)); tile('osso',0,Y2,lambda x,y:pinta(x,y,16,16,(232,218,192),.1,1.2,.4))
def olho(x,y): bloco(x,y,16,16,(18,5,8)); bloco(x+1.5,y+3.5,13,9,(250,238,226)); bloco(x+5,y+2.5,6,11,(214,14,22)); bloco(x+7,y+3.5,2,9,(18,0,4)); bloco(x+5.6,y+4,1.2,1.8,(255,190,180))
tile('olho',1,Y2,olho); tile('unha',2,Y2,lambda x,y:pinta(x,y,16,16,(40,10,16),.2,.8,.6)); tile('sola',3,Y2,lambda x,y:pinta(x,y,16,16,(92,62,40),.15,1,.4))
Image.fromarray(np.clip(A,0,255).astype('uint8'),'RGBA').save(T+'forma.png',optimize=True)
# ================================================================ modelo
from modelos import esqueleto
B=esqueleto(); by={b['name']:b for b in B}; G={'description':{'identifier':'geometry.njsukuna.forma','texture_width':W,'texture_height':H,'visible_bounds_width':8,'visible_bounds_height':6,'visible_bounds_offset':[0,1.5,0]},'bones':B}; g={'format_version':'1.12.0','minecraft:geometry':[G]}
def cx(mt,c,s,rot=None,piv=None,inf=None):
    u,v=TI[mt]; f={}
    for n,(w,h) in (('north',(s[0],s[1])),('south',(s[0],s[1])),('east',(s[2],s[1])),('west',(s[2],s[1])),('up',(s[0],s[2])),('down',(s[0],s[2]))):
        a,b=(16,16) if mt=='olho' else (min(15,max(.8,w*1.6)),min(15,max(.8,h*1.6))); f[n]={'uv':[u+.3,v+.3],'uv_size':[a-.3,b-.3]}
    q={'origin':[round(c[k]-s[k]/2,3) for k in range(3)],'size':[round(x,3) for x in s],'uv':f}
    if rot: q['rotation']=list(rot); q['pivot']=[round(x,3) for x in (piv or c)]
    if inf: q['inflate']=inf
    return q
def novo(n,pai,piv,cubos,rot=None):
    b={'name':n,'parent':pai,'pivot':list(piv),'cubes':cubos}
    if rot: b['rotation']=list(rot)
    B.append(b); by[n]=b
# cabelo: base curta e mechas espetadas para trás e para cima
C=[cx('cabelo',(0,32.9,.4),(9.5,1.5,8.8)),cx('cabelo',(0,30,4.9),(9.4,6,1.1)),cx('cabelo',(-4.95,31.2,1.6),(.9,3.4,6)),cx('cabelo',(4.95,31.2,1.6),(.9,3.4,6))]
def mecha(x,y,z,L,rx,rz,w=2.0):
    # três segmentos afinando, todos girando no mesmo pivô (a raiz)
    for k,(a,l) in enumerate(((1,.5),(.66,.36),(.34,.3))): C.append(cx('cabelo',(x,y+L*(0.25 if k==0 else .62 if k==1 else .92),z),(w*a,L*l,w*a*.85),(-rx,0,-rz),(x,y,z)))
r2=np.random.default_rng(3)
for i,z in enumerate((-3.4,-1.0,1.6,3.8)):
    xs=(-3.5,-1.2,1.2,3.5) if i%2 else (-2.6,0,2.6)
    for x in xs: mecha(x,32.8,z,r2.uniform(5.0,6.4)-abs(x)*.25,(-30,2,26,50)[i]+r2.uniform(-6,6),-x*11+r2.uniform(-7,7),2.7)
for x in (-3.4,0,3.4): mecha(x,31.2,5.0,4.6,78,-x*8,2.4)
for s_ in (-1,1):
    for z in (0.2,2.8): mecha(s_*4.6,32.0,z,3.6,14,-s_*62,2.2)
for x in (-3,-1,1.1,3): mecha(x,29.2,5.1,2.8,112,-x*6,1.7)
for x,rz in ((-2.9,16),(-1.2,-8),(.7,10),(2.6,-14)): mecha(x,33.2,-4.6,2.3,-128,rz,1.5)
for s in (-1,1): mecha(s*4.9,30.8,-2.8,2.2,-150,s*8,1.2)
novo('cabelo','head',(0,32,0),C)
# máscara de madeira no lado direito do rosto, com os dois olhos de cima; orelhas; piercing
C=[cx('mascara',(-4.0,29.0,-4.95),(1.7,7.0,.7),(0,0,3)),cx('mascara',(-4.95,28.6,-3.2),(.7,6.4,3.4)),cx('mascara',(-3.1,31.0,-5.0),(2.6,1.5,.6),(0,0,12)),cx('mascara',(-3.6,26.0,-5.0),(1.7,1.3,.6),(0,0,-18)),
 cx('osso',(-4.6,32.3,-4.4),(.9,2.6,.9),(-16,0,16)),cx('osso',(-5.2,30.4,-3.9),(.8,2.0,.8),(-10,0,40)),cx('pele',(4.9,28,-.2),(.8,2.1,1.3)),cx('ouro',(5.1,26.7,-.2),(.45,1.1,.45))]
novo('mascara','head',(0,28,0),C)
by['eyes2']['cubes']=[cx('olho',(-1.95,30.35,-4.75),(1.7,.85,.12),(0,0,-6)),cx('olho',(1.95,30.35,-4.75),(1.7,.85,.12),(0,0,6)),cx('olho',(-4.0,29.4,-5.36),(1.15,.75,.1)),cx('olho',(-4.0,28.0,-5.36),(1.15,.75,.1))]
# ombros, peito e pulsos
for n,s in (('rightArm',-1),('leftArm',1)):
    x=6*s; by[n]['cubes']+=[cx('pele',(x+.35*s,22.6,0),(4.4,3.6,5.2),(0,0,-10*s)),cx('preto',(x+.4*s,20.6,0),(5.5,.8,5.5)),cx('ouro',(x+.4*s,14.6,0),(5.6,.9,5.6)),cx('verm',(x+.4*s,15.6,0),(5.5,1.1,5.5))]
    for k in range(4): by[n]['cubes'].append(cx('unha',(x-1.5+k*1.0,11.0,-1.9),(.55,1.7,.55),(14,0,0)))
for n,s in (('foreR2',-1),('foreL2',1)):
    x=4*s; by[n]['cubes']+=[cx('ouro',(x,9.8,1),(4.7,.8,4.7)),cx('verm',(x,10.7,1),(4.6,1.0,4.6))]
    for k in range(4): by[n]['cubes'].append(cx('unha',(x-1.5+k,7.3,-.4),(.5,1.5,.5),(14,0,0)))
for n,s in (('armR2',-1),('armL2',1)): by[n]['cubes'].append(cx('pele',(4*s,18.8,1),(4.8,3.4,4.8),(0,0,-12*s)))
by['body']['cubes']+=[cx('pele',(-2.1,21.2,-2.6),(3.9,2.7,1.0),(5,3,0)),cx('pele',(2.1,21.2,-2.6),(3.9,2.7,1.0),(5,-3,0)),cx('preto',(-2.1,19.95,-3.0),(3.4,.35,.5),(0,0,-6)),cx('preto',(2.1,19.95,-3.0),(3.4,.35,.5),(0,0,6)),cx('preto',(-1.5,22.2,-3.16),(3.2,.6,.2),(0,0,-28)),cx('preto',(1.5,22.2,-3.16),(3.2,.6,.2),(0,0,28)),
 cx('pele',(-2.6,24.1,.2),(3.2,1.4,3.4),(0,0,-20)),cx('pele',(2.6,24.1,.2),(3.2,1.4,3.4),(0,0,20)),
 cx('obi',(0,12.2,0),(9.6,2.3,5.8)),cx('ouro',(0,13.4,0),(9.7,.35,5.9)),cx('ouro',(0,11.1,0),(9.7,.35,5.9)),cx('verm',(0,12.2,-3.2),(2.6,2.5,1.0),(0,0,45)),cx('ouro',(0,12.2,-3.75),(1.0,1.0,.3),(0,0,45)),
 cx('obi',(-1.9,13.0,3.4),(3.6,2.4,1.1),(0,0,-24)),cx('obi',(1.9,13.0,3.4),(3.6,2.4,1.1),(0,0,24)),cx('verm',(0,12.9,3.7),(1.5,1.7,1.2))]
# panos soltos (balançam)
novo('panoF','body',(0,11.6,-3.1),[cx('verm',(0,8.6,-3.2),(3.4,6.2,.4)),cx('ouro',(0,5.6,-3.2),(3.5,.5,.5))]); novo('panoF2','panoF',(0,5.4,-3.2),[cx('verm',(0,3.6,-3.2),(3.0,3.6,.35)),cx('ouro',(0,1.9,-3.2),(3.1,.4,.45))])
for s,n in ((-1,'R'),(1,'L')):
    novo('panoB'+n,'body',(1.7*s,12.2,3.5),[cx('obi',(1.9*s,8.8,3.6),(2.6,6.6,.4))]); novo('panoB2'+n,'panoB'+n,(1.9*s,5.6,3.6),[cx('obi',(1.9*s,3.0,3.6),(2.3,5.2,.35)),cx('ouro',(1.9*s,.6,3.6),(2.4,.4,.45))])
# calça larga e sandálias
for n,s in (('rightLeg',-1),('leftLeg',1)):
    x=1.95*s; by[n]['cubes']+=[cx('pano',(x+.35*s,8.4,0),(5.6,5.2,5.9)),cx('pano',(x+.5*s,4.4,0),(6.2,3.4,6.6)),cx('preto',(x+.5*s,2.7,0),(6.3,.5,6.7)),cx('sola',(x,-.35+.6,-.4),(5.2,.7,7.2)),cx('verm',(x,1.0,-2.6),(5.3,.6,1.0))]
# Lança Rasga-Céu: cabo escuro, guarda em garra e uma lâmina em foice dupla
L=[cx('preto',(-4,13,0),(1.2,40,1.2)),cx('ouro',(-4,-7.4,0),(2,1.6,2)),cx('osso',(-4,-9,0),(.9,2.4,.9),(0,0,45)),cx('verm',(-4,29.4,0),(1.9,2.6,1.9)),cx('ouro',(-4,33.4,0),(3,1.2,2.6)),cx('ouro',(-4,8,0),(1.8,.7,1.8)),cx('ouro',(-4,18,0),(1.8,.7,1.8)),cx('osso',(-4,41,0),(1.6,14,.8)),cx('osso',(-4,49.4,0),(1.0,4,.6))]
for s in (-1,1):
    for k,(dx,y,w,h,a) in enumerate(((1.8,35.4,1.3,4.2,-38),(3.9,38.4,1.2,4.6,-24),(5.2,42.2,1.0,4.4,-8),(5.3,45.8,.7,3.4,10))): L.append(cx('osso',(-4+s*dx,y,0),(w,h,.7),(0,0,a*s)))
    L.append(cx('verm',(-4+s*1.5,37,0),(.5,5,.9)))
by['spear']['cubes']=L
novo('fita','spear',(-4,30,0),[cx('verm',(-4,27.2,.9),(1.4,5.6,.25)),cx('verm',(-3.2,26.4,.9),(1.0,6.6,.25),(0,0,8))])
json.dump(g,open(R+'models/entity/forma.geo.json','w'))
# movimento dos panos, do cabelo e da fita
f=R+'animations/forma.animation.json'; j=json.load(open(f)); C="math.sin(q.modified_distance_moved*76)"; w=lambda v,a,p=0:f"math.sin(q.life_time*{v}+{p})*{a}"
q={'panoF':{'rotation':[f"v.run*-46+{C}*v.run*9-v.air*38+{w(85,4)}",0,w(60,4)]},'panoF2':{'rotation':[f"v.run*-20+{C}*v.run*12-v.air*24+{w(85,7,-50)}",0,w(60,5,-40)]},
 'fita':{'rotation':[f"v.run*40+{w(150,12)}",w(90,20),w(120,8)]},'cabelo':{'rotation':[f"v.run*3+{w(210,.8)}*(1+v.run*2)",0,0],'scale':["1","0.55+0.45*math.min(1,v.b*1.2)+v.mo*0.05","1"]}}
for s,p in (('R',0),('L',55)): q['panoB'+s]={'rotation':[f"8+v.run*40+{C}*v.run*8+v.air*50+{w(75,5,p)}",0,f"{w(50,4,p)}"]}; q['panoB2'+s]={'rotation':[f"v.run*16+{C}*v.run*16+v.air*22+{w(75,9,p-60)}",0,w(50,6,p-40)]}
j['animations']['animation.njsukuna.forma_pano']={'loop':True,'bones':q}; json.dump(j,open(f,'w'),indent=1)
