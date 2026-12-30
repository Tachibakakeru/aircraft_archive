// Rudder trim demonstrator. Local +Y faces the pilot, even on an overhead mount.
// The scale is normalized travel, not an angle or a flight-deck rigging reference.
function makeRudderStation(kit,root,pool){
  const [x,y,z,s,relief]=kit.mount, up=Math.sign(s), scale=Math.abs(s);
  const plate=new THREE.Group(), grip=new THREE.Group();
  plate.name="RUD TRIM";
  plate.position.set(x,y,z);
  plate.rotation.x=kit.retrofit?Math.PI/2:up<0?Math.PI:0;
  plate.scale.setScalar(scale*.001); // dimensions below are in mm
  root.add(plate);
  plate.add(grip);
  const dark=0x202a34, frame=0x516477, bright=0xe3ebed;
  function part(parent,geo,color,x,y,z){
    const material=typeof color==="number"?new THREE.MeshPhongMaterial({color,shininess:22}):color;
    const mesh=new THREE.Mesh(geo,material);
    mesh.position.set(x,y,z);
    parent.add(mesh);
    mesh.userData.action=kit.key;
    pool.push(mesh);
    return mesh;
  }
  function box(parent,w,h,d,c,x,y,z){
    return part(parent,new THREE.BoxGeometry(w,h,d),c,x,y,z);
  }
  function disc(parent,r,h,c,x,y,z){
    return part(parent,new THREE.CylinderGeometry(r,r,h,48),c,x,y,z);
  }
  if(kit.retrofit){
    // Rear-facing fascia under the instrument panel, with mounting flange.
    box(plate,92,67,70,dark,0,-33,0);
    box(plate,113,64,5,frame,0,-31,-55);
    for(const side of [-1,1])disc(plate,3,3,bright,side*43,8,-40);
  }
  const base=relief*1000/scale+2;
  box(plate,129,base+5,109,frame,0,(5-base)/2,0);
  box(plate,126,2,106,dark,0,6,0);
  const canvas=document.createElement("canvas");
  canvas.width=640;canvas.height=540;
  const ctx=canvas.getContext("2d");
  ctx.fillStyle="#202933";ctx.fillRect(0,0,640,540);
  ctx.textAlign="center";ctx.fillStyle="#f2f4e5";ctx.font="bold 38px sans-serif";
  ctx.fillText("RUD TRIM",320,56);
  ctx.fillStyle="#08171e";ctx.fillRect(200,79,240,64);
  ctx.fillStyle="#f4f5eb";ctx.fillText("L",85,340);ctx.fillText("R",555,340);
  for(let n=-5;n<=5;n++){
    ctx.fillStyle=n===0?"#79f7dc":"#e8e9dc";
    ctx.fillRect(318+46*n,167,5,n%5===0?27:15);
  }
  ctx.fillStyle="#b4c4cf";ctx.font="bold 23px monospace";
  ctx.fillText("L    ◀    NOSE    ▶    R",320,504);
  const face=part(plate,new THREE.PlaneGeometry(125,105),
    new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(canvas)}),0,7.15,0);
  face.rotation.x=-Math.PI/2;
  for(const a of [-56,56])for(const b of [-46,46]){
    disc(plate,3.1,1.5,frame,a,7.6,b);
    box(plate,4.6,.7,.7,dark,a,8.5,b).rotation.y=.5;
  }
  const marker=box(plate,4,1,7,new THREE.MeshBasicMaterial({color:0x65ffc2}),0,8,-14);
  grip.position.set(0,13,16);
  const ivory=kit.style==="wheel"?0xb4bfc5:bright;
  if(kit.style==="switch"){
    box(plate,64,5,41,frame,0,10,16);
    box(grip,56,10,32,0x111a23,0,5,0);
    for(const side of [-1,1]){
      box(grip,24,6,30,ivory,side*14,10,0).rotation.z=side*.16;
      for(let i=0;i<3;i++)box(grip,1.4,1.5,23,frame,side*(13+i*4),13.3+i*.64,0);
    }
  }else{
    disc(plate,29,6,frame,0,10.3,16);
    disc(grip,25,16,dark,0,7,0);
    for(let j=0;j<28;j++){
      const t=j*Math.PI/14;
      box(grip,2.3,13,3.6,frame,25*Math.sin(t),7,25*Math.cos(t)).rotation.y=t;
    }
    disc(grip,22,1,0x34404f,0,15,0);
    if(kit.style==="wheel"){
      disc(grip,7,11,ivory,0,21,-14);
      disc(grip,3,3,frame,0,17,0);
    }else{
      box(grip,16,12,39,ivory,0,21,0);
      box(grip,3,1,16,dark,0,27,-10);
    }
    box(grip,3,2,7,bright,0,16,-22);
  }
  // A momentary selector returns to centre when released. Keep its
  // accumulated command on the scale and aircraft, independently of the grip.
  let last=null,previous=0,travel=0;
  return {
    side(point){
      const x=plate.worldToLocal(point.clone()).x;
      return Math.abs(x)>3 ? Math.sign(x) : 0;
    },
    view:kit.retrofit?{eye:[x,y-.029*scale,z+.19*scale],target:[x,y,z+.014*scale],fov:49}:{eye:[x,y+up*.183*scale,z+.052*scale],target:[x,y+up*.014*scale,z],fov:49},
    update(u,dt=.016,held=false){
      const delta=u-previous;
      previous=u;
      const demand=Math.abs(delta)>.0001?Math.sign(delta):held?travel:0;
      travel+=(demand-travel)*(1-Math.exp(-24*dt));
      const n=Math.round(100*u);
      if(kit.style==="switch")grip.rotation.z=-travel*.24;
      else if(kit.style==="selector")grip.rotation.y=-travel*.75;
      else grip.rotation.y=-u*(kit.style==="wheel"?2.46:1.16);
      marker.position.x=u*45;
      if(n===last)return;
      last=n;
      ctx.fillStyle="#08171e";ctx.fillRect(200,79,240,64);
      ctx.fillStyle="#87ffd5";ctx.font="bold 42px monospace";
      ctx.fillText((n<0?"L ":n>0?"R ":"")+Math.abs(n)+"%",320,126);
      face.material.map.needsUpdate=true;
    }
  };
}
