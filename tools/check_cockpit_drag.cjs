// node tools/check_cockpit_drag.cjs <path to Three r128> <check_interior_sightlines.py log>
// Exercise the viewer event handlers with actual indexed meshes and camera rays.
// No browser, storage or live user session is needed.
const assert=require("node:assert/strict"), fs=require("node:fs");
const THREE=require(process.argv[2]||"three");
const script=fs.readFileSync("js/executive.js","utf8");
const src=fs.readFileSync("js/cockpit-drag.js","utf8")+"\n"+fs.readFileSync("js/thrust.js","utf8");
const from=(a,b)=>script.slice(script.indexOf(a),script.indexOf(b,script.indexOf(a)));
const load=file=>JSON.parse(fs.readFileSync(file,"utf8"));
const events={addEventListener(){}};
const flight=Function("matchMedia","document","window",
  fs.readFileSync("js/flight-controls.js","utf8")+"\nreturn FlightControls;")(()=>({}),events,events);
const log=fs.readFileSync(process.argv[3]);
const records=log.toString(log[0]===0xff?"utf16le":"utf8").replace(/^\uFEFF/,"")
  .split(/\r?\n/).filter(l=>l.startsWith("SIGHT ")).map(l=>JSON.parse(l.slice(6)));
assert(records.length,"No sightline records. Run check_interior_sightlines.py first.");

