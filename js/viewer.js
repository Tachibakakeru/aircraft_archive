"use strict";
/* ═══════════════════════════════════════════════
   天空檔案 — 3D 檢視器
   依 ?model=<id> 載入 data/<id>.json（部位文案）
   與 models/<id>.json（convert_fr24.py 產出的幾何）
   ═══════════════════════════════════════════════ */

const MODEL_ID = new URLSearchParams(location.search).get("model") || "a320";
const GROUPED_CONTROLS = new URLSearchParams(location.search).get("controls") !== "classic";
const overlay = document.getElementById("overlay");
const overlayMsg = document.getElementById("overlay-msg");
const overlayTag = document.querySelector("#overlay .tag");

// The simulator uses X forward, Y up. A positive pitch leaves the rear axle low.
// Beam mesh ranges are specific to these legacy rigs; leave their stow paths intact.
function takeoffSupport(modelId, airplane, pivots, groups, smooth){
  const trucks = [];
  function beam(id, first, end, degrees){
    const leg = pivots[id];
    if (!leg) return;
    const wheels = leg.children.filter(c => c.userData.channel === "wheels");
    // Rebuilt Concorde explicitly marks the moving bogie, axles and brakes.
    // Older exports still rely on the original mesh range.
    let hardware = leg.children.filter(c => c.userData.truckHardware);
    if (!hardware.length) hardware = leg.children.slice(first,end);
    if (wheels.length < 2 || hardware.length < end-first || !hardware.every(c => c.isMesh)) return;
    const joint = new THREE.Group();
    for (const wheel of wheels) joint.position.add(wheel.position);
    joint.position.divideScalar(wheels.length);
    // Concorde's beam and axles share a telescoping stroke.
    const slide = wheels[0].userData.slide;
    if (slide) joint.userData.slide = {...slide, base:joint.position.clone()};
    leg.add(joint);
    for (const c of [...hardware, ...wheels]){
      c.position.sub(joint.position);
      delete c.userData.slide;
      joint.add(c);
    }
    trucks.push({joint, pitch:degrees*Math.PI/180});
  }
  for (const side of ["L","R"]){
    switch (modelId){
      case "a300b2": case "a300b4": case "a306": case "a312": case "a313":
      case "b77wsf": case "il963": case "tu214":
      case "a342": case "a343": case "a345": case "a346": case "a380": case "b741": case "b742": case "b743": case "b74s": case "b744": case "b752": case "b762": case "b763":
      case "b764": case "b772": case "b773": case "b772er": case "b77l": case "b77w": case "b788": case "b789":
      case "a332": case "a333": case "beluga": case "b753": case "b748":
      case "b701": case "b701b": case "b702": case "b703": case "b707": case "b703c": case "b704":
      case "dc1010": case "dc1040": case "dc10": case "md11": case "belugaxl": case "c929": case "c939": case "an8": case "an10": case "an12":
      case "an22": case "an70": case "an71": case "an72": case "an74": case "an124": case "an178":
      case "b779": case "b77f": case "b78x": case "b763f":
      case "a338": case "a339": case "a359": case "dreamlifter": {
        const joint = pivots["bogie_"+side];
        if (joint) trucks.push({joint, pitch:joint.userData.angle, native:true});
        break;
      }
      case "a35k": beam("gear_"+side,6,10,4); break;
      case "concorde": beam(side==="L" ? "main_gear_-1" : "main_gear_1",3,4,-8); break;
    }
  }
  // Cache tyre vertices, or the lower hull of fixed and gearless models. Only
  // the small set of moving wheels needs full matrix projection during the roll.
  const tyres = [], rollers = [], hull = new Map();
  for (const leg of Object.values(pivots)){
    if (leg.userData.channel !== "wheels") continue;
    // Bind coordinates are in aircraft space with the runway at y=0.
    // Axle height gives the rolling radius even on rigs without wheelRadius.
    // Keep raised glider outriggers in the clearance check, but don't spin them.
    let grounded = false;
    leg.traverse(c => {
      if (!c.isMesh) return;
      tyres.push(c);
      if (grounded) return;
      const xyz=c.geometry.attributes.position.array;
      for (let i=1;i<xyz.length;i+=3){
        if (xyz[i]<.005){ grounded=true; break; }
      }
    });
    const {axis,base} = leg.userData;
    if (grounded && base.y>0) rollers.push({leg,axis,rate:-Math.sign(axis.z)/base.y});
  }
  if (!tyres.length){
    for (const group of Object.values(groups)) group.traverse(c => {
      if (!c.isMesh || c.userData.rotorDisc || group.userData.internal) return;
      const p=c.geometry.attributes.position.array;
      for (let i=0;i<p.length;i+=3){
        const key=Math.floor(p[i]*100), pt=hull.get(key);
        if (!pt || pt.y>p[i+1]) hull.set(key,{x:p[i],y:p[i+1]});
      }
    });
  }
  // Level the body trucks while loaded. Their oleos compress relative to
  // the wing trucks according to the longitudinal offset, not tyre size.
  const auxiliary = [];
  function secondary(leg, axle, level){
    if (!leg || !axle || !pivots.bogie_L) return;
    const wing = pivots.bogie_L.userData.base, hub = axle.userData.base;
    auxiliary.push({leg, y:leg.position.y, dx:wing.x-hub.x, dy:hub.y-wing.y});
    if (level) trucks.push({joint:level, pitch:0, native:true});
  }
  if (["dc1040","dc10","md11","a342","a343","a345","a346","il963"].includes(modelId))
    secondary(pivots.gear_center, pivots.level_center || pivots.wheel_center, pivots.level_center);
  if (["a380","b741","b742","b743","b74s","b744","dreamlifter"].includes(modelId)) for (const side of ["L","R"]){
    const level = pivots["level_body_"+side] || pivots["body_level_"+side];
    secondary(pivots["gear_body_"+side],level,level);
  }
  function clearance(angle){
    let low=Infinity;
    const sin=Math.sin(angle), cos=Math.cos(angle);
    for (const {x,y} of hull.values()) low=Math.min(low,x*sin+y*cos);
    for (const mesh of tyres){
      mesh.updateWorldMatrix(true,false);
      const e=mesh.matrixWorld.elements, p=mesh.geometry.attributes.position.array;
      const dy=e[13]-airplane.position.y;
      // Reuse Three's culling sphere to skip hubs and hardware above the
      // current contact. Test the full mesh if no bounds have been built yet.
      const sphere=mesh.geometry.boundingSphere;
      if (sphere){
        const {x,y,z}=sphere.center;
        const gap=e[1]*x+e[5]*y+e[9]*z+dy-low;
        if (gap>0 && gap*gap>sphere.radius**2*(e[1]**2+e[5]**2+e[9]**2)) continue;
      }
      for (let i=0;i<p.length;i+=3){
        const y=e[1]*p[i]+e[5]*p[i+1]+e[9]*p[i+2]+dy;
        if (y<low) low=y;
      }
    }
    return Number.isFinite(low) ? -.039-low : 0;
  }
  return {
    roll(distance){
      // Absolute travel keeps each axle in phase across missed frames.
      for (const {leg,axis,rate} of rollers) leg.quaternion.setFromAxisAngle(axis,distance*rate);
    },
    pose(angle, time, gear){
      // Semi-levered gear rotates about the aft axle before lift-off.
      // Blend to the free-hanging pitch, then hand back to the retraction cam.
      const rearPivot = ["b78x","b779","b77w","b77wsf"].includes(modelId);
      const free = Math.max(rearPivot ? .55*smooth((time-4.7)/1.3) : 0, smooth((time-6)/.72));
      if (gear < .089) for (const {leg,y,dx,dy} of auxiliary)
        leg.position.y = y + (dx*Math.tan(angle) + dy*(1/Math.cos(angle)-1))*(1-free);
      for (const {joint,pitch,native} of trucks){
        if (native && gear>=.089) continue;
        const stow = native ? 1 : 1-smooth(gear/.145);
        joint.rotation.z = (free*pitch - (1-free)*angle)*stow;
      }
    },
    reset(){
      for (const {joint} of trucks) joint.rotation.z=0;
      for (const {leg,y} of auxiliary) leg.position.y=y;
    },
    clearance
  };
}

// Visual percentages only, not N1 limits. A translating sleeve (or bucket)
// must wait at either lock until the fan has wound down to idle.
function reverseLimit(reverse){
  if (!reverse || (reverse.now===0 && reverse.target===0)) return 100;
  return reverse.now===1 && reverse.target===1 ? 70 : 18;
}
function reverseSequence(reverse, speed, elapsed, blocked=false){
  const limit=reverseLimit(reverse);
  const next=Math.max(limit,speed-82*elapsed);
  let position=reverse?.now ?? 0;
  if (reverse && speed<=limit && (!blocked || !reverse.target)){
    const diff=reverse.target-position;
    const travel=elapsed/(reverse.seconds||1/1.35);
    if (!reverse.target || !reverse.waitIdle)
      position=Math.abs(diff)<=travel ? reverse.target : position+Math.sign(diff)*travel;
  }
  return {speed:Math.min(speed,next), position};
}

// Conflicting commands must return to neutral before the next part moves.
// Use actual positions as well as targets so a quick reversal stays safe.
function coupledControl(meta,id){
  if (meta?.entryFlapLock){
    if (id==="cabin_doors") return "flaps";
    if (id==="flaps") return "cabin_doors";
  }
  if (meta?.slatCowlLock){
    if (id==="slats") return "fan_cowl";
    if (id==="fan_cowl") return "slats";
  }
  if (meta?.nestedAirstair){
    if (id==="main_cargo") return "cabin_doors";
    if (id==="cabin_doors") return "main_cargo";
  }
  if (meta?.baggageSliderLock){
    if (id==="cargo_aft") return "cabin_doors";
    if (id==="cabin_doors") return "cargo_aft";
  }
  if (meta?.aftDoorOverlap){
    if (id==="cargo_aft") return "cargo_fwd";
    if (id==="cargo_fwd") return "cargo_aft";
  }
  if (meta?.flapDoorLock){
    if (id==="cargo_aft") return "flaps";
    if (id==="flaps") return "cargo_aft";
  }
  if (meta?.betaProp){
    if (id==="reverse") return "pitch";
    if (id==="pitch") return "reverse";
  }
}

// Blade pitch pivots supply the actual blade count, disc axis and swept radius.
// GLB playback is slowed for inspection. At full slider travel use the
// documented powered rotor speed and ratios when supplied by the airframe.
function prepareRotorTrails(rotors, meta){
  const propeller = !meta.rotorcraft;
  const rpm = meta.mainRpm ?? THREE.MathUtils.clamp(4000 / (meta.mainDiameter || 13.8), 240, 530);
  for (const rotor of rotors){
    const {pivot, bladeCount} = rotor;
    const freeDisc = meta.gyroplane && rotor.id==="autorotor";
    const tail = rotor.id === "tailshaft";
    if (!propeller) {
      const blower = rotor.id === "fan" && meta.blowerRatio;
      const ratio = blower || (tail ? meta.tailRatio ?? 5.1 : 1);
      rotor.rate = Math.sign(rotor.rate) * rpm * Math.PI/30 * ratio;
      if (blower) continue; // internal cooling fan, no external rotor disc
    }
    const channel = propeller ? "pitch" : tail ? "yaw" : "collective";
    let grips = pivot.children.filter(c => c.userData.channel === channel);
    const folding = propeller && pivot.children.some(c=>c.userData.channel==="prop_fold");
    if(folding) grips=pivot.children.flatMap(c=>c.children.filter(g=>g.userData.channel===channel));
    if(freeDisc) grips=pivot.children.filter(c=>c.userData.channel==="teeter");
    // On reversible props, a concentric beta hinge may carry each pitch
    // bearing. Leave the bearing solid and fade only the blade meshes.
    if (propeller && meta.betaProp && !grips.length) {
      grips = pivot.children
        .filter(c => c.userData.channel === "reverse" && c.position.lengthSq() < 1e-7)
        .flatMap(c => c.children.filter(g => g.userData.channel === channel));
    }
    const fixed = propeller && !grips.length ? pivot.children.filter(x=>x.userData.fixedBlade) : [];
    // Never assume an offset gearbox shares its rotor's origin.
    if (propeller && !fixed.length && !freeDisc && !folding && (!grips.length ||
        (meta.rotorRows !== 2 && grips.length !== meta.propellerBlades) ||
        grips.some(g => g.position.lengthSq()>1e-7 || Math.abs(g.userData.axis.dot(pivot.userData.axis))>.001))) continue;
    // Contra-rotating stages can have different counts (8+6 on the An-70).
    const count = freeDisc ? 2 : bladeCount || grips.length || (fixed.length ? meta.propellerBlades : 0);
    if (!count) continue;
    const blades = fixed;
    if (grips.length){
      for (const grip of grips) blades.push(...grip.children.filter(c => c.isMesh));
    } else if (!propeller) {
      // The legacy helicopter's shaft contains its rigid blades directly.
      blades.push(...pivot.children.slice(tail ? 0 : 1));
    }
    const {axis,base} = pivot.userData;
    const sample = new THREE.Vector3();
    let radius = 0;
    const spoke = new THREE.Vector3();
    for (const blade of blades){
      blade.userData.rotorBlade = true;
      const p = blade.geometry.attributes.position;
      for (let i=0; i<p.count; i++){
        sample.fromBufferAttribute(p,i).sub(base);
        sample.addScaledVector(axis,-sample.dot(axis));
        const r = sample.length();
        if (r>radius) {radius=r; spoke.copy(sample);}
      }
    }
    if (!radius) continue;
    // One ring per shaft, attached in local space, so even a canted tail
    // fan follows the airframe. No full-screen blur or duplicated blades.
    const x = (freeDisc || folding) ? spoke.normalize() : grips[0]?.userData.axis.clone() || spoke.normalize();
    const y = new THREE.Vector3().crossVectors(axis,x).normalize();
    const redStripe = meta.model==="extrang" ||
      (tail && meta.model==="h130");
    const stripe = redStripe ? [.89,.012,.019] :
      tail && meta.model==="h125" ? [.86,.91,.98] : [.98,.76,.28];
    const material = new THREE.ShaderMaterial({
      transparent:true, depthWrite:false, side:THREE.DoubleSide,
      uniforms:{
        fade:{value:0}, sweep:{value:0}, blades:{value:count*Math.sign(rotor.rate)},
        tip:{value:grips.length || fixed.length ? 1 : 0}, highlight:{value:0},
        paint:{value:new THREE.Color(...stripe)}
      },
      vertexShader:`
        varying vec2 polar;
        void main(){
          polar = uv*2.0-1.0;
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0);
        }`,
      fragmentShader:`
        varying vec2 polar;
        uniform float fade, sweep, blades, tip, highlight;
        uniform vec3 paint;
        void main(){
          float r = length(polar);
          float a = -atan(polar.y,polar.x)*blades/6.2831853;
          float trailing = fract(a);
          float edge = (1.0-trailing)/(.008+.057*sweep);
          float streak = exp(-4.0*trailing/(0.14+sweep)) + exp(-edge*edge);
          float coat = smoothstep(.938,.950,r)*(1.0-smoothstep(.971,.982,r))*tip;
          float rim = smoothstep(.966,.989,r);
          float disc = smoothstep(.15,.90,sweep);
          float density = mix(.13,.245,disc) + .085*(1.0-r) + .088*rim;
          float alpha = density*disc + streak*mix(.72,.12,disc) + coat*.15;
          vec3 tint = mix(vec3(.047,.082,.127),paint,coat*.91);
          tint += vec3(.13,.26,.43)*highlight;
          gl_FragColor = vec4(tint, fade*alpha*(1.0-smoothstep(.991,1.,r)));
        }`
    });
    const disc = new THREE.Mesh(new THREE.RingGeometry(radius*(propeller ? .15 : tail ? .17 : .115),radius,128),material);
    disc.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x,y,axis));
    disc.userData.rotorDisc = true;
    disc.visible = false;
    disc.raycast = () => {};
    pivot.add(disc);
    rotor.disc = disc;
    rotor.blades = blades;
    rotor.tail = tail;
  }
}

// Project the cyclic onto each blade's current radial axis. Idealised quarter-turn
// phase lead. Use signed rotor direction and retain the rig's hard travel stops.
function cyclicFeather(rotor, collective, roll, aft){
  const c=Math.cos(rotor.phase),s=Math.sin(rotor.phase);
  const mast=rotor.pivot.userData.axis;
  const gain=.22*Math.sign(rotor.rate)/Math.max(1,Math.hypot(roll,aft));
  for(const blade of rotor.pivot.children){
    const {axis,angle,channel}=blade.userData;
    if(channel!=="collective")continue;
    const f=axis.x*mast.y-axis.y*mast.x, r=axis.z;
    const delta=gain*((f*c+r*s)*roll+(r*c-f*s)*aft);
    blade.quaternion.setFromAxisAngle(axis,angle*Math.max(0,Math.min(1,collective+delta)));
  }
}

function animateRotor(rotor, fraction, seconds){
  if (fraction>0){
    const dt = Math.min(rotor.disc ? .25 : .05,seconds);
    rotor.phase = (rotor.phase + dt * rotor.rate * fraction) % (2*Math.PI);
    rotor.pivot.quaternion.setFromAxisAngle(rotor.pivot.userData.axis,rotor.phase);
  }
  if (!rotor.disc || rotor.lastFraction === fraction) return;
  rotor.lastFraction = fraction;
  // Tail blades cross the same sight line more often, so their trails merge earlier.
  const speed = Math.min(1, fraction * (rotor.tail ? 2.6 : 1));
  const fade = THREE.MathUtils.smoothstep(speed,.065,.48);
  const solid = 1-THREE.MathUtils.smoothstep(speed,.11,.72);
  rotor.disc.visible = fade>0;
  rotor.disc.material.uniforms.fade.value = fade;
  rotor.disc.material.uniforms.sweep.value = speed;
  for (const blade of rotor.blades){
    blade.visible = solid>0;
    blade.material.opacity = solid;
    blade.material.transparent = solid<1;
    blade.material.depthWrite = solid===1;
  }
}

function fail(html){
  overlayTag.textContent = "LOAD ERROR";
  overlayTag.style.animation = "none";
  overlayMsg.innerHTML = html;
}

// Rapid changes of iframe can interrupt a request to the local preview.
// Retry a transient GET once. A missing model or malformed file stays an error.
async function fetchViewerJson(url){
  for(let attempt=0; ;attempt++){
    try{
      const res=await fetch(url);
      if(res.ok)return await res.json();
      if(res.status<500 || attempt)throw Error(url+" HTTP "+res.status);
    }catch(error){
      if(attempt || !(error instanceof TypeError))throw error;
    }
    await new Promise(done=>setTimeout(done,260));
  }
}

function loadData(){
  // 編輯器的本機暫存優先（讓「預覽」即時反映編輯結果）
  const local = localStorage.getItem("hangar_edit_" + MODEL_ID);
  const url=`data/${MODEL_ID}.json?v=${["f70","f100"].includes(MODEL_ID) ? 572 : 563}`;
  if (local){
    try {
      const draft=JSON.parse(local);
      if(draft && typeof draft==="object"){
        // Older edits predate the cutaway. Keep local text and photos, and
        // look up only the installation flag. Never rewrite the local draft.
        if(draft.interior)return Promise.resolve(draft);
        return fetchViewerJson(url).then(data=>data.interior ? {...draft,interior:data.interior} : draft)
          .catch(()=>draft);
      }
    } catch {}
  }
  return fetchViewerJson(url);
}

// 3D 模型是可選的（尚未建模的機型只有規格文案，
// 見 fleet.json 的 has3d:false）——models/<id>.json 404 時不當作致命錯誤，
// 一律 fallback 成空殼模型，讓 init() 照常畫出規格抽屜，只是場景裡沒有
// 機身可看（PARTS/PART_ORDER 也一併 fallback 成空，見 init() 開頭）。
Promise.all([
  loadData(),
  fetchViewerJson(`models/${MODEL_ID}.json?v=${window.aircraftAssetVersion(MODEL_ID,565)}`).catch(() => null),
  fetchViewerJson("models/yaw-kit.json?v=570").then(rows=>rows[MODEL_ID]).catch(e=>console.warn("Trim kit unavailable",e))
]).then(([DATA, MODEL, kit]) => {
  if(MODEL) FlightControls.installYaw(MODEL,kit);
  init(DATA, MODEL || { parts: {}, anchors: {}, meta: {} });
})
  .catch(error => {
    console.error("Viewer initialization failed",MODEL_ID,error);
    fail(I18N.t("viewer.loaderror").replace("{id}", MODEL_ID));
    if (["localhost","127.0.0.1"].includes(location.hostname))
      overlayMsg.append(document.createTextNode(" "+String(error)));
  });

