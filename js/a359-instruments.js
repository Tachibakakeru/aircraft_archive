"use strict";

// A parked, running-engine demonstration. Stick travel commands the input
// symbols; it cannot change the attitude or airspeed of a stationary aircraft.
function createA359Instruments(deck, reading, phrase, pose) {
  const green = "#62f99c", white = "#dfedef", cyan = "#59e3ff", amber = "#ffc65c";
  const screens = {};
  const position = k => Math.max(0,Math.min(1,Number(pose.get(k)) || 0));
  const gear = position("gear");
  const config = "GEAR "+(gear<=0?"DOWN":gear>=1?"UP":"TRANSIT")+"   FLAP "+
      Math.round(position("flaps")*100)+"%   SLAT "+Math.round(position("slats")*100)+"%";
  for (const name of ["system","flight","flight_right"]) {
    const material = deck.model.getMaterialByName(name);
    if (!material) continue;
    const texture = deck.createCanvasTexture();
    const canvas = texture.source.element;
    canvas.width = 640;
    canvas.height = 400;
    const ctx = canvas.getContext("2d");
    // CanvasTexture uploads bottom-up; the model's glTF UVs expect top-down.
    ctx.setTransform(1,0,0,-1,0,400);
    material.pbrMetallicRoughness.baseColorTexture.setTexture(texture);
    material.emissiveTexture.setTexture(texture);
    screens[name] = {ctx,texture};
  }
  const text = (c,s,x,y,size=18,color=white) => {
    c.fillStyle=color; c.font="600 "+size+"px monospace"; c.fillText(s,x,y);
  };
  function line(c,x,y,x2,y2,color,width=2) {
    c.strokeStyle=color; c.lineWidth=width;
    c.beginPath(); c.moveTo(x,y); c.lineTo(x2,y2); c.stroke();
  }
  function clear(c) { c.fillStyle="#060e16"; c.fillRect(0,0,640,400); }
  function cross(c,x,y,color,size) {
    line(c,x-size,y,x+size,y,color,3); line(c,x,y-size,x,y+size,color,3);
  }
  function gauge(c,x,y,n) {
    const rad = 67;
    c.beginPath(); c.arc(x,y,rad,Math.PI,2*Math.PI); c.strokeStyle=white; c.lineWidth=3; c.stroke();
    for (let i=0;i<=10;i++) {
      const a=Math.PI+i*Math.PI/10;
      line(c,x+rad*Math.cos(a),y+rad*Math.sin(a),x+(rad-6)*Math.cos(a),y+(rad-6)*Math.sin(a),white);
    }
    const a=Math.PI*(1+n/100);
    line(c,x,y,x+(rad-8)*Math.cos(a),y+(rad-8)*Math.sin(a),green,4);
    text(c,n.toFixed(1),x-34,y+30,27,green);
  }
  function system(c,s,n) {
    clear(c);
    text(c,"ENGINE  /  CONTROL INPUT",20,31,23);
    line(c,15,46,625,46,cyan);
    for (const [i,seat] of ["captain","officer"].entries()) {
      const x=155+i*330;
      text(c,"ENG "+(i+1)+"   N1 %",x-66,79,20,cyan);
      gauge(c,x,168,n[i]);
      if(s.rev||s.lift){
        text(c,"REV "+Math.round(s.rev)+"%",x-48,159,20,s.locked?green:amber);
        c.beginPath();c.arc(x-58+s.lift*1.16,219,6,0,2*Math.PI);c.strokeStyle=cyan;c.stroke();
      }
      text(c,i===0?"CAPT STICK":"F/O STICK",x-65,246,19);
      c.strokeStyle="#617684"; c.strokeRect(x-64,261,128,94);
      line(c,x,262,x,354,"#42525c"); line(c,x-63,308,x+63,308,"#42525c");
      cross(c,x+s[seat+"-roll"]*.55,308+s[seat+"-pitch"]*.38,green,7);
    }
    text(c,config,20,387,17,cyan);
  }
  function flight(c,s,right) {
    clear(c);
    text(c,"GROUND   /   SIDESTICK INPUT",18,33,22,green);
    if(!s.rev&&s.fma)text(c,s.fma,442,33,22,cyan);
    const off=right?320:0, nd=right?0:320;
    c.fillStyle="#3579af"; c.fillRect(off+28,78,262,110);
    c.fillStyle="#815036"; c.fillRect(off+28,188,262,110);
    line(c,off+28,188,off+289,188,white);
    for(let i=-3;i<=3;i++) line(c,off+143,188+20*i,off+177,188+20*i,white);
    line(c,off+119,188,off+148,188,amber,5); line(c,off+172,188,off+201,188,amber,5);
    // Combined electrical input is bounded. No priority/takeover logic is simulated.
    const clamp = v => Math.max(-100,Math.min(100,v));
    cross(c,off+160+.80*clamp(s["captain-roll"]+s["officer-roll"]),
            188+.60*clamp(s["captain-pitch"]+s["officer-pitch"]),white,9);
    text(c,"GS 0 KT",off+33,338,21,green); text(c,"ON GROUND",off+32,370,17,cyan);
    line(c,320,50,320,380,"#455a66");
    text(c,"RWY  /  PLAN",nd+36,76,18,cyan);
    c.strokeStyle="#607a89"; c.strokeRect(nd+140,115,37,183);
    for(let y=125;y<295;y+=23) line(c,nd+158,y,nd+158,y+10,white);
    line(c,nd+139,267,nd+178,267,amber,4);
    text(c,"PARKED",nd+111,339,20,green);
  }
  let state, frame=0, last=0;
  const n1=[22,22];
  let inputsChanged=true;
  function draw(now) {
    frame=0;
    const dt=last?(now-last)/1000:0;
    last=now;
    let settling=false;
    for (const [i,id] of ["n1-left","n1-right"].entries()) {
      const target=state[id];
      n1[i] += (target-n1[i])*(1-Math.exp(-dt/0.65));
      if (Math.abs(target-n1[i])<.05) n1[i]=target;
      else settling=true;
    }
    if (screens.system) {
      system(screens.system.ctx,state,n1);
      screens.system.texture.source.update();
    }
    if (inputsChanged) {
      for (const name of ["flight","flight_right"]) if (screens[name]) {
        flight(screens[name].ctx,state,name==="flight_right");
        screens[name].texture.source.update();
      }
      inputsChanged=false;
    }
    reading.textContent=phrase("地面示意","Ground demo","地上デモ")+" · N1  1 / 2   "+
        n1.map(n=>n.toFixed(1)+"%").join(" / ");
    if (settling) frame=requestAnimationFrame(draw);
    else last=0;
  }
  return {
    speed(){return Math.max(...n1);},
    update(values) {
      if (!state) { n1[0]=values["n1-left"]; n1[1]=values["n1-right"]; }
      // Reverser travel and fan speed affect the engine display only.
      // Redraw the two flight displays when their indications change.
      if(!state||!!state.rev!==!!values.rev||state.fma!==values.fma||
        state["captain-roll"]!==values["captain-roll"]||state["captain-pitch"]!==values["captain-pitch"]||
        state["officer-roll"]!==values["officer-roll"]||state["officer-pitch"]!==values["officer-pitch"])
        inputsChanged=true;
      state=values;
      if (!frame) frame=requestAnimationFrame(draw);
    },
    dispose() { cancelAnimationFrame(frame); }
  };
}
