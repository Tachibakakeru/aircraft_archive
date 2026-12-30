// The gesture begins on a ray hit, never on an invisible screen rectangle.
// Decide direction at grab time so a moving lever cannot reverse its own input.
const CockpitDrag = (() => {
  const clamp = (x,lo,hi)=>Math.min(hi,Math.max(lo,x));
  const span = (width,height)=>clamp(Math.min(width,height)*.21,76,160);
  function pair(roll,pitch,dx,dy,travel){
    return [clamp(roll+dx/travel,-1,1),clamp(pitch+dy/travel,-1,1)];
  }
  // Keep the grip's screen direction for a complete gesture. A right turn
  // moves the right end down and the left end up when viewed from above.
  function steeringDrag(x,y){
    let projection;
    return (dx,dy)=>{
      if(!projection){
        if(Math.hypot(dx,dy)<4)return 0;
        if(Math.abs(dx)>2*Math.abs(dy))projection=[Math.sign(x)||1,0];
        else if(Math.abs(dy)>2*Math.abs(dx))projection=[0,Math.sign(y)||1];
        else projection=[x,y];
      }
      return dx*projection[0]+dy*projection[1];
    };
  }
  function steeringWheel(probe,step){
    let stroke=null,last=-Infinity,x=0,y=0;
    return e=>{
      if(!e||e.ctrlKey||e.metaKey||!e.deltaY){stroke=null;last=-Infinity;return false;}
      // A grip leaves the pointer as it turns. Don't change to camera zoom
      // halfway through the same notch sequence or trackpad gesture.
      if(e.timeStamp-last>350||Math.hypot(e.clientX-x,e.clientY-y)>6){
        stroke=probe(e);
        x=e.clientX;y=e.clientY;
      }
      last=e.timeStamp;
      if(!["steer","yaw_trim","yawtrim"].includes(stroke?.action)&&!stroke?.foot)return false;
      const units=e.deltaMode===1?32:e.deltaMode===2?100:1;
      const delta=clamp(e.deltaY*units,-100,100)*.001;
      step(delta*(Math.sign(stroke.y)||1),stroke.action);
      return true;
    };
  }
  function axis(action,joint,point,camera,width,height,sign){
    // For an end-on plunger or a very short switch throw use a consistent
    // control convention instead of amplifying tiny perspective errors.
    if(action==="yaw_trim"||action==="yawtrim")return [1,0];
    if(action==="reverse")return [0,1];
    if(action==="toga")return [0,-1];
    const down=["flaps","spoilers","blind","hoist","table","tray","vent","display"].includes(action);
    const fallback=action==="steer"||action==="yaw"||action==="rudder" ? [1,0] : [0,down?1:-1];
    if(!joint||action==="hoist"||action==="power")return fallback;
    // Even a grab near the axle should push the selected foot forward.
    if((action==="rudder"||action==="yaw")&&joint.foot)return [0,-joint.foot];
    const p=new THREE.Vector3(...joint.pv);
    const r=point.clone().sub(p);
    const tangent=new THREE.Vector3(...joint.ax).normalize().cross(r).multiplyScalar(joint.angle*sign);
    if(joint.slide)tangent.add(new THREE.Vector3(...joint.slide));
    if(tangent.lengthSq()<1e-8)return fallback;
    const a=point.clone().project(camera);
    const b=point.clone().addScaledVector(tangent,.01).project(camera);
    const dx=(b.x-a.x)*width,dy=(a.y-b.y)*height;
    const length=Math.hypot(dx,dy);
    return length>.32 ? [dx/length,dy/length] : fallback;
  }
  function start(hit,camera,width,height,get){
    if(!hit)return null;
    const {action,joint}=hit.object.userData;
    if(!action||action==="screen")return null;
    const entry=get(action);
    if(!entry)return null;
    const [value,min,max,sign=1]=entry;
    const dist=action==="toga"?24:action==="light"||action==="display"?40:span(width,height);
    const [x,y]=axis(action,joint,hit.point,camera,width,height,sign);
    const turn=action==="steer"&&steeringDrag(x,y);
    const dual=action==="ailerons"&&(joint?.pitch||joint?.slide)&&get("elevators");
    const pitch=dual?get("elevators")[0]:0;
    // A horizontal-only stroke remains useful when the viewer is looking
    // down the axis of a fore/aft handle. Lock the chosen axis for the drag.
    let projection;
    return {action,dual:!!dual,x,y,foot:joint?.foot,
      change(dx,dy,set){
        if(dual){
          const [roll,fore]=pair(value,pitch,dx,dy,dist);
          set(action,roll);set("elevators",fore);
          return;
        }
        if(turn){
          set(action,clamp(value+turn(dx,dy)/dist,min,max));
          return;
        }
        if(!projection){
          if(Math.abs(dy)>Math.abs(dx)*2&&Math.abs(y)<.35)projection=[0,action==="flaps"||action==="spoilers"?1:-1];
          else if(Math.abs(dx)>Math.abs(dy)*2&&Math.abs(x)<.35)projection=[1,0];
          else projection=[x,y];
        }
        const d=(dx*projection[0]+dy*projection[1])/dist;
        set(action,action==="toga"?clamp(Math.hypot(dx,dy)/dist,0,1):clamp(value+d,min,max));
      }
    };
  }
  return {start,pair,span,steeringDrag,steeringWheel};
})();
