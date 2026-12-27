// node tools/check_rotor_interiors.cjs <Three.js r128 CommonJS path>
const assert = require("node:assert/strict");
const fs = require("node:fs");
const THREE = require(process.argv[2] || "three");
const source = fs.readFileSync("js/executive.js", "utf8");
const start = source.indexOf("function poseRotorJoint(");
assert(start !== -1);
const pose = Function("return " + source.slice(start, source.indexOf("function executiveScreen",start)))();
const read = file=>JSON.parse(fs.readFileSync(file,"utf8"));
const {createGADisplay,gaHasSystems}=Function(fs.readFileSync("js/ga-instruments.js","utf8")+";return {createGADisplay,gaHasSystems}")();
let displays=0;
const X = new THREE.Vector3(1,0,0);
let models=0,rotations=0,samples=0,doors=0;
for(const file of fs.readdirSync("models/interiors").filter(f=>f.endsWith(".json"))){
  const model=read("models/interiors/"+file);
  if(!model.rotor&&!model.ga)continue;
  models++;
  const id=model.id,ext=read("models/"+file);
  const channels=new Set(model.rig.map(j=>j.channel));
  const foreign=model.ga?["power","display","light"]:["power","display","light","ailerons"];
  const required=model.ga?["rudder","ailerons","light","display"]:["yaw","collective","ailerons","light","display"];
  assert.equal(read("data/"+file).interior,model.ga?"ga":"rotor");
  for(const c of required)assert(channels.has(c),id+" "+c);
  const entries=model.ga?["crew_door","cabin_doors","canopy","cargo_aft"]:["crew_door","cabin_doors"];
  assert(entries.some(c=>channels.has(c)),id+" entrance");
  for(const ch of channels){
    if(foreign.includes(ch))continue;
    const control=ext.controls.find(c=>c.id===ch);
    const signed=["yaw","ailerons","elevators","trim","rudder"].includes(ch)||(id==="explorer"&&ch==="flaps");
    assert(control&&control.max===1&&control.min===(signed?-1:0),id+" "+ch);
  }
  if(model.ga){
    assert.equal(model.gear,ext.controls.some(c=>c.id==="gear"));
    assert.equal(channels.has("power"),model.engines>0);
    assert(ext.controls.some(c=>c.id==="elevators"&&c.min===-1));
    for(const panel of model.displays)checkPanel(model,panel);
  }
  assert.equal(model.views.length,model.labels.length);
  for(let i=0;i<3;i++)
    assert.equal(new Set(model.labels.map(t=>t[i])).size,model.views.length,id+" duplicate camera");
  for(const j of model.rig){
    const node=new THREE.Group(), axis=new THREE.Vector3(...j.ax).normalize();
    node.position.fromArray(j.pv);
    assert(axis.length()>.99 || j.angle===0);
    const dual=j.channel==="ailerons",signed=dual||ext.controls.find(c=>c.id===j.channel)?.min===-1;
    if(dual)assert(j.pitch||j.slide);
    if(/door|canopy|cargo/.test(j.channel))doors++;
    rotations++;
    // Independent reference: pitch * hinge, in cockpit axes. Check midway
    // as well as at endpoints; reversed stick/pedal travel is meaningful.
    for(let n=0;n<=100;n++)for(const tilt of dual?[-1,-.5,0,.5,1]:[0]){
      const u=signed?n/50-1:n/100;
      pose(node,j,axis,{[j.channel]:u,elevators:tilt},X);
      node.updateMatrix();
      const ref=new THREE.Matrix4().makeRotationX((j.pitch||0)*tilt)
        .multiply(new THREE.Matrix4().makeRotationAxis(axis,j.angle*u));
      ref.setPosition(new THREE.Vector3(...j.pv).addScaledVector(new THREE.Vector3(...(j.slide||[0,0,0])),dual?tilt:u));
      assert(ref.elements.every((v,i)=>Math.abs(v-node.matrix.elements[i])<1e-7),id+" "+j.id);
      samples++;
    }
  }
}
assert(models>0);
console.log({models,rotations,doors,samples,displays});

function checkPanel(model,panel){
  displays++;
  assert(gaHasSystems(panel.kind)||["dial","vario","standby"].includes(panel.kind),panel.kind);
  const height=Math.round(480*panel.h/panel.w);
  let depth=0,labels=[];
  const canvas=new Proxy({
    canvas:{width:480,height},save(){depth++;},restore(){assert(depth-->0);},
    createLinearGradient(){return {addColorStop(){}};}
  },{get(target,k){
    if(k in target)return target[k];
    return (...args)=>{
      if(k==="fillText")labels.push(String(args.shift()));
      assert(args.every(n=>typeof n!=="number"||Number.isFinite(n)),model.id+" "+String(k));
    };
  }});
  const instrument=createGADisplay(canvas,model,panel);
  const state={power:0,gear:0,flaps:0,spoilers:0,ailerons:0,elevators:0,rudder:0,trim:0,mast:0,pitch:0};
  const neutral=instrument.key(state);
  function paint(s,sys){
    labels=[];
    instrument.draw(s,sys);
    assert.equal(depth,0);
    assert(labels.length&&!/undefined|NaN/.test(labels.join()),model.id);
    return labels;
  }
  paint(state,false);
  Object.assign(state,{power:model.engines ? .76 : 0,ailerons:-1,rudder:1,elevators:-.5,gear:1,mast:1});
  assert.notEqual(instrument.key(state),neutral);
  const active=paint(state,false);
  const status=paint(state,true);
  if(gaHasSystems(panel.kind)&&panel.kind!=="pfd")assert(status.includes("FLIGHT CONTROLS"));
  if(model.id==="xcub"&&panel.kind==="pfd")assert(status.includes("FLIGHT CONTROLS"));
  if(model.id==="rv14"&&panel.kind==="pfd")assert(active.includes("CHT")&&active.includes("76%"));
  if(model.id==="as33me"&&panel.kind==="electric")assert(active.includes("STOWED"));
  if(panel.kind==="dial")assert(active.includes("76%"));
  if(panel.kind==="vario")assert(active.includes("0.0"));
}
