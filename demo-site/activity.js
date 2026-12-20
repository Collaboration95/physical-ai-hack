import {run,count} from './scene.js'
const $=id=>document.getElementById(id)
const feeds=[...document.querySelectorAll('figure img')]
const sheets=feeds.map((img,i)=>{
 const sheet=new Image()
 sheet.src='views-'+i+'.jpg'
 return sheet
})
const ends=run.frames.filter((f,i)=>f.job!==run.frames[i+1]?.job)
const clock=seconds=>[Math.floor(seconds/60),Math.floor(seconds%60)].map(n=>String(n).padStart(2,'0')).join(':')
const elapsed=e=>e.t-run.timelapse.first_frame_t
const duration=elapsed({t:run.timelapse.last_frame_t})
const steps=[{frame:1,t:run.timelapse.first_frame_t,label:'Observe · 3 cameras'}]
for(const [job,label] of [[4,'Approach blocks'],[10,'Align gripper'],[56,'Lift blue'],[65,'Align gripper'],[108,'Approach green'],[119,'Move clear']]){
 steps.push({...ends.find(e=>e.job===job),label})
}
for(const e of run.events){
 const color=({46:'green',54:'blue'})[e.job]||e.block
 steps.push({...e,label:e.type==='release'?'Place · floor '+e.floor:'Grasp '+color})
}
for(const [job,label] of [[76,'Grasp orange'],[79,'Reset orange'],[118,'Lift clear'],[121,'Close gripper']]){
 steps.push({...ends.find(e=>e.job===job),label})
}
steps.sort((a,b)=>a.frame-b.frame)
const bars=Array.from({length:11},()=>$('bar').appendChild(document.createElement('b')))
const waves=Array.from({length:15},()=>$('wave').appendChild(document.createElement('b')))
export function wave(t,level=1){
 waves.forEach((b,i)=>b.style.height=12+level*82*Math.abs(Math.sin(t*.32+i*.68)*Math.sin(i*.22+t*.08))+'%')
}
function progress(n,floor){
 $('blocks').textContent=n+' / 11 blocks'
 $('floors').textContent='Floor '+floor+' / 6'
 bars.forEach((b,i)=>b.classList.toggle('on',i<n))
}
let prior
function log(rows){
 const key=JSON.stringify(rows)
 if(key===prior)return
 prior=key
 $('log').replaceChildren(...rows.map(([t,label])=>{
  const row=document.createElement('div'),stamp=document.createElement('time')
  stamp.textContent=clock(t);row.append(stamp,label)
  return row
 }))
}
let lastJob=-1
function stills(job){
 if(job===lastJob)return
 lastJob=job
 feeds.forEach((img,i)=>{
  const figure=img.parentNode
  figure.style.backgroundImage='url("'+sheets[i].src+'")'
  figure.style.backgroundPosition=(job%11)*10+'% '+Math.floor(job/11)*100/11+'%'
  if(!img.dataset.fresh)img.hidden=true
 })
}
export async function cameras(useProxy){
 await Promise.all(sheets.map(s=>s.decode()))
 stills(0)
 if(!useProxy)return
 for(const img of feeds){
  async function refresh(){
   try{
    const next=new Image()
    next.src='/cam/'+img.dataset.camera+'?t='+Date.now()
    await next.decode()
    img.src=next.src;img.dataset.fresh='1';img.hidden=false
   }catch{delete img.dataset.fresh;img.hidden=true}
   setTimeout(refresh,document.hidden?10000:2000)
  }
  refresh()
 }
}
export function replayActivity(i){
 const n=Math.floor(i)+1,done=i>=count
 const visible=steps.filter(e=>e.frame<=n)
 const placed=visible.filter(e=>e.type==='release')
 progress(placed.length,placed.at(-1)?.floor||0)
 $('thread').textContent=i< -40?'SO-101':'Run · final-1'
 const rows=visible.map(e=>[elapsed(e),e.label])
 if(i<0)rows.push([0,i< -40?'Listening…':'Start thread'])
 if(done)rows.push([duration,'Done ✓'])
 log(rows.slice(-3))
 stills(n>=1309?122:ends.findLast(e=>e.frame<=n)?.job??(n>1?1:0))
 return done?'Done ✓ · '+placed.length+' blocks · '+clock(duration):''
}
export function liveActivity(job){
 const start=performance.now(),rows=[]
 $('thread').textContent='Task · '+job.id.slice(0,8)
 $('thread').title=job.id
 $('floors').textContent='SO-101';$('blocks').textContent='Codex'
 bars.forEach(b=>b.classList.remove('on'))
 // Do not render raw Codex output, shell commands or unverified placement counts.
 return (msg,id)=>{
  if(id){$('thread').textContent='ID · '+id.slice(0,8);$('thread').title=id}
  const label=msg.end?(msg.code===0?'Thread finished':'Thread stopped'):
   msg.phase==='planning'?'Start thread':id&&rows.length<2?'Thread ready':
   /\b(observe|observation)\b/i.test(msg.output)?'Observe':
   /\bgrasp\b/i.test(msg.output)?'Check grasp':
   /\bplace\b/i.test(msg.output)?'Check placement':'Working…'
  if(rows.at(-1)?.[1]!==label)rows.push([(performance.now()-start)/1000,label])
  log(rows.slice(-3))
 }
}
