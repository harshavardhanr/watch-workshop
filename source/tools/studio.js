/*STUDIO>*/
// Studio look (after SECTOR 01): HDR softbox reflections, a shadow-casting key light and machined finishes.
// Long bright strips make polished edges flash against satin faces; brushed and turned grain is painted
// procedurally and mapped by projection, since the CAD meshes carry no texture coordinates.
function WWStudio(THREE,renderer,scene,k){
  const tex=[],ss=(x,a,b)=>{const t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t)};
  const w=512,h=256,data=new Float32Array(w*h*4);
  const P=[[0.95,0.67,0.049,0.26,4.9],[0.60,0.48,0.025,0.35,4.8],[0.43,0.65,0.11,0.12,3.6],[0.81,0.22,0.18,0.045,2.1],[0.15,0.36,0.04,0.27,3.6],[0.71,0.87,0.24,0.065,3.4],[0.28,0.73,0.09,0.18,2.2]];
  for(let i=0;i<w*h;i++){const u=i%w/w,v=Math.floor(i/w)/h;let L=0.035+0.11*v;
    for(const [cx,cy,dx,dy,pw] of P){const d=Math.max(Math.abs((u-cx)/dx),Math.abs((v-cy)/dy));L+=pw*ss(1-d,0,0.32)}
    data[i*4]=L;data[i*4+1]=L*1.015;data[i*4+2]=L*1.05;data[i*4+3]=1}
  const eq=new THREE.DataTexture(data,w,h,THREE.RGBAFormat,THREE.FloatType);eq.mapping=THREE.EquirectangularReflectionMapping;eq.needsUpdate=true;
  const pm=new THREE.PMREMGenerator(renderer),env=pm.fromEquirectangular(eq).texture;eq.dispose();pm.dispose();tex.push(env);
  scene.environment=env;scene.environmentRotation=new THREE.Euler(-Math.PI/2,0,0);   // the softboxes sit round the dial's axis, as in the reference
  renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.0;
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
  scene.add(new THREE.HemisphereLight(0xfffbf7,0xa5aec1,0.39));
  const key=new THREE.DirectionalLight(0xffffff,1.6);key.position.set(24*k,54*k,-60*k);key.castShadow=true;
  const sc=key.shadow.camera,r=32*k;sc.left=-r;sc.right=r;sc.top=r;sc.bottom=-r;sc.near=1;sc.far=200*k;
  key.shadow.mapSize.set(2048,2048);key.shadow.bias=-0.0001;key.shadow.normalBias=0.03;key.shadow.radius=2;scene.add(key);
  const rim=new THREE.DirectionalLight(0xffffff,1.3);rim.position.set(24*k,-32*k,20*k);scene.add(rim);
  const paint=(n,f)=>{const c=document.createElement('canvas');c.width=c.height=n;f(c.getContext('2d'),n);
    const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=renderer.capabilities.getMaxAnisotropy();tex.push(t);return t};
  const grain=paint(512,(g,n)=>{g.fillStyle='#d8d8d8';g.fillRect(0,0,n,n);let sd=234;
    for(let i=0;i<12000;i++){sd=(sd*16807)%2147483647;const l=191+sd%50;g.fillStyle=`rgb(${l},${l},${l})`;const x=sd%n,y=Math.floor(sd/n)%n;g.fillRect(x,y,135,1);if(x+135>n)g.fillRect(x-n,y,135,1)}});
  grain.wrapS=grain.wrapT=THREE.RepeatWrapping;
  const turned=paint(1024,(g,n)=>{const q=n/2;g.translate(q,q);const gr=g.createRadialGradient(0,0,0,0,0,q);
    for(let i=0;i<=96;i++)gr.addColorStop(i/96,i%2?'#d2d2d2':'#ffffff');g.fillStyle=gr;g.fillRect(-q,-q,n,n);
    const cg=g.createConicGradient(0.3,0,0);for(let i=0;i<=8;i++)cg.addColorStop(i/8,i%2?'rgba(255,250,230,.18)':'rgba(40,30,20,.17)');g.fillStyle=cg;g.fillRect(-q,-q,n,n)});
  // box projection by each vertex's normal (mm); 'plate' maps the plate's top centred, for the turned rings
  const uvs=(geo,plate)=>{const p=geo.attributes.position,nm=geo.attributes.normal;if(!p||!nm||geo.attributes.uv)return;
    geo.computeBoundingBox();const b=geo.boundingBox,cx=(b.min.x+b.max.x)/2,cz=(b.min.z+b.max.z)/2,D=Math.max(b.max.x-b.min.x,b.max.z-b.min.z)||1,a=new Float32Array(p.count*2);
    for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),ax=Math.abs(nm.getX(i)),ay=Math.abs(nm.getY(i)),az=Math.abs(nm.getZ(i)),top=ay>=ax&&ay>=az;
      if(plate&&top){a[2*i]=(x-cx)/D+0.5;a[2*i+1]=(z-cz)/D+0.5}
      else{const [u,v]=top?[x,z]:ax>=az?[z,y]:[x,y];a[2*i]=u/14;a[2*i+1]=v/3}}
    geo.setAttribute('uv',new THREE.BufferAttribute(a,2))};
  // finish families: [colour or null to keep the model's, metalness, roughness, texture]
  const F={steel:[null,1,0.22,grain],movt:[null,0.9,0.4,grain],dial:[null,0,0.44],print:[null,0,0.55],lume:[null,0,0.62],hand:[null,null,0.22],
    rubber:['#151515',0,0.85],gem:[null,0.1,0.08],plate:['#dcb57a',0.82,0.34,turned],brass:['#e2bc7e',0.85,0.2],polish:['#e3e5e8',1,0.14],
    ruby:['#bd1341',0.24,0.17],satin:['#d8d9d7',0.8,0.34,grain],mirror:['#e4e7ed',1,0.1],blued:['#1d3a5f',0.7,0.25],gun:['#50545a',0.9,0.3],gilt:['#e2bc7e',0.8,0.32,grain]};
  const CLS=[[/_jewel$/,'ruby'],[/gasket|oring/,'rubber'],[/^cabochon$/,'gem'],[/^(case|caseback|crown|clamps|casing_ring|posts_stem|movement_ring)$/,'steel'],[/^movement$/,'movt'],
    [/^dial$/,'dial'],[/^dial_print/,'print'],[/^(dial_spacer|.*_spring_block)$/,'gun'],[/^lume_|_fill$/,'lume'],[/^hand_/,'hand'],[/^module_plate$/,'plate'],
    [/^hour_snail$/,'brass'],[/^minute_snail$/,'polish'],[/_lever$/,'satin'],[/_arbor$/,'mirror'],[/_(lever_screw|spring)$/,'blued'],[/_cock$/,'gilt']];
  const look=o=>{const n=o.name;
    if(/^crystal(_dome)?$/.test(n)){const m=new THREE.MeshPhysicalMaterial({color:0xcfe0f2,transparent:true,opacity:0.07,depthWrite:false,roughness:0.06,metalness:0.2,clearcoat:1,side:THREE.DoubleSide});
      o.material.dispose();o.material=m;o.castShadow=o.receiveShadow=false;return}
    const c=CLS.find(([re])=>re.test(n)),m=o.material;o.castShadow=o.receiveShadow=true;if(!c)return;
    const [col,me,ro,map]=F[c[1]];if(col)m.color.set(col);if(me!==null)m.metalness=me;
    m.roughness=c[1]==='hand'?Math.min(m.roughness,ro):ro;
    if(map){uvs(o.geometry,map===turned);m.map=map}m.needsUpdate=true};
  return {look,dispose(){tex.forEach(t=>t.dispose())}};
}

window.WWStudio=WWStudio;
