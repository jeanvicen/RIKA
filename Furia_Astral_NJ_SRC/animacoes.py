import json,math
def A(L,ossos,loop=False,sobre=True): 
    a=dict(loop=loop,animation_length=L,bones=ossos)
    if sobre: a['override_previous_animation']=True
    if loop: a['loop']=True
    return a
def R(**k):
    """ossos com quadros {t:[x,y,z]}; valor pode ser lista fixa"""
    o={}
    for b,v in k.items():
        o[b]={}
        for ch,q in v.items(): o[b][ch]=q if isinstance(q,list) else {f'{float(t)}':(dict(post=p,lerp_mode='catmullrom')) for t,p in q.items()}
    return o
tr="math.sin(q.anim_time*2600)*1.6"
def jogador():
    P='animation.nja.p.'; r=lambda d:dict(rotation=d); d={}
    d['carregar']=A(9,R(body=dict(rotation=[f"8+{tr}",0,0]),head=r({0:[0,0,0],.6:[14,0,0],9:[14,0,0]}),rightArm=dict(rotation=[f"-22+{tr}",0,34]),leftArm=dict(rotation=[f"-22-{tr}",0,-34]),rightLeg=r([-14,8,9]),leftLeg=r([10,-8,-9])),False)
    d['explodir']=A(2.2,R(body=r({0:[16,0,0],.18:[-20,0,0],1.4:[-16,0,0],2.2:[0,0,0]}),head=r({0:[20,0,0],.18:[-34,0,0],1.5:[-30,0,0],2.2:[0,0,0]}),rightArm=r({0:[-50,0,18],.18:[24,0,78],1.5:[20,0,70],2.2:[0,0,4]}),leftArm=r({0:[-50,0,-18],.18:[24,0,-78],1.5:[20,0,-70],2.2:[0,0,-4]}),rightLeg=r([0,6,12]),leftLeg=r([0,-6,-12])))
    d['raio']=A(2.4,R(body=r({0:[0,0,0],.3:[6,38,0],.5:[6,-6,0],2.1:[6,-6,0],2.4:[0,0,0]}),rightArm=r({0:[0,0,0],.3:[-30,-20,34],.5:[-94,-14,0],2.1:[-94,-14,0],2.4:[0,0,0]}),leftArm=r({0:[0,0,0],.3:[-52,60,0],.5:[-92,16,0],2.1:[-92,16,0],2.4:[0,0,0]}),rightLeg=r([18,0,6]),leftLeg=r([-26,0,-6])))
    d['soco']=A(.9,R(body=r({0:[0,30,0],.15:[4,-34,0],.35:[4,32,0],.55:[4,-34,0],.9:[0,0,0]}),rightArm=r({0:[20,0,10],.15:[-96,0,0],.35:[24,0,16],.55:[-100,0,0],.9:[0,0,0]}),leftArm=r({0:[-90,0,0],.15:[20,0,-12],.35:[-96,0,0],.55:[20,0,-12],.9:[0,0,0]})))
    d['corte']=A(.8,R(body=r({0:[0,46,0],.18:[0,-50,0],.8:[0,0,0]}),rightArm=r({0:[-90,-70,30],.18:[-84,64,-10],.5:[-60,50,0],.8:[0,0,0]})))
    d['erguer']=A(1.6,R(head=r({0:[0,0,0],.3:[-22,0,0],1.2:[-22,0,0],1.6:[0,0,0]}),rightArm=r({0:[0,0,0],.3:[-172,0,10],.95:[-176,0,10],1.12:[-56,0,0],1.6:[0,0,0]}),body=r({0:[0,0,0],.3:[-8,0,0],1.12:[12,0,0],1.6:[0,0,0]})))
    d['apontar']=A(1.1,R(rightArm=r({0:[0,0,0],.15:[-92,0,0],.85:[-92,0,0],1.1:[0,0,0]}),body=r({0:[0,0,0],.15:[0,-14,0],1.1:[0,0,0]})))
    d['chao']=A(1.1,R(body=r({0:[-14,0,0],.28:[52,0,0],.7:[48,0,0],1.1:[0,0,0]}),rightArm=r({0:[-170,0,0],.28:[-74,0,0],.7:[-70,0,0],1.1:[0,0,0]}),leftArm=r({0:[0,0,-20],.28:[40,0,-40],1.1:[0,0,0]}),rightLeg=r([-30,0,4]),leftLeg=r([26,0,-4])))
    d['estalar']=A(1.2,R(rightArm=r({0:[0,0,0],.2:[-128,-24,0],.55:[-128,-24,0],.62:[-122,-20,12],.95:[-122,-20,12],1.2:[0,0,0]}),head=r({0:[0,0,0],.3:[8,-8,0],1.2:[0,0,0]})))
    d['graca']=A(1.8,R(rightArm=r({0:[0,0,0],.5:[-30,0,86],1.3:[-46,0,96],1.8:[0,0,0]}),leftArm=r({0:[0,0,0],.5:[-30,0,-86],1.3:[-46,0,-96],1.8:[0,0,0]}),head=r({0:[0,0,0],.5:[-16,0,0],1.8:[0,0,0]})))
    d['esquiva']=A(.42,R(body=r({0:[0,0,0],.12:[-24,38,22],.42:[0,0,0]}),head=r({0:[0,0,0],.12:[0,-30,-14],.42:[0,0,0]}),rightArm=r({0:[0,0,0],.12:[30,0,30],.42:[0,0,0]})))
    d['heroi']=A(3.2,R(body=r([0,-10,0]),head=r([2,10,0]),rightArm=r([-10,0,12]),leftArm=r([-58,46,0]),rightLeg=r([0,4,6]),leftLeg=r([0,-4,-6])))
    d['voo']=A(2,dict(body=dict(rotation=["6+4*math.sin(q.life_time*110)",0,0]),rightArm=dict(rotation=["10+4*math.sin(q.life_time*110)",0,16]),leftArm=dict(rotation=["10+4*math.sin(q.life_time*110)",0,-16]),rightLeg=dict(rotation=["14+3*math.sin(q.life_time*90)",0,2]),leftLeg=dict(rotation=["-12-3*math.sin(q.life_time*90)",0,-2])),True)
    d['voo_rapido']=A(2,dict(body=dict(rotation=[66,0,0],position=[0,0,3]),head=dict(rotation=[-58,0,0]),rightArm=dict(rotation=["26+math.sin(q.life_time*900)*2",0,14]),leftArm=dict(rotation=["26-math.sin(q.life_time*900)*2",0,-14]),rightLeg=dict(rotation=["4+math.sin(q.life_time*300)*4",0,0]),leftLeg=dict(rotation=["4-math.sin(q.life_time*300)*4",0,0])),True)
    d['parado']=A(.05,{},False,False); d['parado']['bones']=dict(cape=dict(rotation=[0,0,0]))
    return {P+k:v for k,v in d.items()}
