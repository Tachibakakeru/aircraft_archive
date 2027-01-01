// Run from repository root with Three r128. Both export and collision
// checks use viewer.js, including the actual sign, linkage and stop logic.
const {load,makeRig,THREE,flight}=require("./check_flight_motion.cjs");
const fs=require("node:fs"),path=require("node:path");
const folder=process.argv[3];
fs.mkdirSync(folder,{recursive:true});
const ids=process.argv.slice(4);
function poses(id){
 const m=load("models/"+id+".json");
 const {airplane,articulation:ctrl,pivotById:piv,applyDeploy}=makeRig(THREE,flight,id,m);
 const outer=[];
 function set(state){
   for(const ch in ctrl)ctrl[ch].now=state[ch]||0;
   applyDeploy();
   // The fixed shell shares the MAX 10 oleo displacement.
   airplane.position.set(0,0,0);
   airplane.updateMatrixWorld(true);
 }
 const xform=(matrix,pv)=>matrix.clone().multiply(new THREE.Matrix4().makeTranslation(...pv.map(a=>-a))).elements.slice(0,15);
 function sample(q){
   set(q);
   const rows={};
   for(const s of m.surfaces){
     const n=piv[s.id];
     if(!n.visible){rows[s.id]=null;continue;}
     if(s.rpm&&q.spin)n.quaternion.setFromAxisAngle(n.userData.axis,q.spin*2*Math.PI*Math.sign(s.rpm));
     if(s.rpm&&!q.spin)n.quaternion.identity();
     n.updateWorldMatrix(true,false);
     const el=xform(n.matrixWorld,s.pv);
     if(!el.every(Number.isFinite))throw new Error(id+s.id);
     if(el.some((v,i)=>Math.abs(v-(i%5===0?1:0))>1e-7) || (q[s.channel]&&s.e.some(e=>e.slide))) rows[s.id]=el;
   }
   outer.push([q,rows]);
 }

 sample({});
 const N=Number(process.env.STEPS || 10);
 for(let i=1;i<=N;i++){
   const t=i/N;
   if(ctrl.flaps)sample({flaps:t});
   if(ctrl.slats)sample({slats:t});
   if(ctrl.reverse&&m.meta.highlift572&&m.surfaces.some(s=>s.id==='seal_krueger_R')){
     sample({slats:t,reverse:1});
     sample({slats:1,reverse:t,flaps:1});
   }
   if(ctrl.slats&&ctrl.flaps)sample({slats:t,flaps:t});
 }
 if(ctrl.slats||ctrl.flaps)for(const t of [.25,.5,.75,1])for(const a of [-1,1]){
   sample({flaps:t,slats:1,spoilers:1,ailerons:a});
 }
 fs.writeFileSync(path.join(folder,id+".json"),JSON.stringify({outer,inner:[]}));
}
for(const k of ids.length?ids:load("data/fleet.json").aircraft.map(a=>a.id))poses(k.id||k);
