// node tools/check_takeoff.cjs <path to Three.js r128 CommonJS bundle> [model IDs...]
// Run the real viewer geometry decoder, hinge and takeoff code without WebGL.
const fs = require("node:fs");
const assert = require("node:assert/strict");
const THREE = require(process.argv[2] || 'three');
const source = fs.readFileSync("js/viewer.js","utf8");
function section(source,from,to){
  const a=source.indexOf(from), b=source.indexOf(to,a);
  assert(a>=0 && b>a, from);
  return source.slice(a,b);
}
const {flight}=require("./check_flight_motion.cjs");
function viewerBuilder(text){
const block = section.bind(null,text);
return new Function("THREE","FlightControls","MODEL_ID","MODEL","PARTS",[
  block("function takeoffSupport","function fail("),
  block("function b64ToArray","let liveryTex"),
  "const scene=new THREE.Scene(),liveryTex=null; let takeoff=null;",
  block("const has3D =", "const PARTS = DATA.parts"),
  block("const airplane = new THREE.Group();","/* ── 時段場景"),
  // Stub the interface only. Exercise the viewer's actual button, timeline,
  // rotor animation, control interlocks, ground contact and restore logic.
  `const stub=()=>({dataset:{},style:{},hidden:true,setAttribute(){},addEventListener(k,f){this[k]=f}});
   const document={getElementById:stub,querySelector:stub,addEventListener(){}}, I18N={t:k=>k},closeViewPanels=()=>{};
   const grid={},hotspotLayer={},shadow=new THREE.Mesh(),target=new THREE.Vector3(),panOffset=new THREE.Vector3();
   const camera={aspect:1.6}, FRAMING_ASPECT=.88, RAD_MAX=68, reducedMotion=false, channelInputs=new Map();
   const btnRotate=stub(),btnEngines=stub(),takeoffEngineValue=stub(),takeoffEngineMeter=stub(),takeoffEngineFill=stub();
   const engineSpeedInput=null,selectedPartId=null,stopTour=()=>{},deselect=()=>{},syncDeploy=()=>{},applyGroundShadow=()=>{},showReverseTravel=()=>{};
   let engineSpeed=0,shownEngineSpeed=0,splitThrust=null,autoRotate=false,theta=0,phi=1,radius=18,radiusMax,stopTakeoff,probe;`,
  block("function setEngineSpeed(value)", "btnEngines.hidden = engineRotors.length"),
  block("function setChannel(id,", "function showReverseTravel"),
  block("const btnTakeoff = ", "/* ── 深連結").replace("function syncTakeoffText", "probe={support,smooth,towLine,duration,preflight}; function syncTakeoffText"),
  "function frame(t){const seconds=1/30,elapsed=seconds,now=takeoff.started+t*1000+.0001;",
  block("airplane.userData.updateTakeoff?.(now);","if (walk) stepWalk(now);"),
  "return {stage:takeoff.stage,engineSpeed,theta,phi,radius};}",
  "function manualFrame(){const seconds=1/60,elapsed=seconds;",
  block("const {reverse,gear} = articulation;", "if (walk) stepWalk(now);"),
  "}",
  "return {airplane, ...probe, manualFrame, setEngineSpeed, setChannel, articulation, applyDeploy, pivotById,engineRotors,btnTakeoff,frame,stopTakeoff,animateRotor,cyclicFeather};"
].join("\n"));
}
module.exports={viewerBuilder};
if(require.main!==module)return;
const block=section.bind(null,source);
const build=viewerBuilder(source);
let count=0, wheels=0, reversers=0, helicopters=0, towed=0, powered=0, noModel=0;
const {reverseLimit,reverseSequence}=new Function(block("function reverseLimit","function fail(")+
  "return {reverseLimit,reverseSequence};")();
