<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Jibnip · Six-hour shortlist</title>
<style>
*{box-sizing:border-box}body{max-width:900px;margin:0 auto;color:var(--foreground,#17272b);font:14px/1.4 var(--font-sans,system-ui)}button{cursor:pointer;color:inherit;font:inherit;border:0;background:none}button:focus-visible{outline:2px solid var(--ring,#085e65)}.toolbar,.tabs,.summary,.ends,.ranks{display:flex;gap:7px;align-items:center;flex-wrap:wrap}.toolbar,.ends{justify-content:space-between}.toolbar{margin:2px 0 9px}.tabs{gap:2px}.tabs button{padding:6px 11px;border-radius:7px;font-size:13px}.tabs button[aria-pressed=true]{background:var(--primary,#193e43);color:var(--primary-foreground,white);font-weight:600}small,.little{font-size:12px;color:var(--muted-foreground,#52686e)}.row{display:grid;grid-template-columns:22px minmax(125px,24%) 1fr minmax(86px,17%);gap:9px;text-align:left;align-items:center;width:100%;padding:9px 3px;border-top:1px solid var(--border,#dde3e3);font-size:13px}.row:hover,.row[aria-pressed=true]{background:var(--secondary,#eef6f3)}.num{font:12px var(--font-mono,monospace);color:var(--muted-foreground,#556b77)}.meter{display:flex;gap:8px;align-items:center;font-size:13px;font-variant-numeric:tabular-nums}.meter b{min-width:20px;text-align:right}.track{height:7px;border-radius:4px;flex:1;overflow:hidden;background:var(--border,#dee7e5)}.track em{display:block;height:100%;border-radius:4px;background:var(--chart-2,#128477)}.minor .track em{background:var(--chart-1,#76929b)}.detail{border-radius:var(--radius,12px);padding:16px;background:var(--card,#f4f7f6);border:1px solid var(--border,#dbe5e1);margin:9px 0;font-size:13px}.detail h3{margin:0;font-size:16px;line-height:1.35}.detail p{margin:8px 0 0}.ranks{font:11px/1.6 var(--font-mono,monospace);color:var(--muted-foreground,#455d66);margin-top:9px;gap:12px}.hint{font-size:11px;text-transform:uppercase;letter-spacing:1px;font-weight:650;color:var(--muted-foreground,#48636d)}#experiments{display:none}h4{margin:14px 0 6px}p{margin:7px 0}.data{display:grid;grid-template-columns:96px 1fr 54px;align-items:center;gap:8px;margin:4px 0}.data .track{height:11px}.data b{font:12px var(--font-mono,monospace)}.key{display:inline-block;width:11px;height:8px;border-radius:2px;margin-right:4px}.data span{font-size:12px}.legend{display:flex;gap:12px;flex-wrap:wrap;margin:14px 0 9px;font-size:12px}.note{padding:8px 0 2px;border-top:1px solid var(--border,#dbe2e2);margin-top:12px;font-size:12px;color:var(--muted-foreground,#4d636c)}.row strong{font-size:13.5px}.tag{font-size:11px;font-weight:600}#list{border-bottom:1px solid var(--border,#dde3e3)}
@media(max-width:550px){.row{grid-template-columns:22px 1fr 84px;gap:4px 6px;padding:7px 1px}.row .desc{grid-row:2;grid-column:2/4;font-size:12.5px}.hint{display:none}.toolbar{justify-content:center}.tabs button{padding:6px 9px}.ranks{gap:8px}.data{grid-template-columns:76px 1fr 45px}.detail{padding:13px}.toolbar{margin-bottom:6px}}
</style></head><body>
<div class="toolbar"><div class="tabs"><button id="top">Top 10</button><button id="more">Other 10</button><button id="tests">Robot tests</button></div><span class="hint" id="hint">4 model ballots · 40 pts max</span></div>
<div id="ranked"><div id="list"></div><div class="detail" id="detail"></div>
<div class="little">Select any idea for its first test. Each ballot gives 10 points for first down to 1 for tenth. Ties favor more appearances, then the original idea order. These are model preferences. The event gives no scoring weights.</div></div>
<div id="experiments">
<h4>Last Shot &nbsp;·&nbsp; Mean second-shot error in mm</h4>
<div class="little">Smaller is better. Each pair of bars compares the same resets, with and without one correction. 24 pairs per surface per timing setting.</div>
<div class="legend"><span><i class="key" style="background:var(--chart-1,#687b9c)"></i>Repeat blindly</span><span><i class="key" style="background:var(--chart-2,#118877)"></i>Adjust the stroke</span></div>
<div id="puck"></div><div class="tabs" style="margin-top:12px"><button id="fast">0.5 ms updates</button><button id="slow">40 ms updates</button></div>
<p class="little">The puck, surface coefficients and update rates are assumptions. Camera measurements were approximated with ±2 mm noise. The real arm’s timing is unknown.</p>
<h4>Stacked tower &nbsp;·&nbsp; Clean turns in a fixed test grid</h4>
<div class="little">Higher is better. The arm had to pull the center of layer 17, lift it and release it on layer 19 without disturbing the rest of the stack.</div>
<div id="towerChart" style="margin-top:12px"></div>
<div class="note">Loose means the target was 0.2 mm thinner. Hand-started means a 27 mm head start. The proposed hook is a rigid 28 cm attachment. The direct, flush test includes both jaw types. All results come from MuJoCo. No physical trial or reinforcement learning is claimed.</div>
</div>
<script>
const $=id=>document.getElementById(id),ideas=DECK_HERE,surfaces=ERROR_HERE;
const bar=(v,scale=40,color=2)=>'<span class="track"><em style="background:var(--chart-'+color+','+(color===2?'#108579':'#6f809b')+');width:'+v/scale*100+'%"></em></span>';
function choose(i){const o=ideas[i],c=o.copy;
 $('detail').innerHTML='<h3>'+c[2]+'</h3><p>'+c[3]+'</p><p><strong>First test</strong> &nbsp;'+c[4]+'</p><p><strong>Agent</strong> &nbsp;'+c[5]+'</p><div class="ranks">'+['Astra','Opus','Fable','Neon'].map((name,j)=>'<span>'+name+' '+(o.ranks[j]?'#'+o.ranks[j]:'—')+'</span>').join('')+'</div>';
 document.querySelectorAll('.row').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.i===i));}
