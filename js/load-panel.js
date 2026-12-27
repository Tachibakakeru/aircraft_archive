"use strict";
// The 3D switches and the keyboard/touch strip share the viewer's actuators.
// Only the display lights and short button strokes have their own state.
function createLoadPanel(model, pivots, states, inputs, travel, F) {
  const modes = model.meta.loadPanel;
  const tr = (zh,en,ja) => F({zh,en,ja});
  const keys = [], lamps = [];
  const targets = {main:[],remote:[],zones:[]};
  const zones = Array(14).fill(false);
  const gauges = new Map();
  const channels = new Set();
  const lights = {now:0, target:0};
  const held = new Set();
  const bar = document.createElement("section");
  bar.className = "loading-station";
  bar.hidden = true;
  document.body.append(bar);
  const status = document.createElement("output");
  const percent = n => Math.round(n*100)+"%";
  const selected = () => modes[Number(states.load_panel.target >= .5)];
  const caster = new THREE.Raycaster();
  let view, remote = "crane", light, lastText;
  const buttons = new Map();

  for (const s of model.surfaces) {
    if (s.gauge) gauges.set(s.gauge, s);
    if (!s.panel) continue;
    const pv = pivots[s.id];
    const {button,zone,led} = s.panel;
    if (led !== undefined) {
      for (const mesh of pv.children) {
        const mat = mesh.material = mesh.material.clone();
        mesh.userData.stationLamp = true;
        mat.emissive.copy(mat.color);
        lamps.push({led,mat,base:mat.color.clone()});
      }
      continue;
    }
    const action = button || "zone/"+zone;
    if (button?.includes("/")) channels.add(button.split("/")[0]);
    const key = {action, pv, zone, level:0, until:0};
    keys.push(key);
    for (const mesh of pv.children) {
      targets[zone!==undefined ? "zones" : action.includes("/") ? "remote" : "main"].push(mesh);
      mesh.userData.stationKey = key;
    }
  }
  if (channels.has("lights")) {
    // One local light stays with the Mriya's kneeling airframe.
    light = new THREE.PointLight(0xffedc9,0,5);
    const host = pivots["kneel-fuselage"];
    light.position.set(1.25,.938,0).sub(host.userData.base);
    host.add(light);
  }
  function command(id, value) {
    if (id === "lights") { lights.target = value; return; }
    const {slider} = inputs.get(id);
    slider.value = value;
    slider.dispatchEvent(new Event("input"));
  }
  function run(action) {
    if (action === "select") {
      command("load_panel", selected() === modes[0] ? 1 : 0);
      return;
    }
    const [group,op] = action.split("/");
    if (group === "zone") {
      zones[op] = !zones[op];
      return;
    }
    if (group === "mode") { remote = op; return; }
    const id = op ? group : view==="gauges" ? "loading" : selected();
    if (op) remote = id;
    const state = id === "lights" ? lights : states[id];
    const step = op || group;
    if (step === "stop") held.add(id);
    else held.delete(id);
    command(id, step === "stop" ? state.now : Number(step === "go"));
  }
  function press(action, physical) {
    if (!physical && view === "remote" && !action.includes("/")) action = remote+"/"+action;
    const key = physical || keys.find(k=>k.action === action);
    if (key) key.until = performance.now()+190;
    run(action);
  }
  function hit(x,y,camera) {
    caster.setFromCamera({x:x/innerWidth*2-1, y:1-y/innerHeight*2}, camera);
    const meshes = targets[view];
    if (!meshes) return null;
    // Ignore remote stations on the far side of the hold.
    caster.far = .63;
    return caster.intersectObjects(meshes,false)[0]?.object.userData.stationKey;
  }
  function pick(x,y,camera) {
    if (!view) return false;
    const key = hit(x,y,camera);
    if (key) press(key.action,key);
    return true; // Empty space between keys must not open the fuselage card.
  }
  function add(action,label) {
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = label;
    b.dataset.station = action;
    b.onclick = () => press(action);
    buttons.set(action,b);
    bar.append(b);
  }
  function title(id) {
    return {
        crane:tr("吊車","Trolley","走行"), hoist:tr("吊鉤","Hook","フック"),
        loading:tr("裝卸","Loading","荷役"), crew_door:tr("人員門","Crew door","乗員扉"),
        lights:tr("照明","Lights","照明")
    }[id];
  }
  function show(next) {
    view = next?.panel;
    bar.hidden = !view;
    if (!view) return;
    bar.dataset.view = view;
    delete bar.dataset.drive;
    lastText = "";
    buttons.clear();
    bar.replaceChildren(status);
    bar.setAttribute("aria-label",tr("裝載操作","Load controls","荷役操作"));
    if (view === "zones") {
      for (const i of [7,0]){
        for (let j=0;j<7;j++) add("zone/"+(i+j),(i?"R":"L")+(j+1));
      }
    } else {
      if (view === "main") add("select",tr("切換","Select","切替"));
      if (view === "remote") for (const id of channels) add("mode/"+id,title(id));
      add("back",tr("收回","Retract","戻す"));
      add("go",tr("展開","Extend","作動"));
      add("stop",tr("停止","Stop","停止"));
    }
  }
  function update(now,dt) {
    if (light) {
      const d=lights.target-lights.now;
      lights.now+=Math.sign(d)*Math.min(Math.abs(d),dt/1.4);
      light.intensity=lights.now*1.5;
    }
    const id = view==="remote" ? remote : view==="gauges" ? "loading" : selected();
    const state = id==="lights" ? lights : states[id];
    const moving = Math.abs(state.now-state.target) > .0001;
    if (moving && Math.abs(state.now-state.target)>.011) held.delete(id);
    const signal = moving ? "busy" : held.has(id) ? "held" : "ready";
    for (const {mat,base,led} of lamps) {
      const on = typeof led==="number" ? zones[led] : led===signal;
      if (mat.userData.on===on) continue;
      mat.userData.on=on;
      mat.color.copy(base).multiplyScalar(on ? 1 : .22);
      mat.emissiveIntensity=on ? 1.3 : 0;
    }
    for (const key of keys) {
      const {pv,zone} = key;
      const {travel,axis,angle} = pv.userData;
      if (!travel && zone===undefined) continue; // selector is a standard slider
      const demand = Number(zone===undefined ? now<key.until : zones[zone]);
      const d = demand-key.level;
      key.level+=Math.sign(d)*Math.min(Math.abs(d),dt*12);
      if (travel) pv.position.copy(travel.base).addScaledVector(travel.delta,key.level);
      else pv.quaternion.setFromAxisAngle(axis,angle*key.level);
    }
    if (!view) return;
    if (view!=="zones" && bar.dataset.drive!==id){
      const verbs = {
        hoist:[tr("升鉤","Raise","巻上"),tr("降鉤","Lower","巻下")],
        crane:[tr("返回","Return","戻す"),tr("走行","Travel","走行")],
        lights:[tr("關燈","Off","消灯"),tr("開燈","On","点灯")],
        loading:[tr("收回","Close","閉じる"),tr("展開","Open","開く")],
        crew_door:[tr("關門","Close","閉じる"),tr("開門","Open","開く")]
      };
      bar.dataset.drive=id;
      buttons.get("back").textContent=verbs[id][0];
      buttons.get("go").textContent=verbs[id][1];
    }
    let text = title(id)+"  "+percent(state.now);
    if (view==="zones") text = tr("燈區","Zones","照明区画")+"  "+zones.filter(Boolean).length+"/14";
    if (view==="gauges") {
      const labels = [tr("機鼻","Visor","機首"),tr("前坡道","Fwd ramp","前ランプ"),tr("尾門","Aft door","尾扉"),tr("後坡道","Aft ramp","後ランプ")];
      text = Array.from(gauges.values(), (s,i)=>labels[i]+" "+percent(travel(s,state.now))).join(" · ");
    }
    if (text!==lastText) { status.textContent = lastText = text; }
    if (bar.dataset.signal!==signal) bar.dataset.signal=signal;
    for (const [name,b] of buttons) {
      const [type,which] = name.split("/");
      if (which===undefined) continue;
      const value = String(type==="zone" ? zones[which] : remote===which);
      if (b.getAttribute("aria-pressed")!==value) b.setAttribute("aria-pressed",value);
    }
  }
  function reset() {
    held.clear();
    lights.target=0;
    zones.fill(false);
    remote="crane";
  }
  document.addEventListener("langchange",()=>{ if (view) show({panel:view}); });
  return {pick,hit,show,update,reset};
}
