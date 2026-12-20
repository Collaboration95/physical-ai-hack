// Architectural cutaway from demo/3d/src, adapted for the measured SO-101 replay.
import * as T from './three.module.min.js'
import {RoundedBoxGeometry} from './rounded.js'
import {makeTable} from './table.js'
import {makeHackTable} from './furniture.js'
const pi=Math.PI, v=(...q)=>new T.Vector3(...q), sin=Math.sin, cos=Math.cos;
let seed=171;
function rnd(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
function group(p,x=0,y=0,z=0){let m=new T.Group();p.add(m);m.position.set(x,y,z);return m}
const mats=new Map(),geos=new Map();
function mat(c,metal=0,r=.72){if(c?.isMaterial)return c;let key=c+':'+metal+':'+r;if(!mats.has(key))mats.set(key,new T.MeshStandardMaterial({color:c,roughness:r,metalness:metal}));return mats.get(key)}
function mesh(p,g,c,x,y,z,shadow=true){let m=new T.Mesh(g,mat(c));m.position.set(x,y,z);m.castShadow=shadow;m.receiveShadow=true;p.add(m);return m}
function box(p,c,x,y,z,w,h,d,r=0){let k=[w,h,d,r].join('|');if(!geos.has(k))geos.set(k,r?new RoundedBoxGeometry(w,h,d,2,r):new T.BoxGeometry(w,h,d));return mesh(p,geos.get(k),c,x,y,z)}
function cyl(p,c,x,y,z,r,h,r2=r,n=20){return mesh(p,new T.CylinderGeometry(r,r2,h,n),c,x,y,z)}
function rod(p,c,a,b,r){a=v(...a);b=v(...b);let mid=a.clone().lerp(b,.5),m=cyl(p,c,mid.x,mid.y,mid.z,r,a.distanceTo(b),r,10);m.quaternion.setFromUnitVectors(v(0,1,0),b.sub(a).normalize());return m}
function tube(p,c,points,r){const path=new T.CatmullRomCurve3(points.map(a=>v(...a)));return mesh(p,new T.TubeGeometry(path,Math.max(20,points.length*5),r,7,false),c,0,0,0)}
function texture(w,h,draw){let canvas=document.createElement('canvas');canvas.width=w;canvas.height=h;let g=canvas.getContext('2d');draw(g,w,h);let m=new T.CanvasTexture(canvas);m.colorSpace=T.SRGBColorSpace;m.anisotropy=8;return m}
const ink=0x202c2e, teak=0x87533b,vanilla=0xfcf1d9, pewter=mat(0x68737b,.48,.43),brick=0xd54e26;
const tint=texture(128,128,g=>{let fill=g.createRadialGradient(64,64,0,64,64,64);fill.addColorStop(0,'#170c04');fill.addColorStop(.52,'rgba(35,20,8,.46)');fill.addColorStop(1,'rgba(45,20,8,0)');g.fillStyle=fill;g.fillRect(0,0,128,128)});
function ao(p,x,y,z,w,d,a=.36){let m=mesh(p,new T.PlaneGeometry(w,d),new T.MeshBasicMaterial({map:tint,transparent:true,depthWrite:false,opacity:a}),x,y,z,false);m.rotation.x=-pi/2;m.receiveShadow=false;return m}
function plane(p,map,x,y,z,w,h,unlit=false){let c=unlit?new T.MeshBasicMaterial({map}):new T.MeshStandardMaterial({map,roughness:.84});return mesh(p,new T.PlaneGeometry(w,h),c,x,y,z,false)}
function city(){return texture(512,768,(g,w,h)=>{
let bg=g.createLinearGradient(0,0,0,h);bg.addColorStop(0,'#95c6db');bg.addColorStop(.57,'#e4f3ef');bg.addColorStop(1,'#fcdda8');g.fillStyle=bg;g.fillRect(0,0,w,h);
for(let j=0;j<2;j++)for(let i=-1;i<=4;i++){let x=i*137+j*62,y=230+90*rnd()+j*150;g.fillStyle=j?'#82a5ae':'#bad5da';g.fillRect(x,y,125,700);g.fillStyle=j?'#dbe3dc':'#f3eed7';g.fillRect(x,y,8,700);for(let a=0;a<12;a++){g.fillRect(x,y+a*45,130,12);g.fillRect(x+39,y+a*45,6,45);g.fillRect(x+86,y+a*45,6,45)}}
for(let i=0;i<180;i++){let x=rnd()*w,y=703+68*sin(x*.012)+rnd()*90;g.fillStyle=['#659078','#497e6b','#8eb47f','#b9c986'][i%4];g.beginPath();g.arc(x,y,6+30*rnd(),0,pi*2);g.fill()}
g.fillStyle='#ffffff41';g.beginPath();g.moveTo(0,560);g.lineTo(0,460);g.lineTo(360,0);g.lineTo(450,0);g.fill();
})}
function windowUnit(p,x,z,w,h,drop=.36){
const base=.17,cy=base+h/2;box(p,0x263537,x,cy,z,w+.11,h+.08,.065,.013);
plane(p,city(),x,cy,z+.037,w,h,true);
for(let i of [-1,1])box(p,0x536162,x+i*w*.5,cy,z+.065,.037,h,.058);
box(p,vanilla,x,base,z+.085,w+.18,.055,.22,.007);
let len=h*drop;box(p,0x58635e,x,h+base-len*.5,z+.091,w-.012,len,.021,.006);box(p,0xddd7c7,x,h+base-len,z+.095,w+.012,.024,.036);
box(p,0x383f3d,x,h+base+.03,z+.084,w+.12,.095,.12,.018);
let X=x+w/2-.032;tube(p,0xe7d4a9,[[X,h+base,z+.13],[X,h*.34,z+.13],[X+.013,h*.3,z+.13],[X+.027,h*.34,z+.13],[X+.028,h+base,z+.13]],.003);
}
function plant(p,x,y,z,s=1){let a=group(p,x,y,z);a.scale.setScalar(s);ao(a,0,.004,0,.7,.55);cyl(a,0xcc8e65,0,.138,0,.154,.276,.12);cyl(a,0xf5c99a,0,.256,0,.163,.048);cyl(a,0x503927,0,.28,0,.143,.012);
for(let i=0;i<13;i++){let angle=i*2.399,h=.49+rnd()*.53,r=(.13+rnd()*.19)*(1.55-h),leaf=group(a,0,0,0);leaf.rotation.y=angle;
tube(leaf,0x52653d,[[0,.265,0],[r*.2,h*.86,0],[r,h,0]],.007);
let blade=mesh(leaf,new T.SphereGeometry(1,10,8),[0x215647,0x496e3c,0x729443,0x397558][i%4],r+.06,h+.02,0);blade.scale.set(.152,.02,.081);blade.rotation.z=.28-i*.02;blade.rotation.x=(rnd()-.5)*.93;
rod(leaf,0x93a35c,[r-.038,h+.016,0],[r+.177,h+.041,0],.0035)}
return a}
function monitor3D(p,x,y,z,w,h){box(p,ink,x,y,z,w,h,.046,.012);box(p,0x293435,x,y,z+.024,w*.957,h*.912,.003);box(p,0x6f8887,x,y-h*.5-.065,z-.01,.038,.14,.033);box(p,ink,x,y-h*.5-.131,z,w*.48,.012,.12,.005)}
function deskCorner(p,x,z,scale){
let a=group(p,x,0,z);a.scale.setScalar(scale);box(a,0x563930,0,.42,0,1.23,.77,.49,.075);box(a,0x7d503d,0,.84,0,1.35,.11,.58,.035);
for(let j=0;j<22;j++)box(a,0x865a40,-.52+j*.049,.445,.247,.026,.67,.015,.005);
box(a,new T.MeshBasicMaterial({color:0xffefbc}),0,.089,.24,1.06,.028,.016);ao(a,0,.005,.06,2.0,1.09);
monitor3D(a,-.27,1.18,-.04,.54,.31);monitor3D(a,.27,1.18,0,.44,.32);box(a,ink,-.18,.908,.142,.33,.022,.11,.004);plant(a,.5,.897,-.09,.43);
}
function stool(p,x,z){const q=group(p,x,0,z);ao(q,0,.005,0,.76,.7);for(let i=0;i<4;i++){let a=pi*.25+i*pi*.5;rod(q,ink,[cos(a)*.177,.01,sin(a)*.177],[cos(a)*.124,.68,sin(a)*.124],.018)}let ring=mesh(q,new T.TorusGeometry(.16,.011,8,32),pewter,0,.246,0);ring.rotation.x=pi/2;cyl(q,0x353831,0,.69,0,.184,.066,.17,38);cyl(q,0x586057,0,.726,0,.17,.015)}
function poster(p,x,y,z,w,h,i){let a=group(p,x,y,z);a.rotation.y=pi/2;box(a,ink,0,0,0,w,h,.034);
let tex=texture(256,330,(g,w,h)=>{g.fillStyle='#ffefcf';g.fillRect(0,0,w,h);g.save();g.beginPath();g.rect(16,16,w-32,h-32);g.clip();g.fillStyle=['#dc5526','#214d4c','#e1af37'][i%3];g.fillRect(16,16,w-32,h-32);g.fillStyle='#ffeac0';g.beginPath();g.arc(120,135,81,0,2*pi);g.fill();g.strokeStyle='#252d2a';g.lineWidth=10;for(let j=0;j<11;j++){g.beginPath();g.arc(40+i*80,317,28+16*j,pi,2*pi);g.stroke()}g.restore()});plane(a,tex,0,0,.018,w-.035,h-.035)}
function tiled(p,w,d){
let map=texture(1024,768,(g,s,t)=>{g.fillStyle='#d1c6ae';g.fillRect(0,0,s,t);let W=s/Math.round(w/.64),D=t/Math.round(d/.64);
for(let x=0;x<s;x+=W)for(let y=0;y<t;y+=D){let k=(rnd()*8)|0;g.fillStyle='rgb('+(235+k)+','+(226+k)+','+(207+k)+')';g.fillRect(x,y,W-1,D-1)}
for(let i=0;i<24500;i++){g.fillStyle='rgba(114,86,33,'+rnd()*.12+')';g.fillRect(rnd()*s,rnd()*t,rnd()*2,1)}});let m=plane(p,map,0,.001,0,w,d);m.rotation.x=-pi/2;
}
function walls(parent,big){
let w=big?9.45:4.02,d=big?6.5:2.36,h=big?3.25:2.41,X=-w/2,Z=-d/2;
const shell=group(parent),stuff=group(parent),floor=group(parent);
box(floor,0xa5744e,0,-.103,0,w+.07,.17,d+.07,.012);box(floor,0xe9cc9e,0,-.024,0,w+.035,.045,d+.035,.006);tiled(floor,w,d);
box(shell,0xf0dfbc,0,h/2,Z,w,h,.10);box(shell,0xecd3ac,X,h/2,0,.11,h,d+.10);
for(const a of [false,true]){let q=group(shell,a?X:0,0,a?0:Z);q.rotation.y=a?pi/2:0;let len=a?d:w;
box(q,0xfce1ae,0,h+.012,0,len+.085,.031,.142);
box(q,0x966847,0,.059,.067,len,.114,.032);
box(q,0xffedbe,0,h-.16,.061,len,.04,.02);
box(q,0xcf9668,(a?-1:1)*len/2,h/2,0,.043,h,.126)}
let pane=big?1.22:1.34;for(let x of big?[-3.6,-1.73,.2,2.14,3.79]:[-1.1,.86])windowUnit(shell,x,Z+.067,x<0?pane*.67:pane,h-.46,x<0?.62:.32);
if(!big){
    let b=group(shell,0,0,Z+.075);
    for(let j=0;j<9;j++)box(b,0xa25e32,1.555+.048*j,1.214,0,.025,2.27,.049);
    let sign=texture(512,512,(g,w,h)=>{g.fillStyle='#e6f0e5c2';g.beginPath();g.moveTo(195,-10);g.lineTo(244,33);g.lineTo(244,300);g.lineTo(189,262);g.lineTo(189,198);g.lineTo(66,110);g.lineTo(66,46);g.lineTo(190,135);g.fill();g.beginPath();g.moveTo(260,-12);g.lineTo(315,-12);g.lineTo(315,264);g.lineTo(260,302);g.fill()});
    let vinyl=plane(shell,sign,.86,1.095,Z+.13,1.045,1.034,true);vinyl.material.transparent=true;vinyl.material.depthWrite=false;
    box(shell,0x2f4641,X+.066,1.445,0,.027,1.195,2.349);
 }
 for(let i=0;i<3;i++)poster(shell,X+.103,1.54+.15*big,Z+.54+i*.57,.43,.574,i);
for(let i=0;i<(big?24:13);i++)box(shell,0xa4724b,X+.081,.476,Z+.165+i*.098,.048,.78,.053,.004);
let a=group(shell,0,0,0);for(let i=0;i<3;i++){let t=group(a,X+.105,h-.25,Z+.52+i*.575);box(t,ink,0,0,0,.097,.08,.06);let c=cyl(t,vanilla,.08,-.065,0,.052,.136);c.rotation.z=.6}
deskCorner(stuff,big?-3.5:-1.14,Z+.49,1);
if(big){plant(stuff,X+.44,0,Z+.64,1.7);plant(stuff,4.2,0,Z+.58,1.58);plant(stuff,X+.5,0,2.72,1.61);
{let panel=group(shell,X+.074,1.64,1.37);panel.rotation.y=pi/2;box(panel,0x484946,0,0,.02,2.60,1.51,.068);box(panel,0x173533,0,0,.06,2.53,1.46,.018);}
let vent=group(shell);for(let z of [Z+.53,1.45]){
box(vent,mat(0x9ca3a4,.34),-.78,h+.06,z,7.83,.22,.35,.009);
for(let j=0;j<10;j++)box(vent,0x565e5b,-4.56+j*.83,h+.06,z,.027,.235,.36);
for(let x of [-2.5,.08,2.2]){box(vent,0xfff4dc,x,h-.119,z,.72,.13,.74,.027);box(vent,0x84897f,x,h-.05,z,.56,.032,.52);for(let i=0;i<8;i++)box(vent,0xc8c4b3,x,h-.027,z-.241+i*.067,.54,.022,.038)}}
for(let j of [X+.44,1.59]){box(vent,0x6a6d68,j,h+.22,-.48,.084,.097,5.4);for(let z of [-2.4,-1.25,-.2,.9,1.9]){cyl(vent,ink,j,h+.068,z,.054,.238);cyl(vent,0xffdb8e,j,h-.057,z,.049,.013)}}
for(let i=0;i<4;i++){let q=makeHackTable(T,i+1);ao(q,0,.003,0,3.98,2.87,.37);q.position.set(-2.43+3.62*(i%2),0,-.55+2.46*Math.floor(i/2));stuff.add(q)}
deskCorner(stuff,-1.76,Z+.49,1);stool(stuff,-3.43,Z+1.2);stool(stuff,-1.79,Z+1.20);
} else {plant(stuff,X+.35,0,.67,1.25);plant(stuff,-.429,0,Z+.55,.98);stool(stuff,-1.04,.053);stool(stuff,.058,.465);
tube(stuff,ink,[[.496,.98,.119],[.524,.37,.17],[.435,.017,.31],[.5,.017,.454],[1.15,.015,.255],[1.27,.013,.78],[1.69,.013,.536],[1.66,.025,-.17],[1.65,.205,Z+.15]],.009);
box(shell,0xfff5df,1.646,.21,Z+.096,.192,.156,.069,.012);box(shell,ink,1.654,.21,Z+.14,.063,.051,.042);
}
ao(floor,0,.004,Z+.091,w*1.65,1.38,.45);ao(floor,X+.02,.004,0,.73,d*1.62,.32);
return {w,d,h,shell,stuff,floor}
}



export function makeRoom(scene,cam,renderer){
 const room=group(scene),r=walls(room,true),bench=group(room,2.72,1.04,-2.512)
 const table=makeTable(T);bench.add(table)
 const slab=table.getObjectByName('live edge')
 slab.material.color.set(0xf3ddc7);slab.material.roughness=.78
 ao(room,2.72,.005,-2.46,3.15,1.70,.42)
 const mount=v(-.19,.001,.285),angle=pi+.91
 ao(bench,mount.x,.0001,mount.z,.23,.19,.73)
 let p=group(r.stuff,3.715,0,1.2);p.rotation.y=-.24;
 let q=makeHackTable(T,3);ao(q,0,.003,0,3.98,2.87,.37);q.scale.setScalar(.87);q.rotation.y=pi/2;p.add(q);
 let stand=group(r.stuff,-.17,0,-2.63);
 for(let a of [-.4,.4]){rod(stand,ink,[a,0,.18],[a,1.40,0],.022);box(stand,ink,a,.055,.12,.078,.083,.48)}
 box(stand,ink,0,1.64,0,1.83,1.08,.079,.02);box(stand,0x182526,0,1.65,.041,1.764,1.01,.014);
 let tv=texture(720,406,(g,w,h)=>{let c=g.createLinearGradient(0,0,w,h);c.addColorStop(0,'#0f2227');c.addColorStop(1,'#143f40');g.fillStyle=c;g.fillRect(0,0,w,h);
 g.strokeStyle='#8ae9c437';g.lineWidth=2;for(let i=0;i<21;i++){g.beginPath();g.moveTo(i*39,0);g.lineTo(i*39,420);g.stroke();g.beginPath();g.moveTo(0,i*39);g.lineTo(750,i*39);g.stroke()}
 g.fillStyle='#fcf6d8';g.font='bold 54px Arial';g.fillText('Physical',52,152);g.fillText('AI',52,214);g.fillText('Hackathon',52,276);g.strokeStyle='#ffb37a';g.lineWidth=38;g.lineJoin='round';g.beginPath();g.moveTo(605,316);g.lineTo(635,161);g.lineTo(475,94);g.lineTo(453,173);g.stroke();g.lineWidth=12;g.beginPath();g.moveTo(430,205);g.lineTo(453,171);g.lineTo(470,218);g.stroke()});plane(stand,tv,0,1.65,.05,1.75,.98,true);

 // Keep the replay coordinate system fixed so that world-space gripper poses
 // and the recorded block placements share the original metre scale.
 room.rotation.y=-angle
 room.position.copy(bench.position).add(mount).applyQuaternion(room.quaternion).negate()
 room.updateMatrixWorld(true)
 const world=p=>p.applyMatrix4(room.matrixWorld)
 const sun=new T.DirectionalLight(0xffefd8,2.36),rim=new T.DirectionalLight(0xbdeaff,.61)
 scene.add(new T.HemisphereLight(0xfff5e4,0xe4c09c,1.12),sun,rim,sun.target)
 rim.position.copy(v(-2,2,-3).applyQuaternion(room.quaternion))
 sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.radius=4.4
 sun.shadow.bias=-.000075
 const obj={r,bench},idx=1,$=id=>document.getElementById(id)
 const ease=t=>t<=0?0:t>=1?1:t*t*(3-2*t)
 const screen=w=>{let u=world(w).project(cam);return [(u.x+1)*960,(1-u.y)*540]}
function paintLines(t){
 let html='';
 const pt=(x,y,z)=>screen(v(x,y,z));const line=(a,b)=>'<path d="M'+a.join(' ')+' L'+b.join(' ')+'"/>';
 if(idx<2){let {w,d}=obj.r,X=w/2,Z=d/2,ext=w*.038;
 const tick=p=>line([p[0]-5,p[1]+8],[p[0]+5,p[1]-8]);
 let A=pt(-X,-.177,Z+ext),B=pt(X,-.177,Z+ext),C=pt(X+ext,-.177,Z),D=pt(X+ext,-.177,-Z);
 html='<g stroke="#695c48" stroke-width="1.35" opacity=".77" fill="none">'+line(A,B)+line(C,D)+[A,B,C,D].map(tick).join('')+'</g>';
 }
if(idx<2&&t<.5){
   let {w,d}=obj.r,x=w*.5,z=d*.5;
   let guide='',path=(ar,style='')=>'<path '+style+' d="M'+ar.map(a=>pt(a[0],0,a[1]).join(' ')).join(' L')+' Z"/>',rect=(a,b,l,h,style='')=>path([[a-l/2,b-h/2],[a+l/2,b-h/2],[a+l/2,b+h/2],[a-l/2,b+h/2]],style);
   let circle=(u,y,r)=>path(Array.from({length:24},(_,k)=>[u+r*cos(pi*k/12),y+r*sin(pi*k/12)]));
   guide+=rect(0,0,w,d,'fill="#f6f0dc" fill-opacity=".96"')+rect(-x,0,.085,d,'fill="#38382d"')+rect(0,-z,w,.08,'fill="#38382d"');
   let bx=obj.bench.position.x,bz=obj.bench.position.z;
   guide+=rect(bx,bz,2.15,.87,'fill="#e9d3a7"')+rect(bx-.1,bz+.05,.45,.37,'stroke-dasharray="5 4"')+rect(bx+.56,bz+.08,.34,.24)+circle(bx-.26,bz+.30,.099)+circle(bx,bz+.07,.08)+rect(idx?-3.51:-1.14,-z+.49,1.35,.55);
   if(idx===0)guide+=circle(-1.04,.053,.179)+circle(.058,.465,.179)+circle(-x+.35,.67,.245);
   else for(let j=0;j<4;j++){
   let u=-2.43+3.62*(j%2),r=-.55+2.46*Math.floor(j/2);guide+=rect(u,r,2.4,1.05);
   for(let a of [-.6,.6])for(let b of [-.82,.82])guide+=rect(u+a,r+b,.41,.4)}
   html+='<g opacity="'+(1-ease((t-.09)/.40))+'" fill="none" stroke-width="2" stroke="#615340">'+guide+'</g>'
 }
 $('lines').innerHTML=html;
 $('view').style.opacity=idx<2?ease((t-.055)/.38):1;
}

 return (seconds,u,aspect,arm)=>{
  const p=ease(seconds/1.58),push=ease((seconds-1.67)/1.32)
  const wall=ease((p-.065)/.77),f=ease((p-.115)/.71)
  r.shell.scale.y=.018+.982*wall;r.stuff.scale.y=.013+.987*f
  bench.position.y=1.04*(.015+.985*f);bench.scale.y=.015+.985*f
  arm.visible=f>.99
  const yaw=.49*p+.064*sin(p*pi)+push*(.21-.22*u)
  const el=1.565-.972*p+push*(.015-.115*u)
  const ww=r.w*cos(yaw)+r.d*sin(yaw),hh=(r.d*cos(yaw)+r.w*sin(yaw))*sin(el)+(r.h+.25)*cos(el)
  const wide=Math.max(ww/aspect,hh)*1.14, tight=(.67-.075*u)/Math.min(1,aspect)
  const len=wide*Math.pow(tight/wide,push)
  const center=world(v(0,1.55*wall,0)).lerp(v(-.151,.099,.027),(wide-len)/(wide-tight))
  const dir=v(sin(yaw)*cos(el),sin(el),cos(yaw)*cos(el)).applyQuaternion(room.quaternion)
  cam.left=-len*aspect/2;cam.right=-cam.left;cam.top=len*.5;cam.bottom=-cam.top
  cam.position.copy(center).addScaledVector(dir,14);cam.lookAt(center)
  cam.near=1+12.25*push;cam.updateProjectionMatrix();cam.updateMatrixWorld()
  const radius=7.2-6.54*push
  sun.target.position.copy(center)
  sun.position.copy(v(6.5,7.6,3.4).applyQuaternion(room.quaternion).multiplyScalar(radius)).add(center)
  Object.assign(sun.shadow.camera,{left:-radius,right:radius,top:radius,bottom:-radius,near:.05,far:radius*20})
  sun.shadow.camera.updateProjectionMatrix();sun.shadow.normalBias=.0008*radius
  const lines=$('lines')
  lines.style.opacity=1-push
  $('title').style.opacity=1-ease((seconds-1.48)/.35)
  if(push===1)$('view').style.opacity=1
  if(push<1){
   paintLines(p)
   const mark=ease((seconds-1.05)/.48)
   const [x,y]=screen(v(2.62,1.19,-2.3))
   lines.insertAdjacentHTML('beforeend',`<ellipse cx="${x}" cy="${y}" rx="116" ry="39" transform="rotate(-6 ${x} ${y})" fill="none" stroke="#ec471a" stroke-width="7" stroke-dasharray="550" stroke-dashoffset="${550*(1-mark)}" opacity="${1-ease(push*4)}"/>`)
  }
 }
}
