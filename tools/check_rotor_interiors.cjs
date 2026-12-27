// node tools/check_rotor_interiors.cjs <Three.js r128 CommonJS path>
const assert = require("node:assert/strict");
const fs = require("node:fs");
const THREE = require(process.argv[2] || "three");
const source = fs.readFileSync("js/executive.js", "utf8");
const start = source.indexOf("function poseRotorJoint(");
assert(start !== -1);
const pose = Function("return " + source.slice(start, source.indexOf("function executiveScreen",start)))();
const read = file=>JSON.parse(fs.readFileSync(file,"utf8"));
const X = new THREE.Vector3(1,0,0);
let models=0,rotations=0,samples=0,doors=0;
for(const file of fs.readdirSync("models/interiors").filter(f=>f.endsWith(".json"))){
  const model=read("models/interiors/"+file);
  if(!model.rotor)continue;
  models++;
  const id=model.id,ext=read("models/"+file);
  assert.equal(read("data/"+file).interior,"rotor");
  const channels=new Set(model.rig.map(j=>j.channel));
  for(const c of ["yaw","collective","ailerons","light","display"])assert(channels.has(c),id+" "+c);
  assert(channels.has("crew_door")||channels.has("cabin_doors"));
  const synced=new Set(["yaw","collective","crew_door","cabin_doors"]);
  for(const ch of channels){
    if(!synced.has(ch))continue;
    const control=ext.controls.find(c=>c.id===ch);
    assert(control&&control.min===(ch==="yaw"?-1:0)&&control.max===1,id+" "+ch);
  }
  assert.equal(model.views.length,model.labels.length);
  for(let i=0;i<3;i++)
    assert.equal(new Set(model.labels.map(t=>t[i])).size,model.views.length,id+" duplicate camera");
  for(const j of model.rig){
    const node=new THREE.Group(), axis=new THREE.Vector3(...j.ax).normalize();
    node.position.fromArray(j.pv);
    assert(axis.length()>.99 || j.angle===0);
    const dual=j.channel==="ailerons",signed=dual||j.channel==="yaw";
    if(dual)assert(j.pitch||j.slide);
    if(j.channel==="crew_door"||j.channel==="cabin_doors")doors++;
    rotations++;
    // Independent reference: pitch * hinge, in cockpit axes. Check midway
    // as well as at endpoints; reversed cyclic/pedal travel is meaningful.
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
console.log({models,rotations,doors,samples});
