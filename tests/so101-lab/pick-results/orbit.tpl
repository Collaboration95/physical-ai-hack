<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>SO-101 · 3D pickup</title>
<style>main{max-width:800px;margin:auto;font:16px/1.5 system-ui;color:var(--foreground,#181818)}canvas{display:block;width:100%;height:auto;touch-action:none;cursor:grab;background:#f3f5f7;border-radius:12px;margin:8px 0}nav{display:flex;gap:8px;flex-wrap:wrap}button{font:inherit;border:1px solid #aaa;padding:5px 12px;border-radius:8px;color:#181818;background:white}input{flex:1;min-width:80px}output{font-variant-numeric:tabular-nums}</style>
<main><b>MuJoCo · Simulated block pickup</b>　Drag to rotate.
<canvas width="1000" height="606" id="scene"></canvas>
<nav><button id="toggle">Pause</button><button id="jump">Show lift</button><input aria-label="Time" type="range" min="0" max="5220" value="0" id="slider"></nav>
<output id="label"></output><br>20 g model block · 54.31 mm minimum held lift · Simplified 3D shapes</main>
<script>
const parts=PARTS,frames=SAMPLES,ctx=scene.getContext('2d');
let yaw=-.46,tilt=.32,t=0,run=true,prev=performance.now(),last=-1;
function draw(){
 const i=t>=5210?66:Math.min(65,Math.round(t/80)),[h,mats]=frames[i];
 slider.value=t;
 if(i===last)return;last=i;
 label.textContent=(t/1000).toFixed(2)+' s · '+(t<700?'Descend':t<1200?'Close':t<4200?'Settle':t<4900?'Lift':'Hold')+' · '+h.toFixed(1)+' mm above start';
 const a=Math.cos(yaw),b=Math.sin(yaw),c=Math.cos(tilt),d=Math.sin(tilt);
 function project(x,y,z){x-=90;z-=117;let w=x*b+y*a;return [500+2*(x*a-y*b),300-2*(z*c+w*d),w*c-z*d]}
 ctx.clearRect(0,0,1000,606);ctx.strokeStyle='#d3dae1';ctx.lineWidth=1.3;
 for(let j=-500;j<=500;j+=25){ctx.beginPath();for(let k of [0,1]){ctx.moveTo(...project(k?j:-500,k?-500:j,0));ctx.lineTo(...project(k?j:500,k?500:j,0))}ctx.stroke()}
 let tris=[];
 parts.forEach(([v,f],k)=>{
 const [x,y,z,A,B,C,D,E,F,G,H,I]=mats[k];
 const p=v.map(([u,v,w])=>project(x+A*u+B*v+C*w,y+D*u+E*v+F*w,z+G*u+H*v+I*w));
 for(let face of f){let [l,m,n]=face.map(j=>p[j]);let [r,s,q]=m.map((u,j)=>u-l[j]),[R,S,Q]=n.map((u,j)=>u-l[j]);
 let X=(s*Q-q*S)*2,Y=(q*R-r*Q)*2,Z=r*S-s*R;
 if(Z===0)continue;
 let shade=.52+.48*Math.abs((.25*X+.75*Y+.61*Z)/Math.hypot(X,Y,Z));
 let rgb=k===21?[255,166,30]:[16,18].includes(k)?[25,193,162]:[1,6,8,9,13,15].includes(k)?[169,196,216]:[66,83,110];
 tris.push([l[2]+m[2]+n[2],l,m,n,'rgb('+rgb.map(x=>Math.round(x*shade))+')'])}});
 ctx.lineWidth=.8;for(let [,l,m,n,color] of tris.sort((a,b)=>b[0]-a[0])){ctx.beginPath();ctx.moveTo(...l);ctx.lineTo(...m);ctx.lineTo(...n);ctx.closePath();ctx.fillStyle=ctx.strokeStyle=color;ctx.fill();ctx.stroke()}
}
scene.onpointerdown=e=>scene.setPointerCapture(e.pointerId);
scene.onpointermove=e=>{if(scene.hasPointerCapture(e.pointerId)){yaw+=e.movementX*.01;tilt=Math.min(1.55,Math.max(.02,tilt+e.movementY*.01));last=-1;draw()}};
function play(v){run=v;toggle.textContent=v?'Pause':t>=5220?'Replay':'Play'}
toggle.onclick=()=>{if(t>=5220)t=0;play(!run)};
jump.onclick=()=>{t=4130;play(true)};
slider.oninput=()=>{t=+slider.value;play(false);last=-1;draw()};
function tick(now){if(run){t=Math.min(5220,t+Math.min(100,now-prev));draw();if(t===5220)play(false)}prev=now;requestAnimationFrame(tick)}draw();requestAnimationFrame(tick)
</script>
