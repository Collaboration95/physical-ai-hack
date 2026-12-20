import {starts,finish} from './timing.js'
import {createServer} from 'node:http'
import {readFile} from 'node:fs/promises'
import {spawn} from 'node:child_process'
import {parseEnv} from 'node:util'
import {randomUUID} from 'node:crypto'
const root=new URL('../',import.meta.url)
const LIVE_MODEL='gpt-live-1.2'
const key=process.env.OPENAI_API_KEY || parseEnv(await readFile(new URL('.env',root),'utf8').catch(()=>'' )).OPENAI_API_KEY
const live=process.env.JIBNIP_LIVE==='1'
const tokens=new Set(),jobs=new Map()
let busy=false
const types={json:'application/json',stl:'model/stl',urdf:'application/xml',html:'text/html',js:'text/javascript',css:'text/css',jpg:'image/jpeg',woff2:'font/woff2'}
const files=['replay.js','assets/replay/timeline.json','activity.js','views-0.jpg','views-1.jpg','views-2.jpg','room.js','table.js','furniture.js','geist-var.woff2','frame.html','assets/replay/final-1.json','STLLoader.js','RoomEnvironment.js','wood.js','timing.js',
 'assets/so101/base_motor_holder_so101_v1.stl',
 'assets/so101/base_so101_v2.stl',
 'assets/so101/motor_holder_so101_base_v1.stl',
 'assets/so101/motor_holder_so101_wrist_v1.stl',
 'assets/so101/robot-soft-gripper-camera.urdf',
 'assets/so101/rotation_pitch_so101_v1.stl',
 'assets/so101/soft-gripper-camera/body.stl',
 'assets/so101/soft-gripper-camera/camera_mount.stl',
 'assets/so101/soft-gripper-camera/fixed_finger.stl',
 'assets/so101/soft-gripper-camera/moving_carrier.stl',
 'assets/so101/soft-gripper-camera/moving_finger.stl',
 'assets/so101/sts3215_03a_no_horn_v1.stl',
 'assets/so101/sts3215_03a_v1.stl',
 'assets/so101/under_arm_so101_v1.stl',
 'assets/so101/upper_arm_so101_v1.stl',
 'assets/so101/waveshare_mounting_plate_so101_v2.stl',
 'assets/so101/wrist_roll_pitch_so101_v2.stl',
 'index.html','style.css','app.js','scene.js','rounded.js','three.module.min.js','nunito.woff2','000.jpg','001.jpg','002.jpg']
createServer(async(req,res)=>{
 const send=(body,status=200,type='application/json')=>{
  res.writeHead(status,{'Content-Type':type,'Cache-Control':'no-store'})
  res.end(Buffer.isBuffer(body)?body:JSON.stringify(body))
 }
 try{
 const host=req.headers.host
 if(!['127.0.0.1:8796','localhost:8796'].includes(host)||req.headers.origin&&req.headers.origin!=='http://'+host)return send({},403)
 const path=new URL(req.url,'http://'+host).pathname
 if(req.method==='GET'){
 const file=path==='/'?'index.html':path.slice(1)
 if(files.includes(file)||/^assets\/replay\/cams\/(iphone|workspace|wrist)-\d{1,5}\.jpg$/.test(file))return send(await readFile(new URL(file,import.meta.url)),200,types[file.split('.').pop()])
 if(/^\/cam\/(iphone|workspace|wrist)$/.test(path)){
  try{
   const r=await fetch('http://127.0.0.1:8795'+path,{redirect:'error',signal:AbortSignal.timeout(1400)})
   if(r.ok&&r.headers.get('content-type')?.startsWith('image/'))return send(Buffer.from(await r.arrayBuffer()),200,r.headers.get('content-type'))
  }catch{}
  return send({},204)
 }
 const id=path.match(/^\/api\/task\/([\da-f-]+)\/events$/)?.[1],job=jobs.get(id)
 if(!job)return send({},404)
 res.writeHead(200,{'Content-Type':'text/event-stream','Cache-Control':'no-cache'})
 for(const event of job.history)res.write(event)
 if(job.finished)return res.end()
 job.clients.add(res);res.on('close',()=>job.clients.delete(res));return
 }
 if(req.method!=='POST'||req.headers['content-type']!=='application/json')return send({},415)
 let raw=''
 for await(const chunk of req){raw+=chunk;if(raw.length>65536)return send({},413)}
 const body=JSON.parse(raw||'{}')
 if(path==='/api/realtime/session'&&!body.sdp){
  if(!key)return send({available:false})
  // GPT Live accepts an SDP offer on the server. Issue a one-use local client secret.
  const value=randomUUID();tokens.add(value);setTimeout(()=>tokens.delete(value),60000)
  return send({available:true,value,live,model:LIVE_MODEL})
 }
 if(path==='/api/realtime/session'){
  if(!tokens.delete(body.value)||typeof body.sdp!=='string')return send({},403)
  const r=await fetch('https://api.openai.com/v1/live/connections',{method:'POST',headers:{Authorization:'Bearer '+key,'Content-Type':'application/json'},body:JSON.stringify({
   session:{model:LIVE_MODEL,instructions:'Listen for a single robot command. Acknowledge briefly. Never claim that motion occurred.',delegation:{type:'responses',responses:{model:'gpt-6-luna',instructions:'Acknowledge the command briefly.'}}},
   transport:{type:'webrtc',sdp:body.sdp}
  })})
  if(!r.ok)return send({},502)
  const ticket=await r.json()
  return send({id:ticket.id,expires_at:ticket.expires_at,sdp:ticket.transport.sdp})
 }
 if(path!=='/api/task'||typeof body.text!=='string'||!body.text.trim()||body.text.length>2000)return send({},400)
 if(live&&busy)return send({error:'Agent busy'},409)
 const id=randomUUID(),job={history:[],clients:new Set()};jobs.set(id,job)
 function emit(data){
  const msg='data: '+JSON.stringify(data)+'\n\n'
  job.history.push(msg);if(job.history.length>200)job.history.shift()
  for(const c of job.clients)c.write(msg)
  if(data.end){
   job.finished=true;for(const c of job.clients)c.end()
   setTimeout(()=>jobs.delete(id),120000)
  }
 }
 send({id,live})
 if(!live){
  emit({phase:'listening'})
  setTimeout(()=>emit({phase:'planning',plan:'Five alternating pairs and a green top block'}),600)
  for(let i=0;i<11;i++)setTimeout(()=>emit({phase:'running',block:i+1}),starts[i]*1000)
  setTimeout(()=>emit({phase:'done',end:true}),finish*1000)
  return
 }
 busy=true
 emit({phase:'planning'})
 const child=spawn('codex',['exec','--model','gpt-6.3-astra','-c','model_reasoning_effort="high"','Read hack/RUA-AGENT.md first. Follow its safety and session ownership requirements, verify fresh views and controller state before motion. Task: '+body.text],{cwd:root,stdio:['ignore','pipe','pipe']})
 for(const stream of [child.stdout,child.stderr])stream.setEncoding('utf8').on('data',output=>emit({output}))
 child.on('error',()=>emit({output:'Could not launch Codex'}))
 child.on('close',code=>{busy=false;emit({end:true,code})})
 }catch{send({error:'Request failed'},400)}
}).listen(8796,'127.0.0.1',()=>console.log('Jibnip 8796',live?'live':'simulation'))
