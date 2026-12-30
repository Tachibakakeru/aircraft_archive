// Sectional cabin inspection. Keep the eye inside the cabin when looking around.
// Camera targets and the reading lamp use the same units as the airframe.
function createCabinInspection(model, body, articulation, setChannel, labels, translate, pivots, name) {
  const config = model.meta.cabinSection;
  const trayPivot = pivots.lift_tray;
  const views = model.meta.equipmentViews.filter(v=>!v.control);
  const bar = document.createElement("div");
  bar.className = "cabin-inspection";
  bar.hidden = true;
  const layout = document.createElement("span");
  layout.textContent = [...config.layout].join("–");
  bar.append(layout);
  function button(label, handler){
    const el = document.createElement("button");
    el.type = "button";
    el.addEventListener("click",handler);
    labels.push([el,label]);
    bar.append(el);
    return el;
  }
  const buttons = [];
  for (const view of views) {
    buttons.push(button(view.label, () => {
      const entry = document.querySelector('[data-equipment-view="'+view.label.en+'"]');
      entry.click();
    }));
  }
  const lamp = new THREE.PointLight(0xffd191,0,.32);
  lamp.position.fromArray(config.lamps);
  // Restrict the pool of light to this seat, independent of airframe size.
  const eyeDistance = views[3].camera[2];
  lamp.distance = eyeDistance * 2.4;
  body.add(lamp);
  const display=config.video && createSeatDisplay(body,trayPivot,config,translate,name);
  let powered=true;
  function toggleDisplay(){
    powered=!powered;
    videoButton.setAttribute("aria-pressed",String(powered));
  }
  const videoButton=display && button({zh:"螢幕",en:"Screen",ja:"画面"},toggleDisplay);
  const lighting = button({zh:"閱讀燈",en:"Reading light",ja:"読書灯"},() => {
    lamp.intensity = lamp.intensity ? 0 : 1.75;
    lighting.setAttribute("aria-pressed", String(!!lamp.intensity));
  });
  function toggle(){
    setChannel("tray",articulation.tray.target >= .5 ? 0 : 1);
  }
  const tray = button({zh:"收放餐桌",en:"Toggle tray",ja:"テーブル開閉"},toggle);
  function toggleBin(){
    setChannel("overhead_bin",articulation.overhead_bin.target >= .5 ? 0 : 1);
  }
  const bin = config.bin && button({zh:"開關櫃門",en:"Toggle bin",ja:"棚の開閉"},toggleBin);
  const readout = document.createElement("output");
  readout.setAttribute("aria-live","off");
  bar.append(readout);
  document.body.append(bar);
  let last = null;
  let tick = 0;
  function update(){
    if (bar.hidden) return;
    const shelf = bin && !bin.hidden;
    const active = shelf ? bin : tray;
    const {target,now} = shelf ? articulation.overhead_bin : articulation.tray;
    const value = Math.round(now*100);
    if (display && display.screen.visible && (value!==last || ++tick%15===0)){
      display.draw(Math.round(articulation.tray.now*100),!!lamp.intensity,powered);
    }
    if (last===value && active.getAttribute("aria-pressed")===String(target>=.5)) return;
    last=value;
    active.setAttribute("aria-pressed",String(target>=.5));
    readout.textContent=value+"%";
  }
  function reset(){
    lamp.intensity=0;
    powered=true;
    if (videoButton) videoButton.setAttribute("aria-pressed","true");
    lighting.setAttribute("aria-pressed","false");
    last=null;
  }
  reset();
  return {
    toggle, reset, update,
    hit(raycaster){
      if (!bar.hidden && bin && !bin.hidden) {
        return raycaster.intersectObject(pivots.lift_bin,true).length ? toggleBin : null;
      }
      if(tray.hidden || bar.hidden) return null;
      if (display && raycaster.intersectObject(display.screen).length) return toggleDisplay;
      return raycaster.intersectObject(trayPivot,true).length ? toggle : null;
    },
    show(view){
      bar.hidden=!view;
      document.body.classList.toggle("cabin-active",!!view);
      if(display) display.screen.visible=!!view;
      if (!view) { reset();return; }
      const i=views.indexOf(view);
      const deck=config.upper && view.label.en.startsWith("Upper ") ? config.upper : config;
      layout.textContent=[...deck.layout].join("–");
      for (const [j,b] of buttons.entries()) b.setAttribute("aria-pressed",String(j===i));
      lighting.hidden = tray.hidden = i!==3;
      if (bin) bin.hidden=view.label.en!=="Overhead bin";
      readout.hidden=tray.hidden && (!bin || bin.hidden);
      if (videoButton) videoButton.hidden=i!==3;
      if (i!==3) reset();
      update();
    }
  };
}
// A local seat information page on the display of the demonstration seat.
// Only the powered screen is composited. All housings travel with the GLB.
function createSeatDisplay(body, tray, config, translate, name) {
  const canvas=document.createElement("canvas");
  canvas.width=512; canvas.height=284;
  const ctx=canvas.getContext("2d");
  const map=new THREE.CanvasTexture(canvas);
  // The fitted lamp sits 851 mm above the tray pivot.
  const scale=(config.lamps[1]-tray.userData.base.y)/.851;
  const screen=new THREE.Mesh(new THREE.PlaneGeometry(.269*scale,.153*scale),
    new THREE.MeshBasicMaterial({map}));
  screen.rotation.y=-Math.PI/2;
  screen.position.copy(tray.userData.base);
  screen.position.x-=.002*scale;
  screen.position.y+=.381*scale;
  screen.visible=false;
  body.add(screen);
  let last="";
  return {
    screen,
    draw(value, light, powered){
      const time=new Date().toISOString().slice(11,16);
      const lang=I18N.get();
      const state=[time,lang,value,light,powered].join("|");
      if (state===last) return;
      last=state;
      ctx.fillStyle="#071323";
      ctx.fillRect(0,0,512,284);
      if (powered){
        ctx.fillStyle="#9ac8ee";ctx.font="bold 20px monospace";
        ctx.fillText("SKY ARCHIVE",23,34);
        ctx.fillText(time+" UTC",373,34);
        ctx.fillStyle="#eff8ff";ctx.font="bold 35px sans-serif";
        ctx.fillText(translate(name),22,90,470);
        ctx.font="bold 24px sans-serif";ctx.fillStyle="#a8ccde";
        ctx.fillText([...config.layout].join(" – ")+"     /     "+config.pitch+"”  "+translate({zh:"示意座距",en:"Sample pitch",ja:"座席間隔の例"}),23,130);
        ctx.fillStyle="#13334e";ctx.fillRect(0,152,512,132);
        ctx.fillStyle=light?"#ffce77":"#a5bed2";
        ctx.fillText(translate({zh:"閱讀燈",en:"Light",ja:"読書灯"})+(light?"  ON":"  OFF"),24,204);
        ctx.fillStyle="#c9e9ff";
        ctx.fillText(translate({zh:"餐桌",en:"Tray",ja:"テーブル"})+"   "+value+"%",288,204);
        ctx.fillStyle="#285371";ctx.fillRect(24,232,464,9);
        ctx.fillStyle="#64e1c6";ctx.fillRect(24,232,4.64*value,9);
      }
      map.needsUpdate=true;
    }
  };
}
