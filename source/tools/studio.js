/*STUDIO>*/
// Studio look (after SECTOR 01): HDR softbox reflections, a shadow-casting key light and machined finishes.
// Long bright strips make polished edges flash against satin faces; brushed and turned grain is painted
// procedurally and mapped by projection, since the CAD meshes carry no texture coordinates.
function WWStudio(THREE,renderer,scene,k){
  const tex=[],ss=(x,a,b)=>{const t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t)};
  // A dark studio built for the viewer's camera (which sits at longitude 58°, 35° up): two tall strip lights give crisp
  // edge highlights, a soft overhead panel behind the watch shades the top faces, and a low card behind the camera
  // and a pale floor in front lift the sides facing you. Everything else stays dark, so polished steel reads as steel rather than white.
  const w=512,h=256,data=new Float32Array(w*h*4),wrap=d=>((d+540)%360)-180;
  const BOX=[[0,-90,360,32,1.1],[150,-30,6,22,2.2],[58,-32,80,26,0.85],[-122,52,42,22,2.4],[150,24,5,28,7.0],[-58,20,4,24,4.5],[58,12,75,16,1.25],[20,70,30,12,1.0]];   // lon, lat, half-width, half-height (deg), radiance
  for(let i=0;i<w*h;i++){const lon=(i%w/w-0.5)*360,lat=(Math.floor(i/w)/h-0.5)*180;
    let L=lat<0?0.03+0.16*Math.pow(-lat/90,1.5):0.018+0.045*lat/90;   // the floor brightens towards a soft panel underneath, for views of the caseback
    for(const [bl,bt,hw,hh,pw] of BOX){const d=Math.max(Math.abs(wrap(lon-bl))/hw,Math.abs(lat-bt)/hh);L+=pw*ss(1-d,0,0.35)}
    data[i*4]=L;data[i*4+1]=L*1.01;data[i*4+2]=L*1.04;data[i*4+3]=1}
  const eq=new THREE.DataTexture(data,w,h,THREE.RGBAFormat,THREE.FloatType);eq.mapping=THREE.EquirectangularReflectionMapping;eq.needsUpdate=true;
  const pm=new THREE.PMREMGenerator(renderer),env=pm.fromEquirectangular(eq).texture;eq.dispose();pm.dispose();tex.push(env);
  scene.environment=env;
  renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.15;
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
  scene.add(new THREE.HemisphereLight(0xffffff,0x1c1c1c,0.30));
  // key from upper left, so the hands throw short shadows across the dial towards you
  const key=new THREE.DirectionalLight(0xfff8f0,2.6),kd=new THREE.Vector3(-0.557,0.766,0.321);key.position.copy(kd).multiplyScalar(90*k);key.castShadow=true;
  const sc=key.shadow.camera,r=34*k;sc.left=-r;sc.right=r;sc.top=r;sc.bottom=-r;sc.near=1;sc.far=220*k;
  key.shadow.mapSize.set(2048,2048);key.shadow.bias=-0.0002;key.shadow.normalBias=0.025;scene.add(key);
  const fill=new THREE.DirectionalLight(0xe8eeff,0.45);fill.position.set(60*k,25*k,-10*k);scene.add(fill);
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
  // contact shadow under the watch: a soft dark blob plus a plane that catches the key light's shadow
  const ground=new THREE.Group();ground.visible=false;scene.add(ground);
  const blob=paint(256,(g,n)=>{const q=n/2,gr=g.createRadialGradient(q,q,0,q,q,q);gr.addColorStop(0,'rgba(0,0,0,0.75)');gr.addColorStop(0.45,'rgba(0,0,0,0.38)');gr.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=gr;g.fillRect(0,0,n,n)});
  const place=root=>{const bb=new THREE.Box3().setFromObject(root),c=bb.getCenter(new THREE.Vector3()),sz=bb.getSize(new THREE.Vector3()),R=Math.max(sz.x,sz.z);
    ground.clear();
    const b=new THREE.Mesh(new THREE.PlaneGeometry(R*1.35,R*1.35),new THREE.MeshBasicMaterial({map:blob,transparent:true,depthWrite:false,opacity:0.55}));
    const sh=new THREE.Mesh(new THREE.PlaneGeometry(R*3,R*3),new THREE.ShadowMaterial({opacity:0.32,depthWrite:false}));
    for(const m of [b,sh]){m.rotation.x=-Math.PI/2;m.position.set(c.x,bb.min.y-0.03,c.z);ground.add(m)}
    sh.receiveShadow=true;sh.position.y-=0.01;b.renderOrder=-1;ground.visible=true};
  return {look,ground,place,dispose(){tex.forEach(t=>t.dispose())}};
}

window.WWStudio=WWStudio;
