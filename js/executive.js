// Cutaway, in metres. Share the exterior flight controls but keep its
// geometry out of the flight deck, so looking outside never crosses a shell.
function createExecutive(id, title, renderer, flight, power, command, enter, leave, airliner, readJson) {
  const lang = (zh,en,ja) => I18N.field({zh,en,ja});
  const labels = [
    ["駕駛艙","Flight deck","操縦室"],["機長席","Captain","機長席"],["副駕駛","First officer","副操縦席"],
    ["中央台","Pedestal","中央コンソール"],["頂板","Overhead","天井パネル"],
    ["客艙","Cabin","客室"],["走道","Aisle","通路"],["摺桌","Club table","テーブル"],["後艙","Aft lounge","後部客室"]
  ];
  const urlKey=airliner?"interior":"cabin";
  if(airliner){
    labels[6]=["向前看","Forward aisle","通路前方"];
    labels[7]=["餐桌","Tray table","テーブル"];
    labels[8]=["行李櫃","Overhead bin","荷物棚"];
    labels.push(["窗邊","Window","窓側"],["服務區","Galley","ギャレー"]);
  }
  let model,root,eye,rig,panels,light,pool,request,active=false,index=0;
  let yaw=0,pitch=0,zoom=1,table=0,tableTarget=0,lightOn=false,system=false,lit=true;
  const deck=document.createElement("dialog");
  deck.className="ex-room";

  document.body.append(deck);
  const make=(host,tag,cls)=>{
    const el=document.createElement(tag);
    el.className=cls;
    host.append(el);
    return el;
  };
  const surface=make(deck,"div","ex-look");

  const head=make(deck,"div","ex-head");
  const name=make(head,"div","ex-name");
  const line=make(name,"strong",""),caption=make(name,"small","");
  const nav=make(deck,"div","ex-strip");
  new ResizeObserver(()=>deck.style.setProperty("--strip-h",nav.offsetHeight+"px")).observe(nav);
  const actions=make(deck,"div","ex-actions");
  const hint=make(deck,"div","ex-message");
  hint.setAttribute("role","status");
  const tip=make(deck,"div","ex-tip");
  tip.hidden=true;
  const translations=[];
  function label(el,words){translations.push([el,words]);el.textContent=lang(...words);return el;}
  function button(host,text,click){
    const el=label(make(host,"button",""),text);
    el.type="button";
    el.addEventListener("click",click);
    return el;
  }
  const reset=button(head,["置中","Centre","中央"],()=>orient());
  const back=button(head,["返回全機","Exterior","機体に戻る"],close);
  const access=document.createElement("button");
  access.type="button";
  access.id="executive-open";
  access.className="tool-btn";
  document.getElementById("deck-interior").after(access);
  label(access,["駕駛艙／客艙","Deck / Cabin","操縦室・客室"]);
  access.onclick=()=>open(0);
  const tabs=labels.map((words,i)=>button(nav,words,()=>open(i)));
  const lever=make(actions,"div","ex-sliders");
  const group=make(actions,"div","ex-switches");
  const sliders = {};
  for (const [key,text] of [
      ["power",["推力","Power","推力"]],["ailerons",["滾轉","Roll","ロール"]],
      ["elevators",["俯仰","Pitch","ピッチ"]],["flaps",["襟翼","Flaps","フラップ"]],
      ["spoilers",["擾流板","Spoilers","スポイラー"]]]){
    if(key!=="power"&&!flight[key])continue;
    const row=make(lever,"label","");
    label(make(row,"span",""),text);
    const meter=make(row,"input","");
    meter.type="range";meter.min=["ailerons","elevators"].includes(key)?-100:0;meter.max=100;
    const out=make(row,"output","");
    meter.oninput=()=>command(key,Number(meter.value)/100);
    sliders[key]=[meter,out];
  }
  function toggleLight(){lightOn=!lightOn;lights();}
  function toggleTable(){tableTarget=1-tableTarget;lights();}
  function toggleSystem(){system=!system;lights();}
  function toggleAvionics(){lit=!lit;lights();}
  const avionics=button(group,["儀表","Displays","計器"],toggleAvionics);
  const mfd=button(group,["系統頁","Systems","システム"],toggleSystem);
  const lamp=button(group,["照明","Light","照明"],toggleLight);
  const cabinParts={
    bin:{view:8,words:["開關行李櫃","Move bin","荷物棚の開閉"]},
    blind:{view:9,words:["升降遮光板","Move shade","日よけの開閉"]}
  };
  if(airliner)for(const motion of Object.values(cabinParts)){
    motion.to=motion.now=0;
    motion.button=button(group,motion.words,()=>togglePart(motion));
    motion.button.setAttribute("aria-pressed","false");
  }
  function togglePart(motion){
    motion.to=1-motion.to;
    motion.button.setAttribute("aria-pressed",String(Boolean(motion.to)));
  }
  const fold=button(group,["收放桌板","Fold table","テーブル開閉"],toggleTable);
  const controls=button(group,["操作桿","Controls","操作"],()=>{
    lever.hidden=!lever.hidden;lights();
  });
  function lights(){
    for(const [el,v] of [[avionics,lit],[mfd,system],[lamp,lightOn],[fold,tableTarget],[controls,!lever.hidden]])
      el.setAttribute("aria-pressed",String(!!v));
    mfd.disabled=!lit;
    if(light) light.intensity=lightOn ? 1.15 : 0;
  }
  const updateLabels=()=>{
    for(const [el,text] of translations)el.textContent=lang(...text);
    line.textContent=I18N.field(title);
    deck.setAttribute("aria-label",line.textContent+" · "+lang(...labels[index]));
    tip.hidden=index!==4;
    if(!tip.hidden)tip.textContent=lang("左紅鍵切換儀表電源，右白鍵切換照明","Red switch · displays    /    White switch · lights","赤は計器電源、白は照明");
    if(!model)return;
    if(index>=11 && model.extraLabels){
      caption.textContent=lang(...labels[index])+lang(" · 獨立展示"," · Separate exhibit"," · 独立展示");
      return;
    }
    if(index>=5 && model.widebody){
      caption.textContent=model.layout.split("").join(" + ")+"   ·   "+model.seats+
        lang(" 席展示"," sample seats"," 席の展示")+(id==="b779"?lang(" · 樣艙"," · Mock-up"," · モックアップ"):"");
      return;
    }
    caption.textContent=index<5 ? model.suite+"   ·   "+lang("地面示意","Ground demo","地上デモ")
      : model.width.toFixed(2)+" × "+model.height.toFixed(2)+" m   ·   "+model.seats+lang(" 席展示"," sample seats"," 席の展示");
  };
  document.addEventListener("langchange",updateLabels);
  const scene=new THREE.Scene();
  const camera=new THREE.PerspectiveCamera(60,1,.007,440);
  const ray=new THREE.Raycaster();
  function build(m){
    for(const words of m.extraLabels||[]){
      const i=labels.push(words)-1;
      tabs.push(button(nav,words,()=>open(i)));
    }
    if(m.dimmable)cabinParts.blind.words.splice(0,3,"電子調光窗","Window tint","電子調光窓");
    if(m.airliner)translations.find(([el])=>el===fold)[1]=["收放餐桌","Fold table","テーブル開閉"];
    if(m.light){
      for(const [i,words] of [
        [3,["動力控制","Power controls","出力操作"]],[4,["儀表板","Instruments","計器盤"]],
        [6,["向前看","Look forward","前方を見る"]],[7,["出風口","Air vents","吹出口"]],
        [8,["側窗","Window","窓側"]]
      ]) labels[i].splice(0,3,...words);
      translations.find(([el])=>el===fold)[1]=["調整風向","Aim vents","風向調整"];
    }
    root=new THREE.Group();scene.add(root);
    rig=new Map();panels=[];pool=[];
    const ambient=new THREE.HemisphereLight(0xfff7eb,0x8298ac,.92);
    scene.add(ambient);
    const sun=new THREE.DirectionalLight(0xfff2d6,.74);
    sun.position.set(3,6,-4);scene.add(sun);
    eye=new THREE.PointLight(0xdceaff,.25,2.7);
    light=new THREE.PointLight(0xffd59a,0,3.5);
    scene.add(light,eye);
    for(const joint of m.rig){
      const node=new THREE.Group();node.position.fromArray(joint.pv);
      rig.set(joint.id,{node,joint});root.add(node);
    }
    const materials=new Map();
    const bytes=str=>Uint8Array.from(atob(str),c=>c.charCodeAt(0));
    for(const part of m.meshes){
      const coords=new Uint16Array(bytes(part.q).buffer),xyz=new Float32Array(coords.length);
      for(let i=0;i<coords.length;i++)xyz[i]=coords[i]*part.qs[i%3]+part.qo[i%3];
      const geo=new THREE.BufferGeometry();
      geo.setAttribute("position",new THREE.BufferAttribute(xyz,3));
      geo.setIndex(new THREE.BufferAttribute(new Uint16Array(bytes(part.i).buffer),1));
      geo.computeVertexNormals();
      const mat=part.name.split(" ").pop();
      if(mat==="electro"){
        cabinParts.blind.glass=new THREE.MeshBasicMaterial({color:new THREE.Color(...part.c),
          transparent:true,depthWrite:false,opacity:.06});
        materials.set(mat,cabinParts.blind.glass);
      }
      if(!materials.has(mat)){
        const c=new THREE.Color(...part.c);
        if(["bay","charcoal","bezel","suede"].includes(mat)) c.multiplyScalar(1.64);
        const emissive=/^(lamp|green|amber|cream|blue|cyan)$/.test(mat);
        materials.set(mat,emissive ? new THREE.MeshBasicMaterial({color:c}):
          new THREE.MeshPhongMaterial({color:c,shininess:/alloy|chrome/.test(mat)?78:12,
            specular:/alloy|chrome/.test(mat)?0x677381:0x0b0d0f}));
      }
      // Multiple equal rows share a draw call without repeating the vertex buffer.
      const positions=part.repeatZ;
      const mesh=positions?new THREE.InstancedMesh(geo,materials.get(mat),positions.length)
                          :new THREE.Mesh(geo,materials.get(mat));
      if(positions){
        const matrix=new THREE.Matrix4();
        positions.forEach((z,i)=>mesh.setMatrixAt(i,matrix.makeTranslation(0,0,z)));
        mesh.frustumCulled=false;
      }
      mesh.name=part.name;
      if(part.name.startsWith("Tint glass "))mesh.userData.action="blind";
      if(part.joint){
        const {node,joint}=rig.get(part.joint);
        mesh.position.copy(node.position).negate();node.add(mesh);
        mesh.userData.action=joint.channel;
      } else root.add(mesh);
      pool.push(mesh);
    }
    for(const panel of m.displays){
      const draw=executiveScreen(panel,m);
      panels.push(draw);
      root.add(draw.plane);pool.push(draw.plane);
      draw.plane.userData.action="screen";
    }
    executiveApron(scene);
  }
  function orient(){
    if(!model)return;
    const view=model.views[index];
    camera.position.fromArray(view.eye);
    const dir=new THREE.Vector3(...view.target).sub(camera.position).normalize();
    pitch=Math.asin(dir.y);
    yaw=Math.atan2(-dir.x,-dir.z);
    zoom=1;
    light.position.set(view.eye[0],view.eye[1]+.12,view.eye[2]-.07);
    eye.position.copy(camera.position);
  }
  async function open(i){
    if(!Number.isInteger(i)||i<0||(model&&i>=labels.length))return;
    if(!active){

      enter();
      document.body.classList.add("ex-active");
      active=true;
      deck.showModal();
    }
    index=i;
    if(!model){
      nav.hidden=actions.hidden=reset.hidden=true;
      hint.textContent=lang("載入艙內模型…","Loading interior…","機内を読み込み中…");
      hint.hidden=false;
      try {
        if(!request)request=readJson("models/interiors/"+id+".json?v=482")
          .then(m=>{build(m);model=m;});
        await request;
      }catch(e){
        console.error(e);request=null;
        hint.textContent=lang("載入失敗，請返回全機再試。","Return to the aircraft and try again.","読み込めません。機体に戻って再試行してください。");
        return;
      }
    }
    if(!active)return;
    index=Math.min(index,model.views.length-1);
    hint.hidden=true;nav.hidden=actions.hidden=reset.hidden=false;
    for(const [j,tab] of tabs.entries()){
      tab.hidden=j>=model.views.length;
      tab.setAttribute("aria-pressed",String(j===index));
    }
    const current=tabs[index];
    const room=nav.clientWidth;
    if(nav.scrollWidth>room)nav.scrollLeft=current.offsetLeft-(room-current.offsetWidth)/2;
    const cabin=index>=5;
    avionics.hidden=controls.hidden=cabin;
    mfd.hidden=cabin||!model.displays.some(p=>p.kind==="eng"||p.kind==="nav");
    if(cabin||index===4||index===0)lever.hidden=true;
    fold.hidden=index!==7;
    if(airliner)for(const motion of Object.values(cabinParts))motion.button.hidden=index!==motion.view;
    updateLabels();lights();orient();
    const url=new URL(location.href);
    if(airliner)url.searchParams.delete("cabin");
    url.searchParams.set(urlKey,index+1);
    history.replaceState(null,"",url);
  }
  deck.addEventListener("cancel",()=>close());
  function close(){
    if(!active)return;
    fingers.clear();drag=null;
    active=false;deck.close();
    document.body.classList.remove("ex-active");
    const url=new URL(location.href);url.searchParams.delete(urlKey);history.replaceState(null,"",url);
    leave();

  }
  document.addEventListener("keydown",e=>{
    if(!active||e.altKey||e.metaKey||e.ctrlKey)return;
    e.stopPropagation();
    if(!model||e.target.matches("input"))return;
    if(e.key==="ArrowLeft"||e.key==="ArrowRight"){
      e.preventDefault();open((index+(e.key==="ArrowLeft"?-1:1)+model.views.length)%model.views.length);
    }
  },true);
  let drag=null;
  const limit=THREE.MathUtils.clamp;
  const fingers=new Map();
  const span=()=>{
    const [a,b]=fingers.values();
    return Math.max(12,Math.hypot(a.x-b.x,a.y-b.y));
  };
  surface.onpointerdown=e=>{
    if(e.button!==0||fingers.size>=2)return;
    surface.setPointerCapture(e.pointerId);
    const pos={x:e.clientX,y:e.clientY};
    fingers.set(e.pointerId,pos);
    drag=fingers.size===2 ? {dist:span(),zoom,moved:true} :
      {id:e.pointerId,...pos,yaw,pitch,moved:false};
  };
  surface.onpointermove=e=>{
    if(!fingers.has(e.pointerId))return;
    fingers.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if(fingers.size===2){
      zoom=limit(drag.zoom*span()/drag.dist,.65,2.45);
      return;
    }
    const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
    if(Math.hypot(dx,dy)>4)drag.moved=true;
    if(!drag.moved)return;
    yaw=drag.yaw+dx*.004/zoom;
    pitch=limit(drag.pitch+dy*.004/zoom,-1.54,1.54);
  };
  surface.onpointerup=surface.onpointercancel=surface.onlostpointercapture=e=>{
    if(!fingers.delete(e.pointerId))return;
    const tap=e.type==="pointerup"&&!drag.moved;
    drag=fingers.size ? {...fingers.values().next().value,yaw,pitch,moved:true} : null;
    if(!tap||!model)return;
    ray.setFromCamera({x:2*e.clientX/innerWidth-1,y:1-2*e.clientY/innerHeight},camera);
    const action=ray.intersectObjects(pool,false)[0]?.object.userData.action;
    if(action==="table"||action==="vent")toggleTable();
    if(airliner&&cabinParts[action])togglePart(cabinParts[action]);
    if(action==="display")toggleAvionics();
    if(action==="light")toggleLight();
    if(action==="screen"){if(lit)toggleSystem();else toggleAvionics();}
    if(action==="power")command("power",power()>.1?0:.72);
    if(action==="flaps"||action==="spoilers")command(action,flight[action].target>.5?0:1);
    if(action==="ailerons")command(action,flight.ailerons.target>.4 ? -.65:flight.ailerons.target<-.4?0:.65);
  };
  surface.addEventListener("wheel",e=>{
    e.preventDefault();zoom=limit(zoom*Math.exp(-limit(e.deltaY,-100,100)*.0014),.65,2.45);
  },{passive:false});
  function draw(dt){
    if(!active||!model)return false;
    const view=model.views[index];
    const aspect=innerWidth/innerHeight;
    camera.rotation.set(pitch,yaw,0,"YXZ");
    const fov=Math.min(99,view.fov+(aspect<1?21:0));
    if(camera.fov!==fov||camera.aspect!==aspect||camera.zoom!==zoom){
      camera.fov=fov;camera.aspect=aspect;camera.zoom=zoom;camera.updateProjectionMatrix();
    }
    table+=(tableTarget-table)*(1-Math.exp(-7*dt));
    if(Math.abs(tableTarget-table)<.0005)table=tableTarget;
    const state={table,vent:table,spoilers:0,power:power(),display:lit?0:1,light:lightOn?1:0};
    for(const [ch,[bar,out]] of Object.entries(sliders)){
      const target=ch==="power"?state.power:flight[ch].target;
      if(ch!=="power")state[ch]=flight[ch].now;
      const value=Math.round(state[ch]*100);
      if(out.value!==value+"%")out.value=value+"%";
      const desired=Math.round(target*100);
      if(bar.valueAsNumber!==desired)bar.value=desired;
    }
    if(airliner)for(const [channel,motion] of Object.entries(cabinParts)){
      motion.now+=(motion.to-motion.now)*(1-Math.exp(-6*dt));
      if(Math.abs(motion.now-motion.to)<.0005)motion.now=motion.to;
      state[channel]=motion.now;
      if(motion.glass)motion.glass.opacity=.06+.914*motion.now;
    }
    for(const {node,joint} of rig.values()){
      node.rotation.set(...joint.ax.map(x=>x*state[joint.channel]*joint.angle));
      if(joint.pitch)node.rotation.x=state.elevators*joint.pitch;
      if(joint.slide){
        const v=joint.channel==="ailerons"?state.elevators:state[joint.channel];
        node.position.fromArray(joint.pv);
        for(let j=0;j<3;j++)node.position.setComponent(j,joint.pv[j]+v*joint.slide[j]);
      }
    }
    if(index<5||model.light)for(const p of panels)p.update(state,system,lit,flight.gear?.now??0);
    renderer.render(scene,camera);
    return true;
  }
  return {open,draw,get active(){return active;}};
}


