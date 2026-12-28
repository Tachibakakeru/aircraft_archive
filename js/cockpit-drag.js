// The gesture begins on a ray hit, never on an invisible screen rectangle.
// Decide direction at grab time so a moving lever cannot reverse its own input.
const CockpitDrag = (() => {
  const clamp = (x,lo,hi)=>Math.min(hi,Math.max(lo,x));
  const span = (width,height)=>clamp(Math.min(width,height)*.21,76,160);
  function pair(roll,pitch,dx,dy,travel){
    return [clamp(roll+dx/travel,-1,1),clamp(pitch+dy/travel,-1,1)];
  }
  function axis(action,joint,point,camera,width,height){
    // For an end-on plunger or a very short switch throw use a consistent
    // control convention instead of amplifying tiny perspective errors.
    if(action==="reverse")return [0,1];
    if(action==="toga")return [0,-1];
    const down=["flaps","spoilers","blind","hoist","table","tray","vent","display"].includes(action);
    const fallback=action==="yaw"||action==="rudder" ? [1,0] : [0,down?1:-1];
    if(!joint||action==="hoist"||action==="power")return fallback;
    const p=new THREE.Vector3(...joint.pv);
    const r=point.clone().sub(p);
    const tangent=new THREE.Vector3(...joint.ax).normalize().cross(r).multiplyScalar(joint.angle);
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
    const [value,min,max]=entry;
    const dist=action==="toga"?24:action==="light"||action==="display"?40:span(width,height);
    const [x,y]=axis(action,joint,hit.point,camera,width,height);
    const dual=action==="ailerons"&&(joint?.pitch||joint?.slide)&&get("elevators");
    const pitch=dual?get("elevators")[0]:0;
    // A horizontal-only stroke remains useful when the viewer is looking
    // down the axis of a fore/aft handle. Lock the chosen axis for the drag.
    let projection;
    return {action,dual:!!dual,x,y,
      change(dx,dy,set){
        if(dual){
          const [roll,fore]=pair(value,pitch,dx,dy,dist);
          set(action,roll);set("elevators",fore);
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
  return {start,pair,span};
})();