// v504–506 audit. Test the actual exported hinges separately from the UI's
// normalized travel. These are scene limits, not operating data.
for(const [id,degrees,ratio,lowSpeed=false] of [
  ["archerlx",20,1],["archerdx",20,1],["c182t",35,15/35],["m700",30,1],
  ["citationxls",20,1],["praetor500e",62,1,true],["praetor600e",62,1,true],
  ["kingair360",12,1],["kingair360er",12,1],["p2012stol",30,1],
]){
  const model=load("models/"+id+".json");
  const ground=flight.pedalSetup(id,model);
  assert.equal(ground.mode,"pedals",id);
  assert.equal(!!ground.caption,lowSpeed||id==="p2012stol",id);
  if(id==="p2012stol"){
    assert.match(ground.caption.zh,/含煞車/);
    assert.match(ground.caption.en,/brake/);
    assert.match(ground.caption.ja,/制動/);
  }
  assert.equal(!!ground.illustrative,!lowSpeed,id);
  const labels=model.controls.find(c=>c.id==="steer").label;
  for(const lang of ["zh","en","ja"])assert(labels[lang]&&(lowSpeed?labels[lang].includes("±"+degrees+"°"):!labels[lang].includes("°")),id);
  const fork=model.surfaces.find(s=>s.channel==="steer");
  assert(Math.abs(Math.abs(fork.angle)*180/Math.PI-degrees)<.001,id);
  const sign=flight.rightSign(model);
  for(let i=-50;i<=50;i++){
    const x=i/50;
    const link=(axis,t,gear,load)=>flight.linkedInput(ground.ratio,sign,axis,t,gear,load);
    assert.equal(link("rudder",x,{now:.5,target:0}),undefined,id);
    assert.equal(link("rudder",x,{now:0,target:1}),undefined,id);
    assert.equal(link("rudder",x,undefined,{target:0,now:.5}),undefined,id);
    assert.equal(link("rudder",x,undefined,{target:1,now:0}),undefined,id);
    const [,u]=link("rudder",x);
    assert(Math.abs(u-sign*ratio*x)<1e-9,id);
    assert(Math.abs(link("steer",u)[1]-x)<1e-9,id);
    assert(Math.abs(link("steer",x)[1])<=1,id);
  }
}
for(const id of ["citationm2","citationcj3","citationcj4","f6x","f10x","denali","pc12pro"]){
  const model=load("models/"+id+".json");
  const ground=flight.pedalSetup(id,model);
  assert.equal(ground.mode,"separate",id);
  for(const key of ["rudder","steer"])for(const value of [-1,0,1])
    assert.equal(flight.linkedInput(ground.ratio,flight.rightSign(model),key,value),undefined,id);
  assert.equal(!!ground.caption,["f6x","f10x","pc12pro"].includes(id),id);
  for(let step=-100;step<=100;step++){
    const pedal=step/100;
    const response=flight.rollTravel(id,0,pedal);
    assert(Math.abs(response-(id==="pc12pro"?.16*pedal:0))<1e-8,id);
    for(const roll of [-1,-.5,0,.5,1]){
      assert(Math.abs(flight.rollTravel(id,roll,pedal))<=1,id);
      assert.equal(flight.rollTravel(id,roll,0),roll,id);
    }
  }
  // Sample the actual trailing edges, including asymmetric travel.
  for(const side of ["L","R"]){
    const s=model.surfaces.find(s=>s.id==="aileron_"+side);
    const pivot=new THREE.Vector3().fromArray(s.pv);
    const axis=new THREE.Vector3().fromArray(s.ax).normalize();
    let tail;
    for(const e of s.e){
      const q=Buffer.from(e.q,"base64");
      for(let off=0;off<q.length;off+=6){
        const v=j=>q.readUInt16LE(off+2*j)*e.qs[j]+e.qo[j];
        if(!tail||v(0)<tail.x)tail=new THREE.Vector3(v(0),v(1),v(2));
      }
    }
    assert(tail.x<pivot.x,id);
    for(const roll of [-1,-.5,.5,1]){
      const t=flight.surfaceSigns(model).ailerons*roll;
      const gain=s.motion?Math.abs((t>0?s.motion.at(-1):s.motion[0])[1]):1;
      const moved=tail.clone().sub(pivot).applyAxisAngle(axis,t*gain*s.angle).add(pivot);
      assert((moved.y-tail.y)*pivot.z*roll>0,id+" "+side+" roll "+roll);
    }
  }
  if(id==="pc12pro"){
    const fork=model.surfaces.find(s=>s.channel==="steer");
    assert(Math.abs(fork.angle*180/Math.PI-53.82)<.01,id);
    assert.match(ground.caption.zh,/駕駛盤.*獨立/);
    assert.match(model.controls.find(c=>c.id==="steer").label.zh,/煞車/);
  }
  if(ground.caption)for(const lang of ["zh","en","ja"])assert(ground.caption[lang],id);
}
assert.equal(new Set(records.map(r=>r.id)).size,records.length,"Duplicate sightline records");
for(const r of records){
  assert.equal(Object.keys(r.hits).length,r.targets,r.id+" hidden "+r.hidden);
  assert.deepEqual(r.turn,[],r.id+" outside preset views");
  assert.deepEqual(r.camera,{},r.id+" near camera");
}
const keys=new Set();
const tellsNR=Function(from("  function showsRotorSpeed(","  function build(m)")+";return showsRotorSpeed;")();
let hits=0,pairs=0,rotations=0,nr=0,tillers=0;
const run=Function("THREE","m","inputs","camera","pool","assert",src+"\n"+`
  const index=1,pedalViews=new Set([1]),tillerViews=new Set([1]),surface={style:{},addEventListener(k,fn){this[k]=fn},setPointerCapture(){},getBoundingClientRect:()=>({left:21,top:14,width:1120,height:700})};
 const rightSign=inputs.steer?.rightSign??1;
 const trimKey=null,model=m,active=true,deck={},dismissIntro=()=>{},custom=false,mfd={hidden:false},ga=false,flight=inputs,make=()=>({setAttribute(){}}),ray=new THREE.Raycaster();
 let system=false,zoom=1,pitch=0,yaw=0,lit=true,lightOn=false,tableTarget=0,engine=0,taps=0;
 const doors=new Map(),equipment=new Set(),cabinParts={},sliders={},cyclic={},fold={},lamp={},avionics={};
 for(const k of ["table","blind","bin","station"])cabinParts[k]={to:0,button:{setAttribute(){}}};
 const power=()=>engine,lights=()=>{},toggleTable=()=>{},toggleLight=()=>{},toggleAvionics=()=>{lit=!lit},toggleSystem=()=>{system=!system};
 if(m.thrust&&m.thrust.reverse!=="none")inputs.reverse={now:0,target:0};
 const write=(k,u)=>{if(k==="power")engine=u;else inputs[k].target=u;};
 const quadrant=m.thrust?ThrustQuadrant.create(m.thrust,inputs,power,write):null;
 const send=(k,u)=>{
   if(quadrant&&["power","reverse","toga"].includes(k))quadrant.command(k,u);
   else write(k,k==="steer"?u*rightSign:u);
 };
 const command=(k,u)=>{taps++;send(k,u)};
 ${from("  const cabinAxis=","  const channels=ga")}
 ${from("  let drag=null;","  function draw(")}
 return {surface,getStroke,grab,setStroke,quadrant,held:()=>drag?.stroke,
         camera:()=>[yaw,pitch,zoom],taps:()=>taps,system:()=>system};
`);
// A horizontal gesture changes one page; a vertical swipe can still pan the view.
{
  const camera=new THREE.PerspectiveCamera(60,1.6,.007,440);
  const face=new THREE.Mesh(new THREE.PlaneGeometry(1,1),new THREE.MeshBasicMaterial());
  face.position.z=-1;face.updateMatrixWorld();face.userData.action="screen";
  const t=run(THREE,{}, {},camera,[face],assert),s=t.surface;
  const e={pointerId:9,pointerType:"touch",button:0,clientX:581,clientY:364};
  s.onpointerdown(e);s.onpointermove({...e,clientX:605});assert(!t.system());
  s.onpointermove({...e,clientX:656});s.onpointermove({...e,clientX:670});
  s.onpointerup({...e,type:"pointerup"});assert(t.system());assert.equal(t.camera()[0],0);
  s.onpointerdown(e);s.onpointermove({...e,clientY:410});s.onpointercancel(e);
  assert(t.camera()[1]>0);assert(t.system());
  s.onpointerdown(e);s.onpointerup({...e,type:"pointerup"});assert(!t.system());
}

