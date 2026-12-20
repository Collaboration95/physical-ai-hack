<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Jibnip · Tower test</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;max-width:940px;font:14px/1.5 var(--font-sans,system-ui);color:var(--foreground,#172c39)}.row{display:flex;align-items:center;flex-wrap:wrap;gap:8px}.space{justify-content:space-between}.muted{color:var(--muted-foreground,#536573)}button,select{cursor:pointer;font:inherit;font-weight:530;color:inherit;padding:6px 10px;background:var(--card,white);border:1px solid var(--border,#c8d4d9);border-radius:8px}button:hover{background:var(--secondary,#edf1ef)}#play{background:#113c41;color:white;min-width:73px}select{max-width:100%}canvas{display:block;width:100%;height:340px;touch-action:none;cursor:grab}.scene{background:#eef2ef;border-radius:var(--radius,14px);position:relative;margin:10px 0;overflow:hidden}.hud{position:absolute;top:9px;left:9px;padding:3px 7px;background:#eef2efed;border-radius:6px;pointer-events:none;color:#133441}.hud b{font-size:18px}.clock{font:12px ui-monospace,monospace;font-variant-numeric:tabular-nums}#view{position:absolute;right:12px;top:12px;color:#133441;background:#ffffffd9}.caption{display:flex;flex-wrap:wrap;align-items:center;gap:8px 16px;margin:8px 0}.key{font-size:12px}.dot{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px}.pass{color:var(--success,#04776d)}.fail{color:var(--destructive,#ad4127)}input{min-width:84px;flex:1;accent-color:#087c75}.foot{font-size:12px;line-height:1.55}#result{min-height:42px;margin:8px 0 4px}.pill{font-size:11px;font-weight:700;letter-spacing:1.25px}#steps button{padding:3px 7px;font-size:12px}#steps{margin-top:10px;gap:5px}@media(max-width:500px){canvas{height:290px}.clock{font-size:10px}.row{gap:6px}.hud b{font-size:15px}#view{font-size:12px}.key{font-size:11px}.caption{gap:6px 9px}}
</style></head><body>
<div class="row space"><span class="pill muted">SO-101 &nbsp; / &nbsp; ONE TURN &nbsp; · &nbsp; MUJOCO</span><select id="case" aria-label="Select trial"><option>Soft jaws + hook · loose block</option><option>Soft jaws · 27 mm head start</option><option>Soft jaws · flush, no hook</option><option>Soft jaws + hook · equal thickness</option><option>Stock jaws + hook · loose block</option></select></div>
<div class="scene"><canvas id="cv" aria-label="Drag to rotate the physics replay of a 54-block tower and robot arm"></canvas><div class="hud"><b id="phase">Approach</b><div id="drift" class="clock"></div></div><button id="view">Full arm</button></div>
<div class="row"><button id="play">Play</button><input type="range" id="scrub" aria-label="Time" min="0" value="0" step="1"><span id="clock" class="clock"></span></div>
<div id="steps" class="row"></div>
<div class="caption key"><span><i class="dot" style="background:#079685"></i>Layer 17 center</span><span id="hk"><i class="dot" style="background:#f06c36"></i>Rigid hook</span><span class="muted">Drag to rotate · 54 free blocks</span></div>
<div id="result"></div>
<div class="muted foot">Sampled physics, simplified arm drawing. A loose target is 14.8 mm thick among 15 mm neighbors. The hook is a proposed 28 cm attachment. Real hardware remains untested.</div>
<script>
const tests=DATA_HERE,$=id=>document.getElementById(id),cv=$('cv'),ctx=cv.getContext('2d'),scrub=$('scrub');
const explanations=['From a flush start, a rear push exposes the end. The arm rolls, pinches, pulls clear and releases on layer 19.','A person starts the block 27 mm out. The arm finishes the pull and places it on top.','The fingertips cannot flank the end. The gripper goes through the rest of the motion empty.','The right block ends on top, but it drags another block out of the tower. That counts as a failure.','The stock jaw geometry loses the block. This attempt also disturbs the tower.'];
for(const t of tests){let prev=[]; for(const f of t.frames){for(const [i,...v] of f[4])prev[i]=v; f[4]=prev.slice()}}
let index=0,frames,step=0,play=false,epoch=0,wide=false,az=.76,el=.26,W,H,cam,direction,scale,objects;
const plus=(a,b)=>a.map((x,i)=>x+b[i]), mul=(a,v)=>a.map(x=>x*v),sub=(a,b)=>plus(a,mul(b,-1)),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x],unit=a=>mul(a,1/Math.hypot(...a)),id=[[1,0,0],[0,1,0],[0,0,1]];
function axes(t){let [w,x,y,z]=t.slice(3);return [[1-2*y*y-2*z*z,2*x*y+2*w*z,2*x*z-2*w*y],[2*x*y-2*w*z,1-2*x*x-2*z*z,2*y*z+2*w*x],[2*x*z+2*w*y,2*y*z-2*w*x,1-2*x*x-2*y*y]]}
function at(t,p){return axes(t).reduce((a,v,i)=>plus(a,mul(v,p[i])),t.slice(0,3))}
function project(p){let a=sub(p,cam);return [W*.5+dot(a,right)*scale,H*.53-dot(a,up)*scale]}
function polygon(pts,fill,stroke,width=1){ctx.beginPath();pts.forEach((p,i)=>{let [x,y]=project(p);i?ctx.lineTo(x,y):ctx.moveTo(x,y)});ctx.closePath();if(fill){ctx.fillStyle=fill;ctx.fill()}if(stroke){ctx.lineWidth=width;ctx.strokeStyle=stroke;ctx.stroke()}}
function box(c,d,color,b=id,stack=false){
 let polys=[];
 for(let j=0;j<3;j++){
 const n=mul(b[j],dot(b[j],direction)>0?1:-1),p=plus(c,mul(n,d[j]/2)),a=(j+1)%3,k=(j+2)%3,v=mul(b[a],d[a]/2),w=mul(b[k],d[k]/2);
 const pts=[plus(plus(p,v),w),sub(plus(p,v),w),sub(sub(p,v),w),plus(sub(p,v),w)];
 const light=.75+.25*dot(n,[-.01,-.56,.8]);
 const fill='rgb('+color.map(v=>Math.min(255,Math.floor(v*light))).join(',')+')';
 polys.push([pts,fill]);
 }
 objects.push([dot(c,direction),()=>polys.forEach(([p,f])=>polygon(p,f,'rgba(49,45,38,.42)',Math.min(.85,.48*scale))),stack,c])
}
const ink=[39,59,72],white=[240,246,249],gold=[255,200,65],red=[255,113,53];
function bar(a,b,width,c,h=width){let dir=unit(sub(b,a)),v=unit(cross(dir,Math.abs(dir[2])>.97?[1,0,0]:[0,0,1]));box(mul(plus(a,b),.5),[Math.hypot(...sub(b,a)),width,h],c,[dir,v,cross(dir,v)])}
function draw(){
 const [t,phase,drift,arm,blocks]=frames[step],p=tests[index].params;
 const hasHook=p.hook!==false;
 cam=wide?[223,0,187]:[326,0,257];direction=[-Math.sin(az)*Math.cos(el),-Math.cos(az)*Math.cos(el),Math.sin(el)];
 right=[Math.cos(az),-Math.sin(az),0];up=cross(direction,right);scale=wide?Math.min(W/570,H/475):Math.min(W/304,H/266);
 ctx.clearRect(0,0,W,H);ctx.lineJoin='round';objects=[];
 for(let n=-700;n<=850;n+=40){polygon([[n,-700,0],[n,700,0]],null,'#dbe3df',.7);polygon([[-700,n,0],[900,n,0]],null,'#dbe3df',.7)}
 polygon([[304,-48,0],[306,64,0],[434,67,0],[423,-45,0]],'#ccd9d3');
 blocks.forEach((b,i)=>box(b.slice(0,3),[75,25,i===49&&p.gap!==0?14.8:15],i===49?[12,193,166]:[[247,199,137],[249,210,159],[236,184,118],[255,219,170]][(i*7+Math.floor(i/3))%4],axes(b),true));
 const [a,b,c,d,e,g,j]=arm;
 box([0,0,19],[72,78,38],ink);bar(a,b,42,gold);bar(b,c,29,gold);bar(c,d,28,gold);bar(d,e,29,white);
 for(let v of [a,b,c,d,e])box(v,[36,40,36],ink);
 function hand(pos,sz,col){box(at(g,pos),sz,col,axes(g))}
 hand([0,0,-27],[49,43,51],white);hand([0,0,-21],[50,44,23],ink);
 if(!p.stock)hand([1,48,0],[34,48,19],ink);
 bar(at(g,[-16,0,-43]),at(g,[-12,1,-90]),12,white,14);bar(at(g,[-12,1,-89]),at(g,[-6,1,-104]),7,ink,10);
 bar(at(j,[-4,-19,17]),at(j,[-12,-67,18]),13,white,13);bar(at(j,[-12,-67,18]),at(j,[-16,-84,18]),8,ink,10);
 if(hasHook){for(let [x,z,l,h] of [[-82,-25,12,12],[55,-31,280,6],[195,-48,6,40],[175,-65,40,6]])hand([-6.778,z+.848,-106.683-x],[8,h,l],red)}
 // Inside the standing stack each layer is behind the one above it.
 const stack=objects.filter(o=>o[2]&&Math.abs(o[3][0]-357.5)<31&&Math.abs(o[3][1]-6.55)<31);
 stack.sort((a,b)=>Math.abs(a[3][2]-b[3][2])>7?a[3][2]-b[3][2]:a[0]-b[0]);
 const ranks=stack.map(o=>o[0]).sort((a,b)=>a-b);
 stack.forEach((o,i)=>o[0]=ranks[i]);
 objects.sort((a,b)=>a[0]-b[0]);objects.forEach(o=>o[1]());
 $('phase').textContent=phase;$('drift').textContent='Max neighbor shift '+drift.toFixed(1)+' mm';$('clock').textContent=t.toFixed(2)+' / '+frames.at(-1)[0].toFixed(2)+' s';scrub.value=step;
}
let right,up;
function stop(){play=false;$('play').textContent=step===frames.length-1?'Replay':'Play'}
function animate(now){if(!play)return;const t=(now-epoch)/1000;while(step<frames.length-1&&frames[step+1][0]<=t)step++;draw();if(step===frames.length-1)stop();else requestAnimationFrame(animate)}
function start(){if(step===frames.length-1)step=0;play=true;epoch=performance.now()-frames[step][0]*1000;$('play').textContent='Pause';requestAnimationFrame(animate)}
function load(i,go){index=i;frames=tests[i].frames;step=0;scrub.max=frames.length-1;stop();const res=tests[i].result;
 $('result').innerHTML='<b class="'+(res.pass_turn?'pass':'fail')+'">'+(res.pass_turn?'Pass':'Fail')+' &nbsp;</b>'+explanations[i];$('hk').hidden=tests[i].params.hook===false;
 $('steps').replaceChildren();for(let name of ['Push','Roll','Pinch','Pull','Lift','Release','Observe']){const n=frames.findIndex(f=>f[1]===name);if(n<0)continue;const b=document.createElement('button');b.textContent=name==='Observe'?'End':name;b.onclick=()=>{step=name==='Observe'?frames.length-1:n;stop();draw()};$('steps').append(b)}
 draw();if(go&&!play)start()
}
$('play').onclick=()=>play?stop():start();scrub.oninput=()=>{step=+scrub.value;stop();draw()};$('case').onchange=e=>load(+e.target.selectedIndex,true);$('view').onclick=()=>{wide=!wide;$('view').textContent=wide?'Close up':'Full arm';draw()};
let drag;cv.onpointerdown=e=>{drag=[e.clientX,e.clientY,az,el];cv.setPointerCapture(e.pointerId)};cv.onpointermove=e=>{if(!drag)return;az=drag[2]+(e.clientX-drag[0])*.01;el=Math.min(1.46,Math.max(.04,drag[3]+(e.clientY-drag[1])*.01));draw()};cv.onlostpointercapture=()=>drag=null;
function resize(){const s=Math.min(2,devicePixelRatio||1);W=cv.clientWidth;H=cv.clientHeight;cv.width=W*s;cv.height=H*s;ctx.setTransform(s,0,0,s,0,0);if(frames)draw()}
resize();load(0,false);new ResizeObserver(resize).observe(cv);
</script></body></html>
