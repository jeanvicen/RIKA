// Visualizador: desenha modelos do mod (cubos e poly_mesh) com textura, animação e Molang de verdade.
// Uso: THREE_DIR=<pasta com node_modules de three e molangjs> node visor.js cenas.json
const http = require("http"), fs = require("fs"), path = require("path");
const { chromium } = require("playwright");
const NM = path.join(process.env.THREE_DIR || __dirname, "node_modules");
const PAG = `<!doctype html><body style="margin:0"><script type="importmap">{"imports":{"three":"/nm/three/build/three.module.js"}}</script><script src="/nm/molangjs/dist/molang.umd.js"></script><script type="module">
import * as T from "three";
const R = Math.PI/180;
const r = new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true}); document.body.appendChild(r.domElement); r.outputColorSpace=T.SRGBColorSpace;
const tex = {}; const pega = (u)=> tex[u] ??= new T.TextureLoader().loadAsync(u).then(t=>{t.magFilter=T.NearestFilter;t.minFilter=T.NearestFilter;t.flipY=false;t.colorSpace=T.SRGBColorSpace;return t;});
const jj = {}; const j = (u)=> jj[u] ??= fetch(u).then(x=>x.json());
function geoCubo(c,tw,th){ const [x,y,z]=c.origin,[w,h,d]=c.size,i=c.inflate||0; const X0=-(x+w)-i,X1=-x+i,Y0=y-i,Y1=y+h+i,Z0=z-i,Z1=z+d+i; let f={};
 if(Array.isArray(c.uv)){const [u,v]=c.uv;const m=c.mirror; f={north:[u+d,v+d,w,h],east:[u,v+d,d,h],south:[u+d*2+w,v+d,w,h],west:[u+d+w,v+d,d,h],up:[u+d,v,w,d],down:[u+d+w,v+d,w,-d]}; if(m)for(const k in f){const q=f[k];f[k]=[q[0]+q[2],q[1],-q[2],q[3]];} if(m){const e=f.east;f.east=f.west;f.west=e;}}
 else for(const k in c.uv){const q=c.uv[k];f[k]=[...q.uv,...(q.uv_size||[w,h])];}
 const P=[],U=[],N=[]; const q=(a,b,c2,d2,uv,n)=>{const [u,v,uw,vh]=uv; const t=[[u/tw,v/th],[(u+uw)/tw,v/th],[(u+uw)/tw,(v+vh)/th],[u/tw,(v+vh)/th]]; const V=[a,b,c2,d2]; for(const k of [0,3,2,0,2,1]){P.push(...V[k]);U.push(...t[k]);N.push(...n);} };
 // vistos de fora: canto sup-esq, sup-dir, inf-dir, inf-esq
 if(f.north)q([X1,Y1,Z0],[X0,Y1,Z0],[X0,Y0,Z0],[X1,Y0,Z0],f.north,[0,0,-1]);
 if(f.south)q([X0,Y1,Z1],[X1,Y1,Z1],[X1,Y0,Z1],[X0,Y0,Z1],f.south,[0,0,1]);
 if(f.east)q([X1,Y1,Z1],[X1,Y1,Z0],[X1,Y0,Z0],[X1,Y0,Z1],f.east,[1,0,0]);
 if(f.west)q([X0,Y1,Z0],[X0,Y1,Z1],[X0,Y0,Z1],[X0,Y0,Z0],f.west,[-1,0,0]);
 if(f.up)q([X0,Y1,Z1].map((v,k)=>k==0?X1:v),[X0,Y1,Z1],[X0,Y1,Z0],[X1,Y1,Z0],f.up,[0,1,0]);
 if(f.down)q([X1,Y0,Z1],[X0,Y0,Z1],[X0,Y0,Z0],[X1,Y0,Z0],f.down,[0,-1,0]);
 return [P,U,N]; }
function malha(P,U,N,mat){const g=new T.BufferGeometry();g.setAttribute("position",new T.Float32BufferAttribute(P,3));g.setAttribute("uv",new T.Float32BufferAttribute(U,2));g.setAttribute("normal",new T.Float32BufferAttribute(N,3));return new T.Mesh(g,mat);}
function molang(q){ const m=new (window.Molang||Molang)(); const v={}; m.use_radians=false; m.global_variables={...q,...v}; m.variableHandler=(k)=>{ if(q&&k in q)return q[k]; return 0;}; return m;}
async function modelo(s,cena){
 const G=(await j(s.geo))["minecraft:geometry"]; const g=s.geoId?G.find(x=>x.description.identifier===s.geoId):G[0]; const tw=g.description.texture_width,th=g.description.texture_height; const t=await pega(s.tex);
 const emis=s.emis; const mat=s.glow? new T.MeshBasicMaterial({map:t,transparent:true,side:T.DoubleSide,alphaTest:.02,depthWrite:false,blending:s.glow==="add"?T.AdditiveBlending:T.NormalBlending}) : new T.MeshLambertMaterial({map:t,side:T.DoubleSide,alphaTest:emis?0:.3});
 if(emis) mat.onBeforeCompile=(sh)=>{ sh.fragmentShader=sh.fragmentShader.replace("#include <opaque_fragment>","vec4 tq=texture2D(map,vMapUv); if(tq.a<.01)discard; outgoingLight=mix(tq.rgb,outgoingLight,tq.a); diffuseColor.a=1.;\\n#include <opaque_fragment>"); };
 const O={}, raiz=new T.Group(); const q={"query.life_time":s.t||0,"query.anim_time":s.t||0,"query.is_on_ground":1,...(s.q||{})}; const m=molang(q); const E=(x)=>typeof x==="number"?x:Number(m.parse(String(x).replace(/q(uery)?\\.property\\('[^:]*:(\\w+)'\\)/g,(_,__,k)=>Number((s.props||{})[k]||0)).replace(/^\\s*$/,"0").replace(/\\bq\\./g,"query.").replace(/\\bv\\./g,"variable.").replace(/query\\.property\\('([^']+)'\\)/g,(_,k)=>"query.p_"+k.replace(/[^a-z0-9]/gi,"_")),q))||0;
 for(const b of g.bones){ const o=new T.Group(); o.rotation.order="ZYX"; const p=b.pivot||[0,0,0],ro=b.rotation||[0,0,0]; o.userData={p:[-p[0],p[1],p[2]],r:[-ro[0],-ro[1],ro[2]],dp:[0,0,0],dr:[0,0,0],s:[1,1,1],pai:b.parent}; O[b.name.toLowerCase()]=o; const pv=o.userData.p;
  let P=[],U=[],N=[]; for(const c of b.cubes||[]){ const [a,u,n]=geoCubo({...c,mirror:c.mirror??b.mirror},tw,th); if(c.rotation){const cp=c.pivot||p; const M=new T.Matrix4().makeRotationFromEuler(new T.Euler(-c.rotation[0]*R,-c.rotation[1]*R,c.rotation[2]*R,"ZYX")); for(let k=0;k<a.length;k+=3){const V=new T.Vector3(a[k]+cp[0],a[k+1]-cp[1],a[k+2]-cp[2]).applyMatrix4(M); a[k]=V.x-cp[0];a[k+1]=V.y+cp[1];a[k+2]=V.z+cp[2]; const W=new T.Vector3(n[k],n[k+1],n[k+2]).applyMatrix4(M); n[k]=W.x;n[k+1]=W.y;n[k+2]=W.z;} } for(const x of a)P.push(x);for(const x of u)U.push(x);for(const x of n)N.push(x);} 
  if(b.poly_mesh){const pm=b.poly_mesh; for(const f of pm.polys){ for(const k of (f.length===4?[0,1,2,0,2,3]:[0,1,2])){const [a,n,u]=f[k]; const A=pm.positions[a],B=pm.normals[n],C=pm.uvs[u]; P.push(-A[0],A[1],A[2]);N.push(-B[0],B[1],B[2]);U.push(pm.normalized_uvs?C[0]:C[0]/tw, pm.normalized_uvs?1-C[1]:1-C[1]/th);} } }
  for(let k=0;k<P.length;k+=3){P[k]-=pv[0];P[k+1]-=pv[1];P[k+2]-=pv[2];} if(P.length&&!(s.esconde||[]).includes(b.name)) o.add(malha(P,U,N,mat)); }
 for(const [arq,nome,w=1] of s.anims||[]){ const A=(await j(arq)).animations[nome]; if(!A){console.log("SEM ANIM "+nome);continue;} const L=A.animation_length||0; let tt=s.t||0; if(A.loop===true&&L)tt%=L; else if(L)tt=Math.min(tt,L); q["query.anim_time"]=tt;
  for(const [bn,ch] of Object.entries(A.bones||{})){ const o=O[bn.toLowerCase()]; if(!o)continue; const val=(c)=>{ if(c===undefined)return null; if(typeof c!=="object")return [E(c),E(c),E(c)]; if(Array.isArray(c))return c.map(E); const ks=Object.keys(c).map(Number).sort((a,b)=>a-b),raw=(k,l)=>{let v=c[Object.keys(c).find(z=>Number(z)===k)]; if(v&&!Array.isArray(v)&&typeof v==="object")v=l?(v.pre||v.post):(v.post||v.pre); return val(v);}; let i=0; while(i<ks.length-1&&ks[i+1]<=tt)i++; if(tt<=ks[0]||i===ks.length-1)return raw(ks[tt<=ks[0]?0:i]); const f=(tt-ks[i])/(ks[i+1]-ks[i]),a=raw(ks[i]),b=raw(ks[i+1],1); return a.map((x,z)=>x+(b[z]-x)*f); };
   const p=val(ch.position),ro=val(ch.rotation),sc=val(ch.scale); if(p){o.userData.dp[0]-=p[0]*w;o.userData.dp[1]+=p[1]*w;o.userData.dp[2]+=p[2]*w;} if(ro){o.userData.dr[0]-=ro[0]*w;o.userData.dr[1]-=ro[1]*w;o.userData.dr[2]+=ro[2]*w;} if(sc)for(const k of [0,1,2])o.userData.s[k]*=sc[k]; } }
 for(const [n,o] of Object.entries(O)){ const u=o.userData, pai=u.pai&&O[u.pai.toLowerCase()], pp=pai?pai.userData.p:[0,0,0]; o.position.set(u.p[0]-pp[0]+u.dp[0],u.p[1]-pp[1]+u.dp[1],u.p[2]-pp[2]+u.dp[2]); o.rotation.set((u.r[0]+u.dr[0])*R,(u.r[1]+u.dr[1])*R,(u.r[2]+u.dr[2])*R); o.scale.set(...u.s.map(x=>x||1e-5)); (pai||raiz).add(o);}
 raiz.scale.setScalar((s.escala||1)/16); raiz.position.set(...(s.pos||[0,0,0])); raiz.rotation.y=(s.yaw||0)*R; cena.add(raiz); }
window.cena=async(c)=>{ r.setSize(c.w||640,c.h||640); r.setClearColor(c.fundo??0x8fb7d9,c.fundo===null?0:1); const S=new T.Scene(); S.add(new T.HemisphereLight(0xffffff,0x9a93a8,c.amb??2.1)); const l=new T.DirectionalLight(0xffffff,1.6); l.position.set(-3,6,-5); S.add(l);
 for(const i of c.itens)await modelo(i,S); if(c.chao!==false&&c.fundo!==null){const f=new T.Mesh(new T.PlaneGeometry(60,60),new T.MeshLambertMaterial({color:0x6d9a4c}));f.rotation.x=-Math.PI/2;f.position.y=-.002;S.add(f);}
 const k=new T.PerspectiveCamera(c.fov||40,(c.w||640)/(c.h||640),.05,300); k.position.set(...c.cam); k.lookAt(...c.olha); r.render(S,k); };
window.pronto=1;
</script>`;
exports.abre = async (raiz) => {
  const srv = http.createServer((q, s) => { const u = decodeURIComponent(q.url.split("?")[0]); if (u === "/") return s.end(PAG); const f = u.startsWith("/nm/") ? path.join(NM, u.slice(4)) : path.join(raiz, u); fs.readFile(f, (e, d) => { if (e) { s.statusCode = 404; if (!u.includes("favicon")) console.log("404", u); return s.end(); } s.setHeader("content-type", f.endsWith("js") ? "text/javascript" : f.endsWith("png") ? "image/png" : "application/json"); s.end(d); }); }).listen(0);
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] }), p = await b.newPage({ viewport: { width: 1600, height: 1200 } });
  p.on("console", (m) => { if (!/GPU stall|swiftshader|GL Driver/i.test(m.text())) console.log("[pag]", m.text()); }); p.on("pageerror", (e) => console.log("[erro]", e.message));
  await p.goto(`http://localhost:${srv.address().port}/`); await p.waitForFunction("window.pronto");
  return { cena: async (c, arq) => { await p.evaluate((c) => window.cena(c), c); const d = await p.evaluate(() => document.querySelector("canvas").toDataURL("image/png")); fs.mkdirSync(path.dirname(arq), { recursive: true }); fs.writeFileSync(arq, Buffer.from(d.split(",")[1], "base64")); }, fecha: async () => { await b.close(); srv.close(); } };
};
if (require.main === module) (async () => { const c = JSON.parse(fs.readFileSync(process.argv[2])); const v = await exports.abre(c.raiz); for (const x of c.cenas) await v.cena(x, x.arq); await v.fecha(); })();