def cabelo(t,ossos):
    """balanco das mechas; t=tipo de aura (0 chama 1 calmo 2 vento 3 pesado)"""
    am=[7,4,9,2.2][t]; f=[330,120,190,90][t]; c=lambda k,fz,m=1.:f"{am*m}*math.sin(q.life_time*{f*k}+{fz})"; mv="math.clamp(q.modified_move_speed,0,1.4)"
    b={'cab_topo':[f"{c(1,0,.5)}-{mv}*9",0,c(.7,40,.35)],'cab_franja':[f"{c(.8,90,.35)}+{mv}*4",0,c(.9,10,.3)],'cab_direita':[f"-{mv}*8",0,c(.85,120,.55)],'cab_esquerda':[f"-{mv}*8",0,c(.85,200,.55)],'cab_nuca':[f"{c(.75,60,.7)}-{mv}*14",c(.5,0,.4),0],'cab_cauda':[f"{c(.6,20,1.1)}-{mv}*16",c(.55,70,1.3),c(.4,0,.5)],'gira':[0,"q.life_time*48",0]}
    o={k:dict(rotation=v) for k,v in b.items() if k in ossos}
    for k in range(3):
        for s,n in((1,'asa_d'),(-1,'asa_e')):
            if n+str(k) in ossos: o[n+str(k)]=dict(rotation=[0,f"{s}*(-16+13*math.sin(q.life_time*{120-k*12}+{k*40}))",f"{s}*(5*math.sin(q.life_time*{120-k*12}+{k*40+60}))"])
    o['aura']=dict(rotation=[0,"q.life_time*-60",0],scale=["1+0.05*math.sin(q.life_time*700)","1+0.12*math.sin(q.life_time*520)","1+0.05*math.sin(q.life_time*700)"]); o['aura2']=dict(rotation=[0,"q.life_time*150",0])
    return o
