// node tools/check_thrust.cjs — use the production drive and exterior locks.
const fs=require("node:fs"), assert=require("node:assert/strict");
const read=file=>fs.readFileSync(file,"utf8");
const Thrust=Function(read("js/thrust.js")+";return ThrustQuadrant")();
const viewer=read("js/viewer.js");
const reverseSequence=Function(viewer.slice(viewer.indexOf("function reverseLimit"),viewer.indexOf("function fail("))+";return reverseSequence")();
const init=Function("MODEL_ID","MODEL",viewer.slice(viewer.indexOf("const has3D ="),viewer.indexOf("// Span in viewer units.")));
const counts={},modes={},systems={};
// A340-300 one-second door travel. The middle of the unlock stroke
// must be even at high refresh rates as well as continuous at low FPS.
for(const hz of [20,60,120,144]){
  const move=Thrust.gripMotion();
  let grip=0;
  for(let i=0;i<hz;i++){
    const next=move(grip,1,i/hz,1/hz);
    if(i>hz*.25)assert(Math.abs((next-grip)*hz-.2)<1e-6,hz+" Hz moving gate");
    grip=next;
  }
}
let tests=0,forwardOnly=0;
const selected=new Set(process.argv.slice(2));
const fleet=JSON.parse(read("data/fleet.json")).aircraft;
for(const id of selected)assert(fleet.some(a=>a.id===id),"Unknown aircraft "+id);
for(const a of fleet){
  if(selected.size&&!selected.has(a.id))continue;
  const id=a.id,m=JSON.parse(read("models/interiors/"+id+".json"));
  const e=JSON.parse(read("models/"+id+".json"));
  init(id,e);
  const cfg=m.thrust;
  if(!cfg){
    assert(m.gallery||m.rotor||m.group==="sail",id+" no quadrant");
    continue;
  }
  const {gates,reverse,mode}=cfg;
  modes[mode]=(modes[mode]||0)+1;
  systems[reverse]=(systems[reverse]||0)+1;
  const body=e.controls.some(c=>c.id==="reverse");
  const rev=reverse!=="none",button=["ga","button"].includes(mode);
  assert.equal(rev,body,id+" exterior");
  assert.equal(rev,m.rig.some(j=>j.channel==="reverse"),id+" grip");
  assert.equal(button,m.rig.some(j=>j.channel==="toga"),id+" press");
  const parents=new Set();
  for(const j of m.rig){
    if(j.parent)assert(parents.has(j.parent),id+" parent order "+j.id);
    parents.add(j.id);
    if(["reverse","toga"].includes(j.channel)){
      counts[j.channel]=(counts[j.channel]||0)+1;
      assert(j.angle||j.slide?.some(Boolean),id+" no motion");
    }
  }
  assert.equal(gates[0][0],0,id);assert.equal(gates.at(-1)[0],1,id);
  for(let i=1;i<gates.length;i++){
    const [at,text]=gates[i];
    assert(text&&at>gates[i-1][0]&&at<=1,id+" gates");
    assert.equal(Thrust.snap(gates,at-.008),at,id);
  }
  for(const hz of [20,60,120]){
    let speed=0, actuatorWrites=0;
    const flight=Object.fromEntries(e.controls.map(c=>[c.id,{now:0,target:0}]));
    const r=flight.reverse,dt=1/hz;
    const q=Thrust.create(cfg,flight,()=>speed,(k,v)=>{
      if(k==="power")speed=v;
      else {actuatorWrites++;flight[k].target=v;}
    });
    function advance(seconds){
      for(let j=0;j<Math.ceil(seconds*hz);j++){
        q.tick(dt);
        const s=q.status();
        if(r){
          const next=reverseSequence(r,speed*100,dt);
          if(next.position!==r.now){
            assert(speed<=.180001,id+" moving under power");
            if(r.target)assert(s.lever<.0011,id+" forward and reverse");
          }
          if(next.speed<speed*100)speed=next.speed/100;
          r.now=next.position;
        }
        for(const v of [speed,s.lever,s.demand,s.toga,s.reverse])assert(v>=0&&v<=1,id);
      }
    }
    for(const [stop,name] of gates){
      q.command("power",stop);
      assert.equal(q.status().gate,name,id);
    }
    advance(3);
    assert.equal(speed,1,id+" max forward");
    q.command("power",.32);advance(2);
    assert.equal(q.command("toga",1),button,id);
    if(button){
      assert(q.status().toga>0,id+" button travel");
      assert(q.status().annunciation,id+" mode");
      advance(3);
      assert.equal(q.status().toga,0);
      assert(Math.abs(speed-(mode==="ga"?.32:cfg.rated??.94))<.00001,id+" automatic or guidance");
    }
    if(!rev){
      assert(!q.command("reverse",1));
      // Verify continuous manual input, readback and reset even on aircraft
      // without a reverse actuator. A stale demand must not restart the prop.
      for(const u of [.64,.17,0]){
        assert(q.command("power",u),id);
        assert.equal(q.status().lever,u,id+" input");
        advance(2);
        assert(Math.abs(speed-u)<1e-5,id+" forward speed");
      }
      speed=.43;q.sync();advance(.5);
      assert.equal(q.status().lever,.43,id+" exterior readback");
      q.command("power",1);advance(.2);
      assert(speed>.43&&speed<1,id+" ramp");
      speed=0;q.sync();advance(.5);
      assert.equal(speed,0,id+" reset");
      forwardOnly++;
      continue;
    }
    for(const lock of ["gear","engine_access","fan_cowl","loading","wing_fold","propbrake"]){
      flight[lock]={target:1,now:0};
      assert(!q.command("reverse",1),id+" "+lock);
      flight[lock]={target:0,now:.3};assert(!q.command("reverse",1));
      flight[lock].now=0;
    }
    q.command("power",1);advance(2);
    assert(q.command("reverse",1));
    advance(.32);assert.equal(r.now,0,id+" wait idle");
    advance(1.18);assert(r.now>0,id+" start");
    q.command("reverse",0);advance(6);
    assert.equal(r.now,0,id+" cancel");
    // A drag can deliver several pointer events per frame. The old grip
    // hit 28% in ~0.11 s, then froze there until the doors were locked.
    actuatorWrites=0;
    let grip=0;
    for(let frame=0;frame<Math.ceil((r.seconds+1)*hz);frame++){
      for(let j=1;j<=3;j++)q.command("reverse",Math.min(1,(frame+j/3)*dt*2));
      const opening=r.now>0 && r.now<1;
      advance(dt);
      const next=q.status().reverse;
      assert(next>=grip && next-grip<=3.1*dt+1e-8,id+" discontinuous lift");
      if(opening && reverse!=="beta"){
        assert(next<=.28+1e-8,id+" passed idle gate before deploy");
        assert(next>grip,id+" stalled grip while deploying");
      }
      grip=next;
    }
    assert.equal(grip,1,id+" full reverse stroke");
    if(reverse!=="beta")assert.equal(actuatorWrites,1,id+" repeated actuator writes");
    q.command("reverse",0);advance(6);
    for(const u of [.35,1]){
      q.command("reverse",u);advance(7);
      assert.equal(r.now,reverse==="beta"?u:1,id);
      assert(q.status().locked,id);
      assert(!q.command("power",1),id+" forward inhibit");
      assert(!q.command("toga",1),id+" GA inhibit");
    }
    assert(Math.abs(speed-.7)<.00001,id+" reverse power");
    q.command("reverse",0);advance(.25);assert.equal(r.now,1,id+" stow wait");
    advance(7);assert.equal(r.now,0,id+" stowed");assert.equal(q.status().phase,"");
    assert(q.command("power",.5),id);
    advance(2);assert(Math.abs(speed-.5)<.000001);
    tests++;
  }
}
console.log({modes,systems,counts,tests,forwardOnly});
