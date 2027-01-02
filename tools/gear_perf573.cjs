// node tools/gear_perf573.cjs <three.js> [aircraft IDs]. CPU-only. Baseline from local v572 backups.
const {load,THREE,flight}=require("./check_flight_motion.cjs");
const ids=process.argv.slice(3);
const makeRig=require('./check_takeoff.cjs').viewerBuilder(require('node:fs').readFileSync('js/viewer.js','utf8'));
const kit=load('models/yaw-kit.json');
function build(id,old){
  const m=load((old?'models_src/gear573/old/':'models/')+id+'.json');
  flight.installYaw(m,kit[id]);
  return makeRig(THREE,flight,id,m,load('data/'+id+'.json').parts);
}
function profile(id){
  const pair=[build(id,true),build(id,false)];
  const rows=pair.map(r=>{
    let meshes=0,tris=0;
    r.airplane.traverse(n=>{if(n.isMesh&&n.geometry.index){meshes++;tris+=n.geometry.index.count/3}});
    return {meshes,tris,dt:[]};
  });
  if(!rows[0].meshes || !rows[1].meshes)throw Error(id);
  for(let i=0;i<620;i++)for(const j of i%2?[0,1]:[1,0]){
    const r=pair[j];
    const t=performance.now();
    r.articulation.gear.now=Math.abs((i%200)-100)/100;
    r.applyDeploy();
    r.airplane.updateMatrixWorld(true);
    if(i>=120)rows[j].dt.push(performance.now()-t);
  }
  console.log([id,...rows.flatMap(r=>[r.meshes,r.tris,r.dt.sort((a,b)=>a-b)[474].toFixed(4)])].join(','));
}
console.log('id,old_meshes,old_triangles,old_p95_ms,new_meshes,new_triangles,new_p95_ms');
for(const k of ids)profile(k);
