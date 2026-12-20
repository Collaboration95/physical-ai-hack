import {run,count,sample} from './scene.js'

const data=await (await fetch('assets/replay/timeline.json')).json()
const {stats,frames,messages,tools,jobs,contacts}=data
// A dropped camera frame can leave three records in one interval.
// Defer overflow by one frame so both job steps remain visible.
let cursor=-1
const latestByFrame=frames.map(([t])=>{
 for(let k=0;k<2&&tools[cursor+1]?.[0]<=t;k++)cursor++
 return cursor
})
const releases=run.events.filter(e=>e.type==='release')
const $=selector=>document.querySelector(selector)
const clock=s=>[Math.floor(s/60),Math.floor(s%60)].map(v=>String(v).padStart(2,'0')).join(':')
document.body.classList.add('replay')
$('header .progress').innerHTML=['Elapsed','Jobs','Grasps','Floor','Blocks','Jaw ≈'].map(label=>
 '<span>'+label+'<b></b></span>').join('')
const counters=[...document.querySelectorAll('.progress b')]
$('section').append($('.feeds'))
$('article').innerHTML=`
 <small id="thread">Replay · final-1</small>
 <h1>Codex thread</h1><span class="model"></span>
 <div id="history"></div><div id="message"></div>
 <div id="calls"></div>`
$('.model').textContent=data.model
$('#title').textContent='One more room'
const summary=document.createElement('footer')
$('main').append(summary)
const feeds=[...document.querySelectorAll('figure img')]
let previous=-1,ready,priorTool,priorMsg
function images(i){
 if(previous===i)return ready
 previous=i
 return ready=Promise.all(feeds.map(async(img,k)=>{
  const src='assets/replay/cams/'+img.dataset.camera+'-'+frames[i][k+1]+'.jpg'
  if(img.getAttribute('src')===src)return
  const next=new Image()
  next.src=src
  await next.decode()
  if(previous!==i)return
  next.alt=img.alt
  next.dataset.camera=img.dataset.camera
  img.replaceWith(next)
  feeds[k]=next
 }))
}
function thread(n){
 const current=messages.findLast(m=>m.frame<=n&&m.who==='astra')
 const user=messages.findLast(m=>m.frame<=n&&m.who==='user')
 const prev=messages.findLast(m=>m.who==='astra'&&m.frame<current?.frame)
 const history=$('#history')
 $('#thread').textContent=current?'Astra · '+current.t.slice(11,19)+' UTC':'Replay · final-1'
 if(!current){
  history.className=''
  history.textContent='Final take · Astra builds centre tower'
  $('#message').textContent=stats.blocks+' blocks · '+stats.levels+' levels'
  priorMsg=null
 }
 if(current&&user&&user.frame>(prev?.frame||0)){
  history.textContent='You  ·  '+user.text
  history.className='user'
 }else if(current){
  history.className=''
  history.textContent=prev?.text.split(/(?<=\.) /).at(-1)||''
 }
 const msg=$('#message')
 if(current&&current!==priorMsg){
  priorMsg=current
  msg.replaceChildren(...(current?.text.split(' ')||[]).map(word=>{
   const span=document.createElement('span')
   span.textContent=word+' '
   return span
  }))
 }
 if(current){
  const visible=Math.ceil(msg.children.length*Math.min(1,(n-current.frame+2)/12))
  for(let k=0;k<msg.children.length;k++)msg.children[k].style.visibility=k<visible?'visible':'hidden'
 }
 const latest=latestByFrame[n-1]
 if(latest===priorTool)return
 priorTool=latest
 $('#calls').replaceChildren(...tools.slice(Math.max(0,latest-1),latest+1).reverse().map(([,name,result,call])=>{
  const row=document.createElement('div')
  const [job,action]=name.split(' · ')
  if(result){
   const outcome=document.createElement('b')
   outcome.textContent=result
   row.append(outcome,job,document.createElement('br'),call)
  }else row.append(job+' · '+action)
  return row
 }))
}
export function replayFrame(index){
 const i=Math.max(0,Math.min(count-1,Math.floor(index))),n=i+1,t=frames[i][0]
 const placed=releases.filter(e=>e.frame<=n)
 const values=[clock(t-frames[0][0]),(jobs.findLastIndex(s=>s<=t)+1)+'/'+stats.jobs,
  (contacts.findLastIndex(s=>s<=t)+1)+'/'+stats.grasps,(placed.at(-1)?.floor||0)+'/'+stats.levels,
  placed.length+'/'+stats.blocks,sample(n).gripper_deg.toFixed(1)+'°']
 counters.forEach((el,k)=>el.textContent=values[k])
 thread(n)
 const done=index>=count
 summary.classList.toggle('done',done)
 summary.textContent=done?
  `Done · ${stats.blocks} blocks · ${stats.levels} levels · ${stats.jobs} jobs · ${stats.faults} faults · ${clock(stats.wall_seconds_to_withdrawal)}`:
  'SO-101   /   Joint replay   ·   Interpolated encoder readings   ·   Nearest wrist observation'
 return images(i)
}
