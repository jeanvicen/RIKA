"""Geometria: cubos em espaco real (x+ = direita do personagem olhando para -Z), exportados p/ Bedrock (x espelhado)."""
import numpy as np, math
def rx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def eul(r): a=[math.radians(v) for v in r]; return rz(a[2])@ry(a[1])@rx(a[0])
def deul(R):
    y=math.asin(max(-1,min(1,-R[2,0])))
    if abs(R[2,0])<.99999: x=math.atan2(R[2,1],R[2,2]); z=math.atan2(R[1,0],R[0,0])
    else: x=math.atan2(-R[1,2],R[1,1]) ; z=0.
    return [math.degrees(v) for v in (x,y,z)]
NORM={'north':(0,0,-1),'south':(0,0,1),'east':(1,0,0),'west':(-1,0,0),'up':(0,1,0),'down':(0,-1,0)}
class Geo:
    def __init__(s,nome,tw=64,th=64,lim=(4,4)): s.nome=nome;s.tw=tw;s.th=th;s.bones=[];s.idx={};s.lim=lim
    def bone(s,n,piv,pai=None,rot=None):
        if n not in s.idx: s.idx[n]=dict(n=n,p=piv,pai=pai,rot=rot,c=[]); s.bones.append(s.idx[n])
        return s
    def cubo(s,b,o,t,uv,rot=None,piv=None):
        """o=canto min, t=tamanho, uv=funcao(face,w,h)->(u,v,du,dv) ou tupla (u,v) de amostra"""
        t=[max(.02,x) for x in t]; f={}
        for k in NORM:
            w,h=(t[0],t[1]) if k in('north','south') else (t[2],t[1]) if k in('east','west') else (t[0],t[2])
            r=uv(k,w,h) if callable(uv) else (uv[0],uv[1],min(w*2,16 if len(uv)<3 else uv[2]),min(h*2,16 if len(uv)<4 else uv[3]))
            if r: f[k]=r
        s.idx[b]['c'].append(dict(o=o,t=t,uv=f,rot=rot,piv=piv or [o[i]+t[i]/2 for i in range(3)]))
    def espelha(s,b,o,t,uv,rot=None,piv=None,b2=None):
        s.cubo(b,o,t,uv,rot,piv)
        s.cubo(b2 or b,[-o[0]-t[0],o[1],o[2]],t,uv,[rot[0],-rot[1],-rot[2]] if rot else None,[-piv[0],piv[1],piv[2]] if piv else None)
    def n(s): return sum(len(b['c']) for b in s.bones)
    def json(s):
        R=lambda v:[round(float(x),3)+0. for x in v]; bs=[]
        for b in s.bones:
            j=dict(name=b['n'],pivot=R([-b['p'][0],b['p'][1],b['p'][2]]))
            if b['pai']: j['parent']=b['pai']
            if b['rot']: j['rotation']=R([-b['rot'][0],-b['rot'][1],b['rot'][2]])
            if b['c']:
                j['cubes']=[]
                for c in b['c']:
                    q=dict(origin=R([-c['o'][0]-c['t'][0],c['o'][1],c['o'][2]]),size=R(c['t']))
                    if c['rot']: q['pivot']=R([-c['piv'][0],c['piv'][1],c['piv'][2]]); q['rotation']=R([-c['rot'][0],-c['rot'][1],c['rot'][2]])
                    q['uv']={k:dict(uv=R(v[:2]),uv_size=R(v[2:])) for k,v in c['uv'].items()}
                    j['cubes'].append(q)
            bs.append(j)
        return {'format_version':'1.12.0','minecraft:geometry':[{'description':dict(identifier=s.nome,texture_width=s.tw,texture_height=s.th,
            visible_bounds_width=s.lim[0],visible_bounds_height=s.lim[1],visible_bounds_offset=[0,s.lim[1]/2-.5,0]),'bones':bs}]}
    def quads(s,pose={}):
        """[(4 cantos, uv, normal)] ; pose: {osso:(rot,pos)}"""
        out=[];M={}
        def mat(n):
            if n in M: return M[n]
            b=s.idx.get(n)
            if not b: return np.eye(3),np.zeros(3)
            R0,T0=mat(b['pai']) if b['pai'] else (np.eye(3),np.zeros(3))
            r=np.array(b['rot'] or [0,0,0],float); p=np.zeros(3)
            if n in pose: r=r+np.array(pose[n][0]); p=np.array(pose[n][1])
            R=eul(r); pv=np.array(b['p'],float); T=pv-R@pv+p
            M[n]=(R0@R,R0@T+T0); return M[n]
        for b in s.bones:
            R0,T0=mat(b['n'])
            for c in b['c']:
                o=np.array(c['o'],float);t=np.array(c['t']);R=eul(c['rot']) if c['rot'] else np.eye(3);pv=np.array(c['piv'],float)
                a=o;d=o+t
                P={'north':[(d[0],d[1],a[2]),(a[0],d[1],a[2]),(a[0],a[1],a[2]),(d[0],a[1],a[2])],
                   'south':[(a[0],d[1],d[2]),(d[0],d[1],d[2]),(d[0],a[1],d[2]),(a[0],a[1],d[2])],
                   'east':[(d[0],d[1],d[2]),(d[0],d[1],a[2]),(d[0],a[1],a[2]),(d[0],a[1],d[2])],
                   'west':[(a[0],d[1],a[2]),(a[0],d[1],d[2]),(a[0],a[1],d[2]),(a[0],a[1],a[2])],
                   'up':[(a[0],d[1],a[2]),(d[0],d[1],a[2]),(d[0],d[1],d[2]),(a[0],d[1],d[2])],
                   'down':[(a[0],a[1],d[2]),(d[0],a[1],d[2]),(d[0],a[1],a[2]),(a[0],a[1],a[2])]}
                for k,uv in c['uv'].items():
                    q=[(R0@(R@(np.array(v)-pv)+pv)+T0) for v in P[k]]
                    out.append((q,uv,R0@R@np.array(NORM[k],float)))
        return out
