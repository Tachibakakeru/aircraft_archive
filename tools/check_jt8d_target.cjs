// node tools/check_jt8d_target.cjs <Three r128 path>
// Exercise the actual viewer's parent transforms on both sides of both engines.
const assert=require("node:assert/strict");
const fs=require("node:fs");
const {load,makeRig,THREE,flight}=require("./check_flight_motion.cjs");
const V=(...v)=>new THREE.Vector3(...v);

// Compare baked GLB rotations and hinge positions with viewer output. This
// catches off-axis rotation or an omitted parent even if the GLB plays.
function portable(id,model,rig,set){
  const b=fs.readFileSync("models/glb/"+id+".glb");
  const end=20+b.readUInt32LE(12),glb=JSON.parse(b.toString("utf8",20,end));
  const anim=glb.animations[0],nodes=glb.nodes;
  const hinges=model.surfaces.filter(s=>s.channel==="reverse");
  const clips=hinges.map(s=>{
    const n=nodes.findIndex(n=>n.name===s.id);
    assert(n>=0);
    const parent=nodes.find(p=>p.children?.includes(n));
    if(s.parent)assert.equal(parent?.name,s.parent);
    const rel=V(...s.pv);
    if(s.parent)rel.sub(V(...hinges.find(v=>v.id===s.parent).pv));
    assert(rel.multiplyScalar(model.meta.length/12).distanceTo(V(...nodes[n].translation))<.00001);
    const track=anim.channels.find(c=>c.target.node===n&&c.target.path==="rotation");
    const acc=glb.accessors[anim.samplers[track.sampler].output],view=glb.bufferViews[acc.bufferView];
    assert(acc.type==="VEC4"&&acc.componentType===5126&&acc.count===181);
    return [s.id,end+8+(view.byteOffset||0)+(acc.byteOffset||0),view.byteStride||16];
  });
  assert.equal(clips.length,12);
  for(let frame=1;frame<=181;frame++){
    set(Math.max(0,Math.min(1,(frame-81)/18,(133-frame)/18)));
    for(const [name,off,stride] of clips){
      const q=new THREE.Quaternion(...[0,4,8,12].map(i=>b.readFloatLE(off+stride*(frame-1)+i)));
      assert(q.normalize().angleTo(rig[name].quaternion)<.00001,id+" GLB "+name+" frame "+frame);
    }
  }
}
for(const id of ["b731","b732"]){
  const model=load("models/"+id+".json");
  assert(model.meta.jt8dTarget);
  const {articulation,airplane,pivotById,applyDeploy}=makeRig(THREE,flight,id,model);
  const scale=model.meta.length/12;
  const parts=Object.fromEntries(model.surfaces.map(s=>[s.id,s]));
  const point=(s,p)=>p.clone().sub(V(...s.pv)).applyMatrix4(pivotById[s.id].matrixWorld);
  const sets=[];
  for(const side of ["L","R"]){
    const upper=parts["drive_"+side+"_1"], lower=parts["drive_"+side+"_-1"];
    const centre=V(...upper.pv).lerp(V(...lower.pv),.5);
    const up=V(...upper.ax).normalize().cross(V(1,0,0));
    assert(Math.abs(up.z-(side==="L"?1:-1)*Math.sin(35*Math.PI/180))<.0002);
    for(const sign of [1,-1]){
      const suffix=side+"_"+sign;
      const door=parts["bucket_"+suffix],idler=parts["idler_"+suffix],drive=parts["drive_"+suffix];
      assert.equal(door.parent,drive.id);
      const shell=door.e.find(e=>e.name.startsWith("JT8D deflector shell"));
      const data=Buffer.from(shell.q,"base64");
      // The first ring follows the entire closed edge, not just its centre.
      const edge=Array.from({length:65},(_,i)=>V(...shell.qo.map((a,j)=>a+data.readUInt16LE(6*i+2*j)*shell.qs[j])));
      const pinPoints=door.e.filter(e=>e.name==="Deflector pin").map(e=>V(...e.qo.map((a,j)=>a+32767.5*e.qs[j])));
      assert.equal(pinPoints.length,4);
      sets.push({sign,door,drive,idler,edge,centre,up,pinPoints});
    }
  }
  let maxErr=0,maxGap=0,minGap=Infinity,low=Infinity;
  function set(t){
    articulation.reverse.now=t;
    applyDeploy();
    airplane.position.set(0,0,0);
    airplane.updateMatrixWorld(true);
  }
  portable(id,model,pivotById,set);
  for(let step=0;step<=400;step++){
    const t=1-Math.abs(1-step/200);
    set(t);
    for(const {sign,door,drive,idler,edge,centre,up,pinPoints} of sets){
      for(const p of pinPoints){
        const arm=p.x>door.pv[0]-.1/scale?drive:idler;
        maxErr=Math.max(maxErr,scale*point(arm,p).distanceTo(point(door,p)));
      }
      const fwd=V(1,0,0).transformDirection(pivotById[door.id].matrixWorld);
      const a=Math.atan2(sign*fwd.dot(up),fwd.x);
      assert(a>=-1e-5 && a<=Math.PI/3+.0001,id+" reverse angle "+a);
      if(t===1)assert(Math.abs(a-Math.PI/3)<.0001);
      for(const p of edge){
        const world=point(door,p);
        low=Math.min(low,world.y*scale);
        if(!t)assert(world.distanceTo(p)<.00001);
        const gap=2*sign*world.sub(centre).dot(up)*scale;
        minGap=Math.min(gap,minGap);
        if(t===1){
          assert(world.x*scale<-.33,id+" door not aft of jet pipe");
          maxGap=Math.max(maxGap,gap);
        }
      }
    }
  }
  console.log(id,{steps:401,doors:sets.length,maxErr,minGap,maxGap,low});
  assert(maxErr<.0002 && minGap>0 && maxGap<.003 && low>.05,id+" linkage or closure");
}
