// Original cockpit illustrations, not avionics software. Measurements in the
// flight simulator are limited to actuator positions and normalized power.
// A grey dash indicates unavailable data. The outside world is stationary.
"use strict";

function gaHasSystems(kind){
  return ["sys","eng","nav","pfd","sail","electric","touch","keys"].includes(kind);
}

function createGADisplay(ctx,model,panel){
  const {id,group,engines}=model;
  const {kind}=panel;
  const {width:W,height:H}=ctx.canvas;
  const sea="#091621",ink="#020a11",slate="#24394d",cyan="#75d9ff",mint="#69fca9",
        white="#f0f8ff",orange="#ffb942",magenta="#ff83ef",grey="#8ba6bb";
  const tau=Math.PI*2;
  const has=new Set(model.rig.map(j=>j.channel));
  const sail=group==="sail",compact=H>W*1.18;
  const splitACE=id==="pc24"&&kind==="pfd";
  const digital=kind==="electric"||id==="velise"||id==="as33me";
  const topology=/Garmin|G[1-5]\d\d|G3X/i.test(model.suite);
  // Tandem aircraft have independent stations. A display behind the
  // pilot's seat cannot serve as the pilot's systems page.
  const station=model.displays.filter(p=>Math.abs(p.centre[2]-panel.centre[2])<.45);
  const auxiliary=station.some(p=>p!==panel&&gaHasSystems(p.kind)&&p.kind!=="pfd");
  const channels=["ailerons","elevators","rudder","trim","flaps","spoilers","pitch","power","gear","mast"];
  const samples=["ailerons","elevators","rudder","trim","flaps","spoilers","pitch"].filter(k=>k==="elevators"||has.has(k));
  const short={ailerons:"ROLL",elevators:"PITCH",rudder:"RUD",trim:"TRIM",flaps:"FLAP",spoilers:sail?"BRK":"SPLR",pitch:"PROP"};
  const pct=n=>Math.round((n||0)*100);
  const key=s=>channels.map(k=>pct(s[k])).join(",");
  function box(x,y,w,h,c){ctx.fillStyle=c;ctx.fillRect(x,y,w,h);}
  function label(t,x,y,z,c=white,span=W){
    ctx.fillStyle=c;ctx.font="600 "+z+"px monospace";ctx.textAlign="center";
    ctx.textBaseline="middle";ctx.fillText(t,x,y,span);
  }
  function path(points,color,line=3,solid=false){
    ctx.beginPath();
    for(const [x,y] of points)ctx.lineTo(x,y);
    if(solid){ctx.closePath();ctx.fillStyle=color;ctx.fill();}
    else {ctx.strokeStyle=color;ctx.lineWidth=line;ctx.stroke();}
  }
  function ring(x,y,r,c,l=2,a=0,b=tau){
    ctx.beginPath();ctx.arc(x,y,r,a,b);ctx.strokeStyle=c;ctx.lineWidth=l;ctx.stroke();
  }
  function clip(x,y,w,h){
    ctx.save();ctx.beginPath();ctx.rect(x,y,w,h);ctx.clip();ctx.translate(x,y);
  }
  // Neutral variometer in still air. The dial on powered trainers reads
  // percent lever travel rather than assigning fictional rpm limits.
  function dial(s,vario){
    ctx.save();
    ctx.translate(W/2,H/2);ctx.scale(W/480,H/480);
    box(-240,-240,480,480,vario?"#102431":ink);
    ring(0,0,224,slate,8);
    const angle=u=>vario?Math.PI+u*2.2:2.30+4.83*u;
    const at=(u,r)=>[r*Math.cos(angle(u)),r*Math.sin(angle(u))];
    ring(0,0,209,vario?cyan:mint,5,angle(0),angle(1));
    for(let i=vario?-25:0;i<=25;i++){
      const u=i/25;
      path([at(u,210),at(u,i%5?199:184)],white,i%5?2:5);
      if(i%5===0){
        const [x,y]=at(u,155);
        label(vario?(i>0?"+":"")+i/5:i*4,x,y,25);
      }
    }
    if(vario){
      label("VARIO",52,-48,27,cyan);
      label("0.0",55,-2,49,mint);label("m/s",55,46,24);
    }else{
      label(kind.startsWith("engine")?"ENG "+kind.slice(-1):"PWR",0,96,21,cyan);label(pct(s.power)+"%",0,139,37,mint);
    }
    const u=vario?0:s.power;
    path([at(u,-25),at(u,198)],vario?orange:"#fc6753",9);
    ring(0,0,10,grey,12);ctx.restore();
  }
  // Vintage instruments share a fixed, wings-level ground reference. The
  // amber command bars show control deflection, never a fictitious attitude.
  function gyro(s){
    ctx.save();ctx.translate(W/2,H/2);ctx.scale(W/480,H/480);
    box(-240,-240,480,480,ink);
    const polar=(r,i)=>[r*Math.sin(i*tau/360),-r*Math.cos(i*tau/360)];
    const compass=kind==="hsi";
    if(compass){
      for(let i=0;i<360;i+=5){
        path([polar(215,i),polar(i%10?201:191,i)],white,i%10?2:4);
        if(i%30===0){
          const [x,y]=polar(164,i);
          label(i%90?i/10:["N","E","S","W"][i/90],x,y,29);
        }
      }
      const dx=s.rudder*62;
      path([[0,-130],[0,-76]],mint,7);
      path([[0,130],[0,76]],mint,7);
      path([[dx,-65],[dx,65]],mint,6);
      path([[-18,-105],[0,-132],[18,-105]],mint,6);
      for(const yi of [-42,0,42])path([[-8,yi],[8,yi]],orange,4);
      for(const x of [-98,-49,49,98])ring(x,0,5,white,3);
      label("PED",0,104,17,grey);
    }else{
      ctx.save();ctx.beginPath();ctx.arc(0,0,174,0,tau);ctx.clip();
      box(-180,-180,360,180,"#266ea9");box(-180,0,360,180,"#99542d");
      for(let i=-5;i<=5;i++){
        const w=!i?180:i%2?23:55;
        path([[-w,i*25],[w,i*25]],white,3);
        if(i&&!(i%2))label(Math.abs(i)*5,79,i*25,20);
      }
      path([[-90,60*s.elevators],[90,60*s.elevators]],magenta,6);
      path([[65*s.ailerons,-90],[65*s.ailerons,90]],magenta,6);
      for(const f of [-1,1])path([[f*145,0],[f*50,0],[f*50,20]],orange,10);
      ctx.restore();
      for(const i of [-60,-45,-30,-20,-10,0,10,20,30,45,60])
        path([polar(185,i),polar(i%30?198:213,i)],white,4);
      label("CMD",0,198,23,cyan);
    }
    path([[-11,-213],[11,-213],[0,-188]],orange,3,true);
    ring(0,0,224,slate,7);ctx.restore();
  }
  function heading(text,right,c=cyan){
    const h=Math.min(42,H*.106);
    box(0,0,W,h,slate);
    label(text,W*.26,h/2,h*.62,c,W*.5);
    label(right,W*.79,h/2,h*.59,mint,W*.39);
  }
  function controls(s){
    heading("FLIGHT CONTROLS","DEMO");
    const h=(H*.73)/samples.length;
    const size=Math.min(21,h*.62);
    for(const [i,k] of samples.entries()){
      const y=H*.16+h*(i+.45),n=s[k]||0;
      const signed=["ailerons","elevators","rudder","trim"].includes(k)||(id==="explorer"&&k==="flaps");
      const origin=signed?243:117;
      label(short[k],62,y,size,cyan);
      box(117,y-3,252,6,slate);box(origin-2,y-11,4,22,grey);
      box(origin,y-4,n*(signed?126:252),8,mint);
      box(origin+n*(signed?126:252)-4,y-10,8,20,white);
      label(pct(n)+"%",422,y,size,mint,99);
    }
    const gear=model.gear?(s.gear<.01?"GEAR DOWN":s.gear>.99?"GEAR UP":"GEAR TRANSIT"):"FIXED GEAR";
    label(gear,150,H*.942,Math.min(21,H*.059),white,240);
    label(engines?"PWR "+pct(s.power)+"%":"GND",378,H*.942,Math.min(20,H*.058),mint);
  }
  function powerColumn(s,x,w,h){
    box(x,0,w,h,ink);
    label(digital?"MOTOR":"PWR",x+w/2,h*.12,Math.min(w*.20,h*.14),cyan);
    for(let i=0;i<engines;i++){
      const y=h*(engines===1?.46:.135+(i+.5)*.78/engines);
      const r=Math.min(w*.355,h*(engines===1?.25:.3/engines));
      ring(x+w/2,y,r,slate,6,2.43,6.98);
      ring(x+w/2,y,r,mint,6,2.43,2.43+4.55*s.power);
      label(pct(s.power)+"%",x+w/2,y+2,Math.min(r*.62,25),white);
      label(engines===1?"DEMO":"ENG "+(i+1),x+w/2,y+r*1.28,Math.min(r*.44,19),grey);
    }
  }
  function engineBand(s){
    const y=H*.824, h=H-y;
    box(0,y,W,h,ink);
    box(0,y,W,2,grey);
    const r=.37*h;
    ring(56,y+h*.56,r,slate,6,Math.PI*.8,Math.PI*2.2);
    ring(56,y+h*.56,r,mint,5,Math.PI*.8,Math.PI*(.8+1.4*s.power));
    label(pct(s.power)+"%",56,y+h*.57,h*.24,white,r*1.6);
    // HDX bottom band. Only the normalized command is measurable here.
    for(const [i,word] of ["PWR","RPM","OIL","CHT","FUEL"].entries()){
      const x=118+i*79;
      label(word,x,y+h*.31,h*.25,cyan);
      label(i?"---":pct(s.power)+"%",x,y+h*.69,h*.305,i?grey:mint);
    }
  }
  function primary(s){
    const standby=kind==="standby";
    const band=standby?0:splitACE?W*.224:(!auxiliary&&engines&&W>H?W*.17:0);
    const right=splitACE&&panel.centre[0]<0;
    const hdx=!standby&&model.suite.includes("SkyView HDX");
    const w=W-band,h=hdx?H*.824:H;
    clip(right?0:band,0,w,h);
    const mid=h*(standby?.49:.414),d=w*.5;
    const sky=ctx.createLinearGradient(0,0,0,mid);
    sky.addColorStop(0,topology?"#044caa":"#074b88");sky.addColorStop(1,"#4ca5e3");
    box(0,0,w,mid,sky);box(0,mid,w,h-mid,topology?"#8b541e":"#854b2c");
    box(0,mid-2,w,4,white);
    for(let i=-4;i<=4;i++)if(i){
      const r=i%2?w*.052:w*.085,y=mid+h*.060*i;
      box(d-r,y-1,r*2,2,white);
      if(i%2===0)label(String(5*Math.abs(i)),d-r-w*.035,y,Math.min(15,h*.042));
    }
    const r=Math.min(h*.272,w*.31);
    ring(d,mid,r,white,2,Math.PI*1.23,Math.PI*1.77);
    for(const deg of [-45,-30,-20,-10,0,10,20,30,45]){
      const t=deg*Math.PI/180;
      path([r,r+(deg%30?7:13)].map(u=>[d+Math.sin(t)*u,mid-Math.cos(t)*u]),white,3);
    }
    path([[d-9,mid-r+14],[d,mid-r],[d+9,mid-r+14]],white,2,true);
    for(const side of [-1,1]){
      const x=d+side*w*.398;
      box(x-w*.095,h*.135,w*.19,h*.55,"#00112bc2");
      for(let j=-4;j<=4;j++){
        const y=mid+j*h*.058;
        box(x-side*w*.077-5,y,10,2,white);
        if(j%2===0&&side<0&&j<0)label(-10*j,x,y,Math.min(h*.047,w*.045),white,w*.11);
      }
      box(x-w*.097,mid-h*.043,w*.194,h*.086,ink);
      label("---",x,mid,Math.min(25,w*.061),mint);
      path([[d+side*w*.18,mid],[d+side*w*.096,mid],[d+side*w*.096,mid+9]],orange,7);
    }
    box(d-5,mid-5,10,10,orange);
    if(!standby){
      box(0,0,w,h*.094,ink);
      label("GND",w*.13,h*.049,h*.055,mint,w*.23);
      label(topology?"GPS   •   DEMO":"FMS   •   DEMO",w*.6,h*.049,h*.05,white,w*.6);
      const y=h*.852,r=Math.min(w*.19,h*.162);
      ring(d,y,r,"#131f32",r*.99);ring(d,y,r,white);
      for(let j=0;j<24;j++){
        const t=j*tau/24;
        path([r*.85,r].map(l=>[d+Math.sin(t)*l,y-Math.cos(t)*l]),white);
      }
      path([[d,y+r*.7],[d,y-r*.55],[d-6,y-r*.44],[d,y-r*.74],[d+6,y-r*.44]],magenta,4);
      label("360°",d,y-r,Math.min(18,h*.053));
      label("1013",w*.87,h*.79,Math.min(19,h*.05),cyan);
      label("FLAP "+pct(s.flaps)+"%",w*.145,h*.79,Math.min(18,h*.048),mint,w*.25);
      // Control cues do not rotate the horizon on the ground.
      box(w*.044,h*.9,w*.23,3,grey);box(w*(.154+s.ailerons*.103),h*.882,6,h*.04,magenta);
      box(w*.874,h*.86,3,h*.114,grey);box(w*.85,h*(.912-s.elevators*.055),w*.055,5,magenta);
    }else label("1013",d,h*.91,24,white);
    ctx.restore();
    if(band)powerColumn(s,right?w:0,band,H);
    if(hdx)engineBand(s);
  }
  function map(s){
    const strip=sail||kind==="sail";
    const side=!strip&&engines&&!station.some(p=>["eng","sys","electric"].includes(p.kind))?W*.22:0;
    const w=W-side,h=H*.805;
    clip(side,H*.101,w,h);
    box(0,0,w,h,strip?"#c4d7c7":"#172831");
    // Fictional terrain contours, local airfield and a short ground route.
    for(let i=0;i<4;i++){
      const points=[];
      for(let n=0;n<=36;n++){
        const t=n/36*tau;
        const r=1+.119*Math.sin(3*t)+.092*Math.cos(5*t);
        points.push([w*(.19+r*(.48-i*.101)*Math.cos(t)),h*(.19+r*(.51-i*.10)*Math.sin(t))]);
      }
      path(points,strip?["#a5bf9e","#a2b490","#b09974","#cbb382"][i]:
                         ["#24413b","#314a38","#3b533a","#63573a"][i],1,true);
    }
    path([[0,h*.61],[w*.31,h*.52],[w*.5,h*.6],[w*.73,h*.18],[w*.74,0]],"#56a5c8",6);
    const x=w*.5,y=h*.728;
    ring(x,y,Math.min(w*.29,h*.376),strip?"#506e7a":grey,2);
    path([[x,y],[w*.743,h*.32],[w*.57,h*.16]],strip?"#9932a9":magenta,4);
    for(const [u,v,tag] of [[.743,.32,"WP1"],[.57,.16,"WP2"],[.28,.63,"RWY"]]){
      box(w*u-4,h*v-4,9,9,strip?ink:cyan);
      label(tag,w*u+26,h*v+14,17,strip?ink:white);
    }
    ctx.translate(x,y);
    if(strip){
      path([[-44,0],[-3,-5],[0,-18],[3,-5],[44,0],[2,1],[1,20],[9,23],[-9,23],[-1,20],[-2,1]],ink,2,true);
    }else{
      path([[0,-24],[4,-4],[25,4],[25,8],[4,4],[3,17],[10,21],[-10,21],[-3,17],[-4,4],[-25,8],[-25,4],[-4,-4]],white,2,true);
    }
    ctx.restore();
    if(side)powerColumn(s,0,side,H);
    heading(strip?"GLIDE":model.suite==="Primus Apex"?"MAP  /  MFD":"LOCAL MAP","DEMO");
    box(0,H*.91,W,H*.09,ink);
    const fs=Math.min(19,H*.049);
    label(strip?"VAR 0.0 m/s":"GS 0 KT",W*.23,H*.957,fs,cyan);
    label(strip?"BRAKE "+pct(s.spoilers)+"%":"TRK ---°",W*.726,H*.957,fs,mint);
  }
  function powerPanel(s){
    heading(digital?"ELECTRIC":kind==="sys"?"SYSTEMS":"ENGINE","GND");
    const y=.415*H;
    const n=Math.max(1,engines);
    const r=Math.min(W*.336/n,H*.224);
    for(let i=0;i<n;i++){
      const x=W*(i+.5)/n;
      ring(x,y,r,slate,13,2.45,6.97);
      ring(x,y,r,mint,9,2.45,2.45+4.52*s.power);
      for(let j=0;j<=10;j++){
        const a=2.45+.452*j;
        path([r*.82,r*1.07].map(u=>[x+u*Math.cos(a),y+u*Math.sin(a)]),white,2);
      }
      label(pct(s.power)+"%",x,y,r*.52,mint);
      label(digital?"CMD":n===1?"PWR":"ENG "+(i+1),x,y+r*.61,r*.25);
    }
    if(id==="as33me"){
      label(s.mast<.01?"MAST OUT":s.mast>.99?"STOWED":"IN TRANSIT",W*.5,H*.78,H*.08,mint);
      label("INPUT   /   DEMO",W*.5,H*.926,H*.064,cyan);
    }else if(digital){
      for(const [i,t] of ["BAT 1","BAT 2"].entries()){
        const x=45+i*217;
        box(x,H*.718,171,H*.119,slate);box(x+171,H*.75,7,H*.054,grey);
        label(t+"  --",x+86,H*.778,Math.min(24,H*.067),white);
      }
      label("INPUT   /   DEMO",240,H*.926,Math.min(23,H*.064),cyan);
    }else{
      label(id==="concorde"?"ELEVON "+pct(s.elevators)+"%":"FLAP  "+pct(s.flaps)+"%",125,H*.79,Math.min(H*.085,22),white);
      label(model.gear?(s.gear<.01?"GEAR DN":s.gear>.99?"GEAR UP":"IN TRANSIT"):"FIXED",353,H*.79,Math.min(H*.075,21),mint);
      box(36,H*.89,408,5,slate);if(id==="concorde")box(240,H*.89,204*s.elevators,5,cyan);
      else box(36,H*.89,408*Math.max(0,s.flaps),5,cyan);
    }
  }
  function keypad(s){
    heading(kind==="touch"?"HOME":"FMS","GND");
    const cols=compact?2:3;
    const rows=compact?4:3;
    const labels=["NAV","MAP","AUDIO","COM","XPDR","FPL","FREQ","SYS","PFD"];
    const w=W/cols,h=H*.82/rows;
    for(let i=0;i<cols*rows;i++){
      const x=(i%cols)*w,y=H*.14+Math.floor(i/cols)*h;
      box(x+6,y+4,w-12,h-8,slate);
      box(x+9,y+7,w-18,h-14,"#101f30");
      if(h>=52){
        const cx=x+w/2,cy=y+h*.35;
        if(i%3===0)ring(cx,cy,Math.min(h*.145,20),cyan,3);
        else if(i%3===1)path([[cx-19,cy+6],[cx-6,cy-9],[cx+6,cy+6],[cx+17,cy-4]],mint,4);
        else for(let j=0;j<4;j++)box(cx-17+j*9,cy-j*3,5,6+j*3,cyan);
      }
      label(labels[i],x+w/2,y+h*(h>=52?.74:.5),Math.min(29,h*.27),white,w*.76);
    }
  }
  // Lower MD-90 engine stack, two columns in the same locations as the
  // unpowered 3D scales. Power is a normalized command, not measured N1.
  function mdEngineStack(s){
    const unit=W/.192;
    const theta=u=>2.19+5.05*u;
    for(const side of [-1,1]){
      for(const fan of [true,false]){
        ctx.save();
        ctx.translate(W/2+side*.053*unit,H/2+(fan?-1:1)*.045*unit);
        const point=(u,r)=>[Math.cos(theta(u))*r,Math.sin(theta(u))*r];
        ring(0,0,85,grey,2,theta(0),theta(1));
        for(let i=0;i<=40;i++){
          path([point(i/40,85),point(i/40,i%5?78:70)],i>35?orange:white,i%5?1.5:3);
        }
        if(fan){
          const u=Math.max(0,Math.min(1,s.power||0));
          ring(0,0,67,mint,3,theta(0),theta(u));
          path([point(u,-6),point(u,76)],white,4);
          label(pct(u)+"%",0,62,21,mint);
        }else{
          // No turbine temperature model. Do not derive degrees from RPM.
          label("---",0,62,20,grey);
        }
        ring(0,0,4,grey,3);
        label(fan?"CMD":"EGT",0,33,15,cyan);
        ctx.restore();
      }
    }
  }
  function draw(s,system){
    ctx.save();
    box(0,0,W,H,ink);
    if(kind==="mdEis")mdEngineStack(s);
    else if(kind==="attitude"||kind==="hsi")gyro(s);
    else if(kind==="dial"||kind==="vario"||kind.startsWith("engine"))dial(s,kind==="vario");
    else if(kind==="standby")primary(s);
    else if(system&&gaHasSystems(kind)&&(kind!=="pfd"||!auxiliary))controls(s);
    else if(kind==="pfd")primary(s);
    else if(kind==="nav"||kind==="sail")map(s);
    else if(kind==="electric"||kind==="eng")powerPanel(s);
    else if(kind==="sys")engines?powerPanel(s):map(s);
    else keypad(s);
    ctx.restore();
  }
  // Printed faces for the PA-28. The aircraft is parked, so there is no
  // invented speed, climb, heading change, or simulated engine telemetry.
  function drawPiper(phase,on){
    const ivory="#e7e6d9", dark="#14191e";
    box(0,0,W,H,dark);
    if(kind==="paGear"){
      box(0,0,W,H,phase==="down"?"#28ec81":"#143829");
      ring(W/2,H/2,W*.43,phase==="down"?"#acffbf":"#111d16",3);
    }else if(kind==="paUnsafe"){
      const lit=phase==="transit";
      box(0,0,W,H,lit?"#cc2023":"#39191c");
      label("GEAR UNSAFE",W/2,H/2,H*.50,lit?"#fff3e2":"#a57e74",W*.92);
    }else if(kind==="paPlate"){
      label(panel.legend,W/2,H/2,H*.72,ivory,W*.94);
    }else if(kind==="paScale"){
      ["FUEL L","OIL T","OIL P","FUEL P","FUEL R"].forEach((s,i)=>{
        const x=(i+.5)*W/5;
        label(s,x,.74*H,13,ivory,60);
        ring(x,36,31,"#76a981",4,4.24,5.18);
        path([[x-20,16],[x-21,9]],ivory,3);
      });
    }else if(kind==="paRadio"){
      box(0,0,W,H,"#0c1418");
      if(on){
        const row=["COM 1    STBY","NAV 1    STBY","COM 2    STBY","NAV 2    STBY","ADF      STBY"][panel.slot];
        label(row,W/2,H/2,H*.61,panel.slot%2?orange:mint,W*.91);
      }
    }else{
      const face=panel.face;
      ctx.save();ctx.translate(W/2,H/2);ctx.scale(W/400,H/400);
      const point=(deg,r)=>[r*Math.sin(tau*deg/360),-r*Math.cos(tau*deg/360)];
      const pointer=(deg,r,c=ivory,w=6)=>path([point(deg,-24),point(deg,r)],c,w);
      if(face==="AI"){
        box(-200,-200,400,200,"#427b9e");box(-200,0,400,200,"#845138");
        for(let i=-4;i<=4;i++)path([[-(i%2?26:51),i*19],[i%2?26:51,i*19]],ivory,3);
        for(const d of [-1,1])path([[d*143,0],[d*49,0],[d*27,21],[0,1]],orange,9);
        for(let a=-60;a<=60;a+=10)path([point(a,169),point(a,a%30?154:140)],ivory,4);
      }else if(face==="TURN"){
        path([[-128,-16],[128,-16]],ivory,9);
        path([[0,-77],[0,0]],ivory,10);
        path([[-76,-38],[76,-38]],ivory,6);
        label("L          R",0,23,27);
        ring(0,-197,293,grey,28,1.2,1.94);ring(0,95,10,ink,11);
        label("2 MIN",0,142,18);
      }else{
        const compass=["NAV 1","NAV 2","COMP","HDG","ADF"].includes(face);
        const count=compass?72:face==="UTC"?60:50;
        const arc=compass||face==="ALT"||face==="UTC"?360:face==="VSI"?306:284;
        const start=face==="VSI"?-243:arc===360?0:-142;
        const major=compass?6:5;
        for(let i=0;i<=count;i++){
          const a=start+arc*i/count,big=i%major===0;
          path([point(a,178),point(a,big?152:165)],ivory,big?5:2.5);
          if(!big||(arc===360&&i===count))continue;
          const value=compass?(i%18?i/2:["N","E","S","W"][i/18]):
            face==="VSI"?Math.abs(i-25)/2.5:face==="ASI"?i*4:face==="UTC"?(i/5||12):i/5;
          label(value,...point(a,126),big?22:17,ivory,52);
        }
        if(face==="UTC"){pointer(0,102);pointer(0,63,ivory,10);}
        else if(face.startsWith("NAV")){
          for(let i=-4;i<=4;i++)ring(i*23,0,3,grey,3);
          path([[0,-99],[0,99]],ivory,5);
          if(face==="NAV 1")path([[-90,0],[90,0]],ivory,4);
        }else if(face==="HDG"||face==="COMP"){
          path([[0,-82],[0,83],[-34,83],[34,83]],orange,6);
          path([[-76,-12],[76,-12]],orange,8);
        }else{
          pointer(face==="VSI"?-90:face==="ALT"||face==="ADF"?0:start,141);
          if(face==="ALT")pointer(0,78,ivory,10);
        }
        label(({ASI:"KNOTS",VSI:"100 FT/MIN",ALT:"ALT",HDG:"",COMP:""})[face]??face,0,65,19,ivory,120);
      }
      ring(0,0,10,grey,6);ring(0,0,193,"#363b40",9);
      ctx.restore();
    }
  }
  return {key,draw,drawPiper};
}
