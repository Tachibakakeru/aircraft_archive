// Interactive ground exhibit. Normalized strokes and rates are illustrative,
// not N1 limits, FADEC software, or flight guidance for an operating aircraft.
const ThrustQuadrant = (() => {
  const clamp = n=>Math.min(1,Math.max(0,n));
  const step = (v,d,s)=>v+Math.sign(d-v)*Math.min(Math.abs(d-v),s);
  const idleGate=.28;
  // Spread the short unlock stroke across the actual door travel. A jet grip
  // cannot clear the idle gate until the doors lock. Beta has no sleeve gate.
  function gripMotion(){
    let velocity=0;
    return (value,demand,travel,dt,beta=false)=>{
      if(dt<=0)return value;
      const limit=beta||travel>=1?1:.08+(idleGate-.08)*travel;
      const goal=Math.min(demand,limit);
      const delta=goal-value;
      if(!delta){velocity=0;return goal;}
      if(velocity*delta<0)velocity=0;
      // Bound acceleration after unlock. Respect a change of direction
      // immediately, including cancellation while the mechanism is moving.
      dt=Math.min(dt,.1);
      const speed=Math.min(3.1,Math.abs(velocity)+dt*18,Math.sqrt(36*Math.abs(delta)));
      // Retain the moving stop's velocity. Resetting every time it is
      // caught makes a 120 Hz display alternate short and long steps.
      if(Math.abs(delta)<=speed*dt){velocity=delta/dt;return goal;}
      velocity=Math.sign(delta)*speed;
      return value+velocity*dt;
    };
  }
  function snap(gates,u){
    u=clamp(u);
    for(const [stop] of gates)if(Math.abs(u-stop)<.026)return stop;
    return u;
  }
  function create(config,flight,read,write){
    const {mode,gates,reverse}=config;
    const beta=reverse==="beta",hasRev=reverse!=="none";
    const rev=hasRev?flight.reverse:null;
    const moveGrip=gripMotion();
    const label=mode==="ga"?"GA":"TO/GA";
    let lever=0,forward=null,demand=0,revLever=0,pulse=0,selected=false,owned=false,hold=0;
    let inhibit="";
    const busy=()=>!!(rev&&(rev.now||rev.target));
    const blocked=()=>["gear","engine_access","fan_cowl","loading","propbrake","mast","wing_fold"]
      .some(k=>flight[k]?.now>0||flight[k]?.target>0);
    function sync(){
      if(rev)rev.waitIdle=false;
      owned=false;
      forward=null;
      pulse=hold=0;
      inhibit="";
      selected=false;
      lever=busy()?0:read();
      demand=revLever=rev?.target||0;
    }
    sync();
    if(hasRev&&!rev)throw Error("Missing reverse actuator");
    if(rev)rev.seconds=config.seconds||(beta ? .94 : 2.1);
    function warn(reason){
      inhibit=reason;
      hold=1.7;
      return false;
    }
    function command(key,u){
      u=clamp(u);
      hold=0;
      if(key==="reverse"){
        if(!rev)return false;
        if(u>0&&blocked())return warn("ground");
        selected=false;
        pulse=0;
        forward=0;
        demand=u;
        owned=true;
        // Reduce fan speed first. An idle stop is never a forward
        // power setting. Use full travel for jet locks, pitch for props.
        const target=u===0?0:beta?u:1;
        if(rev.target!==target)write("reverse",target);
        return true;
      }
      if(key!=="power"&&key!=="toga")return false;
      if(busy()||demand||revLever>.001){
        if(key==="power"&&u===0)return command("reverse",0);
        return warn("stow");
      }
      if(key==="toga"){
        if(mode!=="button"&&mode!=="ga")return false;
        pulse=.29;
        selected=true;
        if(mode==="ga")return true; // guidance only, retain manual power
        forward=config.rated??.94;
      }else{
        selected=false;
        forward=lever=u;
      }
      owned=true;
      return true;
    }
    function tick(dt){
      dt=Math.min(.25,dt);
      hold=Math.max(0,hold-dt);
      pulse=Math.max(0,pulse-dt);
      if(!owned){
        lever=busy()?0:read();
        demand=revLever=rev?.target||0;
        return;
      }
      if(rev&&demand&&(blocked()||!rev.target))command("reverse",0);
      lever=step(lever,forward,dt*1.18);
      if(rev)rev.waitIdle=lever>.001;
      let rpm=hasRev&&read()>0 ? Math.max(.18,lever) : lever;
      if(rev&&(busy()||demand||revLever)){
        const locked=rev.now===1&&rev.target===1;
        // Full lift is gated until the translating sleeves/buckets lock.
        revLever=moveGrip(revLever,lever>.001?0:demand,rev.now,dt,beta);
        rpm=locked ? .18+.52*(beta?revLever:Math.max(0,(revLever-idleGate)/(1-idleGate))) : .18;
        if(read()>.18&&!locked)return; // exterior spool-down owns this phase
      }
      const actual=read();
      if(Math.abs(rpm-actual)>1e-6)write("power",step(actual,rpm,dt*(rpm>actual ? .56 : .82)));
    }
    function status(){
      const gate=gates.find(([at])=>Math.abs(lever-at)<.0001)?.[1];
      const inRev=busy()||revLever>.001;
      const travel=rev?.now||0;
      const locked=inRev&&travel===rev.target&&travel>0;
      let phase="";
      if(inRev)phase=!rev.target?"STOW":locked?(beta?"BETA":"REV"):
        read()>.1801||lever>.001?"IDLE":"TRANSIT";
      const announcement=mode==="detent"&&gate==="TOGA"?"MAN TOGA":gate;
      const annunciation=inRev?(locked?(beta?"BETA":"REV"):phase==="IDLE"?"IDLE":"REV"):
        selected?label:mode==="detent"&&gate?announcement:"";
      return {lever,demand,reverse:revLever,toga:Math.min(1,pulse*12),
        gate,phase,travel,locked,annunciation,selected,warning:hold?inhibit:"",rpm:read()};
    }
    return {sync,command,tick,status,config};
  }
  return {snap,create,gripMotion};
})();
