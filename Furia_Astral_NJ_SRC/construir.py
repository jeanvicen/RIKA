"""python3 construir.py  -> gera Furia_Astral_NJ_BP, Furia_Astral_NJ_RP e o .mcaddon"""
import os,sys,json,shutil,zipfile,math,numpy as np
os.environ.setdefault('OMP_NUM_THREADS','1')
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageDraw,ImageFilter
import catalogo as C,cabelos,pintura,modelos as M,geo,animacoes as AN,interface,sons
AQ=os.path.dirname(os.path.abspath(__file__)); RZ=os.path.dirname(AQ); BP=RZ+'/Furia_Astral_NJ_BP'; RP=RZ+'/Furia_Astral_NJ_RP'
V=[1,0,0]; ENG=[1,26,60]; U=dict(bp='b3a5c0de-6c0f-4d2b-9a51-0f6d1ea57a01',bpd='b3a5c0de-6c0f-4d2b-9a51-0f6d1ea57a02',bps='b3a5c0de-6c0f-4d2b-9a51-0f6d1ea57a03',rp='b3a5c0de-6c0f-4d2b-9a51-0f6d1ea57a04',rpr='b3a5c0de-6c0f-4d2b-9a51-0f6d1ea57a05')
def J(p,o):
    os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w',encoding='utf8').write(json.dumps(o,ensure_ascii=False,separators=(',',':')))
def P(p,a): os.makedirs(os.path.dirname(p),exist_ok=True); (a if isinstance(a,Image.Image) else Image.fromarray(a)).save(p,optimize=True)
itex={}
def item(id,nome,icone,comp={},cat='none',maxs=1):
    d=dict(identifier=f'nja:{id}',menu_category=dict(category=cat))
    J(f'{BP}/items/{id}.json',{'format_version':'1.21.90','minecraft:item':dict(description=d,components={'minecraft:icon':icone,'minecraft:display_name':dict(value=nome),'minecraft:max_stack_size':maxs,**comp})})
def veste(slot,prot): return {'minecraft:wearable':dict(slot=f'slot.armor.{slot}',protection=prot),'minecraft:glint':False}
def anexo(id,mats,texs,geos,rcs,anims,parent):
    J(f'{RP}/attachables/{id}.json',{'format_version':'1.10.0','minecraft:attachable':dict(description=dict(identifier=f'nja:{id}',materials=mats,textures=texs,geometry=geos,animations=anims,scripts=dict(parent_setup=parent,animate=list(anims)),render_controllers=rcs))})
def forma(a):
    i,f=a; id=f['id']; g=cabelos.fazer(f,i); t=pintura.cabelo(f,i); J(f'{RP}/models/entity/cabelo_{id}.geo.json',g.json()); P(f'{RP}/textures/nja/cabelo/{id}.png',t)
    ta=M.tex_aura(*f['aura'],f['tipo'],i); P(f'{RP}/textures/nja/aura/{id}.png',ta); P(f'{RP}/textures/nja/fx/{i}.png',M.tex_fx(*f['aura'],i))
    # retrato
    cp=M.corpo(); tc=M.tex_corpo(C.TONS[1][1],f['aura'][1]); raca='kharun' if i<25 else 'vazio' if i==25 else 'celeste'; tr=M.tex_traje(raca,C.CORES_TRAJE[0][2] if i<25 else '#148a8c' if i==25 else '#d8d0c0')
    r=geo.render([(cp.quads(),tc,(64,64),'n'),(M.traje(raca,'peito').quads(),tr,(128,128),'e'),(g.quads(),t,(128,64),'e')],256,256,yaw=24,pitch=6,centro=(0,29,0),escala=9.4)
    im=Image.fromarray(r); halo=Image.new('RGBA',(256,256),(0,0,0,0)); d=ImageDraw.Draw(halo); k=tuple(int(v) for v in pintura.hx(f['aura'][0])); d.ellipse((34,30,222,218),fill=(*k,120)); halo=halo.filter(ImageFilter.GaussianBlur(22)); halo.alpha_composite(im); P(f'{RP}/textures/ui/nja/forma/{id}.png',halo.resize((96,96),Image.LANCZOS))
    ossos=[b['n'] for b in g.bones]; an=AN.cabelo(f['tipo'],ossos)
    if f['estilo'] in('coroa','zelador1','zelador2','zelador3'): AN.giro_z(an)
    return id,an,g.n()
