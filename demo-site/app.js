import {cameras,replayActivity,liveActivity,wave} from './activity.js'
import {draw,resize,count} from './scene.js'
import {finish} from './timing.js'
const $=q=>document.querySelector(q)
const send=$('#send'),mic=$('#mic'),prompt=$('input'),voice=$('#voice'),bubble=$('#bubble')
const query=new URLSearchParams(location.search),recording=query.has('record')
const replay=query.get('replay')==='final-1'
const fps=replay?Number(query.get('fps'))||30:count/(finish-2)
let index=0,active=false,preview
function show(text){bubble.hidden=!text;bubble.textContent=text}
function render(i){index=i;draw(i)}
function busy(value){active=value;send.disabled=mic.disabled=prompt.disabled=value}
const replayFrame=replay?(await import('./replay.js')).replayFrame:null
if(replay){
 busy(true)
 await replayFrame(-120)
}else await cameras(!recording)
resize();render(-120);window.addEventListener('resize',()=>{resize();render(index)})
function sequence(frame){
 render(frame-120)
 return replayFrame?.(frame-120)
}
if(recording){
 prompt.readOnly=true;window.frame=sequence;window.frameCount=count+180
}else if(replay){
 const start=performance.now()
 function tick(now){
  const i=(now-start)*fps/1000
  sequence(i)
  if(i<count+120)preview=requestAnimationFrame(tick)
 }
 preview=requestAnimationFrame(tick)
}else{
 const start=performance.now()
 function reveal(now){
  render(Math.min(0,(now-start)*.03-120))
  if(index< -30)preview=requestAnimationFrame(reveal)
  else {render(0);preview=null}
 }
 preview=requestAnimationFrame(reveal)
}
function interruptPreview(){
 if(!preview)return
 cancelAnimationFrame(preview);preview=null;if(index<0)render(0);show('');mic.classList.remove('listening');voice.textContent=''
}
prompt.onfocus=interruptPreview
async function post(path,body={}){
 const r=await fetch('/api/'+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
 if(!r.ok)throw Error('Request failed')
 return r.json()
}
async function start(){
 if(active||recording||!prompt.value.trim())return
 interruptPreview();stopMic();busy(true);show('');render(0)
 voice.textContent='Starting Codex thread · gpt-6.3-astra'
 try{
  const job=await post('task',{text:prompt.value.trim()})
  const events=new EventSource('/api/task/'+job.id+'/events')
  const update=job.live?liveActivity(job):null
  let output='',origin,animation
  function stop(message){
   events.close();cancelAnimationFrame(animation);busy(false);voice.textContent=message
  }
  function tick(now){
   const elapsed=(now-origin)/1000
   const i=(elapsed-2)*fps
   render(Math.max(0,i))
   const result=replayActivity(i)
   if(elapsed>3)show('')
   if(elapsed<2+count/fps)animation=requestAnimationFrame(tick)
   else {show(result);stop('')}
  }
  events.onmessage=e=>{
   const msg=JSON.parse(e.data)
   if(job.live){
    output=(output+(msg.output||'')).slice(-4096)
    const id=msg.thread_id||output.match(/session id:\s*([\da-f-]{36})/i)?.[1]
    update(msg,id)
    if(id){voice.textContent='';show('On it!')}
    if(msg.end){show('');stop(msg.code===0?'Codex finished · verify the workspace':'Codex stopped · check the task')}
    return
   }
   if(msg.phase==='listening'){origin=performance.now();animation=requestAnimationFrame(tick)}
   if(msg.phase==='planning'){show('On it!');voice.textContent=''}
   if(msg.end)events.close()
  }
  events.onerror=()=>{show('');stop('Connection lost · check task status')}
 }catch{busy(false);voice.textContent='Could not start task'}
}
$('form').onsubmit=e=>{e.preventDefault();start()}
let pc,stream,channel,timer,timeout,context,meter
function stopMic(){
 clearTimeout(timer);clearTimeout(timeout);cancelAnimationFrame(meter);context?.close();context=null
 const current=pc,dc=channel
 pc=channel=null
 stream?.getTracks().forEach(t=>t.stop())
 voice.textContent='';mic.classList.remove('listening')
 if(dc?.readyState!=='open')return current?.close()
 const fallback=setTimeout(()=>current.close(),4000)
 dc.onmessage=e=>{
  if(JSON.parse(e.data).type==='session.closed'){clearTimeout(fallback);current.close()}
 }
 dc.send(JSON.stringify({type:'session.close'}))
}
mic.onclick=async()=>{
 if(pc)return stopMic()
 if(active||recording)return
 interruptPreview()
 try{
 const token=await post('realtime/session')
 if(active||pc)return
 if(!token.available)throw Error()
 const conn=pc=new RTCPeerConnection()
 voice.textContent='Connecting…';mic.classList.add('listening')
 stream=await navigator.mediaDevices.getUserMedia({audio:true})
 if(conn!==pc){stream.getTracks().forEach(t=>t.stop());return}
 context=new AudioContext()
 const analyser=context.createAnalyser(),samples=new Uint8Array(256)
 analyser.fftSize=256
 context.createMediaStreamSource(stream).connect(analyser)
 function animate(now){
  analyser.getByteTimeDomainData(samples)
  wave(now*.03,Math.min(1,.12+Math.max(...samples.map(x=>Math.abs(x-128)))/30))
  meter=requestAnimationFrame(animate)
 }
 meter=requestAnimationFrame(animate)
 conn.addTrack(stream.getAudioTracks()[0],stream)
 const audio=new Audio();conn.ontrack=e=>{audio.srcObject=e.streams[0];audio.play().catch(()=>{})}
 channel=conn.createDataChannel('oai-events')
 let text=''
 channel.onmessage=e=>{
 if(conn!==pc)return
 const msg=JSON.parse(e.data)
 if(msg.type==='session.started')voice.textContent='Listening…'
 if(msg.type==='session.input_transcript.delta'){
 text+=msg.delta;prompt.value=text.trim();clearTimeout(timer)
 timer=setTimeout(()=>{stopMic();voice.textContent='Press Enter to send';prompt.focus()},1500)
 }
 if(msg.type==='error')stopMic()
 }
 timeout=setTimeout(stopMic,45000)
 await conn.setLocalDescription(await conn.createOffer())
 if(conn.iceGatheringState!=='complete')await new Promise(resolve=>{
 conn.onicegatheringstatechange=()=>{if(conn.iceGatheringState==='complete')resolve()}
 setTimeout(resolve,3500)
 })
 if(conn!==pc)return
 const answer=await post('realtime/session',{value:token.value,sdp:conn.localDescription.sdp})
 await conn.setRemoteDescription({type:'answer',sdp:answer.sdp})
 }catch{stopMic();voice.textContent='Voice unavailable · type instead'}
}
window.addEventListener('pagehide',stopMic)
