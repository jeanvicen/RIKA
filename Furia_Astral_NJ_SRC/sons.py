"""Sons 100% sintetizados (nada gravado, nada sampleado)."""
import numpy as np, subprocess, os
from concurrent.futures import ThreadPoolExecutor
SR=32000; R=np.random.default_rng(77)
def tt(d): return np.arange(int(SR*d))/SR
def env(t,a,d,p=1.): return np.clip(t/a,0,1)*np.clip((t[-1]-t)/d,0,1)**p
def ru(n): return R.uniform(-1,1,n)
def filt(x,lo,hi):
    F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(F*(1/(1+(lo/np.maximum(f,1))**4))*(1/(1+(f/hi)**4)),len(x))
def fase(f): return 2*np.pi*np.cumsum(f)/SR
def eco(x,d=.09,g=.45,n=6,cauda=.7):
    y=np.concatenate([x,np.zeros(int(SR*cauda))]); o=y.copy()
    for i in range(1,n+1): k=int(SR*d*i*(1+.07*i)); o[k:]+=y[:-k]*g**i
    return o
def grito(d,f0,f1,f2,form,rouco=.3,seed=0):
    t=tt(d); u=t/d; f=np.interp(u,[0,.18,.55,.9,1],[f0,f1,f2,f2*.97,f0*.8])*(1+.014*np.sin(2*np.pi*6.2*t)+.02*filt(ru(len(t)),1,9)*6)
    ph=fase(f); g=2*((ph/(2*np.pi))%1)-1; g=g*(1-rouco*.5*(np.sin(ph*.5)>0))+rouco*ru(len(t))*(.5+.5*np.sin(ph)); y=np.zeros_like(t); F=np.fft.rfft(g); fr=np.fft.rfftfreq(len(g),1/SR)
    H=sum(a/(1+((fr-c)/b)**2) for c,b,a in form)+.012; y=np.fft.irfft(F*H,len(g)); return np.tanh(y/np.abs(y).max()*2.6)*env(t,.07,.28,.7)
A_=[(780,90,1),(1240,120,.75),(2700,200,.38),(3600,300,.2)]; O_=[(500,80,1),(880,100,.6),(2500,220,.25)]
def estouro(d,g=60):
    t=tt(d); return np.tanh(2.4*(np.sin(fase(g*(1+4*np.exp(-t*16))))*np.exp(-t*3.2/d*1.4)+.8*filt(ru(len(t)),30,2600)*np.exp(-t*6/d)+.35*filt(ru(len(t)),2000,9000)*np.exp(-t*24)))