ARQ_FX=dict(combo='clarao',raio='feixe',cratera='anel',rajada='esfera',investida='lanca',corte='corte',chuva='lanca',mao='mao',vortice='vortice',espinhos='espinho',dreno='vortice',domo='domo',orbita='esfera',prisao='prisao',lanca='lanca',onda='corte',nova='clarao',tempestade='raio',corrente='raio',clones='clarao',pulso='anel',meteoro='meteoro',passo='pilar',concentrar='pilar',sentir='anel',restaurar='laje',parar='anel')
def icone(a):
    id,arq,ci,seed=a; f=C.TODAS[ci]; t=M.tex_fx(*f['aura'],ci); W=128; S=Image.new('RGBA',(W,W),(0,0,0,0)); n=ARQ_FX.get(arq); rs=np.random.default_rng(seed)
    def obj(nm,esc,cen,yaw,pt,ex=1): g1,g2=M.fx(nm); return Image.fromarray(geo.render([(g1.quads(),t,(64,64),'e'),(g2.quads(),t,(64,64),'b')],W,W,yaw=yaw,pitch=pt,centro=cen,escala=esc))
    k1,k2=[tuple(int(v) for v in pintura.hx(c)) for c in f['aura']]
    if n:
        esc,cen=dict(esfera=(4.6,(0,0,0)),feixe=(4,(0,0,-8)),corte=(3.4,(0,0,0)),anel=(3.1,(0,0,0)),espinho=(3.9,(0,12,0)),meteoro=(2.7,(0,0,6)),domo=(3.2,(0,7,0)),vortice=(2.9,(0,0,0)),pilar=(5,(0,8,0)),prisao=(3.6,(0,13,0)),lanca=(2.9,(0,0,0)),clarao=(3.1,(0,0,0)),mao=(3.6,(0,2,-3)),raio=(.62,(0,96,0)),laje=(7,(0,0,0)))[n]
        multi={'rajada':3,'chuva':3,'orbita':4,'meteoro':1,'clones':1}.get(arq,1); y0=[35,-40,65,140,20,-70][seed%6]
        for q in range(multi): o=obj(n,esc*(1 if multi==1 else .55),cen,y0+q*25,[28,18,40][seed%3]); S.alpha_composite(o if multi==1 else Image.fromarray(np.roll(np.array(o),(int(26*math.cos(q*2.1+seed)),int(28*math.sin(q*2.1+seed))),(0,1))))
    else:
        d=ImageDraw.Draw(S); c=64; L=(*k1,255); B=(255,255,255,255); D=(*k2,255)
        if arq in('v_apagar','v_todos','v_banir','v_metade'):
            for q in range(64):
                a_,b_=rs.integers(0,8,2); 
                if (a_-3.5)**2+(b_-3.5)**2<14 and a_+b_*.6+rs.uniform(-2,2)<6.5: d.rectangle((14+a_*13,14+b_*13,25+a_*13,25+b_*13),fill=[L,B,D][q%3])
            if arq=='v_banir': d.polygon([(70,64),(100,38),(100,90)],fill=B)
            if arq=='v_metade': d.line((20,108,108,20),fill=B,width=7)
            if arq=='v_todos': d.ellipse((8,8,120,120),outline=L,width=6)
        elif arq in('v_esfera','v_linha','v_fim'):
            d.ellipse((18,18,110,110),fill=(4,6,8,255),outline=L,width=7)
            if arq=='v_linha': d.rectangle((0,54,128,74),fill=B)
            if arq=='v_fim': [d.arc((4+q*9,4+q*9,124-q*9,124-q*9),q*50,q*50+230,fill=B if q%2 else L,width=5) for q in range(5)]
        elif arq=='v_leveza': [d.polygon([(30+q*26,90-q*22),(48+q*26,60-q*22),(66+q*26-8,90-q*22)],fill=[L,B,L][q]) for q in range(3)]
        elif arq=='v_decreto': d.pieslice((20,20,108,108),90,270,fill=L); d.pieslice((20,20,108,108),270,450,fill=(12,18,40,255),outline=B,width=4)
        elif arq=='v_selo': d.polygon([(64,8),(112,36),(112,92),(64,120),(16,92),(16,36)],outline=L,width=8); d.polygon([(64,38),(86,64),(64,90),(42,64)],fill=B)
        elif arq=='c_rebobinar': d.arc((20,20,108,108),-60,230,fill=L,width=12); d.polygon([(20,30),(62,18),(50,58)],fill=B)
        elif arq=='c_curar': [d.ellipse((64+26*math.cos(q*1.2566-1.57)-20,64+26*math.sin(q*1.2566-1.57)-20,64+26*math.cos(q*1.2566-1.57)+20,64+26*math.sin(q*1.2566-1.57)+20),fill=L) for q in range(5)]; d.ellipse((50,50,78,78),fill=B)
        elif arq=='c_purificar': d.polygon([(64,10),(98,72),(64,118),(30,72)],fill=L); d.polygon([(64,40),(80,74),(64,96),(50,74)],fill=B)
        elif arq=='c_viagem': d.ellipse((38,12,90,116),outline=L,width=9); d.ellipse((52,34,76,94),fill=B)
        elif arq=='c_treino': [d.rectangle((18+q*26,96-q*24,38+q*26,112),fill=[L,L,L,B][q]) for q in range(4)]
        elif arq=='c_segunda': d.ellipse((14,40,62,88),outline=L,width=10); d.ellipse((60,40,108,88),outline=B,width=10)
        elif arq=='c_colheita': d.line((64,116,64,30),fill=D,width=8); [d.ellipse((64+s*(6+q%2*4)-(28 if s<0 else 0),30+q*20,64+s*(6+q%2*4)+(28 if s>0 else 0),48+q*20),fill=L if q%2 else B) for q in range(3) for s in(1,-1)]
    s=S.resize((52,52),Image.LANCZOS); al=s.split()[3].filter(ImageFilter.MaxFilter(3)); o=Image.new('RGBA',(52,52),(10,8,14,0)); o.putalpha(al.point(lambda v:min(255,v*2) if v>40 else 0)); o.alpha_composite(s); P(f'{RP}/textures/ui/nja/poder/{id}.png',o); return id
