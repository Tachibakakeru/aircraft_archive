// Cutaway, in metres. Share the exterior flight controls but keep its
// geometry out of the flight deck, so looking outside never crosses a shell.
function createExecutive(id, title, renderer, flight, power, command, enter, leave, interiorType, readJson, rightSign=1, ground=null, trimKit=null, inspectTrim=null) {
  const airliner=interiorType==="airliner",rotor=interiorType==="rotor",archive=interiorType==="archive";
  const ga=interiorType==="ga"||archive;
  const custom=rotor||ga;
  // Cyclic and the separate horizontal stabilizer must not share an axis.
  const cyclic=rotor ? {ailerons:{now:0,target:0},elevators:{now:0,target:0}} : {};
  const delta=archive&&id==="concorde";
  const inputs=rotor ? {...flight,...cyclic} : delta ? {...flight,elevators:flight.elevons} : ga ? {...flight} : flight;
  let rudderStation,trimIndex=-1;
  let travelAxis=null;
  const trimKey=trimKit?.key;
  let quadrant,thrustUI;
  function send(key,value){
    if(quadrant&&["power","reverse","toga"].includes(key)){
      quadrant.command(key,value);
      return;
    }
    if(key==="steer")value*=rightSign;
    if(cyclic[key])cyclic[key].target=limit(value,cyclic[key].min??-1,1);
    else command(delta&&key==="elevators"?"elevons":key,value);
  }
  const lang = (zh,en,ja) => I18N.field({zh,en,ja});
  const labels = [
    ["駕駛艙","Flight deck","操縦室"],["機長席","Captain","機長席"],["副駕駛","First officer","副操縦席"],
    ["中央台","Pedestal","中央コンソール"],["頂板","Overhead","天井パネル"],
    ["客艙","Cabin","客室"],["走道","Aisle","通路"],["摺桌","Club table","テーブル"],["後艙","Aft lounge","後部客室"]
  ];
  if(custom)labels.length=0;
  const freight=['c909f','a320p2f','a321p2f','a332p2f','a333p2f','b738bcf','b763bcf','e190f'].includes(id);
  const urlKey=custom||airliner?"interior":"cabin";
  if(airliner){
    labels[6]=["向前看","Forward aisle","通路前方"];
    labels[7]=["餐桌","Tray table","テーブル"];
    labels[8]=["行李櫃","Overhead bin","荷物棚"];
    labels.push(["窗邊","Window","窓側"],["服務區","Galley","ギャレー"]);
  }
  if(freight)labels.splice(5,6,
    ["主貨艙","Main deck","主貨物室"],["隔離壁","Barrier","隔壁"],["主貨艙門","Main cargo door","主貨物扉"],
    ["滾輪地板","Roller deck","ローラー床"],["貨櫃","Containers","コンテナ"],["押運員席","Courier seat","同乗者席"]);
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
  surface.setAttribute("role","group");

  const head=make(deck,"div","ex-head");
  const name=make(head,"div","ex-name");
  const line=make(name,"strong",""),caption=make(name,"small","");
  const nav=make(deck,"div","ex-strip");
  new ResizeObserver(()=>deck.style.setProperty("--strip-h",nav.offsetHeight+"px")).observe(nav);
  const actions=make(deck,"div","ex-actions");
  const pitchMonitor=rotor ? bladeMonitor(make(deck,"canvas","ex-rotor")) : null;
  const hint=make(deck,"div","ex-message");
  hint.setAttribute("role","status");
  const tip=make(deck,"div","ex-tip");
  tip.hidden=true;
  let introTimer,showIntro=true;
  function dismissIntro(){
    if(!showIntro)return;
    clearTimeout(introTimer);
    showIntro=false;
    tip.hidden=true;
  }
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
  label(access,freight?["駕駛艙／貨艙","Deck / Hold","操縦室・貨物室"]:archive&&id==="c939"?["機內概念展廊","Concept gallery","構想展示"]:custom?["駕駛艙／機內","Cockpit / Interior","操縦席・機内"]:["駕駛艙／客艙","Deck / Cabin","操縦室・客室"]);
  access.onclick=()=>open(0);
  const tabs=labels.map((words,i)=>button(nav,words,()=>open(i)));
  const refreshViews=FlightControls.views(deck,nav,tabs,labels,open);
  const tillerViews=new Set(),pedalViews=new Set();
  const taxi=make(actions,"div","ex-taxi");
  taxi.hidden=true;
  const centreSteering=button(taxi,["回正","Straight","直進"],()=>send(pedalViews.has(index)?"rudder":"steer",0));
  const lever=make(actions,"div","ex-sliders");
  const group=make(actions,"div","ex-switches");
  const sliders = {};
  const legLights=[];
  // Some detailed exterior models also have a cutaway for these cabin fittings.
  const cabinAxis={table:"tray",bin:"overhead_bin"};
  function moveFitting(key,value){
    if(key==="table"||key==="vent"){
      tableTarget=value;
      lights();
    }else{
      const part=cabinParts[key];
      part.to=value;
      part.button.setAttribute("aria-pressed",String(value>.5));
    }
    if(model?.refit548&&inputs[cabinAxis[key]])send(cabinAxis[key],value);
  }
  const channels=ga ? [] : rotor ? [
      ["power",["旋翼轉速","Rotor RPM","ローター回転数"]],["collective",["總距","Collective","コレクティブ"]],
      ["yaw",["腳蹬","Pedals","ペダル"]],["ailerons",["桿左右","Cyclic L/R","桿 左右"]],
      ["elevators",["桿前後","Cyclic F/A","桿 前後"]]] : [
      ["power",["推力","Power","推力"]],["ailerons",["滾轉","Roll","ロール"]],
      ["elevators",["俯仰","Pitch","ピッチ"]],["flaps",["襟翼","Flaps","フラップ"]],
      ["spoilers",["擾流板","Spoilers","スポイラー"]]];
  function addSliders(items){
    for (const [key,text] of items){
      // Multiple meshes or both pedals may share one command.
      if(sliders[key]||(key!=="power"&&!inputs[key]))continue;
      const row=make(lever,"label","");
      const name=label(make(row,"span",""),text);
      const meter=make(row,"input","");
      meter.type="range";meter.min=(inputs[key]?.min??(cyclic[key]?-1:0))*100;meter.max=100;
      name.id="ex-label-"+key;
      meter.value=0;
      meter.setAttribute("aria-labelledby",name.id);
      const out=make(row,"output","");
      meter.oninput=()=>send(key,Number(meter.value)/100);
      // Arrow keys move by 1% without being trapped by a nearby notch.
      if(key==="power")meter.onpointerup=()=>{
        if(quadrant)send(key,ThrustQuadrant.snap(quadrant.config.gates,meter.valueAsNumber/100));
      };
      sliders[key]=[meter,out];
    }
  }
  addSliders(channels);
  const trimWords=trimKit?.retrofit?["配平 · 加裝","Trim · Retrofit","トリム・後付け"]:["方向舵配平","Rudder trim","方向舵トリム"];
  const trimBar=make(actions,"div","ex-taxi");
  trimBar.hidden=true;
  if(trimKey){
    addSliders([[trimKey,trimWords]]);
    trimBar.append(sliders[trimKey][0].parentNode);
    button(trimBar,["回中","Neutral","中立"],()=>send(trimKey,0));
    button(trimBar,["尾翼","Tail","尾翼"],()=>{close();inspectTrim();});
  }
  if(custom)button(lever,["桿與腳蹬置中",ga?"Centre controls & pedals":"Centre cyclic & pedals","桿・ペダル中立"],()=>{
    for(const key of ["ailerons","elevators",rotor?"yaw":"rudder","steer"])if(key!=="steer"||inputs.steer)send(key,0);
  });
  function toggleLight(){lightOn=!lightOn;lights();}
  function toggleTable(){moveFitting("table",tableTarget>.5?0:1);}
  function toggleSystem(){system=!system;lights();}
  function toggleAvionics(){lit=!lit;lights();}
  const avionics=button(group,["儀表","Displays","計器"],toggleAvionics);
  const mfd=button(group,["系統頁","Systems","システム"],toggleSystem);
  const lamp=button(group,["照明","Light","照明"],toggleLight);
  const doors=new Map(), equipment=new Set();
  function toggleDoor(ch){
    send(ch,inputs[ch].target>.5?0:1);
  }
  const cabinParts=airliner&&!freight?{
    bin:{view:8,words:["開關行李櫃","Move bin","荷物棚の開閉"]},
    blind:{view:9,words:["升降遮光板","Move shade","日よけの開閉"]}
  }:{};
  function wirePart(motion){
    motion.to=motion.now=0;
    motion.button=button(group,motion.words,()=>togglePart(motion));
    motion.button.setAttribute("aria-pressed","false");
  }
  Object.values(cabinParts).forEach(wirePart);
  function togglePart(motion){
    moveFitting(Object.keys(cabinParts).find(key=>cabinParts[key]===motion),motion.to>.5?0:1);
  }
  const fold=button(group,["收放桌板","Fold table","テーブル開閉"],toggleTable);
  const controls=button(group,["操作桿","Controls","操作"],()=>{
    lever.hidden=!lever.hidden;lights();
  });
  lever.id="ex-controls";
  if(ga)lever.hidden=true;
  controls.setAttribute("aria-controls",lever.id);
  function lights(){
    controls.setAttribute("aria-expanded",String(!lever.hidden));
    for(const [el,v] of [[avionics,lit],[mfd,system],[lamp,lightOn],[fold,tableTarget>.5],[controls,!lever.hidden]])
      el.setAttribute("aria-pressed",String(!!v));
    mfd.disabled=!lit;
    if(light) light.intensity=lightOn ? 1.15 : 0;
  }
  const updateLabels=()=>{
    for(const [el,text] of translations)el.textContent=lang(...text);
    line.textContent=I18N.field(title);
    if(!model)return;
    refreshViews(index,model.views.length);
    deck.setAttribute("aria-label",line.textContent+" · "+lang(...labels[index]));
    const guidance=lang("拖曳操縱件調整，拖空白處環視，雙指縮放","Drag controls to adjust, empty space to look around. Pinch to zoom.","操作部品をドラッグ、空白部分で見回し、ピンチでズーム");
    surface.setAttribute("aria-label",guidance);
    controls.title=guidance;
    if(model.deck550&&archive&&index===model.focus550){
      tip.hidden=false;
      tip.textContent=lang("紅色切換模式，黃色收放吊鉤，白色移動吊車","Red · mode   /   Yellow · hook   /   White · trolley","赤は切替、黄はフック、白は走行");
    }else if(!custom&&index===4&&id!=="at802f"){
      dismissIntro();
      tip.hidden=false;
      tip.textContent=/^cj[1-4]$/.test(id)
        ? lang("左側開關控制儀表電源，右側控制照明","Left switch · displays    /    Right switch · lights","左は計器電源、右は照明")
        : lang("左紅鍵切換儀表電源，右白鍵切換照明","Red switch · displays    /    White switch · lights","赤は計器電源、白は照明");
    }else if(showIntro){
      tip.hidden=false;
      tip.textContent=rotor?lang("直接拖桿 · 上下拖曳 NR 表調整展示轉速","Drag a stick, or swipe up/down on an NR instrument for demo RPM.","操縦桿をドラッグ・NR 計を上下に動かしてデモ回転数を調整"):guidance;
      clearTimeout(introTimer);
      introTimer=setTimeout(dismissIntro,4600);
    }else tip.hidden=true;
    if(thrustUI&&!thrustUI.rail.hidden&&showIntro&&!tip.hidden){
      tip.textContent=lang("上推加速，按鍵可點按或拖曳","Push forward for power · tap or drag a switch","前へ動かして加速・ボタンはタップまたはドラッグ")
        +(model.thrust.reverse!=="none"?lang("，向下拉動反推桿"," · pull down for reverse","・下に引いて逆推力"):"");
    }
    if(index===trimIndex){
      caption.textContent=lang("左右拖曳配平 · 行程示意","Drag L/R · Illustrative travel","左右にドラッグ・動作例");
      tip.hidden=true;
      return;
    }
    if(!taxi.hidden){
      if(pedalViews.has(index)){
        if(ground?.mode==="caster")
          caption.textContent=lang("前輪自由偏轉 · 差動煞車","Free caster · differential brakes","前輪自由偏向・差動ブレーキ");
        else if(ground?.caption)
          caption.textContent=I18N.field(ground.caption);
        else if(ground?.illustrative)
          caption.textContent=lang("腳蹬連動前輪 · 行程示意","Pedal steering · illustrative travel","ペダルと前輪が連動・動作例");
        else if(ground?.ratio)
          caption.textContent=lang("腳蹬連動前輪 · 點按回正","Pedal steering · Tap to center","ペダルで前輪操向・タップで中立");
        else
          caption.textContent=lang("方向舵腳蹬 · 前輪獨立示意","Pedals · separate nosewheel demo","ラダーペダル・前輪は単独表示");
      }else caption.textContent=lang("拖曳握把或在握把上滾動 · 點按回正","Drag or scroll on the grip · Tap to center","グリップをドラッグ・スクロール · タップで中立");
      tip.hidden=true;
      return;
    }
    if(id==="emb203"&&index===3){
      if(!tip.hidden)tip.textContent=lang("拖動黑色球頭調整油門，往前推加速","Drag the black ball forward for more power","黒いノブを前に動かすと出力が上がります");
      caption.textContent=lang("黑色油門 · 黃色螺旋槳 · 紅色混合比","Black throttle · Yellow prop · Red mixture","黒はスロットル・黄はプロペラ・赤は混合比");
      return;
    }
    if(model.deck550&&index<model.labels.length){
      caption.textContent=lang(...labels[index])+" · "+(rotor&&index===0?
        lang("週期變距示意","Cyclic pitch demo","周期ピッチの例"):model.suite);
      return;
    }
    if(archive){
      const foot=model.study ? lang(...model.study) : index<5 ? model.suite+" · "+lang("地面示意","Ground demo","地上デモ")
          : lang(...model.labels[index])+" · "+lang("機內配置示例","Sample layout","機内配置例");
      caption.textContent=foot;
      return;
    }
    if(model.refit548&&ga&&index>=10){
      caption.textContent=lang(...labels[index])+" · "+model.suite;
      return;
    }
    if(ga&&index>=5){
      const n=model.seats;
      const seats=lang("示例 "+n+" 席含駕駛",n+" sample seats incl. pilot","展示 "+n+" 席（操縦席含む）");
      caption.textContent=lang(...labels[index])+" · "+seats;
      return;
    }
    if(model.deck555&&index>=model.focus555){
      caption.textContent=lang(...labels[index]);
      return;
    }
    if(rotor&&index>=5){
      caption.textContent=lang(...labels[index])+" · "+model.seats+lang(" 席含駕駛"," seats incl. crew"," 席（操縦席含む）");
      return;
    }
    if((model.deck549||model.deck551||model.deck552||model.deck553||model.deck554)&&index>=(airliner?11:9)){
      caption.textContent=lang(...labels[index])+" · "+model.suite;
      return;
    }
    if(index>=11 && model.extraLabels){
      caption.textContent=lang(...labels[index])+lang(" · 獨立展示"," · Separate exhibit"," · 独立展示");
      return;
    }
    if(freight&&index>=5){
      caption.textContent=lang(...labels[index])+lang(" · 裝載示意"," · Loading example"," · 搭載例");
      return;
    }
    if(index>=5 && model.widebody){
      caption.textContent=model.layout.split("").join(" + ")+"   ·   "+model.seats+
        lang(" 席展示"," sample seats"," 席の展示")+(id==="b779"?lang(" · 樣艙"," · Mock-up"," · モックアップ"):"");
      return;
    }
    const suite=ga&&(id==="pa28"||id==="citation"||id==="rv14")?model.deck+" · "+model.suite:model.suite;
    caption.textContent=index<5 ? suite+"   ·   "+lang("地面示意","Ground demo","地上デモ")
      : model.width.toFixed(2)+" × "+model.height.toFixed(2)+" m   ·   "+model.seats+lang(" 席展示"," sample seats"," 席の展示");
  };
  document.addEventListener("langchange",updateLabels);
  const scene=new THREE.Scene();
  const pitchAxis=new THREE.Vector3(1,0,0);
  const camera=new THREE.PerspectiveCamera(60,1,.007,440);
  const ray=new THREE.Raycaster();
  // NR is a demonstration control, not a second collective or a real touchscreen throttle.
  function showsRotorSpeed(kind){
    return ["eng","sys","dial","pfd","mcp"].includes(kind);
  }
  function fitQuadrant(config){
    quadrant=ThrustQuadrant.create(config,flight,power,command);
    const rail=make(actions,"section","ex-thrust");
    const strip=make(rail,"div","ex-stops");
    const pitchOnly=config.reverse==="beta";
    const manual=config.mode==="manual";
    const display=make(rail,"div","ex-power");
    const status=make(display,"span","ex-mode");
    const telemetry=make(display,"span","ex-n1");
    const gates=config.gates.map(([at,name])=>{
      const b=button(strip,[name,name,name],()=>send("power",at));
      return [at,b];
    });
    const hasButton=["ga","button"].includes(config.mode);
    const btn=hasButton?button(strip,config.mode==="ga"?["GA 指引","GA · FD","GA 誘導"]:["TO/GA","TO/GA","TO/GA"],()=>send("toga",1)):null;
    let reverse,arm,reading;
    if(config.reverse!=="none"){
      arm=button(strip,config.reverse==="beta"?["反槳","BETA","逆ピッチ"]:["反推","REV","逆推力"],()=>send("reverse",quadrant.status().demand?0:1));
      arm.className="ex-rev";
      const row=make(display,"label","ex-lift");
      label(make(row,"span",""),["拉桿","Lever","レバー"]);
      reverse=make(row,"input","");
      reverse.type="range";reverse.min=0;reverse.max=100;reverse.step=1;
      reverse.oninput=()=>send("reverse",reverse.valueAsNumber/100);
      reading=make(row,"output","");
    }
    actions.prepend(rail);
    deck.classList.add("ex-equipped");
    // Keep the mode readout visible even with the general sliders folded.
    function describeRail(){
      rail.title=manual?lang("手動動力，百分比為展示轉速","Manual power · illustrative RPM","手動出力・回転数は展示値"):
        pitchOnly?lang("拉桿調整反槳，百分比為展示轉速","Drag to change reverse pitch · illustrative RPM","逆ピッチ操作・回転数は展示値"):
        lang("百分比為展示轉速","Illustrative RPM","回転数は展示値");
    }
    describeRail();
    document.addEventListener('langchange',describeRail);
    function update(s){
      const pc=n=>Math.round(n*100)+"%";
      const put=(el,value)=>{if(el.textContent!==value)el.textContent=value;};
      const press=(el,v)=>{
        if(el&&el.getAttribute("aria-pressed")!==String(v))el.setAttribute("aria-pressed",String(v));
      };
      for(const [at,b] of gates)press(b,!s.phase&&!s.selected&&Math.abs(s.lever-at)<.0001);
      press(btn,s.selected);
      press(arm,!!s.demand);
      if(reverse){
        const v=Math.round(s.demand*100);
        if(reverse.valueAsNumber!==v)reverse.value=v;
        put(reading,pc(s.reverse));
      }
      const tone=s.warning||s.phase&&!s.locked?"wait":"ready";
      if(status.dataset.tone!==tone)status.dataset.tone=tone;
      const mode=s.warning==="ground"?lang("地面連鎖","INHIBIT","地上制限"):
        s.warning==="stow"?lang("先收回","STOW FIRST","格納待ち"):
        s.phase?s.phase==="IDLE"?lang("降至慢車","TO IDLE","アイドルへ"):
        (s.phase==="TRANSIT"?"REV":s.phase)+" "+pc(s.travel):
        s.selected?s.annunciation:s.gate||"FWD "+pc(s.lever);
      put(status,id==="emb203"?lang("油門 ","Throttle ","スロットル ")+pc(s.lever):mode);
      // Avanti EVO, EASA.A.059 §6.2.3. Read the ACTUAL two blade
      // rotations at the 30-inch station, not the pilot's pending request.
      const blade=id==="p180"&&flight.pitch&&flight.reverse
        ?(14+73.6*flight.pitch.now-22*flight.reverse.now).toFixed(1):null;
      const angle=blade===null?"":lang("槳角 ","Pitch ","ピッチ ")+blade+"° · ";
      put(telemetry,angle+(id==="emb203"?lang("示意轉速 ","Demo RPM ","回転例 "):lang("轉速 ","RPM ","回転 "))+pc(s.rpm));
      return blade;

    }
    return {rail,update};
  }

  function build(m){
    FlightControls.cockpitAxes(m);
    FlightControls.pedalSides(m);
    if(m.thrust){
      thrustUI=fitQuadrant(m.thrust);
      lever.hidden=true;
    }
    if(ga&&!m.gallery){
      // Fit only the controls installed in this aircraft. A pure glider has
      // dive brakes and no engine. Its rider can see the opposite grip move.
      deck.classList.add("ex-ga");
      const linked=new Set(m.rig.map(j=>j.channel));
      // The mixture lever is a cockpit-only illustration. Do not feed its
      // position into propeller RPM or the exterior takeoff demonstrator.
      if(linked.has("mixture"))inputs.mixture=cyclic.mixture={min:0,max:1,target:0,now:0};
      const items=[
        ["power",id==="emb203"?["油門","Throttle","スロットル"]:["動力","Power","出力"]],
        ["ailerons",["滾轉","Roll","ロール"]],
        ["elevators",["俯仰","Pitch","ピッチ"]],
        ["rudder",["腳蹬","Pedals","ペダル"]],
        ["flaps",["襟翼","Flaps","フラップ"]],
        ["spoilers",m.group==="sail"?["減速板","Airbrake","エアブレーキ"]:["擾流板","Spoilers","スポイラー"]],
        ["gear",["收輪","Gear up","脚上げ"]],
        ["trim",["配平","Trim","トリム"]],
        ["pitch",["槳距","Prop pitch","ピッチ角"]],
        ["mixture",id==="emb203"?["混合比後拉","Mixture pull","ミクスチャー引き量"]:["混合比桿","Mixture lever","ミクスチャー"]],
        ["mast",["收回電動馬達","Stow motor","モーター収納"]]
      ];
      addSliders(items.filter(([key])=>key==="power"?m.engines>0:
        key==="elevators"||key==="gear"||key==="mast"||linked.has(key)));
      if(!archive)lever.append(lever.querySelector("button"));
    }
    if(freight)doors.set("main_cargo",button(group,["開關主貨艙門","Move cargo door","主貨物扉を開閉"],()=>toggleDoor("main_cargo")));
    if(custom){
      for(const [key,text] of [
        ["crew_door",["駕駛艙門","Crew doors","操縦席ドア"]],
        ["cabin_doors",ga&&m.seats<=2?["艙門","Doors","ドア"]:["客艙門","Cabin doors","客室ドア"]],
        ["canopy",["座艙罩","Canopy","キャノピー"]],
        ["service_door",["服務門","Service door","サービスドア"]],
        ["cargo_aft",["後貨門","Aft cargo","後部貨物扉"]],
        ["cargo_fwd",["前貨門","Fwd cargo","前部貨物扉"]]
      ]){
        if(!inputs[key]||!m.rig.some(j=>j.channel===key))continue;
        const label=ga&&inputs[key].label;
        doors.set(key,button(group,label?.zh?[label.zh,label.en,label.ja]:text,()=>toggleDoor(key)));
      }
    }
    if(m.refit548){
      const linked=new Set(m.rig.map(j=>j.channel));
      addSliders([
        ["rudder",["方向舵腳蹬","Rudder pedals","ラダーペダル"]],
        ["gear",["收輪","Gear up","脚上げ"]],
        ["pitch",["槳距示意","Prop pitch demo","プロペラピッチ例"]],
        ["pitchtrim",["俯仰配平","Pitch trim","ピッチトリム"]],
        ["trim",["俯仰配平","Pitch trim","ピッチトリム"]],
        ["rolltrim",["副翼配平","Aileron trim","エルロントリム"]],
        ["roll_trim",["副翼配平","Aileron trim","エルロントリム"]],
        ["propbrake",["螺旋槳煞車","Propeller brake","プロペラブレーキ"]]
      ].filter(([key])=>linked.has(key)&&!sliders[key]));
      if(custom)lever.append(lever.querySelector("button"));
    }else if(!m.deck550&&!custom&&!m.airliner&&m.rig.some(j=>j.channel==="rudder")){
      addSliders([["rudder",["方向舵腳蹬","Rudder pedals","ラダーペダル"]]]);
      // The eight-view decks have one unused tab. Reuse it before appending.
      const seats=[["左座腳蹬","Left seat pedals","左席ペダル"],["右座腳蹬","Right seat pedals","右席ペダル"]];
      seats.forEach((words,seat)=>{
        const i=m.views.length-2+seat;
        pedalViews.add(i);
        if(tabs[i])labels[i].splice(0,3,...words);
        else {
          labels[i]=words;
          tabs[i]=button(nav,words,()=>open(i));
        }
      });
    }
    const wheel=m.rig.find(j=>j.channel==="steer");
    const tillerWords=["前輪轉向手輪","Steering tiller","前輪操向ハンドル"];
    if(inputs.steer&&!m.gallery){
      const {zh,en,ja}=inputs.steer.label;
      addSliders([["steer",wheel?tillerWords:[zh,en,ja]]]);
    }
    if(archive||m.deck550||m.deck555||m.civil556){
      if(m.station){
        cabinParts.station={view:18,words:m.station};
        wirePart(cabinParts.station);
      }
      const extra=[];
      for(const {channel:key} of m.rig){
        const input=inputs[key];
        if(["reverse","toga"].includes(key)||!input||sliders[key]||doors.has(key)||equipment.has(key))continue;
        const {zh,en,ja}=input.label;
        if(!["rudder","trim","pitch","gear","roll_trim","ail_trim"].includes(key))equipment.add(key);
        extra.push([key,[zh,en,ja]]);
      }
      addSliders(extra);
      if(!m.gallery&&custom)lever.append(lever.querySelector("button"));
    }
    for(const words of (custom?m.labels:m.extraLabels)||[]){
      const i=labels.push(words)-1;
      tabs.push(button(nav,words,()=>open(i)));
    }
    if((custom||m.refit548||m.deck550)&&ground&&sliders.rudder){
      labels.forEach(([zh],i)=>{if(zh.includes("腳蹬"))pedalViews.add(i);});
    }
    if(wheel&&inputs.steer){
      const existing=labels.findIndex(words=>/tiller|轉向手輪/i.test(words.join(" ")));
      for(const j of m.rig.filter(j=>j.channel==="steer"&&j.view)){
        if(j===wheel&&existing>=0){tillerViews.add(existing);continue;}
        const i=m.views.length;
        const words=j===wheel?tillerWords:["副駕駛轉向手輪","First officer tiller","副操縦士側ハンドル"];
        labels[i]=words;
        tabs[i]=button(nav,words,()=>open(i));
        tillerViews.add(i);
        m.views.push(FlightControls.taxiView(j));
      }
    }
    if(m.dimmable)cabinParts.blind.words.splice(0,3,"電子調光窗","Window tint","電子調光窓");
    if(m.airliner)translations.find(([el])=>el===fold)[1]=["收放餐桌","Fold table","テーブル開閉"];
    if(m.light){
      if(m.deck550){
        m.labels.forEach((words,i)=>{
          if(i<labels.length)labels[i].splice(0,3,...words);
          else {labels.push(words);tabs.push(button(nav,words,()=>open(i)));}
          if(words[0].includes("腳蹬"))pedalViews.add(i);
        });
      }else for(const [i,words] of [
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
      const axis=new THREE.Vector3(...joint.ax).normalize();
      rig.set(joint.id,{node,joint,axis,rest:node.position.clone()});root.add(node);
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
      if(part.name.startsWith("Undercarriage ")&&part.name.includes(" lamps "))
        legLights.push({mesh,down:part.name.includes(" down ")});
      if(part.name.startsWith("Tint glass "))mesh.userData.action="blind";
      if(part.joint){
        const {node,joint}=rig.get(part.joint);
        mesh.position.copy(node.position).negate();node.add(mesh);
        // Instrument pointers are indicators, not input devices.
        if(!/needle|tape bugs/i.test(joint.id)){
          mesh.userData.action=joint.channel;
          mesh.userData.joint=joint;
        }
      } else root.add(mesh);
      pool.push(mesh);
    }
    // Mesh positions and pivots are authored in the neutral metre frame.
    // Parent the trigger after attaching its mesh, preserving the rest pose.
    for(const {node,joint} of rig.values())if(joint.parent){
      const parent=rig.get(joint.parent);
      parent.node.add(node);
      node.position.sub(parent.node.position);
    }
    for(const panel of m.displays){
      const draw=executiveScreen(panel,m);
      panels.push(draw);
      root.add(draw.plane);pool.push(draw.plane);
      draw.plane.userData.action="screen";
      draw.plane.userData.nr=rotor&&showsRotorSpeed(panel.kind);
    }
    if(trimKey){
      rudderStation=makeRudderStation(trimKit,root,pool);
      trimIndex=m.views.length;
      labels[trimIndex]=trimWords;
      tabs[trimIndex]=button(nav,trimWords,()=>open(trimIndex));
      m.views.push(rudderStation.view);
    }
    executiveApron(scene,rotor);
  }
  function orient(){
    if(!model)return;
    const view=model.views[index];
    camera.position.fromArray(view.eye);
    release();
    const dir=new THREE.Vector3(...view.target).sub(camera.position).normalize();
    pitch=Math.asin(dir.y);
    yaw=Math.atan2(-dir.x,-dir.z);
    zoom=1;
    light.position.set(view.eye[0],view.eye[1]+.12,view.eye[2]-.07);
    eye.position.copy(camera.position);
    eye.intensity=pedalViews.has(index) ? .78 : .25;
  }
  async function openTrim(){
    if(!trimKey)return;
    if(!model){await open(0);if(!active)return;}
    if(model)await open(trimIndex);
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
        if(!request)request=readJson("models/interiors/"+id+".json?v=560.3")
          .then(m=>{build(m);model=m;});
        await request;
      }catch(e){
        console.error(e);request=null;
        hint.textContent=lang("載入失敗，請返回全機再試。","Return to the aircraft and try again.","読み込めません。機体に戻って再試行してください。");
        return;
      }
    }
    if(!active)return;
    if(model.refit548){
      if(inputs.tray)tableTarget=inputs.tray.target;
      if(inputs.overhead_bin&&cabinParts.bin)cabinParts.bin.to=inputs.overhead_bin.target;
    }
    index=Math.min(index,model.views.length-1);
    hint.hidden=true;nav.hidden=actions.hidden=reset.hidden=false;
    for(const [j,tab] of tabs.entries()){
      tab.hidden=j>=model.views.length;
      tab.setAttribute("aria-pressed",String(j===index));
    }
    const atWheel=tillerViews.has(index)||tillerViews.size>0&&/窗側設備|側桿與窗側台/.test(labels[index][0]);
    const atPedals=pedalViews.has(index);
    taxi.hidden=!(atWheel||atPedals);
    for(const key of ["steer","rudder"]){
      if(!sliders[key])continue;
      const row=sliders[key][0].parentNode;
      if(key==="steer"?atWheel:atPedals)taxi.insertBefore(row,centreSteering);
      else if(row.parentNode===taxi)lever.insertBefore(row,lever.querySelector("button"));
    }
    const pedestal=thrustUI&&/thrust|power|quadrant|pedestal|throttle|推力|動力|反推|go.around|復飛|重飛|TO.?GA|反槳/i.test(labels[index].join(" "));
    const closeup=model.deck555&&index>=model.focus555||model.deck550&&model.light&&index>=5&&!model.cabinViews.includes(index)||model.refit548&&/腳蹬|儀表|配平|起落架|螺旋槳煞車|螺旋槳狀態桿|螺旋槳變距/.test(labels[index][0]);
    const cabin=index>=5&&!pedestal&&!atWheel&&!closeup;
    // The exterior channel supplies the actual position, including actuator delay.
    // Keep it readable on phones with the slider tray closed.
    travelAxis=null;
    if(model.deck554 && index>=model.focus554 && index!==trimIndex || model.deck555 && index>=model.focus555){
      const name=labels[index][0];
      if(name.includes("配平"))travelAxis=name.includes("副翼")?"roll_trim":"trim";
      else if(name.includes("起落架"))travelAxis="gear";
      else if(model.deck555)travelAxis=name.includes("腳蹬")?"yaw":name.includes("油門")?"power":index===model.focus555?"ailerons":"collective";
      else if(name.includes("螺旋槳"))travelAxis="pitch";
    }
    if(thrustUI)thrustUI.rail.hidden=cabin||atWheel||atPedals||closeup;
    // Some rotorcraft have extra overhead, pedal or cyclic stations after
    // the rear views. Keep the controls accessible from those stations too.
    avionics.hidden=controls.hidden=!!model.gallery||cabin&&!custom;
    if(model.gallery){
      translations.find(([el])=>el===lamp)[1]=["展開剖面","Expand section","断面を開く"];
    }
    mfd.hidden=(cabin&&!custom)||!model.displays.some(p=>ga?gaHasSystems(p.kind):rotor?!["dial","standby","mcp"].includes(p.kind):p.kind==="eng"||p.kind==="nav");
    if(atWheel||atPedals||pedestal||(!ga&&(cabin||index===4||index===0)))lever.hidden=true;
    if(freight)doors.get("main_cargo").hidden=index<5||index===10||index>=11;
    fold.hidden=freight ? true : model.trayView!=null ? index!==model.trayView : custom||index!==7;
    for(const motion of Object.values(cabinParts))motion.button.hidden=index!==motion.view;
    trimBar.hidden=index!==trimIndex;
    if(index===trimIndex)lever.hidden=true;
    updateLabels();lights();orient();
    const url=new URL(location.href);
    if(airliner||custom)url.searchParams.delete("cabin");
    url.searchParams.delete("trimdeck");
    url.searchParams.set(urlKey,index+1);
    history.replaceState(null,"",url);
  }
  deck.addEventListener("cancel",()=>close());
  function close(){
    if(!active)return;
    release();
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
  const flapText=u=>flight.flaps?.degrees?Math.round(u*flight.flaps.degrees)+"°":Math.round(100*u)+"%";
  const limit=THREE.MathUtils.clamp;
  const fingers=new Map();
  const span=()=>{
    const [a,b]=fingers.values();
    return Math.max(12,Math.hypot(a.x-b.x,a.y-b.y));
  };
  const readout=make(deck,"div","ex-drag");
  readout.hidden=true;
  readout.setAttribute("aria-hidden","true");
  function grab(e){
    if(!model||!active)return null;
    const r=surface.getBoundingClientRect();
    ray.setFromCamera({x:2*(e.clientX-r.left)/r.width-1,y:1-2*(e.clientY-r.top)/r.height},camera);
    const hit=ray.intersectObjects(pool,false)[0];
    if(hit?.object.userData.action==="screen"){
      const nr=lit&&hit.object.userData.nr;
      const page=!lit||!custom||!mfd.hidden;
      if(!nr&&!page)return null;
      const initial=lit?system:null;
      return {action:"screen",x:1,y:0,nr,page,change(dx,dy){
        if(!page||Math.abs(dx)<32||Math.abs(dx)<Math.abs(dy))return;
        if(!lit)toggleAvionics();
        if(initial!==null&&initial===system)toggleSystem();
      }};
    }
    const stroke=CockpitDrag.start(hit,camera,r.width,r.height,getStroke);
    if(trimKey&&stroke?.action===trimKey)stroke.side=rudderStation.side(hit.point);
    return stroke;
  }
  function getStroke(key){
    if(quadrant&&key==="power")return [quadrant.status().lever,0,1];
    if(quadrant&&key==="reverse")return [quadrant.status().demand,0,1];
    if(quadrant&&key==="toga")return [0,0,1];
    if(key==="power")return [power(),0,1];
    if(key==="table"||key==="vent")return [tableTarget,0,1];
    if(key==="light")return [+lightOn,0,1];
    if(key==="display")return [+!lit,0,1];
    if(cabinParts[key])return [cabinParts[key].to,0,1];
    const ch=inputs[key];
    if(key==="steer"&&ch)return [ch.target*rightSign||0,-1,1,rightSign];
    return ch?[ch.target,ch.min??(cyclic[key]?-1:0),ch.max??1]:null;
  }
  function setStroke(key,value){
    if(key==="light"||key==="display"){
      if(key==="light")lightOn=value>=.5;
      else lit=value<.5;
      lights();
    }else if(key==="table"||key==="vent"||cabinParts[key]){
      moveFitting(key,value);
    }else if(key==="toga"){
      if(value>=.5&&!drag.pressed){drag.pressed=true;send("toga",1);}
    }else send(key,quadrant&&key==="power"?ThrustQuadrant.snap(quadrant.config.gates,value):value);
  }
  function describe(stroke){
    readout.hidden=!stroke;
    if(!stroke){surface.style.cursor="";return;}
    if(stroke.action==="screen"){
      surface.style.cursor=stroke.nr?(stroke.page?"move":"ns-resize"):"ew-resize";
      const nr=stroke.nr?"↕ NR "+Math.round(100*power())+"%":"";
      const pages=stroke.page?"↔ "+(!lit?avionics:mfd).textContent:"";
      readout.textContent=[nr,pages].filter(Boolean).join("   ");
      return;
    }
    function info(k){
      if(k==="toga")return quadrant.config.mode==="ga"?"GA":"TO/GA";
      if(k==="reverse")return "REV "+Math.round(getStroke(k)[0]*100)+"%";
      const label=sliders[k]?.[0].previousElementSibling||cabinParts[k]?.button||doors.get(k)||
        (k==="light"?lamp:k==="display"?avionics:fold);
      const v=getStroke(k)[0];
      const text=k==="display"||k==="light"?((k==="display"?!v:v)?"ON":"OFF"):k==="flaps"?flapText(v):Math.round(100*v)+"%";
      return label.textContent+" "+text;
    }
    const vertical=Math.abs(stroke.y)>Math.abs(stroke.x);
    surface.style.cursor=stroke.dual?"move":vertical?"ns-resize":"ew-resize";
    readout.textContent=stroke.dual?"↔ "+info(stroke.action)+"   ↕ "+info("elevators"):
      (vertical?"↕ ":"↔ ")+info(stroke.action);
  }
  function release(){
    drag=null;fingers.clear();turnWheel(null);describe(null);
  }
  let lastProbe=-Infinity;
  surface.onpointerleave=()=>{if(!drag)describe(null);};
  surface.onpointerdown=e=>{
    if(e.button!==0||fingers.size>=2)return;
    dismissIntro();
    turnWheel(null);
    surface.setPointerCapture(e.pointerId);
    const pos={x:e.clientX,y:e.clientY};
    fingers.set(e.pointerId,pos);
    drag=fingers.size===2 ? {dist:span(),zoom,moved:true} :
      {...pos,yaw,pitch,moved:false,stroke:grab(e)};
    describe(drag.stroke);
  };
  surface.onpointermove=e=>{
    if(!fingers.has(e.pointerId)){
      if(!drag&&e.pointerType==="mouse"&&e.timeStamp-lastProbe>70){
        lastProbe=e.timeStamp;describe(grab(e));
      }
      return;
    }
    fingers.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if(fingers.size===2){
      zoom=limit(drag.zoom*span()/drag.dist,.65,2.45);
      return;
    }
    const dx=e.clientX-drag.x,dy=e.clientY-drag.y;
    if(!drag.moved&&Math.hypot(dx,dy)>4){
      drag.moved=true;
      // Lock the gesture to one function of the instrument, or pan on the unused axis.
      if(drag.stroke?.action==="screen"){
        const vertical=Math.abs(dy)>Math.abs(dx);
        if(vertical&&drag.stroke.nr){
          const start=power(),r=surface.getBoundingClientRect();
          const travel=CockpitDrag.span(r.width,r.height);
          drag.stroke={action:"power",x:0,y:-1,change(x,y,set){set("power",limit(start-y/travel,0,1));}};
        }else if(vertical||!drag.stroke.page){
          drag.stroke=null;describe(null);
        }
      }
    }
    if(!drag.moved)return;
    if(drag.stroke){
      drag.stroke.change(dx,dy,setStroke);
      describe(drag.stroke);
      return;
    }
    yaw=drag.yaw+dx*.004/zoom;
    pitch=limit(drag.pitch+dy*.004/zoom,-1.54,1.54);
  };
  surface.onpointerup=surface.onpointercancel=surface.onlostpointercapture=e=>{
    if(!fingers.delete(e.pointerId))return;
    const action=drag.stroke?.action;
    const side=drag.stroke?.side;
    const tap=e.type==="pointerup"&&!drag.moved&&Math.hypot(e.clientX-drag.x,e.clientY-drag.y)<=4;
    drag=fingers.size ? {...fingers.values().next().value,yaw,pitch,moved:true} : null;
    describe(null);
    if(!tap||!model||!action)return;
    if(action==="rudder"&&pedalViews.has(index)){send("rudder",0);return;}
    if(action===trimKey){
      // Tap on the appropriate side of a spring-return switch for fine steps.
      if(side&&["selector","switch"].includes(trimKit.style))
        send(trimKey,limit(inputs[trimKey].target+.01*side,-1,1));
      return;
    }
    if(action==="steer")send("steer",0);
    if(action==="table"||action==="vent")toggleTable();
    if(cabinParts[action])togglePart(cabinParts[action]);
    if(action==="display")toggleAvionics();
    if(action==="light")toggleLight();
    if(action==="screen"){
      if(!lit)toggleAvionics();
      else if(!custom||!mfd.hidden)toggleSystem();
    }
    if(action==="power")send("power",getStroke("power")[0]>.1?0:.72);
    if(action==="toga")send("toga",1);
    if(action==="reverse")send("reverse",getStroke("reverse")[0]?0:1);
    if((action==="flaps"||action==="spoilers")&&flight[action])command(action,flight[action].target>.5?0:1);
    if(doors.has(action))toggleDoor(action);
    if(equipment.has(action))send(action,inputs[action].target>.5?0:1);
    if(action==="collective")send(action,inputs[action].target>.5?0:.78);
    if((ga||model.refit548||model.deck550||model.deck555)&&["gear","mast","pitch","mixture","propbrake"].includes(action))send(action,inputs[action].target>.5?0:1);
    if(["ailerons","yaw","rudder","trim","pitchtrim","rolltrim","roll_trim","ail_trim"].includes(action)){
      const value=inputs[action].target;
      send(action,value>.4?-.65:value<-.4?0:.65);
    }
  };
  const turnWheel=CockpitDrag.steeringWheel(grab,(delta,key)=>{
    send(key,limit(getStroke(key)[0]+delta,-1,1));
  });
  surface.addEventListener("wheel",e=>{
    e.preventDefault();
    if(drag)return;
    if((inputs.steer&&tillerViews.size||inputs.rudder||inputs.yaw)&&turnWheel(e)){
      describe(null);
      return;
    }
    zoom=limit(zoom*Math.exp(-limit(e.deltaY,-100,100)*.0014),.65,2.45);
  },{passive:false});
  function draw(dt,shaft){
    if(!active||!model)return false;
    if(pitchMonitor)pitchMonitor(model.deck555 && (index===model.focus555 || index===model.focus555+1) ? shaft : null);
    if(rudderStation)rudderStation.update(inputs[trimKey].now,dt,drag?.stroke?.action===trimKey);
    const view=model.views[index];
    const aspect=innerWidth/innerHeight;
    camera.rotation.set(pitch,yaw,0,"YXZ");
    // Keep the full swept pair in frame on narrow screens. A normal
    // cockpit view has much more distance to the nearest control.
    const halfWidth=pedalViews.has(index)&&!custom ? (model.deck==="diamond"?1.43:.93) : 0;
    const fov=Math.max(Math.min(99,view.fov+(aspect<1?21:0)),
      Math.min(152,2*Math.atan(halfWidth/aspect)*180/Math.PI));
    if(camera.fov!==fov||camera.aspect!==aspect||camera.zoom!==zoom){
      camera.fov=fov;camera.aspect=aspect;camera.zoom=zoom;camera.updateProjectionMatrix();
    }
    table+=(tableTarget-table)*(1-Math.exp(-7*dt));
    if(Math.abs(tableTarget-table)<.0005)table=tableTarget;
    const state={table,vent:table,flaps:0,spoilers:0,power:power(),display:lit?0:1,light:lightOn?1:0};
    if(custom||freight){
      for(const axis of Object.values(cyclic)){
        axis.now+=(axis.target-axis.now)*(1-Math.exp(-9*dt));
        if(Math.abs(axis.target-axis.now)<.0005)axis.now=axis.target;
      }
      for(const [key,el] of doors){
        state[key]=inputs[key].now;
        const open=String(inputs[key].target>.5);
        if(el.getAttribute("aria-pressed")!==open)el.setAttribute("aria-pressed",open);
      }
    }
    if(quadrant){
      state.thrust=quadrant.status();
      state.toga=state.thrust.toga;
      state.reverse=state.thrust.reverse;
      state.bladeAngle=thrustUI.update(state.thrust);
    }
    for(const [ch,[bar,out]] of Object.entries(sliders)){
      const target=ch==="power"?(state.thrust?.lever??state.power):inputs[ch].target;
      if(ch!=="power")state[ch]=inputs[ch].now;
      const sign=ch==="steer"?rightSign:1;
      const value=Math.round((ch==="power"?target:state[ch])*100*sign);
      const reading=ch==="flaps"?flapText(state.flaps):value+"%";
      if(ch==="flaps")state.flapReading=reading;
      if(out.value!==reading)out.value=reading;
      const desired=Math.round(target*100*sign);
      if(bar.valueAsNumber!==desired)bar.value=desired;
      const commanded=ch==="flaps"?flapText(target):
        ch==="gear"&&desired===100?lang("起落架收起","Gear up","脚上げ"):
        ch==="gear"&&desired===0?lang("起落架放下","Gear down","脚下げ"):desired+"%";
      if(bar.getAttribute("aria-valuetext")!==commanded)bar.setAttribute("aria-valuetext",commanded);
    }
    if(travelAxis && Number.isFinite(state[travelAxis])){
      const value=Math.round(state[travelAxis]*100);
      const position=travelAxis==="gear" && value===0 ? lang("放下","Down","脚下げ") :
        travelAxis==="gear" && value===100 ? lang("收起","Up","脚上げ") :
        ((value>0 && inputs[travelAxis].min<0)?"+":"")+value+"%";
      const message=lang(...labels[index])+" · "+(travelAxis==="ailerons" ?
        "↔ "+position+"  ↕ "+Math.round(state.elevators*100)+"%" : position);
      if(caption.textContent!==message)caption.textContent=message;
    }
    // Sliders show pilot commands. Yokes and displays follow the resulting
    // control position, including the spring bias on the PC-12 PRO.
    if(id==="pc12pro")state.ailerons=FlightControls.rollTravel(id,inputs.ailerons.now,inputs.rudder.now);
    for(const [channel,motion] of Object.entries(cabinParts)){
      motion.now+=(motion.to-motion.now)*(1-Math.exp(-6*dt));
      if(Math.abs(motion.now-motion.to)<.0005)motion.now=motion.to;
      state[channel]=motion.now;
      if(motion.glass)motion.glass.opacity=.06+.914*motion.now;
    }
    for(const {node,joint,axis} of rig.values()){
      const arm=state.thrust&&joint.channel==="power"&&!/needle|tape bugs/i.test(joint.id);
      const aft=model.thrust?.aft||0;
      const u=arm?state.thrust.lever-aft*Math.max(0,(state.reverse-.18)/.82):state[joint.channel];
      if(custom)poseRotorJoint(node,joint,axis,state,pitchAxis,u);
      else{
        node.quaternion.setFromAxisAngle(axis,u*joint.angle);
        if(joint.pitch)node.rotation.x=state.elevators*joint.pitch;
        if(joint.slide){
          const v=joint.channel==="ailerons"?state.elevators:u;
          for(let j=0;j<3;j++)node.position.setComponent(j,joint.pv[j]+v*joint.slide[j]);
        }
      }
      if(joint.parent&&joint.slide)node.position.sub(rig.get(joint.parent).rest);
    }
    for(const {mesh,down} of legLights){
      mesh.visible=lit&&(down?state.gear<.001:state.gear>=.001&&state.gear<.999);
    }
    if(index<5||model.light||custom||model.refit548||thrustUI&&!thrustUI.rail.hidden)for(const p of panels)p.update(state,system,lit,flight.gear?.now??0);
    renderer.render(scene,camera);
    return true;
  }
  // Plan view, nose up. Sample the actual exterior blade quaternions after
  // saturation. Bars are percentages of each blade's modelled pitch travel.
  function bladeMonitor(canvas){
    canvas.hidden=true;
    canvas.width=336;
    canvas.height=180;
    canvas.setAttribute("role","img");
    const ctx=canvas.getContext("2d");
    ctx.scale(2,2);
    const p=new THREE.Vector3();
    let last=0,blades;
    return shaft=>{
      if(!shaft){canvas.hidden=true;return;}
      const t=performance.now();
      if(!canvas.hidden && t-last<33)return;
      last=t;
      canvas.hidden=false;
      blades??=shaft.pivot.children.filter(b=>b.userData.channel==="collective");
      const title=lang("槳距行程","PITCH TRAVEL","ピッチ量");
      if(canvas.getAttribute("aria-label")!==title)canvas.setAttribute("aria-label",title);
      ctx.clearRect(0,0,168,90);
      ctx.fillStyle="#cde9ff";
      ctx.textAlign="left";
      ctx.font="bold 10px system-ui";
      ctx.fillText(title,82,15);
      ctx.font="bold 10px monospace";
      ctx.beginPath();
      ctx.arc(40,46,30,0,Math.PI*2);
      ctx.strokeStyle="#567694";
      ctx.lineWidth=1;
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(36,11);ctx.lineTo(40,5);ctx.lineTo(44,11);ctx.fill();
      const spacing=64/blades.length;
      for(let i=0;i<blades.length;i++){
        const blade=blades[i],q=blade.quaternion,{axis,angle}=blade.userData;
        const fraction=limit(2*Math.atan2(axis.dot(q),q.w)/angle,0,1);
        p.copy(axis).applyQuaternion(shaft.pivot.quaternion);
        const color=i?"#9ddaff":"#ffd079";
        const x=40+24*p.z,y=46-24*p.x;
        ctx.beginPath();
        ctx.moveTo(40,46);ctx.lineTo(x,y);
        ctx.lineWidth=2+fraction*4;
        ctx.strokeStyle=color;
        ctx.stroke();
        ctx.fillStyle=color;
        ctx.textAlign="center";
        ctx.fillText(i+1,40+32*p.z,49-32*p.x);
        const h=20+spacing*(i+.5);
        ctx.fillText(i+1,86,h+3);
        ctx.fillStyle="#39526b";ctx.fillRect(95,h-2,36,4);
        ctx.fillStyle=color;ctx.fillRect(95,h-2,36*fraction,4);
        ctx.textAlign="right";ctx.fillText(Math.round(fraction*100)+"%",161,h+3);
      }
    };
  }
  function resetCyclic(){
    // Includes independent cockpit-only mixture controls on piston aircraft.
    for(const axis of Object.values(cyclic))axis.target=axis.now=0;
  }
  return {open,openTrim,draw,resetCyclic,get mainStick(){return rotor&&model?cyclic:null;},stepThrust:dt=>quadrant?.tick(dt),syncThrust:()=>quadrant?.sync(),get active(){return active;}};
}


// Rotation about one unit hinge, in the same order as the Blender rig.
// The pitch axis stays in cockpit coordinates when the cyclic is rolled.
function poseRotorJoint(node,joint,axis,state,pitchAxis,travel=state[joint.channel]){
  node.quaternion.setFromAxisAngle(axis,travel*joint.angle);
  if(joint.pitch)node.rotateOnWorldAxis(pitchAxis,state.elevators*joint.pitch+(joint.trimBias||0)*(state.trim||0));
  // A travelling hoist carries the moving cable and the rigid hook block.
  if(joint.bridgeZ){
    node.position.z=joint.pv[2]+joint.bridgeZ*state.crane;
    node.position.y=joint.pv[1]-(joint.drop||0)*travel;
    if(joint.payout)node.scale.y=1+joint.payout*travel;
  }
  if(joint.slide){
    const u=joint.channel==="ailerons"?state.elevators:travel;
    for(let i=0;i<3;i++)node.position.setComponent(i,joint.pv[i]+u*joint.slide[i]);
  }
}

function executiveScreen(panel,model) {
  const surface=document.createElement("canvas"),ctx=surface.getContext("2d");
  const piper=/^pa(?:Gear|Unsafe|Radio|Dial|Scale|Plate)$/.test(panel.kind);
  const W=surface.width=panel.kind==="mcp"?1280:panel.kind==="paGear"?64:piper?384:480;
  const H=surface.height=Math.round(W*panel.h/panel.w);
  const map=new THREE.CanvasTexture(surface);
  // Small, high-density helicopter displays are often viewed obliquely.
  if(model.rotor||model.ga||model.archive){
    map.minFilter=THREE.LinearMipmapLinearFilter;
    map.generateMipmaps=true;
  }else{
    map.minFilter=THREE.LinearFilter;map.generateMipmaps=false;
  }
  const face=/^(dial|attitude|hsi|engine[1-6]|paDial|paGear)$/.test(panel.kind)?new THREE.CircleGeometry(panel.w/2,64).scale(1,panel.h/panel.w,1)
                                :new THREE.PlaneGeometry(panel.w,panel.h);
  const plane=new THREE.Mesh(face,new THREE.MeshBasicMaterial({map}));
  plane.position.fromArray(panel.centre);
  const white="#e2f6ff",green="#4be9aa",aqua="#61cbfc",pink="#ff71ed",black="#061120";
  function fill(c,x,y,w,h){ctx.fillStyle=c;ctx.fillRect(x,y,w,h);}
  function text(s,x,y,c=white,size=18){
    ctx.font="bold "+size+"px monospace";ctx.textAlign="center";ctx.fillStyle=c;ctx.fillText(s,x,y);
  }
  function arc(x,y,r,c,from=0,to=2*Math.PI,width=2){
    ctx.strokeStyle=c;ctx.lineWidth=width;ctx.beginPath();ctx.arc(x,y,r,from,to);ctx.stroke();
  }
  // Helicopter ground artwork. Show measured control travel and selected
  // rotor %, never infer torque, airspeed or a flight attitude from a lever.
  const helionix=model.rotor&&model.suite.includes("Helionix");
  const garmin=model.rotor&&/Garmin|G[1-5][0-9]+H/.test(model.suite);
  const hasAux=model.rotor&&model.displays.some(d=>["sys","eng","nav","touch","keys"].includes(d.kind));
  function helicopter(kind,systems,nr,roll,pitch,collective,pedal){
    const amber="#ffd35c",slate="#416078";
    if(kind==="dial"){
      const r=219;
      ctx.save();ctx.translate(240,H/2);ctx.scale(1,H/480);
      arc(0,0,r,"#454c50",0,Math.PI*2,8);
      for(let i=0;i<=55;i++){
        const a=2.28+i*.089,c=Math.cos(a),s=Math.sin(a);
        ctx.save();ctx.rotate(a);
        fill(white,i%5?190:170,-2,i%5?17:37,i%5?3:6);
        ctx.restore();
        if(i%5===0)text(2*i,139*c,139*s+9,white,26);
      }
      text("ROTOR",0,90,white,28);text("%",0,124,white,28);
      ctx.rotate(2.28+nr*.0445);fill(white,-52,-6,237,12);
      fill(amber,135,-6,55,12);arc(0,0,16,"#787c85",0,Math.PI*2,18);
      ctx.restore();return;
    }
    if(kind==="mcp"||H<115){
      text("NR  "+nr+"%    COL  "+collective+"%",W/2,H*.68,green,Math.min(H*.53,W/17));return;
    }
    // Scale vector artwork to fit portrait, landscape and square screens.
    ctx.save();
    ctx.scale(1,H/380);
    function bar(x,y,width,label,value,unipolar=false){
      text(label,x+width/2,y-17,white,20);
      fill(slate,x,y,width,5);
      for(let i=0;i<5;i++)fill(white,x+i*width/4-1,y-5,2,14);
      fill(green,x+width*(unipolar?value/100:.5+value/200)-5,y-9,10,24);
    }
    function compass(cx,cy,r){
      ctx.save();ctx.translate(cx,cy);ctx.scale(r/100,r/100);
      arc(0,0,96,white,0,Math.PI*2,1.8);
      for(let i=0;i<36;i++){
        ctx.save();ctx.rotate(i*Math.PI/18);fill(white,-1,-97,2,i%3?6:10);ctx.restore();
      }
      for(const [x,y,t] of [[0,-68,"N"],[0,81,"S"],[-74,7,"W"],[74,7,"E"]])text(t,x,y,white,18);
      fill(pink,-2,-57,4,112);fill(green,-25,-2,50,5);fill(green,-3,-19,6,40);
      ctx.restore();
    }
    if((kind==="keys"||kind==="touch")&&!systems){
      const cols=kind==="keys"?4:3,rows=kind==="keys"?4:2;
      const w=462/cols,h=321/rows;
      text("GND     /     DEMO",240,39,aqua,28);
      for(let j=0;j<rows;j++)for(let i=0;i<cols;i++){
        const x=9+i*w,y=51+j*h;
        fill("#173950",x,y,w-6,h-6);
        text(kind==="keys"?"1234567890.-NSEW"[j*cols+i]:
          ["COM","NAV","MAP","FPL","SYS","AUX"][j*cols+i],x+w*.48,y+h*.55,white,33);
      }
      ctx.restore();return;
    }
    if(kind==="standby"||(kind==="pfd"&&(!systems||hasAux))){
      ctx.save();
      const main=kind!=="standby";
      if(main&&garmin)ctx.translate(60,9);
      if(main)ctx.scale(garmin ? .86 : 1,helionix ? .65 : garmin ? .81 : .88);
      fill(helionix?"#098ac5":"#1064a0",0,0,480,161);
      fill(helionix?"#3d983f":"#855131",0,161,480,147);
      for(let i=-5;i<=5;i++){
        const w=!i?390:i%2?46:100,y=161+i*21;
        fill(white,240-w/2,y,w,2);
        if(i&&!(i%2))text(Math.abs(i*5),171,y+5,white,15);
      }
      arc(240,161,135,white,3.83,5.59);
      for(let i=-4;i<=4;i++){
        ctx.save();ctx.translate(240,161);ctx.rotate(i*.17);fill(white,-2,-148,4,i%2?8:14);ctx.restore();
      }
      for(const x of [12,389]){
        fill("#02192dda",x,22,79,272);
        for(let i=-4;i<=4;i++)text(x<240?Math.max(0,-i*10):100-20*i,x+40,167+30*i,white,16);
        fill(black,x,146,79,33);text(x<240?"0":"100",x+40,171,green,24);
      }
      for(const x of [137,276])fill(amber,x,158,67,7);
      fill(amber,235,156,10,10);
      if(kind!=="standby"){
        // A crosshair follows cyclic input while parked, not a moving horizon.
        const x=240+roll*.83,y=161+pitch*.81;
        fill(pink,x-18,y-2,36,4);fill(pink,x-2,y-18,4,36);
      }
      ctx.restore();
      if(main&&helionix){
        fill("#23572f",0,201,480,141);
        compass(240,271,68);
        fill(black,0,343,480,37);
        text("FND",47,368,aqua,22);text("NR "+nr+"%",240,368,white,23);text("GND",423,368,green,22);
      }else if(main&&garmin){
        fill("#011522",0,0,61,380);
        text("NR",31,35,white,22);text(nr,31,67,green,23);
        fill(slate,28,86,6,211);fill(green,16,291-nr*2.08,30,7);
        for(let j=0;j<=10;j++)fill(white,36,88+j*20.7,j%5?5:11,2);
        text("%",31,331,aqua,21);
        compass(266,284,84);
        text("GND",118,342,white,22);text("1013",421,342,aqua,20);
      }else{
        if(main)compass(240,300,72);
        text("GND",53,349,green,23);text("NR "+nr+"%",139,349,white,18);text("1013",427,349,aqua,22);
      }
    }else if(kind==="nav"&&!systems){
      for(const r of [62,127,192])arc(240,207,r,slate,0,Math.PI*2,1);
      for(let i=0;i<36;i++){
        ctx.save();ctx.translate(240,207);ctx.rotate(i*Math.PI/18);fill(white,-1,-185,2,i%3?7:13);ctx.restore();
      }
      text("MAP",45,28,aqua);text("N",240,52,white,22);text("DEMO",428,28,green);
      ctx.beginPath();ctx.moveTo(240,207);ctx.lineTo(323,136);ctx.lineTo(286,75);
      ctx.strokeStyle=pink;ctx.lineWidth=3;ctx.stroke();
      for(const [x,y] of [[323,136],[286,75]]){
        arc(x,y,18,green);fill(black,x-10,y-12,20,23);text("H",x,y+8,green,22);
      }
      fill(white,219,205,42,4);fill(white,238,191,4,38);
      text("GS  0",48,355,white);text("H1",430,355,aqua);
    }else if((kind==="sys")!==systems){
      text("CONTROLS",240,36,aqua,22);
      arc(133,171,93,slate);fill(white,38,170,190,2);fill(white,132,76,2,190);
      arc(133+roll*.81,171+pitch*.81,8,pink,0,Math.PI*2,6);
      text("CYCLIC",133,296,white,20);
      bar(279,136,166,"COL "+collective+"%",collective,true);
      bar(279,228,166,"PED "+pedal+"%",pedal);
      text("NR  "+nr+"%",241,346,green,27);
    }else{
      text(helionix?"VMS   /   DEMO":"ROTOR  /  DEMO",240,37,aqua,24);
      for(const [x,tag,v,color] of [[128,"NR",nr,green],[352,"COL",collective,aqua]]){
        arc(x,162,84,white,2.43,7.0);
        arc(x,162,75,color,2.43,2.43+v*.0457,10);
        text(v+"%",x,172,color,32);text(tag,x,221,white,21);
      }
      bar(80,331,320,"PEDALS",pedal);
    }
    ctx.restore();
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
  const gaDisplay=model.ga||model.archive?createGADisplay(ctx,model,panel):null;
  const combined=panel.kind==="nav"&&!model.displays.some(d=>d.kind==="eng");
  // Changing RPM need not upload fresh textures for standby instruments,
  // the keypad, or a dedicated navigation / primary flight display.
  const showsPower=!!(model.rotor||gaDisplay||combined||panel.kind==="eng");
  let cache="";
  function update(state,systems,on,gear){
    if(piper){
      // These are printed faces and lamps, not a bank of EFIS screens.
      // Upload only when their own light state changes. Mechanical gauges
      // and wheel warning lights are independent of the avionics switch.
      const phase=gear<=.0005?"down":gear>=.9995?"up":"transit";
      const key=panel.kind==="paRadio"?String(on):
        panel.kind==="paGear"||panel.kind==="paUnsafe"?phase:"printed";
      if(cache===key)return;
      cache=key;
      gaDisplay.drawPiper(phase,on);
      map.needsUpdate=true;
      return;
    }
    const throttle=Math.round(100*state.power),roll=Math.round(100*state.ailerons);
    const flap=Math.round(100*state.flaps),spoiler=Math.round(100*state.spoilers);
    const pitch=Math.round(100*state.elevators);
    const refitPanel=model.deck551||model.deck552||model.deck553||model.deck554;
    const collective=Math.round(100*(state.collective||0)),pedal=Math.round(100*((refitPanel?state.rudder:state.yaw)||0));
    const trimValue=refitPanel?Math.round(100*(state.pitchtrim??state.trim??0)):0;
    const thr=state.thrust;
    const key=[combined?state.bladeAngle:null,thr?.annunciation,thr?.locked,thr?.travel>0,thr?.phase,showsPower?throttle:0,roll,pitch,flap,spoiler,collective,pedal,trimValue,systems,on,Math.round(gear*100),gaDisplay?.key(state)].join(",");
    if(cache===key)return;
    cache=key;
    fill(on?black:"#06090d",0,0,W,H);
    if(on){
      const kind=panel.kind;
      if(gaDisplay){
        gaDisplay.draw(state,systems);
      }else if(model.rotor){
        helicopter(kind,systems,throttle,roll,pitch,collective,pedal);
      }else if(kind==="mcp"){
        for(const [i,s] of ["SPD  ---","HDG  230","ALT  05000", "VS    0000"].entries())
          text(s,161+i*317,H*.76,green,Math.min(H*.71,38));
      }else if(kind==="standby"){
        fill("#1271b6",52,H*.06,376,H*.434);fill("#995132",52,H*.494,376,H*.42);
        fill(white,52,H*.494,376,5);
        for(let j=-3;j<=3;j++)fill(white,200,H*.49+j*H*.105,80,4);
        fill("#ffbf00",95,H*.48,115,10);fill("#ffbf00",270,H*.48,115,10);
        text("1013",240,H*.98,aqua,22);
      }else if(kind==="pfd"&&(model.id.startsWith("dc10")||["a300b2","a300b4"].includes(model.id))){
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
          const groups=[[240,.23],[105,.48],[375,.48]];
          if(model.gearGroups551===4)groups.push([240,.51]);
          if(model.gearGroups551===5)groups.push([190,.54],[290,.54]);
          for(const [x,y] of groups){
            fill(white,x-23,H*y,46,3);
            fill(green,x-2,H*y,4,H*.18*(1-gear));
            if(gear<.99)for(const dx of [-9,9])fill(green,x+dx-5,H*(y+.18*(1-gear))-3,10,H*.07);
          }
          text(gear<.01?"DOWN":gear>.99?"UP":"TRANSIT",240,H*.87,green,24);
        }else{
          const bars=[["AIL L",-roll],["AIL R",roll],["ELEV",pitch],["FLAP",flap]];
          if(refitPanel)bars.push(["RUD",pedal],["TRIM",trimValue]);
          for(const [i,[tag,value]] of bars.entries()){
            const y=H*(refitPanel ? .20+i*.135 : .25+i*.19);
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
          if(state.bladeAngle!=null){
            text("BLADE",59,232,aqua,17);
            text(state.bladeAngle+"°",59,260,thr.travel>0?"#ffbe4a":green,22);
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
            const enabled=model.id==="a380"?i===1||i===2:
              model.id==="f8x"||model.id==="f900lx"?i===1:true;
            const reversing=thr&&thr.travel>0;
            const rpm=reversing&&!enabled?Math.min(18,throttle):throttle;
            arc(x,y,56*size,white,2.4,6.82);arc(x,y,50*size,green,2.4,2.4+rpm*.044,9*size);
            text(rpm+"%",x,y+9*size,green,25*size);
            const annunciator=reversing&&enabled;
            text(annunciator?"REV "+(i+1):"ENG "+(i+1),x,y+43*size,
                 annunciator?(thr.locked?green:"#ffbe4a"):white,16*size);
          }
        }else{
          text("AIL "+roll+"%    ELEV "+pitch+"%",240,H*.265);fill(white,98,H*.368,284,2);fill(green,235+roll*1.38,H*.335,10,H*.072);
          if(refitPanel)text("RUD "+pedal+"%   TRIM "+trimValue+"%",240,H*.466,white,19);
          text(model.gear===false?"FIXED GEAR":gear<.01?"GEAR  "+"DN  ".repeat(model.gearGroups551||3).trim():gear>.99?"GEAR   UP":"GEAR   TRANSIT",240,H*.565,green,21);
        }
        text("FLAP   "+(state.flapReading??flap+"%"),130,H*.78,green,21);text(model.light||!showSpoilers?"PWR   "+throttle+"%":"SPLR   "+spoiler+"%",353,H*.78,green,21);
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
    if(on&&thr?.annunciation&&["pfd","eng","sys","engine1","engine2","engine3","engine4"].includes(panel.kind)){
      const disc=panel.kind.startsWith("engine")||model.id.startsWith("dc10")||["a300b2","a300b4"].includes(model.id);
      const w=disc?142:144,h=Math.min(27,H*.105);
      const x=panel.kind==="eng"&&!disc?W-76:240,y=disc?H*.24:h*.54;
      fill("#061724",x-w/2,y-h/2,w,h);
      const caption=model.id==="concorde"&&thr.gate==="MAX FWD"&&!thr.phase?"GO-AROUND":
        thr.locked&&model.id==="a380"?"REV 2/3":
        thr.locked&&["f8x","f900lx"].includes(model.id)?"REV 2":thr.annunciation;
      text(caption,x,y+h*.28,thr.phase&&!thr.locked?"#ffbe4a":green,Math.min(h*.81,w/(caption.length*.66)));
    }
    map.needsUpdate=true;
  }
  return {plane,update};
}

// Simple apron in front of the open windscreen, independent of the outer
// camera and the real-time departure simulation.
function executiveApron(scene,rotor){
  scene.background=new THREE.Color(0x89c8ed);
  scene.fog=new THREE.Fog(0xcfe0e7,28,232);
  const block=new THREE.BoxGeometry();
  const colors=new Map(),batches=new Map();
  function box(x,y,z,w,h,d,color){
    if(!colors.has(color))colors.set(color,new THREE.MeshLambertMaterial({color}));
    if(rotor){
      if(!batches.has(color))batches.set(color,[]);
      batches.get(color).push(new THREE.Matrix4().makeScale(w,h,d).setPosition(x,y,z));
      return;
    }
    const mesh=new THREE.Mesh(block,colors.get(color));
    mesh.position.set(x,y,z);mesh.scale.set(w,h,d);scene.add(mesh);
  }
  box(0,-1.82,-55,460,.06,310,0x59785f);
  box(0,-1.72,-4,180,.06,135,0x909ba1);
  if(rotor){
    // An independent display apron. Leave the horizon visible through chin windows.
    box(0,-.86,0,82,.22,65,0x727f82);
    // Three-dimensional apron furniture at eye level: hangar doors, window
    // mullions and the operations tower are also visible from the rear seats.
    for(const side of [-1,1]){
      for(let i=-4;i<=4;i++){
        const x=side*46.37,z=3+7*i;
        box(x,1.42,z,1.1,4.37,6.8,0x526978);
        for(const h of [.68,1.75,2.82])box(x-side*.59,h,z,.09,.046,6.8,0x97a9b0);
        for(let j=-2;j<=2;j++)box(x-side*.57,2.33,z+j*1.25,.09,.51,1.12,0x213e53);
      }
      for(let i=-2;i<=2;i++){
        box(side*24,-.688,12+i*2.65,1,.11,2,0x505e63);
        box(side*24,-.623,12+i*2.65,.11,.02,2,0xffdc64);
      }
      for(let i=-3;i<=3;i++){
        const x=i*5.6;
        box(x,.83,side*46,5.58,4.91,8.1,0xc4cfd3);
        box(x,2.16,side*41.89,5.34,1.04,.19,0x3a5664);
        box(x,3.37,side*46,5.65,.28,8.45,0x496781);
      }
    }
    box(-12,.57,-13,.072,2.6,.072,0xe1e0d8);
    for(let i=0;i<6;i++){
      const cloth=new THREE.CylinderGeometry(.155-i*.016,.139-i*.016,.19,24,1,true);
      const sock=new THREE.Mesh(cloth,new THREE.MeshLambertMaterial({color:i%2?0xf7f3ed:0xed6228,side:THREE.DoubleSide}));
      sock.rotation.z=-Math.PI/2+.22;
      sock.position.set(-12-i*.184,1.87-i*.041,-13);scene.add(sock);
    }
    const marking=new THREE.MeshBasicMaterial({color:0xffdc64});
    const ring=new THREE.RingGeometry(5.97,6.22,80);
    for(const [x,z] of [[0,0],[18,-10],[-18,-10]]){
      const pad=new THREE.Mesh(ring,marking);
      pad.rotation.x=-Math.PI/2;pad.position.set(x,-.737,z);scene.add(pad);
      for(const dx of [-1.25,1.25])box(x+dx,-.74,z,.47,.015,4.7,0xf4f4ee);
      box(x,-.74,z,2.06,.015,.48,0xf4f4ee);
      for(let i=0;i<12;i++){
        const a=i*Math.PI/6;
        box(x+7.6*Math.sin(a),-.71,z+7.6*Math.cos(a),.17,.1,.17,0x80e3bb);
      }
    }
  }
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
  for(const [color,placements] of batches){
    const group=new THREE.InstancedMesh(block,colors.get(color),placements.length);
    placements.forEach((matrix,i)=>group.setMatrixAt(i,matrix));
    group.frustumCulled=false;scene.add(group);
  }
}
