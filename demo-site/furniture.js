import {RoundedBoxGeometry} from "./rounded.js";


// Furnish a single island. All dimensions are in metres, with the floor at Y=0.
export function makeHackTable(T, seed=1) {
  const root=new T.Group(), V=(...p)=>new T.Vector3(...p);
  root.name='Hack table '+seed;
  const group=(par,x=0,y=0,z=0,yaw=0,pitch=0,roll=0)=>{
    const g=new T.Group();g.position.set(x,y,z);g.rotation.set(pitch,yaw,roll,'YXZ');par.add(g);return g;
  };
  let state=seed*4253;
  const rnd=()=>((state=Math.imul(state,1664525)+1013904223>>>0)/4294967296);
  const dark=0x202932, chalk=0xf2f0e5, paper=0xfdf9ec, metal=0x889392, ink=0x282738;
  const materials=new Map();
  function obj(g,geo,c,x,y,z) {
    if(!materials.has(c))materials.set(c,new T.MeshStandardMaterial({color:c}));
    const m=new T.Mesh(geo,materials.get(c));m.position.set(x,y,z);g.add(m);return m;
  }
  function box(g,c,w,h,d,x,y,z,r=0){
    return obj(g,r? new RoundedBoxGeometry(w,h,d,1,Math.min(w/2,h/2,d/2,r)):new T.BoxGeometry(w,h,d),c,x,y,z)
  }
  function ball(g,c,x,y,z,w,h=w,d=w) {
    const m=obj(g,new T.SphereGeometry(1,12,8),c,x,y,z);m.scale.set(w,h,d);return m;
  }
  function stem(g,c,a,b,r,r2=r) {
    const av=V(...a),bv=V(...b),delta=bv.clone().sub(av);
    const m=obj(g,new T.CylinderGeometry(r2,r,delta.length(),10),c,...av.lerp(bv,.5).toArray());
    m.quaternion.setFromUnitVectors(V(0,1,0),delta.normalize());return m;
  }
  function wire(g,c,r,...points) {
    return obj(g,new T.TubeGeometry(new T.CatmullRomCurve3(points.map(p=>V(...p))),points.length*4,r,6,false),c,0,0,0);
  }
  const frame=0xb2bdbd;
  box(root,chalk,2.4,.048,1.05,0,.716,0,.012);
  box(root,0x989d94,2.31,.028,.87,0,.678,0,.009);
  for(const s of [-1,1]) {
    box(root,frame,.047,.04,.91,s*1.055,.639,0);
    for(const f of [-1,1]){
      const x=1.055*s,z=f*.425;
      stem(root,frame,[x,.03,z],[x,.646,z],.024);
      stem(root,dark,[x,.0,z],[x,.036,z],.028);
      stem(root,frame,[x,.37,z],[x-.212*s,.655,z],.01);
    }
  }
  // Small extension board and braided charging leads.
  box(root,0xbfc2b8,.312,.022,.086,0,.752,0,.007);
  for(let i=-1;i<=1;i++){
    box(root,i===1?dark:paper,.060,.055,.060,i*.093,.790,0,.006);
    box(root,0xd2cbbf,.034,.01,.014,i*.093,.817,0);
  }
  wire(root,0x7c8075,.005,[-.142,.76,.016],[-.46,.75,.013],[-.74,.746,-.03],[-1.11,.748,.044],[-1.214,.729,.04],[-1.215,.631,.045],[-1.17,.302,.063],[-1.085,.035,.103],[-.945,.020,.123]);
  function chair(g) {
    for (let i of [-1,1]){
      for(let j of [-1,1]){
        stem(g,metal,[.195*i,.015,.19*j],[.173*i,.430,.158*j],.013);
        stem(g,dark,[.196*i,.00148,.191*j],[.194*i,.032,.189*j],.017);
      }
      stem(g,metal,[.173*i,.416,.158],[.173*i,.818,.228],.013)
    }
    box(g,0x303e43,.433,.053,.414,0,.428,.002,.023);
    box(g,0x273134,.429,.213,.049,0,.754,.219,.024).rotation.x=.16;
    for(let j=-2;j<=2;j++)box(g,0x465358,.008,.138,.003,j*.062,.75,.245).rotation.x=.16;
  }
  function laptop(g,id,colour) {
    const deck=group(g,0,.741,.301,(rnd()-.5)*.11);
    box(deck,colour,.354,.016,.236,0,.008,0,.008);
    box(deck,dark,.326,.004,.123,0,.017,-.028,.002);
    for(let row=0;row<5;row++){
      box(deck,0x424950,.312,.002,.014,0,.020,-.073+row*.021);
    }
    box(deck,0x7d888b,.124,.002,.063,0,.017,.075);
    const panel=group(deck,0,.013,-.108,0,-.23-rnd()*.094);
    box(panel,colour,.354,.227,.013,0,.113,0,.006);
    box(panel,0x111c25,.341,.213,.003,0,.114,.007);
    box(panel,0x304155,.33,.013,.002,0,.207,.009);
    box(panel,0x263645,.071,.176,.002,-.125,.107,.009);
    for(let j=0;j<8;j++){
      const len=.042+rnd()*.153;
      box(panel,[0x80c5ce,0xf4a855,0x86a1b5,0x90bf89][(id+j)%4],len,.005,.002,-.084+len/2+rnd()*.018,.183-.018*j,.01);
    }
    box(panel,0x434f59,.042,.028,.003,0,.115,-.008,.001);
    wire(g,id%2?ink:0xcbbfa5,.004,[.17,.749,.224],[.24,.748,.223],[.26,.746,.131],[.18,.746,.06],[-.11,.747,.041]);
    box(g,0x243342,.074,.014,.14,-.311,.748,.33,.006).rotation.y=.16;
    box(g,0x47606b,.064,.003,.115,-.311,.756,.33,.001).rotation.y=.16;
  }
  function coffee(g) {
    const c=group(g,.302,.741,.208);
    stem(c,0x9c4231,[0,0,0],[0,.115,0],.034,.047);
    stem(c,0xe9c18b,[0,.032,0],[0,.074,0],.039,.044);
    stem(c,paper,[0,.112,0],[0,.123,0],.05);
    stem(c,0x512d23,[0,.123,0],[0,.124,0],.043);
  }
  function person(g,id){
    const shirt=[0x184e52,0xe7dbc7,0x2d3948,0xc5603b,0x5a7380,0xece5cf,0x232b33,0x517459][(seed*3+id)%8];
    const skin=[0xb27350,0xe5a675,0xd09168,0xe6b38b,0x935b41][(seed+id*3)%5];
    const hair=[0x28211f,0x171c20,0x312622,0x20212b][id];
    const pants=[0x293340,0x3f4850,0x555350][(id+seed)%3];
    const style=(seed*3+id)%5;
    const shrug=(rnd()-.5)*.061;
    for(const s of [-1,1]){
      stem(g,pants,[s*.089,.543,.03],[s*.125,.514,-.337],.082,.064);
      ball(g,pants,s*.125,.514,-.337,.065);
      stem(g,pants,[s*.125,.514,-.337],[s*.144,.095,-.284],.063,.042);
      box(g,0xe1d9c8,.108,.086,.224,s*.144,.060,-.344,.042).rotation.y=s*-.135;
      box(g,0x908980,.111,.026,.225,s*.144,.013,-.344,.011).rotation.y=s*-.135;
    }
    const body=group(g,0,.535,0,(rnd()-.5)*.155,-.14-rnd()*.1);
    box(body,shirt,.341,.511+shrug,.248,0,.180+shrug/2,0,.115);
    ball(body,shirt,0,.371+shrug,0,.183,.092,.122);
    stem(body,skin,[0,.412+shrug,0],[0,.53+shrug,0],.057);
    stem(body,shirt,[0,.436+shrug,0],[0,.468+shrug,0],.081);
    // Head inclines toward the display. Keep the faces unmarked, like painted timber.
    const head=group(body,0,.60+shrug,-.017,(rnd()-.5)*.55,-.108-rnd()*.19,(rnd()-.5)*.1);
    ball(head,skin,0,0,0,.130,.151,.135);
    ball(head,hair,0,.053,.018,.143,.128,.145);
    ball(head,hair,0,.002,.079,.133,.118,.094);
    ball(head,hair,-.041,.106,-.065,.11,.061,.087).rotation.z=.19;
    for(let s of [-1,1])ball(head,skin,s*.125,-.01,-.009,.023,.032,.022);
    if(style===0){
      ball(head,hair,0,.132,.141,.079,.079,.078);
      ball(head,hair,0,-.04,.104,.117,.105,.081);
    }else if(style===1){
      ball(head,hair,0,-.048,.115,.14,.205,.076);
      for(let s of [-1,1])ball(head,hair,s*.116,-.044,.009,.043,.171,.087);
    }else if(style===2){
      wire(head,0x545e66,.014,[-.145,.015,0],[-.123,.145,0],[0,.192,0],[.123,.145,0],[.145,.015,0]);
      for(let s of [-1,1])ball(head,dark,s*.145,.005,0,.034,.058,.052);
    }else if(style===3){
      for(let i=-2;i<=2;i++)ball(head,hair,i*.047,.14-Math.abs(i)*.012,-.037,.056,.051,.075);
    }
    for(const s of [-1,1]){
      const shoulder=[s*.145,.896+shrug,-.083],elbow=[s*(.197+rnd()*.04),.795,-.268+rnd()*.035],wrist=[s*(.072+rnd()*.043),.78,-.453+rnd()*.033];
      const sleeve=V(...shoulder).lerp(V(...elbow),.69).toArray();
      stem(g,skin,shoulder,elbow,.048,.043);
      ball(g,skin,...elbow,.043);
      stem(g,skin,elbow,wrist,.043,.032);
      ball(g,shirt,...shoulder,.076);
      stem(g,shirt,shoulder,sleeve,.077,.060);
      ball(g,skin,wrist[0]*.82,.780,wrist[2]-.048,.045,.029,.068).rotation.y=s*.28;
      ball(g,skin,wrist[0]*.82-s*.036,.785,wrist[2]-.05,.018,.015,.029);
    }
  }
  for (let id=0;id<4;id++){
    const side=id<2?1:-1, x=(id%2?.582:-.582)+(rnd()-.5)*.09;
    const g=group(root,x,0,0,side===1?0:Math.PI);
    const empty=(seed%2===0 && id===((seed/2)|0));
    chair(group(g,0,0,empty?.951:.805,empty?-.25:0));
    if(!empty){
      person(group(g,0,0,.805),id);
      laptop(g,id,id%2?0x899397:0xb7bdb9);
      if((id+seed)%3!==1)coffee(g);
    }else{
      box(g,0xc7a479,.278,.078,.164,0,.78,.27,.014).rotation.y=.1;
      box(g,0xe8d1ad,.065,.003,.165,0,.82,.27).rotation.y=.1;
    }
  }
  // Scatter coloured wood beside the shared power strip.
  for(let i=0;i<6;i++){
    const v=group(root,(i%2?1:-1)*(.245+Math.floor(i/2)*.079),.749,(i%2?.092:-.084)+(rnd()-.5)*.043,rnd()*2);
    box(v,[0x3297a9,0xeeb025,0xdd612e,0x359f68][(i+seed)%4],.025,.017,.075,0,0,0,.002);
  }
  // Bake all small parts into a single static coloured mesh per table.
  root.updateMatrixWorld(true);
  const geos=[];
  root.traverse(m=>{
    if(!m.isMesh)return;
    const g=m.geometry.index?m.geometry.toNonIndexed():m.geometry;
    g.deleteAttribute('uv');g.applyMatrix4(m.matrixWorld);
    const count=g.attributes.position.count,c=m.material.color,colors=new Float32Array(count*3);
    for(let i=0;i<count;i++)c.toArray(colors,i*3);
    g.setAttribute('color',new T.BufferAttribute(colors,3));
    geos.push(g);
  });
  const combined=new T.BufferGeometry();
  for(const key of ['position','normal','color']){
    const data=new Float32Array(geos.reduce((sum,g)=>sum+g.attributes[key].array.length,0));
    let offset=0;
    for(const g of geos){const a=g.attributes[key].array;data.set(a,offset);offset+=a.length}
    combined.setAttribute(key,new T.BufferAttribute(data,3));
  }
  root.clear();
  const mesh=new T.Mesh(combined,new T.MeshStandardMaterial({vertexColors:true,roughness:.72,metalness:.045}));
  mesh.castShadow=mesh.receiveShadow=true;root.add(mesh);
  return root;
}
