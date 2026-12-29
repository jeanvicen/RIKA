// Visualizador: node ver.js saida.png modelo[:textura[:anim[:tempo]]] ... (desenha modelos Bedrock com three.js)
const fs=require('fs'),path=require('path');const {chromium}=require('playwright');
const RP=path.resolve(__dirname,'../../../JujutsuNyu_RP');const THREE=process.env.THREE_JS;
const args=process.argv.slice(2);const out=args.shift();
const opt={yaw:35,pitch:12,w:420,h:480,zoom:1,bg:'#8fa3b8'};const itens=[];
for(const a of args){const m=a.match(/^--(\w+)=(.*)$/);if(m){opt[m[1]]=isNaN(+m[2])?m[2]:+m[2];continue}itens.push(a)}
const achar=(d,f)=>{for(const e of fs.readdirSync(d,{withFileTypes:true})){const p=path.join(d,e.name);if(e.isDirectory()){const r=achar(p,f);if(r)return r}else if(e.name===f)return p}return null};
const an={};for(const f of fs.existsSync(RP+'/animations')?fs.readdirSync(RP+'/animations'):[])Object.assign(an,JSON.parse(fs.readFileSync(RP+'/animations/'+f)).animations);
const dados=itens.map(i=>{const [m,t,a,tm]=i.split(':');const [mm,gi]=m.split('#');const g=JSON.parse(fs.readFileSync(achar(RP+'/models',mm+'.geo.json')))['minecraft:geometry'][+(gi||0)];
 return{nome:i,g,tex:'data:image/png;base64,'+fs.readFileSync(RP+'/textures/nyu/'+(t||mm)+'.png').toString('base64'),anims:(a||'').split('+').filter(Boolean).map(x=>an['animation.nyu.'+x]||(()=>{throw 'anim? '+x})()),t:+(tm||0)}});
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
const cols=Math.min(itens.length,opt.cols||5),rows=Math.ceil(itens.length/cols);
const p=await b.newPage({viewport:{width:cols*opt.w,height:rows*opt.h}});p.on('console',m=>console.log(m.text()));p.on('pageerror',e=>console.log('ERR',e.message));
await p.route('http://x/**',r=>{const u=new URL(r.request().url()).pathname;if(u==='/')return r.fulfill({contentType:'text/html',body:'<body style="margin:0;display:flex;flex-wrap:wrap">'});r.fulfill({contentType:'text/javascript',body:fs.readFileSync(path.join(THREE,u))})});
await p.goto('http://x/');
await p.evaluate(async({dados,opt})=>{const T=await import('http://x/three.module.js');const D=Math.PI/180;
 const mol=(e,t)=>{if(typeof e==='number')return e;let s=String(e).toLowerCase().replace(/math\.(sin|cos)\(/g,'M.$1(').replace(/math\./g,'M.').replace(/(query|q)\.(life_time|anim_time)/g,'t').replace(/(query|q)\.modified_move_speed/g,'mv').replace(/(query|q)\.modified_distance_moved/g,'(t*4)').replace(/(query|q)\.[a-z_]+(\([^)]*\))?/g,'0').replace(/(variable|v)\.[a-z_]+/g,'0').replace(/\?\?/g,'||');
  const M={...Object.fromEntries(Object.getOwnPropertyNames(Math).map(k=>[k,Math[k]])),sin:x=>Math.sin(x*D),cos:x=>Math.cos(x*D),clamp:(a,b,c)=>Math.min(c,Math.max(b,a)),lerp:(a,b,c)=>a+(b-a)*c,mod:(a,b)=>a%b};
  try{return new Function('M','t','mv','return +('+s+')')(M,t,opt.mv??0)}catch(x){console.log('molang',s);return 0}};
 const vec=(v,t)=>Array.isArray(v)?v.map(x=>mol(x,t)):[0,0,0].map(()=>mol(v,t));
 const canal=(c,t,len)=>{if(c==null)return null;if(typeof c!=='object'||Array.isArray(c))return vec(c,t);const ks=Object.keys(c).map(Number).sort((a,b)=>a-b);const raw=k=>{const s=Object.keys(c).find(x=>+x===k);let v=c[s];if(v&&!Array.isArray(v)&&typeof v==='object')v=v.post||v.pre;return vec(v,t)};
  if(t<=ks[0])return raw(ks[0]);for(let i=0;i<ks.length-1;i++)if(t<=ks[i+1]){let f=(t-ks[i])/(ks[i+1]-ks[i]);f=f*f*(3-2*f);const a=raw(ks[i]),b=raw(ks[i+1]);return a.map((x,j)=>x+(b[j]-x)*f)}return raw(ks.at(-1))};
 for(const d of dados){const g=d.g,tw=g.description.texture_width,th=g.description.texture_height;
  const img=new Image();img.src=d.tex;await img.decode();const cv=document.createElement('canvas');cv.width=img.width;cv.height=img.height;const cx=cv.getContext('2d',{willReadFrequently:true});cx.drawImage(img,0,0);const id=cx.getImageData(0,0,cv.width,cv.height);
  const em=new Uint8ClampedArray(id.data.length);for(let i=0;i<em.length;i+=4){const a=id.data[i+3];const e=opt.full||(a>0&&a<40&&!opt.blend);for(let k=0;k<3;k++)em[i+k]=e?id.data[i+k]:0;em[i+3]=255;if(a>0&&!opt.blend)id.data[i+3]=255}
  const mk=x=>{const t=new T.DataTexture(x,cv.width,cv.height);t.magFilter=t.minFilter=T.NearestFilter;t.colorSpace=T.SRGBColorSpace;t.flipY=false;t.needsUpdate=true;return t};
  const mat=opt.full?new T.MeshBasicMaterial({map:mk(id.data),transparent:!!opt.blend,side:opt.side==='front'?T.FrontSide:T.DoubleSide,alphaTest:opt.blend?.01:.5}):new T.MeshLambertMaterial({map:mk(id.data),emissiveMap:mk(em),emissive:0xffffff,side:T.DoubleSide,alphaTest:opt.blend?.01:.5,transparent:!!opt.blend});
  const sc=new T.Scene();if(!opt.alfa)sc.background=new T.Color(opt.bg);sc.add(new T.AmbientLight(0xffffff,1.9));const L=new T.DirectionalLight(0xffffff,1.9);L.position.set(3,6,-5);sc.add(L);
  const root=new T.Group();sc.add(root);const B={};const piv={};
  for(const b of g.bones){const G=new T.Group();G.rotation.order='ZYX';B[b.name]=G;piv[b.name]=b.pivot||[0,0,0]}
  for(const b of g.bones){const G=B[b.name],pv=piv[b.name],pp=b.parent&&piv[b.parent]||[0,0,0];const r=[...(b.rotation||[0,0,0])],ps=[0,0,0],s=[1,1,1];
   for(const a of d.anims){let t=d.t;if(a.loop===true&&a.animation_length)t%=a.animation_length;const c=a.bones[b.name];if(!c)continue;const x=canal(c.rotation,t),y=canal(c.position,t),z=canal(c.scale,t);if(x)for(let i=0;i<3;i++)r[i]+=x[i];if(y)for(let i=0;i<3;i++)ps[i]+=y[i];if(z)for(let i=0;i<3;i++)s[i]*=z[i]}
   G.position.set(-(pv[0]-pp[0])-ps[0],pv[1]-pp[1]+ps[1],pv[2]-pp[2]+ps[2]);G.rotation.set(-r[0]*D,-r[1]*D,r[2]*D);G.scale.set(...s.map(x=>x||1e-5));(b.parent&&B[b.parent]||root).add(G);
   for(const c of b.cubes||[]){const f=c.inflate||0,[sx,sy,sz]=c.size.map(x=>x+2*f);const geo=new T.BufferGeometry(),P=[],U=[],N=[],I=[];const x=sx/2,y=sy/2,z=sz/2;
    const F={north:[[x,y,-z],[-x,y,-z],[-x,-y,-z],[x,-y,-z],[0,0,-1]],south:[[-x,y,z],[x,y,z],[x,-y,z],[-x,-y,z],[0,0,1]],east:[[x,y,z],[x,y,-z],[x,-y,-z],[x,-y,z],[1,0,0]],west:[[-x,y,-z],[-x,y,z],[-x,-y,z],[-x,-y,-z],[-1,0,0]],up:[[-x,y,-z],[x,y,-z],[x,y,z],[-x,y,z],[0,1,0]],down:[[-x,-y,z],[x,-y,z],[x,-y,-z],[-x,-y,-z],[0,-1,0]]};
    for(const k in c.uv){const q=F[k],u=c.uv[k].uv,w=c.uv[k].uv_size,n=P.length/3;for(let i=0;i<4;i++){P.push(...q[i]);N.push(...q[4])}const a=u[0]/tw,b2=u[1]/th,c2=(u[0]+w[0])/tw,d2=(u[1]+w[1])/th;U.push(a,b2,c2,b2,c2,d2,a,d2);I.push(n,n+3,n+2,n,n+2,n+1)}
    geo.setAttribute('position',new T.Float32BufferAttribute(P,3));geo.setAttribute('normal',new T.Float32BufferAttribute(N,3));geo.setAttribute('uv',new T.Float32BufferAttribute(U,2));geo.setIndex(I);
    const me=new T.Mesh(geo,mat);const cp=c.pivot||pv,cr=c.rotation||[0,0,0];const W=new T.Group();W.rotation.order='ZYX';W.position.set(-(cp[0]-pv[0]),cp[1]-pv[1],cp[2]-pv[2]);W.rotation.set(-cr[0]*D,-cr[1]*D,cr[2]*D);const o=c.origin;me.position.set(-(o[0]+c.size[0]/2-cp[0]),o[1]+c.size[1]/2-cp[1],o[2]+c.size[2]/2-cp[2]);W.add(me);G.add(W)}}
  const bb=new T.Box3().setFromObject(root),ce=bb.getCenter(new T.Vector3()),R=bb.getSize(new T.Vector3()).length()/2;const cam=new T.PerspectiveCamera(opt.fov||35,opt.w/opt.h,.1,1e5);
  if(opt.dentro){cam.position.set(0,opt.olho??26,0);cam.lookAt(Math.sin(opt.yaw*D)*100,(opt.olho??26)+Math.sin(opt.pitch*D)*100,-Math.cos(opt.yaw*D)*100)}else{const dist=R/Math.sin(17.5*D)/opt.zoom*.92;cam.position.set(ce.x-Math.sin(opt.yaw*D)*Math.cos(opt.pitch*D)*dist,ce.y+Math.sin(opt.pitch*D)*dist,ce.z-Math.cos(opt.yaw*D)*Math.cos(opt.pitch*D)*dist);cam.lookAt(ce);if(opt.roll)cam.rotateZ(opt.roll*D)}
  const re=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,alpha:!!opt.alfa});re.setSize(opt.w,opt.h);document.body.appendChild(re.domElement);re.render(sc,cam)}
},{dados,opt});await p.waitForTimeout(150);await p.screenshot({path:out,omitBackground:!!opt.alfa});await b.close()})().catch(e=>{console.error(e);process.exit(1)});