def feitos():
    S={}
    S['grito1']=eco(grito(1.7,170,300,360,A_,.25)); S['grito2']=eco(grito(2.7,150,330,430,A_,.38),n=8); S['grito3']=eco(grito(3.8,120,300,480,A_,.5)+.35*np.pad(grito(3.4,75,150,215,O_,.5),(int(SR*.4),0))[:int(SR*3.8)],n=9); S['kiai']=eco(grito(.42,230,380,300,A_,.3),n=3,cauda=.3)
    t=tt(3.2); f=70+190*(t/3.2)**2; S['carga']=(np.sin(fase(f))+.5*np.sin(fase(f*1.51))+.6*filt(ru(len(t)),200,3500)*(.4+.6*np.abs(np.sin(2*np.pi*(4+6*t/3.2)*t))))*env(t,1.2,.15)
    S['explosao']=eco(estouro(2.2,44),.12,.5,7,1.); S['impacto']=estouro(.55,78); S['disparo']=(lambda t:np.sin(fase(1500*np.exp(-t*9)+160))*np.exp(-t*8)+.5*filt(ru(len(t)),700,6000)*np.exp(-t*12))(tt(.5))
    t=tt(1.9); S['raio']=np.tanh(1.8*(np.sin(fase(96+14*np.sin(2*np.pi*13*t)))+.6*np.sin(fase(193+30*np.sin(2*np.pi*31*t)))+.7*filt(ru(len(t)),300,5200)))*env(t,.03,.55); S['corte']=filt(ru(int(SR*.38)),900,7800)*np.sin(np.pi*np.linspace(0,1,int(SR*.38))**.5)**2
    t=tt(.5); S['passo']=np.sin(fase(300+2300*(t/.5)**2))*np.exp(-((t-.13)/.08)**2)+.6*filt(ru(len(t)),2500,9000)*np.exp(-t*16); t=tt(1.5); S['apagar']=np.concatenate([(filt(ru(len(t)),120,1900)+.8*np.sin(fase(620-500*(t/1.5))))*(t/1.5)**2.6,np.zeros(int(SR*.12)),estouro(.5,38)*.5])
    t=tt(2.4); S['sino']=eco(sum(a*np.sin(2*np.pi*q*t)*np.exp(-t*k) for q,a,k in((523,1,1.6),(1318,.6,2.4),(1571,.45,3),(2637,.3,4),(784,.5,2)))); t=tt(1.6); S['cura']=eco(sum(np.sin(2*np.pi*q*t)*np.exp(-np.clip(t-i*.11,0,9)*4)*(t>i*.11) for i,q in enumerate((523,659,784,1047,1318,1568))),n=4)
    t=tt(1.8); S['trovao']=eco(np.tanh(3*(filt(ru(len(t)),35,900)*np.exp(-t*2.2)*(1+.8*np.sin(2*np.pi*7*t)**2)+filt(ru(len(t)),1800,9000)*np.exp(-t*20))),.15,.4,5); S['gelo']=eco(sum(np.sin(2*np.pi*q*t)*np.exp(-np.clip(t-s,0,9)*22)*(t>s) for t in[tt(.9)] for q,s in zip(R.uniform(2200,6200,14),R.uniform(0,.4,14))),n=3,cauda=.4)
    t=tt(5.6); f=np.interp(t,[0,.9,2.2,3.4,4.6,5.6],[92,148,118,236,176,84])*(1+.008*np.sin(2*np.pi*5*t)); S['baleia']=eco((np.sin(fase(f))+.55*np.sin(fase(f*2.01))+.22*np.sin(fase(f*3.02))+.12*filt(ru(len(t)),80,700))*env(t,.7,1.2),.31,.55,8,2.4)
    t=tt(1.1); S['ui']=np.sin(2*np.pi*740*t[:4200])*np.exp(-t[:4200]*28)+.6*np.sin(2*np.pi*1110*t[:4200])*np.exp(-t[:4200]*36); S['estilhaco']=eco(sum(np.sin(2*np.pi*q*t)*np.exp(-np.clip(t-i*.07,0,9)*7)*(t>i*.07) for i,q in enumerate((988,1480,1976,2960))),n=3)
    t=tt(1.0); b=lambda s,q:np.sin(fase(q*(1+1.2*np.exp(-np.clip(t-s,0,9)*30))))*np.exp(-np.clip(t-s,0,9)*13)*(t>s); S['pulso']=np.tanh(2*(b(0,52)+.7*b(.24,46))); S['tempo']=eco(sum((filt(ru(len(t)),2500,5000)*np.exp(-np.clip(t-s,0,9)*90)*(t>s)) for s in(0,.25,.45,.6,.7,.76))+np.sin(fase(500-430*t))*t*.4,n=4)
    t=tt(2.0); S['vento']=filt(ru(len(t)),260,1500)*env(t,.4,.6)*(.7+.3*np.sin(2*np.pi*2.2*t)); return S
def gravar(d):
    os.makedirs(d,exist_ok=True); S=feitos()
    def g(kv):
        k,x=kv; x=np.nan_to_num(x); x=(x/np.abs(x).max()*.88*32767).astype('<i2').tobytes(); subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','1','-i','-','-c:a','libvorbis','-q:a','3','-map_metadata','-1','-fflags','+bitexact','-flags:a','+bitexact',f'{d}/{k}.ogg'],input=x,check=True)
    with ThreadPoolExecutor(4) as e: list(e.map(g,S.items()))
    return list(S)
