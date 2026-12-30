// node tools/check_yaw_kit.cjs <three r128> [model ids...]
const {THREE,flight,makeRig,load}=require('./check_flight_motion.cjs');
const fs=require('node:fs'),assert=require('node:assert/strict');
const canvas={createElement:()=>({getContext:()=>({fillRect(){},fillText(){}})})};
const station=Function('THREE','document',fs.readFileSync('js/rudder-station.js','utf8')+';return makeRudderStation')(THREE,canvas);
const drag=Function('THREE',fs.readFileSync('js/cockpit-drag.js','utf8')+';return CockpitDrag')(THREE);
const kit=load("models/yaw-kit.json"), catalog=load('tools/yaw_catalog.json');
const ids=process.argv.slice(3);
let count=0, poses=0, failures=0;
for(const {id} of load("data/fleet.json").aircraft){
  if(ids.length&&!ids.includes(id))continue;
  const entry=kit[id],model=load('models/'+id+'.json');
  assert.equal(!entry,catalog.none.includes(id),id);
  if(!entry){
    assert(!model.controls.some(c=>/^yaw_?trim$/.test(c.id)),id);
    continue;
  }
  const key=entry.key;
  flight.installYaw(model,entry);
  const {articulation,pivotById,applyDeploy}=makeRig(THREE,flight,id,model);
  const c=articulation[key];
  assert(c&&c.min===-1&&c.max===1,id+' range');
  const view=model.meta.equipmentViews.find(v=>v.control===key);
  const pv=pivotById[view.hinge];
  const origin=new THREE.Vector3(...view.reference[13]).sub(pv.userData.base);
  const root=new THREE.Group(),pool=[];
  const ctrl=station(entry,root,pool);
  const ray=new THREE.Raycaster(),eye=new THREE.Vector3(...ctrl.view.eye);
  ray.set(eye,new THREE.Vector3(...ctrl.view.target).sub(eye).normalize());
  const cabin=load('models/interiors/'+id+'.json');
  const material=new THREE.MeshBasicMaterial({side:THREE.DoubleSide});
  // Include actual cabin solids in the picking test, not only the handle.
  for(const m of cabin.meshes){
    const q=Buffer.from(m.q,'base64'), xyz=new Float32Array(q.length/2);
    for(let j=0;j<xyz.length;j++)xyz[j]=m.qo[j%3]+m.qs[j%3]*q.readUInt16LE(j*2);
    const geo=new THREE.BufferGeometry();
    geo.setAttribute('position',new THREE.BufferAttribute(xyz,3));
    geo.setIndex(new THREE.BufferAttribute(new Uint16Array(Uint8Array.from(Buffer.from(m.i,'base64')).buffer),1));
    for(const z of m.repeatZ||[0]){
      const mesh=new THREE.Mesh(geo,material);
      mesh.name=m.name;mesh.position.z=z;mesh.updateMatrixWorld();pool.push(mesh);
    }
  }
  const fail=(...args)=>{failures++;console.error(id,...args);};
  for(const u of [0,-1,-.5,0,.25,.75,1,0]){
    ctrl.update(c.now);root.updateMatrixWorld(true);
    const hit=ray.intersectObjects(pool,false)[0];
    if(hit?.object.userData.action!==key){fail('occluded',hit?.object.name);break;}
    const move=drag.start(hit,null,390,844,k=>[c.now,-1,1]);
    move.change((u-c.now)*390*.21,0,(k,v)=>{assert.equal(k,key);c.now=v;});
    assert(Math.abs(c.now-u)<1e-6,id);
    applyDeploy();
    const dz=origin.clone().applyQuaternion(pv.quaternion).z-origin.z;
    if(u ? dz*u*(model.meta.yawBias?1:-1)<=0 : Math.abs(dz)>1e-5)fail('direction',u,dz);
    poses++;
  }
  count++;
}
console.log({count,poses,failures});assert.equal(failures,0);