function show(tab){
 ['top','more','tests'].forEach(n=>$(n).setAttribute('aria-pressed',n===tab));
 $('ranked').hidden=tab==='tests';$('experiments').style.display=tab==='tests'?'block':'none';$('hint').textContent=tab==='tests'?'MuJoCo · offline':'4 model ballots · 40 pts max';
 if(tab==='tests')return;
 let start=tab==='top'?0:10;$('list').replaceChildren();
 for(let i=start;i<start+10;i++){
 let o=ideas[i],b=document.createElement('button');b.className='row';b.dataset.i=i;b.innerHTML='<span class="num">'+String(i+1).padStart(2,'0')+'</span><strong>'+o.copy[0]+'</strong><span class="desc">'+o.copy[1]+'</span><span class="meter">'+bar(o.score)+'<b>'+o.score+'</b></span>';
 b.onclick=()=>choose(i);$('list').appendChild(b)}
 choose(start);
}
const data=(name,val,scale,label,c)=>'<div class="data"><span>'+name+'</span>'+bar(val,scale,c)+'<b>'+label+'</b></div>';
function errors(k){$('fast').setAttribute('aria-pressed',!k);$('slow').setAttribute('aria-pressed',!!k);$('puck').innerHTML=surfaces[k].map(([a,b],i)=>'<div style="margin-bottom:12px">'+data(['Slick','Medium','Grippy'][i],a,22,a.toFixed(2),1)+data('',b,22,b.toFixed(2),2)+'</div>').join('')}
$('towerChart').innerHTML=[['Soft jaws, hook, loose',12,18],['Soft jaws, hand-started, loose',12,18],['Soft jaws, hook, equal thickness',0,18],['Stock jaws, hook, loose',0,18],['Direct pinch, flush',0,16]].map(([name,n,d])=>'<div style="display:grid;grid-template-columns:47% 1fr 49px;gap:8px;align-items:center;font-size:12px;margin:7px 0"><span>'+name+'</span>'+bar(n,d)+'<b>'+n+' / '+d+'</b></div>').join('');
$('fast').onclick=()=>errors(0);$('slow').onclick=()=>errors(1);errors(0);['top','more','tests'].forEach(n=>$(n).onclick=()=>show(n));show('top')
</script></body></html>
