"""Menu redondo em JSON UI. Aparece so quando o titulo do formulario comeca com nossa marca; o resto do jogo fica intocado."""
import math
MR='§0§j§r'; MC='§1§j§r'   # marca do radial / das cartas de raca
def visivel(expr): return {'binding_type':'view','source_property_name':expr,'target_property_name':'#visible'}
def construir():
    TB={'binding_name':'#title_text'}
    tem=lambda m:f"(not ((#title_text - '{m}') = #title_text))"
    def tex(t,extra={}): return dict(type='image',texture=f'textures/ui/nja/{t}',size=['100%','100%'],layer=1,**extra)
    col={'binding_type':'collection_details','binding_collection_name':'form_buttons'}
    txt={'binding_name':'#form_button_text','binding_type':'collection','binding_collection_name':'form_buttons'}
    icb=[{'binding_name':'#form_button_texture','binding_name_override':'#texture','binding_type':'collection','binding_collection_name':'form_buttons'},{'binding_name':'#form_button_texture_file_system','binding_name_override':'#texture_file_system','binding_type':'collection','binding_collection_name':'form_buttons'}]
    ui={'namespace':'server_form'}
    ui['main_screen_content']={'type':'panel','size':['100%','100%'],'controls':[{'server_form_factory':{'type':'factory','size':['100%','100%'],'control_ids':{'long_form':'@server_form.nja_formulario','custom_form':'@server_form.custom_form'}}}]}
    ui['nja_formulario']={'type':'panel','size':['100%','100%'],'controls':[
        {'padrao@server_form.long_form':{'bindings':[TB,visivel(f"(((#title_text - '{MR}') = #title_text) and ((#title_text - '{MC}') = #title_text))")]}},
        {'radial@server_form.nja_radial':{'bindings':[TB,visivel(tem(MR))]}},{'cartas@server_form.nja_cartas':{'bindings':[TB,visivel(tem(MC))]}}]}
    def botao(base,hov,conteudo): return {'$pressed_button_name':'button.form_button_click','$tex|default':base,'$hov|default':hov,'layer':3,'bindings':[col,dict(txt),visivel("(not (#form_button_text = ''))")],
        'controls':[{'default':tex('x')|{'texture':'$tex'}},{'hover':tex('x')|{'texture':'$hov','size':['108%','108%']}},{'pressed':tex('x')|{'texture':'$hov','size':['94%','94%']}},*conteudo]}
    rot=lambda off,tam,esc=.72,cor=[1,1,1]:{'type':'label','text':'#form_button_text','size':tam,'offset':off,'layer':8,'color':cor,'shadow':True,'text_alignment':'center','font_scale_factor':esc,'bindings':[dict(txt)]}
    ic=lambda off,t:{'type':'image','size':t,'offset':off,'layer':6,'bindings':icb+[visivel("(not ((#texture = '') or (#texture = 'loading')))")]}
    ui['nja_vaga@common.button']={'size':[42,42]}|botao('textures/ui/nja/vaga','textures/ui/nja/vaga_h',[{'icone':ic([0,-3],[28,28])},{'nome':rot([0,17],[56,16],.62)}])
    ui['nja_centro@common.button']={'size':[64,64]}|botao('textures/ui/nja/centro','textures/ui/nja/centro_h',[{'icone':ic([0,-8],[34,34])},{'nome':rot([0,19],[58,18],.68,[1,.86,.7])}])
    ui['nja_seta@common.button']={'size':[30,44]}|botao('textures/ui/nja/seta_d','textures/ui/nja/seta_d_h',[{'nome':rot([0,27],[56,10],.6)}])
    ui['nja_aba@common.button']={'size':[50,34]}|botao('textures/ui/nja/aba','textures/ui/nja/aba_h',[{'icone':ic([0,-5],[18,18])},{'nome':rot([0,10],[48,10],.62)}])
    ui['nja_fechar@common.button']={'size':[18,18]}|botao('textures/ui/nja/fechar','textures/ui/nja/fechar_h',[])
    cs=[{'fundo':tex('roda')|{'size':[214,214],'layer':1,'alpha':.93}}]
    for i in range(8):
        a=-math.pi/2+i*math.pi/4; cs.append({f'v{i}@server_form.nja_vaga':{'collection_index':i,'offset':[round(74*math.cos(a)),round(74*math.sin(a))]}})
    cs+= [{'centro@server_form.nja_centro':{'collection_index':8}},{'ant@server_form.nja_seta':{'collection_index':9,'offset':[-126,0],'$tex':'textures/ui/nja/seta_e','$hov':'textures/ui/nja/seta_e_h'}},{'prox@server_form.nja_seta':{'collection_index':10,'offset':[126,0]}}]
    for i,(x,y) in enumerate([(-122,-74),(-122,74),(122,74),(122,-74)]): cs.append({f'aba{i}@server_form.nja_aba':{'collection_index':11+i,'offset':[x,y]}})
    cs.append({'x@server_form.nja_fechar':{'collection_index':15,'offset':[90,-94]}})
    ui['nja_radial']={'type':'panel','size':[300,214],'anchor_from':'center','anchor_to':'center','layer':5,'controls':[{'colecao':{'type':'collection_panel','size':['100%','100%'],'collection_name':'form_buttons','controls':cs}}]}
    ui['nja_carta@common.button']={'size':[96,166]}|botao('textures/ui/nja/carta','textures/ui/nja/carta_h',[{'arte':ic([0,-22],[88,110])},{'nome':rot([0,56],[88,46],.7)}])
    ui['nja_cartas']={'type':'panel','size':[320,210],'layer':5,'controls':[{'titulo':{'type':'label','text':'#form_text','anchor_from':'top_middle','anchor_to':'top_middle','size':[310,24],'offset':[0,2],'text_alignment':'center','layer':8,'shadow':True,'color':[1,.9,.78],'bindings':[{'binding_name':'#form_text'}]}},
        {'colecao':{'type':'collection_panel','size':['100%','100%'],'collection_name':'form_buttons','controls':[{f'c{i}@server_form.nja_carta':{'collection_index':i,'offset':[(i-1)*104,18]}} for i in range(3)]}}]}
    return ui
