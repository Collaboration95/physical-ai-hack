import * as T from './three.module.min.js'
import {RoundedBoxGeometry} from './rounded.js'
import {RoomEnvironment} from './RoomEnvironment.js'
import {STLLoader} from './STLLoader.js'
import {paint} from './wood.js'

const V=(...a)=>new T.Vector3(...a), pi=Math.PI
import {makeRoom} from './room.js'
const scene=new T.Scene(), cam=new T.OrthographicCamera(-1,1,1,-1,.005,85)
const action=new T.Group();scene.add(action)
const renderer=new T.WebGLRenderer({canvas:document.querySelector('canvas'),antialias:true,alpha:true})
renderer.shadowMap.enabled=true
renderer.shadowMap.type=T.PCFShadowMap
const pm=new T.PMREMGenerator(renderer),room=new RoomEnvironment()
scene.environment=pm.fromScene(room,.035).texture
scene.environmentIntensity=.155
pm.dispose();room.dispose()
const cameraPath=makeRoom(scene,cam,renderer)
function mesh(parent,geo,material,x=0,y=0,z=0){
 const m=new T.Mesh(geo,material)
 m.castShadow=m.receiveShadow=true;parent.add(m);m.position.set(x,y,z);return m
}
const mat=(color,roughness=.52,metalness=0)=>new T.MeshStandardMaterial({color,roughness,metalness,envMapIntensity:.31})
const shell=mat(0xe4e1d9),servo=mat(0x34383e,.41,.28),rubber=mat(0x212326,.86)
const H=.0157

// Preserve the URDF link frames. All lengths are in metres.
const dir='./assets/so101/', loader=new STLLoader(),cache=new Map()
const xml=await (await fetch(dir+'robot-soft-gripper-camera.urdf')).text()
const robot=new DOMParser().parseFromString(xml,'application/xml')
const vector=(el,key)=> (el?.getAttribute(key)||'0 0 0').split(/\s+/).map(Number)
function origin(obj,node){
 const el=node.querySelector('origin')
 obj.position.fromArray(vector(el,'xyz'))
 obj.rotation.set(...vector(el,'rpy'),'ZYX')
}
const links={},joints={}
for(const el of robot.querySelectorAll('robot > link'))links[el.getAttribute('name')]=new T.Group()
for(const joint of robot.querySelectorAll('robot > joint')){
 const frame=new T.Group(),child=links[joint.querySelector('child').getAttribute('link')]
 links[joint.querySelector('parent').getAttribute('link')].add(frame)
 origin(frame,joint);frame.add(child)
 const axis=V(...vector(joint.querySelector('axis'),'xyz'))
 joints[joint.getAttribute('name')]=angle=>child.quaternion.setFromAxisAngle(axis,angle)
}
await Promise.all([...robot.querySelectorAll('visual')].map(async el=>{
 const link=links[el.parentElement.getAttribute('name')]
 const file=el.querySelector('mesh')?.getAttribute('filename')
 if(!file){
  origin(mesh(link,new T.BoxGeometry(...vector(el.querySelector('box'),'size')),servo),el)
  const lens=mesh(link,new T.CylinderGeometry(.008,.008,.009,32),mat(0x121820,.16,.55),0,0,.019)
  lens.rotation.x=pi/2
  return
 }
 if(!cache.has(file))cache.set(file,loader.loadAsync(dir+file))
 const material=file.includes('finger')?rubber:file.includes('sts3215')?servo:shell
 origin(mesh(link,await cache.get(file),material),el)
}))
const root=links.base_link
root.rotation.set(-pi/2,0,pi,'YXZ')
action.add(root)
const label=document.createElement('canvas')
label.width=512;label.height=128
const ctx=label.getContext('2d')
ctx.fillStyle='#23272b';ctx.font='bold 55px Arial'
ctx.fillText('Hebbian',112,58);ctx.fillText('Robotics',112,114)
for(const x of [15,70])ctx.fillRect(x,19,22,93)
ctx.fillRect(33,54,40,21)
const ink=new T.MeshBasicMaterial({map:new T.CanvasTexture(label),transparent:true,depthWrite:false})
for(const side of [-1,1]){
 const badge=new T.Mesh(new T.PlaneGeometry(.055,.01375),ink)
 badge.position.set(-.059,0,.0182+side*(side>0?.03575:.03186))
 badge.rotation.y=side<0?pi:0
 links.upper_arm_link.add(badge)
}

