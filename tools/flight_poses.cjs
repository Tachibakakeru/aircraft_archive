// Run from repository root with Three r128. Both export and collision
// checks use viewer.js, including the actual sign, linkage and stop logic.
const {load,makeRig,THREE,flight}=require("./check_flight_motion.cjs");
const fs=require("node:fs"),path=require("node:path");
const folder=process.argv[3];
fs.mkdirSync(folder,{recursive:true});
const piperSweep=process.argv.includes("--piper-sweep");
const extended=process.argv.includes("--transport-sweep");
const cjSweep=process.argv.includes("--cj-sweep");
const ids=process.argv.slice(4).filter(id=>!["--piper-sweep","--cj-sweep","--transport-sweep"].includes(id));
const signed=new Set(["ailerons","elevators","elevons","rudder","trim","pitchtrim","yawtrim","yaw_trim","rolltrim","roll_trim","ail_trim"]);
// Same power demand and spool response in the two EMB-203 animation clips.
// The pitch lever represents blade pitch, not a simulated CSU.
function ipanemaDrive(cab){
 const drive=Function(fs.readFileSync("js/thrust.js","utf8")+";return ThrustQuadrant")();
 let rpm=0;
 const q=drive.create(cab.thrust,{},()=>rpm,(channel,v)=>{rpm=v;});
 const tracks={power:[],rpm:[],pitch:[],mixture:[],crew_door:[]};
 for(let f=1;f<=181;f++){
   const sweep=(a,b,c,d)=>Math.max(0,Math.min(1,(f-a)/(b-a),(d-f)/(d-c)));
   q.command("power",sweep(6,42,72,100));
   q.tick(1/30);
   tracks.power.push(q.status().lever);
   tracks.rpm.push(rpm);
   tracks.pitch.push(sweep(36,54,62,84));
   tracks.mixture.push(sweep(115,128,137,159));
   tracks.crew_door.push(sweep(135,153,163,181));
 }
 return tracks;
}
function poses(id){
 const m=load("models/"+id+".json"),cab=load("models/interiors/"+id+".json");
 const {airplane,articulation:ctrl,pivotById:piv,applyDeploy}=makeRig(THREE,flight,id,m);
 const signs=flight.surfaceSigns(m);
 const unchanged=JSON.stringify(cab.rig);
 flight.cockpitAxes(cab);
 const outer=[],inner=[],demo={},moves={};

 const vec=a=>new THREE.Vector3(...a);
 function set(state){
   for(const ch in ctrl)ctrl[ch].now=state[ch]||0;
   applyDeploy();
   // The fixed shell shares the MAX 10 oleo displacement.
   airplane.position.set(0,0,0);
   airplane.updateMatrixWorld(true);
 }
 const samples=[.1,.25,.4,.5,.6,.75,.9,1];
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
 if(ctrl.yaw_trim){
   for(const pedal of [-1,-.5,0,.5,1])
     for(let i=-10;i<=10;i++)sample({rudder:pedal,yaw_trim:i/10});
 }
 if(extended){
   for(let i=0;i<=100;i++){
     const t=i/100;
     for(const u of [t,1-t]){
       sample({flaps:t,slats:u,spoilers:u,gear:t,steer:2*u-1,ailerons:2*u-1,trim:2*u-1,
         elevators:2*t-1,rudder:2*u-1,fan_cowl:t,reverse:u,cargo_fwd:t,cargo_aft:u,cabin_doors:t,main_cargo:u,spin:u});
       sample({gear:t,steer:1-2*u,slats:t,flaps:u,spoilers:1-t,ailerons:t===u?0:(u<t?1:-1)});
     }
   }
 }
 if(cjSweep && /^cj[1-4]$/.test(id)){
   for(let i=0;i<=100;i++){
     const t=i/100;
     for(const [u,direction] of [[t,1],[1-t,-1]]){
       sample({flaps:t,spoilers:u,lift_dump:t,gear:t,steer:2*u-1,ailerons:2*u-1,trim:2*u-1,
         elevators:2*t-1,rudder:2*u-1,fan_cowl:t,attenuator:u,cargo_aft:u,cabin_doors:t,spin:u});
       sample({gear:t,steer:direction,flaps:u,spoilers:1-t,lift_dump:u});
     }
   }
 }
 if(piperSweep && ["warrior2","dakota","arrow3"].includes(id)){
   // Run the two mechanisms together. The end stops alone miss mid-stroke contacts.
   for(let i=0;i<=100;i++){
     const t=i/100;
     sample({flaps:t,ailerons:2*t-1,gear:t,steer:0,engine_access:t,cabin_doors:t,
       cargo_aft:t,pitch:t,spin:.37,trim:t*2-1,elevators:1-t*2,rudder:t*2-1});
     // Reverse the differential roll and sweep stab and anti-servo tab
     // towards the same stop while the prop and nose fork move.
     sample({flaps:t,ailerons:1-2*t,gear:1-t,steer:2*t-1,engine_access:1-t,
       cabin_doors:t,cargo_aft:1-t,pitch:1-t,spin:t,trim:2*t-1,elevators:2*t-1,rudder:1-2*t});
     if(ctrl.pitch)for(const pitch of [.25,.5,.75,1])sample({spin:t,pitch});
     if(ctrl.gear)for(const steer of [-1,1])sample({gear:t,steer});
   }
 }
 for(const [ch,c] of Object.entries(ctrl)){
   for(const t of c.min<0?[...samples.map(t=>-t),...samples]:samples)sample({[ch]:t});
 }
 for(const [f,g] of [["flaps","ailerons"],["flaps","spoilers"],["flaps","slats"],["flaps","gear"],["gear","steer"],["trim","elevators"],["ailerons","elevons"],["fan_cowl","cargo_aft"]]){
   if(ctrl[f]&&ctrl[g])for(const t of [.25,.5,.75,1]){
     sample({[f]:1,[g]:t});if(ctrl[g].min<0)sample({[f]:1,[g]:-t});
     if(f==="flaps"&&g==="slats")sample({[f]:t,[g]:t});
   }
 }
 // Independently stagger neighbouring hold doors and high-lift devices.
 if (/^b7(?:0(?:1b?|2|3c?|4|7)|2(?:1(?:c|qc)?|2[af]|7))$/.test(id)) {
   for (const [a,b] of [["cargo_aft","lower_hold"],["cabin_doors","cargo_main"],
       ["cabin_doors","cargo_fwd"],["cargo_main","cargo_fwd"],["gear","cargo_fwd"],
       ["stairs","cargo_aft"],["fan_cowl","reverse"],["slats","flaps"],["trim","rudder"]]) {
     if (!ctrl[a] || !ctrl[b]) continue;
     for (const t of samples) {
       sample({[a]:t,[b]:1-t});
       sample({[a]:t,[b]:1});
       sample({[a]:1,[b]:t});
     }
   }
 }
 if(m.surfaces.some(s=>s.rpm))for(let i=1;i<=9;i++)sample({spin:i/10});
 const byId=Object.fromEntries(cab.rig.map(j=>[j.id,j]));
 function interior(q){
   const mats={},map={};
   const value=j=>q[j.channel]||0;
   function get(j){
     if(mats[j.id])return mats[j.id];
     const u=value(j),rot=new THREE.Quaternion().setFromAxisAngle(vec(j.ax).normalize(),u*j.angle);
     if(j.pitch)rot.premultiply(new THREE.Quaternion().setFromAxisAngle(vec([1,0,0]),j.pitch*(q.elevators||0)));
     const pos=vec(j.pv),scale=new THREE.Vector3(1,1,1);
     if(j.slide)pos.addScaledVector(vec(j.slide),j.channel==="ailerons"?(q.elevators||0):u);
     if(j.bridgeZ){pos.z+=j.bridgeZ*(q.crane||0);pos.y-=(j.drop||0)*u;scale.y+=(j.payout||0)*u;}
     const parent=byId[j.parent];
     if(parent)pos.sub(vec(parent.pv));
     const mat=new THREE.Matrix4().compose(pos,rot,scale);
     if(parent)mat.premultiply(get(parent));
     return mats[j.id]=mat;
   }
   for(const j of cab.rig){
     const e=xform(get(j),j.pv);
     if(e.some((v,i)=>Math.abs(v-(i%5===0?1:0))>1e-7))map[j.id]=e;
   }
   inner.push([q,map]);
 }
 interior({});
 if(extended || (piperSweep && ["warrior2","dakota","arrow3"].includes(id)) || (cjSweep && /^cj[1-4]$/.test(id))){
   for(let i=0;i<=100;i++){
     const t=i/100;
     for(const u of [t,1-t])interior({...(cjSweep?{spoilers:u,table:u}:{}),...(extended?{main_cargo:t,table:u,spoilers:u,reverse:1-u}:{}),mixture:u,trim:2*u-1,flaps:1-t,pitch:1-t,power:t,
       gear:t,elevators:1-2*t,ailerons:2*u-1,rudder:1-2*t,cabin_doors:u});
   }
 }
 for(const ch of new Set([...cab.rig.map(j=>j.channel),"elevators"])){
   const full=ctrl[ch]?.min<0||["steer","yaw","rudder","elevators","ailerons"].includes(ch);
   for(const u of full?[-1,-.75,-.5,-.25,.25,.5,.75,1]:[.2,.4,.6,.8,1]){
     const q={[ch]:u};if(ch==="reverse"&&cab.thrust?.aft)q.power=-cab.thrust.aft*u;
     interior(q);
   }
 }
 for(const u of [-1,1])for(const t of [-1,1])interior({ailerons:u,elevators:t});
 // Sample paired positive and negative commands for the portable clip.
 const hinges=m.surfaces.filter(s=>signed.has(s.channel)||(id==="cabrig2"&&s.channel==="yaw")||(s.channel==="spoilers"&&
   (ctrl.spoilers?.min<0 || m.meta.rollSpoilersAt || m.meta.rollSpoilerDeadband!=null)));
 for(const s of hinges){demo[s.id]=[];if(s.travel)moves[s.id]=[];}
 for(let frame=0;frame<=120;frame++){
   const phase=Math.floor(frame/30),x=Math.sin(2*Math.PI*(frame%30)/30)/Math.sin(8*Math.PI/15);
   const q={};
   for(const ch of signed)q[ch]=phase===(ch.includes("trim")?3:ch==="rudder"?2:ch==="ailerons"?1:0)?x:0;
   if(id==="cabrig2")q.yaw=q.rudder;
   if(ctrl.spoilers?.min<0)q.spoilers=q.ailerons;
   if(phase===3)q.spoilers=Math.max(0,x);
   q.flaps=phase===1?(m.meta.rollSpoilersAt||0):0;
   set(q);
   for(const s of hinges){
     const n=piv[s.id],a=n.quaternion;
     const v=2*Math.atan2(n.userData.axis.dot(new THREE.Vector3(a.x,a.y,a.z)),a.w);
     if(s.travel)moves[s.id].push(n.position.clone().sub(n.userData.travel.base).toArray());
     demo[s.id].push(Math.abs(v)<1e-9?0:v);
   }
 }
 const dest=path.join(folder,id+".json");
 fs.writeFileSync(dest+".writing",JSON.stringify({outer,inner,signs,demo,moves,drive:id==='emb203'?ipanemaDrive(cab):undefined,axes:JSON.stringify(cab.rig)!==unchanged,link:id==="pc12pro"}));
 fs.renameSync(dest+".writing",dest);
}
for(const id of ids.length?ids:load("data/fleet.json").aircraft.map(a=>a.id))poses(id);