function executiveScreen(panel,model) {
  const surface=document.createElement("canvas"),ctx=surface.getContext("2d");
  const W=surface.width=panel.kind==="mcp"?1280:480;
  const H=surface.height=Math.round(W*panel.h/panel.w);
  const map=new THREE.CanvasTexture(surface);
  map.minFilter=THREE.LinearFilter;map.generateMipmaps=false;
  const plane=new THREE.Mesh(new THREE.PlaneGeometry(panel.w,panel.h),new THREE.MeshBasicMaterial({map}));
  plane.position.fromArray(panel.centre);
  const white="#e2f6ff",green="#4be9aa",aqua="#61cbfc",pink="#ff71ed",black="#061120";
  function fill(c,x,y,w,h){ctx.fillStyle=c;ctx.fillRect(x,y,w,h);}
  function text(s,x,y,c=white,size=18){
    ctx.font="bold "+size+"px monospace";ctx.textAlign="center";ctx.fillStyle=c;ctx.fillText(s,x,y);
  }
  function arc(x,y,r,c,from=0,to=2*Math.PI,width=2){
    ctx.strokeStyle=c;ctx.lineWidth=width;ctx.beginPath();ctx.arc(x,y,r,from,to);ctx.stroke();
  }
  // Keep the secondary ECAM/EICAS/system display distinct from the map
  // and engine indications. The original display assignments vary by ship.
  const [station,height]=panel.centre;
  const secondary=model.airliner && (panel.kind==="sys" ||
    (panel.kind==="eng" && model.displays.some(p=>p.kind==="eng"&&
      (p.centre[1]>height+.01 || (p.centre[1]===height&&p.centre[0]<station)))) ||
    (panel.kind==="nav" && ((model.deck.startsWith("A320")&&station===0)||
      (model.deck==="CRJ"&&station>0&&station<.2))));
  const showSpoilers=!model.airliner||model.rig.some(j=>j.channel==="spoilers");
  const combined=panel.kind==="nav"&&!model.displays.some(d=>d.kind==="eng");
  let cache="";
  function update(state,systems,on,gear){
    const throttle=Math.round(100*state.power),roll=Math.round(100*state.ailerons);
    const flap=Math.round(100*state.flaps),spoiler=Math.round(100*state.spoilers);
    const pitch=Math.round(100*state.elevators);
    const key=[throttle,roll,pitch,flap,spoiler,systems,on,Math.round(gear*100)].join(",");
    if(cache===key)return;
    cache=key;
    fill(on?black:"#06090d",0,0,W,H);
    if(on){
      const kind=panel.kind;
      if(kind==="mcp"){
        for(const [i,s] of ["SPD  ---","HDG  230","ALT  05000", "VS    0000"].entries())
          text(s,161+i*317,H*.76,green,Math.min(H*.71,38));
      }else if(kind==="standby"){
        fill("#1271b6",52,H*.06,376,H*.434);fill("#995132",52,H*.494,376,H*.42);
        fill(white,52,H*.494,376,5);
        for(let j=-3;j<=3;j++)fill(white,200,H*.49+j*H*.105,80,4);
        fill("#ffbf00",95,H*.48,115,10);fill("#ffbf00",270,H*.48,115,10);
        text("1013",240,H*.98,aqua,22);
      }else if(kind==="pfd"&&model.id==="dc10"){
        // ADI horizon behind a physical circular mask. Link to the demo
        // controller like the side-stick cue, not a flight dynamics model.
        ctx.save();
        ctx.translate(240,H/2);
        ctx.rotate(-roll*.005);
        ctx.translate(0,pitch*1.17);
        fill("#156397",-385,-500,770,500);fill("#835031",-385,0,770,500);
        fill(white,-313,-2,626,4);
        for(let j=-6;j<=6;j++)if(j){
          const half=j%2?29:64;
          fill(white,-half,j*36,2*half,3);
          if(j%2===0)text(String(5*Math.abs(j)),half+23,j*36+7,white,19);
        }
        ctx.restore();
        for(const dir of [-1,1]){
          fill("#f9a321",240+dir*121-49,237,98,9);
          fill("#f9a321",240+dir*77-5,237,10,33);
        }
        fill("#f9a321",234,234,12,12);
      }else if(kind==="pfd"){
        const mid=H*.455;
        fill("#1269ba",0,0,W,mid);fill("#855531",0,mid,W,H*.34);fill(white,0,mid,W,3);
        for(let i=-4;i<=4;i++){
          const r=i%2?34:68,y=mid+i*H*.055;
          fill(white,240-r,y,2*r,2);
          if(i%2===0&&i)text(Math.abs(5*i),240-r-17,y+6,white,15);
        }
        arc(240,mid,116,white,3.53,5.9);
        fill("#ffc027",173,mid-3,54,6);fill("#ffc027",253,mid-3,54,6);
        fill("#ffc027",237,mid-3,6,6);
        fill(white,368,H*.23,2,H*.44);fill(pink,360,mid-pitch*H*.002-3,18,6);
        for(const x of [6,389]){
          fill("#07192ade",x,0,83,H*.79);
          for(let i=-4;i<=4;i++)text(x===6?Math.max(0,20-10*i):100-20*i,x+41,mid+6+i*H*.082,white,16);
          fill(black,x,mid-17,85,33);text(x===6?"---":"100",x+42,mid+10,green,27);
        }
        fill(black,0,H*.79,W,H*.21);text("230°",240,H*.861,aqua,21);
        text("GND",52,H*.929,green);text("1013",419,H*.929,aqua);
        fill(white,126,H*.924,228,2);fill(pink,236+roll*.98,H*.899,8,H*.054);
        text("ROLL",240,H*.986,white,13);
      }else if(secondary){
        // Relative travel only. No simulated pressure, weight or wind readings.
        text(systems?"WHEEL   /   DEMO":"F/CTL   /   DEMO",240,33,aqua,24);
        if(systems){
          for(const [x,y] of [[240,.23],[105,.48],[375,.48]]){
            fill(white,x-23,H*y,46,3);
            fill(green,x-2,H*y,4,H*.18*(1-gear));
            for(const dx of [-9,9])fill(green,x+dx-5,H*(y+.18*(1-gear))-3,10,H*.07);
          }
          text(gear<.01?"DOWN":gear>.99?"UP":"TRANSIT",240,H*.87,green,24);
        }else{
          const bars=[["AIL L",roll],["AIL R",-roll],["ELEV",pitch],["FLAP",flap]];
          for(const [i,[tag,value]] of bars.entries()){
            const y=H*(.25+i*.19);
            text(tag,74,y+7,white,21);
            fill("#6599ad",140,y-1,202,3);
            fill(white,240,y-9,2,18);
            fill(green,236+value,y-12,10,24);
            text(value+"%",404,y+7,green,21);
          }
        }
      }else if(kind==="nav"&&(!systems||(model.airliner&&!combined))){
        for(const n of [55,112,170,224])arc(240,H*.82,n,"#435e74",3.14,6.28);
        text("MAP",46,27,aqua);text("230 MAG",240,27,green,21);text("10 NM",426,27);
        ctx.beginPath();ctx.strokeStyle=pink;ctx.lineWidth=4;
        ctx.moveTo(240,H*.82);ctx.lineTo(240,H*.595);ctx.lineTo(321,H*.40);ctx.lineTo(277,48);ctx.stroke();
        for(const [x,y,s] of [[240,H*.595,"RW23"],[321,H*.40,"DEMO"]]){
          arc(x,y,7,white);text(s,x+45,y+5);
        }
        fill(white,223,H*.81,34,4);fill(white,238,H*.76,4,H*.11);
        text("FPL",48,H-13,green);text("GS  0",420,H-13);
        if(combined && model.light && H<260){
          fill("#091b2a",0,H-42,W,42);
          text(model.engine+"   PWR "+throttle+"%    FLP "+flap+"%",240,H-14,green,20);
        }else if(combined && model.light){
          const n=model.engines;
          fill("#0c2034",0,45,113,H-51);
          text(model.engine || "PWR",55,62,aqua,14);
          text("PWR",55,H-47,aqua,15);
          for(let i=0;i<n;i++){
            const y=85+i*43;
            text((n>1 ? (i+1)+"  ":"")+throttle+"%",55,y,green,17);
            fill("#37566a",9,y+6,93,4);fill(green,9,y+6,.93*throttle,4);
          }
          text("FLP "+flap+"%",55,H-19,green,16);
        }else if(combined){
          fill("#0c2034",0,50,119,H-88);
          text("PWR",59,79,aqua,19);
          for(let i=0;i<model.engines;i++){
            const y=114+i*57;
            text((i+1)+"  "+throttle+"%",60,y,green,19);
            fill("#37566a",11,y+10,96,5);fill(green,11,y+10,.96*throttle,5);
          }
          text("FLP "+flap+"%",58,H-55,green,18);
        }
      }else if(kind==="eng"||kind==="nav"){
        text(systems?"FLIGHT CONTROLS":"ENGINE   /   DEMO",240,29,aqua,22);
        if(model.light)text(model.engine,240,Math.max(48,H*.16),aqua,16);
        if(!systems){
          // Reserve all four gauge envelopes inside the 480-pixel display.
          const step=model.engines>3?115:152;
          const size=Math.min(1,step/128,H/279);
          for(let i=0;i<model.engines;i++){
            const x=240+(i-(model.engines-1)*.5)*step,y=H*.435;
            arc(x,y,56*size,white,2.4,6.82);arc(x,y,50*size,green,2.4,2.4+throttle*.044,9*size);
            text(throttle+"%",x,y+9*size,green,25*size);text("ENG "+(i+1),x,y+43*size,white,16*size);
          }
        }else{
          text("AIL "+roll+"%    ELEV "+pitch+"%",240,H*.265);fill(white,98,H*.368,284,2);fill(green,235+roll*1.38,H*.335,10,H*.072);
          text(model.gear===false?"FIXED GEAR":gear<.01?"GEAR   DN   DN   DN":gear>.99?"GEAR   UP":"GEAR   TRANSIT",240,H*.565,green,21);
        }
        text("FLAP   "+flap+"%",130,H*.78,green,21);text(model.light||!showSpoilers?"PWR   "+throttle+"%":"SPLR   "+spoiler+"%",353,H*.78,green,21);
        fill("#385668",37,H*.85,402,6);fill(aqua,37,H*.85,flap*4.02,6);
      }else {
        text(kind==="keys"?"CDU":"HOME",240,45,aqua,35);
        const rows=kind==="keys"?6:4,cols=kind==="keys"?4:2;
        for(let j=0;j<rows;j++)for(let i=0;i<cols;i++){
          const w=444/cols,h=(H-87)/rows;
          fill("#163652",19+w*i,65+h*j,w-7,h-7);
          text(kind==="keys"?String.fromCharCode(65+j*4+i):["FPL","MAP","COM","NAV","SYS","PERF","MFD","PFD"][j*2+i],
               17+w*(i+.5),70+h*(j+.5),green,27);
        }
      }
    }
    map.needsUpdate=true;
  }
  return {plane,update};
}