def render(partes,W=256,H=256,yaw=25,pitch=8,centro=(0,28,0),escala=9,fundo=None,luz=(-.4,.8,-.6)):
    """partes=[(quads,tex RGBA uint8,(tw,th),modo)] modo: 'n' normal,'e' emissivo-alfa,'b' mistura."""
    img=np.zeros((H,W,4),np.float32); z=np.full((H,W),1e9,np.float32)
    if fundo is not None: img[...]=np.array(fundo,np.float32)
    V=rx(math.radians(-pitch))@ry(math.radians(yaw)); L=np.array(luz);L=L/np.linalg.norm(L); lista=[]
    for qs,tex,(tw,th),modo in partes:
        for q,uv,nm in qs: lista.append((q,uv,nm,tex,tw,th,modo))
    vis=[]
    for it in lista:
        P=np.array([V@(p-np.array(centro)) for p in it[0]]); vis.append((P,it))
    ordem=[v for v in vis if v[1][6]!='b']+sorted([v for v in vis if v[1][6]=='b'],key=lambda v:-v[0][:,2].mean())
    for P,(q,uv,nm,tex,tw,th,modo) in ordem:
        X=W/2-P[:,0]*escala; Y=H/2-P[:,1]*escala; Z=P[:,2]
        x0,x1=int(max(0,math.floor(X.min()))),int(min(W-1,math.ceil(X.max()))); y0,y1=int(max(0,math.floor(Y.min()))),int(min(H-1,math.ceil(Y.max())))
        if x1<x0 or y1<y0: continue
        e1=(X[1]-X[0],Y[1]-Y[0]);e2=(X[3]-X[0],Y[3]-Y[0]);D=e1[0]*e2[1]-e1[1]*e2[0]
        if abs(D)<1e-6: continue
        gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5-X[0],np.arange(y0,y1+1)+.5-Y[0])
        a=(gx*e2[1]-gy*e2[0])/D; b=(e1[0]*gy-e1[1]*gx)/D
        m=(a>=0)&(a<=1)&(b>=0)&(b<=1)
        if not m.any(): continue
        zz=Z[0]+a*(Z[1]-Z[0])+b*(Z[3]-Z[0]); sub=z[y0:y1+1,x0:x1+1]; m&=zz<sub+1e-4
        sx,sy=tex.shape[1]/tw,tex.shape[0]/th
        u=np.clip(((uv[0]+a*uv[2])*sx),0,tex.shape[1]-1).astype(int); v=np.clip(((uv[1]+b*uv[3])*sy),0,tex.shape[0]-1).astype(int)
        c=tex[v,u].astype(np.float32)/255; lum=.55+.45*max(0,float(nm@L)) if modo!='b' else 1.
        al=c[...,3]; m&=al>(0.02 if modo!='n' else .5)
        rgb=c[...,:3]*(lum if modo!='e' else (1-al+al*lum)[...,None]); dst=img[y0:y1+1,x0:x1+1]
        if modo=='b':
            A=al[...,None]; o=dst.copy(); n=np.empty_like(o); n[...,:3]=rgb*A+o[...,:3]*(1-A); n[...,3]=np.maximum(o[...,3],al); dst[m]=n[m]
        else: dst[m]=np.concatenate([rgb,np.ones_like(al)[...,None]],-1)[m]; sub[m]=zz[m]
    return (np.clip(img,0,1)*255).astype(np.uint8)