export const run=await (await fetch('./assets/replay/final-1.json')).json()
export const count=run.timelapse.frames
const rad=pi/180
const frames=new Map(run.frames.map(f=>[f.frame,f]))
const first=run.frames[0],last=run.frames.at(-1)
function pose({joints:angles,gripper_deg}){
 run.joints.forEach((name,i)=>joints[name](angles[i]*rad))
 joints.gripper(gripper_deg*rad)
 root.updateMatrixWorld(true)
}
// The limited salute is stored in result-122.error.record, outside the success list.
export function sample(n){
 if(frames.has(n))return frames.get(n)
 if(n<first.frame)return {joints:[.8,-8.1,3,96.3,-87.3],gripper_deg:21.4}
 if(last.job===121){
  const u=T.MathUtils.clamp((n-1304)/5,0,1)
  return {...last,joints:[-47.3,-35.2,7.2,94.7,-47.6].map((v,i)=>T.MathUtils.lerp(last.joints[i],v,u))}
 }
 return last
}
const palette={blue:0x098de0,green:0x0eac56,yellow:0xffc000,red:0xe41929,orange:0xff6518}
const brick=new RoundedBoxGeometry(.075,H,.025,3,.0011)
const events=new Map(run.events.map(e=>[e.job,e]))
// Job numbers identify the same physical pieces across the orange re-grasp.
// Pickup jaw yaw comes from the final achieved pose before each grasp.
const moves=[[11,14,93.86],[19,23,57.03],[27,31,187.02],[35,41,100.1],[46,50,93.33],[54,58,87.79],[67,71,190.01],[82,86,230.97],[90,95,82.08],[100,105,71.1],[111,116,146.16]]
const shadowCanvas=document.createElement('canvas')
shadowCanvas.width=shadowCanvas.height=128
const shadowCtx=shadowCanvas.getContext('2d')
shadowCtx.filter='blur(8px)';shadowCtx.fillRect(15,15,98,98)
const shadowMat=new T.MeshBasicMaterial({map:new T.CanvasTexture(shadowCanvas),transparent:true,opacity:.58,depthWrite:false})
const blocks=moves.map(([a,b,yaw],i)=>{
 const pick=events.get(a),drop=events.get(b)
 // Overhead frames 415–455 show green first on floor three.
 const color=a===46?'green':a===54?'blue':pick.block
 const material=paint(palette[color],i+1);material.envMapIntensity=.22
 const m=mesh(action,brick,material)
 const shadow=new T.Mesh(new T.PlaneGeometry(.098,.034),shadowMat)
 action.add(shadow)
 return {m,shadow,pick,drop,yaw}
})
function rest(m,[x,y],yaw,floor=1){
 m.position.set(-x/1000,(floor-.5)*H,y/1000)
 m.rotation.set(0,(yaw-90)*rad,0)
}
function carry(m){
 const frame=links.gripper_frame_link
 frame.getWorldPosition(m.position)
 const x=V().setFromMatrixColumn(frame.matrixWorld,1).normalize()
 const y=V().setFromMatrixColumn(frame.matrixWorld,2).negate().normalize()
 m.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,x.clone().cross(y)))
}
function place({m,shadow,pick,drop,yaw},n){
 const floor=drop.floor
 if(n>=drop.frame)rest(m,drop.position_mm,floor%2?90:180,floor)
 else if(n>=pick.frame)carry(m)
 else if(pick.job===82&&n<(events.get(76)?.frame??734))rest(m,[86.4,134.6],234.22)
 else if(pick.job===82&&n<(events.get(79)?.frame??770))carry(m)
 // Approximate the loose pieces before the two setup changes in the overhead footage.
 else if(pick.job===67&&n<575)rest(m,[302,11],211)
 else if(pick.job===90&&n<827)rest(m,[143,128],178)
 else if(pick.job===100&&n<828)rest(m,[245,274],160)
 else if(pick.job===111&&n<825)rest(m,[178,175],175)
 else rest(m,pick.position_mm,yaw)
 shadow.visible=m.position.y<.012
 shadow.position.set(m.position.x,.0001,m.position.z)
 shadow.rotation.set(-pi/2,m.rotation.y,0,'YXZ')
}
export function draw(index){
 const n=1+T.MathUtils.clamp(Math.floor(index),0,count-1)
 pose(sample(n))
 blocks.forEach(b=>place(b,n))
 const u=(n-1)/(count-1),zoom=u*u*(3-2*u)
 cameraPath((index+120)/30,zoom,cam.aspect,action)
 renderer.render(scene,cam)
}
export function resize(){
 const {clientWidth:w,clientHeight:h}=renderer.domElement
 renderer.setPixelRatio(Math.min(2,devicePixelRatio));renderer.setSize(w,h,false)
 cam.aspect=w/h
}
