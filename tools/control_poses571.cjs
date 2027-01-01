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
 const channels=["ailerons","elevons","elevators","spoilers","flaps"];
 const N=Number(process.env.STEPS || 10);
 for(const c of channels)if(ctrl[c]){
    const low=m.controls.find(q=>q.id===c)?.min??0;
    for(let i=low<0?-N:0;i<=N;i++)if(i)sample({[c]:i/N});
 }
 for(const f of [0,.5,1])for(const a of [-1,1])for(const sp of [0,1]){
   sample({ailerons:a,flaps:f,spoilers:sp,slats:f,elevators:a,trim:a});
   sample({ailerons:a,flaps:f,spoilers:sp,slats:f,elevators:a,trim:-a});
 }
 fs.writeFileSync(path.join(folder,id+".json"),JSON.stringify({outer,inner:[]}));
}
for(const k of ids.length?ids:load("data/fleet.json").aircraft.map(a=>a.id))poses(k.id||k);
