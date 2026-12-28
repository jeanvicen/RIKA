import numpy as np
from cabelos import S
def hx(h): return np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def mix(a,b,t): return a*(1-t)+b*t
def rampa(cs,t):
    t=np.clip(t,0,1)*(len(cs)-1); i=np.minimum(t.astype(int),len(cs)-2); f=(t-i)[...,None]; C=np.array(cs); return C[i]*(1-f)+C[i+1]*f
def cabelo(f,seed=0):
    r=np.random.default_rng(seed); T=np.zeros((128,256,4)); H,W=128,128 # 2x
    cs=[hx(x) for x in f['cab']]; y=np.linspace(0,1,H)[:,None]*np.ones((1,W))
    col=(np.arange(W)//32); jit=np.repeat(r.uniform(-.09,.09,W//2),2)[None,:]; fio=np.repeat(r.uniform(.80,1.14,W//2),2)[None,:]
    base=rampa(cs,y**1.05+jit); sombra=np.array([1.06,.95,.86,.98])[col][None,:]; lx=(np.arange(W)%32)/32; bordo=1-.20*(np.abs(lx*2-1)**3)[None,:]
    img=base*(fio*sombra*bordo)[...,None]
    faixa=np.exp(-((y-.30-.03*np.sin(np.arange(W)*.35)[None,:])/.055)**2); img+= (np.maximum(cs[2],90)*.62+18)*faixa[...,None]*(fio>1.0)[...,None]
    base_on=f['id'] in('base',); A=np.where(y>.5,1-(y-.5)*1.5,1.)
    if base_on: A=np.ones_like(y)
    if f['estilo'] in('veu','primordial','acrecao','quasar','pulsar'):
        for _ in range(150 if f['estilo']!='pulsar' else 60):
            a,b=r.integers(2,H),r.integers(0,W); img[a,b]=255 if r.random()<.5 else hx(f['aura'][0]); A[a,b]=.05
    if f['estilo']=='duplo': # duas linhagens
        o=rampa([hx('#2e0a06'),hx('#c8481c'),hx('#ffd0a0')],y**1.05+jit)*(fio*sombra*bordo)[...,None]; img[:,64:]=rampa([hx('#06202e'),hx('#1f86a8'),hx('#c0f4ff')],y**1.05+jit)[:,64:]*(fio*sombra*bordo)[:,64:,None]; img[:,:64]=o[:,:64]
    if f['estilo']=='primordial':
        arco=rampa([hx(x) for x in('#ff90c8','#ffd890','#90ffd0','#90b8ff','#d090ff')],(np.arange(W)/W)[None,:]*np.ones((H,1))); img=mix(img,arco,(np.clip(y-.35,0,1)*1.1)[...,None])
    if f['estilo']=='leque':
        arco=rampa([hx(x) for x in('#5ac8ff','#c05ab0','#ffe28a')],(np.arange(W)%64/64)[None,:]*np.ones((H,1))); img=mix(img,arco*fio[...,None],.5)
    if f['estilo']=='fitas': img=mix(img,rampa([hx('#2ad09a'),hx('#4ac0ff'),hx('#c88aff')],y),(y*.75)[...,None])
    T[:H,:W,:3]=img; T[:H,:W,3]=np.clip(A,.05,1)*255
    a1,a2=hx(f['aura'][0]),hx(f['aura'][1])
    def am(k,c1,c2,alfa,modo):
        x,y0=S[k]; x*=2; y0*=2; g=np.mgrid[0:32,0:32]; t=(g[0]/31)
        if modo=='faceta': m=((g[0]+g[1])%14<7)*.35+t*.5
        elif modo=='liso': m=t
        elif modo=='pena': m=t*.8+.2*(np.abs(g[1]-16)<2)
        elif modo=='rachado': m=(r.random((32,32))*.35)
        else: m=(np.sin(g[1]*.9)*.5+.5)*.35+t*.4
        T[y0:y0+32,x:x+32,:3]=c1*(1-m[...,None])+c2*m[...,None]; T[y0:y0+32,x:x+32,3]=alfa*255
        T[y0,x:x+32,:3]=np.minimum(255,T[y0,x:x+32,:3]*1.35+12)
    am('metal',mix(hx('#c9b89a'),cs[2],.25),hx('#4a4038'),1,'riscado'); am('cristal',np.minimum(255,a1*.6+110),mix(a1,cs[1],.6),.35,'faceta'); am('brilho',np.minimum(255,a1*.55+115),a1,.05,'liso')
    am('escuro',cs[0]*.7+34,cs[0]*.6+10,1,'rachado'); am('pele',hx('#c08a68'),hx('#8a5a40'),1,'liso'); am('osso',hx('#efe4cc'),hx('#8f7a5c'),1,'riscado'); am('folha',hx('#b8d060'),hx('#3f5c22'),.8,'pena'); am('tinta',cs[1],cs[0],1,'liso')
    am('asa',np.minimum(255,a1*.5+125),mix(a1,a2,.55),.25,'pena'); am('asa2',np.minimum(255,a1*.4+150),mix(a1,a2,.25),.18,'pena'); am('nucleo',np.array([255.]*3),a1,.04,'liso'); am('anel',a1,a2,.12,'riscado')
    if f['estilo']=='placas': # magma nas frestas
        x,y0=[v*2 for v in S['escuro']]; T[y0:y0+32,x:x+32,:3]=np.repeat(np.repeat(r.uniform(38,92,(8,8,1)),4,0),4,1)*np.array([1,1.02,1.08])
    return np.clip(T,0,255).astype(np.uint8)
def suave(h,w,r,cel):
    g=r.random((h//cel+2,w//cel+2)); y,x=np.mgrid[0:h,0:w]/cel; i,j=y.astype(int),x.astype(int); a,b=y-i,x-j; a=a*a*(3-2*a); b=b*b*(3-2*b)
    return g[i,j]*(1-a)*(1-b)+g[i+1,j]*a*(1-b)+g[i,j+1]*(1-a)*b+g[i+1,j+1]*a*b
