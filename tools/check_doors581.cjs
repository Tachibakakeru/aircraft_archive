// node tools/check_doors581.cjs <three.js> [ids...] > report.jsonl
// Door group sweep in the actual viewer. Bounds flag possible problems for visual review.
const fs=require("node:fs"),THREE=require(process.argv[2]);
const {flight}=require("./check_flight_motion.cjs");
const {viewerBuilder}=require("./check_takeoff.cjs");
const read=f=>JSON.parse(fs.readFileSync(f));
const source=fs.readFileSync("js/viewer.js","utf8");
const build=viewerBuilder(source),kit=read("models/yaw-kit.json"),args=process.argv.slice(3);

for (const {id} of read("data/fleet.json").aircraft) {
 if(args.length&&!args.includes(id))continue;
 const m=read("models/"+id+".json"); flight.installYaw(m,kit[id]);
 const {airplane,articulation:a,pivotById:p,applyDeploy:apply}=build(THREE,flight,id,m,read("data/"+id+".json").parts);
 const keys=Object.keys(a).filter(k=>/door|stair|cargo|hatch|ramp|canopy|entry|lower_hold|swingtail/.test(k));
 const out={id,keys,parts:[]};
 const pose=(k,v)=>{a[k].now=v;apply();airplane.updateMatrixWorld(true)};
 const xyz=new THREE.Vector3(),tmp=new THREE.Vector3();
 function dims(meshes){
  const box=new THREE.Box3();
  for(const mesh of meshes){
   const pos=mesh.geometry.attributes.position;
   for(let j=0;j<pos.count;j++) box.expandByPoint(tmp.fromBufferAttribute(pos,j).applyMatrix4(mesh.matrixWorld));
  }
  if(box.isEmpty())throw Error(id);
  return [...box.getCenter(xyz).toArray(),...box.getSize(xyz).toArray(),box.min.y];
 }
 for(const k of keys){
  const groups=Object.entries(p).filter(([n,o])=>o.userData.channel===k).map(([name,o])=>({name,meshes:o.children.filter(c=>c.isMesh),path:[]})).filter(g=>g.meshes.length);
  const samples=Array.from({length:21},(_,i)=>i/20);
  if(m.controls?.find(c=>c.id===k)?.min<0)samples.push(...samples.slice(1).map(v=>-v));
  samples.push(0);
  for(const v of samples){
   pose(k,v);
   for(const g of groups)g.path.push(dims(g.meshes));
  }
  for(const {name,path} of groups){
   const first=path[0],last=path[20],delta=pt=>Math.max(...pt.map((v,i)=>Math.abs(v-first[i])));
   if(!path.flat().every(Number.isFinite)||delta(path.at(-1))>1e-6)throw Error(id+name);
   out.parts.push([k,name,...first.slice(0,6),...last.slice(0,3),Math.min(...path.map(x=>x[6])),Math.max(...path.map(delta)),first[6]].map(v=>typeof v==="number"?+v.toFixed(5):v));
  }
 }
 console.log(JSON.stringify(out));
}
