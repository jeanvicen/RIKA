// Visualizador: carrega os JSON do pacote (geo + animação Molang + render controller) e renderiza com three.js.
// Mesma convenção do Bedrock: X e rotações X/Y invertidas em relação ao three. Uso: node visor.js cena.json saida.png
const http = require("http"), fs = require("fs"), path = require("path");
const THREE_DIR = process.env.THREE_DIR, RAIZ = path.dirname(__dirname);
const pagina = `<body style="margin:0"><script type="importmap">{"imports":{"three":"/three/three.module.js"}}</script><script type="module">
import * as T from "three";
const js=async u=>(await fetch(u)).json();
const cache={};const comp=e=>{ if(typeof e==="number")return ()=>e; if(cache[e])return cache[e];
 let s=String(e).replace(/q(uery)?\\.property\\(/g,"PR(").replace(/\\bquery\\./g,"q.").replace(/\\bvariable\\./g,"v.").replace(/\\bcontext\\./g,"c.").replace(/\\bmath\\./gi,"M.").replace(/(?<![=!<>])=(?!=)/g,"=");
 const body=/;|return/.test(s)?(/return/.test(s)?s:s+";return 0;"):"return ("+s+");"; return cache[e]=new Function("M","q","v","c","PR",body);};
const D=Math.PI/180,M={sin:x=>Math.sin(x*D),cos:x=>Math.cos(x*D),atan2:(y,x)=>Math.atan2(y,x)/D,sqrt:Math.sqrt,min:Math.min,max:Math.max,abs:Math.abs,floor:Math.floor,mod:(a,b)=>a%b,pow:Math.pow,exp:Math.exp,pi:Math.PI,clamp:(x,a,b)=>Math.min(b,Math.max(a,x)),lerp:(a,b,t)=>a+(b-a)*t,min_angle:x=>((x+180)%360+360)%360-180,random:(a,b)=>(a+b)/2,hermite_blend:t=>3*t*t-2*t*t*t};
const texs={};async function tex(u){if(texs[u])return texs[u];const b=await createImageBitmap(await(await fetch(u[0]==="/"?u+".png":"/raiz/Arsenal_NJ_RP/"+u+".png")).blob(),{premultiplyAlpha:"none",colorSpaceConversion:"none"});
 const t=new T.Texture(b);t.premultiplyAlpha=false;t.flipY=false;t.magFilter=T.NearestFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.needsUpdate=true;t.w=b.width;t.h=b.height;return texs[u]=t;}
const mat=t=>new T.ShaderMaterial({side:T.DoubleSide,uniforms:{t:{value:t}},vertexShader:"varying vec2 u;varying vec3 n;void main(){u=uv;n=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
 fragmentShader:"uniform sampler2D t;varying vec2 u;varying vec3 n;void main(){vec4 c=texture2D(t,u);if(c.a<.004)discard;vec3 N=normalize(n);float l=.55+.3*max(0.,N.y)+.25*abs(N.x)*.6+.12*abs(N.z);gl_FragColor=vec4(c.rgb*mix(1.,l,smoothstep(0.,1.,c.a)),1.);}"});
function monta(geo,tx){const g=geo["minecraft:geometry"][0],tw=g.description.texture_width,th=g.description.texture_height,os={},raiz=new T.Group(),m=mat(tx);
 for(const b of g.bones){const o=new T.Group();o.rotation.order="ZYX";os[b.name]=o;o.pv=[-b.pivot[0],b.pivot[1],b.pivot[2]];o.r0=(b.rotation||[0,0,0]).map((x,i)=>x*D*(i<2?-1:1));o.pai=b.parent;
  const pos=[],uv=[],nor=[],ix=[];
  for(const c of b.cubes||[]){const inf=c.inflate||0,[x,y,z]=[-(c.origin[0]+c.size[0])-inf,c.origin[1]-inf,c.origin[2]-inf],[w,h,d]=c.size.map(s=>s+2*inf),X=x+w,Y=y+h,Z=z+d;
   const R=new T.Matrix4();if(c.rotation){const p=[-c.pivot[0],c.pivot[1],c.pivot[2]];R.makeTranslation(...p).multiply(new T.Matrix4().makeRotationFromEuler(new T.Euler(-c.rotation[0]*D,-c.rotation[1]*D,c.rotation[2]*D,"ZYX"))).multiply(new T.Matrix4().makeTranslation(-p[0],-p[1],-p[2]));}
   const F={north:[[X,Y,z],[x,Y,z],[X,y,z],[x,y,z],[0,0,-1]],south:[[x,Y,Z],[X,Y,Z],[x,y,Z],[X,y,Z],[0,0,1]],east:[[X,Y,Z],[X,Y,z],[X,y,Z],[X,y,z],[1,0,0]],west:[[x,Y,z],[x,Y,Z],[x,y,z],[x,y,Z],[-1,0,0]],up:[[x,Y,z],[X,Y,z],[x,Y,Z],[X,Y,Z],[0,1,0]],down:[[x,y,Z],[X,y,Z],[x,y,z],[X,y,z],[0,-1,0]]};
   let UV=c.uv,pf=!Array.isArray(UV);if(!pf){const [u,v]=UV,[a,q,e]=c.size.map(Math.floor);UV={north:{uv:[u+e,v+e],uv_size:[a,q]},south:{uv:[u+2*e+a,v+e],uv_size:[a,q]},east:{uv:[u,v+e],uv_size:[e,q]},west:{uv:[u+e+a,v+e],uv_size:[e,q]},up:{uv:[u+e,v],uv_size:[a,e]},down:{uv:[u+e+a,v],uv_size:[a,e]}};}
   for(const f in UV){const q=F[f],ud=pf&&(f==="up"||f==="down");let [us,vs]=UV[f].uv_size||[w,h],[u0,v0]=UV[f].uv;if(ud){u0+=us;v0+=vs;us=-us;vs=-vs;}const k=pos.length/3,n=new T.Vector3(...q[4]).transformDirection(R);
    for(let i=0;i<4;i++){const p=new T.Vector3(...q[i]).applyMatrix4(R);pos.push(p.x-o.pv[0],p.y-o.pv[1],p.z-o.pv[2]);nor.push(n.x,n.y,n.z);}
    uv.push(u0/tw,v0/th,(u0+us)/tw,v0/th,u0/tw,(v0+vs)/th,(u0+us)/tw,(v0+vs)/th);ix.push(k,k+2,k+1,k+2,k+3,k+1);}}
  if(ix.length){const G=new T.BufferGeometry();G.setAttribute("position",new T.Float32BufferAttribute(pos,3));G.setAttribute("uv",new T.Float32BufferAttribute(uv,2));G.setAttribute("normal",new T.Float32BufferAttribute(nor,3));G.setIndex(ix);o.malha=new T.Mesh(G,m);o.malha.frustumCulled=false;o.add(o.malha);}}
 for(const n in os){const o=os[n],p=o.pai&&os[o.pai];(p||raiz).add(o);o.base=o.pv.map((x,i)=>x-(p?p.pv[i]:0));}
 return {raiz,os};}
const reset=os=>{for(const n in os){const o=os[n];o.ap=[0,0,0];o.ar=[0,0,0];o.as=[1,1,1];}};
const chave=(a,t)=>{if(a&&typeof a==="object"&&!Array.isArray(a)){const ks=Object.keys(a).map(Number).sort((x,y)=>x-y),val=k=>{const e=a[Object.keys(a).find(z=>+z===k)];return e.post||e;};let i=0;while(i<ks.length-1&&ks[i+1]<=t)i++;const A=val(ks[i]),B=val(ks[Math.min(i+1,ks.length-1)]),d=ks[Math.min(i+1,ks.length-1)]-ks[i],f=d?Math.min(1,Math.max(0,(t-ks[i])/d)):0;return {A,B,f};}return {A:a,B:a,f:0};};
function anima(os,an,ctx,peso=1,t=0){for(const n in an.bones){const o=os[n];if(!o)continue;const b=an.bones[n];
  if(an.override_previous_animation&&peso){o.ap=[0,0,0];o.ar=[0,0,0];o.as=[1,1,1];}
  const ev=(x,def)=>{const {A,B,f}=chave(x,t);const g=(z,i)=>comp(Array.isArray(z)?z[i]:z)(M,ctx.q,ctx.v,ctx.c,ctx.PR);return [0,1,2].map(i=>{const a=+g(A,i),c=f?+g(B,i):a;return a+(c-a)*f;});};
  if(b.position)ev(b.position).forEach((x,i)=>o.ap[i]+=x*peso);if(b.rotation)ev(b.rotation).forEach((x,i)=>o.ar[i]+=x*peso);if(b.scale)ev(b.scale).forEach((x,i)=>o.as[i]*=x);}}
const aplica=os=>{for(const n in os){const o=os[n];o.position.set(o.base[0]-o.ap[0],o.base[1]+o.ap[1],o.base[2]+o.ap[2]);o.rotation.set(o.r0[0]-o.ar[0]*D,o.r0[1]-o.ar[1]*D,o.r0[2]+o.ar[2]*D);const e=o.as.map(x=>Math.abs(x)<1e-5?1e-5:x);o.scale.set(...e);}};
let R;const idx={};
async function indice(){const l=await js("/indice");for(const f of l){const d=await js("/raiz/Arsenal_NJ_RP/"+f);if(d["minecraft:geometry"])idx[d["minecraft:geometry"][0].description.identifier]=d;for(const a in d.animations||{})idx[a]=d.animations[a];if(d["minecraft:client_entity"])idx["ent:"+d["minecraft:client_entity"].description.identifier]=d["minecraft:client_entity"].description;if(d["minecraft:attachable"])idx["att:"+d["minecraft:attachable"].description.identifier]=d["minecraft:attachable"].description;for(const c in d.render_controllers||{})idx[c]=d.render_controllers[c];}}
window.cena=async c=>{ if(!Object.keys(idx).length)await indice();
 if(!R){R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,alpha:true});document.body.appendChild(R.domElement);}
 R.setSize(c.w||900,c.h||600);R.outputColorSpace=T.LinearSRGBColorSpace;const S=new T.Scene();if(c.fundo!==null)S.background=new T.Color(c.fundo||"#7fa6cf");
 if(c.chao){const g=new T.GridHelper(40*16,40,0x557755,0x668866);S.add(g);}
 const saida=[];
 for(const e of c.itens){const d=e.att?idx["att:"+e.att]:e.ent?idx["ent:"+e.ent]:null,ctx={q:Object.assign({life_time:0,delta_time:.05,body_y_rotation:0,anim_time:0,modified_move_speed:0,vertical_speed:0,is_on_ground:1,is_sneaking:0,is_riding:0,cape_flap_amount:0},e.q),v:{},c:{is_first_person:0},PR:n=>{const x=(e.props||{})[n.split(":")[1]];return typeof x==="function"?x():(x??0);}};
  const f=(d&&d.scripts.initialize||[]);f.forEach(x=>comp(x)(M,ctx.q,ctx.v,ctx.c,ctx.PR));
  const T1=e.t||1,passos=Math.round(T1/.05);for(let i=0;i<=passos;i++){ctx.q.life_time=i*.05;const pe=(e.eventos||[]).filter(z=>z.t<=i*.05);for(const z of pe)Object.assign(e.props,z.p);(d&&d.scripts.pre_animation||[]).forEach(x=>comp(x)(M,ctx.q,ctx.v,ctx.c,ctx.PR));}
  if(d&&d.scripts.scale)ctx.esc=comp(d.scripts.scale)(M,ctx.q,ctx.v,ctx.c,ctx.PR);
  const partes=[];
  if(d)for(const rc of d.render_controllers){const K=idx[typeof rc==="string"?rc:Object.keys(rc)[0]];const pega=(ex,tipo)=>{const m=ex.match(/^Array\\.(\\w+)\\[(.*)\\]$/);let n=ex;if(m){const l=K.arrays[tipo]["Array."+m[1]];n=l[Math.floor(+comp(m[2])(M,ctx.q,ctx.v,ctx.c,ctx.PR))%l.length];}return n.split(".")[1];};
   let g=idx[d.geometry[pega(K.geometry,"geometries")]];if(e.att){/* o jogo pendura os ossos da roupa no esqueleto do jogador */g=structuredClone(g);const B=g["minecraft:geometry"][0].bones,pp={body:"waist",head:"body",rightArm:"body",leftArm:"body",rightLeg:"root",leftLeg:"root"};for(const b of B)if(pp[b.name])b.parent=pp[b.name];B.unshift({name:"root",pivot:[0,0,0]},{name:"waist",pivot:[0,12,0],parent:"root"});}const t=await tex(d.textures[pega(K.textures[0],"textures")]);partes.push([monta(g,t),K]);}
  else partes.push([monta(e.geo?idx[e.geo]:await js(e.url),await tex(e.tex)),{}]);
  for(const [m,K] of partes){reset(m.os);const lista=d?(d.scripts.animate||[]).map(a=>typeof a==="string"?[a,1]:[Object.keys(a)[0],+comp(Object.values(a)[0])(M,ctx.q,ctx.v,ctx.c,ctx.PR)]).map(([a,p])=>[idx[d.animations[a]],p]):[];for(const a of e.anims||[])lista.push([idx[a],1]);
   for(const [a,p] of lista)if(a&&p){ctx.q.anim_time=a.loop?ctx.q.life_time%(a.animation_length||1e9):Math.min(ctx.q.life_time,a.animation_length||1e9);anima(m.os,a,ctx,p,ctx.q.anim_time);}
   if(e.escala)m.raiz.scale.setScalar(e.escala*(ctx.esc||1));aplica(m.os);
   for(const pv of K.part_visibility||[])for(const pat in pv){const re=new RegExp("^"+pat.replace("*",".*")+"$");for(const n in m.os)if(re.test(n)&&m.os[n].malha)m.os[n].malha.visible=!!+comp(pv[pat])(M,ctx.q,ctx.v,ctx.c,ctx.PR);}
   if(e.so)for(const n in m.os)if(m.os[n].malha&&!new RegExp(e.so).test(n))m.os[n].malha.visible=false;
   const pp=e.pos||[0,0,0];const g=new T.Group();g.position.set(-pp[0]*16,pp[1]*16,-pp[2]*16);/* bb=(-wx,wy,-wz) */g.rotation.y=-(e.yaw||0)*D;g.add(m.raiz);S.add(g);S.updateMatrixWorld(true);
   if(e.mede)for(const n in m.os)if(new RegExp(e.mede).test(n)){const w=new T.Vector3().setFromMatrixPosition(m.os[n].matrixWorld),d2=new T.Vector3(0,0,-1).transformDirection(m.os[n].matrixWorld);saida.push([n,-w.x/16,w.y/16,-w.z/16,-d2.x,d2.y,-d2.z]);}}}
 const C=new T.PerspectiveCamera(c.fov||60,(c.w||900)/(c.h||600),.5,6000),p=c.cam||[3,2,-5],a=c.olha||[0,1,0];C.position.set(-p[0]*16,p[1]*16,-p[2]*16);C.lookAt(-a[0]*16,a[1]*16,-a[2]*16);
 R.render(S,C);return saida;};window.pronto=1;
</script></body>`;
async function abre() {
  const srv = http.createServer((q, s) => { const u = decodeURIComponent(q.url.split("?")[0]); const anda = d => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? anda(d + "/" + e.name) : [d + "/" + e.name]);
    if (u === "/") return s.setHeader("content-type", "text/html"), s.end(pagina);
    if (u === "/indice") { const b = RAIZ + "/Arsenal_NJ_RP"; return s.end(JSON.stringify(["models", "animations", "entity", "attachables", "render_controllers"].filter(d => fs.existsSync(b + "/" + d)).flatMap(d => anda(b + "/" + d)).map(f => f.slice(b.length + 1)).filter(f => f.endsWith(".json")))); }
    const f = u.startsWith("/extra/") ? path.join(process.env.EXTRA || "/", u.slice(7)) : u.startsWith("/three/") ? path.join(THREE_DIR, u.slice(7)) : path.join(RAIZ, u.slice(6)); if (!fs.existsSync(f)) return s.statusCode = 404, s.end();
    if (f.endsWith(".js")) s.setHeader("content-type", "text/javascript"); s.end(fs.readFileSync(f)); });
  await new Promise(k => srv.listen(0, k));
  const b = await require("playwright").chromium.launch({ args: ["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] }), p = await b.newPage({ viewport: { width: 1400, height: 1000 } });
  p.on("pageerror", e => console.log("ERRO", e.message)); p.on("console", m => m.type() === "error" && console.log("console:", m.text()));
  await p.goto("http://localhost:" + srv.address().port); await p.waitForFunction("window.pronto");
  return { cena: async (c, png) => { const s = await p.evaluate(c => window.cena(c), c); if (png) { fs.mkdirSync(path.dirname(png), { recursive: true }); fs.writeFileSync(png, Buffer.from((await p.evaluate(() => document.querySelector("canvas").toDataURL("image/png"))).split(",")[1], "base64")); } return s; }, fecha: async () => { await b.close(); srv.close(); } };
}
module.exports = { abre };
