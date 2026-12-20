import * as T from './three.module.min.js'
import {RoundedBoxGeometry} from './rounded.js'
// Material coordinates follow the timber, even on the travelling facets.
const grain=`
float hashWood(vec2 p){
 vec3 p3=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
 p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);
}
float oak(vec2 p){
 vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(hashWood(i),hashWood(i+vec2(1,0)),f.x),mix(hashWood(i+vec2(0,1)),hashWood(i+1.),f.x),f.y);
}
float fibres(vec2 uv){
 float b=oak(uv*vec2(53.,4.9)),c=oak(uv*vec2(165.,10.));
 float x=uv.x+.0049*b+.00115*c;
 float fine=oak(vec2(1380.*x,22.*uv.y));
 float pore=oak(vec2(3200.*x,260.*uv.y));
 float rings=sin((x+.009*b+.013)*892.);
 float f=1.-smoothstep(.00035,.003,max(abs(dFdx(x)),abs(dFdy(x))));
 return .534+.38*b+.31*c+f*(.17*(fine-.5)+.20*(pore-.5)+.056*rings);
}
vec3 timber(vec3 p){
 vec2 uv=vec2(p.x+.27*p.y,p.z);
 float layer=floor((p.x+.534)/.091);
 float rim=smoothstep(-.0335,-.032,p.x)+1.-smoothstep(-.469,-.468,p.x);
 float joint=min(abs(p.x+.033),abs(p.x+.4685));
 float sheen=1.-.56*exp(-joint*1640.);
 float seam=abs(fract((p.x+.033)*9.185)-.5);
 sheen*=1.-.18*exp(-seam*180.);
 float hair=oak(uv*vec2(920.,45.));
 sheen+=.18*pow(hair,8.);
 float oil=.79+.11*hashWood(vec2(layer,9.))+.12*oak(uv*vec2(38.,3.4));
 vec3 mahogany=mix(vec3(.083,.018,.010),vec3(.226,.066,.029),oak(uv*vec2(9.,3.7))*.66);
 vec3 honey=mix(vec3(.27,.065,.011),vec3(.52,.174,.021),oak(uv*vec2(34.,3.1)));
 return mix(mahogany,honey,rim)*fibres(uv+vec2(layer*.24,0.))*sheen*oil;
}
float front(vec3 p){return .045-p.x+.22*p.z;}
`
const vary='varying vec3 local;\nvarying vec3 worldP;\n'
function coordinates(s){
 s.vertexShader=vary+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n local=position;worldP=(modelMatrix*vec4(position,1.)).xyz;')
 s.fragmentShader=vary+grain+s.fragmentShader
}
export const landing={value:0},masterTime={value:0}
export function paint(color,index){
 const mat=new T.MeshStandardMaterial({color,roughness:.57})
 mat.onBeforeCompile=s=>{
  coordinates(s);s.uniforms.indexWood={value:index};s.uniforms.landed=landing;s.uniforms.masterTime=masterTime
  s.fragmentShader='uniform float indexWood,landed,masterTime;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
   vec2 uvW=vec2(local.y+local.z*.68,local.x)+vec2(.093,.07)*indexWood;
   float fbr=fibres(uvW);
   diffuseColor.rgb*=.54+.58*fbr;
   float seam=.73+.27*smoothstep(-.005,-.0034,local.y);
   float edge=.86+.14*smoothstep(0.,.00155,.005-abs(local.y));
   float over=1.-.52*landed*(1.-smoothstep(.010,.014,abs(worldP.z+.00218)))*smoothstep(.068,.069,worldP.y)*(1.-step(21.5,indexWood));
   float fingertip=step(21.5,indexWood)*(1.-smoothstep(5.24,5.54,masterTime))*exp(-pow(abs(local.x)*157.,2.)-pow(abs(local.y-.003)*123.,2.));
  `).replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
   roughnessFactor+=.14*(fbr-.9);
  `).replace('#include <opaque_fragment>',`
    outgoingLight*=seam*edge*over*(1.-.26*fingertip);
    outgoingLight=mix(outgoingLight,min(outgoingLight,diffuseColor.rgb*1.9+.11),.76);
    #include <opaque_fragment>`)
 }
 return mat
}
export function surface(scene,X,Z){
 const time={value:0},blade={value:1}
 const mat=new T.MeshStandardMaterial({color:0xffffff,roughness:.59})
 mat.onBeforeCompile=s=>{
   coordinates(s);s.uniforms.blade=blade;s.uniforms.time= time
   s.fragmentShader='uniform float blade,time;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
    float burn=blade-front(worldP);
    if(burn<0.)discard;
    diffuseColor.rgb=timber(worldP);
    float rough=fibres(worldP.xz);
    vec2 toStack=abs(worldP.xz-vec2(${X},${Z}))-.03;
    float edgeStack=length(max(toStack,0.));
    vec2 toBase=abs(worldP.xz-vec2(-.020,0.))-vec2(.045,.054);
    float edgeBase=length(max(toBase,0.));
    float ao=(.44*exp(-edgeStack*489.)+.29*exp(-edgeStack*49.))*smoothstep(3.8,4.1,time);
    ao+=.5*exp(-edgeBase*378.)+.29*exp(-edgeBase*41.);
   `).replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
    roughnessFactor+=.19*(rough-.9);
   `).replace('#include <opaque_fragment>',`
    float grazing=1.-abs(dot(normal,normalize(vViewPosition)));
    vec3 lacquer=reflectedLight.directSpecular+reflectedLight.indirectSpecular;
    outgoingLight=outgoingLight-lacquer+lacquer*mix(.14,.36,grazing)*vec3(1.,.81,.65);
    outgoingLight*=max(.08,1.-ao);
    outgoingLight+=vec3(.4,1.8,3.2)*exp(-burn*860.)+vec3(.23,.71,1.33)*exp(-abs(burn-.012)*1800.)+vec3(.05,.22,.53)*exp(-burn*81.);
    #include <opaque_fragment>`)
 }
 let body=new T.Mesh(new RoundedBoxGeometry(.56,.034,.86,5,.009),mat)
 body.position.set(-.236,-.017,0);body.receiveShadow=true;scene.add(body)
 return time
}
