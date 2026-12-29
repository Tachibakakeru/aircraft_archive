// Test the actual viewer's texture updates without a WebGL context.
const fs = require("node:fs"), assert = require("node:assert/strict");
const THREE = require(process.argv[2]);
const read = p => fs.readFileSync(p,"utf8");
const executive = read("js/executive.js");
const screen = Function("THREE","document",read("js/ga-instruments.js")+"\n"+
  executive.slice(executive.indexOf("function executiveScreen("),executive.indexOf("function executiveApron("))+
  "\nreturn executiveScreen;")(THREE,{createElement:canvas});
function canvas(){
  const surface={fills:[],text:[],getContext:()=>ctx};
  const ctx=new Proxy({canvas:surface,fillRect(){surface.fills.push(this.fillStyle)},
    fillText(t){assert.ok(t!=null);surface.text.push(t)}},
    {get:(o,k)=>k in o?o[k]:()=>{}});
  return surface;
}
for (const k of ["warrior2","dakota","arrow3"]){
  const model=JSON.parse(read("models/interiors/"+k+".json"));
  const panels=model.displays.filter(p=>p.kind.startsWith("pa"));
  assert.equal(panels.filter(p=>p.kind==="paGear").length,k==="arrow3"?3:0);
  assert.equal(panels.filter(p=>p.kind==="paUnsafe").length,k==="arrow3"?1:0);
  for(const panel of panels){
    const {plane,update}=screen(panel,model);
    const map=plane.material.map,face=map.image;
    let prev="";
    for(const gear of [0,.01,.49,.99,1,.71,0])for(const on of [true,false]){
      const phase=gear===0?"down":gear===1?"up":"transit";
      const key=panel.kind==="paRadio"?String(on):["paGear","paUnsafe"].includes(panel.kind)?phase:"printed";
      const version=map.version;
      if(key!==prev){face.fills.length=face.text.length=0}
      update({},false,on,gear);
      assert.equal(map.version-version,Number(key!==prev),panel.kind);
      assert.ok(face.fills.length);
      if(panel.kind==="paGear")assert.equal(face.fills.at(-1),gear===0?"#28ec81":"#143829");
      if(panel.kind==="paUnsafe")assert.equal(face.fills.at(-1),phase==="transit"?"#cc2023":"#39191c");
      if(panel.kind==="paRadio")assert.equal(face.text.length,Number(on));
      prev=key;
    }
    plane.geometry.dispose();plane.material.dispose();map.dispose();
  }
  console.log(k,panels.length,"instrument textures, 7 gear positions x 2 avionics states OK");
}
