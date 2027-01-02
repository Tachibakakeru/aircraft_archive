// node tools/check_power578.cjs <three.js> [aircraft...] > audit.csv
const fs=require("node:fs"),THREE=require(process.argv[2]);
const {flight}=require("./check_flight_motion.cjs");
const {viewerBuilder}=require("./check_takeoff.cjs");
const read=f=>JSON.parse(fs.readFileSync(f));
const source=fs.readFileSync("js/viewer.js","utf8");
const build=viewerBuilder(source),kit=read("models/yaw-kit.json"),args=process.argv.slice(3);
let errors=0;
console.log("id,rotors,coverJoints,reverseJoints,startWithOpenCover,stuckRotors,stuckCovers,stuckReverse,reverseOverlap,restoreError");
for(const {id} of read("data/fleet.json").aircraft){
  if(args.length&&!args.includes(id))continue;
  const model=read("models/"+id+".json");flight.installYaw(model,kit[id]);
  const r=build(THREE,flight,id,model,read("data/"+id+".json").parts);
  const {articulation:a,engineRotors:rotors,pivotById:p,setChannel:set,setEngineSpeed:speed,manualFrame:frame}=r;
  const joints=key=>Object.values(p).filter(n=>n.userData.channel===key);
  const capture=key=>joints(key).map(n=>{
    n.updateMatrix();
    return [n,...n.children].map(c=>{c.updateMatrix();return c.matrix.elements.slice()}).flat();
  });
  const frozen=(prev,key)=>capture(key).filter((m,i)=>m.every((v,j)=>Math.abs(v-prev[i][j])<1e-7)).length;
  const frames=n=>{for(let i=0;i<n;i++)frame()};
  let early=0,stuck=0,stuckC=0,stuckR=0,overlap=0,restore=0;
  const covers=["fan_cowl","engine_access"].filter(key=>a[key]);
  speed(100);frames(3);
  for(const rotor of rotors){
    const old=rotor.phase;frame();
    // An autorotating gyroplane rotor is not driven by the manual throttle.
    if(model.meta.gyroplane&&rotor.id==="autorotor"){
      if(old!==rotor.phase)stuck++;
    }else if(old===rotor.phase||!Number.isFinite(rotor.phase))stuck++;
  }
  speed(0);frames(2);
  for(const key of covers){
    const rest=capture(key);
    speed(65);frame();
    set(key,1);frames(125);
    stuckC+=frozen(rest,key);
    const held=rotors.map(x=>x.phase);frame();
    if(rotors.some((x,j)=>x.phase!==held[j]))early++;
    speed(80);
    const old=rotors.map(x=>x.phase);
    for(let i=0;i<135;i++){
      frame();
      if(a[key].now>.001&&rotors.some((x,j)=>x.phase!==old[j]))early++;
    }
    if(rotors.every((x,j)=>x.phase===old[j]))stuck++;
    if(a[key].now||frozen(rest,key)!==rest.length)restore++;
    speed(0);frame();
  }
  if(a.reverse){
    const rest=capture("reverse");
    speed(100);set("reverse",1);frames(260);
    stuckR=frozen(rest,"reverse");
    if(a.reverse.now!==1)restore++;
    speed(0);set("reverse",0);
    if(covers.length)set(covers[0],1);
    for(let i=0;i<235;i++){
      frame();
      if(a.reverse.now>0&&covers.some(x=>a[x].now>0))overlap++;
    }
    if(a.reverse.now||frozen(rest,"reverse")!==rest.length)restore++;
    for(const key of covers)set(key,0);
    frames(140);
  }
  if(early||stuck||stuckC||stuckR||overlap||restore)errors++;
  console.log([id,rotors.length,covers.reduce((n,key)=>n+joints(key).length,0),joints("reverse").length,early,stuck,stuckC,stuckR,overlap,restore].join(","));
}
if(errors)process.exitCode=1;