function checkReverse(id,state,pivots,apply,rotors){
  const moved=Object.values(pivots).filter(p=>p.userData.channel==="reverse");
  if (["a342","a343","a320p2f"].includes(id)) {
    const n=id==="a320p2f"?8:16;
    const reverseIds=Object.keys(pivots).filter(k=>pivots[k].userData.channel==="reverse");
    const doors=reverseIds.filter(k=>/^(reverse|pivot)_/.test(k));
    assert.equal(doors.length,n,id+" four pivoting doors per CFM56");
    assert.equal(moved.length,2*n,id+" one actuator per door");
    for(const door of doors)assert(reverseIds.includes("jack_"+door),id+" missing actuator "+door);
  }
  if (["a380","f900lx","f8x"].includes(id)) {
    const fans=rotors.filter(r=>r.reversible).map(r=>r.id).sort();
    assert.deepEqual(fans,id==="a380" ? ["fan_L1","fan_R1"] : ["fan_C"],id+" equipped fans");
  }
  assert(moved.length && rotors.length && rotors.every(r=>Number.isFinite(r.rate) && r.rate!==0),id+" reverse system");
  const pose=()=>moved.map(p=>[p,...p.children].flatMap(o=>[...o.position.toArray(),...o.quaternion.toArray()]));
  apply();
  const rest=pose();
  for(const fps of [30,60,120]){
    let speed=100;
    const tick=(blocked=false)=>{
      const next=reverseSequence(state,speed,1/fps,blocked);
      if (state.now!==next.position) assert(speed<=18,id+" moved under power");
      state.now=next.position;
      speed=next.speed;
    };
    state.target=1;
    for(let n=0;n<2*fps;n++) tick(true);
    assert.equal(state.now,0);
    assert.equal(speed,18);
    for(let n=0;n<fps/3;n++)tick();
    assert(state.now>0 && state.now<1);
    state.target=0;
    for(let n=0;n<fps;n++)tick();
    assert.equal(state.now,0);
    speed=100;
    for(const target of [.51,1,0]){
      state.target=target;
      for(let n=0;n<fps*2;n++)tick();
      assert.equal(state.now,target);
      assert.equal(speed,18);
      apply();
      if(target===1){
        pose().forEach((mat,i)=>assert.notDeepEqual(mat,rest[i],id+" locked sleeve "+i));
        speed=reverseLimit(state);
        assert.equal(speed,70);
      }else if(target===0){
        assert.deepEqual(pose(),rest);
        assert.equal(reverseLimit(state),100);
      }else assert.equal(reverseLimit(state),18);
    }
  }
  reversers++;
}
const {coupledControl}=new Function(block('function coupledControl','function fail(')+'return {coupledControl}')();
let fixed=0, trailCount=0;
const expectations={b752:9.6,b741:45,b742:45,b743:45,b74s:45,b744:45,a342:14,a343:14,a345:14,a346:14,a380:11,b762:-17,b763:-17,b764:-17,b772:13,b773:13,b772er:13,b77l:13,b77w:13,b788:11,b789:11,b701:9,b701b:9,b702:9,b703:9,b707:9,b703c:9,b704:9,dc1010:6.4,dc1040:6.4,dc10:6.4,md11:6.4,a332:14,a333:14,b753:9.6,beluga:10,b748:45,b779:13,b77f:13,b78x:11,b763f:-17,a338:14,a339:14,a359:-9,a35k:4,concorde:-8,dreamlifter:45};
const kit=JSON.parse(fs.readFileSync("models/yaw-kit.json"));
const fleet=JSON.parse(fs.readFileSync("data/fleet.json")).aircraft;
const selected=new Set(process.argv.slice(3));
for (const id of selected) assert(fleet.some(m=>m.id===id),"unknown type "+id);
for (const {id} of fleet){
  if (selected.size&&!selected.has(id)) continue;
  const path="models/"+id+".json";
  if (!fs.existsSync(path)){
    const empty = build(THREE,flight,id,{parts:{},anchors:{}},{});
    assert(empty.btnTakeoff.hidden && !empty.btnTakeoff.click,id+" no geometry");
    noModel++;
    continue;
  }
  const model=JSON.parse(fs.readFileSync(path));
  flight.installYaw(model,kit[id]);
  const {airplane,support,smooth,manualFrame,setEngineSpeed,setChannel,articulation,applyDeploy,pivotById,engineRotors,btnTakeoff,frame,stopTakeoff,animateRotor,cyclicFeather,towLine,duration,preflight}=build(THREE,flight,id,model,JSON.parse(fs.readFileSync("data/"+id+".json")).parts);
  if (model.meta.flightFlapLimit) {
    const max=model.meta.flapDegrees, limit=model.meta.flightFlapLimit;
    setChannel("flaps",1);
    assert.equal(articulation.flaps.target,1);
    if(articulation.attenuator){
      setChannel("attenuator",1);
      setEngineSpeed(80);
      assert.equal(articulation.attenuator.target,0);
      setEngineSpeed(0);
      setChannel("attenuator",1);
    }
    if(articulation.lift_dump)setChannel("lift_dump",1);
    setChannel("gear",1);
    for(const id of ["attenuator","lift_dump"])if(articulation[id])assert.equal(articulation[id].target,0);
    assert.equal(articulation.flaps.target*max,limit);
    setChannel("flaps",1);
    assert.equal(articulation.flaps.target*max,limit);
    setChannel("gear",0);
    setChannel("flaps",0);
  }
  if (model.meta.cabinSection){
    const config=model.meta.cabinSection;
    const views=model.meta.equipmentViews.filter(v=>!v.control).map(v=>v.label.en);
    const hatRack=["dc91","dc92","dc9","dc94","b701","b701b","b702","b703","b707","b703c","b704"].includes(id);
    assert.equal(views.includes("Hat rack"),hatRack,id);
    assert.equal(views.length,4+(config.bin||hatRack?1:0)+(config.upper?2:0),id);
    assert.equal(views.includes("Overhead bin"),!!config.bin,id);
    assert.equal(views.includes("Upper aisle"),!!config.upper,id);
    const mechanisms=[["tray","lift_tray",Math.PI/2]];
    if(config.bin) mechanisms.push(["overhead_bin","lift_bin",1.51]);
    for (const [channel,hinge,angle] of mechanisms){
      const pivot=pivotById[hinge], rest=pivot.quaternion.clone();
      if (channel==="overhead_bin"){
        // Trace the centre of the preset through the real viewer hierarchy.
        // Opening the top-hinged panel must uncover the bag behind it.
        const view=model.meta.equipmentViews[views.indexOf("Overhead bin")];
        const [a,b,r]=view.camera;
        const target=new THREE.Vector3().fromArray(view.point);
        const eye=target.clone().add(new THREE.Vector3(r*Math.cos(a)*Math.sin(b),r*Math.cos(b),r*Math.sin(a)*Math.sin(b)));
        function hitsLid(){
          pivot.updateWorldMatrix(true,true);
          const start=pivot.parent.localToWorld(eye.clone());
          const dir=pivot.parent.localToWorld(target.clone()).sub(start).normalize();
          return new THREE.Raycaster(start,dir).intersectObject(pivot,true).length>0;
        }
        assert(hitsLid(),id+" bin not reachable");
        setChannel(channel,1);
        for(let j=0;j<260;j++) manualFrame();
        assert(!hitsLid(),id+" bin still obstructed");
      }
      for (const value of [.5,1,0]){
        setChannel(channel,value);
        for(let j=0;j<260;j++) manualFrame();
        assert(Math.abs(pivot.quaternion.angleTo(rest)-value*angle)<1e-4,id+" "+channel+" angle");
      }
    }
  }
  const convertible=["b703c","b721c","b721qc"].includes(id);
  if (model.meta.freightChannel || convertible){
    const door=convertible ? "cargo_main" : model.meta.freightChannel;
    assert(articulation[door] && model.meta.equipmentViews.length>=2,id);
    const poses=model.surfaces.filter(s=>s.channel===door).map(s=>pivotById[s.id]);
    assert(poses.length,id);
    const before=poses.map(p=>p.quaternion.clone());
    setChannel(door,1);
    for(let j=0;j<320;j++) manualFrame();
    assert(poses.some((p,j)=>p.quaternion.angleTo(before[j])>.3),id+" closed cargo door");
    setChannel(door,0);
    for(let j=0;j<320;j++) manualFrame();
    assert(poses.every((p,j)=>p.quaternion.angleTo(before[j])<1e-4),id+" did not reclose");
    console.log(id,articulation.gear ? "main cargo cycle" : "fixed-gear cargo cycle");
  }
  if (kit[id]){
    const trim=kit[id].key;
    const view=model.meta.equipmentViews.find(v=>v.control===trim);
    const pivot=pivotById[view.hinge];
    assert(pivot && view.reference.length>=2 && articulation[trim],id+" trim inspection");
    const point=new THREE.Vector3(...view.reference[view.reference.length>>1]).sub(pivot.userData.base);
    const initial=point.z;
    for(const target of [-1,-.5,0,.5,1,0]){
      setChannel(trim,target);
      for(let i=0;i<160;i++)manualFrame();
      const dz=point.clone().applyQuaternion(pivot.quaternion).z-initial;
      assert(Math.abs(articulation[trim].now-target)<.001,id+" trim slider");
      assert(target ? dz*target*(model.meta.yawBias?1:-1)>0 : Math.abs(dz)<1e-5,id+" trim direction");
    }
  }
  if (!convertible && !model.meta.freightChannel && !model.meta.cabinSection && model.meta.equipmentViews?.some(v=>!v.control)){
    if (model.meta.loadPanel){
      require('./check_load_panel.cjs')(THREE,model,pivotById,articulation,setChannel,manualFrame);
    }
    const equipment = model.controls.filter(c=>["crane","hoist","load_panel"].includes(c.id));
    const lines = model.surfaces.filter(s=>s.payout && s.channel==='hoist');
    assert.equal(lines.length>0, !!articulation.hoist, id);
    const settle = () => {for(let i=0;i<250;i++) manualFrame();};
    for (const c of equipment) setChannel(c.id,1);
    settle();
    airplane.updateMatrixWorld(true);
    for (const s of lines){
      const cable = pivotById[s.id], hook = pivotById[s.id.replace(/line$/, "hook")];
      assert(Math.abs(cable.scale.y-1-s.payout)<1e-6,id+" payout");
      const h = hook.userData.base.clone().sub(cable.userData.base);
      assert(cable.localToWorld(h).distanceTo(hook.getWorldPosition(new THREE.Vector3()))<1e-5, id+" cable detached");
    }
    if (articulation.load_panel) assert(Math.abs(pivotById.lift_selector.quaternion.angleTo(new THREE.Quaternion())-Math.PI/2)<.0001,id);
    setChannel("gear",1);
    for (let j=0;j<440;j++){
      manualFrame();
      if (articulation.gear.now) for (const c of equipment) assert.equal(articulation[c.id].now,0,id+" gear and handling");
    }
    assert.equal(articulation.gear.now,1,id);
    setChannel("gear",0);
    settle();
    console.log(id,"equipment and landing gear interlocks checked");
  }
  if(model.meta.pitchTrim){
    const signs=flight.surfaceSigns(model);
    const driven=model.surfaces.filter(s=>s.channel==="trim" || s.pitchBias);
    assert(driven.length && articulation.trim,id);
    for(const e of [-1,-.5,0,.5,1,0]){
      articulation.elevators.now=e;
      for(const t of [-1,-.5,0,.5,1,0]){
        articulation.trim.now=t;
        applyDeploy();
        for (const s of driven){
          const direction=signs[s.channel]||1;
          let input=s.pitchBias ? direction*e+s.pitchBias*t*(1-Math.abs(e)) : direction*t;
          if (s.motion) {
            const [end, fraction]=input<0?s.motion[0]:s.motion.at(-1);
            input*=fraction/end;
          }
          const expected=new THREE.Quaternion().setFromAxisAngle(
            new THREE.Vector3(...s.ax).normalize(),input*s.angle);
          assert(expected.angleTo(pivotById[s.id].quaternion)<.001,id+" "+s.id+" trim="+t+" elevator="+e);
        }
      }
    }
  }
  if(model.meta.nestedAirstair){
    assert(articulation.cabin_doors && articulation.main_cargo,id);
    assert.equal(coupledControl(model.meta,'main_cargo'),'cabin_doors');
    assert.equal(coupledControl(model.meta,'cabin_doors'),'main_cargo');
  }
  if(model.meta.betaProp){
    assert.equal(coupledControl(model.meta,'pitch'),'reverse');
    assert.equal(coupledControl(model.meta,'reverse'),'pitch');
  }
  if(["h125","h130","h135","h140","h145"].includes(id)){
    assert(model.meta.baggageSliderLock);
    const tail=engineRotors.find(r=>r.tail);
    assert.equal(Math.abs(tail.disc.material.uniforms.blades.value),id==="h125"?2:10);
    assert.equal(tail.disc.material.uniforms.paint.value.b>.9,id==="h125");
    assert.equal(coupledControl(model.meta,"cabin_doors"),"cargo_aft");
    assert.equal(coupledControl(model.meta,"cargo_aft"),"cabin_doors");
    const tick=n=>{for(let i=0;i<n;i++){
      manualFrame();
      assert(!(articulation.cabin_doors.now && articulation.cargo_aft.now), id+" door overlap");
      if(articulation.cargo_aft.now || articulation.engine_access.now)
        assert(engineRotors.every(rotor=>!rotor.disc.visible),id+" maintenance with rotors spinning");
    }};
    setChannel("cabin_doors",1);tick(120);
    assert.equal(articulation.cabin_doors.now,1);
    for(const key of ["cargo_aft","cabin_doors","cargo_aft"]){setChannel(key,1);tick(6)}
    tick(240);
    assert.equal(articulation.cargo_aft.now,1);
    setChannel("engine_access",1);tick(120);
    setEngineSpeed(100);tick(240);
    assert(!articulation.engine_access.now&&!articulation.cargo_aft.now);
    assert(engineRotors.every(r=>r.disc.visible));
    setEngineSpeed(0);tick(3);
    console.log(id,"sliding door, luggage and inspection interlocks checked");
  }
  if (model.meta.elevonMix){
    for (const pitch of [-1,0,1]) for (const roll of [-1,0,1]){
      articulation.elevons.now=pitch;
      articulation.ailerons.now=roll;
      applyDeploy();
      for (const s of model.surfaces.filter(s=>s.id.startsWith("elevon_"))){
        const p=pivotById[s.id];
        const amount=Math.max(-1,Math.min(1,pitch+(s.channel==="ailerons"?Math.sign(s.pv[2])*roll:0)));
        const target=new THREE.Quaternion().setFromAxisAngle(p.userData.axis,s.angle*amount);
        assert(p.quaternion.angleTo(target)<1e-5,"Concorde pitch/roll mixer "+s.id);
      }
    }
    articulation.elevons.now=articulation.ailerons.now=0;
  }
  const vertical=model.meta.rotorcraft, glider=model.meta.sailplane || id==="ask21";
  assert(!btnTakeoff.hidden && btnTakeoff.click,id+" demo missing");
  applyDeploy();
  btnTakeoff.click();
  const stages=new Set();
  for(let i=0;i<=duration*30;i+=(vertical || glider ? 1 : 15)){
    const t=i/30;
    const {stage,theta,phi,radius,engineSpeed}=frame(t);
    stages.add(stage);
    if(model.meta.flightFlapLimit && t>=preflight+1 && t<=preflight+4){
      assert(Math.abs(articulation.flaps.target*model.meta.flapDegrees-15)<.01,id+" flap selection");
    }
    if (id==="concorde" && model.meta.takeoffNose){
      if (t>=2 && t<=preflight+8){
        assert(Math.abs(articulation.nose.now-.55)<1e-6,"Concorde takeoff nose selection");
        assert(Math.abs(pivotById.nose.quaternion.angleTo(new THREE.Quaternion())*180/Math.PI-5)<.001,"5 degree droop");
      }
      if (t>=preflight+10.5) assert(articulation.nose.now<1e-6,"Concorde visor restored");
    }
    if (articulation.gear && t>=preflight+8.8) assert.equal(articulation.gear.now,1,id+" gear at climb");
    assert([theta,phi,radius,engineSpeed,...airplane.position.toArray()].every(Number.isFinite),id+" finite pose");
    if (["kodiak100","da50","m700","tbm910","tbm960","pc12pro","denali","pc24","hondajet","phenom100ex","phenom300ev"].includes(id) && t>=preflight+2 && t<preflight+8){
      const detent=id==="da50"?20/38:id==="m700"?15/35:id.startsWith("tbm")?10/34:id==="pc12pro"?15/40:id==="denali"?15/38:id==="pc24"?15/33:id==="hondajet"?15.7/50:id==="phenom100ex"?10/36:id==="phenom300ev"?8/35:20/35;
      assert(Math.abs(articulation.flaps.target-detent)<1e-5,id+" takeoff flap detent");
    }
    if ((id==="da42" || id==="da62") && t>=preflight+2 && t<preflight+8){
      assert(Math.abs(articulation.flaps.target-20/42)<1e-5,id+" takeoff flap detent");
    }
    if (["xcub","carboncub","extrang"].includes(id) && model.meta.tailRise) {
      const roll=t-preflight;
      assert(!articulation.gear && model.meta.fixedGear && !articulation.reverse);
      if (roll>=2 && roll<8) {
        if(id==="extrang") assert(!articulation.flaps && !articulation.slats && !articulation.steer);
        else {
          assert.equal(articulation.flaps.target,id==="xcub"?16/46:15/50);
          for (const ch of ["service_door","cargo_aft"]) assert.equal(articulation[ch].target,0);
        }
        for (const ch of ["cabin_doors","engine_access"]) assert.equal(articulation[ch].target,0);
      }
      if (roll>=4.25 && roll<=5.1) assert(Math.abs(airplane.rotation.z+model.meta.tailRise)<1e-5);
      if (roll>8) assert(Math.abs(airplane.rotation.z+model.meta.tailRise-model.meta.tailRotation)<1e-5);
    }
    if (id==="an2" && model.meta.tailRise) {
      const roll=t-preflight;
      assert(!articulation.gear,id+" keeps all wheels fixed");
      if (roll>=0 && roll<=8) assert.equal(articulation.flaps.target,.625);
      if (roll>=0 && roll<=1.9) assert.equal(articulation.slats.target,1);
      if (roll>=4.25) assert.equal(articulation.slats.target,0);
      if (roll>=4.25 && roll<=5.1) assert(Math.abs(airplane.rotation.z+model.meta.tailRise)<1e-5);
      if (roll>8) assert(Math.abs(airplane.rotation.z+model.meta.tailRise-model.meta.tailRotation)<1e-5);
    }
    if (["an14","an28","an38","dhc6-400","c408"].includes(id) && t>=preflight+2 && t<preflight+8){
      assert(!articulation.gear && model.meta.fixedGear);
      assert.equal(articulation.flaps.target,id==="c408"?10/35:["an38","dhc6-400"].includes(id) ? .5 : .375);
      assert.equal(articulation.cargo_aft.target,0);
      assert.equal(articulation.engine_access.target,0);
    }
    if (["p2012","p2012stol"].includes(id) && t>=preflight+2 && t<preflight+8){
      assert(!articulation.gear && model.meta.fixedGear);
      assert(!articulation.reverse);
      assert.equal(articulation.flaps.target,id==="p2012" ? .5:30/35);
      for (const ch of ["crew_door","cabin_doors","cargo_fwd","cargo_aft","service_door","engine_access"]) {
        assert.equal(articulation[ch].target,0,id+" leaves "+ch+" open");
      }
    }
    if (id==="p2006t" && t>=preflight+2 && t<preflight+8)assert.equal(articulation.flaps.target,.375);
    if (id==="icona5" && t>=preflight+2 && t<preflight+8){
      assert.equal(articulation.flaps.target,0);
      assert.equal(articulation.wing_fold.now,0);
      assert.equal(articulation.water.now,0);
    }
    if (id==="seminole" && t>=2){
      assert.equal(articulation.cooling_L.target,1);
      assert.equal(articulation.cooling_R.target,1);
      assert.equal(articulation.flaps.target,0);
      assert.equal(articulation.engine_access.target,0);
    }
    if (vertical && t>=3.5) assert.equal(engineSpeed,100,id);
    if (towLine){
      assert.equal(towLine.visible,t<11.3,id+" release");
      assert(Number.isFinite(towLine.position.x) && towLine.position.x>airplane.position.x+5,id);
    }
    if (articulation.mast){
      if (articulation.mast.now>.001) assert.equal(engineSpeed,0,id+" propeller interlock");
      if (t>=preflight && t<preflight+8) {
        assert.equal(engineSpeed,100,id);
        for (const rotor of engineRotors) if (model.meta.propellerBlades) {
          assert(rotor.disc.visible && rotor.disc.material.uniforms.sweep.value>.7, id+" motor out");
          assert(rotor.blades.every(b=>!b.visible),id);
        }
      }
      if (articulation.mast.now>.001) for(const rotor of engineRotors) {
        assert(Math.abs(Math.sin(rotor.phase))<1e-6,id+" indexing");
      }
    }
  }
  assert(stages.has("complete") && airplane.position.y>7,id+" climb "+[...stages]+" "+airplane.position.y);
  if (model.meta.revision>=3 && model.meta.propellerBlades){
    trailCount++;
    assert(engineRotors.length===model.meta.engines*(model.meta.rotorRows||1)+(model.meta.gyroplane?1:0),id);
    for (const rotor of engineRotors){
      if(model.meta.gyroplane && rotor.id==="autorotor"){
        assert(rotor.disc?.visible && Math.abs(rotor.disc.material.uniforms.blades.value)===2,id+" free rotor");
        continue;
      }
      if(articulation.mast){
        assert(!rotor.disc.visible && rotor.blades.every(b=>b.visible),id+" motor stowed");
        assert.equal(Math.abs(rotor.disc.material.uniforms.blades.value),model.meta.propellerBlades);
        continue;
      }
      assert(rotor.disc && rotor.disc.visible && rotor.disc.material.uniforms.sweep.value>.7,id+" prop disc");
      assert.equal(Math.abs(rotor.disc.material.uniforms.blades.value), (id==="an70" && rotor.id.endsWith("b")) ? 6 : model.meta.propellerBlades,id);
      if (["icona5","carboncub","extrang","sling2"].includes(id)) {
        assert(rotor.pivot.children.some(x=>x.isMesh && !x.userData.rotorDisc && !x.userData.rotorBlade && x.visible),id+" keeps spinner");
      }
      assert(rotor.blades.every(b=>!b.visible),id);
      setEngineSpeed(33); manualFrame();
      assert(rotor.blades.every(b=>b.visible && b.material.opacity>0 && b.material.opacity<1),id);
      setEngineSpeed(0); manualFrame();
      assert(!rotor.disc.visible && rotor.blades.every(b=>b.visible && b.material.opacity===1),id);
      setEngineSpeed(100); manualFrame();
    }
  }
  if (vertical){
    const bladeCounts={r22:2,cabrig2:3,h225:5,bell412:4,r44:2,r44cadet:2,r66:2,
      bell407:4,bell429:4,bell505:2,bell525:5,h125:3,h130:3,h135:4,h140:5,h145:5,h160:5,
      h175:5,h215:4,heli:5,aw09:5,aw109:4,aw119:4,aw169:5,aw189:5,md500e:5,md530f:5,s92:4};
    if(id==="md520n")bladeCounts[id]=5;
    if(id in bladeCounts){
      const shaft=engineRotors.find(r=>r.id==="mainshaft");
      const blades=shaft.pivot.children.filter(n=>n.userData.channel==="collective");
      const neutral=shaft.phase;
      assert.equal(blades.length,bladeCounts[id]);
      for(let n=0;n<36;n++){
        shaft.phase=n*Math.PI/18;
        for(const [x,y] of [[0,0],[-1,1],[1,1],[0,-1],[1,0]]){
          cyclicFeather(shaft,.5,x,y);
          let sum=0;
          for(const b of blades){
            const {axis,angle}=b.userData;
            const a=axis.clone().applyAxisAngle(shaft.pivot.userData.axis,shaft.phase);
            const actual=2*Math.atan2(axis.dot(b.quaternion),b.quaternion.w)/angle;
            const fore=a.x*shaft.pivot.userData.axis.y-a.y*shaft.pivot.userData.axis.x;
            const expected=.5+.22*Math.sign(shaft.rate)*(fore*x+a.z*y)/Math.max(1,Math.hypot(x,y));
            assert(Math.abs(actual-expected)<.00001,id+" azimuth pitch "+n);
            sum+=actual;
          }
          assert(Math.abs(sum/blades.length-.5)<.0001,id+" collective mean");
        }
      }
      shaft.phase=neutral;
      cyclicFeather(shaft,articulation.collective.now,0,0);
    }
    helicopters++;
    assert(stages.has("hover") && stages.has("climb") && !stages.has("roll"),id);
    const fan=engineRotors.find(rotor=>rotor.id==="fan");
    assert.equal(engineRotors.length,model.meta.blowerRatio && id!=="md520n" ? 3 : 2,id);
    if(id==="md520n"){
      const shaft=engineRotors.find(r=>r.id==="mainshaft");
      assert(fan&&!fan.disc&&!engineRotors.some(r=>r.id==="tailshaft"));
      assert(Math.abs(shaft.rate*30/Math.PI-477)<.001 && Math.abs(fan.rate/shaft.rate-model.meta.blowerRatio)<.00001);
    }else if (model.meta.mainRpm) {
      const main=engineRotors.find(r=>r.id==="mainshaft"), tail=engineRotors.find(r=>r.id==="tailshaft");
      const md=id==="md500e" || id==="md530f";
      const rpm={heli:296.4,md500e:492,md530f:477,r22:530,cabrig2:530,s92:258}[id] ?? 408;
      const ratio=id==="cabrig2"?47/11*25/11:id==="heli" ? 1435.7/296.4 : id==="s92" ? 5.1 : md ? -2933/492 : id==="r22" ? 47/11*1.5 : 57/11*31/27;
      assert(Math.abs(main.rate*30/Math.PI-rpm)<.001,id);
      assert(Math.abs(tail.rate/main.rate-ratio)<.00001,id);
      if (id==="r22" || id==="r44" || id==="r44cadet") {
        assert(fan && !fan.disc && Math.abs(fan.rate/main.rate-model.meta.blowerRatio)<.00001,id);
        const old=fan.phase;
        animateRotor(fan,.5,1/60);
        assert.notEqual(old,fan.phase);
      }
    }
    for (const rotor of engineRotors.filter(r=>r!==fan)){
      assert(rotor.disc.visible && rotor.disc.material.uniforms.sweep.value===1,id+" disc");
      assert(rotor.blades.every(b=>!b.visible),id+" solid blades at full speed");
      animateRotor(rotor,rotor.tail ? .12 : .39,1/60);
      assert(rotor.blades.every(b=>b.visible && b.material.opacity<1),id+" partial blur");
      animateRotor(rotor,0,1/60);
      assert(!rotor.disc.visible && rotor.blades.every(b=>b.visible && b.material.opacity===1),id+" stop");
    }
  }else if (glider && articulation.mast){
    powered++;
    // Severe frame drops must not leave the mast out during the glide.
    btnTakeoff.click();
    for(const t of [0,.25,.8,1.5,preflight,preflight+4,preflight+8,preflight+9.6,preflight+10.2,preflight+10.8,duration]){
      const step=frame(t);
      if(t>=preflight && t<preflight+8){
        assert.equal(step.engineSpeed,100,id);
        assert.equal(articulation.mast.now,0,id);
      }
      if(t>=preflight+10.8) assert.equal(articulation.mast.now,1,id+" late motor doors");
    }
    assert(stages.has("motorOut") && stages.has("motorIn") && stages.has("glide") && articulation.mast.now===1,id);
  }else if (glider){
    towed++;
    assert(towLine && stages.has("towRoll") && stages.has("towClimb") && stages.has("release"),id);
  }
  if (glider || vertical){
    btnTakeoff.click(); // Replay must restore the original snapshot before restarting.
    assert.equal(frame(0).stage,vertical ? "spinup" : towLine ? "towRoll" : "motorOut",id);
    if (towLine) assert(towLine.visible,id+" tow line missing on replay");
    btnTakeoff.click(); // Stop during the initial stage.
  } else stopTakeoff();
  assert(airplane.position.length()===0 && Object.values(articulation).every(c=>c.now===0 && c.target===0),id+" stop");
  if (id==="icona5"){
    const {wing_fold,gear,flaps,ailerons}=articulation;
    const tick=(n)=>{
      for(let i=0;i<n;i++){
        manualFrame();
        if (wing_fold.now>0) assert(!(gear.now || flaps.now || ailerons.now),"A5 surface active during fold");
      }
    };
    function lamp(){
      const host=pivotById.twist_L;
      const light=host.children.find(c=>c.userData.partId==="wingtip");
      assert(light);
      airplane.updateMatrixWorld(true);
      return new THREE.Vector3().fromBufferAttribute(light.geometry.attributes.position,0).applyMatrix4(light.matrixWorld);
    }
    setChannel("flaps",1);
    setChannel("ailerons",-.33);
    setEngineSpeed(74);
    tick(70);
    const orig=lamp();
    setChannel("wing_fold",1);
    tick(297);
    assert.equal(wing_fold.now,1);
    const stowed=lamp();
    assert(orig.distanceTo(stowed)>6);
    const phase=engineRotors[0].phase;
    tick(3);
    assert.equal(phase,engineRotors[0].phase);
    btnTakeoff.click();
    frame(.5);
    assert(wing_fold.now===0);
    stopTakeoff();
    assert.equal(wing_fold.now,1);
    setEngineSpeed(50);
    tick(94);
    assert(wing_fold.now>0 && wing_fold.now<1);
    tick(121);
    assert(wing_fold.now===0 && lamp().distanceTo(orig)<.0001);
    setEngineSpeed(0);
    setChannel("wing_fold",.81);
    tick(180);
    setChannel("gear",1);
    tick(256);
    assert(gear.now===1 && wing_fold.now===0);
    setChannel("gear",0);
    tick(77);
  }
  if (id==="p2006t"){
    assert(model.meta.parkPropsForEntry && engineRotors.length===2);
    const indexed=()=>engineRotors.every(r=>Math.abs(Math.sin(r.phase))<1e-6);
    const doors=["crew_door","service_door"];
    for (const id of doors){
      setEngineSpeed(86);
      for (let j=0;j<11;j++) manualFrame();
      assert(!indexed());
      setChannel(id,1);
      for (let j=0;j<96;j++){
        manualFrame();
        if(articulation[id].now>0)assert(indexed(),"P2006T opening near a horizontal blade");
      }
      assert.equal(articulation[id].now,1);
      setEngineSpeed(60);
      for(let j=0;j<96;j++){
        manualFrame();
        if(articulation[id].now>0)assert(indexed(),"P2006T propeller started before door closed");
      }
      assert.equal(articulation[id].now,0);
      assert(!indexed());
    }
    setEngineSpeed(0);
  }
  if (["an24","an26","an30","an32","an132"].includes(id)){
    assert(engineRotors.length===2 && Math.abs(model.meta.takeoffFlaps-15/38)<.001);
    const degrees=k=>pivotById[k].quaternion.angleTo(new THREE.Quaternion())*180/Math.PI;
    for(const amount of [1,-1,.5,-.5,0]){
      for(const ch of ["ailerons","elevators","trim","rudder","yaw_trim"]) articulation[ch].now=amount;
      applyDeploy();
      for(const [name,stops] of Object.entries({aileron_L0:[16,24],aileron_L1:[16,24],
            aileron_R0:[24,16],aileron_R1:[24,16],elevator_L:[25,20],elevator_R:[25,20],
            elevator_L_tab:[15,25],elevator_R_tab:[15,25],rudder:[25,25],rudder_tab:[19,19]})){
        assert(Math.abs(degrees(name)-Math.abs(amount)*stops[amount<0?1:0])<.003,id+" "+name+" "+degrees(name));
      }
    }
    for (const v of [15/38,1,0]){
      articulation.flaps.now=v;
      applyDeploy();
      for(const side of ["L","R"]){
        assert(Math.abs(degrees("lip_"+side)-(v?43:0))<.01);
        assert(Math.abs(degrees("flap_"+side)-38*v)<.01);
      }
    }
    if(id==="an30"){
      for(const u of [0,.5,1,0]){
        articulation.photo_ports.now=u;
        applyDeploy();
        for(const [index,stroke] of [.924,.484,.504,.394,.394].entries()){
          const cap=pivotById["shutter_"+(index+1)];
          assert(Math.abs((cap.position.x-cap.userData.travel.base.x)*23.8/12-u*stroke)<1e-4);
        }
      }
    }
    if(["an32","an132"].includes(id)){
      for(const t of [0,.48,1,0]){
        articulation.slats.now=articulation.flaps.now=t;
        applyDeploy();
        for(const side of ["L","R"]){
          for(const i of [0,1])assert(Math.abs(degrees("slat_"+side+i)-17*t)<.01);
          for(const p of ["flap","root"])assert(Math.abs(degrees(p+"_tip_"+side)-12*t)<.01);
        }
      }
    }
    if (["an26","an32","an132"].includes(id)){
      for (const u of [1,.5,0,-.5,-1,0]){
        articulation.cargo_aft.now=u;
        applyDeploy();
        const cart=pivotById.trolley;
        const travel=(cart.position.x-cart.userData.travel.base.x)*({an26:23.8,an32:23.68,an132:24.53}[id])/12;
        const angle=Math.atan2(1.54,3.15);
        const total=(angle+Math.asin(1.464/Math.hypot(1.54,3.15)))*180/Math.PI;
        assert(Math.abs(degrees("ramp")-(u<0?angle*180/Math.PI:u*total))<.01);
        assert(Math.abs(degrees("guide")-Math.max(0,u)*total)<.01);
        assert(Math.abs(travel-(u===-1?3.777:0))<.01);
      }
    }
  }
  if(id==="an10" || id==="an12"){
    assert(engineRotors.length===4 && Math.abs(model.meta.takeoffFlaps-25/35)<.001);
    for (const amount of [-1,-.33,.25,1,0]){
      articulation.ailerons.now=amount;
      applyDeploy();
      for(const side of ["L","R"]){
        const p=pivotById["interceptor_"+side];
        const rise=(p.position.y-p.userData.travel.base.y)*((id==="an10"?34:33.11)/12);
        assert(Math.abs(rise-.124*Math.max(0,side==="R"?amount:-amount))<.001,id+" spoiler "+side);
      }
    }
  }
  if (id==="da42" || id==="da62"){
    const six=id==="da62";
    for (const amount of [1,-1,.5,-.5,0]){
      for(const ch of ["ailerons","elevators","rudder"]) articulation[ch].now=amount;
      applyDeploy();
      const deflections={aileron_L:[15,25],aileron_R:[25,15],rudder:six?[30,30]:[29,27],
        elevator_L:six?[18,15]:[15.5,13],elevator_R:six?[18,15]:[15.5,13]};
      for (const [name,angles] of Object.entries(deflections)){
        const actual=pivotById[name].quaternion.angleTo(new THREE.Quaternion())*180/Math.PI;
        assert(Math.abs(actual-Math.abs(amount)*angles[amount<0?1:0])<.003,id+" "+name+" "+actual);
      }
    }
  }
  if (id==="an148" || id==="an158" || id==="an178"){
    const angle=k=>pivotById[k].quaternion.angleTo(new THREE.Quaternion())*180/Math.PI;
    const expectAngle=(k,v)=>assert(Math.abs(angle(k)-v)<.003,id+" "+k+" at "+v);
    for(const t of [-1,-.5,0,.5,1,0]){
      for (const key of ["flaps","spoilers","slats"]) articulation[key].now=Math.abs(t);
      for (const key of ["rudder","ailerons","elevators"]) articulation[key].now=t;
      applyDeploy();
      expectAngle("yaw",Math.abs(t)*30);
      for (const side of ["L","R"]){
        expectAngle("pitch_"+side,Math.abs(t)*(t>0?30:20));
        expectAngle("aileron_"+side,Math.abs(t)*20);
        for (let i=0;i<5;i++) expectAngle("spoiler_"+side+i,Math.abs(t)*(i<2?50:40));
        for (let i=0;i<2;i++) expectAngle("flap_"+side+i,Math.abs(t)*40);
      }
    }
  }
  if (id==="an140"){
    const angle=k=>pivotById[k].quaternion.angleTo(new THREE.Quaternion())*180/Math.PI;
    for(const f of [-1,-.5,0,.5,1,0]){
      articulation.spoilers.now=f;
      articulation.flaps.now=Math.abs(f);
      applyDeploy();
      for(const [side,sign] of [["L",1],["R",-1]]){
        assert(Math.abs(angle("spoiler_"+side)-Math.max(0,-sign*f)*30)<.003,id+" interceptor "+side);
        for (const zone of ["inner","outer"])
          assert(Math.abs(angle("flap_"+zone+"_"+side)-Math.abs(f)*40)<.003,id+" flap "+zone);
      }
    }
  }
  if (model.meta.kneelPivot || model.meta.rigidBatches){
    let meshes=0, indices=0;
    const discs = new Set(engineRotors.map(r=>r.disc).filter(Boolean));
    airplane.traverse(obj=>{
      // Motion blur rings are generated by the viewer, outside the source mesh.
      if (!obj.isMesh || discs.has(obj)) return;
      meshes++; indices+=obj.geometry.index.count;
      const colour=obj.geometry.getAttribute("color");
      if (colour) assert.equal(colour.count,obj.geometry.getAttribute("position").count,id);
    });
    // Inspection mounts must be hidden separately from the fuselage skin.
    const groups=[...Object.entries(model.parts).flatMap(([name,parts])=>{
      if(name!=="fuselage" || !model.meta.rudderLinkage) return [parts];
      const groups=new Map();
      for(const e of parts){
        const side=e.yawMount || false;
        if(!groups.has(side)) groups.set(side,[]);
        groups.get(side).push(e);
      }
      return [...groups.values()];
    }), ...model.surfaces.flatMap(s=>Array.from(new Set(s.e.map(e=>e.detailPart)),key=>s.e.filter(e=>e.detailPart===key)))];
    const count=groups.flat().reduce((n,e)=>n+Buffer.from(e.i,'base64').length/e.iw,0);
    assert.equal(indices,count,id+" missing triangles");
    // A fixed prop draws the opaque spinner and translucent blades separately.
    const splits=engineRotors.filter(r=>r.blades?.some(b=>b.userData.fixedBlade)).length;
    if (id==='carboncub'||id==='sling2') assert.equal(splits,1);
    let strokes=0;
    for (const s of model.surfaces){
      if (!s.e.some(e=>e.slide)) continue;
      const keys=new Map();
      if(s.e.some(e=>e.truckHardware)) strokes++;
      for (const e of s.e){
        if (e.truckHardware) continue;
        const key=e.slide ? JSON.stringify([e.slide,e.slideStart||0,e.slideEnd||1]) : "";
        keys.set(key, (keys.get(key)||0) + Buffer.from(e.i,'base64').length/e.iw);
      }
      strokes+=keys.size-1;
      for (const child of pivotById[s.id].children){
        if (!child.isMesh) continue;
        const a=child.userData.slide;
        const key=a ? JSON.stringify([a.delta.toArray(),a.start,a.end]) : "";
        assert.equal(child.geometry.index.count,keys.get(key),id+" stroke geometry "+s.id);
        keys.delete(key);
      }
      assert.equal(keys.size,0,id+" missing stroke "+s.id);
    }
    assert(meshes<=groups.length+splits+strokes+groups.flat().filter(e=>e.c[3]<1 || e.name?.startsWith("Spinner spiral ")).length,id+" siblings not batched");
    console.log(id,groups.flat().length,"pieces drawn in",meshes,"meshes",indices/3,"triangles");
  }
  if (model.meta.slidingRamp || id==="an71" || id==="an140" || id==="an148" || id==="an158"){
    const {gear}=articulation;
    const access=(id==="an140" || id==="an148" || id==="an158")
      ? ["cabin_doors","cargo_fwd",...(id==="an158"?[]:["lower_hold"]),"service_door","engine_access"].map(k=>[k,1])
      : [["fan_cowl",1],["cabin_doors",1]];
    if (id==="an148" || id==="an158") access.push(["crew_door",1],["cargo_aft",1]);
    if (model.meta.slidingRamp) access.push(["cargo_aft",-1],["cargo_aft",1]);
    function run(n){
      for(let i=0;i<n;i++){
        manualFrame();
        assert(!gear.now || access.every(([k])=>!articulation[k].now),id+" gear/access conflict");
      }
    }

    if (id==="an71"){
      assert(!articulation.cargo_aft && articulation.radome);
      setChannel("radome",.25);run(200);
      assert(Math.abs(articulation.radome.now-.25)<.0001);
      setChannel("radome",0);run(200);
    }
    for (const [key,amount] of access){
      setChannel(key,amount);run(370);
      assert.equal(articulation[key].now,amount,key);
      setChannel("gear",1);run(370);
      assert.equal(gear.now,1);
      setChannel(key,amount);run(185);
      assert(articulation[key].now && !gear.now,key+" failed to open after lowering gear");
      setChannel("gear",1);run(265);
      assert.equal(gear.now,1);
    }
    setChannel("gear",0);run(160);
    console.log(id,"gear/access interlocks checked",access.map(([k])=>k).join(", "));
    if (id==="an140"){
      setChannel("gear",1);run(170);
      setEngineSpeed(100);setChannel("gear",0);setChannel("reverse",1);run(240);
      assert.equal(articulation.reverse.now,1);
      setChannel("pitch",1);run(240);
      assert.equal(articulation.reverse.now,0);
      assert.equal(articulation.pitch.now,1);
      setChannel("pitch",0);run(120);
    }
  }
  if (model.meta.kneelPivot){
    // Try starting each conflicting control in mid-travel and reversing it.
    const body=airplane.children[0], {loading,gear,cargo_aft,cabin_doors}=articulation;
    const pivot=new THREE.Vector3(...model.meta.kneelPivot);
    const wheels=Object.values(pivotById).filter(p=>p.userData.channel==="wheels");
    const centres=wheels.map(w=>w.getWorldPosition(new THREE.Vector3()).y);
    const hold=id==="an178"?"engine_access":"cargo_aft";
    assert.equal(wheels.length,id==="an178"?5:12);
    function run(n){
      for(let i=0;i<n;i++){
        manualFrame();
        assert(!loading.now || ![gear,articulation[hold],cabin_doors,articulation.steer,articulation.reverse].some(x=>x.now));
        assert(!gear.now || !(articulation[hold].now || cabin_doors.now));
        assert(pivot.clone().applyQuaternion(body.quaternion).add(body.position).distanceTo(pivot)<1e-7);
        if (loading.now){
          for (let j=0;j<wheels.length;j++){
            const pt=wheels[j].getWorldPosition(new THREE.Vector3());
            if(id==="an178" || Math.abs(wheels[j].userData.base.x)<2){
              assert(Math.abs(pt.y-centres[j])<.0001,id+" gear on ground");
            }
          }
        }
      }
    }
    setChannel(hold,1); setChannel("cabin_doors",1); run(205);
    assert(articulation[hold].now===1 && cabin_doors.now===1);
    setChannel("loading",1);run(460);
    assert.equal(loading.now,1);
    assert(Math.abs(body.rotation.z+model.meta.kneelAngle)<1e-7,id);
    btnTakeoff.click();frame(1);assert(Math.abs(body.rotation.z)<1e-7);
    stopTakeoff();assert(Math.abs(body.rotation.z+model.meta.kneelAngle)<1e-7,id);
    for(const key of ["gear","steer",hold,"cabin_doors","reverse"]){
      setChannel(key,key==="steer"?-1:1);run(490);
      assert(articulation[key].now!==0 && !loading.now,key);
      setChannel("loading",1);run(320);assert(loading.now>0);
    }
    setChannel("loading",0);run(260);assert.equal(loading.now,0);
    console.log(id,"kneeling, access interlocks, takeoff and restore checked");
  }
  if (articulation.gear && articulation.steer){
    const {gear,steer}=articulation;
    steer.now=-.85;
    gear.target=1;
    for (const down of [false,true]){
      if (down){gear.target=0;steer.target=.75}
      // 2.4 s for a Ruslan leg plus the fork's centring time.
      for(let i=0;i<(model.meta.kneelPivot || model.meta.slidingRamp || id==="an71" || id==="an140" || id==="an148" || id==="an158" ? 220 : 160);i++){
        manualFrame();
        assert(!(gear.now && steer.now),id+" steering during retraction");
      }
      assert.equal(gear.now,down?0:1,id);
      assert.equal(steer.now,down ? .75 : 0,id);
    }
    steer.target=steer.now=0; applyDeploy();
  }
  if(articulation.reverse) checkReverse(id,articulation.reverse,pivotById,applyDeploy,engineRotors);
  const axles=Object.values(pivotById).filter(p=>p.userData.channel==="wheels");
  if (id==="phenom300ev"){
    const neutral=new THREE.Quaternion();
    for(const [roll,brake,l,r] of [[.5,0,0,0],[.75,0,0,20],[-1,0,35,0],[1,.5,20,35],[0,1,35,35],[0,0,0,0]]){
      articulation.ailerons.now=roll;
      articulation.spoilers.now=brake;
      applyDeploy();
      for(const [side,angle] of [["L",l],["R",r]]){
        for(const n of [1,2]){
          const k="brake_"+n+side;
          const travel=pivotById[k+"_ram"].userData.travel;
          const actual=pivotById[k].quaternion.angleTo(neutral)*180/Math.PI;
          assert(Math.abs(actual-angle)<.001,k+" angle "+actual);
          assert.equal(pivotById[k+"_ram"].position.distanceTo(travel.base)>1e-5,angle>0,k+" ram");
        }
      }
    }
  }
  if (id==="pc24"){
    assert.equal(axles.length,5);
    const neutral=new THREE.Quaternion();
    for(const [flaps,roll,ground,brake,l,r] of [
      [0,1,0,0,0,0],[8/33,1,0,0,0,35],[1,-1,0,.5,35,20],[0,0,1,0,35,35],[0,0,0,0,0,0]]){
      for(const [key,val] of Object.entries({flaps,ailerons:roll,ground,spoilers:brake})) articulation[key].now=val;
      applyDeploy();
      for(const [side,degrees] of [["L",l],["R",r]]){
        for(const n of [1,2]){
          const k="brake_"+side+n;
          const a=pivotById[k].quaternion.angleTo(neutral)*180/Math.PI;
          assert(Math.abs(a-degrees)<.001,k+" angle "+a);
          const p=pivotById[k+"_ram"];
          assert.equal(p.position.distanceTo(p.userData.travel.base)>1e-5,degrees>0,k+" ram");
        }
      }
    }
  }
  const main=vertical || glider ? axles : id==="stemmes12" ? axles.filter(a=>a!==pivotById.wheel_tail) : model.meta.fixedGear ? axles.filter(a=>a!==pivotById.wheel_N) : axles.filter(a=>a.userData.base.x<2);
  if (model.meta.fixedGear && !vertical && !glider){
    fixed++;
    assert(!articulation.gear && axles.length===3 && main.length===2 && engineRotors.length===(model.meta.engines || 1)+(model.meta.gyroplane?1:0),id);
    if(id==="dhc6-400"){
      assert(model.meta.aftDoorOverlap);
      const rear=articulation.cargo_fwd, hold=articulation.cargo_aft;
      for(const ch of ["cargo_fwd","cargo_aft","cargo_fwd","cargo_aft"]){
        setChannel(ch,1);
        for(let i=0;i<200;i++){
          manualFrame();
          assert(!rear.now || !hold.now, "Twin Otter rear doors overlapped");
        }
        assert.equal(articulation[ch].now,1);
      }
      setChannel("cargo_aft",0);
      for(let i=0;i<130;i++) manualFrame();
    }
    const expected=id==="c206"?["flaps","cargo_aft"]:["c208","c208b","kodiak900"].includes(id)?["pitch","reverse"]:[];
    for(const [k,v] of [expected,expected.slice().reverse()]){
      if(k) assert.equal(coupledControl(model.meta,k),v);
    }
    for(const amount of [-1,0,1]){
      articulation.ailerons.now=amount;
      applyDeploy();
      if (model.meta.rollSpoilers || ["c208","c208b"].includes(id)) {
        for(const tag of ["L","R"]){
          const up=tag==="L"?amount<0:amount>0;
          assert.equal(pivotById['spoiler_'+tag].quaternion.angleTo(new THREE.Quaternion())>.001,up,id);
        }
      }
    }
    articulation.ailerons.now=0;
    if ((id==="an2" && model.meta.tailRise) || ["an14","an28","an38","dhc6-400"].includes(id)) {
      for (const flap of (id==="an28"?[0,.375,.625,1]:id==="an38"?[0,.5,25/30,1]:[0,.5,1])) for(const sign of [-1,1]){
        articulation.flaps.now=flap;
        articulation.ailerons.now=sign;
        applyDeploy();
        for(const side of ["L","R"]){
          const p=pivotById["aileron_"+side];
          assert.equal(p.parent,pivotById["droop_"+side]);
          const combined=p.parent.quaternion.clone().multiply(p.quaternion);
          const up=sign===(side==="L"?-1:1);
          const rollLimits = id==="dhc6-400" ?
            {0:[0,17.5,16],.5:[13,21.25,16.75],1:[26,25,17.5]} :
            id==="an38" ?
            {0:[0,22,16],.5:[10.5,22,16],[25/30]:[15.5,19+40/60,16],1:[17+40/60,19+40/60,16]} :
            {0:[0,22,16],.375:[11,20.5,16],.625:[15.5,20,16.5],1:[22,20,17]};
          const [droop, pos, neg] = rollLimits[flap] || [];
          const expected=["an28","an38","dhc6-400"].includes(id) ? (up ? pos : -neg)-droop : id==="an14" ? (up ? 22 : -13.2)-10*flap : up ? 30-18*flap : -14-16*flap;
          const target=new THREE.Quaternion().setFromAxisAngle(p.userData.axis,expected*Math.PI/180);
          assert(combined.angleTo(target)<.0005,id+" differential roll "+side+" "+flap);
        }
      }
      articulation.flaps.now=articulation.ailerons.now=0;
      applyDeploy();
    }
    if(id==="velise"){
      assert(!articulation.pitch && !articulation.reverse && model.meta.flaperons);
      for(const side of ["L","R"])
        assert.equal(pivotById["aileron_"+side].parent,pivotById["flap_"+side]);
    }
    if(id==="pmentor" || id==="kodiak900"){
      const key=id==="pmentor"?"cabin_doors":"flaps";
      const p=pivotById[id==="pmentor"?"canopy":"flap_L"];
      articulation[key].now=1;
      applyDeploy();
      assert(p.position.x < p.userData.travel.base.x-.1);
      articulation[key].now=0;
      applyDeploy();
      assert(p.position.distanceTo(p.userData.travel.base)<1e-6);
    }
  }
  if(id==="an10" || id==="an12") assert.equal(main.length,4);
  if (articulation.gear) { assert(main.length>0, id); wheels++; }
  if (["global5500","global6500","global7500","g500","g600","g700","cl650","g400","g800","global8000","cl3500"].includes(id)) {
    assert.equal(main.length,2,id+" one axle per main leg");
    assert.equal(axles.length,3,id+" two main axles and one nose axle");
    assert(!model.meta.bogiePitch,id+" no tandem bogie");
  }
  const positions=()=>main.map(w=>w.getWorldPosition(new THREE.Vector3()));
  applyDeploy();
  const initial=positions();
  let minGap=0, maxGap=0;
  for(let i=0;i<=180;i++){
    const t=4+i/36, angle=model.meta.tailwheel ? -(model.meta.tailRise ?? .074)*smooth((t-1.9)/2.35)+(model.meta.tailRotation ?? .148)*smooth((t-5.1)/2.6)
      : (vertical ? 0 : glider ? .05 : .15)*smooth((t-4.5)/2.3), stow=smooth((t-7)/1.7);
    const ext=id==="b3xm" ? model.meta.unloadGear : 0;
    if(articulation.gear) articulation.gear.now=ext*smooth((t-4.5)/2.3)+(1-ext)*stow;
    if(articulation.wheels) articulation.wheels.now=i/180;
    airplane.rotation.z=angle;
    applyDeploy();
    support.pose(angle,t,articulation.gear?.now||0);
    if(t<=6.8) airplane.position.y=support.clearance(angle)+8*smooth((t-6)/5.5);
    assert(Number.isFinite(airplane.position.y),id);
    if(!main.length) continue;
    if(i===99 && expectations[id]){
      const joint=main[0].parent;
      if (id==="concorde" && model.meta.takeoffNose){
        for (const axle of main){
          const hardware=axle.parent.children.filter(c=>c.userData.truckHardware);
          assert(hardware.length===1 && !hardware[0].userData.slide,"bogie, brakes and beam must tilt together");
        }
      }
      assert(Math.abs(joint.rotation.z*180/Math.PI-expectations[id])<.01,id);
    }
    if(t<=6.8){
      let y=Infinity;
      for(const wheel of main) wheel.traverse(mesh=>{
        if(!mesh.isMesh) return;
        mesh.updateWorldMatrix(true,false);
        const v=mesh.geometry.attributes.position.array, e=mesh.matrixWorld.elements;
        for(let j=0;j<v.length;j+=3) y=Math.min(y,e[1]*v[j]+e[5]*v[j+1]+e[9]*v[j+2]+e[13]);
      });
      minGap=Math.min(minGap,y+.039);
      if(t<=6) maxGap=Math.max(maxGap,y+.039);
      if(t<=6 && expectations[id] && !["dreamlifter","b748"].includes(id)){
        const p=positions().map((v,j)=>v.y-initial[j].y);
        if (model.meta.semiLever && t>4.7){
          if (t>5.5) assert(p[initial.findIndex(a=>a.x===Math.max(...initial.map(b=>b.x)))]>Math.min(...p)+.01,id+" rear pivot");
        } else assert(Math.max(...p)-Math.min(...p)<.001,id+" uneven axles");
      }
    }
  }
  support.reset(); airplane.rotation.z=0; airplane.position.y=0;
  for (const a of Object.values(articulation)) a.now=0;
  applyDeploy();
  positions().forEach((p,i)=>assert(p.distanceTo(initial[i])<1e-5,id+" reset"));
  if(minGap<-.001||maxGap>.001||expectations[id]) console.log(id,minGap.toFixed(5),maxGap.toFixed(5));
  assert(minGap>=-.001 && maxGap<=.001,id+" contact");
  count++;
}
console.log(trailCount,"propeller trail checks");
console.log(count,"takeoffs checked,",wheels,"retractable,",fixed,"fixed with spinning wheels,",reversers,"reverse systems checked");
console.log(helicopters,"helicopters,",towed,"on tow,",powered,"self-launch,",noModel,"data only");
