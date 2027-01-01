// Write the actual articulated transforms for the 63 retained mechanisms.
// node tools/reverse561.cjs <path to Three r128> [ids...]
const {load,makeRig,THREE,flight}=require("./check_flight_motion.cjs");
const assert=require("node:assert/strict"),fs=require("node:fs");
const run=process.env.SKY_REVERSE_STAGE || "models_src/reverse561";
fs.mkdirSync(run,{recursive:true});
const selected=process.argv.slice(3);
const keys=selected.length?selected:fs.readFileSync("docs/reverse559.csv","utf8").split(/\r?\n/).filter(line=>line.includes(",複查保留,")).map(line=>line.split(",")[0]);
for(const k of keys){
 const m=load((process.env.SKY_REVERSE_STAGE || "models")+"/"+k+".json");
 const {pivotById:p,articulation:c,applyDeploy,airplane}=makeRig(THREE,flight,k,m);
 const channels=["reverse","engine_access","slats","flaps","fan_cowl","spoilers"];
 const surfaces=m.surfaces.filter(s=>channels.includes(s.channel)&&s.e.length);
 const poses={};
 for(let i=0;i<=100;i++){
   for(const key of channels)if(c[key])c[key].now=i/100;
   applyDeploy();
   airplane.position.set(0,0,0);
   airplane.updateMatrixWorld(true);
   for(const s of surfaces){
     if(s.channel!=="reverse"&&i%5)continue;
     const obj=p[s.id],o=obj.userData.base;
     const matrix=obj.matrixWorld.clone().multiply(new THREE.Matrix4().makeTranslation(-o.x,-o.y,-o.z));
     assert(matrix.elements.every(Number.isFinite));
     (poses[s.id]??=[]).push(matrix.toArray());
   }
 }
 assert(surfaces.some(s=>s.channel==="reverse"));
 fs.writeFileSync(run+"/"+k+"-mat.json",JSON.stringify(poses));
 console.log(k,surfaces.length);
}