function init(DATA, MODEL){
  if (MODEL_ID === "a359") {
    const interior = document.getElementById("deck-interior");
    const label = () => interior.textContent = I18N.field({zh:"駕駛艙 3D", en:"3D flight deck", ja:"3D コックピット"});
    label();
    interior.hidden = false;
    document.addEventListener("langchange", label);
  }
  const has3D = !!(MODEL.parts && Object.keys(MODEL.parts).length);
  // Feathering and beta are opposite rotations about the same blade grip.
  // Preserve the old blade meshes and neutral pose for the ATR series and An-132 demonstrator.
  if (["atr42","atr72","atr72f","an132"].includes(MODEL_ID) && MODEL.surfaces &&
      !MODEL.controls.some(c=>c.id==="reverse")){
    MODEL.meta.betaProp=true;
    MODEL.controls.push({id:"reverse",min:0,max:1,step:.01,
      label:{zh:"反槳",en:"Reverse pitch",ja:"リバースピッチ"}});
    MODEL.surfaces=MODEL.surfaces.flatMap(j=>{
      if(j.channel!=="pitch")return [j];
      const id="beta-"+j.id;
      return [{id,channel:"reverse",part:j.part,pv:j.pv,ax:j.ax,parent:j.parent,
        angle:-Math.sign(j.angle)*Math.PI/6,e:[]},{...j,parent:id}];
    });
  }
  // Span in viewer units. The original ASK 21 predates the sailplane metadata.
  const ground=FlightControls.pedalSetup(MODEL_ID, MODEL);
  const surfaceSigns=FlightControls.surfaceSigns(MODEL);
  const gliderSpan = MODEL.meta?.sailplane || (MODEL_ID === "ask21" ? 24.38 : 0);
  const PARTS = DATA.parts || {};
  const PART_ORDER = DATA.partOrder || Object.keys(PARTS);

  // 記錄最近瀏覽（供列表頁顯示），最多保留 10 筆、最新在前
  try {
    const recent = JSON.parse(localStorage.getItem("hangar_recent") || "[]")
      .filter(id => id !== MODEL_ID);
    recent.unshift(MODEL_ID);
    localStorage.setItem("hangar_recent", JSON.stringify(recent.slice(0, 10)));
  } catch {}
  const F = v => I18N.field(v);   // 內容欄位多語言取值

  document.title = `${I18N.specValue(I18N.field(DATA.title))} — SKY ARCHIVE`;
  document.getElementById("craft-title").textContent = I18N.specValue(I18N.field(DATA.title));
  document.getElementById("craft-sub").textContent = I18N.specValue(I18N.field(DATA.sub)) || "";
  document.getElementById("credit").textContent = !has3D
    ? I18N.t("viewer.no3d")
    : (MODEL.meta && MODEL.meta.source) ? `3D MODEL: ${MODEL.meta.source}` : "";
  I18N.apply();

  /* ── Three.js 場景 ── */
  const canvas = document.getElementById("scene");
  const renderer = new THREE.WebGLRenderer({canvas, antialias:true, alpha:true, preserveDrawingBuffer:true});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(45, 1, 0.1, 200);

  const atmosphere = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: {
      zenith: {value:new THREE.Color()}, horizon: {value:new THREE.Color()},
      ground: {value:new THREE.Color()}, glow: {value:new THREE.Color()},
      lightDir: {value:new THREE.Vector3()}, night: {value:0}, cloudiness: {value:0}
    },
    vertexShader: `
      varying vec3 skyRay;
      void main(){
        skyRay = position;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }`,
    fragmentShader: `
      uniform vec3 zenith, horizon, ground, glow, lightDir;
      uniform float night, cloudiness;
      varying vec3 skyRay;

      float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float noise(vec2 p){
        vec2 i = floor(p), f = fract(p);
        f = f * f * (3.0 - 2.0 * f);
        return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x),
                   mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
      }
      void main(){
        vec3 ray = normalize(skyRay);
        float elevation = ray.y;
        float facing = max(0.0, dot(ray, lightDir));
        vec3 color = mix(horizon, zenith, pow(clamp(elevation, 0.0, 1.0), .60));
        color = mix(color, ground, smoothstep(0.015, .40, -elevation));
        color += glow * pow(facing, mix(9.0, 110.0, night)) * mix(.42, .32, night);
        if (elevation > .01){
          vec2 cloudPlane = ray.xz / (elevation + .19) * vec2(2.1, 3.8);
          float density = noise(cloudPlane) * .56 + noise(cloudPlane * 2.1) * .29 + noise(cloudPlane * 4.3) * .15;
          float cloud = smoothstep(.48, .74, density) * smoothstep(.015, .14, elevation) * cloudiness;
          vec3 litCloud = mix(horizon, vec3(.94, .96, 1.0), .78);
          litCloud = mix(litCloud, glow * .65 + horizon * .48, pow(facing, 9.0) * .65);
          color = mix(color, litCloud, cloud);
          if (night > .5){
            vec2 stars = vec2(atan(ray.z, ray.x), asin(elevation)) * 110.0;
            float seed = hash(floor(stars));
            float dotSize = 1.0 - smoothstep(.08, .29, length(fract(stars) - .5));
            color += vec3(.77, .86, 1.0) * dotSize * smoothstep(.982, 1.0, seed) * smoothstep(.03, .22, elevation);
          }
          float disc = smoothstep(.99962, .99986, facing);
          color = mix(color, mix(vec3(1.0, .93, .76), vec3(.8, .86, .98), night), disc * (1.0 - cloud * .65));
        }
        gl_FragColor = vec4(color, 1.0);
      }`
  });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(90, 24, 12), atmosphere);
  sky.renderOrder = -1;
  scene.add(sky);

  const hemi = new THREE.HemisphereLight(0xcfe4ff, 0x1a2436, 0.9);
  scene.add(hemi);
  const key = new THREE.DirectionalLight(0xfff2df, 0.95);
  key.position.set(6, 9, 5);
  scene.add(key);
  const rim = new THREE.DirectionalLight(0x6fd3ef, 0.35);
  rim.position.set(-7, 4, -6);
  scene.add(rim);

  function themeColor(varName, fallback){
    const v = getComputedStyle(document.documentElement).getPropertyValue(varName).trim();
    return v || fallback;
  }
  const grid = new THREE.PolarGridHelper(9, 16, 5, 48,
    new THREE.Color(themeColor("--scene-grid", "#24344d")),
    new THREE.Color(themeColor("--scene-grid2", "#1a2740")));
  grid.material.transparent = true;
  scene.add(grid);

  const shadowCanvas = document.createElement("canvas");
  shadowCanvas.width = shadowCanvas.height = 64;
  const shadowContext = shadowCanvas.getContext("2d");
  const shadowGradient = shadowContext.createRadialGradient(32, 32, 6, 32, 32, 32);
  shadowGradient.addColorStop(0, "#000");
  shadowGradient.addColorStop(.65, "rgba(0,0,0,.45)");
  shadowGradient.addColorStop(1, "rgba(0,0,0,0)");
  shadowContext.fillStyle = shadowGradient;
  shadowContext.fillRect(0, 0, 64, 64);
  const shadow = new THREE.Mesh(
    new THREE.PlaneGeometry(10, 10),
    new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(shadowCanvas), transparent:true, depthWrite:false})
  );
  shadow.rotation.x = -Math.PI/2;
  scene.add(shadow);

  /* ── 建立模型 ── */
  function b64ToArray(b64, Type){
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    return new Type(bytes.buffer);
  }

  let liveryTex = null;
  if (MODEL.texture){
    liveryTex = new THREE.TextureLoader().load(MODEL.texture + (MODEL.texture.startsWith("models/textures/") ? "?v=442" : ""));
    liveryTex.flipY = false;          // glTF UV 原點在左上
    liveryTex.anisotropy = 4;
  }

  const airplane = new THREE.Group();
  scene.add(airplane);
  // A kneeling airframe turns around a body-fixed axle, independently of
  // the viewer's yaw and the takeoff presentation's rotation and heave.
  const kneelPivot = MODEL.meta?.kneelPivot && new THREE.Vector3(...MODEL.meta.kneelPivot);
  const body = kneelPivot ? new THREE.Group() : airplane;
  if (kneelPivot) airplane.add(body);
  const partGroups = {};

  function byteLength(str){
    return Math.floor(str.length * .75) - (str.endsWith("==") ? 2 : str.endsWith("=") ? 1 : 0);
  }
  function writePositions(e,pos,start){
    const q = b64ToArray(e.q,Uint16Array);
    const [ox,oy,oz]=e.qo, [sx,sy,sz]=e.qs;
    for (let i=0; i<q.length; i+=3){
      pos[start+i]   = q[i]*sx+ox;
      pos[start+i+1] = q[i+1]*sy+oy;
      pos[start+i+2] = q[i+2]*sz+oz;
    }
    return q.length;
  }
  function writeUV(e,uv,start){
    const q=b64ToArray(e.u,Uint16Array);
    for (let i=0;i<q.length;i++) uv[start+i]=q[i]/65535;
  }

  // Batch v2 siblings only within one part or pivot. Never weld vertices.
  // Separate texture layouts, picking targets, cutouts and sliding strokes.
  const batchRigid = MODEL.meta?.rigidBatches ?? (MODEL.meta?.format === 2 || !!kneelPivot);
  // Keep existing artist-authored batches. Newly batched aircraft share
  // one paint per group instead of allocating another float3 per vertex.
  const byPaint = !MODEL.meta?.rigidBatches && !kneelPivot;
  function drawEntries(entries){
    if (!batchRigid || entries.length < 2) return entries;
    const buckets = new Map(), result = [];
    for (const e of entries){
      // Glazing needs independent depth sorting. Spinner paint has its own glow.
      if (!e.q || e.c[3] < 1 || e.name?.startsWith("Spinner spiral ")){
        result.push(e);
        continue;
      }
      const key = JSON.stringify([e.detailPart, !!e.t, !!e.u, e.alphaTest || 0,
        e.slide, e.slideStart || 0, e.slideEnd ?? 1, byPaint ? e.c : null]);
      let group = buckets.get(key);
      const vertices=byteLength(e.q)/6;
      if (!group || (byPaint && group.vertices+vertices>65535)){
        group = {pieces:[],vertices:0};
        buckets.set(key, group);
        result.push(group.pieces);
      }
      group.pieces.push(e);
      group.vertices+=vertices;
    }
    return result.map(batch => {
      if (!Array.isArray(batch)) return batch;
      if (batch.length === 1) return batch[0];
      const {detailPart, t, alphaTest, slide, slideStart, slideEnd} = batch[0];
      return {batch, c:[1,1,1,1], detailPart, t, alphaTest, slide, slideStart, slideEnd};
    });
  }

  // Blender splits sharp edges. In v2 each horizontal strip of the lining
  // also shares its vertices with the thin top/bottom caps. Average only
  // the curved side faces across adjoining strips, never the end caps.
  function smoothCabinWalls(geo, batch){
    const pos = geo.attributes.position, normal = geo.attributes.normal;
    const faces = geo.index.array;
    const a = new THREE.Vector3(), b = new THREE.Vector3(), cross = new THREE.Vector3();
    let start = 0;
    for (const item of batch){
      const end = start + byteLength(item.i)/item.iw;
      if (/^Lift\d+ cabin lining (ivory|liner)$/.test(item.name)){
        const shared = new Map(), normals = new Map();
        for (let j=start; j<end; j+=3){
          const i=faces[j], u=faces[j+1], v=faces[j+2];
          a.fromBufferAttribute(pos,i);
          b.fromBufferAttribute(pos,u).sub(a);
          cross.fromBufferAttribute(pos,v).sub(a).cross(b).negate();
          if (Math.abs(cross.z) < 1e-9) continue;
          for (const n of [i,u,v]){
            const key = [pos.getX(n),pos.getY(n),pos.getZ(n)].join();
            if (!shared.has(key)) shared.set(key,new THREE.Vector3());
            normals.set(n, shared.get(key).add(cross));
          }
        }
        for (const [i,n] of normals) normal.setXYZ(i,...n.normalize().toArray());
      }
      start = end;
    }
  }

  function makeMesh(e){
    const geo = new THREE.BufferGeometry();
    let paint=e.c;
    // Pre-size buffers from the base64 length. Decode each piece directly
    // into its final range so mobile browsers need no second whole mesh.
    if (e.batch){
      const first = e.batch[0].c;
      const uniform = e.batch.every(p => p.c[0]===first[0] && p.c[1]===first[1] && p.c[2]===first[2]);
      const size = e.batch.reduce((n,p)=>n+byteLength(p.q)/2,0);
      const pos = new Float32Array(size);
      const colour = uniform ? null : new Float32Array(size);
      const uv = e.batch[0].u ? new Float32Array(size/3*2) : null;
      const Index = size / 3 > 65535 ? Uint32Array : Uint16Array;
      const indices = new Index(e.batch.reduce((n,p)=>n+byteLength(p.i)/p.iw,0));
      let start=0, offset=0;
      for (const part of e.batch){
        const count = writePositions(part,pos,start);
        const index = b64ToArray(part.i,part.iw===4 ? Uint32Array : Uint16Array);
        const base = start/3;
        for (let i=0;i<index.length;i++) indices[offset++]=index[i]+base;
        if (uv) writeUV(part,uv,base*2);
        if (colour){
          const [r,g,b]=part.c;
          for (let i=start; i<start+count; i+=3){
            colour[i]=r; colour[i+1]=g; colour[i+2]=b;
          }
        }
        start+=count;
      }
      geo.setIndex(new THREE.BufferAttribute(indices,1));
      geo.setAttribute("position",new THREE.BufferAttribute(pos,3));
      if (uv) geo.setAttribute("uv",new THREE.BufferAttribute(uv,2));
      if (colour) geo.setAttribute("color",new THREE.BufferAttribute(colour,3));
      else paint=first;
    } else if (e.q){
      const pos = new Float32Array(byteLength(e.q)/2);
      writePositions(e,pos,0);
      geo.setAttribute("position",new THREE.BufferAttribute(pos,3));
      if (e.u){
        const uv = new Float32Array(byteLength(e.u)/2);
        writeUV(e,uv,0);
        geo.setAttribute("uv",new THREE.BufferAttribute(uv,2));
      }
    } else {   // v1 舊格式（float32 位置）
      geo.setAttribute("position", new THREE.BufferAttribute(b64ToArray(e.p, Float32Array), 3));
      if (e.u) geo.setAttribute("uv", new THREE.BufferAttribute(b64ToArray(e.u, Float32Array), 2));
    }
    if (!e.batch) geo.setIndex(new THREE.BufferAttribute(b64ToArray(e.i, e.iw === 4 ? Uint32Array : Uint16Array), 1));
    geo.computeVertexNormals();
    if (e.cabin) smoothCabinWalls(geo,e.batch);
    const alpha = e.c[3] !== undefined ? e.c[3] : 1;
    const m = new THREE.MeshStandardMaterial({
      vertexColors: !!geo.attributes.color, color: new THREE.Color(paint[0], paint[1], paint[2]),
      map: (e.t && liveryTex) ? liveryTex : null,
      metalness: 0.15, roughness: 0.55, side: THREE.DoubleSide,
      alphaTest: e.alphaTest || 0, transparent: alpha < 1, opacity: alpha, depthWrite: alpha >= 1
    });
    return new THREE.Mesh(geo, m);
  }

  const cabinMeshes = [];
  for (const [pid, entries] of Object.entries(MODEL.parts)){
    const g = new THREE.Group();
    g.userData.partId = pid;
    g.userData.anchor = new THREE.Vector3(...(MODEL.anchors[pid] || [0,1,0]));
    // Internal equipment is highlighted through the skin only on selection.
    // Its hotspot and explanation chip stay reachable without blocking exterior picks.
    g.userData.internal = PARTS[pid]?.internal === true;
    g.visible = !g.userData.internal;
    let exterior=entries;
    // Separate the access cutaway from the skin, including in batched models.
    if (pid==="fuselage" && MODEL.meta?.rudderLinkage){
      for(const side of new Set(entries.map(e=>e.yawMount).filter(Boolean))){
        const mount=makeMesh({batch:entries.filter(e=>e.yawMount===side),c:[1,1,1,1]});
        mount.userData.linkage=side;
        g.add(mount);
      }
      exterior=entries.filter(e=>!e.yawMount);
    }
    if (pid==="fuselage" && MODEL.meta?.cabinSection){
      const inside=e=>e.interior || /^Lift[124] (cabin lining|overhead|economy) /.test(e.name);
      exterior=entries.filter(e=>!inside(e));
      // Keep structural and cabin vertices separate so the interior can
      // be culled as one draw during flight and exterior inspections.
      const batch=entries.filter(inside);
      if (batch.length){
        const mesh=makeMesh({batch,c:[1,1,1,1],cabin:true});
        mesh.visible=false;
        mesh.raycast=()=>{};
        cabinMeshes.push(mesh);
        g.add(mesh);
      }
    }
    for (const e of drawEntries(exterior)) {
      const mesh = makeMesh(e);
      if (g.userData.internal) {
        Object.assign(mesh.material, {
          side: THREE.FrontSide, transparent: true, opacity: .84,
          depthWrite: false, depthTest: false
        });
        mesh.renderOrder = 5;
        mesh.raycast = () => {};
      }
      g.add(mesh);
    }
    body.add(g);
    partGroups[pid] = g;
  }

  // ── 可動操縱面：各片建鉸鏈 pivot，掛在主翼群組下（拾取／高亮歸主翼）──
  const surfaces = [];
  const engineRotors = [];
  // A folding assembly can carry a second selectable part (A5 tip).
  const remoteParts = new Map();
  const pivotById = {};   // surfaces[].parent：鉸鏈可掛在另一組鉸鏈下（擺尾上的方向舵、保持水平的輪架）
  if (MODEL.surfaces){
    for (const s of MODEL.surfaces){
      const parent = partGroups[s.part || "wing"];
      if (!parent) continue;
      const pivot = new THREE.Group();
      pivot.position.set(s.pv[0], s.pv[1], s.pv[2]);
      pivot.userData = { type: s.t, side: s.sd, channel: s.channel, angle: s.angle, start: s.start || 0, motion: s.motion, pitchBias: s.pitchBias, visibleFrom: s.visibleFrom,
        axis: new THREE.Vector3(s.ax[0], s.ax[1], s.ax[2]).normalize(),
        base: new THREE.Vector3(s.pv[0], s.pv[1], s.pv[2]) };
      // Keep each panel, jack and piston on the same side of the roll mixer.
      if (MODEL.meta?.rollSpoilersAt && s.channel === "spoilers")
        pivot.userData.rollSide = s.id.startsWith("brake_R") ? 1 : -1;
      if (MODEL.meta?.rollSpoilerDeadband != null && s.channel === "spoilers")
        pivot.userData.rollSide = /^brake_\d+R/.test(s.id) ? 1 : -1;
      // Fixed-pitch propellers have no pitch pivot. Batch the spinner and
      // hardware separately so the shaft stays solid at full speed.
      const fixedBlade = e => /^(?:Catto|Erosion strip|Sensenich blade|AS2F1 blade|Prop blade)(?:\.|$)/.test(e.name);
      const fixed = s.rpm && MODEL.meta?.propellerBlades &&
        !MODEL.surfaces.some(child=>child.parent===s.id) ? s.e.filter(fixedBlade) : [];
      // A bogie and a sliding piston share the leg stroke, but only the
      // bogie tilts on liftoff. Keep them in separate rigid batches.
      const truck = s.e.filter(e=>e.truckHardware);
      // takeoffSupport.beam still reparents A35K mesh slots 6–9 at liftoff.
      // Keep the source children on these two legs until the rig tags its axles.
      const legacyBeam = MODEL_ID==="a35k" && /^gear_[LR]$/.test(s.id) && !truck.length;
      const batches = legacyBeam ? s.e : truck.length
        ? [...drawEntries(s.e.filter(e=>!e.truckHardware)), ...drawEntries(truck)] : fixed.length
        ? [...drawEntries(s.e.filter(e=>!fixedBlade(e))), ...drawEntries(fixed)] : drawEntries(s.e);
      for (const e of batches){
        const mesh = makeMesh(e);
        if (fixed.length && fixedBlade(e.batch?.[0] || e)) mesh.userData.fixedBlade=true;
        if ((e.batch?.[0] || e).truckHardware) mesh.userData.truckHardware=true;
        // A small amount of diffuse fill keeps the narrow painted stripe
        // legible in the shaded fan duct, including at twilight.
        if (e.detailPart && partGroups[e.detailPart]){
          mesh.userData.partId = e.detailPart;
          if (!remoteParts.has(e.detailPart)) remoteParts.set(e.detailPart, []);
          remoteParts.get(e.detailPart).push(mesh);
        }
        if (s.rpm && e.name?.startsWith("Spinner spiral ")){
          mesh.userData.spinnerPaint = true;
          mesh.material.emissive.copy(mesh.material.color);
          mesh.material.emissiveIntensity = .25;
        }
        mesh.position.set(-s.pv[0], -s.pv[1], -s.pv[2]);   // 幾何相對樞紐
        if (e.slide) mesh.userData.slide = { delta: new THREE.Vector3(...e.slide),
          start: e.slideStart || 0, end: e.slideEnd || 1, base: mesh.position.clone() };
        pivot.add(mesh);
      }
      const host = s.parent && pivotById[s.parent];
      if (host) pivot.position.sub(host.userData.base);   // 母鉸鏈座標原點在它自己的樞紐
      if (s.payout) pivot.userData.payout = s.payout;
      if (s.linkage) pivot.userData.linkage=s.linkage;
      if (s.tether){
        // Both attachment pivots precede the spring and use body coordinates.
        const [a,b,length]=s.tether, unit=new THREE.Vector3(1,0,0);
        const start=pivotById[a], end=pivotById[b], delta=new THREE.Vector3();
        const local=pivot.position.clone().sub(start.userData.base);
        // A cascade drag link ends on the inner core, off the sleeve axis.
        const tip=s.fixedEnd ? new THREE.Vector3(...s.fixedEnd) : pivot.position.clone().addScaledVector(unit,length);
        if(end) tip.sub(end.userData.base);
        pivot.userData.fitEnds=()=>{
          pivot.position.copy(local).applyQuaternion(start.quaternion).add(start.position);
          delta.copy(tip);
          if(end) delta.applyQuaternion(end.quaternion).add(end.position);
          delta.sub(pivot.position);
          // A split ram has rigid halves. Align them from opposite ends,
          // letting the piston slide inside the barrel without stretching.
          const distance=delta.length();
          if(distance<1e-9)return;
          delta.multiplyScalar(1/distance);
          if(s.rigidAt==="end")pivot.position.addScaledVector(delta,distance-length);
          else if(!s.rigidAt)pivot.scale.x=distance/length;
          pivot.quaternion.setFromUnitVectors(unit,delta);
        };
      }
      if (s.springX) pivot.userData.springX=s.springX;
      if (s.travel) pivot.userData.travel = {base: pivot.position.clone(), delta: new THREE.Vector3(...s.travel), linear:s.linearTravel};
      if (s.slide && host) {
        pivot.userData.slide = {delta: new THREE.Vector3(...s.slide), base: pivot.position.clone(),
          start: s.slideStart || 0, end: s.slideEnd || 1};
      }
      (host || parent).add(pivot);
      if (s.id) pivotById[s.id] = pivot;
      if (Number.isFinite(s.rpm) && s.rpm !== 0){
        const reversible=MODEL_ID==="a380" ? s.id==="fan_L1"||s.id==="fan_R1" :
          MODEL_ID==="f900lx"||MODEL_ID==="f8x" ? s.id==="fan_C" : true;
        engineRotors.push({pivot, id:s.id, reversible, bladeCount:s.bladeCount, phase: 0, brakeChannel: s.brakeChannel, rate: s.rpm * Math.PI / 30});
      } else {
        surfaces.push(pivot);
      }
    }
  }

  // Store the material point in its hinge's rest frame (before folding).
  for (const [id,key] of Object.entries(MODEL.meta?.movingAnchors || {})){
    const hinge = pivotById[key], g = partGroups[id];
    if (hinge && g){
      g.userData.anchor.sub(hinge.userData.base);
      g.userData.anchorJoint = key;
    }
  }
  function worldAnchor(g, target){
    const frame = pivotById[g.userData.anchorJoint] || g;
    return target.copy(g.userData.anchor).applyMatrix4(frame.matrixWorld);
  }

  const propellerTrails = MODEL.meta?.revision >= 3 && MODEL.meta.propellerBlades;
  if (MODEL.meta?.rotorcraft || propellerTrails) prepareRotorTrails(engineRotors,MODEL.meta);

  // 展開角度：取材自 FlightGear 737NG 開源機模的實際操縱面偏轉角（GPL-2.0）
  // https://github.com/omega13a/737-Next-Generation Models/LWing.xml
  const DEPLOY = { flap: 0.52, slat: -0.44, spoiler: -0.79, aileron: 0.35 };
  // Fowler 平移：襟翼隨展開往後（-X）並略下（-Y）滑出、縫翼往前（+X）下伸
  const FOWLER = { flap: [-0.22, -0.05, 0], slat: [0.10, -0.05, 0] };
  let deployTarget = 0, deployNow = 0;
  const articulation = Object.fromEntries((MODEL.controls || []).map(c => [
    c.id, {target: 0, now: 0, min: c.min, max: c.max, label: c.label}
  ]));
  if (articulation.flaps && MODEL.meta?.flapDegrees) articulation.flaps.degrees=MODEL.meta.flapDegrees;
  // Interlock by both requested and actual travel. The two ramps and the
  // airstair touch the ground at different attitudes.
  const kneelLocks = new Map(), kneelDurations = new Map();
  const regionalAccess = (MODEL_ID === "an140" || MODEL_ID === "an148" || MODEL_ID === "an158") && MODEL.meta?.revision >= 5;
  if (kneelPivot || MODEL.meta?.slidingRamp || MODEL_ID === "an71" || regionalAccess){
    const {loading, gear, steer, reverse, cabin_doors, cargo_aft, fan_cowl} = articulation;
    function interlock(first, second){
      for (const [state, lock] of [[first,second],[second,first]]){
        if (!kneelLocks.has(state)) kneelLocks.set(state, []);
        kneelLocks.get(state).push(lock);
      }
    }
    if (cargo_aft) interlock(gear, cargo_aft);
    interlock(gear, cabin_doors);
    if (kneelPivot){
      for (const other of [gear, steer, reverse, cabin_doors, cargo_aft, articulation.engine_access]){
        if (other) interlock(loading, other);
      }
      if (articulation.engine_access){
        interlock(gear,articulation.engine_access);
        kneelDurations.set(articulation.engine_access,1.45);
      }
      kneelDurations.set(loading, 4.2);
    } else if (regionalAccess){
      // Wait for every fitted access door and airstair before retracting the gear.
      for (const id of ["engine_access","service_door","cargo_fwd","lower_hold","crew_door"]){
        if (!articulation[id]) continue;
        interlock(gear,articulation[id]);
        kneelDurations.set(articulation[id],1.45);
      }
    } else {
      // The An-72 also slides the ramp forward on the negative half
      // of its control. Both directions must clear the undercarriage.
      interlock(gear, fan_cowl);
      kneelDurations.set(fan_cowl, 1.45);
    }
    if (cargo_aft) kneelDurations.set(cargo_aft, regionalAccess ? 1.45 : 3.2);
    kneelDurations.set(cabin_doors, 1.8);
    kneelDurations.set(gear, 2.4);
  }
  if (MODEL.meta?.civilRevision) {
    for (const [id, state] of Object.entries(articulation)){
      const other = articulation[coupledControl(MODEL.meta,id)];
      if (other) kneelLocks.set(state,[other]);
    }
  }
  // Keep the hook at its fairlead before retracting the landing gear.
  for (const [id, seconds] of [["crane",3.2],["hoist",2.1],["load_panel",.42]]){
    const state = articulation[id], gear = articulation.gear;
    if (!state) continue;
    kneelDurations.set(state, seconds);
    if (gear){
      kneelLocks.set(gear, [...(kneelLocks.get(gear) || []), state]);
      kneelLocks.set(state, [gear]);
    }
  }
  if (MODEL.meta?.loadPanel){
    for (const [id,duration] of [["loading",4.2],["crew_door",1.8]]){
      const state = articulation[id];
      if (state && !kneelDurations.has(state)) kneelDurations.set(state,duration);
    }
  }
  function hingeTravel({ motion, start }, amount){
    if (motion){
      // An-72/74 ramp carriers repeat their first stop at -1.
      if (amount <= motion[0][0]) return motion[0][1];
      for (let i = 1; i < motion.length; i++){
        const [end, target] = motion[i];
        if (amount <= end){
          const [begin, initial] = motion[i - 1];
          const progress = Math.max(0, (amount - begin) / (end - begin));
          return initial + (target - initial) * progress;
        }
      }
      return motion[motion.length - 1][1];
    }
    return start ? Math.max(0, Math.min(1, (amount - start) / (1 - start))) : amount;
  }
  // MAX 10: during the free-standing gear demonstration keep the main
  // tyres on the ground as the semi-lever swings down before retraction.
  const unload = MODEL?.meta?.unloadGear;
  const link = unload && MODEL.surfaces.find(s => s.id === "shrink_link_L");
  const axle = link && MODEL.surfaces.find(s => s.parent === link.id && s.channel === "wheels");
  function applyDeploy(){
    // Restore only compatible poses, including URLs carrying a partial ground configuration.
    const locks=MODEL.meta?.civilRevision && (
      MODEL.meta.entryFlapLock ? ["flaps","cabin_doors"] :
      MODEL.meta.slatCowlLock ? ["slats","fan_cowl"] :
      MODEL.meta.aftDoorOverlap ? ["cargo_fwd","cargo_aft"] : null);
    if (locks && articulation[locks[0]]?.now>0 && articulation[locks[1]]?.now>0){
      const [primary,secondary]=locks.map(key=>articulation[key]);
      if(secondary.target && !primary.target) secondary.now=0;
      else primary.now=0;
    }
    if (axle && !takeoff){
      const angle = link.ax[2] * link.angle * hingeTravel(link, articulation.gear.now);
      const dx = axle.pv[0] - link.pv[0], dy = axle.pv[1] - link.pv[1];
      airplane.position.y = dy * (1 - Math.cos(angle)) - dx * Math.sin(angle);
    }
    if (kneelPivot){
      const ratio = hingeTravel({motion:MODEL.meta.tilt}, articulation.loading.now);
      body.rotation.z = -ratio * MODEL.meta.kneelAngle;
      body.position.copy(kneelPivot).applyQuaternion(body.quaternion).negate().add(kneelPivot);
    }
    if (MODEL?.meta?.kneelDrop && articulation.loading){
      const drop = MODEL.meta.kneelDrop * articulation.loading.now;
      for (const group of airplane.children){
        if (group.userData.partId && group.userData.partId !== "gear") group.position.y = -drop;
      }
    }
    for (const pv of surfaces){
      if (pv.userData.channel){
        const state = articulation[pv.userData.channel];
        if (state){
          if (pv.userData.visibleFrom != null) pv.visible = state.now >= pv.userData.visibleFrom;
          const key=pv.userData.channel;
          const input=key==="ailerons"
            ? FlightControls.rollTravel(MODEL_ID,state.now,articulation.rudder?.now||0)
            : state.now;
          // pitchBias is expressed in native hinge coordinates.
          let amount=(surfaceSigns[key]||1)*input;
          // A powered trim actuator shifts the rudder's neutral. Keep both
          // pedal stops reachable and never couple trim into nose steering.
          if (key==="rudder" && MODEL.meta.yawBias && articulation.yaw_trim) {
            amount += (surfaceSigns[key]||1)*MODEL.meta.yawBias*articulation.yaw_trim.now*(1-Math.abs(input));
          }
          if (MODEL.meta?.elevonMix && pv.userData.channel==="ailerons"){
            // Inboard pair responds to pitch only. The two outer pairs
            // share pitch and command opposite roll, limited at each stop.
            const roll = Math.sign(pv.userData.base.z) * state.now;
            amount = Math.max(-1, Math.min(1, articulation.elevons.now + roll));
          }
          if (pv.userData.rollSide && MODEL.meta.rollSpoilerDeadband != null) {
            // EMB-505. Beyond 30° of 60° wheel travel, a pair on the
            // rising-aileron side assists the roll. The slider demonstrates
            // symmetric ground lift dump as well as the speed brakes.
            const start = MODEL.meta.rollSpoilerDeadband;
            const roll = articulation.ailerons.now * pv.userData.rollSide;
            amount = Math.min(1, amount + Math.max(0, (roll - start) / (1 - start)));
          } else if (pv.userData.rollSide) {
            // PC-24. Roll assist from the first flap detent. Ground lift
            // dump raises both banks even with the airbrake lever stowed.
            const assist = articulation.flaps.now + 1e-6 >= MODEL.meta.rollSpoilersAt
              ? articulation.ailerons.now * pv.userData.rollSide : 0;
            amount = Math.max(amount, assist, articulation.ground.now);
          }
          if (pv.userData.channel === "steer" && articulation.gear) {
            // Centre the axle before folding, even if the rudder is still held.
            amount = FlightControls.axleTravel(MODEL.meta?.noseSteering, amount,
                articulation.rudder?.now || 0, articulation.gear.now);
          }
          // Released-stick pitch trim moves neutral, not the physical stops.
          if (pv.userData.pitchBias && articulation.trim) {
            amount += pv.userData.pitchBias * articulation.trim.now * (1 - Math.abs(amount));
          }
          let turn = hingeTravel(pv.userData, amount);
          // An-28. Relative throw varies with the flap-linked carrier.
          if (MODEL.meta?.rollTravel && pv.userData.channel==="ailerons"){
            const gain = turn>0 ? MODEL.meta.rollTravel.up : MODEL.meta.rollTravel.down;
            turn *= hingeTravel({motion:gain}, articulation.flaps.now);
          }
          if (MODEL.meta?.aileronUpStop && pv.userData.channel==="ailerons" && turn>0){
            // An-2. At full flap the parent droops 16°, leaving 12° net up.
            const droop = Math.abs(pv.parent.userData.angle);
            const maxTravel = (MODEL.meta.aileronUpStop+droop)/pv.userData.angle;
            turn *= 1 + (maxTravel-1)*articulation.flaps.now;
          }
          if (pv.userData.payout) pv.scale.y = 1 + turn * pv.userData.payout;
          if (pv.userData.springX) pv.scale.x = 1 + turn * pv.userData.springX;
          const travel = pv.userData.travel;
          if (travel) pv.position.copy(travel.base).addScaledVector(travel.delta, travel.linear ? amount : turn);
          pv.quaternion.setFromAxisAngle(pv.userData.axis, pv.userData.angle * turn);
          if (pv.userData.fitEnds) pv.userData.fitEnds();
          for (const mesh of pv.children){
            const slide = mesh.userData.slide;
            if (slide) mesh.position.copy(slide.base).addScaledVector(slide.delta,
              Math.max(0, Math.min(1, (state.now-slide.start)/(slide.end-slide.start))));
          }
        }
        continue;
      }
      const type = pv.userData.type;
      const amount = takeoff && (type === "flap" || type === "slat") ? takeoff.flaps : deployNow;
      let ang = (DEPLOY[type] || 0) * amount;
      if (type !== "aileron") ang *= pv.userData.side;
      pv.quaternion.setFromAxisAngle(pv.userData.axis, ang);
      const f = FOWLER[type], b = pv.userData.base;
      if (f) pv.position.set(b.x + f[0] * amount, b.y + f[1] * amount, b.z + f[2] * amount);
    }
  }

  /* ── 時段場景與航行燈（2026-11）──
     「場景」按鈕依序切換：自動（跟著 js/skytime.js 所選時區的時段）／清晨／正午／黃昏／夜間，存在 localStorage.hangar_vscene。
     - 天空與機身主光共用同一光源方向，晨昏採低角度逆向照射。
     - 航行燈：從模型幾何找出左右翼尖（左 = −z，機頭朝 +x）、機尾與機身頂部，
       左翼尖紅燈、右翼尖綠燈（常亮）、翼尖與機尾白色閃光燈（每 1.2 秒雙閃）、機身頂部紅色防撞燈（每秒一閃）。
       夜間全亮、晨昏較淡、白天不顯示。燈掛在 airplane 群組上，會跟著模型旋轉。 */
  const SCENE_PRESETS = {
    dawn:  { hemi: [0xb2c8f1, 0x393446, .68], key: [0xffae75, 1.10, [9, 1.4, 4]],  rim: [0x8fa8ff, .26], lights: .55,
             sky: [0x3a64a1, 0xefb6a3, 0x667389, 0xff9859], clouds: .78, shadow: [2.9, 1.55, .43] },
    day:   { hemi: [0xd3eaff, 0x647482, .78], key: [0xfff6e5, 1.05, [4, 10, -3]],  rim: [0xb8d9ff, .25], lights: 0,
             sky: [0x377bbd, 0xc8dfef, 0x879ba9, 0xffe1a4], clouds: .85, shadow: [.60, 1.1, .45] },
    dusk:  { hemi: [0x8c9ed1, 0x382837, .61], key: [0xff843b, 1.13, [-9, 1, -4]],  rim: [0x8195ec, .30], lights: .75,
             sky: [0x253768, 0xea8f70, 0x554d62, 0xff7738], clouds: .90, shadow: [3.3, 1.65, .39] },
    night: { hemi: [0x8eabd7, 0x47526b, .47], key: [0xb8d3ff, .52, [-5, 4, 7]],   rim: [0x809bd5, .23], lights: 1,
             sky: [0x071227, 0x172d4c, 0x253650, 0x869dcc], clouds: .04, shadow: [1.1, 1.1, .23] }
  };
  const SCENE_MODES = ["auto", "dawn", "day", "dusk", "night"];
  const FRAMING_ASPECT = .88;
  let sceneMode = (() => { try { const v = localStorage.getItem("hangar_vscene"); return SCENE_MODES.includes(v) ? v : "auto"; } catch { return "auto"; } })();
  let navLevel = 0;
  const navLights = [];
  (function buildNavLights(){
    let minZ = null, maxZ = null, minX = null, top = null;
    const v = new THREE.Vector3();
    airplane.updateMatrixWorld(true);
    for (const g of Object.values(partGroups)) g.traverse(o => {
      if (!o.isMesh || o.userData.rotorDisc || o.userData.rotorBlade) return;
      const pos = o.geometry.attributes.position;
      for (let i = 0; i < pos.count; i += 3){
        v.fromBufferAttribute(pos, i).applyMatrix4(o.matrixWorld);
        if (!minZ || v.z < minZ.z) minZ = v.clone();
        if (!maxZ || v.z > maxZ.z) maxZ = v.clone();
        if (!minX || v.x < minX.x) minX = v.clone();
      }
    });
    if (!minZ || !maxZ) return;
    // 777-9 position and anti-collision lights share an assembly just
    // inboard of each fold. The outer tip can rotate independently.
    if (pivotById.fold_L && pivotById.fold_R){
      for (const [point,hinge] of [[minZ,pivotById.fold_L],[maxZ,pivotById.fold_R]]){
        point.copy(hinge.userData.base);
        point.y -= .026;
        point.z *= .997;
      }
    }
    const span = maxZ.z - minZ.z;
    // 防撞燈：機身部位（fuselage）中心線上、機翼附近的最高點（不取垂直尾翼）
    const fus = partGroups.fuselage;
    if (fus) fus.traverse(o => {
      if (!o.isMesh) return;
      const pos = o.geometry.attributes.position;
      for (let i = 0; i < pos.count; i += 3){
        v.fromBufferAttribute(pos, i).applyMatrix4(o.matrixWorld);
        if (Math.abs(v.z) < span * .03 && Math.abs(v.x - (minZ.x + maxZ.x) / 2) < span * .15 && (!top || v.y > top.y)) top = v.clone();
      }
    });
    const c = document.createElement("canvas"); c.width = c.height = 64;
    const cx = c.getContext("2d"), grd = cx.createRadialGradient(32, 32, 0, 32, 32, 32);
    grd.addColorStop(0, "rgba(255,255,255,1)"); grd.addColorStop(.25, "rgba(255,255,255,.55)"); grd.addColorStop(1, "rgba(255,255,255,0)");
    cx.fillStyle = grd; cx.fillRect(0, 0, 64, 64);
    const glow = new THREE.CanvasTexture(c);
    const size = Math.max(.35, span * .07);
    function add(color, p, kind){
      const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: glow, color, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0 }));
      sprite.scale.set(size, size, 1);
      sprite.position.copy(p);
      sprite.visible = false;
      const tip = Math.abs(p.z) > .4 * span && MODEL.meta?.movingLights?.[p.z < 0 ? 0 : 1];
      const host = tip && pivotById[tip];
      if (host) sprite.position.sub(host.userData.base);
      (host || (MODEL.meta?.kneelDrop && fus ? fus : body)).add(sprite);
      navLights.push({ sprite, kind });
    }
    add(0xff2a2a, minZ, "steady");                       // 左翼尖紅燈
    add(0x2dff6a, maxZ, "steady");                       // 右翼尖綠燈
    add(0xffffff, minZ.clone().add(new THREE.Vector3(-span * .01, 0, 0)), "strobe");
    add(0xffffff, maxZ.clone().add(new THREE.Vector3(-span * .01, 0, 0)), "strobe");
    add(0xffffff, minX, "strobe");                       // 機尾白燈
    if (top) add(0xff3030, top.clone().add(new THREE.Vector3(0, size * .1, 0)), "beacon");
  })();
  function currentPhase(){
    if (sceneMode !== "auto") return sceneMode;
    const p = document.documentElement.dataset.sky;
    return SCENE_PRESETS[p] ? p : "day";
  }
  function applyGroundShadow(){
    const [offset, stretch, opacity] = SCENE_PRESETS[currentPhase()].shadow;
    const horizontal = Math.hypot(key.position.x, key.position.z);
    shadow.position.set(-key.position.x * offset / horizontal, .015, -key.position.z * offset / horizontal);
    shadow.rotation.z = Math.atan2(-key.position.z, key.position.x);
    shadow.scale.set(stretch, .74, 1);
    shadow.material.opacity = opacity;
  }
  function applyScene(){
    const ph = currentPhase(), sp = SCENE_PRESETS[ph];
    hemi.color.setHex(sp.hemi[0]); hemi.groundColor.setHex(sp.hemi[1]); hemi.intensity = sp.hemi[2];
    key.color.setHex(sp.key[0]); key.intensity = sp.key[1]; key.position.set(...sp.key[2]);
    rim.color.setHex(sp.rim[0]); rim.intensity = sp.rim[1];
    if (cabin && equipmentView && !equipmentView.control){
      hemi.color.setHex(0xf4f9ff);
      hemi.groundColor.setHex(0x536780);
      hemi.intensity=.68;
      key.intensity=.32;
      key.color.setHex(0xfff5ef);
      rim.intensity=.20;
    }
    const skyColors = atmosphere.uniforms;
    skyColors.zenith.value.setHex(sp.sky[0]); skyColors.horizon.value.setHex(sp.sky[1]);
    skyColors.ground.value.setHex(sp.sky[2]); skyColors.glow.value.setHex(sp.sky[3]);
    skyColors.lightDir.value.copy(key.position).normalize();
    skyColors.night.value = Number(ph === "night");
    skyColors.cloudiness.value = sp.clouds;
    grid.material.opacity = ph === "night" ? .16 : .28;
    if (!takeoff) applyGroundShadow();
    navLevel = sp.lights;
    navLights.forEach(l => { l.sprite.visible = navLevel > 0; });
    document.body.dataset.vscene = ph;
    const btn = document.getElementById("btn-scene");
    if (btn){
      const name = I18N.t("viewer.scene." + ph);
      btn.textContent = sceneMode === "auto" ? `${I18N.t("viewer.scene")}：${I18N.t("viewer.scene.auto")}（${name}）` : `${I18N.t("viewer.scene")}：${name}`;
      btn.title = I18N.t("viewer.scene.hint");
      btn.dataset.ico = sceneMode === "auto" ? "clock" : ph === "day" ? "sun" : "scene-" + ph;
    }
  }
  function updateNavLights(now){
    if (!navLevel) return;
    const t = now / 1000;
    for (const l of navLights){
      let a = 1;
      if (l.kind === "strobe"){ const ph = t % 1.2; a = ph < .05 || (ph > .14 && ph < .19) ? 1 : 0; }
      else if (l.kind === "beacon"){ const ph = t % 1; a = ph < .12 ? 1 : Math.max(0, 1 - (ph - .12) * 6); }
      l.sprite.material.opacity = a * navLevel * (l.kind === "steady" ? .95 : 1);
    }
  }
  const btnScene = document.getElementById("btn-scene");
  if (btnScene) btnScene.addEventListener("click", () => {
    sceneMode = SCENE_MODES[(SCENE_MODES.indexOf(sceneMode) + 1) % SCENE_MODES.length];
    try { localStorage.setItem("hangar_vscene", sceneMode); } catch {}
    applyScene();
  });
  document.addEventListener("skychange", () => { if (sceneMode === "auto") applyScene(); });
  document.addEventListener("langchange", applyScene);

  /* ── 視角控制 ── */
  const target = new THREE.Vector3(0, 1.1, 0);
  const panOffset = new THREE.Vector3();
  const viewCenter = new THREE.Vector3();
  const panAxis = new THREE.Vector3();
  const PAN_LIMIT = 24;
  // The neo family is normalized by length. The shorter A319neo has a wider sweep.
  // Match resize()'s portrait FOV, reserving a small margin during rotation.
  function initialRadius(){
    const extent = MODEL.meta?.viewExtent || {c750:7.26, c750p:7.38, c909f:7.05, cj1: 7.5, cj2: 7.3, cj3: 7.35, cj4: 7.28, b736: 7.42, b737: 7, e170: 6.46, atr42: 7.13, a319n: 7.15, a320n: 6.65, a321xlr: 6.4, e190e2: 6.7, atr72f: 7.2, b37m: 7.1, b38m: 6.8, b39m: 6.65}[MODEL_ID];
    const aspectRatio = innerWidth / Math.max(innerHeight, 1);
    if (gliderSpan) return Math.min(68, gliderSpan * Math.max(1.36, 1.53 / Math.max(.56, aspectRatio)));
    if (MODEL.meta?.rotorcraft) return Math.min(27, Math.max(17.4, 18 / Math.max(.62,aspectRatio)));
    if (!extent) return 13;
    const aspect = innerWidth / innerHeight;
    const slope = Math.min(aspect, Math.tan(Math.PI / 8) * Math.max(FRAMING_ASPECT, aspect));
    return Math.max(13, extent * Math.hypot(1, 1 / slope));
  }
  let theta = 0.9, phi = 1.15, radius = initialRadius();
  // Native trim rigs and retrofit kits both need close-ups after panning.
  let equipmentView = null, station = null, cabin = null;
  const cabinEye = new THREE.Vector3();
  // Local inspection light inside dark holds, without changing exterior sky presets.
  const inspectionLight = MODEL.meta?.equipmentViews ? new THREE.PointLight(0xfff5e6, 0, 2.1) : null;
  if (inspectionLight) scene.add(inspectionLight);
  // Reference follows the parent (including pedal input), never the tab itself.
  const yawView = MODEL.meta?.equipmentViews?.find(v=>["yaw_trim","yawtrim"].includes(v.control) && v.reference);
  let neutralLine=null;
  if (yawView) {
    const joint=pivotById[yawView.hinge];
    const offset=joint.position.clone().sub(joint.userData.base);
    const points=yawView.reference.map(p=>new THREE.Vector3(...p).add(offset));
    const dash=points[0].distanceTo(points.at(-1))/42;
    neutralLine=new THREE.Line(new THREE.BufferGeometry().setFromPoints(points),
      new THREE.LineDashedMaterial({color:0xffb42b,dashSize:dash,gapSize:dash*.72,
        depthTest:false,depthWrite:false,transparent:true}));
    neutralLine.computeLineDistances();
    neutralLine.renderOrder=9;
    neutralLine.raycast=()=>{};
    neutralLine.visible=false;
    joint.parent.add(neutralLine);
  }
  const cutawayHidden = new Set();
  function setInspection(view){
    for (const child of cutawayHidden) child.visible=true;
    cutawayHidden.clear();
    if (view?.linkage){
      for (const group of Object.values(partGroups)){
        for (const child of group.children){
          if (child.visible && child.userData.linkage!==view.linkage){
            cutawayHidden.add(child);
            child.visible=false;
          }
        }
      }
    }
    equipmentView = view;
    if (neutralLine) neutralLine.visible=view===yawView;
    if (hovered && hovered!==selected) setEmissive(hovered,0x000000,0);
    hovered = null;
    canvas.classList.remove("hovering");
    station?.show(view?.control ? null : view);
    if (cabin) {
      for (const mesh of cabinMeshes) mesh.visible=!!view && !view.control;
      cabin.show(view?.control ? null : view);
      applyScene();
    }
    document.body.classList.toggle("equipment-inspection", !!view);
  }
  const detailZoom = MODEL.meta?.equipmentViews || MODEL.meta?.takeoffNose || MODEL.meta?.pitchTrim || MODEL.controls?.some(c => c.id === "trim");
  const RAD_MIN = 5, RAD_MAX = gliderSpan ? 68 : MODEL.meta?.viewExtent ? 42 : MODEL.meta?.rotorcraft ? 29 : 26;
  let radiusMax = RAD_MAX;
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let autoRotate = !reducedMotion;
  let takeoff = null;
  let panActive = false;
  applyScene();

  function panView(dx, dy){
    setInspection(null);
    const worldPerPixel = 2 * radius * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) / Math.max(1, canvas.clientHeight);
    panOffset.addScaledVector(panAxis.setFromMatrixColumn(camera.matrixWorld, 0), -dx * worldPerPixel);
    panOffset.addScaledVector(panAxis.setFromMatrixColumn(camera.matrixWorld, 1), dy * worldPerPixel);
    panOffset.clampLength(0, PAN_LIMIT);
    if (takeoff) takeoff.manualCamera = true;
  }

  function applyCamera(){
    phi = Math.max(0.25, Math.min(Math.PI - 0.35, phi));
    // A panned inspection can focus on a cockpit control or a small tab.
    // Keep the original orbit limit when centred on the whole aircraft.
    const inside = cabin && equipmentView && !equipmentView.control && !takeoff && !walk;
    const lens = inside ? equipmentView.camera[2] : 0;
    const minRadius = inside ? lens*.37 : equipmentView && !takeoff ? .142 : detailZoom && panOffset.lengthSq() > 0 ? .4 : RAD_MIN;
    radius = Math.max(minRadius, Math.min(inside ? lens*1.45 : radiusMax, radius));
    // Preserve depth precision on thin seals, fan blades and glazing at
    // normal viewing distances. Keep the near plane close for detail views.
    if (MODEL.meta?.viewExtent || MODEL.meta?.equipmentViews) {
      const near = inside ? .006 : equipmentView && !takeoff ? .027 : radius > 11 && panOffset.lengthSq() < 1 ? .85 : .1;
      const zoom = inside ? (camera.aspect<1 ? .86 : equipmentView.label.en==="Seat tray" ? .49 : .62)*lens/radius : 1;
      if (camera.near !== near || camera.zoom !== zoom) {
        camera.near = near;
        camera.zoom = zoom;
        camera.updateProjectionMatrix();
      }
    }
    if (equipmentView && !takeoff && !walk){
      const {point,follow} = equipmentView;
      panOffset.fromArray(point);
      if (follow){
        panOffset.x += follow[0] * (articulation.crane?.now || 0);
        panOffset.y += follow[1] * articulation.hoist.now;
      }
      // The An-225 pitches on its own joint. Other kneeling types move the body group.
      const hinge = equipmentView.fixedYaw ? pivotById.rudder : pivotById["kneel-fuselage"];
      if (hinge) panOffset.sub(hinge.userData.base);
      const frame = hinge || (MODEL.meta.kneelDrop ? partGroups.fuselage : body);
      frame.updateWorldMatrix(true, false);
      frame.localToWorld(panOffset).sub(target);
    }
    viewCenter.copy(target).add(panOffset);
    camera.position.set(
      viewCenter.x + radius * Math.sin(phi) * Math.cos(theta),
      viewCenter.y + radius * Math.cos(phi),
      viewCenter.z + radius * Math.sin(phi) * Math.sin(theta)
    );
    if (inside){
      // Pan the line of sight about a fixed eye. Orbiting the distant end of
      // an aisle would send the camera through the sidewall after a small drag.
      const [a,b,r] = equipmentView.camera;
      cabinEye.set(r*Math.sin(b)*Math.cos(a),r*Math.cos(b),r*Math.sin(b)*Math.sin(a)).add(viewCenter);
      viewCenter.sub(camera.position).add(cabinEye);
      camera.position.copy(cabinEye);
    }
    if (inspectionLight){
      inspectionLight.intensity = inside ? .29 : equipmentView && !takeoff ? equipmentView.control ? .15 : MODEL.meta.freightChannel ? .47 : .87 : 0;
      inspectionLight.position.copy(camera.position);
    }
    camera.lookAt(viewCenter);
    sky.position.copy(camera.position);
  }

  let dragging = false, moved = 0, lastX = 0, lastY = 0, pinchDist = 0;
  const pointers = new Map();

  canvas.addEventListener("pointerdown", e => {
    if (e.button !== 0) return;
    pointers.set(e.pointerId, {x:e.clientX, y:e.clientY});
    dragging = true; moved = 0;
    lastX = e.clientX; lastY = e.clientY;
    canvas.classList.add("dragging");
    canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener("pointermove", e => {
    if (!pointers.has(e.pointerId)){
      if (!dragging) hoverCheck(e);
      return;
    }
    pointers.set(e.pointerId, {x:e.clientX, y:e.clientY});

    if (pointers.size === 2){
      const [a, b] = [...pointers.values()];
      const d = Math.hypot(a.x-b.x, a.y-b.y);
      if (pinchDist > 0 && d > 0){
        radius *= pinchDist / d;
        if (takeoff) takeoff.manualCamera = true;
      }
      pinchDist = d;
      moved = 99;
      return;
    }
    const dx = e.clientX - lastX, dy = e.clientY - lastY;
    moved += Math.abs(dx) + Math.abs(dy);
    if (takeoff && moved > 3) takeoff.manualCamera = true;
    if (panActive) panView(dx, dy);
    else {
      theta += dx * 0.0055;
      phi   -= dy * 0.0055;
    }
    lastX = e.clientX; lastY = e.clientY;
  });
  function endPointer(e){
    if (!pointers.delete(e.pointerId)) return;
    if (pointers.size < 2) pinchDist = 0;
    if (pointers.size === 0){
      dragging = false;
      canvas.classList.remove("dragging");
      if (takeoff) return;
      if (moved < 7){
        if (e.type === "pointerup") pickAt(e.clientX, e.clientY);
      }
      else { camDirty = true; updateURL(); }
    } else {
      ({x: lastX, y: lastY} = pointers.values().next().value);
    }
  }
  canvas.addEventListener("pointerup", endPointer);
  canvas.addEventListener("pointercancel", endPointer);
  canvas.addEventListener("lostpointercapture", endPointer);
  let wheelTimer = 0;
  canvas.addEventListener("wheel", e => {
    e.preventDefault();
    if (takeoff) takeoff.manualCamera = true;
    radius *= (1 + Math.sign(e.deltaY) * 0.08);
    if (!takeoff){
      camDirty = true;
      clearTimeout(wheelTimer); wheelTimer = setTimeout(updateURL, 260);
    }
  }, {passive:false});

  /* ── 點選 / 懸停 ── */
  const raycaster = new THREE.Raycaster();
  const ndc = new THREE.Vector2();

  function partAt(cx, cy){
    if(equipmentView?.linkage)return null;
    ndc.set((cx / innerWidth) * 2 - 1, -(cy / innerHeight) * 2 + 1);
    raycaster.setFromCamera(ndc, camera);
    const hits = raycaster.intersectObjects(airplane.children, true);
    for (const h of hits){
      let o = h.object;
      if (o.userData.rotorBlade && !o.visible) continue;
      while (o && !o.userData.partId) o = o.parent;
      if (o) return partGroups[o.userData.partId] || o;
    }
    return null;
  }

  let selected = null;
  let selectedPartId = null;
  let hovered = null;

  function setEmissive(group, hex, intensity){
    function highlight(o){
      if (o.isMesh){
        if (o.userData.partId && o.userData.partId !== group.userData.partId) return;
        if (o.userData.spinnerPaint || o.userData.stationLamp) return;
        if (o.userData.rotorDisc){ o.material.uniforms.highlight.value = intensity; return; }
        o.material.emissive.setHex(hex);
        o.material.emissiveIntensity = intensity;
      }
    }
    group.traverse(highlight);
    remoteParts.get(group.userData.partId)?.forEach(highlight);
  }

  function cabinHit(x,y){
    ndc.set(2*x/innerWidth-1, 1-2*y/innerHeight);
    raycaster.setFromCamera(ndc,camera);
    return cabin.hit(raycaster);
  }
  function hoverCheck(e){
    if (cabin && equipmentView && !equipmentView.control){
      canvas.classList.toggle("hovering",!!cabinHit(e.clientX,e.clientY));
      return;
    }
    if (equipmentView?.panel){
      canvas.classList.toggle("hovering", !!station.hit(e.clientX,e.clientY,camera));
      return;
    }
    const p = partAt(e.clientX, e.clientY);
    if (p !== hovered){
      if (hovered && hovered !== selected) setEmissive(hovered, 0x000000, 0);
      hovered = p;
      if (hovered && hovered !== selected) setEmissive(hovered, 0xffb547, 0.12);
      canvas.classList.toggle("hovering", !!hovered);
    }
  }

  function pickAt(cx, cy){
    if (cabin && equipmentView && !equipmentView.control){
      cabinHit(cx,cy)?.();
      return;
    }
    if (station?.pick(cx,cy,camera)) return;
    const p = partAt(cx, cy);
    if (p) selectPart(p.userData.partId);
    else   deselect();
  }

  /* ── 選取 → 面板 + 標註線 ── */
  const panel   = document.getElementById("panel");
  const chipsEl = document.getElementById("chips");
  const coDot   = document.getElementById("co-dot");
  const coLine  = document.getElementById("co-line");
  const coLabel = document.getElementById("callout-label");

  PART_ORDER.forEach(id => {
    if (!PARTS[id]) return;
    const b = document.createElement("button");
    b.className = partGroups[id] ? "chip" : "chip chip-photo";
    b.textContent = I18N.spec(F(PARTS[id].name));
    b.dataset.part = id;
    b.addEventListener("click", () => selectPart(id));
    chipsEl.appendChild(b);
  });

  function clearHighlight(){
    if (!selected) return;
    if (selected.userData.internal) selected.visible = false;
    setEmissive(selected, 0x000000, 0);
  }

  function selectPart(id){
    if (!PARTS[id]) return;
    clearHighlight();
    selected = partGroups[id] || null;
    selectedPartId = id;
    if (selected?.userData.internal) {
      selected.visible = true;
      setEmissive(selected, 0x00baff, 0.55);
    } else if (selected) setEmissive(selected, 0xffb547, 0.4);

    const d = PARTS[id];
    document.getElementById("p-title").textContent = I18N.spec(F(d.name));
    document.getElementById("p-en").textContent = d.en || "";
    document.getElementById("p-summary").textContent = F(d.summary) || "";

    // 條列式重點
    const ul = document.getElementById("p-bullets");
    ul.innerHTML = "";
    const bullets = d.bullets || [];
    if (bullets.length){
      bullets.forEach(b => {
        const li = document.createElement("li");
        li.textContent = F(b);
        ul.appendChild(li);
      });
      ul.style.display = "";
    } else {
      ul.style.display = "none";
    }

    // 圖片
    const gal = document.getElementById("p-images");
    gal.innerHTML = "";
    if (d.images && d.images.length){
      d.images.forEach(img => {
        const fig = document.createElement("figure");
        const el = document.createElement("img");
        el.src = img.src; el.alt = F(img.caption) || F(d.name); el.loading = "lazy";
        el.addEventListener("error", () => { fig.style.display = "none"; });
        fig.appendChild(el);
        framePartPhoto(el, img.viewBox);
        const cap = F(img.caption);
        if (cap || img.source){
          const c = document.createElement("figcaption");
          if (cap) c.append(document.createTextNode(cap));
          if (img.source){
            const source = document.createElement("a");
            source.href = img.source;
            source.target = "_blank";
            source.rel = "noopener noreferrer";
            source.textContent = I18N.t("media.source");
            c.appendChild(source);
          }
          if (img.licenseUrl && img.license){
            const license = document.createElement("a");
            license.href = img.licenseUrl; license.target = "_blank"; license.rel = "noopener noreferrer";
            license.textContent = img.license; c.appendChild(license);
          }
          fig.appendChild(c);
        }
        gal.appendChild(fig);
      });
      gal.style.display = "";
    } else {
      gal.style.display = "none";
    }

    // 規格表
    const dl = document.getElementById("p-specs");
    const specTitle = document.getElementById("p-spec-title");
    dl.innerHTML = "";
    if (d.specs && d.specs.length){
      d.specs.forEach(([k, v]) => {
        const row = document.createElement("div");
        row.className = "spec-row";
        const dt = document.createElement("dt"); dt.textContent = I18N.spec(F(k));
        const dd = document.createElement("dd"); dd.textContent = I18N.specValue(F(v));
        row.append(dt, dd);
        dl.appendChild(row);
      });
      dl.style.display = ""; specTitle.style.display = "";
    } else {
      dl.style.display = "none"; specTitle.style.display = "none";
    }

    // 冷知識
    const factbox = document.getElementById("p-factbox");
    const fact = F(d.fact);
    if (fact){
      document.getElementById("p-fact").textContent = fact;
      factbox.style.display = "";
    } else {
      factbox.style.display = "none";
    }

    if(!panel.classList.contains("open")) panel.scrollTop=0;
    panel.classList.add("open");
    panel.setAttribute("aria-hidden", "false");
    coLabel.textContent = selected?.userData.internal ? I18N.spec(F(d.name)) : d.en || I18N.spec(F(d.name));
    coLabel.style.display = selected ? "block" : "none";
    coDot.style.display = coLine.style.display = selected ? "" : "none";

    document.querySelectorAll(".chip").forEach(c =>
      c.classList.toggle("active", c.dataset.part === id));

    updateURL();
  }

  function deselect(){
    clearHighlight();
    selected = null;
    selectedPartId = null;
    panel.classList.remove("open");
    panel.setAttribute("aria-hidden", "true");
    coLabel.style.display = "none";
    coDot.style.display = coLine.style.display = "none";
    document.querySelectorAll(".chip").forEach(c => c.classList.remove("active"));
    updateURL();
  }

  document.getElementById("panel-close").addEventListener("click", deselect);

  const anchorWorld = new THREE.Vector3();
  // Make room for the cutaway beside the drawer or above the mobile sheet.
  // Preserve the user's orbit and pan so closing the panel restores the same view.
  const bottomSheet = matchMedia("(max-width:640px)");
  const cutawayOffset = new THREE.Vector2();
  let cutawayWidth = 0;
  function frameCutaway(blend){
    const show = selected?.userData.internal && !takeoff;
    if (!show && !cutawayOffset.lengthSq()) return;
    const x = show && !bottomSheet.matches ? cutawayWidth / 2 : 0;
    const y = show && bottomSheet.matches ? innerHeight * .14 : 0;
    if (cutawayOffset.x === x && cutawayOffset.y === y &&
        camera.view?.fullWidth === innerWidth && camera.view?.fullHeight === innerHeight) return;
    const step = reducedMotion ? 1 : blend;
    cutawayOffset.x += (x - cutawayOffset.x) * step;
    cutawayOffset.y += (y - cutawayOffset.y) * step;
    if (Math.abs(x - cutawayOffset.x) + Math.abs(y - cutawayOffset.y) < .1){
      cutawayOffset.set(x,y);
      if (!show) return camera.clearViewOffset();
    }
    camera.setViewOffset(innerWidth,innerHeight,cutawayOffset.x,cutawayOffset.y,innerWidth,innerHeight);
  }

  function updateCallout(){
    if (!selected) return;
    worldAnchor(selected, anchorWorld);
    const v = anchorWorld.clone().project(camera);
    const x = ( v.x + 1) / 2 * innerWidth;
    const y = (-v.y + 1) / 2 * innerHeight;
    const lx = Math.min(Math.max(x + 70, 90), innerWidth - 90);
    const ly = selected.userData.internal && bottomSheet.matches
      ? Math.min(y + 48, innerHeight * .48 - 18)
      : Math.max(y - 70, 60);
    coDot.setAttribute("cx", x);  coDot.setAttribute("cy", y);
    coLine.setAttribute("x1", x); coLine.setAttribute("y1", y);
    coLine.setAttribute("x2", lx);coLine.setAttribute("y2", ly);
    coLabel.style.translate = `${lx}px ${ly - 6}px`;   // 每幀更新，用 translate 不觸發重排
  }

  /* ── 控制按鈕 ── */
  const btnRotate = document.getElementById("btn-rotate");
  const btnEngines = document.getElementById("btn-engines");
  const takeoffEngine = document.getElementById("takeoff-engine");
  const takeoffEngineValue = document.getElementById("takeoff-engine-value");
  const takeoffEngineMeter = document.getElementById("takeoff-engine-meter");
  const takeoffEngineFill = takeoffEngineMeter.firstElementChild;
  const btnPan = document.getElementById("btn-pan");
  const dragHint = document.getElementById("view-drag-hint");
  let stopTakeoff = () => {};
  let engineSpeed = 0, resumeEngineSpeed = 100, shownEngineSpeed = 0;
  let splitThrust = null;
  let engineSpeedInput, engineSpeedValue;
  function commandSpeed(value){
    const limit=reverseLimit(articulation.reverse);
    // Do not let a new throttle command bypass a pending stow/deploy.
    setEngineSpeed(Math.min(limit,value));
  }
  function setEngineSpeed(value){
    splitThrust = null;
    if (articulation.mast?.target || articulation.mast?.now > .001) value = 0;
    if (articulation.prop_fold?.target || articulation.prop_fold?.now > .001) value = 0;
    engineSpeed = engineRotors.length ? THREE.MathUtils.clamp(value, 0, 100) : 0;
    if (engineSpeed > 18 && articulation.attenuator?.target) setChannel("attenuator",0);
    if (engineSpeed > 0) {
      if (MODEL.meta?.foldForStorage && articulation.wing_fold.target) setChannel("wing_fold",0);
      for (const id of ["fan_cowl","engine_access"]) if (articulation[id]?.target) setChannel(id, 0);
      if (MODEL.meta?.baggageSliderLock && articulation.cargo_aft?.target) setChannel("cargo_aft",0);
      if (MODEL.meta?.parkPropsForEntry){
        for (const id of ["crew_door","service_door"]) if (articulation[id]?.target) setChannel(id, 0);
      }
    }
    const percent = Math.round(engineSpeed);
    if (percent === shownEngineSpeed && (!engineSpeedInput || engineSpeedInput.valueAsNumber===percent)) return;
    if (!percent || !shownEngineSpeed) btnEngines.setAttribute("aria-pressed", String(percent > 0));
    shownEngineSpeed = percent;
    const label = percent + "%";
    if (engineSpeedInput){
      engineSpeedInput.value = percent;
      engineSpeedInput.setAttribute("aria-valuetext", label);
      engineSpeedValue.textContent = label;
    }
    takeoffEngineValue.textContent = label;
    takeoffEngineMeter.setAttribute("aria-valuenow", percent);
    takeoffEngineFill.style.transform = `scaleX(${percent/100})`;
  }
  btnEngines.hidden = engineRotors.length === 0;
  takeoffEngine.hidden = btnEngines.hidden;
  btnEngines.addEventListener("click", () => {
    const wasRunning = engineSpeed > 0;
    stopTakeoff();
    commandSpeed(wasRunning ? 0 : resumeEngineSpeed);
    executive?.syncThrust();
  });
  btnRotate.setAttribute("aria-pressed", String(autoRotate));
  btnRotate.addEventListener("click", () => {
    stopTakeoff();
    setInspection(null);
    autoRotate = !autoRotate;
    btnRotate.setAttribute("aria-pressed", String(autoRotate));
  });
  function setPan(active){
    panActive = active;
    btnPan.setAttribute("aria-pressed", String(active));
    dragHint.dataset.i18n = active ? "viewer.hint.pan" : "viewer.hint.drag";
    dragHint.textContent = I18N.t(dragHint.dataset.i18n);
    if (active){
      autoRotate = false;
      btnRotate.setAttribute("aria-pressed", "false");
    }
  }
  btnPan.addEventListener("click", () => { stopTour(); setPan(!panActive); });
  const panKeys = {ArrowLeft: [-18,0], ArrowRight: [18,0], ArrowUp: [0,-18], ArrowDown: [0,18]};
  btnPan.addEventListener("keydown", e => {
    if (!panActive || !panKeys[e.key]) return;
    e.preventDefault();
    e.stopPropagation();
    panView(...panKeys[e.key]);
    if (!takeoff){ camDirty = true; updateURL(); }
  });
  document.getElementById("btn-reset").addEventListener("click", () => {
    stopTakeoff();
    setInspection(null);
    theta = 0.9; phi = 1.15; radius = initialRadius();
    airplane.rotation.y = 0;
    panOffset.set(0,0,0);
    setPan(false);
    camDirty = true;
    updateURL();
  });

  /* ── 3D 標註點（hotspots）── */
  const hotspotLayer = document.getElementById("hotspots");
  let showHotspots = true;
  const hotspots = {};   // partId → DOM 元素

  PART_ORDER.forEach(id => {
    if (!partGroups[id] || !PARTS[id]) return;
    const el = document.createElement("button");
    el.type = "button";
    el.className = "hotspot";
    el.classList.toggle("internal", partGroups[id].userData.internal);
    el.innerHTML = '<span class="dot"></span><span class="tag"></span>';
    el.querySelector(".tag").textContent = I18N.spec(F(PARTS[id].name));
    el.addEventListener("click", () => selectPart(id));
    hotspotLayer.appendChild(el);
    hotspots[id] = el;
  });

  const btnHotspots = document.getElementById("btn-hotspots");
  btnHotspots.addEventListener("click", () => {
    showHotspots = !showHotspots;
    btnHotspots.setAttribute("aria-pressed", String(showHotspots));
    hotspotLayer.style.display = showHotspots ? "" : "none";
  });

  const _hsVec = new THREE.Vector3();
  function updateHotspots(){
    if (!showHotspots) return;
    for (const [id, el] of Object.entries(hotspots)){
      const g = partGroups[id];
      worldAnchor(g, _hsVec);
      const v = _hsVec.clone().project(camera);
      const behind = v.z > 1;                                // 在相機後方
      if (el.hidden !== behind) el.hidden = behind;           // 狀態改變時才動 DOM
      if (behind) continue;
      // 每幀更新位置：只改 translate（合成層），不改 left/top 以免每幀重排
      el.style.translate = `${((v.x + 1) / 2 * innerWidth).toFixed(1)}px ${((-v.y + 1) / 2 * innerHeight).toFixed(1)}px`;
      el.classList.toggle("reverse-label", v.x > .2);
      el.classList.toggle("active", selectedPartId === id);
      el.classList.toggle("dimmed", selectedPartId && selectedPartId !== id);
    }
  }

  /* ── 座位示意圖：純前端依「座位配置」與「最大載客量」規格算出來的通用
     示意圖，不代表任何一家航空公司的實際艙等配置（同機型、不同公司的
     座位數與艙等區塊都不一樣，沒有「該機型的官方座位圖」這種東西）。 */
  function parseAbreast(configStr){
    // "3+3 六排並列" → [3,3]；雙層機（"3+4+3 主艙 / 2+2 上艙"）只取主艙那組
    const m = (configStr || "").split("/")[0].match(/^\s*(\d(?:\+\d){1,3})/);
    return m ? m[1].split("+").map(Number) : null;
  }
  function parseMaxSeats(str){
    const m = (str || "").match(/(\d[\d,]*)\s*人/g);
    if (!m) return null;
    const nums = m.map(s => parseInt(s.replace(/[^\d]/g, ""), 10));
    return Math.max(...nums);
  }
  function seatMapSVG(blocks, maxSeats){
    const abreast = blocks.reduce((a, b) => a + b, 0);
    const rows = Math.max(1, Math.min(60, Math.round((maxSeats || abreast * 20) / abreast)));
    const seatW = 9, seatH = 7, gapX = 1.5, gapY = 1.5, aisleW = 6, pad = 10;
    const totalW = blocks.reduce((sum, b) => sum + b * (seatW + gapX), 0) + (blocks.length - 1) * aisleW;
    const w = totalW + pad * 2, h = rows * (seatH + gapY) + pad * 2;
    let rects = "";
    for (let r = 0; r < rows; r++){
      let x = pad;
      const y = pad + r * (seatH + gapY);
      blocks.forEach(b => {
        for (let s = 0; s < b; s++){
          rects += `<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${seatW}" height="${seatH}" rx="1.5" class="seat-cell"/>`;
          x += seatW + gapX;
        }
        x += aisleW - gapX;
      });
    }
    return `<svg viewBox="0 0 ${w.toFixed(1)} ${h.toFixed(1)}" class="seatmap-svg" preserveAspectRatio="xMidYMin meet">${rects}</svg>`;
  }
  function buildSeatMap(){
    const wrap = document.getElementById("seatmap-wrap");
    if (!wrap) return;
    const perf = DATA.specifications && DATA.specifications["機組員與載客"];
    const row = (perf || []).find(([k]) => k.includes("座位配置"));
    const maxRow = (perf || []).find(([k]) => k.includes("最大載客量"));
    const blocks = row && parseAbreast(F(row[1]));
    if (!blocks){ wrap.hidden = true; return; }
    const maxSeats = maxRow ? parseMaxSeats(F(maxRow[1])) : null;
    wrap.hidden = false;
    wrap.innerHTML = `<div class="seatmap-title">${I18N.t("viewer.seatmap.title")}</div>` +
      seatMapSVG(blocks, maxSeats) +
      `<div class="seatmap-hint">${I18N.t("viewer.seatmap.hint")}</div>`;
  }
  buildSeatMap();

  /* ── 詳細規格抽屜 ── */
  const specDrawer = document.getElementById("spec-drawer");
  const specBody = document.getElementById("spec-body");
  document.getElementById("spec-craft-name").textContent = I18N.specValue(I18N.field(DATA.title));

  function buildSpecs(){
    const spec = DATA.specifications;
    if (!spec || !Object.keys(spec).length){
      specBody.innerHTML = `<div class="spec-empty">${I18N.t("viewer.spec.empty")}</div>`;
      return;
    }
    specBody.innerHTML = "";
    for (const [cat, rows] of Object.entries(spec)){
      const box = document.createElement("div");
      box.className = "spec-cat";
      const h = document.createElement("h3");
      h.textContent = I18N.spec(cat);   // 分類名稱翻譯
      box.appendChild(h);
      rows.forEach(([k, v]) => {
        const row = document.createElement("div");
        row.className = "spec-row";
        const dt = document.createElement("dt"); dt.textContent = I18N.spec(F(k));
        const dd = document.createElement("dd"); dd.textContent = I18N.specValue(F(v));
        row.append(dt, dd);
        box.appendChild(row);
      });
      specBody.appendChild(box);
    }
  }
  buildSpecs();

  document.getElementById("btn-specs").addEventListener("click", () => {
    const open = specDrawer.classList.toggle("open");
    specDrawer.setAttribute("aria-hidden", String(!open));
  });
  document.getElementById("spec-close").addEventListener("click", () => {
    specDrawer.classList.remove("open");
    specDrawer.setAttribute("aria-hidden", "true");
  });

  /* ── 主題切換 ── */
  document.getElementById("btn-theme").addEventListener("click", () => {
    window.HangarTheme.toggle();
    // 場景網格顏色即時更新
    grid.material.color.set(themeColor("--scene-grid", "#24344d"));
  });

  /* ── 語言選擇（點擊選擇） ── */
  I18N.mountSelector(document.getElementById("btn-lang"));
  document.addEventListener("langchange", () => {
    I18N.apply();
    const tTitle = I18N.specValue(I18N.field(DATA.title));
    document.title = `${tTitle} — SKY ARCHIVE`;
    document.getElementById("craft-title").textContent = tTitle;
    document.getElementById("craft-sub").textContent = I18N.specValue(I18N.field(DATA.sub)) || "";
    document.getElementById("spec-craft-name").textContent = tTitle;
    if (!has3D) document.getElementById("credit").textContent = I18N.t("viewer.no3d");
    document.querySelectorAll("#chips .chip").forEach(c => {
      const id = c.dataset.part;
      if (PARTS[id]) c.textContent = I18N.spec(F(PARTS[id].name));
    });
    for (const [id, el] of Object.entries(hotspots)){
      const tag = el.querySelector(".tag");
      if (tag && PARTS[id]) tag.textContent = I18N.spec(F(PARTS[id].name));
    }
    buildSpecs();
    buildSeatMap();
    if (selectedPartId) selectPart(selectedPartId);
  });

  /* ── 單位切換（雙單位 / 公制 / 英制） ── */
  const btnUnit = document.getElementById("btn-unit");
  const syncUnit = () => { btnUnit.textContent = I18N.UNIT_NAMES[I18N.getUnit()]; };
  syncUnit();
  btnUnit.addEventListener("click", () => I18N.cycleUnit());
  document.addEventListener("unitchange", () => {
    syncUnit();
    buildSpecs();
    if (selectedPartId) selectPart(selectedPartId);
  });

  /* ── 鍵盤操作 ── */
  const visibleParts = () => PART_ORDER.filter(id => PARTS[id]);
  function stepPart(dir){
    const list = visibleParts();
    if (!list.length) return;
    const cur = selectedPartId;
    let i = list.indexOf(cur);
    i = i < 0 ? (dir > 0 ? 0 : list.length - 1) : (i + dir + list.length) % list.length;
    selectPart(list[i]);
  }
  const keysHelp = document.createElement("div");
  keysHelp.id = "keys-help"; keysHelp.hidden = true;
  keysHelp.addEventListener("click", () => { keysHelp.hidden = true; });
  document.body.appendChild(keysHelp);
  function buildKeysHelp(){
    keysHelp.innerHTML = `<div class="kh-box"><h3>${I18N.t("viewer.keys.title")}</h3><dl>
      <dt>← →</dt><dd>${I18N.t("viewer.keys.parts")}</dd>
      <dt>+ −</dt><dd>${I18N.t("viewer.keys.zoom")}</dd>
      <dt>Esc</dt><dd>${I18N.t("viewer.keys.close")}</dd>
      <dt>R</dt><dd>${I18N.t("viewer.keys.rotate")}</dd>
      <dt>0</dt><dd>${I18N.t("viewer.keys.reset")}</dd>
      <dt>S</dt><dd>${I18N.t("viewer.keys.specs")}</dd>
      <dt>?</dt><dd>${I18N.t("viewer.keys.help")}</dd></dl></div>`;
  }
  document.addEventListener("langchange", buildKeysHelp);
  document.addEventListener("keydown", e => {
    const tgt = e.target;
    if (tgt && tgt.closest && tgt.closest("input, textarea, select")) return;
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    if (cabin && equipmentView && !equipmentView.control && ["ArrowLeft","ArrowRight","Escape","r","R"].includes(e.key)){
      e.preventDefault();
      if (e.key.startsWith("Arrow")){
        const views=MODEL.meta.equipmentViews.filter(v=>!v.control);
        const i=views.indexOf(equipmentView)+(e.key==="ArrowLeft" ? -1 : 1);
        document.querySelectorAll("[data-equipment-view]")[(i+views.length)%views.length].click();
      } else {
        document.getElementById("btn-reset").click();
        if (e.key!=="Escape" && !autoRotate) btnRotate.click();
      }
      return;
    }
    switch (e.key){
      case "ArrowRight": stepPart(1);  e.preventDefault(); break;
      case "ArrowLeft":  stepPart(-1); e.preventDefault(); break;
      case "Escape":
        if (!keysHelp.hidden) keysHelp.hidden = true;
        else if (specDrawer.classList.contains("open")){
          specDrawer.classList.remove("open"); specDrawer.setAttribute("aria-hidden", "true");
        } else deselect();
        break;
      case "r": case "R": btnRotate.click(); break;
      case "0": document.getElementById("btn-reset").click(); break;
      case "s": case "S": document.getElementById("btn-specs").click(); break;
      case "?": buildKeysHelp(); keysHelp.hidden = !keysHelp.hidden; break;
      case "+": case "=":
        if (takeoff) takeoff.manualCamera = true;
        radius *= 0.92;
        if (!takeoff){ camDirty = true; clearTimeout(wheelTimer); wheelTimer = setTimeout(updateURL, 260); }
        e.preventDefault(); break;
      case "-": case "_":
        if (takeoff) takeoff.manualCamera = true;
        radius *= 1.08;
        if (!takeoff){ camDirty = true; clearTimeout(wheelTimer); wheelTimer = setTimeout(updateURL, 260); }
        e.preventDefault(); break;
    }
  });

  /* ── 相機深連結 ── */
  let camDirty = false;
  function camStr(){
    const y = ((airplane.rotation.y % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2);
    return [theta.toFixed(2), phi.toFixed(2), radius.toFixed(1), y.toFixed(2)].join(",");
  }
  // Carry the origin independently of the comparison slots. The user can
  // replace both aircraft and still return to this camera and part.
  const compareLink=document.getElementById("viewer-compare");
  function linkComparison(){
    const p=new URLSearchParams({ids:MODEL_ID+","+(MODEL_ID==="a320"?"b738":"a320"),from:MODEL_ID,cam:camStr()});
    if (selectedPartId) p.set("part",selectedPartId);
    if (panOffset.lengthSq()>1e-6) p.set("pan",panOffset.toArray().map(v=>v.toFixed(3)).join(","));
    if (!GROUPED_CONTROLS) p.set("controls","classic");
    compareLink.href="compare.html?"+p;
  }
  linkComparison();
  for(const ev of ["focus","pointerdown","click","contextmenu"]) compareLink.addEventListener(ev,linkComparison);
  function updateURL(){
    if(document.body.classList.contains("ex-active"))return;
    const p = new URLSearchParams();
    if (!GROUPED_CONTROLS) p.set("controls", "classic");
    p.set("model", MODEL_ID);
    if (equipmentView?.control) p.set("inspect",equipmentView===yawView?"yaw_trim":equipmentView.control);
    if (selectedPartId) p.set("part", selectedPartId);
    if (cabin && equipmentView && !equipmentView.control) {
      p.set("cabin",MODEL.meta.equipmentViews.indexOf(equipmentView)+1);
      history.replaceState(null, "", `?${p.toString()}`);
      return;
    }
    if (camDirty) p.set("cam", camStr());
    if (panOffset.lengthSq() > 1e-6) p.set("pan", panOffset.toArray().map(v => v.toFixed(3)).join(","));
    history.replaceState(null, "", `?${p.toString()}`);
  }

  /* ── 導覽模式（自動輪播部位） ── */
  const btnTour = document.getElementById("btn-tour");
  let tourTimer = 0;
  function stopTour(){
    if (!tourTimer) return;
    clearInterval(tourTimer); tourTimer = 0;
    btnTour.setAttribute("aria-pressed", "false");
    btnTour.textContent = I18N.t("viewer.tour");
  }
  function startTour(){
    setInspection(null);
    const list = visibleParts();
    if (!list.length) return;
    autoRotate = false; btnRotate.setAttribute("aria-pressed", "false");
    let i = Math.max(0, list.indexOf(selectedPartId));
    selectPart(list[i]);
    btnTour.setAttribute("aria-pressed", "true");
    btnTour.textContent = I18N.t("viewer.tour.stop");
    tourTimer = setInterval(() => {
      i = (i + 1) % list.length;
      selectPart(list[i]);
    }, 4200);
  }
  btnTour.addEventListener("click", () => { stopTakeoff(); tourTimer ? stopTour() : startTour(); });
  // 手動操作時停止導覽
  canvas.addEventListener("pointerdown", stopTour);
  document.getElementById("chips").addEventListener("click", stopTour);

  /* ── 繞機檢查（2026-12 V2）：鏡頭降到低角度，像機師起飛前的繞機檢查，從機鼻沿左側、機尾、右側繞一圈回到機鼻，
     每一站停一下並在畫面上標出位置（樣式在 css/motion.css .mo-walk-tag）。拖曳、滾輪、點部位或按其他控制鈕時停止；
     「減少動態效果」（js/motion.js 在 <html> 加 mo-rm）時不繞行，直接切到各站。模型機鼻為 +X、左翼為 -Z。 ── */
  const btnWalk = document.getElementById("btn-walk");
  const walkTag = document.createElement("div");
  walkTag.className = "mo-walk-tag";
  walkTag.hidden = true;
  walkTag.innerHTML = `<span class="mo-walk-txt" aria-live="polite"></span><button type="button" class="mo-walk-x">×</button>`;
  document.body.appendChild(walkTag);
  const walkTxt = walkTag.querySelector(".mo-walk-txt"), walkX = walkTag.querySelector(".mo-walk-x");
  const WALK_STOPS = ["nose", "left", "tail", "right"], WALK_MOVE = 1700, WALK_DWELL = 1300;
  let walk = null;
  function stopWalk(){
    if (!walk) return;
    walk = null;
    walkTag.hidden = true;
    btnWalk.setAttribute("aria-pressed", "false");
    btnWalk.textContent = I18N.t("viewer.walk");
  }
  function pauseViewForControls(){
    stopTour();
    autoRotate = false;
    btnRotate.setAttribute("aria-pressed", "false");
    const captured = [...pointers.keys()];
    pointers.clear();
    pinchDist = 0;
    dragging = false;
    canvas.classList.remove("dragging");
    for (const id of captured){
      if (canvas.hasPointerCapture(id)) canvas.releasePointerCapture(id);
    }
  }
  function closeViewPanels(trigger){
    const panel = trigger.closest("details");
    document.querySelectorAll(".viewer-dock-panel[open], .model-controls[open]").forEach(d => { d.open = false; });
    if (panel && document.activeElement === trigger) panel.querySelector("summary")?.focus();
  }
  function startWalk(){
    setInspection(null);
    stopTour(); stopTakeoff();
    autoRotate = false; btnRotate.setAttribute("aria-pressed", "false");
    panOffset.set(0, 0, 0);
    let nose = -airplane.rotation.y;                                       // 機鼻（模型 +X）目前在世界座標的方位角
    nose += Math.round((theta - nose) / (2 * Math.PI)) * 2 * Math.PI;      // 從目前位置走最近的路到機鼻
    walk = { t0: performance.now(), from: { theta, phi, radius }, nose, phi: 1.36, r: Math.min(radiusMax, Math.max(radius, 12)),
      still: document.documentElement.classList.contains("mo-rm"), stop: -1 };
    btnWalk.setAttribute("aria-pressed", "true");
    btnWalk.textContent = I18N.t("viewer.walk.stop");
    // 收起擋住模型的面板（檢視工具、部位解說、可動部位）；繞機中要停止，可按標籤上的 × 或直接拖曳模型
    closeViewPanels(btnWalk);
    walkX.setAttribute("aria-label", I18N.t("viewer.walk.stop"));
    walkX.title = I18N.t("viewer.walk.stop");
    walkTag.hidden = false;
  }
  // 第 j 站（0–4，第 4 站回到機鼻）：先花 WALK_MOVE 移過去，再停 WALK_DWELL。標籤顯示要去（或已到）的那一站，移動中變暗
  function stepWalk(now){
    const w = walk, per = WALK_MOVE + WALK_DWELL, t = now - w.t0;
    if (t >= 4 * per + WALK_MOVE){ theta = w.nose - 2 * Math.PI; phi = w.phi; radius = w.r; stopWalk(); return; }
    const j = Math.floor(t / per), local = t - j * per, to = w.nose - j * Math.PI / 2;
    const from = j ? { theta: to + Math.PI / 2, phi: w.phi, radius: w.r } : w.from;
    const p = w.still ? 1 : Math.min(1, local / WALK_MOVE), e = p * p * (3 - 2 * p);
    theta = from.theta + (to - from.theta) * e;
    phi = from.phi + (w.phi - from.phi) * e;
    radius = from.radius + (w.r - from.radius) * e;
    walkTag.classList.toggle("moving", p < 1 || j > 3);
    const at = Math.min(j, 3);
    if (at === w.stop) return;
    w.stop = at;
    walkTxt.innerHTML = `<b>WALKAROUND ${at + 1}/4</b>${I18N.t("viewer.walk." + WALK_STOPS[at])}`;
    if (!w.still) walkTxt.animate([{ opacity: 0, translate: "0 6px" }, { opacity: 1, translate: "0 0" }], { duration: 260, easing: "ease-out" });
  }
  btnWalk.addEventListener("click", () => (walk ? stopWalk() : startWalk()));
  walkX.addEventListener("click", stopWalk);
  canvas.addEventListener("pointerdown", stopWalk);
  canvas.addEventListener("wheel", stopWalk, { passive: true });
  // 只有會搶鏡頭的控制鈕才停止繞機；收合或打開面板、引擎、截圖、標註點、可動部位、點部位都不影響
  const WALK_STOPPERS = ["btn-rotate", "btn-reset", "btn-pan", "btn-tour", "btn-takeoff"];
  document.querySelector(".controls").addEventListener("click", e => {
    const b = e.target.closest("button");
    if (b && WALK_STOPPERS.includes(b.id)) stopWalk();
  });

  /* ── 截圖匯出 ── */
  document.getElementById("btn-shot").addEventListener("click", () => {
    renderer.render(scene, camera);
    const a = document.createElement("a");
    a.download = `${MODEL_ID}-${I18N.field(DATA.title)}.png`.replace(/[\\/:*?"<>|]/g, "");
    a.href = canvas.toDataURL("image/png");
    a.click();
  });

  /* ── 一鍵展示模型具備的飛控面 ── */
  const btnDeploy = document.getElementById("btn-deploy");
  const deployPreset = {flaps: .67, slats: 1, spoilers: .35, ailerons: .5, elevators: .5, elevons: .5, rudder: .5};
  if (MODEL?.meta?.flightFlapLimit) deployPreset.flaps=MODEL.meta.flightFlapLimit/MODEL.meta.flapDegrees;
  const legacyDeploy = surfaces.some(({userData: s}) => !s.channel && Object.hasOwn(DEPLOY, s.type));
  const deployChannels = [...new Set(surfaces.map(s => s.userData.channel))]
    .filter(id => Object.hasOwn(deployPreset, id) && Object.hasOwn(articulation, id));
  const steeringSign=FlightControls.rightSign(MODEL);
  const channelInputs = new Map();
  function setChannel(id, value, animateDeploy = false){
    const state = articulation[id];
    if (value && (id==="fan_cowl" || id==="engine_access")){
      setEngineSpeed(0);
      if (articulation.reverse?.target) setChannel("reverse",0);
    }
    // Early CJs have a separate ground range. Apply the same limits to
    // the cockpit, the exterior sliders and the takeoff demonstration.
    if (value && MODEL.meta?.flightFlapLimit) {
      const limit=MODEL.meta.flightFlapLimit/MODEL.meta.flapDegrees;
      if (id==="gear") {
        for (const key of ["attenuator","lift_dump"]) if (articulation[key]?.target) setChannel(key,0);
        if (articulation.flaps.target>limit) setChannel("flaps",limit);
      }
      if (id==="flaps" && articulation.gear.target) value=Math.min(value,limit);
      if (id==="attenuator" && engineSpeed>18) setEngineSpeed(18);
    }
    if (value && kneelLocks.has(state)){
      const locked = kneelLocks.get(state);
      for (const [name, other] of Object.entries(articulation)){
        if (other.target && locked.includes(other)) setChannel(name,0);
      }
    }
    if (value && id==="prop_fold") setEngineSpeed(0);
    if (value && MODEL.meta?.foldForStorage){
      if (id === "wing_fold"){
        setEngineSpeed(0);
        for (const k of ["flaps","ailerons","gear"]) if (articulation[k].target) setChannel(k,0);
      } else if (["flaps","ailerons","gear"].includes(id) && articulation.wing_fold.target){
        setChannel("wing_fold",0);
      }
    }
    if (value && MODEL.meta?.baggageSliderLock && id==="cargo_aft") setEngineSpeed(0);
    if (value && MODEL.meta?.parkPropsForEntry && (id==="crew_door" || id==="service_door")) setEngineSpeed(0);
    const other = value && coupledControl(MODEL?.meta,id);
    if (other && articulation[other]?.target) setChannel(other,0,true);
    state.target = value;
    state.animateDeploy = animateDeploy;
    const control = channelInputs.get(id);
    if (!control) return;
    control.slider.value = id==="steer" ? value*steeringSign : value;
    const u = control.slider.valueAsNumber;
    let display = `${Math.round(u * 100)}%`;
    if (id==="flaps" && MODEL.meta?.flapDegrees) display=Math.round(value*MODEL.meta.flapDegrees)+"°";
    if (id === "nose" && MODEL.meta?.takeoffNose && pivotById.nose){
      const hinge = pivotById.nose.userData;
      const angle = Math.abs(hinge.angle) * hingeTravel(hinge,u) * 180/Math.PI;
      const fraction = Math.min(1, u / hinge.motion[1][0]);
      display = fraction < 1 ? I18N.field({zh:"護罩",en:"Visor",ja:"遮風板"})+" "+Math.round(100*fraction)+"%" : angle.toFixed(1)+"°";
    }
    if (control.readout) control.readout.textContent = display;
    control.slider.setAttribute("aria-valuetext", display);
  }
  const groundEquipment = ["wing_fold","nose_hatch","main_cargo","cargo_main","tailprop","cargo","stairs","propbrake","cargo_fwd","cargo_mid","cargo_aft","cargo_bulk",
                           "bulk_door","lower_hold","cabin_doors","crew_door","service_door","fan_cowl","engine_access","swingtail","attenuator","lift_dump"];
  function setGroundChannel(id, value, animate = false){
    // A cockpit handle and its outside slider must reconcile the same ground equipment.
    if (value && id==="gear"){
      for(const key of groundEquipment)if(articulation[key]?.target)setChannel(key,0);
      if(articulation.loading?.target)setChannel("loading",0);
    }else if(value && groundEquipment.includes(id) && articulation.gear?.target){
      setChannel("gear",0);
    }
    setChannel(id, value, animate);
    // Follow only deliberate ground inputs. A stored airborne pose must not lower the gear.
    const link=FlightControls.linkedInput(ground?.ratio,steeringSign,id,value,articulation.gear,articulation.loading);
    if(link)setChannel(link[0],link[1],animate);
  }
  function showReverseTravel(state){
    const control=channelInputs.get("reverse");
    if (!control?.readout) return;
    const actual=Math.round(state.now*100), demand=Math.round(state.target*100);
    const display=actual===demand ? demand+"%" : actual+"% → "+demand+"%";
    if (control.readout.textContent===display) return;
    control.readout.textContent=display;
    control.slider.setAttribute("aria-valuetext",display);
  }
  function isDeployed(){
    return !takeoff && (deployTarget > .5 || deployChannels.some(id => articulation[id].target !== 0));
  }
  function syncDeploy(){
    const on = isDeployed();
    btnDeploy.setAttribute("aria-pressed", String(on));
    btnDeploy.textContent = I18N.t(on ? "viewer.deploy.stow" : "viewer.deploy");
  }
  if (legacyDeploy || deployChannels.length){
    btnDeploy.hidden = false;
    syncDeploy();
    btnDeploy.addEventListener("click", () => {
      stopTakeoff();
      const extend = !isDeployed();
      deployTarget = legacyDeploy && extend ? 1 : 0;
      for (const id of deployChannels) setGroundChannel(id, extend ? deployPreset[id] : 0, true);
      syncDeploy();
    });
    document.addEventListener("langchange", syncDeploy);
  }
  if (MODEL.controls?.length || engineRotors.length){
    const details = document.createElement("details");
    details.className = "model-controls";
    const summary = document.createElement("summary");
    const heading = {zh: "可動部位", en: "Moving parts", ja: "可動部位"};
    details.append(summary);
    const labels = [];
    const groups = new Map();
    const electric = MODEL_ID === "velise" || MODEL_ID === "as33me";
    const categories = [
      [{zh:"操縱面", en:"Flight controls", ja:"操縦翼面"}, []],
      [{zh:"起落架", en:"Landing gear", ja:"降着装置"}, ["gear", "steer", "wheels"]],
      [electric ? {zh:"電動馬達",en:"Electric motor",ja:"電動モーター"} : {zh:"引擎", en:"Engines", ja:"エンジン"}, ["engine-speed", "intake", "reverse", "attenuator", "fan_cowl", "engine_access", "cooling_L", "cooling_R", "pitch", "propbrake", "mast"]],
      [{zh:"雷達", en:"Radar", ja:"レーダー"}, ["radome"]],
      [{zh:"空中攝影", en:"Aerial survey", ja:"航空撮影"}, ["photo_ports"]],
      [{zh:"裝載設備", en:"Load handling", ja:"荷役装置"}, ["crane","hoist","load_panel"]],
      [{zh:"貨艙", en:"Cargo", ja:"貨物室"}, ["loading", "nose_hatch", "swingtail", "cargo", "tailprop", "main_cargo", "cargo_main", "cargo_fwd", "cargo_mid", "cargo_aft", "cargo_bulk", "bulk_door", "lower_hold"]],
      [{zh:"客艙", en:"Cabin", ja:"客室"}, ["cabin_doors","crew_door","service_door","stairs","canopy","tray","overhead_bin"]]
    ];
    const content = document.createElement("div");
    if (GROUPED_CONTROLS){
      details.classList.add("model-controls-grouped");
      content.className = "model-controls-content";
      details.append(content);
      const ids = (MODEL.controls || []).map(c => c.id);
      if (engineRotors.length) ids.push("engine-speed");
      for (const [index, [name, members]] of categories.entries()){
        const matches = ids.filter(id => index ? members.includes(id)
          : !categories.slice(1).some(([, known]) => known.includes(id)));
        if (!matches.length) continue;
        const group = document.createElement("details");
        group.name = "aircraft-control-group";
        group.className = "model-controls-group";
        group.open = !groups.size;
        const title = document.createElement("summary");
        group.append(title);
        content.append(group);
        labels.push([title, name]);
        for (const id of matches) groups.set(id, group);
      }
    }
    details.addEventListener("pointerdown", pauseViewForControls);
    details.addEventListener("focusin", pauseViewForControls);
    if (engineRotors.length){
      const label = document.createElement("label");
      const heading = document.createElement("span");
      heading.className = "model-speed-field";
      const title = document.createElement("span");
      if (MODEL.meta?.rotorcraft){
        labels.push([title, {zh:"旋翼轉速",en:"Rotor speed",ja:"ローター回転数"}]);
      } else if (electric) {
        labels.push([title, {zh:"馬達轉速",en:"Motor speed",ja:"モーター回転数"}]);
      } else {
        title.dataset.i18n = "viewer.engine.speed";
        title.textContent = I18N.t(title.dataset.i18n);
      }
      engineSpeedValue = document.createElement("span");
      engineSpeedValue.className = "model-speed-value";
      engineSpeedValue.textContent = "0%";
      engineSpeedValue.setAttribute("aria-hidden", "true");
      heading.append(title, engineSpeedValue);
      engineSpeedInput = document.createElement("input");
      engineSpeedInput.type = "range";
      engineSpeedInput.min = 0;
      engineSpeedInput.max = 100;
      engineSpeedInput.step = 1;
      engineSpeedInput.value = 0;
      engineSpeedInput.dataset.control = "engine-speed";
      engineSpeedInput.setAttribute("aria-valuetext", "0%");
      engineSpeedInput.addEventListener("input", () => {
        const value = engineSpeedInput.valueAsNumber;
        stopTakeoff();
        pauseViewForControls();
        if (value > 0) resumeEngineSpeed = value;
        commandSpeed(value);
        executive?.syncThrust();
      });
      label.append(heading, engineSpeedInput);
      (groups.get("engine-speed") || details).append(label);
    }
    for (const c of MODEL.controls || []){
      const label = document.createElement("label");
      const title = document.createElement("span");
      const slider = document.createElement("input");
      slider.type = "range";
      slider.min = c.min; slider.max = c.max; slider.step = c.step; slider.value = 0;
      slider.dataset.control = c.id;
      slider.addEventListener("input", () => {
        const value = slider.valueAsNumber * (c.id==="steer" ? steeringSign : 1);
        stopTakeoff();
        pauseViewForControls();
        if ((articulation.steer && articulation.gear) && value !== 0){
          if (c.id === "gear") setChannel("steer", 0);
          if (c.id === "steer") setChannel("gear", 0);
        }
        if (value !== 0){
          if (c.id==="reverse"){
            for (const id of ["gear","fan_cowl","engine_access"]) if (articulation[id]) setChannel(id,0);
          }
          if (["gear","propbrake"].includes(c.id) && articulation.reverse) setChannel("reverse",0);
          if (c.id==="mast") setEngineSpeed(0);
        }
        if (articulation.loading && value !== 0){
          if (c.id === "loading"){
            for (const id of ["gear", "steer", "reverse"]) if (articulation[id]) setChannel(id, 0);
          } else if (["gear", "steer", "reverse"].includes(c.id)){
            setChannel("loading", 0);
            if (c.id === "gear") setChannel("steer", 0);
            if (c.id === "steer") setChannel("gear", 0);
          }
        }
        setGroundChannel(c.id, value);
        if (["reverse","gear","loading","fan_cowl","engine_access","mast","pitch","wing_fold","propbrake"].includes(c.id)) executive?.syncThrust();
        if (deployChannels.includes(c.id) || (c.id==="steer" && ground?.ratio)) syncDeploy();
      });
      let readout;
      if (GROUPED_CONTROLS){
        const field = document.createElement("span");
        field.className = "model-speed-field";
        readout = document.createElement("span");
        readout.className = "model-speed-value";
        readout.setAttribute("aria-hidden", "true");
        field.append(title, readout);
        label.append(field, slider);
      } else {
        label.append(title, slider);
      }
      (groups.get(c.id) || details).append(label);
      channelInputs.set(c.id, {slider, readout});
      setChannel(c.id, 0);
      labels.push([title, c.label]);
    }
    if (MODEL.meta?.loadPanel){
      station = createLoadPanel(MODEL,pivotById,articulation,channelInputs,hingeTravel,F);
    }
    if (MODEL.meta?.cabinSection){
      cabin = createCabinInspection(MODEL,body,articulation,setChannel,labels,F,pivotById,DATA.title);
    }
    if (MODEL.meta?.equipmentViews){
      const exit = document.createElement("button");
      exit.type = "button";
      exit.className = "equipment-overview ed-entry";
      exit.addEventListener("click", () => document.getElementById("btn-reset").click());
      document.body.append(exit);
      labels.push([exit, {zh:"返回全機",en:"Full aircraft",ja:"全体表示"}]);
      document.getElementById("btn-takeoff")?.addEventListener("click", () => {
        if (equipmentView) document.getElementById("btn-reset").click();
      }, true);
    }
    for (const view of MODEL.meta?.equipmentViews || []){
      const button = document.createElement("button");
      button.type = "button";
      button.dataset.equipmentView = view.label.en;
      if (view.control) button.dataset.inspectControl = view.control;
      button.addEventListener("click", () => {
        stopTakeoff();
        pauseViewForControls();
        deselect();
        airplane.rotation.y = 0;
        if (!view.control && (view.panel || MODEL.meta?.freightChannel || cabin)) closeViewPanels(button);
        if (cabin) setPan(false);
        if (view.control) {
          const range=channelInputs.get(view.control).slider;
          const row=range.closest("label");
          if (details.classList.contains("axis-compact") && !row.closest(".axis-slot")) {
            row.previousElementSibling.click();
          }
          range.focus({preventScroll:true});
        }
        setInspection(view);
        [theta, phi, radius] = view.camera;
        if (view.linkage) radius *= Math.max(1, .9/camera.aspect);
        if (view.label.en === "Load panel") radius = Math.min(radius, .227);
        camDirty = true;
        applyCamera();
        updateURL();
      });
      if(view===yawView && MODEL.meta.rudderStation){
        const link=document.createElement("button");
        link.type="button";
        link.dataset.trimStation=view.control;
        link.addEventListener("click",()=>executive?.openTrim());
        labels.push([link,{zh:"駕駛艙 · 方向舵配平",en:"Flight deck · Rudder trim",ja:"操縦室 · 方向舵トリム"}]);
        channelInputs.get(view.control).slider.closest("label").after(link);
      }
      labels.push([button, view.control && !view.fixedYaw && !view.linkage ? {zh:"近看 · "+view.label.zh+"（虛線為中立）", en:"View · "+view.label.en+" (dashes = neutral)", ja:"拡大 · "+view.label.ja+"（破線は中立）"} :
        {zh:"近看 · "+view.label.zh, en:"View · "+view.label.en, ja:"拡大 · "+view.label.ja}]);
      if (view.control) channelInputs.get(view.control).slider.closest("label").after(button);
      else (groups.get("hoist") || groups.get("load_panel") || groups.get(MODEL.meta?.freightChannel) || groups.get("tray") || details).append(button);
    }
    const reset = document.createElement("button");
    reset.type = "button";
    reset.addEventListener("click", () => {
      stopTakeoff();
      pauseViewForControls();
      station?.reset();
      executive?.resetCyclic();
      cabin?.reset();
      setEngineSpeed(0);
      deployTarget = 0;
      for (const id of Object.keys(articulation)) setChannel(id, 0);
      // Release any cockpit demand so the next tick cannot restart the propeller.
      executive?.syncThrust();
      syncDeploy();
    });
    details.append(reset);
    details.addEventListener("keydown", event => {
      if (!GROUPED_CONTROLS || event.key !== "Escape" || !details.open) return;
      event.stopPropagation();
      details.open = false;
      summary.focus();
    });
    function syncControls(){
      summary.textContent = F(heading);
      for (const [el, text] of labels) el.textContent = F(text);
      reset.textContent = F({zh:"還原可動部位",en:"Reset moving parts",ja:"可動部位をリセット"});
    }
    syncControls();
    document.addEventListener("langchange", syncControls);
    document.querySelector(".controls").prepend(details);
    if (GROUPED_CONTROLS) FlightControls.parts(details);
  }

  if (GROUPED_CONTROLS){
    const controls = document.querySelector(".controls");
    const movingParts = controls.querySelector(".model-controls");
    const dock = document.createElement("div");
    dock.className = "viewer-dock";
    function addDockPanel(title, content, className){
      const panel = document.createElement("details");
      panel.name = "viewer-dock-panel";
      panel.className = "viewer-dock-panel";
      const trigger = document.createElement("summary");
      const sync = () => { trigger.textContent = F(title); };
      sync();
      document.addEventListener("langchange", sync);
      content.classList.add("viewer-dock-content", className);
      panel.append(trigger, content);
      dock.append(panel);
      panel.addEventListener("toggle", () => {
        if (panel.open && movingParts) movingParts.open = false;
      });
      const close = () => {
        if (content.contains(document.activeElement)) trigger.focus();
        panel.open = false;
      };
      panel.addEventListener("keydown", event => {
        if (event.key !== "Escape" || !panel.open) return;
        event.stopPropagation();
        close();
      });
      return close;
    }

    const tools = document.createElement("div");
    for (const item of [...controls.children]){
      if (!item.classList.contains("model-controls")) tools.append(item);
    }
    addDockPanel({zh:"檢視工具", en:"View tools", ja:"表示ツール"}, tools, "viewer-dock-tools");
    const closeParts = addDockPanel({zh:"部位解說", en:"Aircraft parts", ja:"部位解説"},
      chipsEl, "viewer-dock-parts");
    chipsEl.addEventListener("click", event => {
      if (event.target.closest(".chip")) closeParts();
    });
    controls.classList.add("controls-compact");
    controls.append(dock);
    movingParts?.addEventListener("toggle", () => {
      if (movingParts.open) dock.querySelector(".viewer-dock-panel[open]")?.removeAttribute("open");
    });
  }

  /* ── 起飛示範：固定翼、直升機、拖曳及電動自力起飛 ── */
  const btnTakeoff = document.getElementById("btn-takeoff");
  const takeoffHud = document.getElementById("takeoff-hud");
  const takeoffPhase = document.getElementById("takeoff-phase");
  const takeoffProgress = document.querySelector(".takeoff-progress");
  const takeoffProgressFill = document.getElementById("takeoff-progress-fill");
  const runway = new THREE.Group();
  runway.visible = false;
  scene.add(runway);
  if (has3D){
    const vertical = MODEL.meta?.rotorcraft === true;
    const selfLaunch = !!(gliderSpan && articulation.mast && engineRotors.length);
    const aerotow = !!gliderSpan && !selfLaunch;
    if (vertical || selfLaunch || MODEL_ID === "velise"){
      const speedLabel = document.getElementById("takeoff-engine-label");
      speedLabel.dataset.i18n = vertical ? "viewer.takeoff.rotor" : "viewer.takeoff.motor";
      speedLabel.textContent = I18N.t(speedLabel.dataset.i18n);
    }
    btnTakeoff.hidden = false;
    const flapChannels = ["flaps", "slats"].filter(id => articulation[id]);
    const hasTakeoffFlaps = !gliderSpan && !vertical && ((flapChannels.length > 0 && MODEL.meta?.takeoffFlaps !== 0) ||
      surfaces.some(s => !s.userData.channel && (s.userData.type === "flap" || s.userData.type === "slat")));
    const preflight = selfLaunch ? 2.6 : hasTakeoffFlaps ? 2 : 0;
    const duration = 12 + preflight;
    const bounds = new THREE.Box3();
    Object.values(partGroups).forEach(g => bounds.expandByObject(g));
    const wingBounds = new THREE.Box3().setFromObject(partGroups.wing || airplane);
    const wingCenterX = (wingBounds.min.x + wingBounds.max.x) / 2;
    const wingFocusZ = wingBounds.max.z * .32;
    const width = Math.max(9, (bounds.max.z - bounds.min.z) * 1.45);
    const pavement = new THREE.MeshStandardMaterial({color:0x293746,roughness:1});
    const shoulder = new THREE.MeshStandardMaterial({color:0x495a50,roughness:1});
    const paint = new THREE.MeshBasicMaterial({color:0xf5f2e5});
    const light = new THREE.MeshBasicMaterial({color:0xffd990});
    function slab(w, d, x, y, z, material){
      const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, .012, d), material);
      mesh.position.set(x, y, z); runway.add(mesh);
    }
    slab(116, width+12, 0, -.065, 0, shoulder);
    slab(110, width, 0, -.045, 0, pavement);
    for (const side of [-1, 1]){
      slab(108, .07, 0, -.025, side*(width/2-.25), paint);
      for (let x=-49; x<=49; x+=7) slab(.12, .12, x, -.016, side*(width/2+.2), light);
      for (let z=.85; z<width/2-1; z+=.7){
        slab(2.6, .37, -49, -.022, side*z, paint);
        slab(2.6, .37, 49, -.022, side*z, paint);
      }
    }
    for (let x=-42; x<44; x+=7) slab(3.1, .12, x, -.021, 0, paint);

    // Follow the nose through rotation. The tug is ahead, outside the frame.
    let towLine, hook;
    if (aerotow){
      hook = new THREE.Vector3(-Infinity,0,0);
      partGroups.fuselage.traverse(mesh => {
        if (!mesh.isMesh) return;
        const p = mesh.geometry.attributes.position;
        for (let i=0; i<p.count; i++){
          if (p.getX(i)>hook.x) hook.set(p.getX(i),p.getY(i),0);
        }
      });
      hook.x -= .09;
      hook.y -= .075;
      const rope = new THREE.CylinderGeometry(.023,.023,55,8);
      rope.translate(0,27.5,0);
      towLine = new THREE.Mesh(rope,new THREE.MeshBasicMaterial({color:0xff982d}));
      runway.add(towLine);
    }

    const smooth = n => { n=Math.max(0,Math.min(1,n)); return n*n*(3-2*n); };
    const support = takeoffSupport(MODEL_ID, airplane, pivotById, partGroups, smooth);
    function takeoffStage(t){
      if (t>=duration) return "complete";
      const flightT = t-preflight;
      if (vertical){
        if (t<3.5) return "spinup";
        if (t<6.3) return "hover";
      }
      if (aerotow) return t<6 ? "towRoll" : t<9.8 ? "towClimb" : "release";
      if (selfLaunch){
        if (t<preflight) return "motorOut";
        if (flightT>=10.8) return "glide";
        if (flightT>=8) return "motorIn";
      }
      if (articulation.gear && flightT>=7 && flightT<9) return "gear";
      if (vertical || flightT>=6.3) return "climb";
      return t<preflight ? "flaps" : flightT>=4.5 ? "rotate" : "roll";
    }
    function syncTakeoffText(){
      if (!takeoff) return;
      takeoffPhase.textContent = I18N.t("viewer.takeoff." + takeoff.stage);
      btnTakeoff.textContent = I18N.t(takeoff.stage === "complete" ? "viewer.takeoff.replay" : "viewer.takeoff.stop");
    }
    stopTakeoff = function(){
      if (!takeoff) return;
      const s = takeoff.saved;
      takeoff = null;
      support.reset();
      airplane.position.copy(s.position); airplane.rotation.copy(s.rotation);
      applyGroundShadow();
      target.copy(s.target); panOffset.copy(s.panOffset); theta=s.theta; phi=s.phi; radius=s.radius;
      radiusMax=RAD_MAX;
      autoRotate=s.autoRotate; btnRotate.setAttribute("aria-pressed", String(autoRotate));
      deployTarget=s.deployTarget; deployNow=s.deployNow;
      for (const [id,value] of Object.entries(s.channels)){
        setChannel(id, value);
        articulation[id].now=s.positions[id];
      }
      if (MODEL.meta?.parkPropsForEntry && (articulation.crew_door?.now || articulation.service_door?.now)){
        for (const rotor of engineRotors){
          rotor.phase=0;
          rotor.pivot.quaternion.identity();
        }
      }
      setEngineSpeed(s.engineSpeed);
      splitThrust = s.splitThrust;
      applyDeploy();
      syncDeploy();
      grid.visible=s.gridVisible; runway.visible=false; hotspotLayer.hidden=false;
      takeoffHud.hidden=true; btnTakeoff.setAttribute("aria-pressed", "false");
      btnTakeoff.textContent=I18N.t("viewer.takeoff");
      if (s.part) selectPart(s.part);
    };
    function startTakeoff(){
      if (takeoff) stopTakeoff();
      closeViewPanels(btnTakeoff);
      const saved={
        position:airplane.position.clone(),rotation:airplane.rotation.clone(),
        target:target.clone(),panOffset:panOffset.clone(),theta,phi,radius,autoRotate,engineSpeed,splitThrust,
        deployTarget,deployNow,
        positions:Object.fromEntries(Object.entries(articulation).map(([id, st]) => [id, st.now])),
        channels:Object.fromEntries(Object.entries(articulation).map(([id, st]) => [id, st.target])),
        gridVisible:grid.visible,part:selectedPartId
      };
      stopTour(); deselect();
      panOffset.set(0,0,0);
      autoRotate=false; btnRotate.setAttribute("aria-pressed", "false");
      setEngineSpeed(0);
      for (const state of Object.values(articulation)) state.now=0;
      if (selfLaunch){
        articulation.mast.now=1;
        for (const rotor of engineRotors){
          rotor.phase=0;
          rotor.pivot.quaternion.identity();
        }
      }
      deployTarget=deployNow=0; applyDeploy();
      radiusMax=Math.max(48,RAD_MAX);
      grid.visible=false; runway.visible=true; hotspotLayer.hidden=true;
      shadow.position.set(0, .015, 0);
      shadow.rotation.z=0;
      shadow.scale.set(1.05,.58,1);
      if (articulation.gear) setChannel("gear", 0);
      for (const id of Object.keys(articulation)) if (id !== "gear") setChannel(id, 0);   // 擺尾、舵面等先歸零
      takeoff={saved,started:performance.now(),stage:takeoffStage(0),manualCamera:false,flaps:0};
      syncDeploy();
      takeoffHud.hidden=false; btnTakeoff.setAttribute("aria-pressed", "true");
      syncTakeoffText();
    }
    // Keep flying forward through tow release or motor stowage.
    const runwayTravel = time => gliderSpan
      ? (time<6 ? .7*time*time : 25.2+8.4*(time-6))
      : 68*smooth(time/11);
    const liftoffDistance = runwayTravel(6);
    function updateTakeoff(now){
      if (!takeoff) return;
      const t=Math.min(duration,(now-takeoff.started)/1000);
      const flightT=Math.max(0,t-preflight);
      if (selfLaunch){
        // Stop and index the propeller before folding it into the fuselage.
        // Follow the demo clock even if a slow GPU skips a few frames.
        // Stop at 9.4 s, align the two blades, then fold and close the bay.
        const stow = 1-smooth(t/1.05)+smooth((flightT-9.8)/.98);
        if (flightT>=9.4){
          takeoff.parkAngles ??= engineRotors.map(rotor=>rotor.phase);
          const u=smooth((flightT-9.4)/.4);
          engineRotors.forEach((rotor,i)=>{
            const a=takeoff.parkAngles[i];
            rotor.phase=a+(Math.round(a/Math.PI)*Math.PI-a)*u;
            rotor.pivot.quaternion.setFromAxisAngle(rotor.pivot.userData.axis,rotor.phase);
          });
        }
        setChannel("mast",stow);
        articulation.mast.now=stow;
        setEngineSpeed(100*smooth((t-1.1)/1.5)*(1-smooth((flightT-8)/1.4)));
      } else if (engineRotors.length){
        const idle = 18 * smooth(t/1.2);
        const spool = 82 * smooth(t/(preflight+3.2));
        const climbReduction = 18 * smooth((flightT-8.7)/2.3);
        setEngineSpeed(vertical ? 100*smooth(t/3.5) : idle+spool-climbReduction);
      }
      const rotate=smooth((flightT-4.5)/2.3);
      const climb=vertical ? .24*smooth((t-3.5)/2.4)+.76*smooth((t-6.8)/5) : smooth((flightT-6)/5.5);
      const travel=vertical ? 0 : runwayTravel(flightT);
      takeoff.rollDistance=Math.min(travel,liftoffDistance);
      const x=vertical ? -21+44*smooth((t-6)/6) : -26+travel;
      const angle=vertical ? -.076*smooth((t-6)/2)*(1-smooth((t-10)/2))
        : MODEL.meta?.tailwheel ? -(MODEL.meta.tailRise ?? .074)*smooth((flightT-1.9)/2.35)+(MODEL.meta.tailRotation ?? .148)*smooth((flightT-5.1)/2.6)
        : gliderSpan ? .05*rotate+.05*smooth((flightT-6)/2)-.12*smooth((flightT-9.8)/2) : .15*rotate;
      if (vertical && articulation.collective) setChannel("collective",.62*smooth((t-2.9)/1.45)+.19*smooth((t-6)/1.5));
      airplane.position.x=x;
      airplane.position.z=0;
      airplane.rotation.set(0,0,angle);
      takeoff.flightT=flightT;
      takeoff.climb=climb;
      shadow.position.x=x;
      shadow.material.opacity=.12*(1-climb*.94);
      const wingFocus=hasTakeoffFlaps ? 1-smooth(flightT/1.6) : 0;
      takeoff.wingFocus=wingFocus;
      if (!takeoff.manualCamera && (vertical || gliderSpan)){
        // Keep the near wing above the lower-right progress panel.
        theta=vertical ? 2.16-.42*climb : 2.115-.17*climb;
        phi=vertical ? .95+.19*climb : 1.26+.10*climb;
        const aspect=Math.max(FRAMING_ASPECT,camera.aspect);
        radius=vertical ? Math.max(19,20/aspect)+climb : gliderSpan*Math.max(1.17,1.30/aspect);
      } else if (!takeoff.manualCamera){
        // Side-on through rotation and retraction, clear of the near wing.
        const side = articulation.wheels ? smooth((flightT-1.6)/3.1)*(1-smooth((flightT-8.6)/2.6)) : 0;
        theta=(2.15-.25*climb+.38*wingFocus)*(1-side)+1.66*side;
        phi=(1.18+.36*climb-.19*wingFocus)*(1-side)+1.565*side;
        const aspect = Math.max(FRAMING_ASPECT, camera.aspect);
        const chaseRadius=Math.min(46,Math.max(20,19/aspect))+2*climb;
        const focusRadius=Math.min(30,Math.max(13,11/aspect));
        radius=chaseRadius*(1-wingFocus)+focusRadius*wingFocus;
      }
      if (MODEL.meta?.fixedGear && articulation.pitch) setChannel("pitch",.16*smooth((flightT-6.4)/3.1));
      // Independently adjustable piston cooling outlets stay open on climb-out.
      if (articulation.cooling_L) setChannel("cooling_L", smooth(t/1.1));
      if (articulation.cooling_R) setChannel("cooling_R", smooth(t/1.1));
      if (MODEL.meta?.takeoffNose && articulation.nose){
        // Lower the visor before drooping. Streamline only after positive climb.
        setChannel("nose", MODEL.meta.takeoffNose*smooth(t/1.65)*(1-smooth((flightT-8.35)/2.05)));
      }
      if (hasTakeoffFlaps){
        const flaps=.42*smooth(t/1.7)*(1-smooth((flightT-8.8)/1.9));
        if (Math.abs(flaps-takeoff.flaps)>.0001){ takeoff.flaps=flaps; applyDeploy(); }
        for (const id of flapChannels){
          // Passive An-2 slats are unloaded by the airflow in the tail-up
          // attitude. The times convey the sequence, not a flight model.
          const slat = MODEL_ID==="an2" && MODEL.meta?.tailRise
            ? smooth(t/.95)*(1-smooth((flightT-1.94)/2.28)) : Math.min(1,flaps/.42);
          setChannel(id,id==="slats" ? slat : flaps/.42*(MODEL.meta?.takeoffFlaps ?? .67));
        }
      }
      if (articulation.gear){
        // Only the MAX 10 extends its lever during rotation. Opening the
        // A330 doors here would couple bogie pitch to the hydraulic sequence.
        const retract=smooth((flightT-7)/1.7);
        const gear=link ? unload*rotate+(1-unload)*retract : retract;
        setChannel("gear", gear);
      }
      const stage=takeoffStage(t);
      if (stage!==takeoff.stage){ takeoff.stage=stage; syncTakeoffText(); }
      const progress=Math.round(t/duration*100);
      if (progress===takeoff.progress) return;
      takeoff.progress=progress;
      takeoffProgress.setAttribute("aria-valuenow",String(progress));
      takeoffProgressFill.style.width=progress+"%";
    }
    btnTakeoff.addEventListener("click", () => takeoff && takeoff.stage!=="complete" ? stopTakeoff() : startTakeoff());
    document.getElementById("takeoff-close").addEventListener("click", stopTakeoff);
    document.addEventListener("langchange", syncTakeoffText);
    document.addEventListener("keydown", e => { if (e.key==="Escape") stopTakeoff(); });
    // 渲染迴圈可同時用於檢視器與示範；不另開第二個 animation loop。
    airplane.userData.updateTakeoff=updateTakeoff;
    airplane.userData.seatOnRunway=()=>{
      const {flightT,climb,wingFocus}=takeoff;
      const angle=airplane.rotation.z;
      // Apply after the flight controls so gear animation cannot reset the axles.
      if (!vertical && articulation.wheels){
        support.roll(takeoff.rollDistance);
      }
      support.pose(angle,flightT,articulation.gear?.now || 0);
      // Through nose-up and suspension release, even the lowest moving
      // tyre must clear the runway. Freeze the baseline before retraction.
      if (flightT<=6.8 || takeoff.restY==null) takeoff.restY=support.clearance(angle);
      airplane.position.y=takeoff.restY+8*climb;
      if (towLine){
        const release=smooth((flightT-9.8)/1.5);
        towLine.visible=release<1;
        towLine.position.copy(hook).applyQuaternion(airplane.quaternion).add(airplane.position);
        towLine.position.x+=release*42;
        towLine.position.y-=release*2;
        towLine.rotation.z=-Math.PI/2+.09*smooth((flightT-5.8)/2)+.13*release;
      }
      target.set(airplane.position.x+wingCenterX*wingFocus,airplane.position.y+1.15-.4*wingFocus,wingFocusZ*wingFocus);
    };
  }

  /* ── 深連結：載入時自動選取部位、還原相機 ── */
  const params = new URLSearchParams(location.search);
  if (MODEL_ID === "a359" && engineRotors.length) {
    const pose = new URLSearchParams(location.hash.slice(1));
    for (const [id,st] of Object.entries(articulation)) {
      const val = Number(pose.get(id));
      if (pose.has(id) && Number.isFinite(val)) {
        st.now = THREE.MathUtils.clamp(val,st.min,st.max);
        setChannel(id,st.now);
      }
    }
    if (articulation.gear?.target && articulation.steer?.target){
      articulation.steer.now=0;
      setChannel("steer",0);
    }
    if (articulation.reverse?.target && ["gear","fan_cowl","engine_access"].some(k=>articulation[k]?.target)){
      articulation.reverse.now=0;
      setChannel("reverse",0);
    }
    if (pose.has("n1-left") && pose.has("n1-right")) {
      const pair = ["n1-left","n1-right"].map(k=>Number(pose.get(k)));
      if (pair.every(n=>Number.isFinite(n) && n>=0 && n<=100)) {
        // A forward-thrust command from the A350 cockpit cancels reverse.
        if (Math.max(...pair)>18 && articulation.reverse && !(pose.get("rev-locked")==="1" && articulation.reverse.target===1 && Math.max(...pair)<=70)) {
          articulation.reverse.now=0;
          setChannel("reverse",0);
        }
        setEngineSpeed((pair[0]+pair[1])/2);
        if (pair[0]!==pair[1]) splitThrust=pair;
      }
    }
    syncDeploy();
    const link=document.getElementById("deck-interior");
    function prepareInteriorLink() {
      const next = new URLSearchParams();
      for (const [id,st] of Object.entries(articulation)) next.set(id,st.target.toFixed(3));
      const reverse=articulation.reverse;
      const rpm = reverse?.target && reverse.now!==1 ? [18,18] : splitThrust || [engineSpeed,engineSpeed];
      if(reverse?.target===1&&reverse.now===1)next.set("rev-locked","1");
      for (const [i,side] of ["left","right"].entries()) {
        next.set("n1-"+side,rpm[i].toFixed(2));
        next.set("thrust-"+side,reverse?.target?0:Math.round(THREE.MathUtils.clamp((rpm[i]-22)/.76,0,100)));
      }
      for (const [axis,channel] of [["pitch","elevators"],["roll","ailerons"]]) {
        const input=Math.round(articulation[channel].target*100);
        const left=Number(pose.get("captain-"+axis)),right=Number(pose.get("officer-"+axis));
        const retain=Number.isFinite(left+right) && THREE.MathUtils.clamp(left+right,-100,100)===input;
        next.set("captain-"+axis,retain?left:input);
        next.set("officer-"+axis,retain?right:0);
      }
      link.hash=next.toString();
    }
    for (const event of ["focus","pointerdown","click"]) link.addEventListener(event,prepareInteriorLink);
  }
  const camParam = params.get("cam");
  if (camParam){
    const [t, p, r, y] = camParam.split(",").map(Number);
    if ([t, p, r, y].every(n => !Number.isNaN(n))){
      theta = t; phi = p; radius = r; airplane.rotation.y = y;
      autoRotate = false; btnRotate.setAttribute("aria-pressed", "false");
      camDirty = true;
    }
  }
  const panParam = params.get("pan");
  if (panParam){
    const offset = panParam.split(",").map(Number);
    if (offset.length === 3 && offset.every(Number.isFinite)){
      panOffset.fromArray(offset).clampLength(0, PAN_LIMIT);
    }
  }
  const executive = ["executive","light","airliner","rotor","ga","archive"].includes(DATA.interior) && has3D ? createExecutive(
    MODEL_ID, DATA.title, renderer, articulation, ()=>engineSpeed/100,
    (ch,u)=>{
      if(ch==="power")return commandSpeed(u*100);
      if(u && ["gear","loading","fan_cowl","engine_access","mast","propbrake"].includes(ch) && articulation.reverse)
        setChannel("reverse",0);
      if (u && ch==="gear" && articulation.steer) setChannel("steer",0,true);
      if (u && ch==="steer") {
        if (articulation.gear) setChannel("gear",0,true);
        if (articulation.loading) setChannel("loading",0,true);
      }
      setGroundChannel(ch,u,true);
    },
    ()=>{
      stopTakeoff();
      stopWalk();
      pauseViewForControls();
      deselect();
      closeViewPanels(document.getElementById("executive-open"));
    },updateURL, DATA.interior,fetchViewerJson,steeringSign,ground,MODEL.meta.rudderStation,inspectTrim
  ) : null;
  const roomParam = ["airliner","rotor","ga","archive"].includes(DATA.interior) ? "interior" : "cabin";
  if (executive && params.has("trimdeck") && yawView) executive.openTrim();
  else if (executive && params.has(roomParam)) executive.open(Number(params.get(roomParam))-1);
  else if (cabin && params.has("cabin")) {
    const index = Number(params.get("cabin"))-1;
    document.querySelectorAll("[data-equipment-view]")[index]?.click();
  }
  const wantPart = params.get("part");
  if (wantPart && PARTS[wantPart]) selectPart(wantPart);

  /* ── 渲染迴圈 ── */
  function resize(){
    cutawayWidth = panel.offsetWidth;
    renderer.setSize(innerWidth, innerHeight, false);
    camera.aspect = innerWidth / innerHeight;
    // Keep enough horizontal field of view for the airframe in portrait layouts.
    const halfFov = Math.tan(Math.PI / 8) * Math.max(1, FRAMING_ASPECT / camera.aspect);
    camera.fov = Math.min(90, THREE.MathUtils.radToDeg(2 * Math.atan(halfFov)));
    camera.updateProjectionMatrix();
  }
  window.addEventListener("resize", resize);
  resize();

  applyDeploy();  // Some gear doors are open at the neutral (gear-down) pose.
  if (yawView && !params.has("trimdeck") && params.get("inspect")==="yaw_trim" && !params.has("interior") && !params.has("cabin")) inspectTrim();
  if (params.get("inspect")==="rudder" && MODEL.meta?.equipmentViews?.some(v=>v.fixedYaw || v.linkage) && !params.has("interior") && !params.has("cabin")) inspectTrim("rudder");
  function inspectTrim(control=yawView?.control){
    const button=document.querySelector(`[data-inspect-control="${control}"]`);
    if(!button)return;
    const details=document.querySelector(".model-controls");
    details.open=true;
    const group=button.closest(".model-controls-group");
    if(group)group.open=true;
    button.click();
    if (!button.closest(".axis-rail")) button.scrollIntoView({block:"nearest"});
  }
  let lastFrame = performance.now();
  function tick(now = performance.now()){
    requestAnimationFrame(tick);
    // Keep fan animation sampling bounded, but don't make the sleeve
    // sequence run in slow motion on slower renderers.
    const seconds = Math.max(0, (now-lastFrame)/1000);
    const elapsed = Math.min(.05, seconds);
    lastFrame = now;
    if(!takeoff) executive?.stepThrust(seconds);
    airplane.userData.updateTakeoff?.(now);
    const {reverse,gear} = articulation;
    const speed=splitThrust ? Math.max(...splitThrust) : engineSpeed;
    const pitchActive=MODEL?.meta?.betaProp && articulation.pitch?.now>0;
    const seq=reverseSequence(reverse,speed,Math.min(seconds,.5),pitchActive ||
      gear?.now>0 || articulation.fan_cowl?.now>0 || articulation.engine_access?.now>0);
    if (seq.speed!==speed){
      const pair=splitThrust?.map(n=>Math.min(n,seq.speed));
      setEngineSpeed(pair ? (pair[0]+pair[1])/2 : seq.speed);
      if (pair && pair[0]!==pair[1]) splitThrust=pair;
    }
    // The AS 33 Me must park its two blades vertically before folding aft.
    // On the P2006T NG the front doors cross the swept prop discs.
    // Index the stopped two-blade props before opening either door.
    // On restart the eased door positions, not the slider targets, gate rotation.
    const parkForEntry = MODEL.meta?.parkPropsForEntry;
    const entryOpen = parkForEntry && (articulation.crew_door?.now || articulation.service_door?.now);
    let propsReady = true;
    if ((!takeoff && (articulation.mast?.target || articulation.prop_fold?.target)) || (parkForEntry && (articulation.crew_door?.target || articulation.service_door?.target))){
      for (const rotor of engineRotors){
        const offset = Math.round(rotor.phase / Math.PI) * Math.PI - rotor.phase;
        const limit = elapsed * 5;
        if (Math.abs(offset)>limit) propsReady = false;
        rotor.phase += Math.max(-limit,Math.min(offset,limit));
        rotor.pivot.quaternion.setFromAxisAngle(rotor.pivot.userData.axis,rotor.phase);
      }
    }
    const folding = MODEL.meta?.foldForStorage && articulation.wing_fold;
    // H125 has a baggage door in the path of the sliding door. Keep the
    // rotor at rest until the actual covers are back in place.
    // A restart immediately resets slider targets. Wait for the actual
    // covers to seat before driving any shaft, including the prop trail.
    const blocked = articulation.fan_cowl?.now || articulation.engine_access?.now ||
      folding?.now || (MODEL.meta?.baggageSliderLock && articulation.cargo_aft?.now);
    if (!document.hidden && (engineSpeed > 0 || MODEL.meta?.rotorcraft || propellerTrails)){
      for (const rotor of engineRotors){
        const demand = splitThrust ? splitThrust[rotor.pivot.userData.base.z < 0 ? 0 : 1] : engineSpeed;
        const speed = reverse?.now && !rotor.reversible ? Math.min(18,demand) : demand;
        const brake = articulation[rotor.brakeChannel]?.now ?? 0;
        // Gyroplane: the engine drives the pusher. The upper rotor spins up
        // during prerotation and autorotates with airflow in the takeoff roll.
        const freeRotor = MODEL.meta?.gyroplane && rotor.id==="autorotor";
        const fraction = freeRotor ? (takeoff ? Math.min(1,(takeoff.progress||0)/36) : 0) : speed/100;
        animateRotor(rotor, blocked || entryOpen ? 0 : fraction * (1-brake), seconds);
      }
    }
    if (autoRotate && !dragging) airplane.rotation.y += 0.0022;
    // A321 展開的逐格緩動，換算成經過時間以維持不同刷新率的速度。
    const blend = 1 - Math.pow(.88, elapsed * 60);
    const deployBlend = reducedMotion ? 1 - Math.pow(.90, elapsed * 60) : blend;
    let poseChanged = false;
    for (const state of Object.values(articulation)){
      const target = Number.isFinite(state.target)
        ? Math.max(state.min, Math.min(state.max, state.target)) : 0;
      if (state.now === target) continue;
      if (target && kneelLocks.get(state)?.some(other => other.now !== 0)) continue;
      if (folding && target){
        const { flaps, ailerons } = articulation;
        if (state === folding && (flaps.now || ailerons.now || gear.now)) continue;
        if (folding.now && (state === flaps || state === ailerons || state === gear)) continue;
      }
      if (!propsReady && target>0 && (state===articulation.mast || state===articulation.crew_door || state===articulation.service_door)) continue;
      if ((state===articulation.fan_cowl || state===articulation.engine_access) && target>0 && reverse?.now>0) continue;
      // Slider targets reset immediately, but the rendered mechanisms ease
      // into position. Wait for a straight fork before lifting the nose leg.
      if (state===gear && target>0 && (reverse?.now>0 || articulation.steer?.now)) continue;
      if (state===articulation.steer && target!==0 && gear?.now>0) continue;
      if (target>0 && MODEL?.meta?.nestedAirstair &&
          ((state===articulation.main_cargo && articulation.cabin_doors.now>0) ||
           (state===articulation.cabin_doors && articulation.main_cargo.now>0))) continue;
      if (target>0 && MODEL?.meta?.baggageSliderLock &&
          ((state===articulation.cabin_doors && articulation.cargo_aft?.now>0) ||
           (state===articulation.cargo_aft && articulation.cabin_doors?.now>0))) continue;
      // The Twin Otter rear leaf folds over the aft baggage hatch.
      if (target>0 && MODEL?.meta?.aftDoorOverlap &&
          ((state===articulation.cargo_fwd && articulation.cargo_aft.now>0) ||
           (state===articulation.cargo_aft && articulation.cargo_fwd.now>0))) continue;
      if (target>0 && MODEL?.meta?.flapDoorLock &&
          ((state===articulation.flaps && articulation.cargo_aft.now>0) ||
           (state===articulation.cargo_aft && articulation.flaps.now>0))) continue;
      if (target>0 && MODEL?.meta?.betaProp && state===articulation.pitch && reverse?.now>0) continue;
      const diff = target - state.now;
      // The flight clock has already eased the gear sequence. A second,
      // frame-dependent blend would leave the doors trailing the climb.
      const direct = (takeoff && (state===gear || (MODEL.meta?.takeoffNose && state===articulation.nose))) || (reducedMotion && !takeoff && !state.animateDeploy);
      if (kneelDurations.has(state) && !takeoff){
        // Give each door, jack and hinge phase time to clear the next one.
        const step = Math.min(seconds, .20) / kneelDurations.get(state);
        state.now = Math.abs(diff) <= step ? target : state.now + Math.sign(diff) * step;
      } else if (state === folding){
        // Constant hand speed: do not jump through the unlock and rotation
        // phases on the first few frames of an exponential interpolation.
        state.now += Math.sign(diff)*Math.min(Math.abs(diff),Math.min(seconds,.15)/3.2);
      } else if (state===reverse){
        if (state.now===seq.position) continue;
        state.now=seq.position;
      } else state.now = direct || Math.abs(diff) < .001
        ? target : state.now + diff * (state.animateDeploy ? deployBlend : blend);
      poseChanged = true;
    }
    if (reverse) showReverseTravel(reverse);
    if (deployNow !== deployTarget){
      const diff = deployTarget - deployNow;
      deployNow = Math.abs(diff) < .001 ? deployTarget : deployNow + diff * deployBlend;
      poseChanged = true;
    }
    if (poseChanged) applyDeploy();
    if (takeoff) airplane.userData.seatOnRunway();
    if (walk) stepWalk(now);
    if(takeoff) executive?.syncThrust();
    // Keep the outer aircraft live while the flight deck owns the renderer.
    const stick=executive?.mainStick;
    const shaft=stick&&engineRotors.find(r=>r.id==="mainshaft");
    if(shaft){
      const field=executive.active?"now":"target";
      const aft=stick.elevators[field]+(MODEL_ID==="bell412" ? articulation.trim.now*Math.PI/(36*.116) : 0);
      cyclicFeather(shaft,articulation.collective.now,
        takeoff?0:stick.ailerons[field],takeoff?0:aft);
    }
    if (executive?.draw(seconds,shaft)) return;
    station?.update(now,seconds);
    cabin?.update();
    applyCamera();
    frameCutaway(blend);
    updateCallout();
    updateHotspots();
    updateNavLights(now);
    renderer.render(scene, camera);
  }
  tick();

  overlay.classList.add("hidden");
}
