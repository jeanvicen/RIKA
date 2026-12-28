"""24+ penteados feitos mecha a mecha. Cada mecha = cadeia de cubos afinando, com curvatura e gravidade."""
import numpy as np, math, random
from geo import Geo, deul
def n(v): v=np.array(v,float); return v/np.linalg.norm(v)
# atlas do cabelo 128x64: 0..63 fios (raiz em cima, ponta embaixo); 64..127 amostras 16x16
S={k:(64+16*(i%4),16*(i//4)) for i,k in enumerate(['metal','cristal','brilho','escuro','pele','osso','folha','tinta','asa','asa2','nucleo','anel'])}
class Cab:
    def __init__(s,id,seed=1):
        s.r=random.Random(seed); s.g=Geo('geometry.nja.cabelo_'+id,128,64,(5,5)); g=s.g
        g.bone('waist',[0,12,0]).bone('body',[0,24,0],'waist').bone('head',[0,24,0],'body')
        for b,p in dict(topo=[0,31,0],franja=[0,31,-4],direita=[4,29,0],esquerda=[-4,29,0],nuca=[0,28,4],cauda=[0,30,5]).items(): g.bone('cab_'+b,p,'head')
        g.bone('extra',[0,30,0],'head').bone('gira',[0,34,0],'head')
    def fio(s,a,b):
        col=s.r.randrange(4)*16
        def f(k,w,h):
            if k in('up','down'): return (col+4,a if k=='down' else a,3,2)
            w2=min(max(w*2.2,2),12); o=s.r.uniform(0,16-w2); c=col if k in('north','up') else (col+16)%64
            return (c+o,64-b,w2,b-a) if False else (c+o,b,w2,a-b)
        return f
    def touca(s,cor=None):
        c=cor or s.fio
        for o,t,a,b in [([-4.45,31.3,-4.45],[8.9,1.2,8.9],0,14),([-4.5,24.6,2.2],[9,7.2,2.4],2,26),([-4.5,27.6,-1.8],[.95,4.4,4.6],2,16),([3.55,27.6,-1.8],[.95,4.4,4.6],2,16),([-4.42,30.2,-4.5],[8.84,1.6,1.1],0,8)]:
            s.g.cubo('cab_topo' if o[1]>30 else 'cab_nuca' if o[2]>1 else 'head',o,t,s.fio(a,b))
    def mecha(s,b,p,d,L,w,e=None,curva=(0,0,0),segs=4,fim=.18,a0=0,a1=64,uv=None,bojo=1.12):
        """p=base d=direcao L=comprimento w=largura e=espessura; curva soma na direcao a cada segmento"""
        if uv is None and L>2.9: L*=1.2; w*=1.34; e=(e or w*.5)*1.12; segs+=1; fim=min(fim,.13)
        p=np.array(p,float);d=n(d);e=e or w*.62;l=L/segs
        for i in range(segs):
            f0=i/segs; k=(bojo if i==1 else 1)*(1-(1-fim)*((i/max(1,segs-1))**1.25)); ww,ee=w*k,e*k
            y=d; ref=np.array([0,0,-1.]) if abs(d[2])<.92 else np.array([0,1.,0]); x=n(np.cross(y,ref)); zz=np.cross(x,y); R=np.stack([x,y,zz],1)
            c=p+d*l*.5; h=l*1.16
            s.g.cubo(b,list(c-np.array([ww,h,ee])/2),[ww,h,ee],uv or s.fio(a0+(a1-a0)*f0,a0+(a1-a0)*(i+1)/segs),deul(R),list(c))
            p=p+d*l; d=n(d+np.array(curva)/segs)
    def par(s,b1,b2,p,d,*a,**k):
        c=k.pop('curva',(0,0,0)); s.mecha(b1,p,d,*a,curva=c,**k); s.mecha(b2,[-p[0],p[1],p[2]],[-d[0],d[1],d[2]],*a,curva=(-c[0],c[1],c[2]),**k)
    # blocos de construcao
    def franja(s,L=3.4,lado=1,nn=5,w=2.1,cai=-1.0,abre=.35):
        for i in range(nn):
            x=-3.6+7.2*i/(nn-1); f=abs(x-lado*2.4)/6
            s.mecha('cab_franja',[x,32.1,-4.3],[(-lado*.5+x*.09)*abre*2,cai*.35,-.55],L*(1.12-f*.35+s.r.uniform(-.08,.12)),w,1.1,curva=(-lado*abre,cai*1.6,.7),segs=3)
    def laterais(s,L=4.2,w=2.0,fora=.35,cai=-1):
        for z,k in[(-3.3,1.),(-1.2,.8),(1.2,.95)]:
            s.par('cab_direita','cab_esquerda',[4.1,30.6,z],[.75+fora,.1*cai,-.12],L*k,w,1.2,curva=(-fora*.8,cai*1.5,.1),segs=3)
    def costas(s,L=6,filas=3,w=2.5,sobe=.0,abre=.25,cai=-1.0):
        for f in range(filas):
            for i in range(4-f%2):
                x=-3.4+2.27*i+(f%2)*1.1
                s.mecha('cab_nuca',[x,31.6-f*2.3,4.0],[x*.1*abre*3,sobe+.1,1.],L*(1-.12*f)+s.r.uniform(-.4,.5),w,1.5,curva=(x*abre*.12,cai*1.5+sobe,-.25),segs=4)
    def topo(s,L=4.5,w=2.5,tras=.9,sobe=.7,lados=.12,filas=3,curva=(0,-.7,.4)):
        for f in range(filas):
            for i in range(4-f%2):
                x=-3.2+2.13*i+(f%2)*1.05; z=-3+2.7*f
                s.mecha('cab_topo',[x,32.1,z],[x*lados,sobe,tras],L+s.r.uniform(-.4,.6),w,1.6,curva=curva,segs=3)
def natural(c):
    # preto, volumoso, penteado de lado para tras, com cauda-cometa curta na nuca
    c.touca(); c.franja(4.0,1,5,2.1,-.9,.75); c.laterais(5.0,2.2,.3,-.9); c.topo(6.4,2.7,.9,.85,.2,3,(0,-.9,.5)); c.costas(6.4,3,2.6,.25,.45,-.8)
    c.mecha('cab_franja',[1.6,32.4,-3.6],[-.55,.75,-.5],6.4,2.2,1.4,curva=(-1.5,-1.9,.1),segs=5)
    for i in(-1,0,1): c.mecha('cab_cauda',[i*1.1,28.2,4.6],[i*.22,.1,1],6.2-abs(i)*1.2,2.0,1.5,curva=(i*.1,-1.7,-.1),segs=5)
    c.g.cubo('cab_cauda',[-1.6,27.2,4.6],[3.2,1.8,1.4],S['metal'])
def centelha(c):
    c.touca(); c.franja(3.6,1,5,2.0,-.6,.8); c.laterais(4,2,.6,-.5); c.costas(5.2,3,2.5,.5,.35,-.5)
    for i in range(7): x=-3.4+i*1.1; c.mecha('cab_topo',[x,32.2,-2.4+abs(i-2)*.9],[.55+x*.06,1,.35],5.6-abs(i-2)*.55,2.4,1.6,curva=(1.0,-.5,.5),segs=4)
    c.topo(4,2.4,1,.6,.15,2)
def engrenagem(c):
    c.touca(); c.laterais(3,2,.1); c.costas(3.6,2,2.4)
    for z in range(6):
        for x in(-1.3,0,1.3): c.mecha('cab_topo',[x,32,-4+z*1.6],[x*.1,1,-.35+z*.22],3.2+1.2*math.sin(z/5*3.14),1.7,1.7,segs=2,fim=.7)
    for s_ in(1,-1):
        for i in range(8):
            a=i*math.pi/4; o=[s_*4.9-.4,30+2.0*math.sin(a)-.5,2.0*math.cos(a)-.5]; c.g.cubo('extra',o,[.8,1.1,1.1],S['metal'],[math.degrees(-a),0,0])
        c.g.cubo('extra',[s_*4.9-.35,28.6,-1.4],[.7,2.8,2.8],S['metal']); c.g.cubo('extra',[s_*5.1-.35,29.4,-.6],[.7,1.2,1.2],S['brilho'])
def vento(c):
    c.touca(); c.franja(4.6,-1,6,1.7,-.4,1.1)
    for i in range(11):
        a=i/10; x=-3.6+7.2*a; c.mecha('cab_topo',[x,32.2,-2.5+3*math.sin(a*3.1)],[1.0,.55,.7],8.0-abs(i-5)*.35,2.0,1.1,curva=(1.6*math.sin(a*6),.9,-1.4),segs=6,fim=.12)
    c.costas(6.5,3,2.2,.35,.6,.1); c.laterais(4.5,1.7,.8,-.2)
def trancas(c):
    c.touca(); c.franja(3.2,1,5,1.8); c.topo(4.2,2.5,1,.35,.1,3,(0,-1.4,.2)); c.costas(5,2,2.6)
    for sx in(1,-1):
        for i in range(7):
            y=29-i*1.75; w=2.3-.12*i; c.g.cubo('cab_direita' if sx>0 else 'cab_esquerda',[sx*(4.9+.12*i)-w/2,y-1.6,-1.6-.12*i-w/2],[w,1.9,w],c.fio(8*i,8*i+9),[0,0,12*(-1)**i])
        for i in(2,5): c.g.cubo('cab_direita' if sx>0 else 'cab_esquerda',[sx*(4.9+.12*i)-1.35,28.6-i*1.75,-3.3],[2.7,.5,2.7],S['osso'])
        for k in range(4): c.mecha('extra',[sx*(3.6-.5*k),32.2,-1.4+k*.9],[sx*(.9-.2*k),.9,.1+.2*k],3.4+.4*k,1.7,.35,curva=(sx*.5,-.9,0),segs=3,uv=S['folha'])
def enxame(c):
    c.touca(); c.laterais(3.8,2,.3); c.costas(5.2,3,2.5); c.franja(3,1,4,2.2)
    r=c.r
    for i in range(20): # favos hexagonais de ambar brotando do topo
        a=i*2.4; q=.75*math.sqrt(i); x,z=q*math.cos(a),q*math.sin(a); h=4.8-q*.75+r.uniform(-.5,.6)
        c.mecha('cab_topo',[x*1.15,31.8,z*1.15],[x*.16,1,z*.16+.15],h,2.0,2.0,segs=2,fim=.82,uv=S['cristal'] if i%3==0 else None)
    for sx in(1,-1): c.mecha('extra',[sx*1.6,32.6,-3.6],[sx*.45,1,-.5],7.5,.6,.6,curva=(sx*.9,-.4,-.9),segs=6,uv=S['brilho'],fim=.8)
def onda(c):
    c.touca(); c.laterais(5,2.2,.3)
    for f in range(4):
        for i in range(5):
            x=-3.6+1.8*i; c.mecha('cab_topo' if f<2 else 'cab_nuca',[x,32.2-max(0,f-1)*2.2,-3.6+f*2.4],[.75,.9 if f<2 else .1,.25+.3*f],6.6-f*.3,2.4,1.5,curva=(1.7,-2.3,.2+.2*f),segs=5,fim=.25)
    for i in range(4): c.mecha('cab_franja',[-3+2*i,32.4,-4.1],[.8,.5,-.7],5.2,2.1,1.2,curva=(1.0,-2.6,.4),segs=4)
def cristal(c):
    c.touca(); c.franja(3.2,1,5,1.8); c.laterais(4,1.9,.2); c.costas(6.5,3,2.4,0,.2)
    for i in range(11): # tiara de gelo assimetrica
        a=math.pi*(-.12+1.24*i/10); h=[2.4,3.4,5,4.2,6.4,8.6,6.2,4.8,3.6,3,2.2][i]
        c.mecha('extra',[4.4*math.cos(a),31.6,-4.4*math.sin(a)*.9+.4],[math.cos(a)*.42,1,-math.sin(a)*.32],h,1.5,1.5,segs=2,fim=.3,uv=S['cristal'])
    c.topo(3.8,2.4,1,.3,.1,2)
def raio(c):
    c.touca(); c.franja(3.4,-1,5,1.8,-.8,.7); c.laterais(3.6,1.8,.7,-.3)
    for f in range(3):
        for i in range(4):
            x=-3+2*i; p=np.array([x,32.,-2.6+2.5*f]); sg=1 if (i+f)%2 else -1
            for k in range(3): # ziguezague
                d=n([sg*(.85 if k%2 else -.55)+x*.07,1,.35+.25*f]); L=2.9-k*.35; c.mecha('cab_topo',p,d,L,2.2-k*.55,1.3-k*.25,segs=1,a0=k*21,a1=k*21+21); p=p+d*L*.86
    c.costas(5,3,2.3,.5,.5,-.2)
def espectro(c):
    c.touca(); c.franja(5.6,1,6,1.7,-1.1,.2)
    for i in range(14): a=i/13; x=-3.9+7.8*a; c.mecha('cab_nuca',[x,31.4-(i%3)*1.4,3.6],[x*.08,.25,1],9.5-(i%3)*1.2,1.8,.8,curva=(.7*math.sin(i*1.9),.9-1.3*(i%2),0),segs=6,fim=.08)
    c.topo(5.5,2.2,1.1,.7,.1,3,(0,.4,0)); c.laterais(5.6,1.6,.2,-.8)
def placas(c):
    c.touca(lambda *a:None)
    for f in range(5):
        for i in range(3):
            x=(-1+i)*2.7; z=-3.6+f*1.9; h=2.3+1.5*math.sin(f/4*3.1)+(1.2 if i==1 else 0); c.g.cubo('cab_topo',[x-1.25,31.8,z-.8],[2.5,h,1.5],S['escuro'],[-18-9*f,0,-x*7],[x,31.8,z]); c.g.cubo('cab_topo',[x-.35,31.9,z-.95],[.7,h*.86,.35],S['brilho'],[-18-9*f,0,-x*7],[x,31.8,z])
    for sx in(1,-1): c.g.cubo('extra',[sx*4.7-.5,25.6,-3.2],[1,6,6],S['escuro']); c.mecha('extra',[sx*4.4,30.5,-2.4],[sx*1,.45,-.4],5.2,2.4,2.4,curva=(-sx*.9,2.2,-.5),segs=4,uv=S['escuro'],fim=.35)
    c.g.cubo('extra',[-4.7,24.8,3.7],[9.4,6.5,1.2],S['escuro']); c.g.cubo('extra',[-.4,25,4.7],[.8,6,.4],S['brilho'])
def tentaculos(c):
    c.touca(); c.franja(3,1,5,1.8)
    for i in range(15):
        a=math.pi*(-.18+1.36*i/14); x,z=4*math.cos(a),4*math.sin(a); c.mecha('cab_direita' if x>1.5 else 'cab_esquerda' if x<-1.5 else 'cab_nuca',[x,31.2-(i%2)*1.2,z],[math.cos(a)*.9,.25,math.sin(a)*.9],8.4+(i%3)*.7,1.9,1.7,curva=(-math.cos(a)*.7+.5*math.sin(i*2.),-2.4+1.4*(i%2),.3),segs=6,fim=.3)
    c.topo(4,2.4,.9,.4,.15,2,(0,-1.1,.2)); c.mecha('extra',[0,32.4,-3.2],[0,1,-.35],8.5,.7,.7,curva=(0,-1.2,-2.2),segs=7,uv=S['escuro'],fim=.8); c.g.cubo('extra',[-1,33.6,-11.4],[2,2,2],S['brilho'],[45,0,45])
def cauda(c):
    c.touca(); c.franja(4,1,5,2,-.7,.9); c.laterais(3.4,1.9,.3); c.topo(5,2.5,1.3,.45,.08,3,(0,.1,.3))
    for i in range(9): a=i*.7; q=1.5 if i else 0; c.mecha('cab_cauda',[q*math.cos(a),30.6+q*math.sin(a),4.4],[.10*math.cos(a),.35+.1*math.sin(a),1],15-(i%4)*1.7,2.3,2.0,curva=(.25*math.cos(a),-.75+.2*math.sin(a),.1),segs=7,fim=.1)
    c.g.cubo('cab_cauda',[-2.2,28.6,4.4],[4.4,4.4,1.5],S['metal'],[-20,0,45])
def juba(c):
    c.touca()
    for f in range(4):
        for i in range(9):
            a=math.pi*(-.22+1.44*i/8); x=4.1*math.cos(a); y=30.6-f*1.7+1.1*math.sin(a); z=-2.4+f*2.1
            c.mecha('cab_direita' if x>1.8 else 'cab_esquerda' if x<-1.8 else 'cab_topo',[x,max(y,25+f*.4) if math.sin(a)>.2 else 28-f*.9,z],[math.cos(a)*1.1,.55*math.sin(a)+.05,.35+.14*f],5.4+c.r.uniform(-.6,1),2.5,1.6,curva=(-math.cos(a)*.3,-.9,.6),segs=3)
    c.costas(8.5,3,2.8,.1,.4)
    for sx in(1,-1): c.mecha('extra',[sx*3.2,32,-2.6],[sx*1,.6,.3],8.4,2.0,2.0,curva=(-sx*.5,1.9,-2.0),segs=7,uv=S['osso'],fim=.22)
    c.franja(3,1,4,2.2,-.3,.4)
def cacos(c):
    c.touca(); c.laterais(4.2,2,.3)
    for i in range(26):
        a=c.r.uniform(0,6.28); q=c.r.uniform(.4,3.9); x,z=q*math.cos(a),q*math.sin(a)*.95; c.mecha('cab_topo',[x,31.8,z+.3],[x*.2,.85,z*.12+.55],c.r.uniform(4,7.2),c.r.uniform(1.4,2.6),.7,segs=2,fim=.12,uv=S['cristal'] if i%4==0 else None)
    for i in range(7): a=i*.9; c.g.cubo('gira',[7.4*math.cos(a)-.5,33+1.6*math.sin(i*2.1),7.4*math.sin(a)-.3],[1,2.6,.6],S['cristal'],[20*i,37*i,15])
    c.costas(5.5,3,2.2,0,.3); c.franja(3.4,-1,5,1.6)
def leque(c):
    c.touca()
    for i in range(13): a=math.pi*(-.02+1.04*i/12); c.mecha('cab_topo',[3.2*math.cos(a),31+1.2*math.sin(a),1.5],[math.cos(a)*1.05,.95*math.sin(a)+.12,.45],8.6+1.2*math.sin(a),2.5,.9,curva=(0,-.25,.5),segs=5,fim=.55,bojo=1.25)
    for i in range(13): a=math.pi*(-.02+1.04*i/12); c.g.cubo('extra',[11.0*math.cos(a)*1.05-.7,31+10.0*math.sin(a)*.98+.4,5.4],[1.4,1.4,.5],S['brilho'],[0,0,math.degrees(a)+45])
    c.franja(4,1,5,2,-.9,.5); c.costas(6.5,3,2.4); c.laterais(4.6,1.9,.2)
def coroa(c):
    c.touca(); c.franja(4.8,1,6,1.9,-1.1,.5); c.laterais(6,2,.15); c.topo(5.6,2.6,1.1,.3,.12,3,(0,-1.1,.2)); c.costas(9.5,3,2.6,0,.18)
    for i in range(24):
        a=i*math.pi/12; w=1.2+1.5*max(0,math.sin(a+.5)); c.g.cubo('gira',[6.2*math.cos(a)-w/2,31.5+6.2*math.sin(a)-w/2,6.3],[w,w+.6,.6],S['brilho'] if w>1.25 else S['escuro'],[0,0,math.degrees(a)])
    c.g.idx['gira']['p']=[0,31.5,6.5]
def duplo(c):
    # metade direita chama para cima, metade esquerda escorre: textura troca por lado (colunas 0-31 / 32-63)
    f0=c.fio
    def lado(k):
        def fio(a,b):
            base=(0 if k>0 else 32)+c.r.randrange(2)*16
            return lambda f,w,h:(base+c.r.uniform(0,6),b,min(max(w*2,2),9),a-b)
        return fio
    c.fio=lado(1); c.touca()
    for i in range(12): x=.5+(i%3)*1.5; z=-3+(i//3)*2.2; c.mecha('cab_topo',[x,32,z],[.35+x*.12,1,.25],7-(i%3)*.8,2.4,1.6,curva=(-.5,.2,.7),segs=4)
    for z in(-3,-.6,1.8): c.mecha('cab_direita',[4.1,30.4,z],[1,.5,.2],4.4,2.1,1.3,curva=(-.5,.9,.3),segs=3)
    c.fio=lado(-1); c.touca()
    for i in range(12): x=-.5-(i%3)*1.5; z=-3+(i//3)*2.2; c.mecha('cab_topo',[x,32,z],[-.7,.4,.5],6.8,2.4,1.4,curva=(-.4,-2.4,.3),segs=5)
    for z in(-3.2,-1,1.2): c.mecha('cab_esquerda',[-4.1,30.4,z],[-1,-.2,0],6.4,2.1,1.2,curva=(.8,-2,0),segs=4)
    for i in range(3): c.mecha('cab_franja',[-3.2+1.3*i,32,-4.3],[-.4,-.2,-.6],4.6,1.9,1.1,curva=(-.3,-1.6,.6),segs=3)
    c.fio=lado(1)
    for i in range(3): c.mecha('cab_franja',[.8+1.3*i,32,-4.2],[.3,.8,-.5],4.4,1.9,1.2,curva=(.3,-.8,-.1),segs=3)
    c.fio=f0; c.costas(6,3,2.5,.2,.4)
def pulsar(c):
    c.touca(); c.franja(3.6,1,5,2,-.8,.6); c.laterais(4.2,2,.4)
    for k in range(4): # aneis de mechas em ondas
        for i in range(9): a=i*2*math.pi/9+k*.35; q=3.9-k*1.0; c.mecha('cab_topo',[q*math.cos(a),31.8+k*.5,q*math.sin(a)+.3],[math.cos(a)*(1.1-.28*k),.45+.35*k,math.sin(a)*(1.1-.28*k)+.2],4.6+.5*k,2.0,1.3,curva=(-math.cos(a)*1.0,1.3,-math.sin(a)*1.0),segs=4)
    c.costas(6.4,3,2.4,0,.3)
    for i in range(16): a=i*math.pi/8; c.g.cubo('gira',[8*math.cos(a)-.9,33.6,8*math.sin(a)-.3],[1.8,.7 if i%2 else 1.7,.6],S['brilho'],[0,math.degrees(-a)+90,0])
def veu(c):
    c.touca(); c.franja(4.6,1,6,1.9,-.7,.7)
    for f in range(4):
        for i in range(6): x=-3.7+1.48*i; c.mecha('cab_topo' if f<2 else 'cab_nuca',[x,32.1-max(0,f-1)*2,-2.8+2.2*f],[x*.13+.3*math.sin(i*2+f),.95-.12*f,.45+.2*f],8.8-abs(i-2.5)*.6,2.1,1.0,curva=(.9*math.sin(i*1.7+f),1.0,-.5),segs=6,fim=.1)
    c.laterais(6,1.8,.5,.25)
    for i in range(9): c.g.cubo('gira',[6.5*math.cos(i*.7)-.35,29+(i*1.7)%9,6.5*math.sin(i*.7)-.35],[.7,.7,.7],S['brilho'],[45,45,0])
def explosao(c):
    c.touca()
    for i in range(46): # esfera de Fibonacci: mechas curtas e grossas em estouro
        y=1-1.45*i/45; q=math.sqrt(max(0,1-y*y)); a=i*2.39996; d=np.array([q*math.cos(a),y,q*math.sin(a)])
        if d[2]<-.35 and y<.42: continue
        c.mecha('cab_topo' if y>.45 else 'cab_nuca' if d[2]>.4 else 'cab_direita' if d[0]>0 else 'cab_esquerda',np.array([0,29.6,0])+d*np.array([4.1,3,4]),d+np.array([0,.12,.1]),4.6+2.2*(i%3)/2,2.6,2.0,segs=3,fim=.2,curva=(d[2]*.7,.3,-d[0]*.7))
    c.franja(3.2,1,5,2,.3,.9)
def acrecao(c):
    c.touca(); c.franja(4.4,-1,6,2,-1,.5); c.laterais(5.2,2,.2)
    for i in range(22): a=i*2*math.pi/11; q=3.4 if i<11 else 1.9; c.mecha('cab_topo',[q*math.cos(a),32,q*math.sin(a)],[-math.sin(a)*.9+math.cos(a)*.35,.55+.3*(i>=11),math.cos(a)*.9+math.sin(a)*.35],6.4,2.2,1.4,curva=(-math.cos(a)*1.5,.55,-math.sin(a)*1.5),segs=5)
    c.costas(8,3,2.6)
    for r_,t in((7.2,.5),(8.4,.35),(9.6,.25)):
        for i in range(20): a=i*math.pi/10; c.g.cubo('gira',[r_*math.cos(a)-1.2,33.4,r_*math.sin(a)-.55],[2.4,t,1.1],S['anel'] if r_>8 else S['brilho'],[0,math.degrees(-a)+90,0])
    c.g.idx['gira'].update(p=[0,33.5,0],rot=[14,0,-10])
def fitas(c):
    c.touca(); c.franja(4.2,1,6,1.9,-.8,.6); c.topo(5,2.6,1,.6,.12,3); c.laterais(4.4,2,.3)
    for i in range(8): sx=1 if i%2 else -1; k=i//2; c.mecha('cab_cauda',[sx*(1+k*.9),31-k*1.3,4.2],[sx*(.35+.25*k),.55-.2*k,1],17-1.6*k,2.5,.5,curva=(sx*.9,-1.0+.7*(k%2),.3*(-1)**k),segs=9,fim=.35)
    for i in range(7): a=math.pi*(.1+.8*i/6); h=[2.6,3.6,4.8,7,4.8,3.6,2.6][i]; c.mecha('extra',[4.6*math.cos(a),31.7,-4.6*math.sin(a)],[math.cos(a)*.4,1,-math.sin(a)*.35],h,1.1,.7,segs=2,fim=.25,uv=S['brilho'])
def quasar(c):
    c.touca(); c.franja(4,1,6,2,-.4,1.1)
    for i in range(30): a=i*2.4; q=.72*math.sqrt(i); x,z=q*math.cos(a),q*math.sin(a); c.mecha('cab_topo',[x,32,z+.3],[x*.17,1,z*.12+.45],10.4-q*1.0,2.4,1.7,curva=(-x*.22+.3*math.sin(i),.5,-.2-z*.12),segs=5,fim=.1)
    c.costas(8,3,2.6,.5,.45,-.3); c.laterais(5.4,2,.9,.1)
    for k in(0,1):
        for i in range(18): a=i*math.pi/9; c.g.cubo('gira',[8.6*math.cos(a)-1.3,31.5+(3 if k else -1)*math.sin(a),8.6*math.sin(a)-.3],[2.6,.45,.6],S['brilho' if k else 'anel'],[0,math.degrees(-a)+90,0])
def primordial(c):
    c.touca(); c.franja(5,1,6,1.9,-.8,.8); c.laterais(7,2,.35,-.4)
    for f in range(4):
        for i in range(6): x=-3.8+1.52*i; c.mecha('cab_topo' if f<2 else 'cab_nuca',[x,32.1-max(0,f-1)*2.1,-2.6+2.1*f],[x*.2,.85-.25*f,.55+.25*f],11.5-abs(i-2.5)*.8,2.4,1.2,curva=(x*.12+.5*math.sin(i+f),-.6+.9*(f<2),.4),segs=6,fim=.12)
    for i in range(6): sx=1 if i%2 else -1; k=i//2; c.mecha('cab_cauda',[sx*(1.2+k),29.5-k,4.4],[sx*(.6+.2*k),.4-.25*k,1],20-2*k,2.2,.5,curva=(sx*.4,-1.1,.6),segs=9,fim=.25)
    for i in range(12): a=i*math.pi/6; c.mecha('gira',[7*math.cos(a),35,7*math.sin(a)],[math.cos(a)*.5,1 if i%2 else -.6,math.sin(a)*.5],3 if i%2 else 1.8,1.2,.9,segs=2,uv=S['cristal'] if i%2 else S['brilho'],fim=.3)
def monolito(c):
    c.touca(); c.franja(3,1,7,1.6,-1.4,.05)
    for i in range(5): c.g.cubo('cab_topo',[-4.6+i*1.84,31.6,-4.4],[1.7,1.6+[.2,.9,1.6,.7,0][i],8.8],c.fio(0,20),[4,0,0])
    c.costas(4.6,3,2.7,-.1,.05); c.laterais(4,2.1,.02,-1.4)
    for i in range(6): a=i*math.pi/3+.3; h=[5.4,3.4,4.4,6.4,3.8,4.8][i]; c.g.cubo('gira',[6.4*math.cos(a)-.7,34.5-h/3,6.4*math.sin(a)-.7],[1.4,h,1.4],S['escuro'],[0,math.degrees(-a),0]); c.g.cubo('gira',[6.4*math.cos(a)-.8,35.2,6.4*math.sin(a)-.8],[1.6,.35,1.6],S['brilho'],[0,math.degrees(-a),0])
def _zel(c,pares):
    c.touca(); c.franja(4.4,1,6,1.9,-.9,.6); c.laterais(5.2,1.9,.2); c.topo(4.8,2.5,1,.45,.12,3,(0,-1.3,.2))
    for sx in(1,-1): c.mecha('cab_nuca',[sx*2.2,29,4],[sx*.35,-.1,1],11,2.6,1.8,curva=(-sx*.35,-2.2,-.5),segs=7,fim=.3)
    c.costas(5.5,2,2.5)
    g=c.g # lanterna-astrolabio atras da cabeca, sem aureola
    for i in range(16): a=i*math.pi/8; g.cubo('gira',[5.4*math.cos(a)-1.05,31+5.4*math.sin(a)-.3,7.2],[2.1,.6,.6],S['metal'],[0,0,math.degrees(a)+90])
    for i in range(8): a=i*math.pi/4; g.cubo('gira',[3*math.cos(a)-.25,31+3*math.sin(a)-1.2,7.3],[.5,2.4,.4],S['brilho'],[0,0,math.degrees(a)+90])
    g.idx['gira']['p']=[0,31,7.4]
    for k in range(pares): # asas de penas-cristal
        for sx,nm in((1,'asa_d'),(-1,'asa_e')):
            b=nm+str(k); g.bone(b,[sx*1.6,21-k*2.6,2.6],'body'); ang=.62-.55*k; L=[17,14,10.5][k]
            for i in range(9):
                f=i/8; r0=2+L*.62*f; px=sx*(1.6+r0*math.cos(ang)); py=21-k*2.6+r0*math.sin(ang); c.mecha(b,[px,py,2.8+f*1.2],[sx*(.35+.75*f)*math.cos(ang-.3),-1+f*(1.05+ang*.7),.18],(L*.58)*(.62+.6*f),2.3,.45,curva=(sx*.25,-.35,.1),segs=3,fim=.45,uv=S['asa' if i%2 else 'asa2'])
            c.mecha(b,[sx*1.6,21-k*2.6,2.6],[sx*math.cos(ang),math.sin(ang),.1],L*.72,1.7,1.3,segs=3,fim=.5,uv=S['metal'])
def zelador1(c): _zel(c,1)
def zelador2(c): _zel(c,2)
def zelador3(c): _zel(c,3)
def fazer(f,i):
    c=Cab(f['id'],i*7+3); globals()[f['estilo']](c); c.g.bones=[b for b in c.g.bones if b['c'] or b['n'] in('waist','body','head')]; return c.g
