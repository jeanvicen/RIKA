"""uniforme completo do Yuji: jaqueta escura de gola alta, capuz vermelho, botão dourado, calça e tênis vermelho"""
import json,re,numpy as np
from PIL import Image, ImageFilter
from base import RP
import marcas
R=RP+'/'
K=8; W,H=64,128; A=np.zeros((H*K,W*K,4)); rg=np.random.default_rng(7)
marcas.pinta(A,K,(20,6,10))
yy,xx=np.mgrid[0:16*K,0:16*K]/K
def ru(s):
    n=np.asarray(Image.fromarray((rg.random((16*K,16*K))*255).astype('uint8')).filter(ImageFilter.GaussianBlur(s)),float); return (n-n.mean())/(n.std()+1e-6)
T={}
def tile(n,cor,var=.03,dobra=0,extra=None):
    i=len(T); x,y=(i%4)*16,64+(i//4)*16; T[n]=(x,y)
    m=1+var*ru(1)+var*ru(5)
    if dobra: m=m*(1+dobra*np.sin(xx*1.7+1.8*np.sin(yy*.5))*(.5+yy/32))
    q=np.clip(np.array(cor)[None,None]*m[...,None],0,255)
    if extra is not None: q=extra(q)
    A[y*K:(y+16)*K,x*K:(x+16)*K,:3]=q; A[y*K:(y+16)*K,x*K:(x+16)*K,3]=255
def trama(q): return q*(1+.05*(((xx*K+yy*K)%4)<2))[...,None]
tile('jaq',(34,37,64),.035,.13,trama); tile('escuro',(19,20,36),.04,.05,trama); tile('verm',(186,28,34),.035,.15); tile('vermesc',(122,14,22),.04,.12)
tile('calca',(27,29,48),.035,.13,trama); tile('tenis',(200,32,36),.03,.03); tile('branco',(236,234,228),.02); tile('ouro',(226,178,70),.09)
tile('sola',(208,204,196),.03,0,lambda q:q*(1-.25*((xx%1.5)<.35))[...,None]); tile('fio',(240,226,216),.03)
Image.fromarray(np.clip(A,0,255).astype('uint8'),'RGBA').save(R+'textures/njsukuna/yuji.png',optimize=True)
def c(o,s,t,inf=0,rot=None,piv=None,ini=(0,0)):
    x,y=T[t]; w,h,d=s; f=lambda a,b:{'uv':[x+ini[0],y+ini[1]],'uv_size':[round(min(16-ini[0],max(a,.3)),3),round(min(16-ini[1],max(b,.3)),3)]}
    q={'origin':list(o),'size':list(s),'uv':{'north':f(w,h),'south':f(w,h),'east':f(d,h),'west':f(d,h),'up':f(w,d),'down':f(w,d)}}
    if inf: q['inflate']=inf
    if rot: q['rotation']=list(rot); q['pivot']=list(piv or [o[i]+s[i]/2 for i in range(3)])
    return q
corpo=[c((-4,12,-2),(8,12,4),'jaq',.45),c((-4,10.9,-2),(8,1.5,4),'jaq',.6,ini=(0,9)),c((-4,10.7,-2),(8,.35,4),'escuro',.66),
 c((-.18,11,-2.62),(.36,12.6,.2),'escuro'),c((-3.6,13.4,-2.6),(2.6,.35,.2),'escuro'),c((1,13.4,-2.6),(2.6,.35,.2),'escuro'),
 # gola alta aberta
 c((-3.3,22.4,-2.95),(2.6,2.2,.5),'escuro',0,(0,0,14)),c((.7,22.4,-2.95),(2.6,2.2,.5),'escuro',0,(0,0,-14)),
 # botão da escola, em espiral
 c((1.5,20.2,-2.78),(1.3,1.3,.3),'ouro',0,(0,0,45)),c((1.85,20.55,-2.9),(.6,.6,.2),'escuro',0,(0,0,45)),c((2.02,20.72,-3.0),(.26,.26,.2),'ouro',0,(0,0,45)),
 # capuz caindo na frente e nos ombros
 c((-2.8,21.4,-3.2),(1.9,3.3,.8),'verm',0,(0,0,26)),c((.9,21.4,-3.2),(1.9,3.3,.8),'verm',0,(0,0,-26)),
 c((-4.9,23.1,-2.6),(1.5,1.4,5.4),'verm',0,(0,0,18)),c((3.4,23.1,-2.6),(1.5,1.4,5.4),'verm',0,(0,0,-18))]
capuz=[c((-4.1,20.2,2.4),(8.2,4.3,1.9),'verm'),c((-3.4,18.9,2.4),(6.8,1.6,1.7),'verm',0,ini=(0,6)),c((-2.3,17.9,2.4),(4.6,1.2,1.3),'vermesc'),
 c((-4.4,23.2,2.2),(8.8,1.5,3.0),'verm',.05,(-10,0,0)),c((-3.2,23.6,3.0),(6.4,1.3,1.7),'vermesc',.02,(-10,0,0)),
 c((-4.6,21.4,2.0),(1.2,2.6,2.0),'verm',0,(0,0,10)),c((3.4,21.4,2.0),(1.2,2.6,2.0),'verm',0,(0,0,-10))]
fio=lambda x:[c((x,18.6,-3.3),(.28,3.4,.28),'fio'),c((x-.06,18.1,-3.36),(.4,.6,.4),'vermesc')]
def braco(x,e): return [c((x,15,-2),(4,9,4),'jaq',.5+e),c((x,14.7,-2),(4,1.1,4),'escuro',.6+e),c((x,14.1,-2),(4,.7,4),'verm',.42+e)]
def perna(x,e): return [c((x,3.9,-2),(4,8.3,4),'calca',.36+e),c((x,3.6,-2),(4,1,4),'escuro',.46+e),
 c((x,.6,-2.7),(4,2.0,4.8),'tenis',.34+e),c((x,2.4,-2),(4,1.1,4),'tenis',.32+e),c((x,.2,-2.85),(4,.25,5.1),'sola',.36+e),c((x+.5,.7,-3.2),(3,.95,.3),'branco',.1),
 *[c((x+.9,1.5+k*.42,-3.1+k*.14),(2.2,.2,.2),'branco') for k in range(3)],c((x+1.1,1,2.35),(1.8,1.2,.2),'branco')]
mk=marcas.caixas()
def geo(n,marcas):
    P={'waist':[0,12,0],'body':[0,24,0],'head':[0,24,0],'rightArm':[-5,22,0],'leftArm':[5,22,0],'rightLeg':[-1.9,12,0],'leftLeg':[1.9,12,0]}
    pai={'body':'waist','head':'body','rightArm':'body','leftArm':'body','rightLeg':'waist','leftLeg':'waist'}
    cb={'body':corpo,'rightArm':braco(-8,0),'leftArm':braco(4,0),'rightLeg':perna(-3.9,0),'leftLeg':perna(-.1,.01)}
    bones=[]
    for k,p in P.items():
        q={'name':k,'pivot':p}
        if k in pai: q['parent']=pai[k]
        cs=list(cb.get(k,[]))
        if marcas and k in('head','rightArm','leftArm'):
            o=dict(mk[k])
            if k!='head': o['inflate']=.3
            cs.append(o)
        if cs: q['cubes']=cs
        bones.append(q)
    bones+=[{'name':'capuz','parent':'body','pivot':[0,24,2.2],'cubes':capuz},{'name':'fio_d','parent':'body','pivot':[-1.5,22,-3],'cubes':fio(-1.65)},{'name':'fio_e','parent':'body','pivot':[1.5,22,-3],'cubes':fio(1.35)}]
    return {'description':{'identifier':f'geometry.njsukuna.{n}','texture_width':W,'texture_height':H,'visible_bounds_width':5,'visible_bounds_height':4,'visible_bounds_offset':[0,1.5,0]},'bones':bones}
for n,k in(('yuji',False),('yujim',True)): json.dump({'format_version':'1.12.0','minecraft:geometry':[geo(n,k)]},open(R+f'models/entity/{n}.geo.json','w'),separators=(',',':'))
an='math.clamp(q.modified_move_speed,0,1)'; vs='math.clamp(q.vertical_speed*3,-22,30)'
bal=lambda f:[f"math.max(-8,-{an}*20+{vs}*0.8)+math.sin(q.life_time*{f})*2",0,f"math.cos(q.life_time*{f-17})*2+math.sin(q.modified_distance_moved*38)*{an}*9"]
json.dump({'format_version':'1.8.0','animations':{'animation.njsukuna.yuji_pano':{'loop':True,'bones':{
 'capuz':{'rotation':[f"{an}*(9+math.sin(q.life_time*620)*4)-math.min(0,{vs})*0.9+math.sin(q.life_time*80)*0.8",0,f"math.sin(q.modified_distance_moved*38)*{an}*3"]},
 'fio_d':{'rotation':bal(95)},'fio_e':{'rotation':bal(110)}}}}},open(R+'animations/yuji.animation.json','w'),indent=1)