def ui_texturas():
    N=428; Y,X=np.mgrid[0:N,0:N]-N/2+.5; q=np.hypot(X,Y); an=np.arctan2(Y,X); T=np.zeros((N,N,4)); f=np.clip((q-66)/140,0,1)[...,None]; T[...,:3]=np.array([30,16,22])*(1-f)+np.array([10,9,18])*f; T[...,3]=np.where((q<206)&(q>62),205,0)
    for r0,w,c in((204,3,(224,150,96)),(196,1.2,(120,60,44)),(66,2.5,(224,150,96)),(101,.8,(90,48,44))): m=np.abs(q-r0)<w; T[m]=[*c,235]
    k=(an/(math.pi/4)+.5)%1; m=(np.abs(k-.0)<.006*200/np.maximum(q,1))&(q>104)&(q<194); T[m]=[96,54,48,170]
    for i in range(72):
        a=i*math.pi/36; L=10 if i%9==0 else 5; d=X*math.cos(a)+Y*math.sin(a); e=-X*math.sin(a)+Y*math.cos(a); T[(np.abs(e)<1)&(d>192-L)&(d<194)]=[224,150,96,200]
    P(f'{RP}/textures/ui/nja/roda.png',T.astype(np.uint8))
    def circ(n,c1,c2,b):
        S=168; Y,X=np.mgrid[0:S,0:S]-S/2+.5; q=np.hypot(X,Y)/(S/2); T=np.zeros((S,S,4)); T[...,:3]=np.array(c1)*(1-q[...,None].clip(0,1))+np.array(c2)*q[...,None].clip(0,1); T[...,3]=np.where(q<.9,235,0); m=(q>.86)&(q<.97); T[m]=[*b,255]; Image.fromarray(T.astype(np.uint8)).resize((84,84),Image.LANCZOS).save(f'{RP}/textures/ui/nja/{n}.png')
    circ('vaga',(52,34,44),(20,16,26),(150,92,66)); circ('vaga_h',(130,58,34),(60,26,24),(255,206,150)); circ('centro',(84,30,24),(28,14,20),(230,152,98)); circ('centro_h',(170,62,34),(80,26,22),(255,226,184))
    def pol(n,w,h,pts,c,b): im=Image.new('RGBA',(w*4,h*4),(0,0,0,0)); d=ImageDraw.Draw(im); s=[(x*4,y*4) for x,y in pts]; d.polygon(s,fill=(*c,235)); d.line(s+[s[0],s[1]],fill=(*b,255),width=9,joint='curve'); return im.resize((w*2,h*2),Image.LANCZOS)
    for h,c,b in(('',(44,24,28),(206,134,88)),('_h',(150,64,34),(255,222,176))):
        s=pol('s',30,44,[(4,4),(13,4),(26,22),(13,40),(4,40),(15,22)],c,b); P(f'{RP}/textures/ui/nja/seta_d{h}.png',s); P(f'{RP}/textures/ui/nja/seta_e{h}.png',s.transpose(Image.FLIP_LEFT_RIGHT)); P(f'{RP}/textures/ui/nja/aba{h}.png',pol('a',50,34,[(8,2),(42,2),(48,17),(42,32),(8,32),(2,17)],c,b)); 
        x=pol('x',18,18,[(5,1),(13,1),(17,5),(17,13),(13,17),(5,17),(1,13),(1,5)],c,b); d=ImageDraw.Draw(x); d.line((11,11,25,25),fill=(255,236,214,255),width=4); d.line((25,11,11,25),fill=(255,236,214,255),width=4); P(f'{RP}/textures/ui/nja/fechar{h}.png',x); P(f'{RP}/textures/ui/nja/carta{h}.png',pol('c',96,166,[(8,2),(88,2),(94,8),(94,158),(88,164),(8,164),(2,158),(2,8)],tuple(int(v*.62) for v in c),b))
def corpo_inteiro(a):
    n,i,raca,cor,tom,W,H,esc,cen,ang=a; f=C.TODAS[i]; p=[(M.corpo().quads(),M.tex_corpo(C.TONS[tom][1],f['aura'][1]),(64,64),'n')]+[(M.traje(raca,k).quads(),M.tex_traje(raca,cor),(128,128),'e') for k in('peito','perna','bota')]+[(cabelos.fazer(f,i).quads(),pintura.cabelo(f,i),(128,64),'e')]
    P(n,Image.fromarray(geo.render(p,W*2,H*2,yaw=ang,pitch=6,centro=cen,escala=esc*2)).resize((W,H),Image.LANCZOS))
def peca_icone(a):
    raca,k,cn,cor=a; g=M.traje(raca,k); cen,e={'peito':((0,18,0),3.3),'perna':((0,6,0),4.2),'bota':((0,2,0),4.6)}[k]; P(f'{RP}/textures/items/nja/{k}_{raca}_{cn}.png',Image.fromarray(geo.render([(g.quads(),M.tex_traje(raca,cor),(128,128),'e')],96,96,yaw=22,pitch=10,centro=cen,escala=e)).resize((32,32),Image.LANCZOS))
def particulas():
    def part(id,tex,comp): J(f'{RP}/particles/{id}.json',{'format_version':'1.10.0','particle_effect':{'description':{'identifier':f'nja:{id}','basic_render_parameters':{'material':'particles_blend','texture':f'textures/particle/nja/{tex}'}},'components':comp}})
    tint=lambda a:{'minecraft:particle_appearance_tinting':{'color':['v.cor.r','v.cor.g','v.cor.b',a]}}
    once={'minecraft:emitter_lifetime_once':{'active_time':.05}}; fade='math.min(1,(1-v.particle_age/v.particle_lifetime)*1.6)'
    bb=lambda s,m='rotate_xyz',**k:{'minecraft:particle_appearance_billboard':{'size':[s,s],'facing_camera_mode':m,'uv':{'texture_width':32,'texture_height':32,'uv':[0,0],'uv_size':[32,32]},**k}}
    n=lambda q:{'minecraft:emitter_rate_instant':{'num_particles':q}}
    part('fagulha','ponto',{**n('v.qtd'),**once,'minecraft:emitter_shape_sphere':{'radius':'v.raio','surface_only':True,'direction':'outwards'},'minecraft:particle_lifetime_expression':{'max_lifetime':'math.random(0.3,0.9)'},'minecraft:particle_initial_speed':'math.random(0.4,1)*v.vel','minecraft:particle_motion_dynamic':{'linear_acceleration':[0,2.2,0],'linear_drag_coefficient':2.4},**bb('math.random(0.04,0.13)*(1-v.particle_age/v.particle_lifetime)+0.02'),**tint(fade)})
    part('subida','risca',{**n('v.qtd'),**once,'minecraft:emitter_shape_disc':{'radius':'v.raio','plane_normal':[0,1,0],'direction':[0,1,0]},'minecraft:particle_lifetime_expression':{'max_lifetime':'math.random(0.4,1)'},'minecraft:particle_initial_speed':'math.random(0.5,1)*v.vel','minecraft:particle_motion_dynamic':{'linear_drag_coefficient':.6},'minecraft:particle_appearance_billboard':{'size':[.05,'math.random(0.25,0.7)'],'facing_camera_mode':'rotate_y','uv':{'texture_width':32,'texture_height':32,'uv':[0,0],'uv_size':[32,32]}},**tint(fade)})
    part('fumaca','fumaca',{**n('v.qtd'),**once,'minecraft:emitter_shape_disc':{'radius':'v.raio','plane_normal':[0,1,0],'direction':'outwards'},'minecraft:particle_lifetime_expression':{'max_lifetime':'math.random(0.8,1.8)'},'minecraft:particle_initial_speed':'math.random(0.4,1)*v.vel','minecraft:particle_initial_spin':{'rotation':'math.random(0,360)','rotation_rate':'math.random(-50,50)'},'minecraft:particle_motion_dynamic':{'linear_acceleration':[0,.7,0],'linear_drag_coefficient':1.8},**bb('0.35+1.5*v.particle_age/v.particle_lifetime'),**tint(f'0.5*{fade}')})
    part('onda','aro',{**n(1),**once,'minecraft:emitter_shape_point':{},'minecraft:particle_lifetime_expression':{'max_lifetime':.45},'minecraft:particle_initial_speed':0,**bb('v.raio*math.sin(90*v.particle_age/v.particle_lifetime)','emitter_transform_xz'),**tint(fade)})
    part('brilho','estrela',{**n('v.qtd'),**once,'minecraft:emitter_shape_sphere':{'radius':'v.raio'},'minecraft:particle_lifetime_expression':{'max_lifetime':'math.random(0.5,1.3)'},'minecraft:particle_initial_speed':'0.4*v.vel','minecraft:particle_motion_dynamic':{'linear_acceleration':[0,.4,0],'linear_drag_coefficient':1},**bb('math.random(0.08,0.24)*math.sin(180*v.particle_age/v.particle_lifetime)'),**tint(1)})
    part('sumir','cubo',{**n('v.qtd'),**once,'minecraft:emitter_shape_sphere':{'radius':'v.raio','direction':'inwards'},'minecraft:particle_lifetime_expression':{'max_lifetime':'math.random(0.4,1)'},'minecraft:particle_initial_speed':'math.random(0.3,1)*v.vel','minecraft:particle_motion_dynamic':{'linear_acceleration':[0,1.6,0],'linear_drag_coefficient':1.5},**bb('0.16*(1-v.particle_age/v.particle_lifetime)'),**tint(1)})
    Y,X=np.mgrid[0:32,0:32]/15.5-1; q=np.hypot(X,Y); W=lambda a:np.dstack([np.full((32,32,3),255.),np.clip(a,0,1)*255]).astype(np.uint8); r=np.random.default_rng(3); D=f'{RP}/textures/particle/nja/'
    P(D+'ponto.png',W((1-q)*1.8)); P(D+'risca.png',W((1-np.abs(X))*(1-np.abs(Y)**1.5)*1.6)); P(D+'fumaca.png',W((1-q)*1.5*(.4+.9*pintura.suave(32,32,r,7)))); P(D+'aro.png',W(1-np.abs(q-.86)*8)); P(D+'estrela.png',W(.09/(np.abs(X*Y)*3+.05)*(1-q)+np.clip(1-q*4,0,1))); P(D+'cubo.png',W(((np.abs(X)<.8)&(np.abs(Y)<.8))*1.))
