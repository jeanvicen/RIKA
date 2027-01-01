"""Roda o BDS oficial com um mundo plano descartável. uso: bds.py <pasta> <porta> <segundos> <pack_bp>... ; encerra quando o log tiver FIM_TESTE"""
import sys,os,shutil,struct,subprocess,json,time,threading
S=os.path.dirname(os.path.abspath(__file__)); nome,porta,seg,packs=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),sys.argv[4:]
D=f"{S}/rodadas/{nome}"; shutil.rmtree(D,ignore_errors=True); os.makedirs(D)
for f in os.listdir(S+"/bds/srv"):
    if f in("worlds","server.properties"): continue
    os.symlink(f"{S}/bds/srv/{f}",f"{D}/{f}") if f not in("behavior_packs","resource_packs","config","permissions.json","allowlist.json") else (shutil.copytree if os.path.isdir(f"{S}/bds/srv/{f}") else shutil.copy)(f"{S}/bds/srv/{f}",f"{D}/{f}")
P=open(S+"/bds/srv/server.properties").read()
def pr(k,v):
    global P; L=[l for l in P.split("\n") if not l.startswith(k+"=")]; P="\n".join(L)+f"\n{k}={v}"
for k,v in dict(**{"online-mode":"false","allow-list":"false","server-port":porta,"server-portv6":porta+1,"enable-lan-visibility":"false","level-type":os.environ.get("TIPO","FLAT"),"level-seed":"7","difficulty":"hard","gamemode":"survival","allow-cheats":"true","content-log-console-output-enabled":"true","content-log-file-enabled":"true","level-name":"m","view-distance":"8","player-idle-timeout":"0","emit-server-telemetry":"false"}).items(): pr(k,v)
open(D+"/server.properties","w").write(P)
env=dict(os.environ,LD_LIBRARY_PATH=".")
def roda(ate,limite,cmds=()):
    p=subprocess.Popen(["./bedrock_server"],cwd=D,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors="replace"); out=[]; fim=threading.Event()
    def le():
        for l in p.stdout:
            out.append(l)
            if ate in l or 'failed to create context' in l or 'failed to load from JSON' in l: fim.set()
        fim.set()
    threading.Thread(target=le,daemon=True).start(); fim.wait(limite)
    try: p.stdin.write("stop\n"); p.stdin.flush(); p.wait(20)
    except Exception: p.kill()
    return "".join(out)
# 1a vez só cria o mundo; depois liga o experimento de testes (só nesta bancada, o mod não usa)
base=f"{S}/mundo_{os.environ.get('TIPO','FLAT')}"
if not os.path.exists(base): print(roda("Server started",60)[-300:]); shutil.copytree(D+"/worlds/m",base)
else: os.makedirs(D+"/worlds",exist_ok=True); shutil.copytree(base,D+"/worlds/m")
W=D+"/worlds/m"; b=open(W+"/level.dat","rb").read(); cab,corpo=b[:8],b[8:]
k=b"\x0a"+struct.pack("<H",11)+b"experiments"; i=corpo.find(k); novo=b"".join(b"\x01"+struct.pack("<H",len(n))+n+b"\x01" for n in(b"gametest",b"experiments_ever_used",b"saved_with_toggled_experiments"))
if i>=0:
    j=i+len(k); q=j
    while corpo[q]==1: n=struct.unpack("<H",corpo[q+1:q+3])[0]; q+=3+n+1
    corpo=corpo[:j]+novo+corpo[q:]
else: corpo=corpo[:3]+k+novo+b"\0"+corpo[3:]
open(W+"/level.dat","wb").write(cab[:4]+struct.pack("<I",len(corpo))+corpo)
L=[]
for p in packs:
    n=os.path.basename(p); shutil.copytree(p,f"{D}/behavior_packs/{n}"); h=json.load(open(p+"/manifest.json"))["header"]; L.append({"pack_id":h["uuid"],"version":h["version"]})
json.dump(L,open(W+"/world_behavior_packs.json","w"))
rps=[p for p in os.environ.get("RPS","").split(":") if p]; R=[]
for p in rps: n=os.path.basename(p); shutil.copytree(p,f"{D}/resource_packs/{n}"); h=json.load(open(p+"/manifest.json"))["header"]; R.append({"pack_id":h["uuid"],"version":h["version"]})
json.dump(R,open(W+"/world_resource_packs.json","w"))
o=roda("FIM_TESTE",seg); open(D+"/saida.txt","w").write(o)
print("\n".join(l for l in o.split("\n") if any(x in l for x in("Scripting","ERROR","WARN","rror","Pack Stack","Experiment"))))
