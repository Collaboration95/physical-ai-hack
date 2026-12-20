<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>SO-101 · Block pickup</title>
<style>
body{background:white;color:#171717;font:16px/1.5 system-ui;margin:4vh auto;width:min(94%,1000px)}small,b{color:#171717}small{letter-spacing:2px}h1{margin:6px 0 18px;font-size:clamp(26px,4vw,42px)}main{display:grid;grid-template-columns:1.4fr 1fr;gap:24px}canvas{width:100%;background:#112437;border-radius:14px}section{min-width:0}button,select{background:#eee;color:#171717;padding:9px;border:0;border-radius:7px;font-weight:700}nav{display:flex;gap:9px;align-items:center}input{flex:1;min-width:40px;accent-color:#444}output{display:block;font:18px monospace;margin:12px 0;color:#171717}p{color:#171717}table{width:100%;text-align:left;border-collapse:collapse}td,th{padding:7px;border-bottom:1px solid #274058}tr:last-child{color:#171717}@media(max-width:720px){main{display:block}aside{margin-top:24px}}
</style>
<small>SO-101　 /　 MUJOCO SIMULATION</small><h1>Rectangular block pickup</h1>
<main><section><canvas id="view" width=1050 height=900></canvas>
<output id="read"></output><nav><button id="play">Pause</button><input id="seek" aria-label="Replay time" type=range min=0 max=261 value=0><select id="speed" aria-label="Speed"><option>0.5</option><option selected>1</option><option>2</option></select>× <button id="lift">Lift ↗</button></nav>
<p>Side view of simulated mesh outlines sampled every 20 ms. The amber trace shows block center height above its nominal resting center.</p></section>
<aside><small>FINAL HOLD　 /　 PASS</small><h1>54.31 mm</h1>
Minimum lift over the last 0.32 s. No robot–table contact. Peak shoulder torque was 0.867 N·m.
<p>31 × 35 × 16 mm · 20 g · 195 mm reach · friction 0.45 · placement error (−5, +4) mm · +3 mm object shift along X.</p>
<h3>Clean lifts by placement</h3>
<table><tr><th>X shift</th><th>Original grid</th><th>Wider test</th></tr><tr><td>0 mm</td><td>16/24</td><td>71/120</td></tr><tr><td>+2 mm</td><td>24/24</td><td>64/120</td></tr><tr><td>+3 mm</td><td>24/24</td><td>81/120</td></tr></table>
<p>At a 3 s wait, shifting the block helped at the negative edge but fell from 18 to 10 lifts out of 24 at +6 mm. The wider test varied mass, reach, friction and offsets. These counts describe simulated cases only.</p></aside></main>
<script>
const frames=FRAMES;
const c=view.getContext('2d');let t=0,running=true,last=performance.now();
function draw(){
let i=Math.round(t),[h,a,parts]=frames[i],s=i/50;seek.value=i;
read.textContent=s.toFixed(2)+' s · '+(s<.7?'Descend':s<1.2?'Close':s<4.2?'Settle':s<4.9?'Lift':'Hold')+' · '+h.toFixed(2)+' mm · '+a.toFixed(1)+'° jaw';
c.clearRect(0,0,1050,900);c.save();c.translate(136,738);c.scale(2.7,-2.7);
function line(x,y,X,Y,color){c.beginPath();c.moveTo(x,y);c.lineTo(X,Y);c.strokeStyle=color;c.stroke()}
for(let j=0;j<=250;j+=25)line(-50,j,340,j,'#20394d');
for(let j=-25;j<=325;j+=25)line(j,0,j,270,'#20394d');
parts.forEach((p,k)=>{c.beginPath();for(let j=0;j<p.length;j+=2)c.lineTo(p[j],p[j+1]);c.closePath();c.fillStyle=k===21?'#ffb442':[16,18].includes(k)?'#62e4cc':[0,1,6,8,9,13,15].includes(k)?'#bdcede':'#45637f';c.fill();c.strokeStyle='#0c1a29';c.stroke()});
line(-50,0,340,0,'#85a9bf');c.restore();c.font='24px monospace';c.fillStyle='#aac4da';c.fillText('XZ / mm',25,42);c.fillText('55',18,794);c.fillText(' 0',18,875);
c.lineWidth=3;frames.forEach(([z],j)=>{if(j){c.beginPath();c.moveTo(70+(j-1)*3.6,867-1.45*frames[j-1][0]);c.lineTo(70+j*3.6,867-1.45*z);c.strokeStyle=j<=i?'#ffb442':'#45637f';c.stroke()}});lineMarker(i);c.lineWidth=1}
function lineMarker(i){c.fillStyle='#fff';c.fillRect(69+i*3.6,770,3,110)}
function setRun(v){running=v;play.textContent=v?'Pause':t>=261?'Replay':'Play'}
play.onclick=()=>{if(t>=261)t=0;setRun(!running)};
seek.oninput=()=>{t=+seek.value;setRun(false);draw()};
lift.onclick=()=>{t=210;setRun(true)};
function tick(now){if(running){t=Math.min(261,t+(now-last)*.05*speed.value);if(t>=261)setRun(false);draw()}last=now;requestAnimationFrame(tick)}draw();requestAnimationFrame(tick)
</script></html>
