"use strict";
/* ═══════════════════════════════════════════════
   機場 3D 地球檢視 — 惰性載入（首次切到地圖模式才拉 Three.js CDN
   與初始化場景），球體貼衛星影像貼圖（assets/earth_daymap.jpg），
   標示目前篩選結果的機場點位（收藏用琥珀色），點擊開詳情面板並飛向
   該點位。拉近到夠近、光點會擠在一起時，改用「小錨點＋牽引線＋大頭針
   ＋代號」的 2D 版面配置分開顯示（svgLabels），避免重疊到點不到。
   沿用 viewer.js 的拖曳旋轉／滾輪縮放／自動旋轉／重置視角手感。
   ═══════════════════════════════════════════════ */
const AptGlobe = (() => {
  let ready = false, loading = null;
  let scene, camera, renderer, canvas, svgLabels, raf = 0;
  const DEF_THETA = 0.6, DEF_PHI = 1.2, DEF_RADIUS = 3.2;
  let theta = DEF_THETA, phi = DEF_PHI, radius = DEF_RADIUS;
  const RAD_MIN = 1.15, RAD_MAX = 6;
  let autoRotate = true;
  let flying = null;       // { fromTheta,fromPhi,fromRadius, toTheta,toPhi,toRadius, start, dur }
  let markers = [];        // { mesh, id, lat, lon, code, fav }
  let markerGroup;
  let routeGroup;          // 航線弧線（供航空公司頁「航線地圖」使用）
  let routeAnim = [];      // 2026-12 L2：正在畫出來的弧線 { line, plane, pts, t0, dur }
  let onPick = null;       // (id) => void
  let onRotateChange = null;   // (isAutoRotating) => void

  // 標籤模式：夠近、畫面上的候選點數量夠少時，才切換成牽引線版面
  const LABEL_MAX_RADIUS = 2.0, LABEL_MAX_COUNT = 45, LABEL_MIN_DIST = 46, LEADER_LEN = 32;
  const SPRITE_BASE = 0.065;   // 飛機圖示標記的基準世界尺寸（半徑 1 的球體上）
  let labelPositions = new Map();   // id → { sx, sy }（螢幕座標，label 模式啟用時才有效）
  let labelFrame = 0;

  // 飛到某機場時貼一小塊真實衛星圖磚在該處球面上（沿用機場衛星縮圖同一套
  // Esri World Imagery 圖磚服務），球體本身的貼圖解析度有上限，這塊局部
  // 高解析貼片讓「飛近後看得到地面細節」這件事真的成立，不是整顆球都無限
  // 清晰（那需要完整的多層級圖磚金字塔，超出這裡合理的實作規模）。
  const TILE_ZOOM = 15, TILE_RADIUS = 1;   // 3×3 圖磚
  let groundPatch = null, patchReqId = 0;

  function tileXY(lon, lat, z){
    const n = 2 ** z;
    const x = Math.floor((lon + 180) / 360 * n);
    const latRad = lat * Math.PI / 180;
    const y = Math.floor((1 - Math.log(Math.tan(latRad) + 1 / Math.cos(latRad)) / Math.PI) / 2 * n);
    return { x: ((x % n) + n) % n, y: Math.max(0, Math.min(n - 1, y)) };
  }
  function tileURL(z, x, y){
    return `https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/${z}/${y}/${x}`;
  }

  function disposePatch(){
    if (!groundPatch) return;
    scene.remove(groundPatch);
    groundPatch.geometry.dispose();
    groundPatch.material.map.dispose();
    groundPatch.material.dispose();
    groundPatch = null;
  }
  function clearGroundPatch(){
    patchReqId++;   // 讓還在下載中的舊請求作廢，回來時不會又把貼片加回去
    disposePatch();
  }

  async function showGroundPatch(lat, lon){
    const myReq = ++patchReqId;
    const { x: cx, y: cy } = tileXY(lon, lat, TILE_ZOOM);
    const span = TILE_RADIUS * 2 + 1;
    const tileCanvas = document.createElement("canvas");
    tileCanvas.width = tileCanvas.height = 256 * span;
    const ctx = tileCanvas.getContext("2d");
    const loads = [];
    for (let dy = -TILE_RADIUS; dy <= TILE_RADIUS; dy++){
      for (let dx = -TILE_RADIUS; dx <= TILE_RADIUS; dx++){
        const img = new Image();
        img.crossOrigin = "anonymous";
        const px = (dx + TILE_RADIUS) * 256, py = (dy + TILE_RADIUS) * 256;
        loads.push(new Promise(resolve => {
          img.onload = () => { ctx.drawImage(img, px, py, 256, 256); resolve(); };
          img.onerror = resolve;
          img.src = tileURL(TILE_ZOOM, cx + dx, cy + dy);
        }));
      }
    }
    await Promise.all(loads);
    if (myReq !== patchReqId || !scene) return;   // 期間又飛到別的機場或被取消，這批已經過期

    disposePatch();
    const tex = new THREE.CanvasTexture(tileCanvas);
    tex.encoding = THREE.sRGBEncoding;
    const geo = new THREE.PlaneGeometry(0.1, 0.1);
    // side: DoubleSide 是保險——lookAt() 理論上會讓貼圖正面朝外，但方向算
    // 錯或轉一圈的話單面材質會直接被背面剔除、整塊貼片憑空消失且不報錯，
    // 排查很麻煩，雙面材質從根本排除這整類問題。
    const mat = new THREE.MeshBasicMaterial({ map: tex, side: THREE.DoubleSide });
    groundPatch = new THREE.Mesh(geo, mat);
    groundPatch.position.copy(latLonToVec3(lat, lon, 1.01));
    groundPatch.lookAt(0, 0, 0);   // -Z 朝向球心，貼圖正面（+Z）自然朝外
    scene.add(groundPatch);
  }

  function themeColor(varName, fallback){
    const v = getComputedStyle(document.documentElement).getPropertyValue(varName).trim();
    return v || fallback;
  }

  // 標記點圖案：用飛機剪影取代原本的純色圓點，並依機場分類（跟清單頁
  // .apt-type-dot 同一套色彩語彙）決定顏色，一眼就能看出機場等級，不用
  // 額外點開才知道。收藏的機場再加一圈金色光暈區隔。
  // Material Design "flight" icon 路徑（24×24 viewBox），素材本身無版權疑慮
  // （通用幾何圖示，非特定品牌商標）。
  const PLANE_PATH = "M21,16V14L13,9V3.5C13,2.67 12.33,2 11.5,2C10.67,2 10,2.67 10,3.5V9L2,14V16L10,13.5V19L7.5,20.5V22L11.5,21L15.5,22V20.5L13,19V13.5L21,16Z";
  const TYPE_COLOR_VAR = {
    large_airport: ["--amber", "#ffb547"],
    medium_airport: ["--cyan", "#6fd3ef"],
    small_airport: ["--muted", "#93a3ba"],
    seaplane_base: ["--cyan", "#6fd3ef"],
    heliport: ["--muted", "#93a3ba"],
    balloonport: ["--muted", "#93a3ba"],
    closed: ["--muted", "#93a3ba"],
  };
  let planeTextureCache = new Map();
  function clearPlaneTextureCache(){
    planeTextureCache.forEach(tex => tex.dispose());
    planeTextureCache = new Map();
  }
  function planeTexture(type, fav){
    const key = (type || "") + "|" + (fav ? "1" : "0");
    if (planeTextureCache.has(key)) return planeTextureCache.get(key);
    const [varName, fallback] = TYPE_COLOR_VAR[type] || TYPE_COLOR_VAR.small_airport;
    const color = fav ? themeColor("--gold", "#ffc24d") : themeColor(varName, fallback);

    const size = 64;
    const c = document.createElement("canvas");
    c.width = c.height = size;
    const ctx = c.getContext("2d");
    ctx.save();
    ctx.translate(size / 2, size / 2);
    ctx.rotate(-Math.PI / 4);   // 圖示原始朝向斜向右上，轉正讓機頭朝上
    if (fav){
      ctx.shadowColor = "#ffd76a";
      ctx.shadowBlur = size * 0.22;
    }
    ctx.scale(size / 24, size / 24);
    ctx.translate(-12, -12);
    ctx.fillStyle = color;
    ctx.fill(new Path2D(PLANE_PATH));
    ctx.restore();

    const tex = new THREE.CanvasTexture(c);
    tex.encoding = THREE.sRGBEncoding;
    planeTextureCache.set(key, tex);
    return tex;
  }

  const EARTH_TEX = {
    low: "assets/earth_daymap_1k.jpg?v=200",
    mid: "assets/earth_daymap_2k.jpg?v=200",
    high: "assets/earth_daymap.jpg"
  };
  const conn = navigator.connection || {};
  const lowData = !!conn.saveData || /(^|-)2g$/.test(conn.effectiveType || "");
  function hiResEarthTexture(){
    const small = Math.min(screen.width, screen.height) < 820;
    return (!small && !lowData && renderer.capabilities.maxTextureSize >= 4096) ? EARTH_TEX.high : EARTH_TEX.mid;
  }
  // 預先載入：Three.js（約 150 KB 壓縮後）與 1024px 地球貼圖。滑鼠移到／手指碰到「地圖」按鈕時，
  // 以及頁面閒置時（省流量模式除外）呼叫，真正切到地圖時幾乎不用再等下載。
  let preloaded = false;
  function preload(){
    if (preloaded) return;
    preloaded = true;
    loadThree().catch(() => { loading = null; preloaded = false; });
    const img = new Image();
    img.src = EARTH_TEX.low;
  }
  if (!lowData){
    const idle = window.requestIdleCallback || (fn => setTimeout(fn, 2500));
    idle(preload, { timeout: 4000 });
  }

  function loadThree(){
    if (window.THREE) return Promise.resolve();
    if (loading) return loading;
    loading = new Promise((resolve, reject) => {
      const s = document.createElement("script");
      s.src = "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js";
      s.onload = resolve;
      s.onerror = reject;
      document.head.appendChild(s);
    });
    return loading;
  }

  function latLonToVec3(lat, lon, r){
    const phi_ = (90 - lat) * Math.PI / 180;
    const theta_ = (lon + 180) * Math.PI / 180;
    return new THREE.Vector3(
      -r * Math.sin(phi_) * Math.cos(theta_),
       r * Math.cos(phi_),
       r * Math.sin(phi_) * Math.sin(theta_)
    );
  }

  // latLonToVec3 反推鏡頭應該對齊的 theta/phi——讓鏡頭與該點位在
  // 同一條從球心出發的射線上，該點才會落在畫面正中央。
  function latLonToCamAngles(lat, lon){
    const phi_ = (90 - lat) * Math.PI / 180;
    const theta_ = (lon + 180) * Math.PI / 180;
    return { theta: Math.PI - theta_, phi: phi_ };
  }

  async function init(container, pickCallback, rotateChangeCallback){
    onPick = pickCallback;
    onRotateChange = rotateChangeCallback || null;
    await loadThree();
    if (ready) return;
    ready = true;

    canvas = document.createElement("canvas");
    canvas.id = "apt-globe-canvas";
    container.appendChild(canvas);

    svgLabels = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svgLabels.id = "apt-globe-labels";
    svgLabels.setAttribute("aria-hidden", "true");
    container.appendChild(svgLabels);

    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.outputEncoding = THREE.sRGBEncoding;

    scene = new THREE.Scene();
    camera = new THREE.PerspectiveCamera(45, 1, 0.1, 100);

    scene.add(new THREE.AmbientLight(0xffffff, 1));

    // 實心球體貼衛星影像（NASA Blue Marble 日照面合成圖，經緯度等距投影）。
    // 2026-11 加速：先貼 1024px 小圖（約 60 KB，一下就出現地球），再換成高解析：
    // 桌機且顯示卡支援 4096 用原本 4096px，手機／小螢幕／省流量模式用 2048px（省記憶體與流量）。
    // 貼圖到之前球體先用海洋藍，不會出現一顆白球。
    const earthMat = new THREE.MeshBasicMaterial({ color: 0x1d4f8c });
    const core = new THREE.Mesh(new THREE.SphereGeometry(1, 64, 48), earthMat);
    scene.add(core);
    const texLoader = new THREE.TextureLoader();
    const applyEarthTex = tex => {
      tex.encoding = THREE.sRGBEncoding;
      tex.anisotropy = renderer.capabilities.getMaxAnisotropy();
      tex.minFilter = THREE.LinearMipmapLinearFilter;
      const old = earthMat.map;
      earthMat.map = tex;
      earthMat.color.set(0xffffff);
      earthMat.needsUpdate = true;
      if (old) old.dispose();
    };
    texLoader.load(EARTH_TEX.low, tex => {
      applyEarthTex(tex);
      texLoader.load(hiResEarthTexture(), applyEarthTex);
    }, undefined, () => texLoader.load(hiResEarthTexture(), applyEarthTex));

    markerGroup = new THREE.Group();
    scene.add(markerGroup);
    routeGroup = new THREE.Group();
    scene.add(routeGroup);

    resize();
    window.addEventListener("resize", resize);
    wireControls();
    // Q1 動效稽核（2026-12）：地球不在畫面上（捲走或地圖收起）時不重畫 WebGL，省下每幀的 GPU 工作
    if ("IntersectionObserver" in window) new IntersectionObserver(es => { onScreen = es[es.length - 1].isIntersecting; }).observe(canvas);
    tick();
  }

  function resize(){
    if (!canvas) return;
    const w = canvas.parentElement.clientWidth, h = canvas.parentElement.clientHeight;
    renderer.setSize(w, h, false);
    canvas.style.width = w + "px"; canvas.style.height = h + "px";
    svgLabels.setAttribute("width", w); svgLabels.setAttribute("height", h);
    svgLabels.setAttribute("viewBox", `0 0 ${w} ${h}`);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }

  function applyCamera(){
    phi = Math.max(0.15, Math.min(Math.PI - 0.15, phi));
    radius = Math.max(RAD_MIN, Math.min(RAD_MAX, radius));
    camera.position.set(
      radius * Math.sin(phi) * Math.cos(theta),
      radius * Math.cos(phi),
      radius * Math.sin(phi) * Math.sin(theta)
    );
    camera.lookAt(0, 0, 0);
  }

  // 點擊光點時鏡頭飛向該座標並拉近——取最短角度路徑，避免鏡頭繞遠路旋轉。
  function flyTo(lat, lon, targetRadius){
    const { theta: rawToTheta, phi: toPhi } = latLonToCamAngles(lat, lon);
    let dTheta = rawToTheta - theta;
    dTheta = ((dTheta + Math.PI) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2) - Math.PI;
    flying = {
      fromTheta: theta, fromPhi: phi, fromRadius: radius,
      toTheta: theta + dTheta, toPhi, toRadius: targetRadius,
      start: performance.now(), dur: 900,
    };
    autoRotate = false;
  }

  function advanceFlight(){
    const t = Math.min(1, (performance.now() - flying.start) / flying.dur);
    const ease = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;   // easeInOutQuad
    theta = flying.fromTheta + (flying.toTheta - flying.fromTheta) * ease;
    phi = flying.fromPhi + (flying.toPhi - flying.fromPhi) * ease;
    radius = flying.fromRadius + (flying.toRadius - flying.fromRadius) * ease;
    if (t >= 1) flying = null;
  }

  function wireControls(){
    const wrap = canvas.parentElement;
    const controls = wrap.querySelector(".apt-globe-controls");
    const zoomBar = document.createElement("div");
    zoomBar.className = "globe-zoom";
    wrap.appendChild(zoomBar);
    function button(parent, label, fn){
      const b = document.createElement("button");
      b.type = "button";
      b.textContent = label;
      b.addEventListener("click", fn);
      parent.appendChild(b);
      return b;
    }
    function zoom(factor,anchor){
      flying = null;
      pauseAutoRotate();
      const before = radius;
      radius = Math.max(RAD_MIN, Math.min(RAD_MAX, 1 + (radius - 1) * factor));
      if (anchor && radius!==before){
        // Preserve the pinch centre in the local tangent plane of the globe.
        const r=canvas.getBoundingClientRect();
        const scale=2*Math.tan(Math.PI/8)*(before-radius)/Math.max(1,r.height);
        theta -= scale*(anchor.x-r.left-r.width*.5)/Math.max(.32,Math.sin(phi));
        phi += scale*(anchor.y-r.top-r.height*.5);
      }
    }
    function drag(dx,dy){
      const gain = Math.min(.007, (radius - 1) * .88 / Math.max(canvas.clientHeight, 120));
      theta += dx * gain / Math.max(.42,Math.sin(phi));
      phi -= dy * gain;
    }
    const plus = button(zoomBar, "+", () => zoom(1 / 1.55));
    const minus = button(zoomBar, "−", () => zoom(1.55));
    let direct = false, touch = null, mouse = null;
    const lock = button(controls, "", () => {
      direct = !direct;
      touch = null;
      wrap.classList.toggle("map-direct", direct);
      update();
    });
    lock.className = "globe-mode";
    const help = document.createElement("span");
    help.className = "globe-touch-help";
    wrap.appendChild(help);
    const word = (zh,en,ja) => I18N.field({zh,en,ja});
    function update(){
      plus.setAttribute("aria-label",word("放大地圖","Zoom in","地図を拡大"));
      minus.setAttribute("aria-label",word("縮小地圖","Zoom out","地図を縮小"));
      lock.setAttribute("aria-pressed", String(direct));
      lock.textContent = direct ? word("恢復捲頁","Scroll page","スクロール") : word("操作地圖","Move map","地図を操作");
      help.textContent = direct ?
        word("單指旋轉 · 雙指縮放","Drag to rotate · Pinch to zoom","指で回転 · ピンチで拡大縮小") :
        word("單指捲頁 · 雙指旋轉或縮放","Scroll with one finger · Move or pinch with two","1 本指でスクロール · 2 本指で回転・ズーム");
    }
    update();
    document.addEventListener("langchange", update);
    // Let the browser scroll on a single finger. Reserve only multi-touch or explicit map mode.
    function sample(points){
      const a = points[0], b = points[1] || a;
      return { x:(a.clientX + b.clientX)/2, y:(a.clientY + b.clientY)/2,
        d:Math.max(8,Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY)), n:points.length };
    }
    function start(e, fresh){
      const p = sample(e.targetTouches);
      if (p.n > 1 || direct){
        if (e.cancelable) e.preventDefault();
        flying = null;
        pauseAutoRotate();
      }
      touch = { ...p, x0:p.x, y0:p.y, tap:fresh && p.n===1 };
    }
    canvas.addEventListener("touchstart", e => start(e,true), {passive:false});
    canvas.addEventListener("touchmove", e => {
      if (!touch) return;
      const next = sample(e.targetTouches);
      if (next.n !== touch.n) return start(e,false);
      if (Math.hypot(next.x-touch.x0,next.y-touch.y0)>8) touch.tap = false;
      if (direct || next.n>1){
        if (e.cancelable) e.preventDefault();
        if (next.n===2) zoom(touch.d / next.d,touch);
        if (next.n<=2) drag(next.x-touch.x, next.y-touch.y);
      }
      Object.assign(touch,next);
    }, {passive:false});
    canvas.addEventListener("touchend", e => {
      if (!touch) return;
      if (e.targetTouches.length) return start(e,false);
      if (touch.tap){
        if (e.cancelable) e.preventDefault();
        pauseAutoRotate();
        pick(touch.x,touch.y);
      }
      touch = null;
    }, {passive:false});
    canvas.addEventListener("touchcancel", () => { touch=null; });
    canvas.addEventListener("pointerdown", e => {
      if (e.pointerType==="touch" || e.button!==0) return;
      mouse = {id:e.pointerId,x0:e.clientX,y0:e.clientY,x:e.clientX,y:e.clientY,move:0};
      canvas.setPointerCapture(e.pointerId);
      flying = null;
      pauseAutoRotate();
    });
    canvas.addEventListener("pointermove", e => {
      if (e.pointerId!==mouse?.id) return;
      const dx = e.clientX-mouse.x, dy = e.clientY-mouse.y;
      drag(dx,dy);
      mouse.move = Math.max(mouse.move,Math.hypot(e.clientX-mouse.x0,e.clientY-mouse.y0));
      mouse.x=e.clientX; mouse.y=e.clientY;
    });
    function release(e){
      if (e.pointerId!==mouse?.id) return;
      if (e.type==="pointerup" && mouse.move<10) pick(e.clientX,e.clientY);
      mouse=null;
    }
    for (const name of ["pointerup","pointercancel","lostpointercapture"]) canvas.addEventListener(name,release);
    canvas.addEventListener("wheel", e => {
      if (e.ctrlKey) return;
      e.preventDefault();
      zoom(Math.exp(Math.max(-.32, Math.min(.32,e.deltaY*(e.deltaMode ? .05 : .002)))));
    }, {passive:false});
  }

  function projectMarker(m, rect, camDir){
    const normal = m.mesh.position.clone().normalize();
    if (normal.dot(camDir) < 0.08) return null;   // 背向鏡頭（地球另一面），視為被擋住
    const proj = m.mesh.position.clone().project(camera);
    if (proj.z > 1) return null;
    return { sx: (proj.x * 0.5 + 0.5) * rect.width, sy: (-proj.y * 0.5 + 0.5) * rect.height };
  }

  // 點位判定：用螢幕座標最近點而非 3D 光線投射，因為標記點半徑很小、
  // 縮放時投影尺寸又會跟著變化，光線投射常常「點了但沒中」；
  // 固定像素容許誤差不受縮放影響，點擊手感穩定得多。label 模式下優先比對
  // 牽引線移開後的大頭針位置（使用者實際會去點的地方）。
  function pick(cx, cy){
    if (!markers.length) return;
    const rect = canvas.getBoundingClientRect();
    const localX = cx - rect.left, localY = cy - rect.top;
    const HIT_PX = 16;
    let best = null, bestDist = HIT_PX;

    if (labelPositions.size){
      markers.forEach(m => {
        const lp = labelPositions.get(m.id);
        if (!lp) return;
        const dist = Math.hypot(lp.sx - localX, lp.sy - localY);
        if (dist < bestDist){ bestDist = dist; best = m; }
      });
      if (best){ flyTo(best.lat, best.lon, 1.7); showGroundPatch(best.lat, best.lon); if (onPick) onPick(best.id); return; }
    }

    const camDir = camera.position.clone().normalize();
    markers.forEach(m => {
      const p = projectMarker(m, rect, camDir);
      if (!p) return;
      const dist = Math.hypot(p.sx - localX, p.sy - localY);
      if (dist < bestDist){ bestDist = dist; best = m; }
    });
    if (best){
      flyTo(best.lat, best.lon, 1.7);
      showGroundPatch(best.lat, best.lon);
      if (onPick) onPick(best.id);
    }
  }

  // 拉近到夠近、候選點數量夠少時，切成「小錨點＋牽引線＋大頭針＋代號」
  // 版面：用貪婪演算法把彼此太近的大頭針依序往外挪開，直到不再重疊。
  function updateLabels(){
    const rect = { width: canvas.clientWidth, height: canvas.clientHeight };
    if (!rect.width || !rect.height) return;
    const camDir = camera.position.clone().normalize();
    const cx0 = rect.width / 2, cy0 = rect.height / 2;

    // 45° 視角下，即使拉得很近，前半球絕大多數點還是會投影到畫面裡的
    // 某處（不會被視角邊界裁掉）——不能只靠「有沒有投影在畫面內」篩選，
    // 否則候選數量幾乎不會隨縮放減少。改成：一律先收集全部候選，
    // 再依「離畫面正中央（=目前鏡頭正對的位置）多近」排序，只取最近的
    // 一批做牽引線版面，其餘維持一般小點顯示，不會整批消失。
    const candidates = [];
    markers.forEach(m => {
      const p = projectMarker(m, rect, camDir);
      if (!p) return;
      const centerDist = Math.hypot(p.sx - cx0, p.sy - cy0);
      candidates.push({ m, ax: p.sx, ay: p.sy, centerDist });
    });

    const active = radius < LABEL_MAX_RADIUS && candidates.length > 0;
    labelPositions.clear();

    if (!active){
      if (svgLabels.childElementCount) svgLabels.innerHTML = "";
      return;
    }

    candidates.sort((a, b) => a.centerDist - b.centerDist);
    const nearby = candidates.slice(0, LABEL_MAX_COUNT);
    nearby.sort((a, b) => (b.m.fav ? 1 : 0) - (a.m.fav ? 1 : 0));
    const placed = [];
    nearby.forEach(c => {
      let lx = c.ax, ly = c.ay - LEADER_LEN, tries = 0;
      // 用黃金角螺旋往外找空位，涵蓋整個圓周（不像 abs(sin) 只會往上偏移，
      // 密集區域很容易探不到真正的空位，導致部分大頭針還是疊在一起）。
      while (tries < 24 && placed.some(p => Math.hypot(p.lx - lx, p.ly - ly) < LABEL_MIN_DIST)){
        const ang = tries * 137.5 * Math.PI / 180;
        const dist = LEADER_LEN + tries * 8;
        lx = c.ax + Math.cos(ang) * dist;
        ly = c.ay + Math.sin(ang) * dist;
        tries++;
      }
      placed.push({ lx, ly, c });
      labelPositions.set(c.m.id, { sx: lx, sy: ly });
    });

    const cyan = themeColor("--cyan", "#6fd3ef"), amber = themeColor("--gold", "#ffc24d");
    svgLabels.innerHTML = placed.map(({ lx, ly, c }) => {
      const color = c.m.fav ? amber : cyan;
      const code = c.m.code || "";
      return `
        <line x1="${c.ax.toFixed(1)}" y1="${c.ay.toFixed(1)}" x2="${lx.toFixed(1)}" y2="${ly.toFixed(1)}" stroke="${color}" stroke-width="1" opacity="0.65"/>
        <circle cx="${c.ax.toFixed(1)}" cy="${c.ay.toFixed(1)}" r="1.5" fill="${color}"/>
        <circle cx="${lx.toFixed(1)}" cy="${ly.toFixed(1)}" r="6" fill="${color}" stroke="rgba(0,0,0,.4)" stroke-width="1"/>
        <line x1="${(lx - 12).toFixed(1)}" y1="${(ly + 9.5).toFixed(1)}" x2="${(lx + 12).toFixed(1)}" y2="${(ly + 9.5).toFixed(1)}" stroke="${color}" stroke-width="1"/>
        ${code ? `<text x="${lx.toFixed(1)}" y="${(ly + 22).toFixed(1)}" text-anchor="middle" class="apt-globe-label-text" fill="${color}">${code}</text>` : ""}
      `;
    }).join("");
  }

  let onScreen = true;
  function tick(){
    raf = requestAnimationFrame(tick);
    if (!onScreen && !flying) return;
    if (flying) advanceFlight();
    else if (autoRotate) theta += 0.0015;
    applyCamera();
    // 每個標記點各自的世界座標尺寸依縮放程度微調（不是整組 Group 縮放——
    // 縮放 Group 連子物件的「位置」也會一起被拉向球心，標記點會被拉進
    // 不透明的地球內部而整批消失，這是先前版本點一放大光點就不見的根因）。
    const s = Math.max(0.5, Math.min(1, radius / DEF_RADIUS));
    // 有牽引線標籤的點，3D 世界裡的圖示縮到近乎看不見，只留 2D 小錨點代表
    // 真正座標——不然圖示本身（縮再小也還有實體）疊在錨點上會顯得比
    // 牽引線另一端、真正該醒目的大頭針還大，主從順序整個顛倒。
    markers.forEach(m => m.mesh.scale.setScalar((labelPositions.has(m.id) ? 0.05 : s) * SPRITE_BASE));
    if (++labelFrame % 3 === 0) updateLabels();
    if (routeAnim.length) stepRoutes(performance.now());
    renderer.render(scene, camera);
  }

  function clearMarkers(){
    markers.forEach(m => markerGroup.remove(m.mesh));
    markers = [];
    labelPositions.clear();
    if (svgLabels) svgLabels.innerHTML = "";
  }

  function setMarkers(points){
    // points: [{ id, lat, lon, fav, code, type }]
    clearMarkers();
    clearPlaneTextureCache();
    const matCache = new Map();
    points.forEach(p => {
      if (p.lat == null || p.lon == null) return;
      const key = (p.type || "") + "|" + (p.fav ? "1" : "0");
      let mat = matCache.get(key);
      if (!mat){
        mat = new THREE.SpriteMaterial({ map: planeTexture(p.type, !!p.fav), transparent: true, depthWrite: false });
        matCache.set(key, mat);
      }
      const sprite = new THREE.Sprite(mat);
      sprite.position.copy(latLonToVec3(p.lat, p.lon, 1.02));
      sprite.userData.id = p.id;
      markerGroup.add(sprite);
      markers.push({ mesh: sprite, id: p.id, lat: p.lat, lon: p.lon, code: p.code, fav: !!p.fav });
    });
  }

  // 航線弧線：兩點間沿大圓球面插值（slerp），中段依角距離拱起一點高度，
  // 純視覺呈現「弧線」感，不代表真實航路（真實航路受風向、空域管制影響）。
  function greatCircleArcPoints(lat1, lon1, lat2, lon2, segments){
    const p1 = latLonToVec3(lat1, lon1, 1).normalize();
    const p2 = latLonToVec3(lat2, lon2, 1).normalize();
    const angle = p1.angleTo(p2);
    const sinAngle = Math.sin(angle);
    const pts = [];
    for (let i = 0; i <= segments; i++){
      const t = i / segments;
      let a, b;
      if (sinAngle < 1e-6){ a = 1 - t; b = t; }
      else { a = Math.sin((1 - t) * angle) / sinAngle; b = Math.sin(t * angle) / sinAngle; }
      const dir = new THREE.Vector3(
        p1.x * a + p2.x * b, p1.y * a + p2.y * b, p1.z * a + p2.z * b
      ).normalize();
      const lift = 1 + Math.sin(t * Math.PI) * 0.12 * (angle / Math.PI);
      pts.push(dir.multiplyScalar(lift));
    }
    return pts;
  }

  function clearRoutes(){
    routeAnim = [];
    if (!routeGroup) return;
    routeGroup.children.slice().forEach(obj => {
      routeGroup.remove(obj);
      if (!obj.isSprite) obj.geometry.dispose();   // Sprite 的幾何是 Three.js 共用的，不釋放
      obj.material.dispose();
    });
  }

  // 白色、機頭朝上的小飛機貼圖（SpriteMaterial.color 再染成航線顏色）
  let routePlaneTex = null;
  function routePlaneTexture(){
    if (routePlaneTex) return routePlaneTex;
    const c = document.createElement("canvas");
    c.width = c.height = 64;
    const ctx = c.getContext("2d");
    ctx.scale(64 / 24, 64 / 24);
    ctx.fillStyle = "#fff";
    ctx.fill(new Path2D(PLANE_PATH));
    routePlaneTex = new THREE.CanvasTexture(c);
    routePlaneTex.encoding = THREE.sRGBEncoding;
    return routePlaneTex;
  }

  // arcs: [{ fromLat, fromLon, toLat, toLon, color }]
  // 2026-12 L2：弧線從起點一條條畫出去（每條間隔 140 ms），前端有一架小飛機沿線飛、到終點淡出；
  // 頁面是「減少動態效果」（js/motion.js 在 <html> 加 mo-rm）時直接畫完。
  function setRoutes(arcs){
    clearRoutes();
    if (!routeGroup) return;
    const still = document.documentElement.classList.contains("mo-rm"), t0 = performance.now();
    arcs.forEach((a, i) => {
      if (a.fromLat == null || a.toLat == null) return;
      const pts = greatCircleArcPoints(a.fromLat, a.fromLon, a.toLat, a.toLon, 48);
      const geo = new THREE.BufferGeometry().setFromPoints(pts);
      const color = new THREE.Color(a.color || themeColor("--amber", "#ffb547"));
      const line = new THREE.Line(geo, new THREE.LineBasicMaterial({ color, transparent: true, opacity: 0.85 }));
      routeGroup.add(line);
      if (still) return;
      geo.setDrawRange(0, 0);
      const plane = new THREE.Sprite(new THREE.SpriteMaterial({ map: routePlaneTexture(), color, transparent: true, depthWrite: false }));
      plane.visible = false;
      routeGroup.add(plane);
      routeAnim.push({ line, plane, pts, t0: t0 + i * 140, dur: 1100 + Math.min(900, pts[0].distanceTo(pts[pts.length - 1]) * 500) });
    });
  }
  let _ra = null, _rb = null;     // THREE 是第一次開地圖時才載入，向量用到時才建立
  function stepRoutes(now){
    if (!_ra){ _ra = new THREE.Vector3(); _rb = new THREE.Vector3(); }
    const size = SPRITE_BASE * .6 * Math.max(0.5, Math.min(1, radius / DEF_RADIUS));   // 跟標記點一樣，拉近時縮小
    routeAnim = routeAnim.filter(r => {
      r.plane.scale.setScalar(size);
      const p = Math.min(1, Math.max(0, (now - r.t0) / r.dur));
      const e = p < .5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2;
      const last = r.pts.length - 1, k = e * last, i = Math.min(last - 1, Math.floor(k));
      r.line.geometry.setDrawRange(0, p > 0 ? Math.ceil(k) + 1 : 0);
      _ra.copy(r.pts[i]).lerp(r.pts[i + 1], k - i);
      r.plane.position.copy(_ra);
      // 機頭方向：把目前位置與下一個點投影到螢幕上算角度（NDC 的 x 要乘上長寬比才是真實比例）
      const sa = _rb.copy(_ra).project(camera), sx = sa.x, sy = sa.y, sb = _rb.copy(r.pts[i + 1]).project(camera);
      r.plane.material.rotation = Math.atan2(sb.y - sy, (sb.x - sx) * camera.aspect) - Math.PI / 2;
      r.plane.material.opacity = p < .85 ? 1 : (1 - p) / .15;
      r.plane.visible = p > 0;
      if (p < 1) return true;
      routeGroup.remove(r.plane);
      r.plane.material.dispose();
      return false;
    });
  }

  function setAutoRotate(on){
    if (autoRotate === on) return;
    autoRotate = on;
    if (onRotateChange) onRotateChange(autoRotate);
  }
  function pauseAutoRotate(){ setAutoRotate(false); }
  function resumeAutoRotate(){ setAutoRotate(true); }
  function isAutoRotating(){ return autoRotate; }
  function toggleAutoRotate(){ setAutoRotate(!autoRotate); return autoRotate; }
  function resetView(){
    flying = null;
    theta = DEF_THETA; phi = DEF_PHI; radius = DEF_RADIUS;
  }

  // 從清單（而非直接點球面標記）選中機場時，鏡頭飛向該點位——不依賴該點
  // 是否在目前 markers 陣列中，呼叫端直接把座標傳進來即可。
  function focusOn(lat, lon){
    if (lat == null || lon == null) return;
    flyTo(lat, lon, 1.7);
    showGroundPatch(lat, lon);
  }

  function destroy(){
    if (raf) cancelAnimationFrame(raf);
    raf = 0;
    window.removeEventListener("resize", resize);
  }

  return {
    init, preload, setMarkers, resize, destroy, isReady: () => ready,
    pauseAutoRotate, resumeAutoRotate, isAutoRotating, toggleAutoRotate, resetView,
    clearGroundPatch, focusOn, setRoutes, clearRoutes,
  };
})();