// The separate A359 exhibit uses glTF animation clips instead of the cabin JSON.
// Check ownership against the file on disk, including its instanced grips.
{
  const glb=fs.readFileSync("models/glb/a359-cockpit.glb");
  const gltf=JSON.parse(glb.subarray(20,20+glb.readUInt32LE(12)).toString());
  const html=fs.readFileSync("cockpit-a359.html","utf8");
  const body=html.slice(html.indexOf("const handles="),html.indexOf("function moveAxis("));
  const listeners={},sink={addEventListener:(k,fn)=>{listeners[k]=fn;}};
  const values=new Map(gltf.animations.map(a=>[a.name,{slider:{valueAsNumber:0}}]));
  let mesh,side;
  const deck={...sink,originalGltfJson:gltf,clientWidth:390,clientHeight:570,
    surfaceFromPoint:()=>mesh+" 0 0 1 2 0 0 1",positionAndNormalFromPoint:()=>({position:{x:side*1.4+.07,y:.95,z:0}}),
    getCameraOrbit:()=>({theta:0,phi:Math.PI/4,radius:3}),
    getCameraTarget:()=>({x:side*1.4+.07,y:.95,z:0}),
    setPointerCapture(){}};
  values.set("yaw_trim",{slider:{valueAsNumber:0}});
  values.set("reverse",{slider:{valueAsNumber:0}});
  const handles=Function("deck","window","controls","moveAxis","refreshReadings","exteriorPose",
    src+"\nlet resetTimer;const setPose=()=>{};let demand=0;const push=moveAxis,liftCommand=v=>moveAxis('reverse',Math.max(0,Math.min(100,v)));\n"+body+"\nindexHandles();return handles;")(deck,sink,values,
    (id,v)=>{values.get(id).slider.valueAsNumber=Math.max(-100,Math.min(100,v))},()=>{},new Map());
  const e={pointerId:3,pointerType:"touch",button:0,clientX:180,clientY:220,stopImmediatePropagation(){}};
  const observed=new Set();
  for(const [index,ids] of handles){
    for(const name of ids){
      for(const c of values.values())c.slider.valueAsNumber=0;
      if(name==="yaw-reset"){
        mesh=index;
        values.get("yaw_trim").slider.valueAsNumber=73;
        listeners.pointerdown(e);
        assert.equal(values.get("yaw_trim").slider.valueAsNumber,0);
        observed.add(name);
        listeners.pointercancel(e);
        continue;
      }
      mesh=index;side=name==="captain"||name==="thrust-left"?-1:1;
      listeners.pointerdown(e);
      listeners.pointermove({...e,clientX:285,clientY:name==="reverse"||name==="steer"?330:110});
      const stick=name!=="yaw_trim"&&name!=="steer"&&name!=="reverse"&&!name.startsWith("thrust");
      for(const [id,v] of values){
        const expected=stick?(id===name+"-roll"?100:id===name+"-pitch"?-100:0):(id===name?100:0);
        assert.equal(v.slider.valueAsNumber,expected,"A359 "+mesh+" "+id);
      }
      observed.add(name);listeners.pointercancel(e);
      listeners.pointermove(e);
      assert.equal(values.get(stick?name+"-roll":name).slider.valueAsNumber,100);
      if(name==="steer"){
        const slider=values.get("steer").slider;
        slider.valueAsNumber=0;
        listeners.wheel({...e,deltaMode:0,deltaY:-100,timeStamp:100,preventDefault(){}});
        assert.equal(slider.valueAsNumber,-10);
        listeners.pointerdown(e);listeners.pointermove({...e,clientY:110});
        assert.equal(slider.valueAsNumber,-100);
        listeners.pointercancel(e);
      }
    }
  }
  assert(observed.has("steer"));
  assert(observed.has("yaw_trim")&&observed.has("yaw-reset"));
  assert.equal(observed.size,8);
  console.log("A359 GLB",handles.size,"animated meshes, both sticks, forward levers and reverse grips OK");
}
for(const {id,hits:points} of records){
  const m=load("models/interiors/"+id+".json");
  const exterior=load("models/"+id+".json");
  const ground=flight.pedalSetup(id,exterior);
  flight.cockpitAxes(m);
  flight.pedalSides(m);
  for(const joint of m.rig.filter(j=>j.channel==="ailerons"&&!/needle|tape bugs/i.test(j.id))){
    assert(joint.angle*joint.ax[2]<0,id+" right roll "+joint.id);
    assert((joint.pitch||joint.slide?.[2])>0,id+" pull back "+joint.id);
  }
  const inputs=Object.fromEntries(exterior.controls.map(c=>[c.id,{...c,target:0}]));
  if(m.ga&&m.rig.some(j=>j.channel==="mixture"))inputs.mixture={min:0,max:1,target:0};
  if(m.rotor)for(const k of ["ailerons","elevators"])inputs[k]={min:-1,max:1,target:0};
  if(id==="concorde")inputs.elevators=inputs.elevons;
  if(inputs.steer){
    const pivot=exterior.surfaces.find(s=>s.channel==="steer"&&!/body|rear/i.test(s.id));
    const sign=inputs.steer.rightSign=flight.rightSign(exterior);
    if(ground){
      const pedals=m.rig.filter(j=>j.channel==="rudder");
      assert.equal(pedals.length,id==='an14'?2:4,id);
      const link=(key,u,gear)=>flight.linkedInput(ground.ratio,sign,key,u,gear);
      for(const side of [-1,1]){
        assert.equal(link("rudder",side,{target:1,now:0}),undefined);
        assert.equal(link("rudder",side,{target:0,now:.2}),undefined);
        if(ground.mode==="pedals"){
          const [key,u]=link("rudder",side);
          assert.equal(key,"steer");
          assert(-side*u*pivot.angle*pivot.ax[1]>0,id+" wrong fork direction");
          assert.equal(link("steer",u)[1],side);
          assert.equal(link("steer",side*sign)[1],side);
          // Sling TSi cables and XCub pedal springs translate on this channel too.
          const fins=exterior.surfaces.filter(s=>s.channel==="rudder"&&!s.id.startsWith("yaw_link_"));
          assert(fins.length,id+" missing rudder surface");
          for(const fin of fins){
            assert(fin.angle*fin.ax[1]>0,id+" fin sign");
          }
          const angle=({citationxls:20,praetor500e:62,praetor600e:62,tbm910:20,tbm960:20,kodiak100:17.5,citation:20,c182:11,c208:15,an14:10})[id];
          if(angle)assert(Math.abs(Math.abs(u*pivot.angle)*180/Math.PI-angle)<.001,id);
        }else{
          assert.equal(link("rudder",side),undefined);
          assert.equal(link("steer",side),undefined);
        }
      }
    }
    const spec=exterior.meta.noseSteering;
    if(id==="citationlat"){
      assert.deepEqual(spec,{tiller:81,pedals:7,limit:85});
      assert.deepEqual(m.rig.filter(j=>j.channel==="steer").map(j=>j.id),["Captain tiller"]);
      const degrees=(grip,pedal,gear=0)=>
        -flight.axleTravel(spec,grip*sign,pedal,gear)*pivot.angle*180/Math.PI;
      for(const side of [-1,1]){
        for(const [grip,pedal,angle] of [[1,0,81],[0,1,7],[1,1,85],[1,-1,74],[.5,.5,44]]){
          assert(Math.abs(degrees(grip*side,pedal*side)-side*angle)<1e-6);
        }
        assert(Math.abs(degrees(side,side,.075)-side*42.5)<1e-6);
        assert(degrees(side,side,.15)===0);
      }
    }else if(!spec){
      assert.equal(flight.axleTravel(spec,sign,1,0),sign);
      assert(flight.axleTravel(spec,sign,1,.15)===0);
    }
    let existing=m.labels?.some(words=>/tiller|轉向手輪/i.test(words.join(" ")));
    for(const j of m.rig.filter(j=>j.channel==="steer"&&j.view)){
      if(existing){existing=false;continue;}
      m.views.push(flight.taxiView(j));
    }
  }
  const wanted=new Set(m.rig.filter(j=>!/needle|tape bugs/i.test(j.id)).map(j=>j.channel));
  if(!m.gallery&&(m.archive||m.ga))for(const k of ["gear","mast"])if(inputs[k])assert(wanted.has(k),id+"/"+k);
  if(m.rotor)wanted.add("power");
  const material=new THREE.MeshBasicMaterial(),pool=[];
  const uint=s=>{const b=Buffer.from(s,"base64");return new Uint16Array(b.buffer,b.byteOffset,b.length/2)};
  for(const part of m.meshes){
    const g=new THREE.BufferGeometry();
    g.setAttribute("position",new THREE.BufferAttribute(Float32Array.from(uint(part.q),(x,i)=>x*part.qs[i%3]+part.qo[i%3]),3));
    g.setIndex(new THREE.BufferAttribute(uint(part.i),1));
    const joint=m.rig.find(j=>j.id===part.joint);
    const shifts=part.repeatZ;
    const mesh=shifts?new THREE.InstancedMesh(g,material,shifts.length):new THREE.Mesh(g,material);
    shifts?.forEach((z,i)=>mesh.setMatrixAt(i,new THREE.Matrix4().makeTranslation(0,0,z)));
    if(joint&&!/needle|tape bugs/i.test(joint.id))mesh.userData={action:joint.channel,joint};
    if(part.name.startsWith("Tint glass "))mesh.userData.action="blind";
    pool.push(mesh);
  }
  for(const d of m.displays){
    const disc=/^(dial|attitude|hsi|engine[1-6])$/.test(d.kind);
    const face=new THREE.Mesh(disc?new THREE.CircleGeometry(d.w/2,64).scale(1,d.h/d.w,1):new THREE.PlaneGeometry(d.w,d.h),material);
    face.userData.action="screen";face.userData.nr=m.rotor&&tellsNR(d.kind);face.position.fromArray(d.centre);face.updateMatrixWorld();pool.push(face);
  }
  const cam=new THREE.PerspectiveCamera(60,1.6,.007,440);
  const t=run(THREE,m,inputs,cam,pool,assert),s=t.surface;
  for(const [name,[vi,...pt]] of Object.entries(points)){
    if(t.quadrant){inputs.reverse&&(inputs.reverse.target=0);t.quadrant.sync();}
    const j=m.rig.find(j=>j.id===name);
    if(/needle|tape bugs/i.test(name))continue;
    const speed=name==="Rotor speed display";
    const key=speed?"power":name==="Tint rocker"?"blind":j.channel;
    const v=m.views[vi-1];
    cam.fov=v.fov;cam.updateProjectionMatrix();
    cam.position.fromArray(v.eye);cam.lookAt(...v.target);cam.updateMatrixWorld();
    const pos=new THREE.Vector3(...pt).project(cam);
    assert(Math.abs(pos.x)<1 && Math.abs(pos.y)<1,id+" outside viewport "+name);
    const down={pointerId:1,button:0,clientX:581+pos.x*560,clientY:364-pos.y*350};
    s.onpointerdown(down);
    const h=t.held();
    assert.equal(h?.action,speed?"screen":key,id+" hit "+name);
    if(speed){nr++;assert(h.nr);}
    wanted.delete(key);hits++;keys.add(key);
    const move=(x,y)=>s.onpointermove({...down,clientX:down.clientX+x,clientY:down.clientY+y});
    const [start,min,max]=t.getStroke(key);
    const state=t.camera();
    move(1,1);assert.equal(t.getStroke(key)[0],start);
    if(speed){
      move(0,-200);assert.equal(t.getStroke(key)[0],1);
      move(0,200);assert.equal(t.getStroke(key)[0],0);
      assert(!t.system());
    }else if(h.dual){
      pairs++;move(300,-300);assert.equal(t.getStroke(key)[0],1);
      assert.equal(t.getStroke("elevators")[0],-1);
      move(-300,300);assert.equal(t.getStroke(key)[0],-1);
      assert.equal(t.getStroke("elevators")[0],1);
    }else if(key==="toga"){
      move(0,-32);assert(t.quadrant.status().toga>0,id+" "+name);
      t.quadrant.sync();
    }else{
      move(400*h.x,400*h.y);assert.equal(t.getStroke(key)[0],max,id+" "+name);
      move(-400*h.x,-400*h.y);assert.equal(t.getStroke(key)[0],min,id+" "+name);
    }
    assert.deepEqual(t.camera(),state);
    move(0,0);s.onpointerup({...down,type:"pointerup"});
    assert.equal(t.taps(),0);assert.equal(t.getStroke(key)[0],start);
    s.onpointerdown(down);
    const second={...down,pointerId:2,clientX:down.clientX+70};
    s.onpointerdown(second);assert(!t.held());
    s.onpointermove({...second,clientX:down.clientX+109});s.onpointercancel(second);
    move(46,0);s.onlostpointercapture(down);
    assert.equal(t.getStroke(key)[0],start);
    if(key==="rudder"||key==="yaw"){
      const foot=down;
      const wheel={...foot,timeStamp:hits*500,deltaMode:0,deltaY:-100,preventDefault(){}};
      const direction=j.foot;
      assert.equal(h.y,-direction,id+" pedal drag "+name);
      // The plate, including overhead pivots and the sliding An-14,
      // must move away from the seat when pressed.
      let travel=0;
      for(const m of pool.filter(mesh=>mesh.userData.joint===j)){
        const position=m.geometry.getAttribute("position");
        for(let i=0;i<position.count;i++){
          const v=new THREE.Vector3().fromBufferAttribute(position,i);
          const z=v.z;
          v.sub(new THREE.Vector3(...j.pv)).applyAxisAngle(new THREE.Vector3(...j.ax),j.angle*direction);
          const displacement=v.z+j.pv[2]-z+(j.slide?.[2]||0)*direction;
          if(Math.abs(displacement)>Math.abs(travel))travel=displacement;
        }
      }
      assert(travel<-.01,id+" pedal geometry "+name);
      const before=t.camera();
      s.wheel(wheel);
      assert.equal(t.getStroke(key)[0],direction*.1,id+" wheel up "+name);
      s.wheel({...wheel,deltaY:100,timeStamp:wheel.timeStamp+50});
      assert.equal(t.getStroke(key)[0],0,id+" wheel down "+name);
      assert.deepEqual(t.camera(),before);
    }
    if(key==="steer"){
      const camera=t.camera();
      const wheel={...down,timeStamp:10,deltaMode:0,deltaY:-100,preventDefault(){}};
      const sign=Math.sign(h.y)||1;
      s.wheel(wheel);
      assert.equal(t.getStroke("steer")[0],-.1*sign,id+" wheel up "+name);
      s.wheel({...wheel,deltaY:100,timeStamp:50});
      assert.equal(t.getStroke("steer")[0],0,id+" wheel down "+name);
      s.onpointerdown(down);move(0,-90);
      assert(t.getStroke("steer")[0]*sign<0,id+" drag up "+name);
      move(0,90);assert(t.getStroke("steer")[0]*sign>0,id+" drag down "+name);
      move(0,0);s.onpointercancel(down);
      assert.deepEqual(t.camera(),camera);
      s.wheel({...wheel,deltaY:100,ctrlKey:true});
      assert(t.camera()[2]<camera[2]);
      assert.equal(t.getStroke("steer")[0],0);
      tillers++;
    }
    rotations++;
  }
  if(id==="a380"){
    // Aim at the outboard end of each real grip, not the hinge. Their
    // mirrored handles must move up on screen under opposite commands.
    for(const side of [-1,1]){
      const view=m.views.at(side<0?-2:-1);
      cam.fov=view.fov;cam.updateProjectionMatrix();
      cam.position.fromArray(view.eye);cam.lookAt(...view.target);cam.updateMatrixWorld();
      const tip=new THREE.Vector3(.989*side,.766,-.344);
      const pos=tip.clone().project(cam);
      const down={button:0,pointerId:1,clientX:581+pos.x*560,clientY:364-pos.y*350};
      const w={...down,timeStamp:4000,deltaY:-100,deltaMode:0,preventDefault(){}};
      const old=t.camera();
      s.wheel(w);
      assert.equal(t.getStroke("steer")[0],side*.1,"A380 up "+side);
      const j=m.rig.find(j=>j.channel==="steer"&&Math.sign(j.pv[0])===side);
      const p=new THREE.Vector3(...j.pv);
      const after=tip.clone().sub(p).applyAxisAngle(new THREE.Vector3(...j.ax),inputs.steer.target*j.angle).add(p).project(cam);
      assert(after.y>pos.y,"A380 grip should rise");
      s.wheel({...w,timeStamp:4090,deltaY:100});
      assert.equal(t.getStroke("steer")[0],0);
      assert.deepEqual(t.camera(),old);
      s.onpointerdown(down);s.onpointermove({...down,clientY:down.clientY-60});
      assert.equal(Math.sign(t.getStroke("steer")[0]),side);
      s.onpointermove(down);s.onpointercancel(down);
      s.wheel({...w,clientX:22,clientY:15,deltaY:100});
      assert(t.camera()[2]<old[2]);
    }
  }
  assert.equal(wanted.size,0,id+" missing visible control "+[...wanted]);
}
console.log({aircraft:records.length,hits,pairs,nr,rotations,tillers,channels:keys.size});
