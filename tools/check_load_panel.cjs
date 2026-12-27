// Run by check_takeoff.cjs with the same Three.js nodes used by the viewer.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const panelCode = fs.readFileSync("js/load-panel.js","utf8");
const create = new Function("THREE","document","innerWidth","innerHeight",panelCode+"\nreturn createLoadPanel;");
module.exports = (three,model,pivots,states,drive,frame)=>{
  const element = () => ({
    dataset:{}, children:[], append(...items){this.children.push(...items);},
    replaceChildren(...items){this.children=items;},
    getAttribute(n){return this[n];}, setAttribute(n,v){this[n]=v;}
  });
  const doc={createElement:element,body:element(),addEventListener(){}};
  const inputs=new Map(Object.keys(states).map(id=>[id,{slider:{dispatchEvent(){drive(id,+this.value);}}}]));
  const travel=({motion},q)=>{
    const i=motion.findIndex(([a])=>a>=q);
    if(i<=0)return (i===0 ? motion[0]:motion.at(-1))[1];
    const [t,a]=motion[i-1],[u,b]=motion[i];
    return a+(b-a)*(q-t)/(u-t);
  };
  const panel=create(three,doc,800,600)(model,pivots,states,inputs,travel,f=>f.en);
  const bar=doc.body.children[0];
  const press=id=>bar.children.find(b=>b.dataset.station===id).onclick();
  const run=n=>{ for(let j=0;j<n;j++) {frame();panel.update(performance.now(),1/60);} };
  panel.show({panel:"main"});
  const [first,second]=model.meta.loadPanel;
  const lens=model.surfaces.find(s=>s.panel?.led==="busy");
  const lamp=pivots[lens.id].children[0].material;
  const key=model.surfaces.find(s=>s.panel?.button==="go");
  const cap=pivots[key.id];
  // Aim at the cap in its actual transformed position, including kneeling rigs.
  const cam=new three.PerspectiveCamera(55,4/3,.001,12);
  cap.updateWorldMatrix(true,true);
  const pos=cap.getWorldPosition(new three.Vector3());
  cam.position.copy(pos).add(new three.Vector3(...key.travel).normalize().multiplyScalar(-.09));
  cam.lookAt(pos);cam.updateMatrixWorld();
  assert.equal(panel.hit(400,300,cam)?.action,"go",model.meta.model);
  panel.pick(400,300,cam);
  assert.equal(states[first].target,1);
  run(20);
  assert(lamp.emissiveIntensity>0 && states[first].now>0 && states[first].now<1);
  press("stop");
  const stop=states[first].now;
  run(15);
  assert(Math.abs(states[first].now-stop)<=.0051);
  assert.equal(lamp.emissiveIntensity,0);
  press("back");run(260);
  assert.equal(states[first].now,0);
  press("select");run(32);press("go");
  assert.equal(states[second].target,1);
  press("back");press("select");run(260);
  if (model.meta.equipmentViews.some(v=>v.panel==="remote")) {
    panel.show({panel:"remote"});
    for (const b of bar.children.filter(b=>b.dataset.station?.startsWith("mode/"))){
      b.onclick();
      const id=b.dataset.station.split("/")[1];
      press("go");run(8);
      if(id!=="lights") assert.equal(states[id].target,1);
      press("back");run(12);
    }
  }
  const needles=model.surfaces.filter(s=>s.gauge);
  if (needles.length) {
    assert.equal(needles.length,8);
    panel.show({panel:"gauges"});press("go");
    for(let i=0;i<260;i++){
      run(1);
      for(const s of needles) {
        const source=model.surfaces.find(v=>v.id===s.gauge);
        const q=travel(source,states.loading.now);
        const expected=new three.Quaternion().setFromAxisAngle(pivots[s.id].userData.axis,s.angle*q);
        assert(expected.angleTo(pivots[s.id].quaternion)<.0001,s.id);
      }
    }
    press("back");run(260);
    panel.show({panel:"zones"});
    for(let i=0;i<14;i++){
      press("zone/"+i);run(7);
      const toggles=model.surfaces.filter(s=>s.panel?.zone===i);
      assert.equal(toggles.length,2);
      for(const s of toggles)assert(Math.abs(pivots[s.id].quaternion.angleTo(new three.Quaternion())-1.18)<.0001);
      const lamps=model.surfaces.filter(s=>s.panel?.led===i);
      assert.equal(lamps.length,3);
      for (const s of lamps)assert(pivots[s.id].children[0].material.emissiveIntensity>0);
    }
    panel.reset();run(10);
    assert(bar.children[0].textContent.includes("0/14"));
  }
  panel.show(null);
  assert(bar.hidden);
  console.log(model.meta.model,"load panel passed");
};
