// Run with node tools/check_reverse559.cjs path/to/three.js [ids...]
const assert=require("node:assert/strict"),fs=require("node:fs");
const {load,makeRig,THREE,flight}=require("./check_flight_motion.cjs");
const V=a=>new THREE.Vector3(...a);
const names={a321:"a321_gear",a319n:"a319neo",a320n:"a320neo",a321n:"a321neo"};
function audit(k){
 const m=load('models/'+k+'.json');
 assert.equal(m.meta.rev559,true);
 const {pivotById:n,articulation,applyDeploy,airplane}=makeRig(THREE,flight,k,m);
 const joints=m.surfaces.filter(s=>s.channel==='reverse');
 const blob=fs.readFileSync('models/glb/'+(names[k]||k)+'.glb');
 const offset=20+blob.readUInt32LE(12),d=JSON.parse(blob.toString('utf8',20,offset));
 const fan=m.surfaces.find(s=>s.rpm&&d.nodes.some(n=>n.name===s.id&&n.translation));
 const mounted={an124:'Loading attitude',an225:'kneel-engine'}[k];
 const mount=mounted?V(d.nodes.find(n=>n.name===mounted).translation):V([0,0,0]);
 const scale=V(d.nodes.find(n=>n.name===fan.id).translation).add(mount).length()/V(fan.pv).length();
 const anim=d.animations[0],tracks=new Map();
 function data(i){
  const a=d.accessors[i],v=d.bufferViews[a.bufferView];
  assert.equal(a.componentType,5126);
  const cols={SCALAR:1,VEC3:3,VEC4:4}[a.type];
  const start=offset+8+(v.byteOffset||0)+(a.byteOffset||0);
  return Array.from({length:a.count},(_,r)=>Array.from({length:cols},(_,j)=>
     blob.readFloatLE(start+r*(v.byteStride||cols*4)+4*j)));
 }
 for(const c of anim.channels){
  const {node,path}=c.target,name=d.nodes[node].name;
  if(!joints.some(s=>s.id===name||name===s.id+".001")&&!(k==="an225"&&name.startsWith('Sliding livery')))continue;
  const a=anim.samplers[c.sampler];
  const values=data(a.output),times=data(a.input).map(x=>x[0]);
  tracks.set(name+path,{values,times});
 }
 let frames=0,err=0,dl=0,swings=0;
 const set=t=>{
  articulation.reverse.now=t;
  applyDeploy();
  airplane.position.set(0,0,0);
  airplane.updateMatrixWorld(true);
 };
 const driver=joints.find(s=>s.travel&&!s.angle)||joints.find(s=>!s.tether);
 const D=tracks.get(k==="an225"?driver.id+".001translation":driver.id+(driver.travel?"translation":"rotation"));
 assert(D,k+' missing drive');
 const base=Object.fromEntries(joints.map(s=>[s.id,d.nodes.find(a=>a.name===s.id)]));
 for(let i=0;i<D.values.length;i++){
  const u=D.values[i],time=D.times[i];
  const t=k==="an225"?(u[0]-D.values[0][0])/(scale*driver.e[0].slide[0]):driver.travel?(u[0]-D.values[0][0])/(scale*driver.travel[0]):
   2*Math.atan2(Math.hypot(...u.slice(0,3)),Math.abs(u[3]))/Math.abs(driver.angle);
  assert(t>=-1e-5&&t<1.00001,k+' position '+t);
  set(Math.max(0,Math.min(1,t)));
  for(const s of joints){
   if(k==="an225"&&s.e[0].slide){
    // Original paint and metal are independently translated children.
    const children=base[s.id].children;
    assert.equal(children.length,s.e.length);
    for(const [j,index] of children.entries()){
      const obj=d.nodes[index],track=tracks.get(obj.name+'translation');
      assert(track&&Math.abs(track.times[i]-time)<.00001);
      const shift=V(track.values[i]).sub(V(track.values[0]));
      const error=shift.distanceTo(V(s.e[j].slide).multiplyScalar(scale*t));
      assert(error<.00005,k+' '+obj.name+' mismatched sleeve');
      err=Math.max(err,error);
    }
    continue;
   }
   const ob=n[s.id],g=base[s.id];
   const at=(prop,fallback)=>{
    const c=tracks.get(s.id+prop);
    if(!c)return g[prop]||fallback;
    if(c.values.length===1)return c.values[0];
    const j=c.times===D.times||c.times[i]===time?i:c.times.findIndex(x=>Math.abs(x-time)<.00001);
    assert(j>=0,k+' time '+time+' '+s.id);
    return c.values[j];
   };
   const delta=V(at("translation",[0,0,0])).sub(V(tracks.get(s.id+"translation")?.values[0]||g.translation||[0,0,0]));
   const position=ob.position.clone().sub(V(s.pv)).multiplyScalar(scale);
   if(s.parent)position.addScaledVector(V(m.surfaces.find(x=>x.id===s.parent).pv),scale);
   const q=new THREE.Quaternion(...at("rotation",[0,0,0,1])).normalize();
   const e=Math.max(q.angleTo(ob.quaternion),position.distanceTo(delta),V(at('scale',[1,1,1])).distanceTo(ob.scale));
   assert(e<.00005,k+' '+s.id+' err '+e+' time '+time+' t '+t);
   err=Math.max(err,e);
  }
  frames++;
 }
 for(let i=0;i<=400;i++){
  const t=1-Math.abs(1-i/200);
  set(t);
  for(const s of joints){
   const ob=n[s.id];
   if(s.tether){
    const [parent,,l]=s.tether;
    const a=V(s.pv).sub(n[parent].userData.base).applyMatrix4(n[parent].matrixWorld);
    const b=s.fixedEnd?V(s.fixedEnd):V(s.pv).add(V([l,0,0]));
    assert(a.distanceTo(ob.position)<1e-6);
    assert(V([l,0,0]).applyMatrix4(ob.matrixWorld).distanceTo(b)<1e-6);
    if(s.id.startsWith("jack_"))assert(ob.scale.x>=.55&&ob.scale.x<1.9);
    else if(s.fixedEnd)dl=Math.max(dl,Math.abs(a.distanceTo(b)-l)*scale);
   }else if(s.travel){
    assert(ob.position.distanceTo(V(s.pv).addScaledVector(V(s.travel),t))<1e-6);
   }
   if(t===1&&s.angle){
    const fan=m.surfaces.filter(s=>s.rpm).sort((a,b)=>V(s.pv).distanceTo(V(a.pv))-V(s.pv).distanceTo(V(b.pv)))[0];
    const radial=V(s.pv).sub(V(fan.pv));radial.x=0;
    const probe=V([s.id.startsWith("blocker")?-1:1,0,0]).applyQuaternion(ob.quaternion);
    const direction=probe.dot(radial.normalize());
    assert(s.id.startsWith('blocker')?direction<-.7:direction>.45,k+' '+s.id+' '+direction);
    swings++;
   }
  }
 }
 assert(swings>0&&swings===joints.filter(s=>s.angle).length);
 assert(dl<.0002,k+' link stroke '+dl);
 // Write world-space poses for the optional Blender clearance pass.
 if(process.env.REVERSE559_POSES){
   const dir=process.env.REVERSE559_POSES, poses={};
   const fields=['reverse','engine_access','slats','flaps','fan_cowl'];
   const parts=m.surfaces.filter(s=>fields.includes(s.channel));
   for(let i=0;i<=20;i++){
     for(const key of fields)if(articulation[key])articulation[key].now=i/20;
     set(i/20);
     for(const s of parts){
       const node=n[s.id],base=node.userData.base;
       const matrix=node.matrixWorld.clone().multiply(new THREE.Matrix4().makeTranslation(-base.x,-base.y,-base.z));
       (poses[s.id] ||= []).push(matrix.toArray());
     }
   }
   fs.mkdirSync(dir,{recursive:true});
   fs.writeFileSync(require('node:path').join(dir,k+'-mat.json'),JSON.stringify(poses));
 }
 console.log(k,joints.length,frames,err.toExponential(2),'max rod change (mm)',(dl*1000).toFixed(4));
}
assert(process.argv.length>3,'Specify one or more v559 model IDs');
for(const k of process.argv.slice(3))audit(k);