def giro_z(o): o['gira']=dict(rotation=[0,0,"q.life_time*36"]); return o
def pano(ossos,raca):
    o={}; mv="math.clamp(q.modified_move_speed,0,1.4)"
    for n in ossos:
        if n[:-1] in('abaf','abat','abal','abae','manto','capa'):
            i=int(n[-1]); tr_=n[:-1] in('abat','manto','capa'); s=1 if tr_ else -1; k=[13,9,8,7,6][i]
            o[n]=dict(rotation=[f"{s}*{mv}*{k}+{1.2+i}*math.sin(q.life_time*110-{i*50})",0,f"{.8+.5*i}*math.sin(q.life_time*80-{i*45})"])
        if n.startswith('laje'): i=int(n[-1]); o[n]=dict(position=[0,f"0.9*math.sin(q.life_time*90+{i*72})",0],rotation=[0,0,f"3*math.sin(q.life_time*70+{i*50})"])
    return o
def mobs():
    d={}; P='animation.nja.'
    d[P+'fx']=dict(loop=True,bones=dict(raiz=dict(rotation=["q.property('nja:pitch')","q.property('nja:yaw')",0],scale="v.tam"),len=dict(scale=[1,1,"v.comp"]),gira=dict(rotation=[0,"q.life_time*q.property('nja:giro')",0])))
    d[P+'fxd']=dict(loop=True,bones=dict(gira=dict(rotation=["q.life_time*q.property('nja:giro')*0.7",0,"q.life_time*q.property('nja:giro')*0.4"])))
    w="math.cos(q.modified_distance_moved*38.17"; m="math.clamp(q.modified_move_speed,0,1)"
    d[P+'mob_andar']=dict(loop=True,bones=dict(rightArm=dict(rotation=[f"{w}+180)*44*{m}",0,"3+2*math.sin(q.life_time*90)"]),leftArm=dict(rotation=[f"{w})*44*{m}",0,"-3-2*math.sin(q.life_time*90)"]),rightLeg=dict(rotation=[f"{w})*56*{m}",0,1]),leftLeg=dict(rotation=[f"{w}+180)*56*{m}",0,-1]),body=dict(rotation=[f"7*{m}",0,0])))
    d[P+'mob_olhar']=dict(loop=True,bones=dict(head=dict(rotation=["q.target_x_rotation","q.target_y_rotation",0])))
    d[P+'mob_bater']=dict(loop=True,bones=dict(rightArm=dict(rotation=["-math.sin(v.attack_time*180)*105","math.sin(v.attack_time*180)*-24",0]),body=dict(rotation=[0,"math.sin(v.attack_time*360)*-16",0])))
    b=dict(raiz=dict(position=[0,"2.5*math.sin(q.life_time*46)",0],rotation=["4*math.sin(q.life_time*46+60)",0,"3*math.sin(q.life_time*30)"]),cabeca=dict(rotation=["-5*math.sin(q.life_time*46)","3*math.sin(q.life_time*26)",0]),cauda=dict(rotation=["16*math.sin(q.life_time*46-320)",0,0]))
    for i in range(7): b[f'seg{i}']=dict(rotation=[f"{2+i*.8}*math.sin(q.life_time*46-{i*40})",f"1.6*math.sin(q.life_time*26-{i*30})",0])
    for s,n in((1,'nad_d'),(-1,'nad_e')): b[n]=dict(rotation=[0,0,f"{s}*20*math.sin(q.life_time*46+30)"]); b[n+'2']=dict(rotation=[0,0,f"{s}*24*math.sin(q.life_time*46-30)"])
    d[P+'baleia']=dict(loop=True,bones=b); d[P+'capsula']=dict(loop=True,bones=dict(gira=dict(rotation=["8*math.sin(q.life_time*50)","q.life_time*60",0],position=[0,"1.2*math.sin(q.life_time*80)",0]))); d[P+'estilhaco']=dict(loop=True,bones=dict(gira=dict(rotation=[0,"q.life_time*110",0],position=[0,"3+1.5*math.sin(q.life_time*120)",0])))
    return d
