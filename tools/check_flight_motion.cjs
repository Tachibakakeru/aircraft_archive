// node tools/check_flight_motion.cjs <Three r128 path> [aircraft IDs...]
// Exercise the viewer's real travel curves and parent transforms without WebGL.
const fs=require("node:fs"), assert=require("node:assert/strict");
const THREE=require(process.argv[2]||"three");
const load=f=>JSON.parse(fs.readFileSync(f,"utf8"));
const viewer=fs.readFileSync("js/viewer.js","utf8").replace(/\r/g,"");
const flight=Function("matchMedia","document","window",fs.readFileSync("js/flight-controls.js","utf8")+"\nreturn FlightControls;")(()=>({}),{addEventListener(){}},{addEventListener(){}});
function section(from,to){
  const start=viewer.indexOf(from),end=viewer.indexOf(to,start);
  assert(start>=0&&end>start,from);
  return viewer.slice(start,end);
}
const makeRig=Function("THREE","FlightControls","MODEL_ID","MODEL",[
  '"use strict";',
  section("// Feathering and beta","const gliderSpan"),
  "const airplane=new THREE.Group(),surfaces=[],pivotById={},kneelPivot=null,takeoff=null;",
  "for (const s of MODEL.surfaces){",
  section("const pivot = new THREE.Group();\n      pivot.position.set(s.pv","// Fixed-pitch propellers"),
  "const parent=airplane;",
  section("const host = s.parent && pivotById[s.parent];","if (Number.isFinite(s.rpm)"),
  "if (!s.rpm) surfaces.push(pivot);}",
  section("const DEPLOY =","// Interlock by both"),
  section("function hingeTravel(","/* ── 時段場景"),
  "return {articulation,pivotById,applyDeploy,airplane,ground};"
].join("\n"));
const vector=a=>new THREE.Vector3(...a);
const kit=load("models/yaw-kit.json");
const keys=process.argv.length>3?process.argv.slice(3):load("data/fleet.json").aircraft.map(a=>a.id);
function probe(s,node){
  // Extreme mesh vertices in the rest pose. The nose points down +X,
  // the pilot's right is +Z and the ground normal +Y.
  const points=Array(6).fill(null);
  for(const e of s.e){
    const buf=Buffer.from(e.q,"base64");
    for(let i=0;i<buf.length;i+=6){
      for(let j=0;j<3;j++){
        const a=buf.readUInt16LE(i+2*j)*e.qs[j]+e.qo[j];
        const hi=2*j+1,lo=2*j;
        if(points[lo]&&points[lo].value<=a&&points[hi].value>=a)continue;
        const p={entry:e,offset:i,buf,value:a};
        if(!points[lo]||points[lo].value>a)points[lo]=p;
        if(!points[hi]||points[hi].value<a)points[hi]=p;
      }
    }
  }
  return points.filter(Boolean).map(({entry:e,offset,buf})=>{
    const pt=vector([0,1,2].map(j=>buf.readUInt16LE(offset+2*j)*e.qs[j]+e.qo[j]));
    let local=pt.clone().sub(node.userData.base),object=node;
    if(e.slide){
      object=new THREE.Group();
      object.userData.slide={base:local,delta:vector(e.slide),start:e.slideStart||0,end:e.slideEnd||1};
      node.add(object);
      local=new THREE.Vector3();
    }
    return {local,object,pt,delta:new THREE.Vector3()};
  });
}
function audit(id){
  const model=load("models/"+id+".json");
  flight.installYaw(model,kit[id]);
  const {articulation:channels,pivotById:nodes,applyDeploy,airplane}=makeRig(THREE,flight,id,model);
  const joints=model.surfaces.map(s=>{
    const n=nodes[s.id];
    assert(n && (!s.parent||n.parent===nodes[s.parent]),id+"/"+s.id);
    assert(s.rpm||channels[s.channel],id+" no control "+s.id);
    return {s,n,points:probe(s,n)};
  });
  const set=values=>{
    for(const name in channels)channels[name].now=values[name]||0;
    applyDeploy();
    airplane.updateMatrixWorld(true);
  };
  function displacements({points}){
    return points.map(v=>v.delta.copy(v.local).applyMatrix4(v.object.matrixWorld).sub(v.pt));
  }
  set({});
  const byChannel={};
  for(const j of joints){
    if(j.s.rpm)continue;
    (byChannel[j.s.channel]??=[]).push(j);
    j.base=j.n.matrix.clone();
  }
  const report={};
  for(const [ch,ctrl] of Object.entries(channels)){
    const group=byChannel[ch]||[];
    for(const t of [...(ctrl.min<0?[-1,-.5]:[]),.13,.25,.5,.75,.87,1,0]){
      set({[ch]:t});
      for(const j of group){
        const {s,n}=j,key=s.id;
        const r=report[key]??={ch};
        const d=displacements(j);
        assert(n.matrixWorld.elements.every(Number.isFinite),id+"/"+key);
        if(!t){assert(n.matrix.equals(j.base),id+" neutral "+key);continue;}
        const move=Math.max(0,...d.map(v=>v.length()));
        r.travel=Math.max(move,r.travel||0);
        r.turned=!!(r.turned||!n.matrix.equals(j.base));
      }
    }
  }
  const tested=new Set();
  const verify=(j,what,ok)=>{
    const tag=j.s.id+" "+what;
    if(!ok)throw new Error(id+" "+tag);
    tested.add(tag);
  };
  const wheel=j=>j.s.channel==="wheels";
  const wheels=joints.filter(wheel);
  const local=(j,pt)=>vector(pt).applyQuaternion(j.n.quaternion);
  const tail=(j,i=0)=>displacements(j)[i];
  const primary=j=>!/(?:servo|(?<!s)tab|balance|geared|^anti|spoiler|interceptor|fork|tiller|yaw_link)/i.test(j.s.id);
  const checkAxis=(ch,t)=>{
    if (ch==="rudder" && model.meta?.rudderLinkage){
      for(const j of byChannel.rudder.filter(j=>j.s.linkage)){
        const {travel,springX,pv}=j.s;
        if(j.s.tether){
          const [a,b,len]=j.s.tether;
          const tip=(id,x)=>id? x.sub(nodes[id].userData.base).applyMatrix4(nodes[id].matrixWorld):x;
          const start=tip(a,vector(pv)),end=tip(b,vector(pv).add(vector([len,0,0])));
          verify(j,"spring aligned",j.n.position.distanceTo(start)<1e-6 &&
            vector([len,0,0]).applyMatrix4(j.n.matrixWorld).distanceTo(end)<1e-6);
          continue;
        }
        if(j.s.angle){
          const q=new THREE.Quaternion().setFromAxisAngle(vector(j.s.ax).normalize(),j.s.angle*t);
          verify(j,"rudder hardware",q.angleTo(j.n.quaternion)<1e-5);
          continue;
        }
        const stroke=travel ? j.n.position.x-pv[0] : j.n.scale.x-1;
        verify(j,"rudder linkage",Math.abs(stroke-t*(travel ? travel[0] : springX))<1e-6);
      }
    }
    for(const j of byChannel[ch]||[]){
      const {s,points}=j;
      if(!points.length)continue;
      const side=Math.sign(points[0].pt.z);
      if(ch==="ailerons" && /spoiler|interceptor/i.test(s.id)){
        const y=tail(j).y;
        verify(j,"roll assist",t*side>0?y>0:Math.abs(y)<1e-6);
      }else if(model.meta.gyroplane && (s.id==="head_roll"||s.id==="head_tilt")){
        const mast=new THREE.Vector3(0,1,0).applyQuaternion(j.n.quaternion);
        verify(j,"disc tilt",(ch==="ailerons"?mast.z:-mast.x)*t>0);
      }else if(ch==="ailerons" && primary(j)){
        verify(j,"roll",tail(j).y*t*side>0);
      }else if((ch==="elevators"||ch==="elevons") && primary(j)){
        verify(j,"pitch",tail(j).y*t>0);
      }else if(ch==="rudder" && primary(j)){
        verify(j,"yaw",tail(j).z*t>0);
      }else if(ch==="fan_cowl"){
        // Evaluate the leaf, not the aircraft side. An inboard half can
        // swing toward the fuselage while both halves lift off the fan.
        verify(j,"cowl lift",displacements(j).reduce((sum,d)=>sum+d.y,0)>0);
      }else if(ch==="reverse" && s.tether){
        const [id,,len]=s.tether,n=j.n;
        const start=vector(s.pv).sub(nodes[id].userData.base).applyMatrix4(nodes[id].matrixWorld);
        const end=s.fixedEnd?vector(s.fixedEnd):vector(s.pv).add(vector([len,0,0]));
        const axis=end.clone().sub(start).normalize();
        const from=s.rigidAt==="end"?end.clone().addScaledVector(axis,-len):start;
        const to=s.rigidAt==="start"?start.clone().addScaledVector(axis,len):end;
        verify(j,"reverser linkage",n.position.distanceTo(from)<1e-6 &&
          vector([len,0,0]).applyMatrix4(n.matrixWorld).distanceTo(to)<1e-6 &&
          (!s.rigidAt || Math.abs(n.scale.x-1)<1e-7));
      }else if(ch==="reverse" && !s.angle && !s.parent){
        verify(j,"aft sleeve",displacements(j).some(d=>d.x<0));
      }else if(ch==="wheels"){
        verify(j,"forward",local(j,[0,-1,0]).x<0);
      }else if(ch==="gear" && /^(?:gear|leg|main|strut)_(?:L|R|N|nose)$/.test(s.id)){
        verify(j,"retraction",tail(j,2).y>0);
      }else if(ch==="flaps" && /^(?:flap|fowler|root_flap|inner|outer|camber|droop|blown)/i.test(s.id)){
        verify(j,"flap",tail(j).y*t<0);
      }else if((ch==="slats"||ch==="flaps") && /^(?:slat|krueger|nose|droop)/i.test(s.id)){
        verify(j,"leading edge",tail(j,1).y<0);
      }else if(ch==="spoilers" && /^(spoiler|interceptor|brake|bucket)/i.test(s.id)&&!/cylinder|arm|rod|jack|ram/i.test(s.id)){
        if(channels.spoilers.min<0)verify(j,"single brake",side*t>0?tail(j).y>0:Math.abs(tail(j).y)<1e-6);
        else if(s.id.startsWith("bucket"))verify(j,"bucket",tail(j).z*side>0);
        else verify(j,"speed brake",tail(j).y*(s.id.endsWith("_-1")?-1:1)>0);
      }else if(/trim/.test(ch)&&model.meta.pitchTrim!=="force"){
        const delta=tail(j);
        if(/yaw/.test(ch))verify(j,"yaw tab",delta.z*t<0);
        else if(/ail|roll/.test(ch))verify(j,"roll tab",delta.y*t*side<0);
        else{
          const tab=nodes[s.parent]?.userData.channel==="elevators";
          // The RV-10 left tab rests at neutral over the nose-down range.
          if(id==="rv10"&&tab&&side<0&&t<0)
            verify(j,"trim stop",delta.length()<1e-6);
          else verify(j,"pitch trim",delta.y*t*(tab?-1:1)>0);
        }
      }
    }
  };
  for(const [ch,c] of Object.entries(channels)){
    const main=["ailerons","elevators","rudder","elevons"].includes(ch);
    for(const t of [...(c.min<0?[-1,...(main?[-.5]:[])]:[]),...(main?[.5]:[]),1]){
      // Angular direction for spinning wheels must be measured before
      // a full revolution. Some wheels make nine turns per gesture.
      set({[ch]:ch==="wheels" ? .003 : t});
      checkAxis(ch,t);
      if(ch==="yaw_trim" && model.meta.yawBias){
        const rudder=byChannel.rudder.find(primary);
        verify(rudder,"trim neutral",tail(rudder).z*t>0);
        for(const pedal of [-1,1]){
          set({rudder:pedal});
          const stop=rudder.n.quaternion.clone();
          set({rudder:pedal,yaw_trim:t});
          verify(rudder,"trim respects stops",rudder.n.quaternion.equals(stop));
        }
        set({[ch]:t});
      }
      if(ch==="gear")for(const j of wheels){
        // Arcus has fixed nose and tail wheels. Ventus 3 and AS 33 Me
        // retain their fixed tailwheels while the main gear retracts.
        if((model.meta.sailplane && (!j.s.parent || j.s.parent==="yaw_link_fork") && /^(nose|tail)wheel$/.test(j.s.id)) ||
           (id==="stemmes12" && j.s.id==="wheel_tail" && !j.s.parent)){
          verify(j,"fixed wheel",tail(j,2).length()<1e-6);
          continue;
        }
        const center=new THREE.Vector3().setFromMatrixPosition(j.n.matrixWorld);
        verify(j,"wheel stowed",center.y>j.s.pv[1]+.002);
      }
      if(ch==="trim")for(const j of byChannel.elevators||[]){
        if(j.s.pitchBias)verify(j,"trim bias",tail(j).y*t>0);
      }
      if(ch==="ailerons" && (model.meta.rollSpoilersAt || model.meta.rollSpoilerDeadband!=null) && Math.abs(t)===1){
        set({ailerons:t,flaps:1});
        for(const j of byChannel.spoilers)if(/^brake_/i.test(j.s.id)&&!/jack|ram/.test(j.s.id)){
          verify(j,"spoiler mix",j.s.pv[2]*t>0?tail(j).y>0:Math.abs(tail(j).y)<1e-6);
        }
      }
    }
  }
  // Test roll relative to the drooped neutral with flaps deployed.
  // Ailerons can remain below the clean wing even when commanded up.
  if(channels.ailerons&&channels.flaps){
    for(const flap of [.5,1]){
      set({flaps:flap});
      const refs=byChannel.ailerons.filter(j=>primary(j)&&j.points.length)
        .map(j=>[j,tail(j).y,Math.sign(j.points[0].pt.z)]);
      for(const t of [-1,1]){
        set({flaps:flap,ailerons:t});
        for(const [j,y,side] of refs)
          verify(j,"roll with flaps",(tail(j).y-y)*side*t>0);
      }
    }
  }
  if(channels.steer){
    const sign=flight.rightSign(model);
    for(const u of [-1,1]){
      set({steer:u*sign});
      const nose=byChannel.steer[0];
      verify(nose,"steering",local(nose,[1,0,0]).z*u>0);
      if(channels.gear){
        set({steer:u*sign,gear:.2});
        verify(nose,"centred",Math.abs(local(nose,[1,0,0]).z)<1e-6);
      }
    }
  }

  for(const [ch,list] of Object.entries(byChannel)){
    for(const j of list){
      const {s}=j, r=report[s.id];
      if(r.turned||r.travel>1e-7)continue;
      // This strut stays on the fulcrum when the An-124 kneels.
      if(id==="an124" && /^oleo_[LR]2$/.test(s.id))continue;
      if(s.visibleFrom!=null){
        set({[ch]:1});assert(j.n.visible);
        set({});verify(j,"visibility",!j.n.visible);
      }else if(ch==="load_panel" && s.panel){
        // Lamps and momentary switches have a separate input controller.
        assert(s.panel.led!=null || s.panel.button || s.panel.zone!=null,id+"/"+s.id);
      }else throw new Error(id+" static "+ch+"/"+s.id);
    }
  }
  for(const j of joints.filter(j=>j.s.rpm)){
    assert(Number.isFinite(j.s.rpm)&&j.n.userData.axis.lengthSq()>.99,id+" rotor");
  }
  for(const ch in channels)assert(byChannel[ch] ||
    (ch==="yaw_trim" && model.meta.yawBias && byChannel.rudder) ||
    (ch==="trim" && byChannel.elevators.some(j=>j.s.pitchBias)) ||
    (ch==="propbrake" && joints.some(j=>j.s.brakeChannel===ch)),id+" unconnected "+ch);
  return {id,channels:Object.keys(channels).length,joints:joints.length,
    checks:tested.size,roll:!!channels.ailerons,pitch:!!(channels.ailerons&&(channels.elevators||channels.elevons)),
    rudder:!!channels.rudder,gear:!!channels.gear};
}
module.exports={load,makeRig,THREE,flight};
if(require.main===module){
  const rows=keys.map(audit);
  const total={aircraft:rows.length};
  for(const k of Object.keys(rows[0]).slice(1))total[k]=rows.reduce((n,row)=>n+Number(row[k]),0);
  console.log(total);
}
