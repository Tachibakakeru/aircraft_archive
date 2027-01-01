// node tools/check_viewer_batches.cjs <Three r128> [ids...]
// Compare the production viewer and this working tree using the same source
// objects. No WebGL needed. Mesh counts are not FPS or per-view draw calls.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const {viewerBuilder}=require('./check_takeoff.cjs');
const {flight,THREE,load}=require('./check_flight_motion.cjs');
const kit=load('models/yaw-kit.json');
const ids=process.argv.slice(3);
const fleet=load('data/fleet.json').aircraft.filter(a=>!ids.length || ids.includes(a.id));
if(ids.length) assert.equal(fleet.length,new Set(ids).size,'Unknown aircraft ID');
function instrument(text){
  const marker='return new THREE.Mesh(geo, m);';
  assert(text.includes(marker));
  return viewerBuilder(text.replace(marker,'const unit=new THREE.Mesh(geo,m); unit.sources=e.batch||[e];unit.sourceTexture=!!e.t;return unit;'));
}
const before=instrument(execFileSync('git',['show','b4085cb0:js/viewer.js'],{encoding:'utf8'}));
const after=instrument(fs.readFileSync('js/viewer.js','utf8'));
function collect(rig){
  let meshes=0,triangles=0,bytes=0;
  const parts=new Map();
  const pivots=new Map(Object.entries(rig.pivotById).map(([id,p])=>[p,id]));
  rig.airplane.traverse(mesh=>{
    if(!mesh.sources)return;
    meshes++;
    const g=mesh.geometry,attrs=g.attributes;
    bytes+=g.index.array.byteLength+Object.values(attrs).reduce((s,a)=>s+a.array.byteLength,0);
    triangles+=g.index.count/3;
    let start=0,index=0,part,axis;
    for(let p=mesh;p;p=p.parent){
      part??=p.userData.partId;
      axis??=pivots.get(p);
    }
    const flags=JSON.stringify([part,axis,mesh.visible,mesh.sourceTexture,mesh.material.opacity,
      mesh.material.alphaTest,mesh.material.side,mesh.material.transparent,mesh.material.depthWrite,
      mesh.userData.spinnerPaint,mesh.userData.fixedBlade,mesh.userData.rotorBlade,mesh.userData.truckHardware,
      mesh.userData.linkage,mesh.userData.slide]);
    for(const src of mesh.sources){
      const num=Buffer.byteLength(src.q,'base64')/6;
      const count=Buffer.byteLength(src.i,'base64')/src.iw;
      assert(!parts.has(src.seq));
      parts.set(src.seq,{mesh,start,index,num,count,flags});
      start+=num;index+=count;
    }
    assert.equal(start,attrs.position.count);
    assert.equal(index,g.index.count);
  });
  return {meshes,triangles,bytes,parts};
}
function equalPiece(a,b){
  assert.equal(a.flags,b.flags);
  const x=a.mesh.geometry,y=b.mesh.geometry;
  for(let i=0;i<a.count;i++){
    if(x.index.array[a.index+i]-a.start!==y.index.array[b.index+i]-b.start)throw Error('index');
  }
  for(const attr of ['position','normal','uv']){
    const A=x.attributes[attr],B=y.attributes[attr];
    if(!A && !B)continue;
    assert(A&&B,attr);
    const n=A.itemSize;
    const av=A.array.subarray(a.start*n,(a.start+a.num)*n);
    const bv=B.array.subarray(b.start*n,(b.start+b.num)*n);
    assert(Buffer.from(av.buffer,av.byteOffset,av.byteLength).equals(Buffer.from(bv.buffer,bv.byteOffset,bv.byteLength)),attr);
  }
  const ca=x.attributes.color?.array,cb=y.attributes.color?.array;
  const fa=a.mesh.material.color.toArray(),fb=b.mesh.material.color.toArray();
  for(let i=0;i<a.num*3;i++){
    const c1=ca?ca[3*a.start+i]:fa[i%3];
    const c2=cb?cb[3*b.start+i]:fb[i%3];
    if(Math.fround(c1)!==Math.fround(c2))throw Error('paint');
  }
}
function check(id){
  const m=load('models/'+id+'.json'),parts=load('data/'+id+'.json').parts;
  flight.installYaw(m,kit[id]);
  const entries=[...Object.values(m.parts).flat(),...m.surfaces.flatMap(s=>s.e)];
  entries.forEach((e,i)=>e.seq=i);
  const old=before(THREE,flight,id,m,parts), fresh=after(THREE,flight,id,m,parts);
  const a=collect(old),b=collect(fresh);
  assert.equal(a.parts.size,entries.length);
  assert.equal(b.parts.size,entries.length);
  assert.equal(a.triangles,b.triangles);
  assert(b.meshes<=a.meshes);
  assert(b.bytes<=a.bytes,'Geometry buffer memory increased');
  for(const [seq,part] of a.parts){
    try{equalPiece(part,b.parts.get(seq))}catch(err){throw Error(entries[seq].name+' '+err.message)}
  }
  assert.deepEqual(Object.keys(old.articulation),Object.keys(fresh.articulation));
  for(const t of [0,.25,.5,.75,1,-1,0]){
    for(const rig of [old,fresh]){
      for(const control of m.controls||[]){
        const state=rig.articulation[control.id];
        if(state){
          state.now=Math.max(control.min,Math.min(t,control.max));
          assert(Number.isFinite(state.now),control.id);
        }
      }
      rig.applyDeploy();rig.airplane.updateMatrixWorld(true);
    }
    for(const [seq,x] of a.parts){
      const y=b.parts.get(seq);
      if(!x.mesh.matrixWorld.equals(y.mesh.matrixWorld)||x.mesh.visible!==y.mesh.visible)
        throw Error('pose '+t+' '+entries[seq].name);
    }
  }
  return [id,m.meta.rev563?'v565':'v566',a.meshes,b.meshes,a.triangles,a.bytes,b.bytes,entries.length,Object.keys(old.articulation).length];
}
const rows=[],errors=[];
for (const {id} of fleet){
  try{
    const row=check(id);
    rows.push(row);
    console.log(row.join(','));
  }catch(e){
    errors.push(id);
    console.error('FAIL',id,e.stack);
  }
}
assert.deepEqual(errors,[]);
if(!ids.length){
  const header='id,group,meshes_before,meshes_after,triangles,buffer_bytes_before,buffer_bytes_after,pieces,controls';
  fs.writeFileSync('docs/viewer-batches566.csv',[header,...rows.map(r=>r.join(',')),''].join('\n'));
}