// Simple apron in front of the open windscreen, independent of the outer
// camera and the real-time departure simulation.
function executiveApron(scene){
  scene.background=new THREE.Color(0x89c8ed);
  scene.fog=new THREE.Fog(0xcfe0e7,28,232);
  const block=new THREE.BoxGeometry();
  const colors=new Map();
  function box(x,y,z,w,h,d,color){
    if(!colors.has(color))colors.set(color,new THREE.MeshLambertMaterial({color}));
    const mesh=new THREE.Mesh(block,colors.get(color));
    mesh.position.set(x,y,z);mesh.scale.set(w,h,d);scene.add(mesh);
  }
  box(0,-1.82,-55,460,.06,310,0x59785f);
  box(0,-1.72,-4,180,.06,135,0x909ba1);
  box(0,-1.65,-94,36,.07,180,0x535e65);
  for(let j=0;j<13;j++){
    box(0,-1.604,-14-j*13,.32,.013,6,0xfaf7df);
    if(j<7)for(const side of [-1,1])box(side*(4+j*1.6),-1.605,-19,1,.014,12,0xffffff);
  }
  for(const side of [-1,1]){
    box(17.65*side,-1.58,-94,.22,.02,179,0xfefefd);
    for(let n=0;n<11;n++)box(18.1*side,-1.47,-11-11*n,.25,.17,.24,0xffda83);
    for(let j=0;j<5;j++){
      const x=side*(45+j*23);
      box(x,2,-53,22,7.9,14,0xcececa);
      box(x,2.62,-45.9,20,2.71,.32,0x567287);
      box(x,6,-53,23,.36,15,0x788590);
    }
  }
  // Both banks of actual window apertures look out onto the same apron.
  for(const side of [-1,1]){
    box(side*53,2,3,11,7.5,93,0xbfcbd3);
    box(side*53,6,3,12,.41,93,0xf5f4ec);
    box(side*47,4,3,.61,1.74,92,0x638190);
    box(side*47,2.8,3,.76,.15,92,0xe7e9e7);
    for(let j=-6;j<=6;j++){
      box(side*46.65,2,3+7*j,.5,7.3,.43,0xced3d7);
      box(side*14,-1.661,3+j*4,2,.022,.14,0xffdd84);
    }
    for(let j=-2;j<=2;j++){
      box(side*31,4,j*17,.12,11,.12,0x89949b);
      box(side*31,9.55,j*17,.6,.4,2.7,0xece5cf);
    }
  }
  box(-26,6,-71,3,16,3,0xe1d6bb);
  box(-26,14,-71,7,1,6,0xd4dbe2);box(-26,16,-71,6.4,3,5.5,0x243b49);
  box(-26,17.7,-71,7.6,.46,6.3,0x697783);box(-26,20,-71,.14,5,.14,0xe5eef6);
}
