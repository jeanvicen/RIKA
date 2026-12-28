"""Trajes, corpo, efeitos, criaturas. Texturas em amostras 32x32 num atlas 128x128 (4x4)."""
import numpy as np, math, random
from geo import Geo, deul
from pintura import hx, mix, rampa, suave
A={k:(32*(i%4),32*(i//4)) for i,k in enumerate(['pano','pano2','trim','metal','faixa','brilho','couro','malha','emblema','forro','pedra','pena','fio','ouro','escuro','bota'])}
def am(k): 
    x,y=A[k]; return (x+1,y+1,30,30)
def esqueleto(g):
    g.bone('waist',[0,12,0]).bone('body',[0,24,0],'waist').bone('head',[0,24,0],'body').bone('rightArm',[5,22,0],'body').bone('leftArm',[-5,22,0],'body').bone('rightLeg',[1.9,12,0],'body').bone('leftLeg',[-1.9,12,0],'body')
    return g
def lados(g,o,t,uv,rot=None,piv=None,b=('rightArm','leftArm')): g.espelha(b[0],o,t,uv,rot,piv,b[1])
def pano_pend(g,b,x,y,z,w,h,uv,segs=3,ab=0,fora=0):
    """aba de tecido em segmentos com ossos encadeados"""
    pai='body'
    for i in range(segs):
        n=f'{b}{i}'; g.bone(n,[x,y-i*h/segs,z],pai,[fora if i==0 else 0,0,0]); u,v,du,dv=am(uv)
        g.cubo(n,[x-(w+ab*i)/2,y-(i+1)*h/segs-.12,z-.25],[w+ab*i,h/segs+.12,.5],lambda k,a,bb,i=i:(u,v+i*dv/segs,min(a*2,du),dv/segs) if k in('north','south') else (u,v,1,4)); pai=n
def traje(raca,peca):
    g=esqueleto(Geo(f'geometry.nja.{peca}_{raca}',128,128,(4,3.5))); c=g.cubo
    if peca=='peito':
        for n_ in('rightArm','leftArm'): pass
        if raca=='kharun':
            c('body',[-4.35,13,-2.35],[8.7,11.2,4.7],am('pano')); c('body',[-4.5,18,-2.6],[9,.7,5.2],am('pano2'),[0,0,0])
            for i in range(6): c('body',[2.9-i*1.25,22.9-i*1.75,-2.85],[1.9,2.1,.7],am('trim'),[0,0,-35])           # lapela cruzada unica
            for i in range(4): c('body',[-3.9+i*1.05,23.0-i*1.5,-2.75],[1.6,1.9,.55],am('pano2'),[0,0,35])
            c('body',[-3.4,23.6,-2.7],[6.8,1.5,.8],am('trim')); c('body',[-3.4,23.6,1.9],[6.8,2.1,.8],am('trim')); lados(g,[2.8,23.6,-2.5],[.9,1.8,5],am('trim'),b=('body','body'))
            c('body',[-4.65,12.1,-2.7],[9.3,2.6,5.4],am('faixa')); c('body',[-4.8,13.1,-2.85],[9.6,.55,5.7],am('metal')); c('body',[1.1,11.9,-3.5],[2.6,2.9,1.1],am('metal'),[0,0,45]); c('body',[1.8,12.7,-3.8],[1.2,1.2,.6],am('brilho'),[0,0,45])
            c('body',[-3,15,2.4],[6,6,.35],am('emblema'))
            # ombreira unica em camadas (assimetria = marca do traje)
            for i in range(4): c('rightArm',[4.3+i*.55,22.4-i*1.5,-2.9-i*.05],[4.9-i*.3,1.9,5.8+i*.1],am('metal' if i%2==0 else 'couro'),[0,0,-16-6*i],[6,22,0])
            c('rightArm',[6.1,23.7,-1],[2,2,2],am('brilho'),[45,20,45]); c('rightArm',[8.2,21,-2.2],[.8,3.4,1.2],am('metal'),[0,0,-25]); c('rightArm',[8.2,21,1],[.8,3.4,1.2],am('metal'),[0,0,-25])
            lados(g,[3.75,18.2,-2.25],[4.5,5.9,4.5],am('pano')); lados(g,[3.6,17.6,-2.4],[4.8,.9,4.8],am('trim'))
            lados(g,[3.7,12.4,-2.3],[4.6,4.4,4.6],am('couro'))
            for i in range(3): lados(g,[3.55,12.7+i*1.45,-2.45],[4.9,.7,4.9],am('metal'))
            lados(g,[8.2,13.4,-.7],[.7,2,1.4],am('brilho'))
        elif raca=='vazio':
            c('body',[-4.4,12,-2.4],[8.8,12.2,4.8],am('escuro')); 
            for i in range(5): lados(g,[.3+i*.35,22-i*2.1,-2.95+.05*i],[3.9-i*.3,2.4,.8],am('pedra'),[0,0,-8-3*i],b=('body','body'))
            c('body',[-.3,12.5,-3.05],[.6,11,.5],am('brilho'))
            for i in range(9): a=math.pi*(-.2+1.4*i/8); x,z=5.0*math.cos(a),4.2*math.sin(a)-.2; c('body',[x-1.0,23.2,z-.4],[2.0,4.6+1.4*math.sin(a),.8],am('pano' if i%2 else 'pedra'),[14*math.sin(a),-math.degrees(a)+90,0]) # gola-muralha
            lados(g,[3.7,12,-2.4],[4.7,11.8,4.8],am('escuro')); lados(g,[3.5,11.2,-2.8],[5.4,5,5.6],am('pano')); lados(g,[3.4,11,-2.9],[5.6,.6,5.8],am('brilho'))
            for i in range(3): lados(g,[3.9+i*1.1,22.3+i*.5,-2.6],[4.6-i*.8,1.3,5.2],am('pedra'),[0,0,18+i*9])
            c('body',[-4.7,11.8,-2.8],[9.4,1.6,5.6],am('pano')); c('body',[-1.2,11.4,-3.4],[2.4,2.4,.8],am('brilho'),[0,0,45])
            for i,(x,y) in enumerate([(-5,20),(-2.4,23),(2.4,23),(5,20),(0,17)]): g.bone(f'laje{i}',[x,y,5.5],'body'); c(f'laje{i}',[x-.9,y-3,5],[1.8,6,.8],am('pedra'),[0,0,-x*5]); c(f'laje{i}',[x-.25,y-2.2,4.85],[.5,4.4,1.1],am('brilho'),[0,0,-x*5])
            pano_pend(g,'manto',0,23,2.9,9,22,'pano',5,.9,6)
        else:
            c('body',[-4.35,12,-2.35],[8.7,12.2,4.7],am('trim')); 
            for i in range(3): c('body',[-5.2-i*.35,21.6-i*1.5,-3-i*.25],[10.4+i*.7,1.9,6+i*.5],am('pano' if i%2==0 else 'ouro')) # capeleta em camadas
            c('body',[-3.2,23.3,-2.7],[6.4,2,5.4],am('ouro')); c('body',[-1.1,12.4,-2.75],[2.2,8,.6],am('pano')); c('body',[-1.3,18,-3.7],[2.6,2.6,1],am('ouro'),[0,0,45]); c('body',[-.7,18.6,-4],[1.4,1.4,.8],am('brilho'),[0,0,45])
            c('body',[-4.6,12.2,-2.65],[9.2,2.2,5.3],am('faixa')); c('body',[-4.7,13,-2.75],[9.4,.5,5.5],am('ouro'))
            lados(g,[3.7,13.5,-2.3],[4.6,9.5,4.6],am('trim')); 
            for i in range(3): lados(g,[3.4-.2*i,14.6-i*1.7,-2.6-.3*i],[5.2+.4*i,1.9,5.2+.6*i],am('pano')); 
            lados(g,[2.85,10.8,-3.3],[6.3,.6,6.6],am('ouro'))
            for i in range(4): lados(g,[4.4+i*.9,23.2-i*.7,-1.4],[2.6,.7,3.2],am('pena'),[0,0,-14-i*10])
            pano_pend(g,'capa',0,22,3.2,8,17,'pano',4,1.1,5)
    elif peca=='perna':
        if raca=='kharun':
            lados(g,[-.35,2.6,-2.35],[4.5,9.8,4.7],am('pano2'),b=('rightLeg','leftLeg')); lados(g,[-.6,4.4,-2.7],[5,4.6,5.4],am('pano2'),b=('rightLeg','leftLeg')) # calca bufante
            lados(g,[-.5,3.6,-2.5],[4.8,.9,5],am('trim'),b=('rightLeg','leftLeg')); lados(g,[1.1,7.4,-3.2],[2.4,2.8,.9],am('metal'),[0,0,45],b=('rightLeg','leftLeg'))
            pano_pend(g,'abaf',-1.6,12.4,-2.9,3.4,9.6,'faixa',3,.25,-4); pano_pend(g,'abat',1.2,12.4,2.9,6.4,10.5,'pano',3,.45,5); pano_pend(g,'abal',3.9,12.3,-1.6,1.7,7.4,'trim',3,.1,-3)
        elif raca=='vazio':
            lados(g,[-.3,0,-2.3],[4.4,12.2,4.6],am('escuro'),b=('rightLeg','leftLeg')); pano_pend(g,'abaf',0,12.4,-3,4.4,11.4,'pedra',3,.2,-3); pano_pend(g,'abat',0,12.4,3,8.4,12,'pano',3,.6,4)
            for sx,n_ in((1,'abal'),(-1,'abae')): pano_pend(g,n_,sx*3.9,12.3,-2.4,2.8,11.6,'pano',3,.4,-4)
        else:
            lados(g,[-.3,1,-2.3],[4.4,11.2,4.6],am('trim'),b=('rightLeg','leftLeg')); pano_pend(g,'abaf',0,12.5,-2.9,3,10.8,'ouro',3,.1,-3); pano_pend(g,'abat',0,12.5,2.9,8.2,11.4,'pano',3,.7,5)
            for sx,n_ in((1,'abal'),(-1,'abae')): pano_pend(g,n_,sx*3.1,12.5,-2.7,2.9,11,'pano',3,.5,-4)
    else:
        L=('rightLeg','leftLeg')
        if raca=='kharun':
            lados(g,[-.45,0,-2.5],[4.7,4,5],am('bota'),b=L); lados(g,[-.55,0,-3.5],[4.9,1.7,6.3],am('bota'),b=L); lados(g,[-.6,-.05,-3.6],[5,.6,6.5],am('metal'),b=L)
            for i in range(3): lados(g,[.3+.2*i,1.4+i*1.1,-3.6+i*.35],[3.2-.4*i,1.4,.9],am('metal'),[-22,0,0],b=L)
            lados(g,[1.2,3.4,-2.95],[1.4,1.4,.6],am('brilho'),[0,0,45],b=L)
        elif raca=='vazio':
            lados(g,[-.45,0,-2.6],[4.7,3.4,5.2],am('pedra'),b=L); lados(g,[-.5,0,-3.8],[4.8,1.5,2.4],am('pedra'),b=L); lados(g,[-.55,.55,-3.9],[4.9,.35,6.6],am('brilho'),b=L)
        else:
            lados(g,[-.4,0,-2.4],[4.6,3.6,4.8],am('trim'),b=L); lados(g,[-.5,0,-3.4],[4.8,1.3,6],am('ouro'),b=L); lados(g,[4.2,2,-1],[.5,3.2,2.8],am('pena'),[-20,0,-14],b=L); lados(g,[4.3,1.6,.6],[.5,2.6,2.6],am('pena'),[-35,0,-14],b=L)
    g.bones=[b for b in g.bones if b['c'] or b['n'] in('waist','body','head','rightArm','leftArm','rightLeg','leftLeg')]; return g
def tex_traje(raca,cor,seed=0):
    r=np.random.default_rng(seed); T=np.zeros((256,256,4)); T[...,3]=255; C=hx(cor); cl=np.minimum(255,C*1.25+14); es=C*.52+4
    luz=C.mean(); claro=luz>150
    def put(k,img,a=255):
        x,y=[v*2 for v in A[k]]; T[y:y+64,x:x+64,:3]=np.clip(img,0,255); T[y:y+64,x:x+64,3]=a
    g=np.mgrid[0:64,0:64]; Y,X=g/63.
    def tec(c1,c2,dob=5,f=.55): # tecido: dobras + trama
        d=np.sin(X*dob*6.28+3*suave(64,64,r,16)*2+Y*1.6)*.5+.5; m=np.clip(d*f+Y*.35+(r.random((64,64))-.5)*.10,0,1); return c1*(1-m[...,None])+c2*m[...,None]
    def met(c1,c2):
        m=np.clip(Y*.8+.22*np.sin(X*9)+(r.random((64,64))-.5)*.12,0,1); im=c1*(1-m[...,None])+c2*m[...,None]; im[:3]=im[:3]*1.2+18; im[-3:]*=.6; im[:,:2]*=.8; return im
    put('pano',tec(cl,es)); put('pano2',tec(C*.62+10,es*.55,6)); 
    t1,t2=(hx('#efe2c8'),hx('#a8906c')) if raca=='kharun' else (hx('#0f1c1e'),hx('#050a0c')) if raca=='vazio' else (hx('#fbf3ea'),hx('#c4ac9c'))
    if claro and raca!='vazio': t1,t2=hx('#5a3a2c'),hx('#2c1a14')
    put('trim',tec(t1,t2,3,.4)); put('metal',met(hx('#b8a48c'),hx('#3c322c')) if raca!='celeste' else met(hx('#e8d4b0'),hx('#8a6a48')))
    put('faixa',tec(hx('#2a2430'),hx('#100c14'),2,.5) if raca=='kharun' else tec(es*1.1,es*.5,2)); br=mix(C,hx('#ffffff'),.55) if raca!='vazio' else mix(C,hx('#e8fffa'),.72)
    put('brilho',br*(1-(.35*np.hypot(X-.5,Y-.5))[...,None])+0,14); put('couro',met(hx('#5a4438'),hx('#1e1512'))); put('malha',tec(hx('#2c2c34'),hx('#121216'),12))
    e=tec(cl,es); # emblema: estrela partida em tres lascas
    for ang in(90,215,335):
        a=math.radians(ang); u=(X-.5)*math.cos(a)-(Y-.5)*math.sin(a); v=(X-.5)*math.sin(a)+(Y-.5)*math.cos(a); e[(u>.07)&(u<.44)&(np.abs(v)<.13*(1-np.abs((u-.22)/.24)))]=t1
    e[(np.abs(np.hypot(X-.5,Y-.5)-.46)<.025)]=t1; put('emblema',e)
    put('forro',tec(es,es*.4)); p=np.repeat(np.repeat(suave(8,8,r,2)[...,None],8,0),8,1); pd=hx('#1a2224')*(.6+p*.9)
    for _ in range(3):
        x=r.integers(8,56)
        for y in range(64): x=int(np.clip(x+r.integers(-1,2),1,62)); pd[y,x]=br*.8
    put('pedra',pd); pn=(hx('#fffaf2')*(1-Y[...,None]*.25)); pn[(np.abs(X-.5)<.04)]=hx('#d8c0a0'); pn[((X*0+Y+np.abs(X-.5))*16%2)<.35]*=.88; put('pena',pn)
    put('fio',tec(cl,C)); put('ouro',met(hx('#f2cfa0'),hx('#a86e48'))); put('escuro',tec(hx('#12181c'),hx('#05080a'),4)); put('bota',met(hx('#4a3830'),hx('#17100e')))
    return T.astype(np.uint8)
def uvbox(u,v,w,h,d,k=1):
    return lambda f,a,b:{'east':(u+0,v+d,d,h),'north':(u+d,v+d,w,h),'west':(u+d+w,v+d,d,h),'south':(u+2*d+w,v+d,w,h),'up':(u+d,v,w,d),'down':(u+d+w,v,w,d)}[f]
def corpo(nome='geometry.nja.corpo'):
    g=esqueleto(Geo(nome,64,64,(3,3)))
    g.cubo('head',[-4,24,-4],[8,8,8],uvbox(0,0,8,8,8)); g.cubo('body',[-4,12,-2],[8,12,4],uvbox(16,16,8,12,4)); g.espelha('rightArm',[4,12,-2],[4,12,4],uvbox(40,16,4,12,4),None,None,'leftArm'); g.espelha('rightLeg',[-.1,0,-2],[4,12,4],uvbox(0,16,4,12,4),None,None,'leftLeg')
    g.cubo('head',[-.55,26.6,-4.45],[1.1,1.3,.6],uvbox(56,0,1,1,1)); g.espelha('head',[4,26.6,-.8],[.6,2,1.6],uvbox(56,0,1,1,1)) # nariz e orelhas
    return g
def tex_corpo(tom,olho='#c43a1e',seed=1,pele=None):
    r=np.random.default_rng(seed); T=np.zeros((256,256,4)); T[...,3]=255; c=hx(pele or tom); T[...,:3]=c*(.97+.05*suave(256,256,r,24))[...,None]
    def ret(x,y,w,h,k): T[int(y*4):int((y+h)*4),int(x*4):int((x+w)*4),:3]=k
    for u,v,w,h in((16,16,24,16),(40,16,16,16),(0,16,16,16)): T[int((v+4)*4):(v+h)*4,u*4:(u+w)*4,:3]*=np.linspace(1.03,.84,(h-4)*4)[:,None,None]
    esc=c*.72; F=8; ret(F,14.6,8,1.4,c*.88); o=hx(olho)
    for sx in(0,1): # rosto 8x8 em 32x32 pixels
        x=F+(1.0 if sx==0 else 4.9); ret(x,11.8,2.1,1.6,hx('#f6f2ee')); ret(x,11.5,2.1,.45,hx('#0c0a10')); px=x+(.85 if sx==0 else .35); ret(px,11.75,.95,1.6,o); ret(px+.25,12.0,.45,1.1,hx('#0a0608')); ret(px+.05,11.9,.3,.35,hx('#ffffff')); ret(x+(-.1 if sx==0 else .0),10.5,2.3,.5,hx('#17121a')); ret(x+(1.5 if sx==0 else 0),10.85,.7,.4,hx('#17121a'))
    ret(F+2.9,14.7,2.3,.28,c*.5); ret(F+3.3,15.2,1.5,.25,esc)
    for k in range(3): ret(F+.35+k*.42,13.7+k*.3,.28,.8,o*.75+40) # marca kharun na bochecha
    ret(16+4,16+4,8,12,c*.96); ret(16+7.9,21,.25,9,esc)
    return np.clip(T,0,255).astype(np.uint8)
# ---------------------------------------------------------------- efeitos: atlas 64x64 = nucleo | halo | faceta | raia
E4={'nuc':(1,1,30,30),'halo':(33,1,30,30),'fac':(1,33,30,30),'raia':(33,33,30,30)}
FORMAS_FX=['esfera','feixe','corte','anel','espinho','meteoro','domo','vortice','pilar','prisao','lanca','clarao','pena','mao','raio','laje']
def fx(nome):
    a=Geo('geometry.nja.fx_'+nome,64,64,(8,8)); b=Geo('geometry.nja.fxh_'+nome,64,64,(8,8)); N,H,F_,R=(E4[k] for k in('nuc','halo','fac','raia'))
    for g in(a,b): g.bone('raiz',[0,0,0]).bone('len',[0,0,0],'raiz').bone('gira',[0,0,0],'raiz')
    r=random.Random(4)
    if nome=='esfera':
        for s_ in((10,10,10),(12,8,8),(8,12,8),(8,8,12)): a.cubo('gira',[-x/2 for x in s_],s_,N)
        for i in range(3): b.cubo('gira',[-10,-10,-.05],[20,20,.1],lambda k,w,h:H if k in('north','south') else None,[[0,0,0],[0,90,0],[90,0,0]][i],[0,0,0])
        for s_ in((13,13,13),(15.5,10,10),(10,15.5,10),(10,10,15.5)): b.cubo('gira',[-x/2 for x in s_],s_,(40,8,14,14))
    elif nome=='feixe': # 1 bloco de comprimento para -Z
        for rz_ in(0,45): a.cubo('len',[-3.2,-3.2,-16],[6.4,6.4,16],lambda k,w,h:N if k in('north','south') else R if k in('up','down') else R,[0,0,rz_],[0,0,0]); b.cubo('len',[-5.6,-5.6,-16],[11.2,11.2,16],(40,8,14,14),[0,0,rz_+22.5],[0,0,0])
    elif nome=='corte':
        for i in range(17):
            t=(i-8)/8; an=t*1.25; q=16; w=.5+3.6*(1-t*t); x,y=q*math.sin(an),0; z=-q*math.cos(an)+q*.55
            a.cubo('raiz',[x-1.6,-.45,z-w/2],[3.2,.9,w],N,[0,-math.degrees(an),0]); b.cubo('raiz',[x-1.8,-.2,z-w/2],[3.6,.4,w*2.6],(40,8,14,14),[0,-math.degrees(an),0])
    elif nome=='anel':
        for i in range(24):
            an=i*math.pi/12; a.cubo('gira',[16*math.cos(an)-2.2,-.6,16*math.sin(an)-.7],[4.4,1.2,1.4],N,[0,-math.degrees(an)+90,0]); b.cubo('gira',[14.4*math.cos(an)-2.1,-.3,14.4*math.sin(an)-2],[4.2,.6,4],lambda k,w,h:(34,14,28,16) if k in('up','down') else None,[0,-math.degrees(an)+90,0])
    elif nome=='espinho':
        for i in range(7):
            an=i*.9; q=0 if i==0 else 4.5; h=26 if i==0 else 11+r.random()*7; w=5 if i==0 else 3.4
            for j in range(4): a.cubo('raiz',[q*math.cos(an)*(1+.12*j)-w*(1-j*.24)/2,j*h/4-1,q*math.sin(an)*(1+.12*j)-w*(1-j*.24)/2],[w*(1-j*.24),h/4+.6,w*(1-j*.24)],F_,[q*math.sin(an)*3.4,20*i,-q*math.cos(an)*3.4])
        for i in range(8): an=i*math.pi/4; b.cubo('raiz',[7*math.cos(an)-3,0,7*math.sin(an)-.1],[6,12,.2],lambda k,w,h:(34,16,28,15) if k in('north','south') else None,[0,-math.degrees(an)+90,0])
    elif nome=='meteoro':
        for i in range(12): s_=[r.uniform(7,13) for _ in'123']; o=[r.uniform(-3,3) for _ in'123']; a.cubo('gira',[o[k]-s_[k]/2 for k in range(3)],s_,F_ if i%3 else N,[r.uniform(0,90) for _ in'123'])
        for i in range(6): b.cubo('raiz',[-8+i*.9,-8+i*.9,2+i*6],[16-i*1.8,16-i*1.8,7],(40,8,14,14),[0,0,15*i],[0,0,0])
    elif nome=='domo':
        for j in range(5):
            el=j*math.pi/10; m=16
            for i in range(m): an=i*2*math.pi/m+(j%2)*math.pi/m; c=[16*math.cos(el)*math.cos(an),16*math.sin(el),16*math.cos(el)*math.sin(an)]; w=2*16*math.cos(el+.08)*math.tan(math.pi/m)*.92; b.cubo('gira',[c[0]-w/2,c[1]-2.3,c[2]-.15],[w,4.6,.3],lambda k,w,h:F_ if k in('north','south') else None,[0,0,0],c); b.idx['gira']['c'][-1]['rot']=deul(_olha(c)); 
        for i in range(24): an=i*math.pi/12; a.cubo('gira',[16*math.cos(an)-2.2,0,16*math.sin(an)-.3],[4.4,.6,.6],N,[0,-math.degrees(an)+90,0])
    elif nome=='vortice':
        for s_ in((9,9,9),(11,7,7),(7,11,7),(7,7,11)): a.cubo('raiz',[-x/2 for x in s_],s_,(2,62,1,1))
        for br in range(5):
            for i in range(14): an=br*1.2566+i*.23; q=7+i*1.25; (a if i<8 else b).cubo('gira',[q*math.cos(an)-1.5,-.35,q*math.sin(an)-1.1],[3,.7,2.4*(1-i/18)],N if i<8 else (40,8,14,14),[0,-math.degrees(an)+90,0])
    elif nome=='pilar':
        for rr in(0,45): a.cubo('gira',[-3,0,-3],[6,16,6],R,[0,rr,0],[0,0,0]); b.cubo('gira',[-7,0,-7],[14,16,14],lambda k,w,h:R if k in('north','south','east','west') else None,[0,rr+20,0],[0,0,0])
    elif nome=='prisao':
        for i in range(6): an=i*math.pi/3; a.cubo('raiz',[9*math.cos(an)-.6,0,9*math.sin(an)-.6],[1.2,26,1.2],N,[0,-math.degrees(an),0]); b.cubo('raiz',[7.8*math.cos(an)-4.6,0,7.8*math.sin(an)-.15],[9.2,26,.3],lambda k,w,h:F_ if k in('north','south') else None,[0,-math.degrees(an)+90,0])
        for y in(0,25): 
            for i in range(6): an=i*math.pi/3+.5236; a.cubo('raiz',[7.8*math.cos(an)-4.6,y,7.8*math.sin(an)-.6],[9.2,1.2,1.2],N,[0,-math.degrees(an)+90,0])
    elif nome=='lanca':
        for i in range(9): w=[.6,2,3.6,4.6,2.6,1.6,1.4,1.4,1.4][i]; a.cubo('raiz',[-w/2,-w/2,-22+i*4.4],[w,w,4.8],N if i<5 else R,[0,0,45],[0,0,0])
        b.cubo('raiz',[-4,-4,-18],[8,8,22],(40,8,14,14)); 
    elif nome=='clarao':
        for i in range(6): a.cubo('gira',[-1,-14-4*(i%2),-1],[2,28+8*(i%2),2],N,[60*i,40*i,30*i],[0,0,0])
        for i in range(3): b.cubo('gira',[-16,-16,-.05],[32,32,.1],lambda k,w,h:H if k in('north','south') else None,[[0,0,0],[0,90,0],[90,0,0]][i],[0,0,0])
    elif nome=='pena':
        for i in range(8): w=[.8,2,3,3.6,3.6,3,2,.8][i]; a.cubo('raiz',[-w/2,-.2,-8+i*2],[w,.4,2.2],N); 
        a.cubo('raiz',[-.25,-.3,-9],[.5,.6,20],F_); b.cubo('raiz',[-3,-.6,-9],[6,1.2,18],(40,8,14,14))
    elif nome=='mao':
        a.cubo('raiz',[-7,0,-7],[14,5,13],F_)
        for i in range(4): a.cubo('raiz',[-7+i*3.6,.6,-15-[0,3,2,-1][i]],[3.1,3.8,8+[0,3,2,-1][i]],F_); a.cubo('raiz',[-6.7+i*3.6,.3,-16-[0,3,2,-1][i]*1.0],[2.5,.4,8],N)
        a.cubo('raiz',[6.4,.6,-6],[8,3.6,3.4],F_,[0,35,0]); a.cubo('raiz',[-4,-.3,-4],[8,.5,7],N); b.cubo('raiz',[-10,-1,-18],[20,8,26],(40,8,14,14))
    elif nome=='raio':
        x=z=0
        for i in range(12):
            nx,nz=r.uniform(-6,6),r.uniform(-6,6); d=np.array([nx-x,16.,nz-z]); L=np.linalg.norm(d); d/=L; X_=np.cross(d,[0,0,1.]);X_/=np.linalg.norm(X_); R_=np.stack([X_,d,np.cross(X_,d)],1); m=[(x+nx)/2,i*16+8,(z+nz)/2]; w=2.4 if i%4 else 3.2
            a.cubo('raiz',[m[0]-w/2,m[1]-L/2,m[2]-w/2],[w,L,w],N,deul(R_),m); b.cubo('raiz',[m[0]-4,m[1]-L/2,m[2]-4],[8,L,8],(40,8,14,14),deul(R_),m); x,z=nx,nz
        a.lim=b.lim=(4,14)
    elif nome=='laje': a.cubo('gira',[-4,-4,-4],[8,8,8],F_); a.cubo('gira',[-2,-5,-3],[7,6,7],F_,[20,30,10]); b.cubo('gira',[-5,-5,-5],[10,10,10],(40,8,14,14))
    if not any(x['c'] for x in b.bones): b.cubo('raiz',[0,0,0],[.02,.02,.02],H)
    for g in(a,b): g.bones=[x for x in g.bones if x['c'] or x['n']=='raiz']
    return a,b
def _olha(c):
    d=np.array(c,float); d/=np.linalg.norm(d); up=np.array([0,1.,0]) if abs(d[1])<.98 else np.array([1.,0,0]); x=np.cross(up,d); x/=np.linalg.norm(x); return np.stack([x,np.cross(d,x),d],1)
def tex_fx(c1,c2,seed=0):
    r=np.random.default_rng(seed); T=np.zeros((128,128,4)); Y,X=np.mgrid[0:64,0:64]/63.; a,b=hx(c1),hx(c2); d=np.clip(np.hypot(X-.5,Y-.5)*2,0,1); n_=suave(64,64,r,9)
    br=np.minimum(255,a*.45+140)
    def put(x,y,rgb,al): T[y:y+64,x:x+64,:3]=rgb; T[y:y+64,x:x+64,3]=np.clip(al,0,1)*255
    m=np.clip(d*.9+n_*.4-.25,0,1)[...,None]; put(0,0,br*(1-m)+a*m,np.full((64,64),.04))
    put(64,0,a*(1-d[...,None])+b*d[...,None],np.clip((1-d)**1.5*.85,0,.8)); 
    f=(((X*3+Y*2)%1<.5)*.4+n_*.6)[...,None]; put(0,64,a*(1-f)+b*f,np.full((64,64),.30)); bord=(np.minimum(np.minimum(X,1-X),np.minimum(Y,1-Y))<.05); T[64:128,0:64][bord]=[*br,14]
    f=(np.sin(X*22+n_*7)*.5+.5)[...,None]; put(64,64,br*(1-f)+a*f,.10+.30*f[...,0]); T[122:128,2:8]=[2,2,4,255]
    return T.astype(np.uint8)
# ---------------------------------------------------------------- aura (malha em volta do corpo)
def aura(t):
    g=Geo(f'geometry.nja.aura{t}',64,64,(5,5)); g.bone('aura',[0,0,0]).bone('aura2',[0,0,0],'aura'); face=lambda k,w,h:(0,0,32,64) if k in('north','south') else None
    n_=[9,6,10,7][t]
    for c in range(2):
        for i in range(n_):
            an=i*2*math.pi/n_+c*.35; q=[9.5,11,10,11.5][t]-c*2.2; h=[34,25,38,20][t]+c*9-(i%3)*4; w=2*q*math.tan(math.pi/n_)*1.25; x,z=q*math.cos(an),q*math.sin(an)
            g.cubo('aura' if c==0 else 'aura2',[x-w/2,-1,z-.05],[w,h,.1],face,[-9 if t!=2 else 4,-math.degrees(an)+90,0],[x,0,z])
    return g
def tex_aura(c1,c2,t,seed=0):
    r=np.random.default_rng(seed); H,W=128,128; Y,X=np.mgrid[0:H,0:W]; a,b=hx(c1),hx(c2); n1=suave(H,W,r,[14,20,18,10][t]); n2=suave(H,W,r,6)
    # ladrilha na vertical para a rolagem
    f=Y/H; n1=n1*(1-f)+np.roll(n1,H//2,0)*f; u=(X%64)/64; borda=np.clip(1-np.abs(u-.5)*2.1,0,1)**.8
    if t==3: n1=((X//8+Y//8)%3==0)*.55+n2*.4
    if t==2: n1=np.sin((X+Y*2)*.098)*.3+.45+n2*.2
    al=np.clip((n1*1.25+n2*.35-.62)*1.9,0,1)*borda; m=np.clip(al*1.3,0,1)[...,None]
    T=np.zeros((H,W,4)); T[...,:3]=b*(1-m)+np.minimum(255,a*.8+50)*m; T[...,3]=al*118; return T.astype(np.uint8)
# ---------------------------------------------------------------- Cethyr, a Baleia das Auroras
def baleia():
    g=Geo('geometry.nja.baleia',128,128,(16,10)); g.bone('raiz',[0,20,0]); r=random.Random(9); k=lambda n_:am(n_)
    g.bone('cabeca',[0,20,-14],'raiz')
    for i,(w,h,z) in enumerate([(11,8,-38),(16,12,-33),(20,15,-28),(22,17,-22)]): g.cubo('cabeca',[-w/2,20-h*.45,z],[w,h,7],k('pano')); g.cubo('cabeca',[-w/2+.8,20-h*.45-1.2,z-.4],[w-1.6,h*.36,7],k('trim'))
    for i in range(7): g.cubo('cabeca',[-6.8+i*2.1,14.0,-37+abs(i-3)*1.4],[.9,2.4,19],k('faixa'))
    for s_ in(1,-1):
        g.cubo('cabeca',[s_*10.6-1,19,-24],[2,2.2,2.6],k('brilho')); g.cubo('cabeca',[s_*10.4-1.1,21.2,-24.6],[2.2,.8,3.8],k('pano2'),[0,0,-s_*12])
        # galhada de coral-aurora
        b=np.array([s_*6.,28.,-22.]); d=np.array([s_*.55,1.,.35])
        for j in range(6): L=5.2-j*.4; d/=np.linalg.norm(d); _tubo(g,'cabeca',b,d,L,2.2-j*.28,k('brilho' if j%2 else 'ouro')); b=b+d*L*.9; e=np.array([d[0]+s_*.9,d[1]*.5,d[2]-.8*(-1)**j]); _tubo(g,'cabeca',b,e/np.linalg.norm(e),4.6-j*.4,1.2-j*.1,k('brilho')); d=d+np.array([s_*.25,-.04,.42])
    pai='raiz'; tam=[(22,17),(23,18),(21,16),(18,13),(14,10),(10,7),(6.5,5)]
    for i,(w,h) in enumerate(tam):
        z=-15+i*8.4; n_=f'seg{i}'; g.bone(n_,[0,20,z],pai); pai=n_
        g.cubo(n_,[-w/2,20-h*.45,z],[w,h,9.6],k('pano')); g.cubo(n_,[-w/2+1,20-h*.45-1,z+.2],[w-2,h*.35,9.2],k('trim' if i<5 else 'pano')); g.cubo(n_,[-w*.3,20+h*.55-.6,z+.3],[w*.6,1.6,9],k('pano2'))
        for j in range(2): g.cubo(n_,[-1.1,20+h*.55+.6,z+1+j*4.4],[2.2,4.6-i*.42,2.4],k('brilho'),[-28,0,0])
        for s_ in(1,-1): g.cubo(n_,[s_*w/2-.35,19,z+2.6],[.7,1.5,4.4],k('brilho'))
    for s_,nm in((1,'nad_d'),(-1,'nad_e')):
        g.bone(nm,[s_*10,16,-9],'raiz'); p='%s2'%nm; g.bone(p,[s_*24,16,-6],nm)
        for i in range(7): L=11-i*.7; g.cubo(nm if i<4 else p,[s_*(11+i*4.2)-2.5,15.4-.1*i,-13+i*1.9],[5,1.8-.15*i,L],k('pano')); g.cubo(nm if i<4 else p,[s_*(11+i*4.2)-2.4,15.6,-13+i*1.9+L],[4.8,.5,5+i*.9],k('fio'))
    g.bone('cauda',[0,20,44],pai)
    for s_ in(1,-1):
        for i in range(7): g.cubo('cauda',[s_*(1.8+i*3.1)-1.8,19.6,43+i*1.6],[3.6,1.2,10-i*.7],k('pano')); g.cubo('cauda',[s_*(1.8+i*3.1)-1.7,19.9,52+i*1.1],[3.4,.5,8+i],k('fio'))
    return g
def _tubo(g,b,p,d,L,w,uv):
    ref=np.array([0,0,-1.]) if abs(d[2])<.92 else np.array([0,1.,0]); x=np.cross(d,ref);x/=np.linalg.norm(x); R=np.stack([x,d,np.cross(x,d)],1); c=p+d*L*.5; g.cubo(b,list(c-np.array([w,L*1.1,w])/2),[w,L*1.1,w],uv,deul(R),list(c))
def tex_baleia():
    T=tex_traje('kharun','#123a4c',5).copy(); r=np.random.default_rng(8); Y,X=np.mgrid[0:64,0:64]/63.
    def put(k,im,a): x,y=[v*2 for v in A[k]]; T[y:y+64,x:x+64,:3]=np.clip(im,0,255); T[y:y+64,x:x+64,3]=a
    n_=suave(64,64,r,18)[...,None]; im=hx('#0b2436')*(1-n_)+hx('#1c6a78')*n_; al=np.full((64,64),190.); 
    for _ in range(46): a,b=r.integers(0,64,2); im[a,b]=hx('#e8fff4'); al[a,b]=8
    put('pano',im,al); put('pano2',hx('#081a28')*(.7+n_*.7),255); put('trim',(hx('#e8d8c8')*(.75+.25*np.sin(X*40)[...,None])),225); put('brilho',rampa([hx('#7affc8'),hx('#c8a0ff'),hx('#ffb0c8')],Y),14); put('ouro',hx('#d8a88a')*(1.1-.4*Y[...,None]),210); put('fio',rampa([hx('#2a7a84'),hx('#8affd0'),hx('#d0a0ff')],Y),40); put('faixa',hx('#2a1c28')*np.ones((64,64,1)),255)
    return T
def capsula():
    g=Geo('geometry.nja.capsula',128,128,(4,4)); g.bone('raiz',[0,0,0]).bone('tampa',[0,14,0],'raiz').bone('gira',[0,20,0],'raiz')
    for i in range(8):
        an=i*math.pi/4
        for y,q,h,m in((0,9,2.4,'pedra'),(2.4,7,1.6,'ouro'),(4,5.4,7,'pano'),(11,6.6,1.6,'ouro'),(12.6,8,1.8,'pedra')): w=2*q*math.tan(math.pi/8); g.cubo('raiz',[-w/2,y,q-2],[w,h,2],am(m),[0,math.degrees(an),0],[0,y,0])
        g.cubo('raiz',[-.4,4.4,5.2],[.8,6.2,.6],am('brilho'),[0,math.degrees(an)+22.5,0],[0,4,0])
    g.cubo('raiz',[-6.6,13.2,-6.6],[13.2,.6,13.2],am('escuro'))
    for i in range(9): an=i*2*math.pi/9; g.cubo('raiz',[-1,14,6.2],[2,1.2,1.4],am('brilho'),[0,math.degrees(an),0],[0,14,0]); 
    for i in range(18): an=i*math.pi/9; g.cubo('gira',[9*math.cos(an)-1.6,20-.4,9*math.sin(an)-.4],[3.2,.8,.8],am('ouro' if i%3 else 'brilho'),[0,-math.degrees(an)+90,0])
    return g
def estilhaco():
    g=Geo('geometry.nja.estilhaco',64,64,(2,2)); g.bone('raiz',[0,0,0]).bone('gira',[0,8,0],'raiz')
    for i,(w,y,h) in enumerate([(1.2,1,2),(3,3,3),(4.4,6,4),(3.2,10,3),(1.6,13,3)]): g.cubo('gira',[-w/2,y,-w/3],[w,h,w*.66],E4['fac' if i%2 else 'nuc'],[0,0,6*(-1)**i])
    g.cubo('gira',[1.8,5,-.6],[1.4,4.6,1.2],E4['nuc'],[0,0,-22]); return g
