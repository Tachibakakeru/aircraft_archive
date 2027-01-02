// node tools/check_runway_roll.cjs <three.js> [model IDs...]
const fs=require("node:fs"), THREE=require(process.argv[2]||"three");
const {flight}=require("./check_flight_motion.cjs");
const {viewerBuilder}=require("./check_takeoff.cjs");
const read=p=>JSON.parse(fs.readFileSync(p));
const build=viewerBuilder(fs.readFileSync("js/viewer.js","utf8"));
const kit=read("models/yaw-kit.json");
const pick=process.argv.slice(3);
const report=[];
for(const {id} of read("data/fleet.json").aircraft){
  if(pick.length&&!pick.includes(id))continue;
  const model=read("models/"+id+".json");
  flight.installYaw(model,kit[id]);
  const r=build(THREE,flight,id,model,read("data/"+id+".json").parts);
  const wheels=Object.values(r.pivotById).filter(p=>p.userData.channel==="wheels");
  const steer=Object.values(r.pivotById).filter(p=>p.userData.channel==="steer");
  let failed=0,still=0,off=0,slip=0,restore=0,low=0;
  for(const dir of [-1,1]){
    if(!r.articulation.steer)break;
    r.articulation.steer.now=dir;
    r.applyDeploy();
    for(const p of steer){
      if(Math.abs(p.quaternion.y)<1e-5)failed++;
    }
  }
  if(r.articulation.steer)r.articulation.steer.now=0;
  if(r.articulation.wheels)r.articulation.wheels.now=.37;
  r.applyDeploy();
  const saved=wheels.map(p=>p.quaternion.clone());
  const tyres=wheels.map(p=>{
    let min=Infinity;
    p.traverse(c=>{
      if(!c.isMesh)return;
      c.geometry.computeBoundingSphere();
      const a=c.geometry.attributes.position.array;
      for(let i=1;i<a.length;i+=3)min=Math.min(min,a[i]);
    });
    if(!Number.isFinite(min)||p.userData.base.y<=0)throw Error(id+" missing tyre or invalid radius");
    return {min,radius:p.userData.base.y};
  });
  if(!r.btnTakeoff.click) throw Error(id+" missing takeoff");
  r.btnTakeoff.click();
  r.frame(r.preflight);
  const start=r.airplane.position.x;
  for(const t of [.45,1.2,2.7,4.4]){
    r.frame(r.preflight+t);
    if(!wheels.length)continue;
    const distance=model.meta.rotorcraft ? 0 : r.airplane.position.x-start;
    let floor=Infinity;
    for(let i=0;i<wheels.length;i++){
      const {min,radius}=tyres[i],p=wheels[i];
      // Confirm suspended wheels independently of the viewer threshold.
      const touching=!((id==="ask21"||id==="ask21b")&&p===r.pivotById.tailwheel ||
        id==="arcus"&&p===r.pivotById.nosewheel);
      if(touching ? Math.abs(min)>.002 : min<.5)throw Error(id+" unexpected tyre contact "+min);
      if(!touching&&t===.45)off++;
      const angle=touching?-distance/radius:0;
      if(t===.45&&angle&&Math.abs(p.quaternion.z)<1e-7)still++;
      const target=new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,0,1),angle);
      if(p.quaternion.angleTo(target)>1e-4)slip++;
      if(!model.meta.rotorcraft){
        p.updateWorldMatrix(true,true);
        p.traverse(c=>{
          if(!c.isMesh)return;
          const a=c.geometry.attributes.position.array,v=new THREE.Vector3();
          for(let j=0;j<a.length;j+=3)floor=Math.min(floor,v.fromArray(a,j).applyMatrix4(c.matrixWorld).y);
        });
      }
    }
    if(!model.meta.rotorcraft&&Math.abs(floor+.039)>.0001)low++;
  }
  // Gear animation must not snap the axles back to their bind pose.
  r.frame(r.preflight+6);
  const release=wheels.map(p=>p.quaternion.clone());
  for(const t of [6.4,7.2,8.8]){
    r.frame(r.preflight+t);
    if(wheels.some((p,i)=>p.quaternion.angleTo(release[i])>1e-5))throw Error(id+" wheel reset in flight");
  }
  r.stopTakeoff();
  restore=wheels.filter((p,i)=>p.quaternion.angleTo(saved[i])>1e-5).length;
  report.push({id,w:wheels.length,steer:steer.length,failed,off,still,slip,low,restore});
}
console.log("id,wheels,steer,steerFailures,suspended,stopped,slipSamples,groundFailures,restoreFailures");
for(const row of report)console.log(Object.values(row).join(","));
if(report.some(x=>x.failed||x.slip||x.low||x.restore))process.exitCode=1;