def rc(nome,g,m,t,**k): return {f'controller.render.nja.{nome}':dict(geometry=g,materials=[{'*':m}],textures=[t],**k)}
def entidades():
    NP=len(C.TODAS); prop=lambda t,a,b,d:dict(type=t,range=[a,b],default=d,client_sync=True); nada={'minecraft:damage_sensor':{'triggers':{'cause':'all','deals_damage':'no'}},'minecraft:physics':{'has_gravity':False,'has_collision':False},'minecraft:pushable':{'is_pushable':False,'is_pushable_by_piston':False},'minecraft:collision_box':{'width':.1,'height':.1},'minecraft:health':{'value':1,'max':1},'minecraft:fire_immune':{},'minecraft:type_family':{'family':['nja_fx','inanimate']}}
    def bp(id,props,comp,ovo=False,grupos=None,ev=None):
        e=dict(description=dict(identifier=f'nja:{id}',is_spawnable=ovo,is_summonable=True,**(dict(properties=props) if props else {})),components=comp)
        if grupos: e['component_groups']=grupos
        if ev: e['events']=ev
        J(f'{BP}/entities/{id}.json',{'format_version':'1.21.90','minecraft:entity':e})
    fim=dict(gr={'fim':{'minecraft:instant_despawn':{}}},ev={'nja:fim':{'add':{'component_groups':['fim']}}}); tm=lambda s:{'minecraft:timer':{'looping':False,'time':s,'time_down_event':{'event':'nja:fim'}}}
    bp('fx',{'nja:forma':prop('int',0,31,0),'nja:cor':prop('int',0,63,0),'nja:tam':prop('float',0.,64.,.01),'nja:comp':prop('float',0.,200.,1.),'nja:yaw':prop('float',-360.,360.,0.),'nja:pitch':prop('float',-90.,90.,0.),'nja:giro':prop('float',-900.,900.,0.)},{**nada,**tm(40)},grupos=fim['gr'],ev=fim['ev'])
    F=M.FORMAS_FX; geos={}
    for i,n in enumerate(F):
        a,b=M.fx(n); 
        for g in(a,b): g.lim=(260,260) if n in('feixe','pilar') else (60,60)
        J(f'{RP}/models/entity/fx_{n}.geo.json',a.json()); J(f'{RP}/models/entity/fxh_{n}.geo.json',b.json()); geos[f'g{i}']=a.nome; geos[f'h{i}']=b.nome
    ar=lambda p:dict(geometries={f'Array.{p}':[f'Geometry.{p}{i}' for i in range(len(F))]},textures={'Array.t':[f'Texture.t{i}' for i in range(NP)]})
    R={**rc('cabelo','Geometry.cabelo','Material.cabelo','Texture.cabelo'),**rc('aura','Geometry.aura','Material.aura','Texture.aura',ignore_lighting=True,uv_anim=dict(offset=[0.0,'q.life_time*0.85'],scale=[1.0,1.0])),
       **rc('traje','Geometry.traje','Material.traje','Texture.traje'),**rc('corpo','Geometry.corpo','Material.corpo','Texture.corpo'),**rc('peito','Geometry.peito','Material.traje','Texture.traje'),**rc('perna','Geometry.perna','Material.traje','Texture.traje'),**rc('bota','Geometry.bota','Material.traje','Texture.traje'),
       **rc('fx',"Array.g[q.property('nja:forma')]",'Material.a',"Array.t[q.property('nja:cor')]",arrays=ar('g'),ignore_lighting=True),**rc('fxh',"Array.h[q.property('nja:forma')]",'Material.b',"Array.t[q.property('nja:cor')]",arrays=ar('h'),ignore_lighting=True)}
    def cl(id,mats,texs,geo_,rcs,an,anim,extra={},**d): J(f'{RP}/entity/{id}.entity.json',{'format_version':'1.10.0','minecraft:client_entity':{'description':dict(identifier=f'nja:{id}',materials=mats,textures=texs,geometry=geo_,render_controllers=rcs,animations=an,scripts=dict(animate=anim,**extra),**d)}})
    cl('fx',dict(a='entity_emissive_alpha',b='entity_alphablend'),{f't{i}':f'textures/nja/fx/{i}' for i in range(NP)},geos,['controller.render.nja.fx','controller.render.nja.fxh'],dict(b='animation.nja.fx',d='animation.nja.fxd'),['b',{'d':"q.property('nja:forma') == 5 || q.property('nja:forma') == 11 || q.property('nja:forma') == 15"}],
       dict(initialize=['v.tam=0.01;','v.comp=0.1;'],pre_animation=["v.k=math.min(1,q.delta_time*16);v.tam=v.tam+(q.property('nja:tam')-v.tam)*v.k;v.comp=v.comp+(q.property('nja:comp')-v.comp)*v.k;"]))
    # clone com cabelo da forma ativa
    n=NP; R['controller.render.nja.cabelo_cor']=dict(geometry="Array.c[q.property('nja:cor')]",materials=[{'*':'Material.cabelo'}],textures=["Array.c[q.property('nja:cor')]"],arrays=dict(geometries={'Array.c':[f'Geometry.c{i}' for i in range(n)]},textures={'Array.c':[f'Texture.c{i}' for i in range(n)]}))
    for r_ in C.RACAS:
        for k in('peito','perna','bota'): J(f'{RP}/models/entity/{k}_{r_}.geo.json',M.traje(r_,k).json())
    J(f'{RP}/models/entity/corpo.geo.json',M.corpo().json())
    for t in range(4): J(f'{RP}/models/entity/aura{t}.geo.json',M.aura(t).json())
    J(f'{RP}/models/entity/vazia.geo.json',{'format_version':'1.12.0','minecraft:geometry':[{'description':dict(identifier='geometry.nja.vazia',texture_width=16,texture_height=16),'bones':[dict(name='nada',pivot=[0,0,0])]}]})
    for i,(n_,h) in enumerate(C.TONS): P(f'{RP}/textures/nja/corpo/{n_}.png',M.tex_corpo(h))
    def luta(vida,dano,vel,alc,fam,w=.6,h=1.8,alvos=None,**x): return {'minecraft:type_family':{'family':fam},'minecraft:health':{'value':vida,'max':vida},'minecraft:attack':{'damage':dano},'minecraft:movement':{'value':vel},'minecraft:collision_box':{'width':w,'height':h},'minecraft:physics':{},'minecraft:pushable':{'is_pushable':True,'is_pushable_by_piston':True},'minecraft:movement.basic':{},'minecraft:jump.static':{},'minecraft:navigation.walk':{'can_path_over_water':True,'avoid_damage_blocks':True},'minecraft:can_climb':{},'minecraft:follow_range':{'value':alc,'max':alc},'minecraft:breathable':{'breathes_water':True},'minecraft:nameable':{},
        'minecraft:behavior.float':{'priority':0},'minecraft:behavior.melee_box_attack':{'priority':3,'speed_multiplier':1.35,'track_target':True},'minecraft:behavior.hurt_by_target':{'priority':1},'minecraft:behavior.nearest_attackable_target':{'priority':2,'must_see':False,'reselect_targets':True,'within_radius':float(alc),'entity_types':alvos},'minecraft:behavior.random_stroll':{'priority':7,'speed_multiplier':.8},'minecraft:behavior.look_at_player':{'priority':8,'look_distance':10.},'minecraft:behavior.random_look_around':{'priority':9},**x}
    jog=[dict(filters={'test':'is_family','subject':'other','value':'player'},max_dist=48)]; mon=[dict(filters={'all_of':[{'any_of':[{'test':'is_family','subject':'other','value':'monster'},{'test':'is_family','subject':'other','value':'nja_rival'}]},{'test':'is_family','subject':'other','operator':'!=','value':'nja_aliado'}]},max_dist=32)]
    bp('clone',{'nja:cor':prop('int',0,63,0)},{**luta(40,8,.36,32,['nja_aliado','mob'],alvos=mon),'minecraft:tameable':{'probability':1.,'tame_items':[]},'minecraft:behavior.follow_owner':{'priority':5,'speed_multiplier':1.4,'start_distance':8,'stop_distance':3},'minecraft:fire_immune':{},**tm(62)},grupos=fim['gr'],ev=fim['ev'])
    an=dict(andar='animation.nja.mob_andar',olhar='animation.nja.mob_olhar',bater='animation.nja.mob_bater'); G=lambda r_:dict(corpo='geometry.nja.corpo',peito=f'geometry.nja.peito_{r_}',perna=f'geometry.nja.perna_{r_}',bota=f'geometry.nja.bota_{r_}'); mt=dict(corpo='entity_alphatest',traje='entity_emissive_alpha',cabelo='entity_emissive_alpha',aura='breeze_wind'); RC=[f'controller.render.nja.{k}' for k in('corpo','peito','perna','bota')]
    cl('clone',mt,dict(corpo='textures/nja/corpo/medio',traje='textures/nja/traje/kharun_carvao',**{f'c{i}':f"textures/nja/cabelo/{f['id']}" for i,f in enumerate(C.TODAS)}),{**G('kharun'),**{f'c{i}':f"geometry.nja.cabelo_{f['id']}" for i,f in enumerate(C.TODAS)}},RC+['controller.render.nja.cabelo_cor'],an,list(an))
    for id,r_,cor,forma_ in(('sentinela','vazio','carvao','vazio'),('escolta','celeste','marfim','celeste1')):
        bp(id,None,{**luta(150,18,.38,32,['nja_aliado','mob'],alvos=mon),'minecraft:tameable':{'probability':1.,'tame_items':[]},'minecraft:behavior.follow_owner':{'priority':5,'speed_multiplier':1.5,'start_distance':8,'stop_distance':3},'minecraft:fire_immune':{}},grupos=fim['gr'],ev=fim['ev'])
        cl(id,mt,dict(corpo='textures/nja/corpo/escuro' if id=='sentinela' else 'textures/nja/corpo/claro',traje=f'textures/nja/traje/{r_}_{cor}',cabelo=f'textures/nja/cabelo/{forma_}'),{**G(r_),'cabelo':f'geometry.nja.cabelo_{forma_}'},RC+['controller.render.nja.cabelo'],an,list(an))
    for id,vida,dano,vel,w,h,esc,forma_,cor,pele,olho,ovo in(('errante',70,7,.30,.6,1.8,1.,'ferrugem','ocre','#8a9a8c','#ffd060','#7c3b22'),('duelista',190,13,.38,.6,1.8,1.08,'cometa','noite','#c8b0c4','#b0183a','#b0183a'),('colosso',420,22,.27,1.3,3.4,1.9,'basalto','carvao','#4c5058','#ff7a3c','#44474d'),('devorador',1400,34,.36,1.7,4.6,2.6,'buraconegro','ametista','#241c30','#ff9a40','#ff9a40')):
        x={'minecraft:scale':{'value':esc},'minecraft:knockback_resistance':{'value':.2 if vida<200 else .9},'minecraft:experience_reward':{'on_death':vida//5},'minecraft:fire_immune':{},'minecraft:collision_box':{'width':w/esc,'height':h/esc}}
        if vida>1000: x['minecraft:boss']={'name':'Nhar, o Devora-Auroras','hud_range':60,'should_darken_sky':True}
        bp(id,None,{**luta(vida,dano,vel,48,['nja_rival','monster','mob'],w,h,alvos=jog),**x,'minecraft:persistent':{}},ovo=True); P(f'{RP}/textures/nja/corpo/{id}.png',M.tex_corpo('#000000',olho,4,pele)); aura=forma_ if vida>100 else None; tp=next(f for f in C.TODAS if f['id']==forma_)['tipo']
        cl(id,mt,dict(corpo=f'textures/nja/corpo/{id}',traje=f'textures/nja/traje/kharun_{cor}',cabelo=f'textures/nja/cabelo/{forma_}',aura=f'textures/nja/aura/{forma_}'),{**G('kharun'),'cabelo':f'geometry.nja.cabelo_{forma_}','aura':f'geometry.nja.aura{tp}'},RC+['controller.render.nja.cabelo']+(['controller.render.nja.aura'] if aura else []),{**an,'cab':f'animation.nja.cab_{forma_}'},list(an)+['cab'],spawn_egg=dict(base_color=pele,overlay_color=ovo))
    bp('baleia',None,{**nada,'minecraft:scale':{'value':5.}}); g=M.baleia(); g.lim=(40,30); J(f'{RP}/models/entity/baleia.geo.json',g.json()); P(f'{RP}/textures/nja/baleia.png',M.tex_baleia()); cl('baleia',dict(traje='entity_emissive_alpha'),dict(traje='textures/nja/baleia'),dict(traje='geometry.nja.baleia'),['controller.render.nja.traje'],dict(b='animation.nja.baleia'),['b'])
    bp('capsula',None,{**nada,'minecraft:collision_box':{'width':1.,'height':1.}}); J(f'{RP}/models/entity/capsula.geo.json',M.capsula().json()); P(f'{RP}/textures/nja/capsula.png',M.tex_traje('celeste','#148a8c')); cl('capsula',dict(traje='entity_emissive_alpha'),dict(traje='textures/nja/capsula'),dict(traje='geometry.nja.capsula'),['controller.render.nja.traje'],dict(b='animation.nja.capsula'),['b'])
    bp('estilhaco',{'nja:num':prop('int',1,9,1)},{**nada,'minecraft:collision_box':{'width':.8,'height':1.2}}); J(f'{RP}/models/entity/estilhaco.geo.json',M.estilhaco().json()); cl('estilhaco',dict(traje='entity_emissive_alpha'),dict(traje='textures/nja/fx/22'),dict(traje='geometry.nja.estilhaco'),['controller.render.nja.traje'],dict(b='animation.nja.estilhaco'),['b'])
    J(f'{RP}/render_controllers/nja.render_controllers.json',dict(format_version='1.8.0',render_controllers=R))
def main():
    for d in(BP,RP): shutil.rmtree(d,ignore_errors=True)
    aut={'authors':['NJ Mods'],'license':'Universo e arte originais'}
    J(BP+'/manifest.json',dict(format_version=2,metadata=aut,header=dict(name='Fúria Astral NJ (BP)',description='3 raças, 24 formas, mais de 100 poderes, voo e a Baleia dos Desejos',uuid=U['bp'],version=V,min_engine_version=ENG),modules=[dict(type='data',uuid=U['bpd'],version=V),dict(type='script',language='javascript',uuid=U['bps'],version=V,entry='scripts/main.js')],dependencies=[dict(uuid=U['rp'],version=V),dict(module_name='@minecraft/server',version='2.10.0'),dict(module_name='@minecraft/server-ui',version='2.2.0')]))
    J(RP+'/manifest.json',dict(format_version=2,metadata=aut,header=dict(name='Fúria Astral NJ (RP)',description='Modelos, animações, sons e menu redondo do Fúria Astral NJ',uuid=U['rp'],version=V,min_engine_version=ENG),modules=[dict(type='resources',uuid=U['rpr'],version=V)]))
    AUR=lambda f:dict(cabelo=f"geometry.nja.cabelo_{f['id']}",aura=f"geometry.nja.aura{f['tipo']}")
    pod=[(g[0],g[2],i) for i,f in enumerate(C.TODAS) for g in f['golpes']]+[(g[0],g[2],0) for g in C.UNIVERSAIS]+[(g[0],g[2],25) for g in C.PODERES_VAZIO]+[(g[0],g[2],28) for g in C.PODERES_CELESTE]
    with ProcessPoolExecutor() as ex:
        a=ex.map(forma,enumerate(C.TODAS)); b=ex.map(icone,[(*p,k) for k,p in enumerate(pod)]); c=ex.map(peca_icone,[(r,k,cn,h) for r in C.RACAS for k in('peito','perna','bota') for cn,_,h in C.CORES_TRAJE])
        d=ex.map(corpo_inteiro,[(f'{RP}/textures/ui/nja/raca_{r}.png',i,r,h,t,176,220,5.0,(0,20,0),24) for r,i,h,t in(('kharun',0,'#a3121c',1),('vazio',25,'#148a8c',2),('celeste',28,'#d8d0c0',0))]+[(f'{q}/pack_icon.png',20,'kharun','#a3121c',1,256,256,8.5,(0,24,0),24) for q in(BP,RP)])
        anim={}; cubos=0
        for id,an,n in a: anim[f'animation.nja.cab_{id}']=dict(loop=True,bones=an); cubos=max(cubos,n)
        list(b);list(c);list(d)
    fundo=Image.new('RGBA',(256,256),(26,12,18,255)); 
    for q in(BP,RP): im=Image.open(f'{q}/pack_icon.png').convert('RGBA'); o=Image.new('RGBA',(256,256),(26,12,18,255)); g=Image.new('RGBA',(256,256),(0,0,0,0)); ImageDraw.Draw(g).ellipse((40,30,216,220),fill=(255,122,50,200)); o.alpha_composite(g.filter(ImageFilter.GaussianBlur(34))); o.alpha_composite(im); o.convert('RGB').save(f'{q}/pack_icon.png')
    ui_texturas(); particulas(); entidades(); J(RP+'/ui/server_form.json',interface.construir())
    # itens: cabelos, trajes, ferramentas
    for i,f in enumerate(C.TODAS):
        id=f['id']; itex['nja_cab_'+id]=dict(textures=f'textures/ui/nja/forma/{id}'); item('cab_'+id,'§6'+f['nome'],'nja_cab_'+id,veste('head',3 if i<25 else 6)); com=i>0 and i!=25
        anexo('cab_'+id,dict(cabelo='entity_emissive_alpha',aura='breeze_wind'),dict(cabelo=f'textures/nja/cabelo/{id}',aura=f'textures/nja/aura/{id}'),AUR(f),['controller.render.nja.cabelo']+(['controller.render.nja.aura'] if com else []),dict(offset='animation.armor.helmet.offset',b=f'animation.nja.cab_{id}'),'variable.helmet_layer_visible = 0.0;')
    nomes={'peito':('Manto','Placa do Vazio','Vestes'),'perna':('Calça','Saia de Laje','Saiote'),'bota':('Botas','Passos','Sandálias')}; slots=dict(peito=('chest',8,'variable.chest_layer_visible = 0.0;'),perna=('legs',6,'variable.leg_layer_visible = 0.0;'),bota=('feet',3,'variable.boot_layer_visible = 0.0;')); off=dict(peito='chestplate',perna='leggings',bota='boots')
    for ri,r in enumerate(C.RACAS):
        for k in slots:
            ossos=[b['n'] for b in M.traje(r,k).bones]; an=AN.pano(ossos,r); 
            if an: anim[f'animation.nja.{k}_{r}']=dict(loop=True,bones=an)
        for cn,cnome,h in C.CORES_TRAJE:
            P(f'{RP}/textures/nja/traje/{r}_{cn}.png',M.tex_traje(r,h))
            for k,(sl,pr,ps) in slots.items():
                chave=f'nja_{k}_{r}_{cn}'; itex[chave]=dict(textures=f'textures/items/nja/{k}_{r}_{cn}'); 
                for v in(['']+['_'+t for t,_ in C.TONS] if k=='peito' else ['']):
                    id=f'{k}_{r}_{cn}{v}'; item(id,f'§6{nomes[k][ri]} {cnome}',chave,veste(sl,pr)); g=dict(traje=f'geometry.nja.{k}_{r}'); t=dict(traje=f'textures/nja/traje/{r}_{cn}'); m=dict(traje='entity_emissive_alpha'); rcs=['controller.render.nja.traje']
                    if v: g['corpo']='geometry.nja.corpo'; t['corpo']='textures/nja/corpo/'+v[1:]; m['corpo']='entity_alphatest'; rcs.append('controller.render.nja.corpo')
                    ans=dict(offset=f'animation.armor.{off[k]}.offset'); 
                    if f'animation.nja.{k}_{r}' in anim: ans['b']=f'animation.nja.{k}_{r}'
                    anexo(id,m,t,g,rcs,ans,ps)
    D=f'{RP}/textures/items/nja/'
    def ic(n,f): im=Image.new('RGBA',(128,128),(0,0,0,0)); f(ImageDraw.Draw(im),im); P(D+n+'.png',im.resize((32,32),Image.LANCZOS)); itex['nja_'+n]=dict(textures='textures/items/nja/'+n)
    def orbe(d,im):
        for r_,c in((58,(60,14,22,255)),(50,(150,36,30,255)),(38,(232,112,54,255)),(24,(255,206,150,255)),(11,(255,255,255,255))): d.ellipse((64-r_,64-r_,64+r_,64+r_),fill=c)
        for i in range(8): a=i*math.pi/4; d.ellipse((64+45*math.cos(a)-6,64+45*math.sin(a)-6,64+45*math.cos(a)+6,64+45*math.sin(a)+6),fill=(255,226,186,255))
    def brac(d,im): d.ellipse((12,30,116,108),outline=(70,56,48,255),width=26); d.ellipse((14,28,114,100),outline=(196,170,140,255),width=14); d.polygon([(64,66),(88,90),(64,116),(40,90)],fill=(150,30,28,255)); d.polygon([(64,76),(78,90),(64,106),(50,90)],fill=(255,176,120,255))
    ic('orbe',orbe); ic('bracelete',brac)
    im=Image.fromarray(geo.render([(M.capsula().quads(),M.tex_traje('celeste','#148a8c'),(128,128),'e')],128,128,yaw=25,pitch=22,centro=(0,11,0),escala=5.2)); P(D+'capsula.png',im.resize((32,32),Image.LANCZOS)); itex['nja_capsula']=dict(textures='textures/items/nja/capsula')
    ic('bussola',lambda d,im:(d.ellipse((10,10,118,118),fill=(20,46,56,255),outline=(216,176,136,255),width=10),d.polygon([(64,22),(78,64),(64,76),(50,64)],fill=(122,255,200,255)),d.polygon([(64,106),(74,72),(54,72)],fill=(200,138,255,255))))
    for n in range(1,10):
        c=C.TODAS[[1,4,6,7,8,12,15,18,22][n-1]]; im=Image.fromarray(geo.render([(M.estilhaco().quads(),M.tex_fx(*c['aura'],n),(64,64),'e')],128,128,yaw=30+n*17,pitch=12,centro=(0,8,0),escala=6.6)); d=ImageDraw.Draw(im)
        for k in range(n): a=k*2*math.pi/n-1.57; q=0 if n==1 else 15; d.ellipse((60+q*math.cos(a),62+q*math.sin(a),68+q*math.cos(a),70+q*math.sin(a)),fill=(24,10,30,255))
        P(D+f'estilhaco{n}.png',im.resize((32,32),Image.LANCZOS)); itex[f'nja_estilhaco{n}']=dict(textures=f'textures/items/nja/estilhaco{n}'); item(f'estilhaco{n}',f'§bEstilhaço de Aurora §f{n}/9',f'nja_estilhaco{n}',{'minecraft:glint':True},'items')
    item('orbe','§6Orbe de Poder§r\n§7Agache 2x: abrir roda\n§7Usar: soltar o poder','nja_orbe',{'minecraft:can_destroy_in_creative':False},'items'); item('bracelete','§cBracelete Astral§r\n§7Usar: vestir ou guardar o traje','nja_bracelete',{},'items'); item('capsula','§bCápsula das Auroras§r\n§7Com os 9 estilhaços: chama Cethyr','nja_capsula',{},'items'); item('bussola','§bBússola de Aurora§r\n§7Usar: aponta o próximo estilhaço','nja_bussola',{},'items')
    anexo('orbe',dict(default='entity_alphatest'),dict(default='textures/items/nja/orbe'),dict(default='geometry.nja.vazia'),['controller.render.item_default'],dict(p='animation.nja.p.parado'),'')
    a=json.load(open(f'{RP}/attachables/orbe.json')); x=a['minecraft:attachable']['description']; x.pop('animations'); x.pop('scripts'); x['materials']['enchanted']='entity_alphatest_glint'; x['textures']['enchanted']='textures/misc/enchanted_item_glint'; J(f'{RP}/attachables/orbe.json',a)
    rec=lambda id,pad,key:J(f'{BP}/recipes/{id}.json',{'format_version':'1.21.0','minecraft:recipe_shaped':dict(description=dict(identifier=f'nja:{id}'),tags=['crafting_table'],pattern=pad,key={k:dict(item=v) for k,v in key.items()},unlock=[dict(item='minecraft:amethyst_shard')],result=dict(item=f'nja:{id}'))})
    rec('capsula',['OAO','ADA','OAO'],dict(O='minecraft:obsidian',A='minecraft:amethyst_shard',D='minecraft:diamond')); rec('bussola',[' A ','ACA',' A '],dict(A='minecraft:amethyst_shard',C='minecraft:compass'))
    for k,v in AN.jogador().items(): v['bones'] and anim.__setitem__(k,v)
    anim.update(AN.mobs()); J(RP+'/animations/nja.animation.json',dict(format_version='1.8.0',animations=anim))
    J(RP+'/textures/item_texture.json',dict(resource_pack_name='furia_astral_nj',texture_name='atlas.items',texture_data=itex))
    s=sons.gravar(RP+'/sounds/nja'); J(RP+'/sounds/sound_definitions.json',dict(format_version='1.20.20',sound_definitions={f'nja.{k}':dict(category='player',max_distance=96. if k in('explosao','trovao','baleia','grito3','grito2') else 48.,sounds=[dict(name=f'sounds/nja/{k}',volume=1.)]) for k in s}))
    ln={'pack.name':'Fúria Astral NJ','pack.description':'Universo original de guerreiros astrais',**{f'entity.nja:{k}.name':v for k,v in dict(errante='Errante de Ferrugem',duelista='Duelista do Cometa',colosso='Colosso de Basalto',devorador='Nhar, o Devora-Auroras',clone='Eco Astral',sentinela='Sentinela do Vazio',escolta='Escolta Celeste',baleia='Cethyr, a Baleia das Auroras',capsula='Cápsula das Auroras',estilhaco='Estilhaço de Aurora',fx='Energia').items()}}
    for k in('errante','duelista','colosso','devorador'): ln[f'item.spawn_egg.entity.nja:{k}.name']='Invocar '+ln[f'entity.nja:{k}.name']
    for q in(BP,RP):
        J(q+'/texts/languages.json',['pt_BR','en_US'])
        for l in('pt_BR','en_US'): open(f'{q}/texts/{l}.lang','w',encoding='utf8').write('\n'.join(f'{k}={v}' for k,v in ln.items())+'\n')
    G=lambda g:dict(id=g[0],nome=g[1],arq=g[2],p=g[3],**({'pat':g[4]} if len(g)>4 else {})); rgb=lambda h:[round(int(h[i:i+2],16)/255,3) for i in(1,3,5)]
    dados=dict(formas=[dict(id=f['id'],nome=f['nome'],frase=f['frase'],cor=i,tipo=f['tipo'],passiva=f['passiva'],grito=f['grito'],a1=rgb(f['aura'][0]),a2=rgb(f['aura'][1]),golpes=[G(g) for g in f['golpes']]) for i,f in enumerate(C.TODAS)],universais=[G(g) for g in C.UNIVERSAIS],vazio=[G(g) for g in C.PODERES_VAZIO],celeste=[G(g) for g in C.PODERES_CELESTE],cores=[[a,b] for a,b,_ in C.CORES_TRAJE],tons=[t for t,_ in C.TONS],fx={n:i for i,n in enumerate(M.FORMAS_FX)},marcaRadial=interface.MR,marcaCartas=interface.MC)
    shutil.copytree(AQ+'/scripts',BP+'/scripts'); open(BP+'/scripts/dados.js','w',encoding='utf8').write('// GERADO por construir.py - edite catalogo.py\nexport const D = '+json.dumps(dados,ensure_ascii=False,indent=1)+';\n')
    out=RZ+'/Furia-Astral-NJ-v1.0.0.mcaddon'; 
    if os.path.exists(out): os.remove(out)
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for q in(BP,RP):
            for r,_,fs in os.walk(q):
                for f in sorted(fs): z.write(os.path.join(r,f),os.path.relpath(os.path.join(r,f),RZ))
    print('ok',len(pod),'poderes; cabelo maximo',cubos,'cubos;',round(os.path.getsize(out)/1e6,2),'MB')
if __name__=='__main__': main()
