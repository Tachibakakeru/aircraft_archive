// node tools/check_takeoff.cjs <path to Three.js r128 CommonJS bundle>
// Run the real viewer geometry decoder, hinge and takeoff code without WebGL.
const fs = require("node:fs");
const assert = require("node:assert/strict");
const THREE = require(process.argv[2] || 'three');
const source = fs.readFileSync("js/viewer.js","utf8");
function block(from,to){
  const a=source.indexOf(from), b=source.indexOf(to,a);
  assert(a>=0 && b>a, from);
  return source.slice(a,b);
}
const build = new Function("THREE","MODEL_ID","MODEL","PARTS",[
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
  "return {airplane, ...probe, articulation, applyDeploy, pivotById,engineRotors,btnTakeoff,frame,stopTakeoff,animateRotor};"
].join("\n"));
let count=0, wheels=0, reversers=0, helicopters=0, towed=0, powered=0, noModel=0;
const {reverseLimit,reverseSequence}=new Function(block("function reverseLimit","function fail(")+
  "return {reverseLimit,reverseSequence};")();
function checkReverse(id,state,pivots,apply,rotors){
  const moved=Object.values(pivots).filter(p=>p.userData.channel==="reverse");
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
let fixed=0;
const expectations={b779:13,b77f:13,b78x:11,b763f:-17,a338:14,a339:14,a359:-9,a35k:4,concorde:-8,dreamlifter:45};
for (const {id} of JSON.parse(fs.readFileSync("data/fleet.json")).aircraft){
  const path="models/"+id+".json";
  if (!fs.existsSync(path)){
    const empty = build(THREE,id,{parts:{},anchors:{}},{});
    assert(empty.btnTakeoff.hidden && !empty.btnTakeoff.click,id+" no geometry");
    noModel++;
    continue;
  }
  const model=JSON.parse(fs.readFileSync(path));
  const {airplane,support,smooth,articulation,applyDeploy,pivotById,engineRotors,btnTakeoff,frame,stopTakeoff,animateRotor,towLine,duration,preflight}=build(THREE,id,model,JSON.parse(fs.readFileSync("data/"+id+".json")).parts);
  const vertical=model.meta.rotorcraft, glider=model.meta.sailplane || id==="ask21";
  assert(!btnTakeoff.hidden && btnTakeoff.click,id+" demo missing");
  applyDeploy();
  btnTakeoff.click();
  const stages=new Set();
  for(let i=0;i<=duration*30;i+=(vertical || glider ? 1 : 15)){
    const t=i/30;
    const {stage,theta,phi,radius,engineSpeed}=frame(t);
    stages.add(stage);
    assert([theta,phi,radius,engineSpeed,...airplane.position.toArray()].every(Number.isFinite),id+" finite pose");
    if (vertical && t>=3.5) assert.equal(engineSpeed,100,id);
    if (towLine){
      assert.equal(towLine.visible,t<11.3,id+" release");
      assert(Number.isFinite(towLine.position.x) && towLine.position.x>airplane.position.x+5,id);
    }
    if (articulation.mast){
      if (articulation.mast.now>.001) assert.equal(engineSpeed,0,id+" propeller interlock");
      if (t>=preflight && t<preflight+8) assert.equal(engineSpeed,100,id);
    }
  }
  assert(stages.has("complete") && airplane.position.y>7,id+" climb "+[...stages]+" "+airplane.position.y);
  if (vertical){
    helicopters++;
    assert(stages.has("hover") && stages.has("climb") && !stages.has("roll"),id);
    assert.equal(engineRotors.length,2,id);
    for (const rotor of engineRotors){
      assert(rotor.disc.visible && rotor.disc.material.uniforms.sweep.value===1,id+" disc");
      assert(rotor.blades.every(b=>!b.visible),id+" solid blades at full speed");
      animateRotor(rotor,rotor.tail ? .12 : .39,1/60);
      assert(rotor.blades.every(b=>b.visible && b.material.opacity<1),id+" partial blur");
      animateRotor(rotor,0,1/60);
      assert(!rotor.disc.visible && rotor.blades.every(b=>b.visible && b.material.opacity===1),id+" stop");
    }
  }else if (glider && articulation.mast){
    powered++;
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
  if(articulation.reverse) checkReverse(id,articulation.reverse,pivotById,applyDeploy,engineRotors);
  const axles=Object.values(pivotById).filter(p=>p.userData.channel==="wheels");
  const main=vertical || glider ? axles : model.meta.fixedGear ? axles.filter(a=>a!==pivotById.wheel_N) : axles.filter(a=>a.userData.base.x<2);
  if (model.meta.fixedGear && !vertical && !glider){
    fixed++;
    assert(!articulation.gear && axles.length===3 && main.length===2 && engineRotors.length===1,id);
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
    const t=4+i/36, angle=(vertical ? 0 : glider ? .05 : .15)*smooth((t-4.5)/2.3), stow=smooth((t-7)/1.7);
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
      if(t<=6 && expectations[id] && id!=="dreamlifter"){
        const p=positions().map(v=>v.y);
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
console.log(count,"takeoffs checked,",wheels,"retractable,",fixed,"fixed with spinning wheels,",reversers,"reverse systems checked");
console.log(helicopters,"helicopters,",towed,"on tow,",powered,"self-launch,",noModel,"data only");
