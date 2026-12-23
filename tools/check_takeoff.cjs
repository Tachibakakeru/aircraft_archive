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
  "const scene=new THREE.Scene(),liveryTex=null; let takeoff={flaps:0};",
  block("const airplane = new THREE.Group();","/* ── 時段場景"),
  block("const smooth = n =>","function syncTakeoffText"),
  "return {airplane, support, smooth, articulation, applyDeploy, pivotById,engineRotors};"
].join("\n"));
let count=0, wheels=0, reversers=0;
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
  if (!fs.existsSync(path) || ["ask21","heli"].includes(id)) continue;
  const model=JSON.parse(fs.readFileSync(path));
  const {airplane,support,smooth,articulation,applyDeploy,pivotById,engineRotors}=build(THREE,id,model,JSON.parse(fs.readFileSync("data/"+id+".json")).parts);
  if(articulation.reverse) checkReverse(id,articulation.reverse,pivotById,applyDeploy,engineRotors);
  const axles=Object.values(pivotById).filter(p=>p.userData.channel==="wheels");
  const main=model.meta.fixedGear ? axles.filter(a=>a!==pivotById.wheel_N) : axles.filter(a=>a.userData.base.x<2);
  if (model.meta.fixedGear){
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
    const t=4+i/36, angle=.15*smooth((t-4.5)/2.3), stow=smooth((t-7)/1.7);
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
