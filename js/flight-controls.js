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
      if(slot.firstChild)choices[index].after(rows[index]);
      rail.hidden=true;
      picker.hidden=false;
    }
    function select(i){
      restore();
      index=(i+rows.length)%rows.length;
      choices[index].parentNode.open=true;
      picker.hidden=true;
      slot.append(rows[index]);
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
        const equipment=/tiller|steering|thrust|quadrant|throttle|go.around|pedals?|stick|yoke|reverse|反推|推力|側桿|手輪|腳蹬|操縱桿|駕駛盤/i.test(labels[j].join(" "));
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
  return {parts,views,rightSign,taxiView,axleTravel};
})();
