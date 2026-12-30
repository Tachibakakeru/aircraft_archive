// Sample the web viewer and the actual 3D cockpit parts for Blender.
const {THREE,flight,makeRig,load}=require('./check_flight_motion.cjs');
const fs=require('node:fs'),assert=require('node:assert/strict');
const kit=load('models/yaw-kit.json'), dir=process.argv[3];
const station=Function('THREE','document',fs.readFileSync('js/rudder-station.js','utf8')+';return makeRudderStation')(THREE,{createElement:()=>({getContext:()=>({fillText(){},fillRect(){}})})});
fs.mkdirSync(dir,{recursive:true});
for(const k of (process.argv.length>4?process.argv.slice(4):Object.keys(kit))){
 const entry=kit[k],model=load('models/'+k+'.json');
 flight.installYaw(model,entry);
 const {articulation,pivotById,applyDeploy}=makeRig(THREE,flight,k,model);
 const root=new THREE.Group(), pool=[], ctrl=station(entry,root,pool);
 const plate=root.children[0],grip=plate.children.find(o=>o.isGroup);
 root.updateMatrixWorld(true);
 const shapes=pool.map(o=>({grip:o.parent===grip,
  label:o.material.map!=null,color:o.material.color.getHex(),m:o.matrix.toArray(),
  geometry:o.geometry.uuid}));
 const geom={};
 for(const o of pool){
   const g=o.geometry;if(geom[g.uuid])continue;
   geom[g.uuid]={p:Array.from(g.attributes.position.array),i:Array.from(g.index.array)};
 }
 const poses=[],joints=model.surfaces.filter(s=>s.channel===(entry.mode==='tab'?entry.key:'rudder'));
 assert(joints.length);
 const marker=plate.children.find(o=>o.material?.color.getHex()===0x65ffc2);
 const keys=[[0,0],[12,1],[18,1],[42,-1],[48,-1],[60,0],[66,0]];
 for(let f=0;f<=66;f++){
   const i=Math.max(1,keys.findIndex(([x])=>x>=f)),[x,u]=keys[i-1],[y,v]=keys[i],value=u+(v-u)*(f-x)/(y-x);
   articulation[entry.key].now=value;
   applyDeploy();ctrl.update(value,1/30);root.updateMatrixWorld(true);
   const angles={};
   for(const s of joints){
    const q=pivotById[s.id].quaternion;
    angles[s.id]=2*Math.atan2(new THREE.Vector3(q.x,q.y,q.z).dot(new THREE.Vector3(...s.ax).normalize()),q.w);
   }
   poses.push({value,angles,marker:marker.position.x,grip:grip.quaternion.toArray()});
 }
 assert(Math.abs(poses[12].angles[entry.view.hinge])>.001,k);
 fs.writeFileSync(dir+'/'+k+'.json',JSON.stringify({shapes,geom,poses,plate:plate.matrix.toArray(),grip:grip.position.toArray(),marker:pool.indexOf(marker)}));
}
