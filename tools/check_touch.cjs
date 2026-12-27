// Exercise production listeners with synthetic contacts, without a desktop browser.
const fs = require("node:fs"), assert = require("node:assert/strict");
const get = file => fs.readFileSync(__dirname+"/../js/"+file+".js","utf8");
class Target extends EventTarget {
  constructor(){super();this.style={};this.classList={toggle(){},add(){},remove(){}};this.clientHeight=400;this.children=[];}
  appendChild(el){this.children.push(el);}
  setAttribute(k,v){this[k]=v;}
  querySelector(){return this;}
  setPointerCapture(){}
  getBoundingClientRect(){return {left:0,top:0,width:400,height:400};}
}
const canvas=new Target(), wrap=canvas.parentElement=new Target();
const globe=get("globe");
const state=new Function("canvas","document","window","I18N",`
  let radius=3, theta=0, phi=0, flying=null, picks=0;
  const RAD_MIN=1.15, RAD_MAX=6, pauseAutoRotate=()=>{},pick=()=>picks++;
  ${globe.slice(globe.indexOf('function wireControls'),globe.indexOf('function projectMarker'))}
  wireControls(); return ()=>({radius,theta,phi,picks});
`)(canvas,Object.assign(new Target(),{createElement:()=>new Target()}),new Target(),{field:x=>x.zh});
function touch(type,...xy){
  const e=new Event("touch"+type,{cancelable:true});
  e.targetTouches=xy.map(([clientX,clientY])=>({clientX,clientY}));
  canvas.dispatchEvent(e);
  return e.defaultPrevented;
}
assert(!touch("start",[40,60]));
assert(!touch("move",[40,130]));
touch("end");
assert.deepEqual(state(),{radius:3,theta:0,phi:0,picks:0});
touch("start",[100,70]);touch("end");assert.equal(state().picks,1);
touch("start",[40,60]);assert(touch("start",[40,60],[140,60]));
assert(touch("move",[40,100],[240,100]));
assert.equal(state().radius,2);assert(state().phi<0);
touch("end",[40,100]);const after=state();
touch("move",[50,130]);touch("end");assert.deepEqual(state(),after);
wrap.children[1].dispatchEvent(new Event("click"));
assert(touch("start",[70,30]));touch("move",[180,30]);touch("cancel");touch("end");
assert(state().theta>after.theta && state().picks===1);
for(const [button,limit] of [[0,1.15],[1,6]]){
  for(let i=0;i<18;i++)wrap.children[0].children[button].dispatchEvent(new Event("click"));
  assert.equal(state().radius,limit);
}
const sat=get("airports"),box=new Target();box.clientWidth=400;
const read=new Function("$",`
  class ResizeObserver{observe(){}}
  const SAT_VIEW=5,SAT_RENDER=7,SAT_TILE=256,SAT_ZMAX=19,SAT_ZMIN=2;
  const satState={gx:1000,gy:1000,z:12,scale:1,anim:false};
  function satRender(){} function satPreview(){}
  ${sat.slice(sat.indexOf('function satGeom'),sat.indexOf('function satRender'))}
  ${sat.slice(sat.indexOf('function satCommit'),sat.indexOf('function satRecenter'))}
  wireSatGestures();return ()=>satState;
`)(()=>box);
const pointer=(type,pointerId,clientX,clientY=200)=>box.dispatchEvent(Object.assign(new Event("pointer"+type),{pointerId,clientX,clientY,pointerType:"touch"}));
pointer("down",1,150); pointer("down",2,250);
pointer("move",2,270); pointer("up",2,270);
assert(Math.abs(read().scale-1.2)<1e-8);
pointer("move",1,165);pointer("up",1,165);
assert(Math.abs(read().gx-1000+25/(1.2*400/1280))<1e-6);
pointer("down",1,180);pointer("cancel",1,180);pointer("down",1,180);pointer("up",1,180);
assert(!read().anim);console.log("OK scroll, map gestures, zoom limits, pick, cancel, satellite anchor, handoff");
