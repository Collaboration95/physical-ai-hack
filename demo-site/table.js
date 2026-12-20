import {RoundedBoxGeometry} from './rounded.js';

// Coordinates in metres. A broad live-edge slab around the original arm mount.
export function makeTable(T) {
  const root=new T.Group();root.name='high desk';
  const {PI,sin,cos}=Math;
  const vec=(...a)=>new T.Vector3(...a);
  const set=(p,m,x=0,y=0,z=0)=>{p.add(m);m.position.set(x,y,z);return m};
  const group=(p,name,...xyz)=>{const m=set(p,new T.Group(),...xyz);m.name=name;return m};
  const mat=(color,roughness=.6,metalness=.04,props={})=>new T.MeshStandardMaterial({color,roughness,metalness,...props});
  const mesh=(p,g,m,...xyz)=>{const s=new T.Mesh(g,m);s.castShadow=true;s.receiveShadow=true;return set(p,s,...xyz)};
  const box=(p,m,x,y,z,w,h,d,r=0)=>mesh(p,r?new RoundedBoxGeometry(w,h,d,1,r):new T.BoxGeometry(w,h,d),m,x,y,z);
  const cy=(p,m,x,y,z,r,h,b=r)=>mesh(p,new T.CylinderGeometry(r,b,h,24),m,x,y,z);
  const rod=(p,m,a,b,r)=>{const A=vec(...a),B=vec(...b);const o=cy(p,m,...A.clone().lerp(B,.5).toArray(),r,A.distanceTo(B));o.quaternion.setFromUnitVectors(vec(0,1,0),B.sub(A).normalize());return o};
  const wire=(p,m,r,pts)=>mesh(p,new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(a=>vec(...a))),pts.length*7,r,7,false),m);
  let seed=32421;const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
  const canvas=(w,h,draw)=>{const can=document.createElement('canvas');can.width=w;can.height=h;draw(can.getContext('2d'),w,h);
    const tx=new T.CanvasTexture(can);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=8;return tx;};
  const ao=canvas(128,128,c=>{const r=c.createRadialGradient(64,64,1,64,64,64);r.addColorStop(0,'#210e04');r.addColorStop(.41,'#210e04ba');r.addColorStop(1,'#210e0400');c.fillStyle=r;c.fillRect(0,0,128,128)});
  function shade(p,x,z,w,d,opacity=.42,y=.001){const m=mesh(p,new T.PlaneGeometry(w,d),new T.MeshBasicMaterial({map:ao,transparent:true,opacity,depthWrite:false}),x,y,z);m.castShadow=m.receiveShadow=false;m.rotation.x=-PI/2;return m}
  const gun=mat(0x303438,.34,.48),black=mat(0x141820,.42,.18),nickel=mat(0xabb0b5,.31,.64),trim=mat(0x61656c,.37,.49),graph=mat(0x20222b,.55),al=mat(0x88929c,.37,.53),sil=mat(0xfff0d3,.52);
  const lens=mat(0x193d5c,.15,.46), led=mat(0x63ffce,.3,0,{emissive:0x21c487}), strand=mat(0xeae3d1);
  const grain=canvas(2048,832,(c,w,h)=>{
    const stop=[[0,'#e89e47'],[.028,'#f3bb67'],[.11,'#e8af5c'],[.145,'#bf7837'],[.20,'#a85b2d'],[.51,'#a35d30'],[.7,'#ad6532'],[.82,'#b86c31'],[.90,'#c17b3c'],[.948,'#e7a957'],[1,'#f7bb67']];
    const knots=[[1530,714,1.4],[218,164,.96],[807,747,.47],[1810,96,.4],[735,62,.5]];
    function distort(x,y){
      let f=sin(.007*x+y*.009)*5+sin(x*.016+y*.006)*2.2+sin(y*.036+.004*x)*3.3+cos(x*.029+y*.066)*.9;
      for(const [a,b,k] of knots){const dy=y-b,dx=(x-a)*.39;f+=Math.tanh(dy*.12)*Math.exp(-(dx*dx+dy*dy)/(2000*k*k))*31*k}return f
    }
    const g=c.createLinearGradient(0,0,0,h);for(let [u,col] of stop)g.addColorStop(u,col);c.fillStyle=g;c.fillRect(0,0,w,h);
    for(let y=-32;y<870;y+=1.9){
      const phase=rand()*6;
      c.beginPath();for(let x=-2;x<=2060;x+=7)c.lineTo(x,y+distort(x,y)+rand()*.65+sin(x*.003+phase)*1.9);
      c.globalAlpha=.02+rand()*.145;c.lineWidth=.3+rand()**3*5;c.strokeStyle=rand()<.46?'#64260e':'#ffdd92';c.stroke();
    }
    for(const [x,y,k] of knots){c.save();c.translate(x,y);c.rotate(-.07);c.scale(k,k);for(let a=32;a>0;a-=1.2){c.beginPath();c.ellipse(0,0,a*1.65,a*.60,.1*sin(a/11),0,PI*2);c.strokeStyle=a%3>1.1?'#532411':'#faad6b';c.globalAlpha=.28+rand()*.23;c.lineWidth=1.8;c.stroke()} c.restore()}
    for(let i=0;i<4100;i++){let x=rand()*w,y=rand()*h;c.fillStyle=rand()>.55?'#461f0b':'#fff2b4';c.globalAlpha=.04+rand()*.14;c.fillRect(x,y,rand()*22,.35+rand()*.8)}
  });
  const slab=new T.BoxGeometry(2.15,.066,.87,108,6,40);
  const P=slab.attributes.position,N=slab.attributes.normal,U=slab.attributes.uv;
  const clamp=(x,k)=>Math.min(k,Math.max(-k,x));
  for(let i=0;i<P.count;i++){
    const x=P.getX(i),y=P.getY(i),z=P.getZ(i),r=.016;
    const d=vec(x-clamp(x,1.075-r),y-clamp(y,.033-r),z-clamp(z,.435-r)).normalize();
    const u=clamp(x,1.075-r)+r*d.x,v=clamp(y,.033-r)+r*d.y,s=clamp(z,.435-r)+r*d.z;
    const edge=sin(x*6+z*4)*.009+sin(x*13+z*3)*.005+sin(x*23-z*3)*.002+sin(39*x-2*z)*.0017+.017*Math.exp(-((x-.53)**2)*70);
    P.setXYZ(i,u,v,s+edge*(s/.435)**4);N.setXYZ(i,...d.toArray());U.setXY(i,.5+x/2.15,.5-z/.87+Math.sign(z)*(.033-y)*.29);
  }
  const wood=mat(0xfff8ef,.445,0,{map:grain,bumpMap:grain,bumpScale:.00045});
  mesh(root,slab,wood,0,-.033,0).name='live edge';
  const feet=group(root,'trestles');
  for(const x of [-.836,.836]){
    box(feet,gun,x,-.082,0,.088,.032,.78,.004);
    box(feet,gun,x,-1.008,0,.053,.046,.74,.005);
    for(const z of [-.342,.342]){
      box(feet,gun,x,-.537,z,.053,.933,.053,.004);
      cy(feet,black,x,-1.035,z,.022,.010);
      for(const y of [-.125,-.985])cy(feet,trim,x+Math.sign(x)*.027,y,z,.006,.004).rotation.z=PI/2;
      shade(feet,x,z,.26,.27,.39,-1.0385);
    }
  }
  for(const z of [-.286,.286])box(feet,gun,0,-.09,z,1.63,.048,.042,.003);
  box(feet,gun,0,-.83,-.12,1.67,.042,.035,.003);
  for(const x of [-.836,.836])box(feet,gun,x,-.83,0,.047,.042,.675,.004);
  
  // An open laptop on the right with a tiny editor on its screen.
  const lap=group(root,'laptop',.56,.002,.083);lap.rotation.y=-.43;
  shade(lap,0,0,.60,.42,.53,-.001);
  box(lap,al,0,.009,0,.355,.016,.242,.007);
  box(lap,trim,0,.017,.074,.127,.001,.074,.0004);
  box(lap,al,0,.0177,.074,.124,.00075,.071);
  const keyTexture=canvas(660,256,c=>{
    c.fillStyle='#878f96';c.fillRect(0,0,660,256);c.fillStyle='#202530';
    for(let row=0;row<6;row++)for(let k=0;k<15;k++){let x=44*k;
      if(row===5&&k>3&&k<10)continue;
      c.beginPath();c.roundRect(x+1,42*row,40+(row===5&&k===3?264:0),38,5);c.fill();
      c.fillStyle='#b3b9be';c.fillRect(x+17,42*row+15,7,6);c.fillStyle='#202530'}
  });
  mesh(lap,new T.PlaneGeometry(.315,.121),mat(0xffffff,.55,0,{map:keyTexture}),0,.0178,-.038).rotation.x=-PI/2;
  const hinge=group(lap,'display',0,.012,-.114);hinge.rotation.x=-.29;
  box(hinge,al,0,.113,0,.355,.226,.01,.005);
  box(hinge,black,0,.113,.005,.351,.222,.003,.001);
  const screen=canvas(660,406,(c,w,h)=>{
    c.fillStyle='#141820';c.fillRect(0,0,w,h);c.fillStyle='#282e3c';c.fillRect(0,0,w,23);c.fillRect(0,23,129,360);
    ['#ff634d','#eabc43','#76d693'].forEach((s,i)=>{c.fillStyle=s;c.beginPath();c.arc(12+i*14,11,4,0,7);c.fill()});
    for(let y=39;y<367;y+=17){c.fillStyle='#8194b2';c.fillRect(15,y,rand()*61+24,5)}
    const colors=['#82b8de','#e1af6a','#6cd4c5','#bc88e5','#b2c8d3'];
    for(let j=0;j<24;j++){let begin=145+(j%5)*14;for(let i=0;i<2+rand()*6;i++){let span=12+rand()*63;c.fillStyle=colors[Math.floor(rand()*5)];c.fillRect(begin,j*14+43,span,5);begin+=span+9}}
    c.fillStyle='#637fad';c.fillRect(0,389,w,17);
  });
  mesh(hinge,new T.PlaneGeometry(.333,.203),new T.MeshBasicMaterial({map:screen,toneMapped:false}),0,.112,.0068).castShadow=false;
  cy(hinge,lens,0,.218,.007,.0025,.002).rotation.x=PI/2;
  // White adapter and charging cord.
  const props=group(root,'props');
  box(props,sil,.306,.013,.25,.087,.023,.045,.006).rotation.y=.2;
  wire(props,strand,.003,[[.347,.014,.244],[.406,.007,.241],[.447,.006,.194],[.416,.009,.147],[.39,.011,.101],[.38,.014,.075]]);
  wire(props,strand,.0026,[[.264,.014,.258],[.18,.005,.30],[.171,.006,.395],[.176,-.018,.455],[.19,-.22,.47],[.274,-.25,.474],[.337,-.024,.467],[.35,.004,.404],[.354,.004,.33],[.333,.005,.291]]);


  const brown=mat(0x963034,.66),paper=mat(0xeee8d9,.78),ochre=mat(0xffb633),blue=mat(0x1559c4);
  function cup(x,z,finish){
    const c=group(props,'paper cup',x,0,z);shade(c,0,0,.16,.14,.53);
    cy(c,finish,0,.056,0,.046,.112,.033);
    cy(c,sil,0,.004,0,.035,.008);cy(c,sil,0,.112,0,.048,.007);
    cy(c,mat(0x432114,.23),0,.1156,0,.043,.001);
    if(finish===brown){cy(c,paper,0,.103,0,.0455,.002);cy(c,paper,0,.019,0,.036,.002)}
  }
  cup(.766,-.24,brown);cup(-.83,.16,paper);
  const note=group(props,'notebook',-.73,.002,-.139);note.rotation.y=.21;
  shade(note,0,0,.47,.4,.51);box(note,gun,0,.011,0,.24,.021,.31,.006);
  box(note,paper,.001,.023,0,.237,.013,.301,.004);box(note,ochre,-.019,.031,.043,.09,.002,.097).rotation.y=.23;
  box(note,graph,-.088,.032,0,.012,.003,.297);
  const marker=group(props,'marker',-.56,.009,.139);marker.rotation.y=-.52;
  rod(marker,paper,[-.056,0,0],[.062,0,0],.009);rod(marker,blue,[-.087,0,0],[-.05,0,0],.0105);
  rod(marker,blue,[.06,0,0],[.067,0,0],.009);
  box(props,ochre,.482,.002,-.23,.081,.004,.077,.001).rotation.y=.113;
  box(props,mat(0xb68b5a),-.936,.047,-.212,.18,.094,.21,.005);
  box(props,mat(0xd3b080),-.936,.095,-.212,.043,.002,.21);
  const cam=group(root,'webcam',-.49,0,.007);
  for(let a=0;a<3;a++){
    const ang=a*2*PI/3+.3,x=.094*cos(ang),z=.094*sin(ang);
    rod(cam,gun,[0,.109,0],[x,.007,z],.006);
    cy(cam,black,x,.007,z,.009,.014);shade(cam,x,z,.045,.045,.46)
  }
  cy(cam,black,0,.154,0,.009,.102);cy(cam,trim,0,.164,0,.011,.016);
  const camHead=group(cam,'webcam head',0,.221,0);camHead.rotation.order='YXZ';camHead.rotation.y=1.44;camHead.rotation.x=.33;
  box(camHead,black,0,0,0,.11,.042,.039,.013);
  for(const [m,r,z] of [[trim,.021,.021],[graph,.017,.026],[lens,.012,.029]])cy(camHead,m,0,0,z,r,.006).rotation.x=PI/2;
  box(camHead,led,.038,0,.02,.006,.003,.001);
  wire(cam,graph,.0028,[[-.02,0,.003],[-.055,.009,.013],[-.059,.103,.026],[-.04,.213,.01],[-.014,.218,0]]);
  wire(props,black,.0029,[[-.51,.004,.01],[-.66,.003,.045],[-.89,.005,.022],[-1.07,-.014,.038],[-1.087,-.217,.065],[-1.03,-.5,.099],[-.939,-.43,.043],[-.913,-.072,.023]]);
  
  // Tripod positioned behind the arm. Narrow boom and phone face the tower from above.
  const rig=group(root,'rig',.226,0,-.236);
  for(let a=0;a<3;a++){
    let t=a*2*PI/3-.48,x=.143*cos(t),z=.143*sin(t);
    rod(rig,gun,[0,.161,0],[x,.008,z],.008);
    cy(rig,black,x,.006,z,.013,.012);shade(rig,x,z,.067,.053,.49);
    rod(rig,trim,[0,.078,0],[x*.7,.056,z*.7],.003);
  }
  cy(rig,black,0,.212,0,.013,.331);
  cy(rig,trim,0,.492,0,.008,.284);
  for(let y of [.08,.158,.362,.622])cy(rig,black,0,y,0,.018,.031);
  const pivot=group(rig,'boom',0,.633,0);pivot.rotation.y=-2.34;
  rod(pivot,black,[-.054,0,0],[.40,0,0],.009);
  cy(pivot,gun,0,0,0,.022,.045).rotation.x=PI/2;
  cy(pivot,nickel,0,0,.024,.011,.008).rotation.x=PI/2;
  rod(pivot,gun,[.39,0,0],[.39,-.056,0],.009);
  const phone=group(pivot,'phone',.39,-.054,0);phone.rotation.y=2.34;
  box(phone,nickel,0,0,0,.168,.012,.081,.006);box(phone,graph,0,-.005,0,.164,.005,.078,.002);
  box(phone,black,0,.007,0,.163,.003,.078,.0015);
  box(phone,gun,0,.014,0,.028,.012,.094,.004);
  for(const z of [-.043,.043])box(phone,black,0,.003,z,.028,.029,.01,.004);
  box(phone,trim,-.056,-.009,0,.043,.007,.045,.003);
  for(const [x,z] of [[-.065,-.011],[-.065,.011],[-.048,0]]){
    cy(phone,black,x,-.013,z,.010,.005);cy(phone,lens,x,-.016,z,.007,.002)
  }
  wire(rig,black,.0025,[[-.281,.58,.207],[-.283,.62,.21],[-.202,.623,.183],[-.036,.634,.034],[.012,.61,0],[.016,.47,-.026],[.005,.28,-.012],[.003,.078,-.022],[.034,.008,-.034],[.113,.004,.033],[.158,.005,.176]]);
  return root;
}

