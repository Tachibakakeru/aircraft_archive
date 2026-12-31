"use strict";
// Compact controls use the same range nodes as the full panel. A drag must
// never change its own hit box, even when a finger passes over the dock.
const FlightControls=(()=>{
  const small=matchMedia("(max-width:760px), (max-height:540px)");
  const lang=(zh,en,ja)=>I18N.field({zh,en,ja});
  function make(parent,tag,cls){
    const el=document.createElement(tag);
    el.className=cls;
    parent.append(el);
    return el;
  }
  function btn(parent,cls,caption,fn){
    const b=make(parent,"button",cls);
    b.type="button";
    b.textContent=caption;
    b.onclick=fn;
    return b;
  }
  function arrows(a,b){
    a.setAttribute("aria-label",lang("上一項","Previous","前へ"));
    b.setAttribute("aria-label",lang("下一項","Next","次へ"));
  }
  // External pivots use model coordinates (+X nose, +Y up). Some source
  // aircraft define the opposite sign. Cockpit travel is always right-positive.
  function rightSign(model){
    const s=model.surfaces?.find(s=>s.channel==="steer" && !/body|rear/i.test(s.id));
    return s && s.ax[1]*s.angle>0?-1:1;
  }
  // Input and output use the external pivot's sign. Only aircraft with
  // documented independent pedal authority add it to the tiller input.
  function axleTravel(limits, steer, pedal, gear){
    if(limits){
      const degrees=steer*limits.tiller-pedal*limits.pedals;
      steer=Math.max(-limits.limit,Math.min(limits.limit,degrees))/limits.tiller;
    }
    return steer*Math.max(0,1-gear/.15);
  }
  // Low-speed demonstrator only. Source and variant limits are recorded
  // in models/blender/steering-{48,17,11,8,7}.md. Never infer an input
  // from a steerable wheel or from a neighbouring aircraft in the family.
  const pedalTypes=new Set([
    "cj1","cj2","cj3","cj4","citation","phenom100ex","phenom300ev","c408","an14",
    "c182","c206","c208","bonanza","baron","kingair260",
    "pa28","warrior2","dakota","arrow3","pilot100i","seminole","m350","m500","da42","da62","tbm910","tbm960",
    "kodiak100","kodiak900","p2012","velise","explorer","sling2","slingtsi",
    "archerlx","archerdx","m700","c182t","kingair360","kingair360er",
    "praetor500e","praetor600e","citationxls","p2012stol"
  ]);
  const casterTypes=new Set(["da50","sr20","sr22","sr22t"]);
  const separateTypes=new Set([
    "citationm2","citationcj3","citationcj4",
    "f6x","f10x","denali","pc12pro"
  ]);
  // [pedal authority, total range] in degrees. No tow limits. Some POHs
  // give only a combined range. In those cases travel is illustrative.
  const authority={
    cj1:[20,20],cj2:[20,20],cj3:[20,20],cj4:[20,20],citation:[20,20],an14:[10,10],c182:[11,29],c206:[15,35],
    c208:[15,56],pa28:[20,20],arrow3:[30,30],pilot100i:[20,20],kodiak100:[17.5,55],
    tbm910:[20,28],tbm960:[20,28],
    p2012:[30,30],
    // FAA TC00062IB note on the E interiors. Low-speed range only.
    praetor500e:[62,62],praetor600e:[62,62]
  };
  // Mechanism confirmed, but no variant-specific pedal-only angle. Keep
  // these normalized animations distinct from calibrated pedal authority.
  const pedalDemo={
    warrior2:{arc:20},dakota:{arc:30},
    archerlx:{arc:20},archerdx:{arc:20}, // PA-28-181 combined arc including brakes
    citationxls:{arc:20}, // 560XL training chapters 27/32. FSB groups Gen2 with XLS+.
    // P2012 AMM 32-20-00. The 30° brochure arc includes brake assist.
    p2012stol:{arc:30,combined:true},
    m700:{}, // 32-50-00: pushrods, bellcrank and bungee
    c182t:{ratio:15/35}, // preserve the original rig's shorter pedal stroke as an illustration
    kingair360:{},kingair360er:{} // B300 rig excludes additional brake-assisted caster
  };
  function pedalSetup(id,model){
    const control=model.controls?.find(c=>c.id==="steer");
    if(!control)return null;
    if(casterTypes.has(id)){
      control.label={zh:"前輪自由偏轉 · 差動煞車示意",en:"Free caster · differential braking",ja:"前輪自由偏向・左右ブレーキ差の例"};
      return {mode:"caster"};
    }
    if(separateTypes.has(id)){
      // Dassault confirms digital control, but not which pilot input
      // commands the steering angle. Keep both controls independent.
      const dfcs=id==="f6x"||id==="f10x";
      control.label=dfcs
        ?{zh:"數位前輪轉向 · 獨立示意",en:"Digital steering · separate demo",ja:"デジタル前輪操向・単独表示"}
        :{zh:"前輪轉向 · 獨立示意",en:"Nose gear · separate demo",ja:"前輪操向・単独表示"};
      if(id==="pc12pro"){
        // Pilatus, Technical Data p. 38: a 5.03 m OUTSIDE main-wheel
        // turning radius with brakes. This is a rolling-path illustration,
        // not pedal travel or a measured steering stop. Project the
        // inclined kingpin onto the horizontal plane (see steering-8.md).
        const fork=model.surfaces.find(s=>s.channel==="steer");
        const nose=model.surfaces.find(s=>s.id==="wheel_N");
        const main=model.surfaces.find(s=>s.id==="wheel_R");
        if(fork&&nose&&main){
          const scale=model.meta.overall/12;
          const wheelbase=Math.abs(nose.pv[0]-main.pv[0])*scale;
          const radius=5.03-Math.abs(main.pv[2])*scale;
          if(wheelbase>0&&radius>0&&Math.abs(fork.ax[1])>0){
            fork.angle=Math.sign(fork.angle)*Math.atan2(wheelbase,radius*Math.abs(fork.ax[1]));
            control.label={zh:"前輪迴轉 · 含煞車示意",en:"Turning path · brake assist",ja:"前輪旋回・制動併用例"};
            return {mode:"separate",caption:{zh:"腳蹬帶動駕駛盤 · 前輪獨立",en:"Pedals move yoke · steering separate",ja:"ペダルと操縦輪が連動・前輪は独立"}};
          }
        }
      }
      return {mode:"separate",caption:dfcs?control.label:null};
    }
    if(!pedalTypes.has(id))return model.meta?.pedalSteering?{mode:"pedals",ratio:1}:null;
    const pivot=model.surfaces.find(s=>s.channel==="steer");
    if(!pivot||!model.controls.some(c=>c.id==="rudder"))return null;
    if(id==="an14"){
      // The original twin fin normals turn the trailing edges to port for
      // positive rudder. The interior's right pedal already moves forward.
      for(const s of model.surfaces)if(s.channel==="rudder")s.angle=Math.abs(s.angle);
    }
    const demo=pedalDemo[id];
    if(demo){
      if(demo.arc)pivot.angle=Math.sign(pivot.angle)*demo.arc*Math.PI/180;
      if(demo.combined){
        control.label={zh:"腳蹬轉向 · 含煞車示意",en:"Pedal steering · brake assist demo",ja:"ペダル操向・制動併用例"};
        return {mode:"pedals",ratio:1,illustrative:true,caption:control.label};
      }
      control.label={zh:"腳蹬轉向 · 行程示意",en:"Pedal steering · illustrative travel",ja:"ペダル操向・動作例"};
      return {mode:"pedals",ratio:demo.ratio??1,illustrative:true};
    }
    const [pedal,total]=authority[id]||[];
    const max=Math.abs(pivot.angle)*180/Math.PI;
    // TBM and Kodiak extended arcs have separate mesh clearance checks.
    const arc=total||max;
    if(total)pivot.angle=Math.sign(pivot.angle)*arc*Math.PI/180;
    const lowSpeed=id==="praetor500e"||id==="praetor600e";
    if(pedal){
      const degrees=" ±"+pedal+"°";
      const combined=degrees+" / ±"+total+"°";
      control.label=lowSpeed
        ?{zh:"低速腳蹬轉向"+degrees,en:"Low-speed pedal steering"+degrees,ja:"低速ペダル操向"+degrees}
        :total>pedal
        ?{zh:"腳蹬／含煞車"+combined,en:"Pedals / with brakes"+combined,ja:"ペダル／制動併用"+combined}
        :{zh:"腳蹬轉向"+degrees,en:"Pedal steering"+degrees,ja:"ペダル操向"+degrees};
    }
    return {mode:"pedals",caption:lowSpeed?control.label:null,ratio:pedal?Math.min(1,pedal/arc):1};
  }
  // Pilot commands are right roll, pitch up and right yaw. An exported
  // hinge can point either way. Read one primary surface for each axis
  // ONCE and reverse input before interpolation, preserving asymmetric
  // limits, secondary links, servo tabs and the original neutral position.
  function surfaceSigns(model){
    const signs=Object.create(null);
    if(model.meta?.rotorcraft)return signs;
    const parts=model.surfaces||[];
    const parents=new Map(parts.map(s=>[s.id,s]));
    for(const s of parts){
      const key=s.channel;
      if(!key || signs[key] || !s.angle)continue;
      const parent=parents.get(s.parent);
      const end=s.motion?s.motion[s.motion.length-1][1]:1;
      const up=-s.ax[2]*s.angle*end; // +X forward, +Y up, +Z starboard
      const right=s.ax[1]*s.angle*end;
      switch(key){
        case "ailerons":
          // Concorde's elevons already mix pitch and signed spanwise roll.
          if(model.meta?.elevonMix || s.pv[2]<=0 || parent?.channel===key ||
             /spoiler|interceptor/i.test(s.id))continue;
          signs[key]=Math.sign(up);
          break;
        case "elevators":
          // A positive aft command tilts the rotor mast aft (-X). The disc
          // does not act like the trailing edge of a horizontal stabilizer.
          if(parent?.channel!==key)signs[key]=Math.sign(model.meta?.gyroplane ? -up : up);
          break;
        case "rudder":
          if(parent?.channel!==key && !/fork|tiller/i.test(s.id))signs[key]=Math.sign(right);
          break;
        case "trim": case "pitchtrim":
          // Relative trim input deflects a tab opposite to the desired
          // elevator response. A variable-incidence tail moves directly.
          if(model.meta?.pitchTrim==="force")continue;
          signs[key]=Math.sign(up)*(parent?.channel==="elevators"?-1:1);
          break;
        case "yawtrim": case "yaw_trim": signs[key]=-Math.sign(right);break;
        case "rolltrim": case "roll_trim": case "ail_trim":
          signs[key]=-Math.sign(up*s.pv[2]);break;
        case "spoilers":
          // Signed single-wing interceptor. Symmetric speed brakes and
          // clamshells keep their own opening direction.
          if(model.controls?.some(c=>c.id===key && c.min<0) && s.pv[2] && end)
            signs[key]=Math.sign(s.pv[2]);
          break;
        case "wheels":
          // Rolling toward +X, the bottom of a tire moves aft relative
          // to the hub. This also applies to the takeoff demonstration.
          signs[key]=Math.sign(up);
          break;
      }
    }
    return signs;
  }
  function cockpitAxes(cabin){
    // The cockpit looks along -Z. Right stick travel and a clockwise
    // yoke turn are both negative rotations around the local +Z axis.
    for(const joint of cabin.rig){
      if(joint.channel==="ailerons" && joint.ax[2]*joint.angle>0)
        joint.angle=-joint.angle;
    }
  }
  // The PC-12 PRO flight report describes the yoke following a pedal
  // input at taxi. The spring response is illustrative. Do not feed it
  // back into the commanded slider, saved pose, or nosewheel.
  function rollTravel(id,roll,rudder){
    if(id!=="pc12pro")return roll;
    return roll+.16*rudder*(1-Math.abs(roll));
  }
  function pedalSides(cabin){
    // Flight decks face -Z. A foot on the right of each pair travels
    // forward for right rudder, regardless of overhead or floor pivots.
    // Pair tandem seats by depth first. Sorting only by width interleaves
    // the front and rear pedals in gliders and tandem trainers.
    const pedals=cabin.rig.filter(j=>(j.channel==="rudder"||j.channel==="yaw")&&!/needle|tape bugs/i.test(j.id))
      .sort((a,b)=>a.pv[2]-b.pv[2] || a.pv[0]-b.pv[0]);
    if(pedals.length===2||pedals.length===4)
      pedals.forEach((joint,i)=>{joint.foot=i%2?1:-1;});
  }
  function linkedInput(ratio,sign,key,value,gear,loading){
    if(!ratio)return;
    if(key==="steer")return ["rudder",Math.max(-1,Math.min(1,value*sign/ratio))];
    if(key==="rudder"&&!gear?.target&&!gear?.now&&!loading?.target&&!loading?.now)
      return ["steer",value*sign*ratio];
  }
  function parts(details){
    const rows=[...details.querySelectorAll(".model-controls-group label")];
    if(!rows.length)return;
    const picker=make(details,"div","axis-picker");
    for(const el of [...details.children])if(el!==picker&&el.tagName!=="SUMMARY")picker.append(el);
    const rail=make(details,"div","axis-rail");
    const prev=btn(rail,"axis-step","‹",()=>select(index-1));
    const slot=make(rail,"div","axis-slot");
    const next=btn(rail,"axis-step","›",()=>select(index+1));
    const menu=btn(rail,"axis-menu","",()=>{restore();choices[index].focus({preventScroll:true});});
    const choices=rows.map((row,i)=>{
      const b=btn(row.parentNode,"axis-choice","",()=>{
        select(i);
        rows[i].querySelector("input").focus({preventScroll:true});
      });
      row.before(b);
      return b;
    });
    let index=0;
    function translate(){
      choices.forEach((b,i)=>b.textContent=rows[i].querySelector(".model-speed-field > span").textContent);
      menu.textContent=lang("選單","List","一覧");
      arrows(prev,next);
    }
    function restore(){
      if(slot.firstChild){
        choices[index].after(rows[index]);
        const inspect=rail.querySelector("[data-inspect-control]");
        const deck=rail.querySelector("[data-trim-station]");
        if(deck)rows[index].after(deck);
        if(inspect)rows[index].after(inspect);
      }
      rail.hidden=true;
      picker.hidden=false;
    }
    function select(i){
      restore();
      index=(i+rows.length)%rows.length;
      choices[index].parentNode.open=true;
      picker.hidden=true;
      slot.append(rows[index]);
      const inspect=picker.querySelector('[data-inspect-control="'+rows[index].querySelector("input").dataset.control+'"]');
      if(inspect){
        const deck=picker.querySelector('[data-trim-station="'+inspect.dataset.inspectControl+'"]');
        rail.append(inspect);
        if(deck)rail.append(deck);
      }
      rail.hidden=false;
    }
    function layout(){
      restore();
      details.classList.toggle("axis-compact",small.matches);
    }
    details.addEventListener("toggle",()=>{if(!details.open)restore();});
    details.addEventListener("keydown",e=>{
      if(e.key==="Escape"&&!rail.hidden){e.preventDefault();e.stopImmediatePropagation();menu.click();}
    },true);
    document.addEventListener("langchange",translate);
    small.addEventListener("change",layout);
    translate();layout();
  }

  // A single row for previous / view index / next. Keep original view IDs
  // intact for saved links and station-specific equipment controls.
  function views(deck,nav,tabs,labels,open){
    const step=delta=>open((index+delta+count)%count);
    const prev=btn(nav,"view-arrow","‹",()=>step(-1));
    const toggle=btn(nav,"view-toggle","",()=>show(panel.hidden));
    const next=btn(nav,"view-arrow","›",()=>step(1));
    const panel=make(deck,"div","view-panel");
    panel.id="ex-views";
    toggle.setAttribute("aria-controls",panel.id);
    let index=0,count=0;
    const groups=[
      ["駕駛艙","Flight deck","操縦室"],["操控特寫","Controls","操縦装置"],["客艙與設備","Interior","機内設備"]
    ].map(words=>{
      const section=make(panel,"section","view-section");
      const heading=make(section,"h3","");
      return {section,heading,words};
    });
    function show(on){
      panel.hidden=!on;
      toggle.setAttribute("aria-expanded",String(on));
      deck.classList.toggle("view-selecting",on);
      if(on)tabs[index].focus();
      else if(panel.contains(document.activeElement))toggle.focus({preventScroll:true});
    }
    function refresh(at,length){
      index=at;count=length;
      show(false);
      arrows(prev,next);
      toggle.textContent=tabs[index].textContent+"  ·  "+(index+1)+"/"+count;
      toggle.setAttribute("aria-label",lang("切換視角","Select view","視点を選択")+" · "+toggle.textContent);
      for(const [j,tab] of tabs.entries()){
        if(j>=count){tab.hidden=true;continue;}
        tab.dataset.viewIndex=String(j);
        const equipment=/rudder trim|tiller|steering|thrust|quadrant|throttle|go.around|pedals?|stick|yoke|reverse|反推|推力|側桿|手輪|腳蹬|操縱桿|駕駛盤|起落架手柄|螺旋槳煞車|副翼配平|副翼與俯仰配平|槳距與動力桿|慢車解鎖|地面範圍解鎖/i.test(labels[j].join(" "));
        const cockpit=j<5||/pilot|officer|cockpit|engineer|instrument|overhead panel|窗側設備|儀表|頂板|駕駛/.test(labels[j].join(" "));
        const group=groups[equipment?1:cockpit?0:2];
        if(tab.parentNode!==group.section)group.section.append(tab);
      }
      for(const g of groups){
        g.section.hidden=!g.section.querySelector("button:not([hidden])");
        g.heading.textContent=lang(...g.words);
      }
    }
    deck.addEventListener("cancel",e=>{
      if(!panel.hidden){e.preventDefault();e.stopImmediatePropagation();show(false);}
    });
    deck.addEventListener("pointerdown",e=>{
      if(!panel.hidden&&!panel.contains(e.target)&&!nav.contains(e.target))show(false);
    },true);
    show(false);
    return refresh;
  }
  function taxiView(joint){
    const absolute=offset=>offset.map((v,i)=>joint.pv[i]+v);
    return {eye:absolute(joint.view.eye),target:absolute(joint.view.target),fov:joint.view.fov};
  }
  let active;
  function release(e){
    if(!active||e.pointerId!=null&&active.id!==e.pointerId)return;
    active.el.classList.remove("axis-live");
    document.body.classList.remove("axis-adjusting");
    active=null;
  }
  document.addEventListener("pointerdown",e=>{
    if(!small.matches||active||!e.target.matches('.ex-room input[type="range"],.model-controls input[type="range"]'))return;
    active={el:e.target.closest("label")||e.target,id:e.pointerId};
    active.el.classList.add("axis-live");
    document.body.classList.add("axis-adjusting");
  },true);
  for(const name of ["pointerup","pointercancel","blur"])window.addEventListener(name,release);
  // The overlay leaves the source geometry and historical export files intact.
  function installYaw(model,kit){
    if(!kit||model.meta.rudderStation)return;
    if(kit.replace){
      const [parent,index,name]=kit.replace;
      const r=model.surfaces.find(s=>s.id===parent);
      if(r?.e[index]?.name!==name||model.surfaces.some(s=>s.id===kit.tab.id))
        throw Error("Rudder blade no longer matches trim overlay");
      r.e.splice(index,1,...kit.fixed);
      model.surfaces.push(kit.tab);
    }
    const tab=kit.mode==="tab";
    if(!tab)model.meta.yawBias=kit.mode==="spring" ? .22 : .30;
    let control=model.controls.find(c=>c.id===kit.key);
    if(!control){
      const label=tab ? {zh:"方向舵配平片",en:"Rudder trim tab",ja:"方向舵トリムタブ"} :
        {zh:"方向舵配平",en:"Rudder trim",ja:"方向舵トリム"};
      if(kit.retrofit)Object.assign(label,{zh:"方向舵配平（加裝）",en:"Rudder trim (retrofit)",ja:"方向舵トリム（後付け）"});
        control={id:kit.key,label,min:-1,max:1,step:.01};
      model.controls.splice(model.controls.findIndex(c=>c.id==="rudder")+1,0,control);
    }
    const views=model.meta.equipmentViews??=[];
    if(!views.some(v=>v.control===kit.key)){
      views.push({...kit.view,control:kit.key,label:control.label});
    }
    model.meta.rudderStation=kit;
  }
  return {installYaw,parts,views,rightSign,surfaceSigns,cockpitAxes,rollTravel,taxiView,axleTravel,pedalSetup,pedalSides,linkedInput};
})();
