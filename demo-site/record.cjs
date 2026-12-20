// Deterministic local capture only. No task or voice requests are sent.
const {chromium}=require('playwright')
const {spawn}=require('node:child_process')
const {once}=require('node:events')
const [, ,dir,mode]=process.argv
if(!dir)throw Error('Supply an output directory')
async function capture(browser,kind){
 const framed=kind==='browser'
 const p=await browser.newPage({viewport:{width:kind==='full'?1920:1080,height:1080}})
 await p.route('**/*',route=>{
  const url=new URL(route.request().url())
  if(url.origin!=='http://127.0.0.1:8796'||/^\/(api|cam)\//.test(url.pathname))return route.abort()
  return route.continue()
 })
 p.on('console',m=>console.log(m.type(),m.text()));p.on('pageerror',e=>console.log('ERROR',e))
 await p.goto('http://127.0.0.1:8796/'+(framed?'frame.html':'')+'?record&replay=final-1&fps=30')
 const page=framed?p.frames()[1]:p.mainFrame()
 await page.waitForFunction(()=>typeof window.frame==='function')
 await page.evaluate(()=>document.fonts.ready)
 const count=await page.evaluate(()=>window.frameCount)
 if(count!==1593)throw Error('Unexpected replay duration: '+count)
 if(kind==='canvas')await page.addStyleTag({content:'header,aside,form,#bubble,#title{display:none}main,section{display:block;padding:0}.stage,section{height:100%;border-radius:0}'})
 const cdp=await p.context().newCDPSession(p)
 const enc=['-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart']
 const outputs=framed?['-filter_complex','[0:v]split[square][src];[src]crop=960:1080:60:0[narrow]','-map','[square]',...enc,dir+'/sim-browser-replay-v3.mp4','-map','[narrow]',...enc,dir+'/sim-browser-replay-v3-960x1080.mp4']:[...enc,dir+'/sim-recording-'+kind+'.mp4']
 const ff=spawn('/opt/homebrew/bin/ffmpeg',['-n','-loglevel','error','-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','-',...outputs],{stdio:['pipe','inherit','inherit']})
 const done=once(ff,'close')
 try{
 let jpeg
 for(let i=0;i<count;i++){
  if(i%150===0)console.log(kind,i,new Date().toISOString())
  if(i<=1533&&(kind!=='canvas'||i===0||i>120)){
   await page.evaluate(n=>window.frame(n),i)
   const {data}=await cdp.send('Page.captureScreenshot',{format:'jpeg',quality:96,optimizeForSpeed:true})
   jpeg=Buffer.from(data,'base64')
  }
  if(!ff.stdin.write(jpeg))await once(ff.stdin,'drain')
 }
 }finally{ff.stdin.end()}
 if((await done)[0])throw Error('Encoding failed')
 await p.close()
}
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',args:['--enable-unsafe-swiftshader']})
 try{
 for(const kind of mode?[mode]:['browser','full','canvas'])await capture(browser,kind)
 }finally{await browser.close()}
})()
