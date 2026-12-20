<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Jibnip’s Last Stand · MuJoCo replay</title>
<style>
*{box-sizing:border-box}
body{margin:0 auto;max-width:800px;font:15px/1.4 var(--font-sans,system-ui);color:var(--foreground,#122335)}
header,.controls,.buttons,.line{display:flex;align-items:center;gap:8px}
header{justify-content:space-between;margin:4px 0 12px;flex-wrap:wrap;gap:10px}
h2{font-size:21px;letter-spacing:-.65px;margin:0}small,.note{font-size:12px;color:var(--muted-foreground,#536379)}
button{font:inherit;font-size:14px;font-weight:590;padding:8px 12px;border-radius:9px;color:inherit;background:var(--secondary,#eff2f6);border:1px solid var(--border,#d1d9e2);cursor:pointer}
button[aria-pressed=true],#play{background:#172a46;color:white;border-color:#172a46}
button:hover{filter:brightness(1.18)}
button:focus-visible,input:focus-visible{outline:3px solid #2585df;outline-offset:3px}
#play,#fplay{min-width:79px;background:#0d6863;border-color:#0d6863}
.studio{position:relative;border-radius:var(--radius,14px);overflow:hidden;background:#e9f1f5;color:#172a46}
canvas{display:block;width:100%;height:auto}
#phase{display:flex;align-items:center;padding:11px 15px;gap:10px;background:#dce9ed;font-size:14px;min-height:55px}
#phase b{flex-shrink:0}
.controls{margin:10px 0 13px}
input{min-width:40px;width:100%;accent-color:#0c7873}output{font-variant-numeric:tabular-nums;white-space:nowrap;font:12px var(--font-mono,monospace)}
#trial{white-space:nowrap;min-width:115px}
section{padding:13px 0 0;border-top:1px solid var(--border,#c9d2d8)}
h3{margin:0 0 8px; font-size:15px}
.line{margin:5px 0;font-size:13px;gap:10px}
.line span:first-child{flex:0 0 145px}
.line strong{font-variant-numeric:tabular-nums;font-size:13px;width:72px;text-align:right}
.bar{background:var(--secondary,#eef2f3);height:12px;overflow:hidden;border-radius:3px;flex:1}
.bar i{display:block;height:100%;background:var(--ink);width:var(--w)}
.note{margin:9px 0 3px;max-width:80ch}
@media(max-width:490px){h2{font-size:18px}header{gap:8px}button{padding:7px 9px;font-size:13px}.line{gap:5px;font-size:12px}.line span:first-child{flex-basis:122px}.line strong{font-size:12px;width:62px}#phase{padding:8px 10px;font-size:12px;min-height:60px}#trial{min-width:99px}#play,#fplay{min-width:64px}.buttons{gap:6px}.controls{gap:5px}output{font-size:11px}}
@media (prefers-color-scheme:dark){body{color:var(--foreground,#e8edf3)}small,.note{color:var(--muted-foreground,#b9c3d4)}button,.bar{background:var(--secondary,#293648);border-color:var(--border,#41556a)}button[aria-pressed=true]{background:#cde1fb;color:#122335}}
nav{display:flex;gap:18px;align-items:center;margin:0 0 12px;border-bottom:1px solid var(--border,#d1dbe0)}
nav button,nav button[aria-pressed=true]{font-size:14px;background:transparent;color:inherit;border:0;border-bottom:3px solid transparent;border-radius:0;padding:6px 0 8px}
nav button[aria-pressed=true]{border-color:#10a997}
[hidden]{display:none!important}
.explore{padding:16px;border-radius:var(--radius,14px);background:#e9f1f5;color:#162e46}
.explore h3{font-size:17px;margin:0 0 8px}
.explore p{margin:0 0 10px;font-size:13px}
.explore p:last-child{margin:10px 0 0}
.explore select{font:inherit;font-size:13px;background:white;border:1px solid #869bb3;color:#162e46;padding:6px;border-radius:6px}
.explore table{border-collapse:separate;border-spacing:4px;table-layout:fixed;width:100%;font-size:14px;text-align:center;font-variant-numeric:tabular-nums}
.explore th{font-weight:600}
.explore td{padding:6px 0;border-radius:5px}
.explore .controls{margin:10px 0}
#weights th:first-child{width:24%}
#rate{font-weight:720}
#sizeMatrix{margin:9px 0}
#learn{margin:6px 0;width:100%}
#n{font-weight:700}
@media(max-width:500px){nav{gap:13px}.explore{padding:12px}.explore table{font-size:12px}.explore h3{font-size:15px}.explore p,nav button{font-size:12px}.explore .controls{flex-wrap:wrap}.explore select{max-width:100%}}
</style>
<header><div><h2>Jibnip’s Last Stand</h2><small>MuJoCo simulation · 14 blocks · one intervention</small></div>
<div id="options" class="buttons"><button id="a" aria-pressed="true">Save A</button><button id="b" aria-pressed="false">Save B</button><button id="trial" aria-pressed="false">Show a miss</button></div></header>
<nav aria-label="Explore the simulation"><button id="demoNav" aria-pressed="true">Replay</button><button id="learnNav" aria-pressed="false">Training</button><button id="sizeNav" aria-pressed="false">Block sizes</button><button id="paperNav" aria-pressed="false">Paper fold</button></nav>
<div id="demoView"><div class="studio"><canvas width="1440" height="814" aria-label="3D reconstruction of a simulated SO-101 clearing a gap in one of two rows. A is the far row. B is the near row."></canvas>
<div id="phase" aria-live="polite"><b id="beat">The bet</b><span id="caption">Two rows will fall. Keep the last block of A standing.</span></div></div>
<div class="controls"><button id="play">Play</button><input id="scrub" type="range" min="0" max="7130" step="1" value="0" aria-label="Simulation time"><output id="at">0.0 / 7.1 s</output></div>
</div><div id="learnView" class="explore" hidden>
<h3>Eight possible pushes</h3>
<p>The simulator awards +1 for opening just the intended gap and producing both expected cascades. A miss scores −1. Each cell holds the average reward so far.</p>
<select id="scope" aria-label="Training setup"><option value="-1">All six setups</option></select>
<div class="controls"><span id="n"></span><span>training trials</span></div>
<input type="range" id="learn" min="0" max="50" value="50" step="1" aria-label="Training progress">
<table id="weights" aria-label="Average reward by virtual sweep height and travel"><thead><tr><th>Height</th><th>Short sweep</th><th>Long sweep</th></tr></thead><tbody></tbody></table>
<p id="rate"></p>
<p>Drag back to zero to reset the action values. Heights apply only to the simulated arm. The language model stays unchanged.</p>
</div>
<div id="sizeView" class="explore" hidden>
<h3>How far apart should the blocks stand?</h3>
<p>Choose a gripper. Each cell counts successful rescues out of 100 simulated attempts with the same push. The two rows are 180 mm apart.</p>
<select id="jaw" aria-label="Gripper geometry"><option value="stock">Stock gripper geometry</option><option value="soft">Soft gripper geometry</option></select>
<table id="sizeMatrix" aria-label="Number of simulated successes per 100 by upright block length and centre spacing"><thead><tr><th>Block</th><th>45</th><th>50</th><th>55</th><th>60</th><th>65</th></tr></thead><tbody></tbody></table>
<p>Rows give the upright block height in mm. Columns give the centre spacing in mm. Darker green means more rescues. All blocks share the same proportions.</p>
<p>Measure your pieces and test the table. Changing a gripper alters where the same joint motion makes contact.</p>
</div>
<section id="comparison"><h3>Clean rescues on the same 600 unseen simulated setups</h3>
<div class="line"><span>Random push</span><div class="bar"><i style="--ink:#8396ac;--w:PERCENT0%"></i></div><strong>SCORE0 / 600</strong></div>
<div class="line"><span>Learned by setup</span><div class="bar"><i style="--ink:#5697cc;--w:PERCENT1%"></i></div><strong>SCORE1 / 600</strong></div>
<div class="line"><span>Best single push</span><div class="bar"><i style="--ink:#12998b;--w:PERCENT2%"></i></div><strong>SCORE2 / 600</strong></div>
<p class="note">Illustrated replay of recorded physics. Each side pairs a successful push with a shorter one on the same layout. Both rows start by a separate simulated tip after the arm withdraws. No hardware trials yet.</p></section>
<div id="paperView" hidden>
<div class="explore">
<h3>Same sweep, different ending</h3>
<p>One pre-creased flap, seen from the side. Watch its edge after the gripper leaves. The arm finishes the same motion in both trials.</p>
<canvas id="foldPicture" width="1360" height="680" aria-label="Two simulated paper flaps under different hinge stiffness. The left stays closed and the right reopens."></canvas>
</div>
<div class="controls"><button id="fplay">Play</button><input id="fscrub" type="range" min="0" value="0" step="1" aria-label="Flap simulation time"><output id="fat"></output></div>
<section><h3>Did the flap stay within 15° of closed?</h3>
<div class="line"><span>3 softer settings</span><div class="bar"><i style="--ink:#12998b;--w:100%"></i></div><strong>120 / 120</strong></div>
<div class="line"><span>2 stiffer settings</span><div class="bar"><i style="--ink:#ed725b;--w:0%"></i></div><strong>0 / 80</strong></div>
<p class="note">This rigid panel rotates on a spring hinge. The five settings are hypothetical. The model cannot simulate making a crease, wrinkling a sheet or folding a real airplane.</p></section>
</div>
<script>
const blobs=DATAHERE;
const $=s=>document.getElementById(s),ctx=document.querySelector('canvas').getContext('2d'),ink='#172b46';
const tracks=blobs.map(rows=>{const b=[];return rows.map(([t,a,changed])=>{for(let [i,v] of Object.entries(changed))b[i]=v.map((z,k)=>z/(k<3?10:1000));return {t,a:Array.from({length:6},(_,k)=>a.slice(k*3,k*3+3).map(z=>z/10)),b:b.slice()}})});
const eta=.10,el=.77,S=Math.sin(eta),C=Math.cos(eta),V=Math.sin(el),W=Math.cos(el),K=1.068;
function p([x,y,z]){return [93+K*(C*x-S*y),279-K*(V*(S*x+C*y)+W*z)]}
function depth([x,y,z]){return -W*(x*S+y*C)+V*z}
function poly(ps,fill,stroke='',width=1){ctx.beginPath();ps.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.closePath();ctx.fillStyle=fill;ctx.fill();if(stroke){ctx.lineWidth=width;ctx.strokeStyle=stroke;ctx.stroke()}}
function line(a,b,width,color){ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b);ctx.lineWidth=width;ctx.strokeStyle=color;ctx.stroke()}
function circle([x,y],r,c){ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);ctx.fillStyle=c;ctx.fill()}
function label(s,x,y,size,c=ink,align='left',weight=650){ctx.fillStyle=c;ctx.font=weight+' '+size+'px system-ui';ctx.textAlign=align;ctx.fillText(s,x,y)}
function mix(a,b,k){return a.map((v,i)=>v*(1-k)+b[i]*k)}
const palettes=[['#12595f','#10a997','#73debf'],['#954232','#ed715b','#ffae88'],['#a36915','#ffbe32','#ffe08c'],['#364e97','#6184d2','#a6c0ff']];
function block(q,i){
 const [x,y,z,...r]=q,base=[x,y,z],P=[];
 for(let j=0;j<8;j++){
    const u=j&1?7.5:-7.5,v=j&2?12.5:-12.5,w=j&4?37.5:-37.5;
    P.push(base.map((t,k)=>t+u*r[3*k]+v*r[3*k+1]+w*r[3*k+2]));
 }
 const palette=palettes[[3,0,2,3,0,2,1][i%7]];
 const faces=[[0,2,6,4],[1,3,7,5],[0,1,5,4],[2,3,7,6],[0,1,3,2],[4,5,7,6]];
 faces.map((a,j)=>({d:a.reduce((t,n)=>t+depth(P[n]),0)/4,a,j})).filter(f=>f.d>depth(base)).sort((a,b)=>a.d-b.d).forEach(({a,j})=>poly(a.map(n=>p(P[n])),palette[Math.floor(j/2)],'#182e45',1.2));
}
function avatar(a){
 const joints=a.map(p),g=p([35,0,0]),l=joints[3],o=joints[4],tip=joints[5];
 ctx.fillStyle='#1e395744';ctx.beginPath();ctx.ellipse(g[0],g[1]+4,48,16,-.16,0,Math.PI*2);ctx.fill();
 line(g,joints[0],49,ink);line(g,joints[0],35,'#465978');
 for(let i=0;i<4;i++){
  let u=joints[i],v=joints[i+1],w=i===0?34:i===3?21:29;
  line(u,v,w+5,ink);line(u,v,w,'#ffbe2f');
  line([u[0]-3,u[1]-4],[v[0]-3,v[1]-4],w*.27,'#ffdf70');
  circle(u,w*.62,ink);circle(u,w*.42,'#ffcc39');circle(u,w*.21,ink);circle(u,w*.11,'#73899b');
 }
 line(o,mix(o,tip,.6),21,ink);line(o,mix(o,tip,.6),15,'#ffca37');
 const dx=tip[0]-o[0],dy=tip[1]-o[1],len=Math.hypot(dx,dy)||1;
 for(let j of [-1,1]){let c=mix(o,tip,.63);c[0]+=j*dy/len*6;c[1]-=j*dx/len*6;line(c,tip,6,ink);line(c,tip,2,'#9eb4c1')}
 circle(o,20,ink);circle(o,17,'#ffc539');circle(o,13,ink);circle(o,11,'#fff');circle([o[0]+2,o[1]+2],7,ink);circle([o[0]+4,o[1]-1],2.6,'white');
}
let mode=0,miss=0,t=0,playing=false,frame,last;
function draw(){
 const data=tracks[mode*2+miss],item=data.findIndex(e=>e.t>=t),hi=item<0?data.length-1:item,lo=Math.max(hi-1,0),a=data[lo],b=data[hi],k=Math.min(1,Math.max(0,(t-a.t)/(b.t-a.t||1)));
 const blocks=a.b.map((q,i)=>mix(q,b.b[i],k)),arm=a.a.map((q,i)=>mix(q,b.a[i],k));
 ctx.setTransform(2,0,0,2,0,0);ctx.lineCap='round';ctx.lineJoin='round';ctx.fillStyle='#e9f1f5';ctx.fillRect(0,0,720,407);
 for(let x=8;x<720;x+=17)for(let y=10;y<407;y+=17)circle([x,y],.9,'#c6d7df');
 for(const [j,y] of [[0,90],[1,-90]]){
  let pts=[[64,y-30,0],[521,y-30,0],[521,y+30,0],[64,y+30,0]].map(p);
  poly(pts,j===mode?'#c2efe4':'#d9e4eb',j===mode?'#5cbfae':'#a7bbc8',1.4);
  const [u,v]=p([538,y,0]);circle([u,v],16,j===mode?'#0c7168':ink);label(j?'B':'A',u,v+6,17,'white','center',800);
  for(let x=103;x<465;x+=55)line(p([x,y-20,0]),p([x,y+20,0]),1.3,j===mode?'#86cebf':'#b5c9d3');
 }
 blocks.forEach(([x,y,z])=>{let [u,v]=p([x,y,0]);ctx.fillStyle='#18365523';ctx.beginPath();ctx.ellipse(u+4,v+1,z<24?22:13,8,-.16,0,Math.PI*2);ctx.fill()});
 const sorted=blocks.map((q,i)=>({q,i,d:depth(q)})).sort((a,b)=>a.d-b.d);
 sorted.filter(e=>e.i>=7).forEach(e=>block(e.q,e.i));avatar(arm);sorted.filter(e=>e.i<7).forEach(e=>block(e.q,e.i));
 label(miss?'Short push':'Best single push',700,27,16,ink,'right',730);
 label('75 mm blocks',700,47,14,'#486073','right',500);
 const target=mode?'B':'A',other=mode?'A':'B';
 let beat,cap;
 if(t<1600){beat='The bet';cap='Save '+target+' with one move. The last block of '+other+' must fall.'}
 else if(t<3090){beat='The push';cap='Jibnip sweeps sideways at block three in row '+target+'.'}
 else if(t<5440){beat='Pull back';cap=miss?'No clean gap. The push was too short.':'Look for the gap in row '+target+'.'}
 else if(t<6440){beat='Release';cap='Both first blocks are tipped together.'}
 else{beat=miss?'Miss':'Rescued';cap=miss?'Both rows fell. Try the selected push on the same board.':'Row '+target+' stopped at the gap. All seven fell in '+other+'.'}
 $('beat').textContent=beat;$('caption').textContent=cap;
 $('at').textContent=(t/1000).toFixed(1)+' / 7.1 s';$('scrub').value=t;
}
const end=tracks[0].at(-1).t;$('scrub').max=end;
function stop(){playing=false;cancelAnimationFrame(frame);$('play').textContent=t>=end?'Replay':'Play'}
function tick(ts){if(!playing)return;t=Math.min(t+Math.min(65,ts-last)*(t>5410&&t<6240 ? .5 : 1),end);last=ts;draw();if(t>=end)stop();else frame=requestAnimationFrame(tick)}
function play(){if(playing){stop();return}if(t>=end)t=0;playing=true;last=performance.now();$('play').textContent='Pause';frame=requestAnimationFrame(tick)}
function start(){stop();t=0;$('a').setAttribute('aria-pressed',mode===0);$('b').setAttribute('aria-pressed',mode===1);$('trial').setAttribute('aria-pressed',miss===1);$('trial').textContent=miss?'Best push':'Show a miss';draw();play()}
$('a').onclick=()=>{mode=0;start()};$('b').onclick=()=>{mode=1;start()};$('trial').onclick=()=>{miss=1-miss;start()};$('scrub').oninput=e=>{stop();t=+e.target.value;draw()};$('play').onclick=play;draw();
const rewards=SWEEPS,matrix=STRESSDATA;
function cell(v,text){
 const k=v<.25?'#f9d9d4':v<.6?'#f9e5b5':v<.85?'#b2dad9':v<.98?'#418f8a':'#006f65';
 return '<td style="background:'+k+';color:'+(v<.85?'#162e46':'white')+'">'+text+'</td>'
}
for(let i=0;i<6;i++){
 let elem=document.createElement('option');elem.textContent=[55,65,75][Math.floor(i/2)]+' mm block • '+(i%2?180:120)+' mm between rows';elem.value=i;$('scope').appendChild(elem)
}
function scores(){
 let end=+$('learn').value,which=+$('scope').value,active=which<0?rewards:[rewards[which]],q=Array(8).fill(0);
 for(const setup of active)for(const group of setup.slice(0,end))group.forEach((v,i)=>q[i]+=v/(active.length*end));
 $('n').textContent=(active.length*end*8).toLocaleString('en-US');
 let best=q.indexOf(Math.max(...q)),tr='';
 for(let i=0;i<8;i+=2){
 tr+='<tr><th>'+(30+15*i/2)+' mm</th>';
 for(let j=i;j<i+2;j++)tr+=cell((1+q[j])/2,end?((q[j]>.00001?'+':'')+(Math.abs(q[j])<1e-6?0:q[j]).toFixed(2)):'—');
 tr+='</tr>'
 }
 $('weights').tBodies[0].innerHTML=tr;
 $('rate').textContent=end?'Highest average reward at '+(30+15*Math.floor(best/2))+' mm, '+(best%2?'long':'short')+' sweep.'+(q.filter(x=>Math.abs(x-q[best])<.00001).length>1?' Tied with another push.':''):'No trials yet. All actions start equal.';
}
function sizes(){
 $('sizeMatrix').tBodies[0].innerHTML=matrix[$('jaw').value].map((row,i)=>'<tr><th>'+[45,50,55,60,65,75][i]+' mm</th>'+row.map(x=>cell(x/100,x)).join('')+'</tr>').join('')
}
function tab(id){
 stop();
 for(let k of ['demo','learn','size','paper']){
 $(k+'View').hidden=k!==id;$(k+'Nav').setAttribute('aria-pressed',k===id)
 }
 $('options').hidden=id!=='demo';
 fstop();$('comparison').hidden=id==='paper';document.querySelector('small').textContent=id==='paper'?'MuJoCo simulation · hinged paper prototype':'MuJoCo simulation · 14 blocks · one intervention';
}
for(let id of ['demo','learn','size','paper']) $(id+'Nav').onclick=()=>tab(id);
$('scope').onchange=scores;$('learn').oninput=scores;$('jaw').onchange=sizes;scores();sizes();
const folds=FOLDDATA, fctx=$('foldPicture').getContext('2d');
let ft=0,frunning=false,flast,frid;
const fEnd=folds[0][1].at(-1)[0];
function fdraw(){
 const g=fctx;
 g.setTransform(2,0,0,2,0,0);g.clearRect(0,0,680,340);g.lineCap='round';
 const tx=(s,x,y,size,col=ink)=>{g.fillStyle=col;g.font='bold '+size+'px system-ui';g.fillText(s,x,y)};
 function drawLine(a,b,w,col){g.beginPath();g.moveTo(...a);g.lineTo(...b);g.lineWidth=w;g.strokeStyle=col;g.stroke()}
 function disk(a,r,col){g.fillStyle=col;g.beginPath();g.arc(...a,r,0,Math.PI*2);g.fill()}
 folds.forEach(([hinge,track],j)=>{
  const i=track.findIndex(e=>e[0]>=ft),h=i<0?track.at(-1):track[i],l=track[Math.max(i-1,0)],q=mix(l,h,Math.min(1,Math.max(0,(ft-l[0])/(h[0]-l[0]||1))));
  const a=q[1]*.0001,sx=32+342*j,point=(x,z)=>[sx+.875*x,290-.875*z];
  tx(j?'Stiff crease':'Loose crease',sx-15,30,18);
  drawLine([sx-20,290],[sx+291,290],4,'#536782');
  drawLine(point(hinge,1),point(hinge+75,1),6,'#849eb4');
  const p0=point(hinge,2),p1=point(hinge+75*Math.sin(a),2+75*Math.cos(a));
  drawLine(p0,p1,6,j?'#dc5842':'#0b9482');disk(p0,5,ink);disk(p1,6,j?'#dc5842':'#0b9482');
  const joints=Array.from({length:6},(_,i)=>point(q[2+i*2],q[3+i*2]));
  drawLine(point(37,15),joints[0],33,ink);
  joints.forEach((c,i)=>{if(i==5)return;let w=i==4?10:19;drawLine(c,joints[i+1],w+4,ink);drawLine(c,joints[i+1],w,'#ffc533');disk(c,13,ink);disk(c,9,'#ffcc40');disk(c,4,ink)});
  disk(joints[4],15,ink);disk(joints[4],11,'#fff');disk([joints[4][0]+3,joints[4][1]+4],7,ink);
  const err=Math.abs(90-a*180/Math.PI);
  tx(ft>6300?(err<15?'Stayed closed':'Sprang back'):Math.round(err)+'° from closed',sx-15,324,17,ft>6300?(j?'#ad452f':'#006757'):ink);
 });
 $('fscrub').value=ft;$('fat').textContent=(ft/1000).toFixed(1)+' / 7.4 s';
}
function fstop(){frunning=false;cancelAnimationFrame(frid);$('fplay').textContent=ft>=fEnd?'Replay':'Play'}
function ftime(ts){if(!frunning)return;ft=Math.min(ft+Math.min(70,ts-flast),fEnd);flast=ts;fdraw();if(ft==fEnd)fstop();else frid=requestAnimationFrame(ftime)}
$('fplay').onclick=()=>{if(frunning){fstop();return}if(ft>=fEnd)ft=0;frunning=true;$('fplay').textContent='Pause';flast=performance.now();frid=requestAnimationFrame(ftime)};
$('fscrub').max=fEnd;$('fscrub').oninput=e=>{ft=+e.target.value;fstop();fdraw()};fdraw();
</script></html>
