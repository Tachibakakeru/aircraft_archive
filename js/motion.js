"use strict";
/* ═══════════════════════════════════════════════
   全站動效（2026-12，樣式在 css/motion.css）
   A1 捲動進場：區塊／卡片捲進畫面時淡入上移，第一次載入時依序出現。
   A2 航程進度條：頁面最上緣的細線與小飛機跟著捲動前進，捲動時顯示飛行高度（爬升→巡航→下降，到底是 GND）。
   A4 頁尾降落：捲到頁底時，小飛機降落在頁尾跑道；「GO AROUND」重飛回到頂端。
   B1 翻牌標題：子頁大標題像機場看板逐字翻牌（疊一層暫時的翻牌字，翻完移除，不改動標題本身的文字）。
   B2 儀表跳數：首頁登機證上的數字進入畫面時從 0 跳到實際數值。
   B3 航空音標：在搜尋框輸入代碼時，右上角浮出 ICAO 念法（RCTP → Romeo Charlie Tango Papa）。
   C1 縮圖飛進 3D 檢視器：點機型卡，縮圖放大到畫面中央再換頁；檢視器模型載入完成後縮圖淡出。
   C2 列表重排：篩選、排序、收藏時，卡片從舊位置平滑移到新位置。
   D2 雷達空狀態：搜尋無結果顯示 NO TRAFFIC；機場頁待命顯示 RADAR STANDBY。
   D3 飛進比較匣：機場／航空公司加入比較時，一張票根沿弧線飛進比較匣。
   C3（舷窗遮光板換主題）寫在 js/theme.js 的 toggle()。

   「減少動態效果」（系統設定）開啟時（網址加 ?motion=full 可強制完整播放）：A1 改成單純淡入；B1、B2、C1、C2、D3、A4 降落動畫關閉；
   A2 進度條仍跟著捲動（不自己動），D2 雷達不轉。既有的換頁過場、翻頁時鐘、翻牌看板不受影響。
   ═══════════════════════════════════════════════ */
(function(){
  // 網址加 ?motion=full 可在開著「減少動態效果」的裝置上預覽完整動效（記在 localStorage，?motion=auto 恢復跟隨系統）
  const FORCE = (() => {
    try {
      const q = new URLSearchParams(location.search).get("motion");
      if (q === "full" || q === "auto") localStorage.setItem("hangar_motion", q);
      return localStorage.getItem("hangar_motion") === "full";
    } catch (e) { return false; }
  })();
  if (FORCE) document.documentElement.classList.add("mo-force");
  const RM = !FORCE && window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (RM) document.documentElement.classList.add("mo-rm");
  const EASE = "cubic-bezier(.22,.61,.36,1)";
  const PLANE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 16v-2l-8-5V3.5c0-.83-.67-1.5-1.5-1.5S10 2.67 10 3.5V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5l8 2.5z"/></svg>';
  const page = (location.pathname.split("/").pop() || "index").replace(/\.html$/i, "").toLowerCase() || "index";
  const lang = () => (typeof I18N !== "undefined" ? I18N.get() : "zh");
  const it = (k, fb) => (typeof I18N !== "undefined" ? I18N.t(k) : fb);
  // ponytail: 只有本檔用到的幾個短字串放在這裡，不擴充 i18n.js
  const TXT = {
    top: { zh: "回到頂端", en: "Back to top", ja: "トップへ" },
    approach: { zh: "進場中", en: "ON FINAL", ja: "最終進入" },
    landed: { zh: "已降落", en: "LANDED", ja: "着陸" },
    prev: { zh: "上一架", en: "Previous", ja: "前の機種" },
    cmpAdded: { zh: "已加入比較", en: "Added to compare", ja: "比較に追加しました" },
    cmpRemoved: { zh: "已移出比較", en: "Removed from compare", ja: "比較から外しました" },
    next: { zh: "下一架", en: "Next", ja: "次の機種" },
    nordo: { zh: "NORDO · 網路中斷，先顯示已存在裝置上的內容", en: "NORDO · You're offline. Showing what's saved on this device.", ja: "NORDO · オフラインです。端末に保存済みの内容を表示しています" },
    contact: { zh: "RADIO CONTACT · 已恢復連線", en: "RADIO CONTACT · Back online", ja: "RADIO CONTACT · 接続が回復しました" },
    noFleet: { zh: "沒有符合條件的機型，試試放寬篩選。", en: "No aircraft match these filters. Try widening them.", ja: "条件に合う機種がありません。条件を広げてみてください。" }
  };
  const tx = k => TXT[k][lang()] || TXT[k].zh;
  const ready = fn => (document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", fn) : fn());
  const $ = s => document.querySelector(s);
  const scrollMax = () => document.documentElement.scrollHeight - innerHeight;

  // 使用者第一次操作（輸入、點擊、按鍵）之後，畫面內新出現的項目交給 C2，不再播放進場
  let touched = false;
  ["input", "change", "click", "keydown"].forEach(t => document.addEventListener(t, e => { if (e.isTrusted) touched = true; }, true));

  /* ─────────── A1 捲動進場 ─────────── */
  const REVEAL = [".passes > .pass", ".block > .head", ".tools > .tool", "#wallet > *", "#recent > *", "footer .metar",
    ".craft-card", ".tl-row", "#al-list > *", "#apt-list > *", ".mo-rwy"].join(",");
  const seen = new WeakSet();
  let batch = [], batchRaf = 0;
  const revealIO = "IntersectionObserver" in window ? new IntersectionObserver(entries => {
    for (const en of entries) if (en.isIntersecting){ revealIO.unobserve(en.target); batch.push(en.target); }
    if (batch.length && !batchRaf) batchRaf = requestAnimationFrame(flushReveal);
  }, { rootMargin: "0px 0px -6% 0px" }) : null;
  function flushReveal(){
    batchRaf = 0;
    const list = batch.sort((a, b) => (a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING ? -1 : 1));
    batch = [];
    list.forEach((el, i) => {
      el.style.opacity = "";
      el.animate(RM ? [{ opacity: 0 }, { opacity: 1 }] : [{ opacity: 0, transform: "translateY(18px)" }, { opacity: 1, transform: "none" }],
        { duration: RM ? 260 : 560, delay: RM ? 0 : Math.min(i, 8) * 60, easing: EASE, fill: "backwards" });
    });
  }
  // 支援捲動連動動畫的瀏覽器（Chrome／Edge、Safari 26+）：淡入程度跟著捲動位置，往回捲時從畫面下緣離開會反向淡出；
  // 其他瀏覽器退回一次性的 IntersectionObserver 進場。載入時已在畫面內的項目另外播一次依序進場。
  const SV = window.CSS && CSS.supports && CSS.supports("animation-timeline: view()");
  function registerReveal(el){
    if (seen.has(el)) return;
    seen.add(el);
    const r = el.getBoundingClientRect(), inView = r.top < innerHeight && r.bottom > 0;
    if (SV){
      el.classList.add("mo-sv");
      if (inView && !touched){ batch.push(el); if (!batchRaf) batchRaf = requestAnimationFrame(flushReveal); }
      return;
    }
    if (!revealIO) return;
    if (touched && inView) return;
    el.style.opacity = "0";
    revealIO.observe(el);
  }

  /* ─────────── B2 儀表跳數 ─────────── */
  const COUNT = ".pass .pfields b";
  const countIO = !RM && "IntersectionObserver" in window ? new IntersectionObserver(entries => {
    for (const en of entries) if (en.isIntersecting){ countIO.unobserve(en.target); countUp(en.target); }
  }, { threshold: .6 }) : null;
  function registerCount(el){
    if (!countIO || seen.has(el)) return;
    seen.add(el);
    if (!/^\d{1,3}(,\d{3})*$|^\d+$/.test(el.textContent.trim())) return;
    const r = el.getBoundingClientRect();
    if (touched && r.top < innerHeight && r.bottom > 0) return;
    countIO.observe(el);
  }
  function countUp(el){
    const final = el.textContent.trim(), n = +final.replace(/,/g, ""), comma = final.includes(",");
    if (!(n > 1)) return;
    el.style.fontVariantNumeric = "tabular-nums";
    const t0 = performance.now(), dur = 900 + Math.min(600, Math.log10(n) * 120);
    const step = now => {
      if (el.textContent.trim() !== shown && shown !== null) return;   // 被重新渲染（例如換語言）就停手
      const p = Math.min(1, (now - t0) / dur), v = Math.round(n * (1 - Math.pow(1 - p, 3)));
      shown = p < 1 ? (comma ? v.toLocaleString("en-US") : String(v)) : final;
      el.textContent = shown;
      if (p < 1) requestAnimationFrame(step);
    };
    let shown = null;
    requestAnimationFrame(step);
  }

  function scan(){
    document.querySelectorAll(REVEAL).forEach(registerReveal);
    document.querySelectorAll(COUNT).forEach(registerCount);
    if (gaugeIO) document.querySelectorAll(".kn-gauge").forEach(registerGauge);
  }
  let scanRaf = 0;
  const queueScan = () => { if (!scanRaf) scanRaf = requestAnimationFrame(() => { scanRaf = 0; scan(); }); };

  /* ─────────── A2 航程進度條 ─────────── */
  function altimeter(){
    const el = document.createElement("div");
    el.className = "mo-alt";
    el.hidden = true;
    el.setAttribute("aria-hidden", "true");
    el.innerHTML = `<div class="mo-alt-track"></div><div class="mo-alt-fill"></div><div class="mo-alt-plane">${PLANE}</div><span class="mo-alt-fl"></span>`;
    document.body.appendChild(el);
    const fl = el.querySelector(".mo-alt-fl");
    let raf = 0, idle = 0;
    const update = () => {
      raf = 0;
      const max = scrollMax();
      el.hidden = max < innerHeight * .6;
      if (el.hidden) return;
      const p = Math.min(1, Math.max(0, scrollY / max));
      el.style.setProperty("--mo-p", p.toFixed(4));
      // 飛行剖面：前 15% 爬升、中段巡航 FL350、最後 15% 下降，到底是地面
      const alt = p < .15 ? p / .15 * 350 : p > .85 ? (1 - p) / .15 * 350 : 350;
      fl.textContent = alt < 5 ? "GND" : "FL" + String(Math.round(alt / 10) * 10).padStart(3, "0");
    };
    addEventListener("scroll", () => {
      if (!raf) raf = requestAnimationFrame(update);
      el.classList.add("mo-scrolling");
      clearTimeout(idle);
      idle = setTimeout(() => el.classList.remove("mo-scrolling"), 900);
    }, { passive: true });
    addEventListener("resize", () => { if (!raf) raf = requestAnimationFrame(update); });
    if ("ResizeObserver" in window) new ResizeObserver(() => { if (!raf) raf = requestAnimationFrame(update); }).observe(document.body);
    update();
  }

  /* ─────────── A4 頁尾降落跑道 ─────────── */
  function runway(){
    const wrap = document.createElement("section");
    wrap.className = "mo-rwy";
    wrap.hidden = true;
    wrap.innerHTML = `<div class="mo-rwy-strip" aria-hidden="true">
        <span class="mo-rwy-edge t"></span><span class="mo-rwy-edge b"></span>
        <span class="mo-rwy-keys l"></span><span class="mo-rwy-keys r"></span>
        <span class="mo-rwy-num l"><b>05</b><b>L</b></span><span class="mo-rwy-num r"><b>23</b><b>R</b></span>
        <span class="mo-rwy-shadow">${PLANE}</span><span class="mo-rwy-plane">${PLANE}</span>
      </div>
      <div class="mo-rwy-bar"><span class="mo-rwy-status" aria-hidden="true"></span>
        <button type="button" class="mo-ga"><b>GO AROUND ↑</b><span></span></button></div>`;
    document.body.appendChild(wrap);
    const strip = wrap.querySelector(".mo-rwy-strip"), plane = wrap.querySelector(".mo-rwy-plane"),
      shadow = wrap.querySelector(".mo-rwy-shadow"), status = wrap.querySelector(".mo-rwy-status"), ga = wrap.querySelector(".mo-ga");
    let state = "away";   // away → landing → landed → goaround
    const label = () => {
      ga.querySelector("span").textContent = tx("top");
      ga.setAttribute("aria-label", "GO AROUND · " + tx("top"));
      status.innerHTML = `RCTP RWY <b>05L</b> · ${tx(state === "landed" ? "landed" : "approach")}`;   // 桃園機場 05L／23R
    };
    const parkX = () => strip.clientWidth * .7;
    const park = () => {
      plane.getAnimations().forEach(a => a.cancel()); shadow.getAnimations().forEach(a => a.cancel());
      plane.style.transform = `translateX(${parkX()}px)`;
      shadow.style.transform = `translate(${parkX() + 4}px, 4px)`;
      plane.style.opacity = shadow.style.opacity = "";
      state = "landed"; label();
    };
    const hideAway = () => {
      plane.style.transform = shadow.style.transform = "translateX(-80px)";
      plane.style.opacity = shadow.style.opacity = "0";
      state = "away"; label();
    };
    function land(){
      if (state !== "away") return;
      if (RM) return park();
      state = "landing"; label();
      const w = parkX(), opt = { duration: 2600, easing: "cubic-bezier(.33,.66,.45,1)", fill: "forwards" };
      plane.style.opacity = shadow.style.opacity = "";
      plane.animate([
        { transform: "translateX(-80px) scale(1.5)", opacity: 0 },
        { transform: `translateX(${w * .15}px) scale(1.32)`, opacity: 1, offset: .2 },
        { transform: `translateX(${w * .5}px) scale(1.02)`, offset: .62 },
        { transform: `translateX(${w * .56}px) scale(1)`, offset: .68 },
        { transform: `translateX(${w}px) scale(1)` }], opt);
      shadow.animate([
        { transform: "translate(-60px, 30px) scale(.8)", opacity: 0 },
        { transform: `translate(${w * .15 + 14}px, 24px) scale(.85)`, opacity: .6, offset: .2 },
        { transform: `translate(${w * .5 + 6}px, 8px) scale(.97)`, opacity: 1, offset: .62 },
        { transform: `translate(${w * .56 + 4}px, 4px) scale(1)`, offset: .68 },
        { transform: `translate(${w + 4}px, 4px) scale(1)` }], opt)
        .finished.then(() => { if (state === "landing") park(); }, () => {});
    }
    ga.addEventListener("click", () => {
      scrollTo({ top: 0, behavior: RM ? "auto" : "smooth" });
      if (RM || state !== "landed"){ hideAway(); return; }
      state = "goaround";
      const w = parkX(), far = strip.clientWidth + 90, opt = { duration: 1100, easing: "cubic-bezier(.55,0,.75,.4)", fill: "forwards" };
      plane.animate([{ transform: `translateX(${w}px) scale(1)` }, { transform: `translateX(${far}px) scale(1.55)`, opacity: .2 }], opt);
      shadow.animate([{ transform: `translate(${w + 4}px, 4px)` }, { transform: `translate(${far}px, 40px) scale(.7)`, opacity: 0 }], opt)
        .finished.then(() => { plane.getAnimations().forEach(a => a.cancel()); shadow.getAnimations().forEach(a => a.cancel()); hideAway(); }, () => {});
    });
    if (RM) park(); else hideAway();
    if ("IntersectionObserver" in window)
      new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) land(); }, { threshold: .9 }).observe(strip);
    const fit = () => { wrap.hidden = scrollMax() - (wrap.hidden ? 0 : wrap.offsetHeight + 84) < innerHeight * .6; if (state === "landed") park(); };
    addEventListener("resize", fit);
    if ("ResizeObserver" in window) new ResizeObserver(fit).observe(document.body);
    document.addEventListener("langchange", label);
    fit();
  }

  /* ─────────── B1 翻牌標題 ─────────── */
  const POOL = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
  function flapTitle(h){
    const text = h.textContent;
    if (!text.trim() || text.length > 36) return;
    if (RM){ h.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 300 }); return; }
    const cs = getComputedStyle(h);
    const layer = document.createElement("span");
    layer.className = "mo-flap-layer";
    layer.setAttribute("aria-hidden", "true");
    Object.assign(layer.style, { position: "absolute", inset: "0", pointerEvents: "none", color: cs.color,
      padding: cs.padding, textAlign: cs.textAlign, whiteSpace: cs.whiteSpace });
    const spans = [...text].map(ch => {
      const s = document.createElement("span");
      s.className = "mo-flap" + (ch === " " ? " mo-sp" : "");
      s.textContent = ch === " " ? " " : ch;
      layer.appendChild(s);
      return s;
    });
    const prevPos = h.style.position;
    if (cs.position === "static") h.style.position = "relative";
    h.appendChild(layer);
    h.style.color = "transparent";
    spans.forEach(s => { s.style.width = s.getBoundingClientRect().width + "px"; });
    const TICK = 70, FLIPS = 3, STAG = 45;
    spans.forEach((s, i) => {
      const fin = s.textContent;
      if (fin === " ") return;
      for (let k = 0; k <= FLIPS; k++) setTimeout(() => {
        s.textContent = k < FLIPS ? POOL[Math.random() * POOL.length | 0] : fin;
        s.animate([{ transform: "rotateX(-88deg)", opacity: .35 }, { transform: "none", opacity: 1 }], { duration: TICK, easing: "ease-out" });
      }, i * STAG + k * TICK);
    });
    setTimeout(() => { layer.remove(); h.style.color = ""; h.style.position = prevPos; }, spans.length * STAG + (FLIPS + 1) * TICK + 60);
  }

  /* ─────────── B3 航空音標 ─────────── */
  const NATO = { A: "Alfa", B: "Bravo", C: "Charlie", D: "Delta", E: "Echo", F: "Foxtrot", G: "Golf", H: "Hotel", I: "India",
    J: "Juliett", K: "Kilo", L: "Lima", M: "Mike", N: "November", O: "Oscar", P: "Papa", Q: "Quebec", R: "Romeo", S: "Sierra",
    T: "Tango", U: "Uniform", V: "Victor", W: "Whiskey", X: "X-ray", Y: "Yankee", Z: "Zulu",
    0: "Zero", 1: "One", 2: "Two", 3: "Tree", 4: "Fower", 5: "Fife", 6: "Six", 7: "Seven", 8: "Eight", 9: "Niner", "-": "Dash" };
  function phonetic(){
    const SEL = "#q, #fleet-search, #apt-search, #al-search, #kn-search";
    const tag = document.createElement("div");
    tag.className = "mo-phon";
    tag.hidden = true;
    tag.setAttribute("aria-hidden", "true");
    document.body.appendChild(tag);
    let cur = null;
    const ctx = document.createElement("canvas").getContext("2d");
    // 接在輸入的文字後面（像自動完成的淡色提示），剩餘寬度不夠就截斷
    const place = () => {
      if (!cur || tag.hidden) return;
      const r = cur.getBoundingClientRect(), cs = getComputedStyle(cur);
      ctx.font = `${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
      const left = r.left + parseFloat(cs.borderLeftWidth) + parseFloat(cs.paddingLeft) + ctx.measureText(cur.value).width + 10;
      const room = r.right - parseFloat(cs.paddingRight) - 6 - left;
      tag.style.visibility = room < 40 ? "hidden" : "";
      tag.style.maxWidth = Math.max(0, room) + "px";
      tag.style.transform = `translate(${left}px, ${r.top + r.height / 2 - tag.offsetHeight / 2}px)`;
    };
    const show = inp => {
      cur = inp;
      const v = inp.value.trim().toUpperCase();
      const ok = /^[A-Z0-9]{2,4}$/.test(v) && /[A-Z]/.test(v);   // 只認代碼長度（IATA／ICAO／機型代號），避免一般單字也念出來
      tag.hidden = !ok;
      if (!ok) return;
      tag.textContent = [...v].map(c => NATO[c]).join(" ");
      place();
    };
    document.addEventListener("input", e => { if (e.target.matches && e.target.matches(SEL)) show(e.target); }, true);
    document.addEventListener("focusin", e => { if (e.target.matches && e.target.matches(SEL)) show(e.target); });
    document.addEventListener("focusout", e => { if (e.target === cur) tag.hidden = true; });
    addEventListener("scroll", place, { passive: true });
    addEventListener("resize", place);
  }

  /* ─────────── C2 列表重排 ─────────── */
  const LISTS = ["#fleet-grid", "#al-list", "#apt-list"];
  const keyOf = el => {
    const c = el.querySelector("[data-cmp-id]");
    if (c) return "c:" + c.dataset.cmpId;
    if (el.dataset.id) return "i:" + el.dataset.id;
    const a = el.matches("a[href]") ? el : el.querySelector("a[href]");
    return a ? a.getAttribute("href") : null;
  };
  let snap = null;
  function snapshot(){
    snap = { t: performance.now(), m: new Map(), cls: {} };
    for (const sel of LISTS){
      const list = $(sel);
      if (!list) continue;
      snap.cls[sel] = list.className;
      let n = 0;
      for (const el of list.children){
        if (++n > 400) break;
        const r = el.getBoundingClientRect();
        if (r.bottom < -200 || r.top > innerHeight + 200) continue;
        const k = keyOf(el);
        if (k) snap.m.set(sel + "|" + k, r);
      }
    }
  }
  function reorder(){
    ["input", "change", "click"].forEach(t => document.addEventListener(t, snapshot, true));
    for (const sel of LISTS){
      const list = $(sel);
      if (!list) continue;
      new MutationObserver(() => {
        if (!snap || performance.now() - snap.t > 900) return;
        const used = snap;
        snap = null;
        if (used.cls[sel] !== list.className) return;   // 換了顯示模式（列表 ↔ 機尾牆），位置不可比
        let n = 0;
        for (const el of list.children){
          const r = el.getBoundingClientRect();
          if (r.bottom < 0 || r.top > innerHeight) continue;
          if (++n > 80) break;
          const old = used.m.get(sel + "|" + keyOf(el));
          if (old){
            const dx = old.left - r.left, dy = old.top - r.top;
            if (Math.abs(dx) > 1 || Math.abs(dy) > 1)
              el.animate([{ transform: `translate(${dx}px, ${dy}px)` }, { transform: "none" }], { duration: 420, easing: EASE });
          } else {
            el.animate([{ opacity: 0, transform: "scale(.96)" }, { opacity: 1, transform: "none" }],
              { duration: 280, delay: Math.min(n, 12) * 18, easing: EASE, fill: "backwards" });
          }
        }
      }).observe(list, { childList: true });
    }
  }

  /* ─────────── C1 縮圖飛進 3D 檢視器 ─────────── */
  const ZKEY = "mo_zoom";
  const zoomSize = ratio => {
    const tw = Math.min(innerWidth * .78, 960), th = tw * ratio;
    return { tw, th, tx: (innerWidth - tw) / 2, ty: (innerHeight - th) / 2 - innerHeight * .04 };
  };
  function zoomLayer(src, name){
    const el = document.createElement("div");
    el.className = "mo-zoom";
    el.setAttribute("aria-hidden", "true");
    el.innerHTML = `<div class="mo-zoom-sky"></div><img alt=""><div class="mo-zoom-label"></div>`;
    el.querySelector("img").src = src;
    el.querySelector(".mo-zoom-label").textContent = name;
    document.body.appendChild(el);
    return el;
  }
  function departZoom(){
    document.addEventListener("click", e => {
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      const a = e.target.closest && e.target.closest("a.card-link, a.tl-card, a.rc");
      if (!a || !/viewer(\.html)?\?/.test(a.getAttribute("href") || "")) return;
      const img = a.querySelector("img");
      if (!img || !img.complete || !img.naturalWidth) return;
      e.preventDefault();   // js/transition.js 看到 defaultPrevented 就不播放布幕過場
      const name = ((a.querySelector("h2, h3, b") || {}).textContent || "").trim();
      const src = img.currentSrc || img.src, ratio = img.naturalHeight / img.naturalWidth;
      const r = img.getBoundingClientRect(), z = zoomSize(ratio);
      const el = zoomLayer(src, name), clone = el.querySelector("img");
      Object.assign(clone.style, { width: z.tw + "px", height: z.th + "px" });
      const DUR = 680;
      clone.animate([{ transform: `translate(${r.left}px, ${r.top}px) scale(${r.width / z.tw})` },
        { transform: `translate(${z.tx}px, ${z.ty}px) scale(1)` }], { duration: DUR, easing: "cubic-bezier(.65,0,.35,1)", fill: "forwards" });
      el.querySelector(".mo-zoom-sky").animate([{ opacity: 0 }, { opacity: 1 }], { duration: 420, delay: 160, easing: "ease-out", fill: "forwards" });
      el.querySelector(".mo-zoom-label").animate([{ opacity: 0 }, { opacity: .85 }], { duration: 300, delay: DUR - 260, fill: "forwards" });
      if (window.HangarSound) window.HangarSound.chime({ within: DUR });
      try { sessionStorage.setItem(ZKEY, JSON.stringify({ t: Date.now(), src, name, ratio })); } catch (err) {}
      let url = a.href;
      // 正式站的乾淨網址（與 js/transition.js 相同的判斷）
      if (!/\.html$/i.test(location.pathname) && location.pathname !== "/" && !/^(localhost|127\.)/.test(location.hostname))
        url = url.replace(/\/viewer\.html/i, "/viewer");
      setTimeout(() => { location.href = url; }, DUR);
    }, true);
    // 按返回鍵從 bfcache 回來時，拿掉殘留的放大層
    addEventListener("pageshow", e => { if (e.persisted) document.querySelectorAll(".mo-zoom").forEach(x => x.remove()); });
  }
  function arriveZoom(){
    let z = null;
    try { z = JSON.parse(sessionStorage.getItem(ZKEY) || "null"); sessionStorage.removeItem(ZKEY); } catch (e) {}
    if (!z || Date.now() - z.t > 4000 || RM) return;
    const el = zoomLayer(z.src, z.name), img = el.querySelector("img"), s = zoomSize(z.ratio);
    el.querySelector(".mo-zoom-sky").style.opacity = "1";
    el.querySelector(".mo-zoom-label").style.opacity = ".85";
    Object.assign(img.style, { width: s.tw + "px", height: s.th + "px", transform: `translate(${s.tx}px, ${s.ty}px)` });
    const overlay = document.getElementById("overlay");
    let done = false;
    const leave = () => {
      if (done) return;
      done = true;
      const opt = { duration: 560, easing: "cubic-bezier(.4,0,.2,1)", fill: "forwards" };
      img.animate([{ transform: `translate(${s.tx}px, ${s.ty}px) scale(1)`, opacity: 1 },
        { transform: `translate(${s.tx - s.tw * .1}px, ${s.ty - s.th * .1}px) scale(1.2)`, opacity: 0 }], opt);
      el.querySelector(".mo-zoom-label").animate([{ opacity: .85 }, { opacity: 0 }], { duration: 200, fill: "forwards" });
      el.querySelector(".mo-zoom-sky").animate([{ opacity: 1 }, { opacity: 0 }], opt).finished.then(() => el.remove(), () => el.remove());
    };
    if (!overlay || overlay.classList.contains("hidden")) setTimeout(leave, 200);
    else new MutationObserver((m, ob) => { if (overlay.classList.contains("hidden")){ ob.disconnect(); leave(); } })
      .observe(overlay, { attributes: true, attributeFilter: ["class"] });
    setTimeout(leave, 6000);   // 模型載入失敗或太慢時，露出檢視器自己的訊息
  }

  /* ─────────── D2 雷達空狀態 ─────────── */
  function radar(){
    const hosts = [
      ["apt-empty", el => { const s = el.textContent.trim(); return s === it("airports.empty") ? "NO TRAFFIC" : s === it("airports.loaderror") ? "" : "RADAR STANDBY"; }],
      ["al-empty", el => (el.textContent.trim() === it("airlines.loaderror") ? "" : "NO TRAFFIC")]];
    for (const [id, labelOf] of hosts){
      const el = document.getElementById(id);
      if (!el) continue;
      const upd = () => {
        const lab = el.hidden ? "" : labelOf(el);
        el.classList.toggle("mo-radar-host", !!lab);
        if (lab) el.dataset.moRadar = lab; else delete el.dataset.moRadar;
      };
      upd();
      new MutationObserver(upd).observe(el, { attributes: true, attributeFilter: ["hidden"], childList: true, characterData: true, subtree: true });
    }
    const grid = document.getElementById("fleet-grid");
    if (grid){
      const box = document.createElement("div");
      box.className = "mo-empty mo-radar-host";
      box.dataset.moRadar = "NO TRAFFIC";
      box.hidden = true;
      box.setAttribute("role", "status");
      grid.after(box);
      let rendered = false;
      const upd = () => { box.textContent = tx("noFleet"); box.hidden = !rendered || grid.children.length > 0; };
      new MutationObserver(() => { rendered = true; upd(); }).observe(grid, { childList: true });
      document.addEventListener("langchange", upd);
    }
  }

  /* ─────────── D3 飛進比較匣 ─────────── */
  function flyToTray(){
    document.addEventListener("click", e => {
      const b = e.target.closest && e.target.closest(".apt-row-cmp");
      if (!b || b.getAttribute("aria-pressed") === "true") return;
      const from = b.getBoundingClientRect(), id = b.dataset.cmpId;
      requestAnimationFrame(() => requestAnimationFrame(() => {
        // 比較匣已滿等情況沒有真的加入，就不飛
        const now = document.querySelector(`.apt-row-cmp[data-cmp-id="${CSS.escape(id || "")}"]`);
        if (now && now.getAttribute("aria-pressed") !== "true") return;
        const tray = document.querySelector("#apt-cmp-tray:not([hidden]), #al-cmp-tray:not([hidden])");
        if (!tray) return;
        const chips = tray.querySelectorAll(".apt-cmp-chip"), chip = chips[chips.length - 1] || tray;
        const to = chip.getBoundingClientRect();
        if (!to.width) return;
        const fly = document.createElement("div");
        fly.className = "mo-fly";
        fly.setAttribute("aria-hidden", "true");
        fly.innerHTML = PLANE + "<span></span>";
        fly.lastChild.textContent = ((chip.querySelector("b") || {}).textContent || "").trim();
        document.body.appendChild(fly);
        const fw = fly.offsetWidth, fh = fly.offsetHeight;
        const x0 = from.left + from.width / 2 - fw / 2, y0 = from.top + from.height / 2 - fh / 2;
        const x1 = to.left + to.width / 2 - fw / 2, y1 = to.top + to.height / 2 - fh / 2;
        const DUR = 720;
        fly.animate([
          { transform: `translate(${x0}px, ${y0}px) scale(.8)`, opacity: 0 },
          { transform: `translate(${(x0 + x1) / 2}px, ${Math.min(y0, y1) - 110}px) scale(1.1)`, opacity: 1, offset: .5 },
          { transform: `translate(${x1}px, ${y1}px) scale(.7)`, opacity: .3 }], { duration: DUR, easing: "cubic-bezier(.5,0,.3,1)", fill: "forwards" })
          .finished.then(() => fly.remove(), () => fly.remove());
        if (chip !== tray){
          chip.animate([{ opacity: 0 }, { opacity: 0, offset: .9 }, { opacity: 1 }], { duration: DUR });
          chip.animate([{ scale: 1 }, { scale: 1.12 }, { scale: 1 }], { duration: 300, delay: DUR, easing: EASE });
        }
      }));
    }, true);
  }

  /* ─────────── G1 塔台廣播：從頂端滑入的提示（window.SkyTower.say），取代各頁零散的提示框 ─────────── */
  let towerEl = null, towerTimer = 0;
  function towerSay(msg, ms = 2600){
    if (!towerEl){
      towerEl = document.createElement("div");
      towerEl.className = "mo-tower";
      towerEl.setAttribute("role", "status");
      towerEl.setAttribute("aria-live", "polite");
      towerEl.innerHTML = `<b>TOWER</b><span></span>`;
      document.body.appendChild(towerEl);
    }
    towerEl.lastChild.textContent = msg;
    towerEl.classList.remove("show");
    void towerEl.offsetWidth;
    towerEl.classList.add("show");
    clearTimeout(towerTimer);
    towerTimer = setTimeout(() => towerEl.classList.remove("show"), ms);
  }
  window.SkyTower = { say: towerSay };
  /* G3 斷線廣播：網路中斷時塔台廣播 NORDO（無線電失聯），恢復時廣播 RADIO CONTACT */
  function radioWatch(){
    addEventListener("offline", () => towerSay(tx("nordo"), 5000));
    addEventListener("online", () => towerSay(tx("contact")));
    if (navigator.onLine === false) towerSay(tx("nordo"), 5000);
  }
  // 機場／航空公司「加入比較」：真的加入或移出後才廣播，並附目前件數
  function towerCompare(){
    document.addEventListener("click", e => {
      const b = e.target.closest && e.target.closest(".apt-row-cmp");
      if (!b) return;
      const id = b.dataset.cmpId, was = b.getAttribute("aria-pressed") === "true";
      requestAnimationFrame(() => requestAnimationFrame(() => {
        const now = document.querySelector(`.apt-row-cmp[data-cmp-id="${CSS.escape(id || "")}"]`);
        const on = now ? now.getAttribute("aria-pressed") === "true" : !was;
        if (on === was) return;
        const n = document.querySelectorAll("#apt-cmp-chips .apt-cmp-chip, #al-cmp-chips .apt-cmp-chip").length;
        towerSay(on ? `${tx("cmpAdded")} · ${n}` : tx("cmpRemoved"));
      }));
    }, true);
  }

  /* ─────────── H2 首頁 METAR 電傳打字：頁尾捲進畫面時逐字打出，帶閃爍游標 ─────────── */
  function metarType(){
    const box = $("footer .metar"), code = $("#metar"), dec = $("#metarDecode");
    if (!box || !code || !dec || !("IntersectionObserver" in window)) return;
    if (box.getBoundingClientRect().top < innerHeight) return;    // 一進頁面就看得到（很短的視窗）就不打字
    box.classList.add("mo-metar-wait");
    const io = new IntersectionObserver(es => {
      if (!es.some(en => en.isIntersecting)) return;
      io.disconnect();
      const full = code.textContent;
      let i = 0, shown = "";
      code.textContent = "";
      box.classList.remove("mo-metar-wait");
      code.classList.add("mo-typing");
      dec.style.opacity = "0";
      const finish = () => {
        code.classList.remove("mo-typing");
        if (code.textContent === shown && shown !== full) code.textContent = full;
        dec.style.opacity = "";
        dec.animate([{ opacity: 0, translate: "0 6px" }, { opacity: 1, translate: "none" }], { duration: 500, easing: EASE });
      };
      const tick = () => {
        if (code.textContent !== shown) return finish();          // home.js 重畫了（例如換語言），直接顯示新內容
        i += Math.random() < .3 ? 2 : 1;
        shown = full.slice(0, i);
        code.textContent = shown;
        if (i < full.length) setTimeout(tick, full[i - 1] === " " ? 75 : 26);
        else finish();
      };
      setTimeout(tick, 240);
    }, { threshold: .6 });
    io.observe(box);
  }

  /* ─────────── H3 首頁航線數字滾動：換一組航線時，代碼逐字翻牌、距離／航時／高度從舊數字滾到新數字 ─────────── */
  function rollHud(){
    const AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
    const roll = (el, st, from, to) => {
      const nTo = to.match(/\d[\d,]*/g) || [], nFrom = from.match(/\d[\d,]*/g) || [];
      const letters = !nTo.length, t0 = performance.now(), DUR = 820;
      const step = now => {
        const p = Math.min(1, (now - t0) / DUR), e = 1 - Math.pow(1 - p, 3);
        let out = to;
        if (p < 1 && letters){
          const settle = Math.floor(p * (to.length + 5)) - 5;    // 由左到右逐字定格
          out = [...to].map((ch, i) => (i <= settle || !/[A-Z0-9]/.test(ch) ? ch : AZ[Math.random() * 26 | 0])).join("");
        } else if (p < 1 && nFrom.length === nTo.length){
          let k = 0;
          out = to.replace(/\d[\d,]*/g, tok => {
            const a = +nFrom[k++].replace(/,/g, ""), b = +tok.replace(/,/g, ""), v = Math.round(a + (b - a) * e);
            const s = tok.includes(",") ? v.toLocaleString("en-US") : String(v);
            return /^0\d/.test(tok) ? s.padStart(tok.length, "0") : s;
          });
        }
        st.shown = out;
        el.textContent = out;
        if (p < 1) st.raf = requestAnimationFrame(step);
      };
      st.raf = requestAnimationFrame(step);
    };
    for (const id of ["hudRoute", "hudDist", "hudTime", "hudFl"]){
      const el = document.getElementById(id);
      if (!el) continue;
      el.style.fontVariantNumeric = "tabular-nums";
      const st = { final: el.textContent, shown: el.textContent, raf: 0 };
      new MutationObserver(() => {
        const now = el.textContent;
        if (now === st.shown) return;                                // 自己寫的中間值
        const from = st.final;
        st.final = st.shown = now;
        cancelAnimationFrame(st.raf);
        if (from && from !== now && from !== "—") roll(el, st, from, now);
      }).observe(el, { childList: true, characterData: true, subtree: true });
    }
  }

  /* ─────────── L1 機尾牆翻出：切到機尾牆（或一進頁面就是機尾牆）時，畫面內的尾翼依序翻出來 ─────────── */
  function tailFlip(){
    const list = document.getElementById("al-list");
    if (!list) return;
    let wasTails = false;
    new MutationObserver(() => {
      const tails = list.classList.contains("al-tails"), enter = tails && !wasTails;
      wasTails = tails;
      if (!enter) return;
      let n = 0;
      for (const row of list.children){
        const fin = row.querySelector(".al-fin"), r = row.getBoundingClientRect();
        if (!fin || r.top > innerHeight || r.bottom < 0) continue;
        fin.animate([{ rotate: "y -100deg", opacity: 0 }, { rotate: "y 14deg", opacity: 1, offset: .7 }, { rotate: "y 0deg", opacity: 1 }],
          { duration: 640, delay: Math.min(n++, 28) * 35, easing: "cubic-bezier(.3,.7,.2,1)", fill: "backwards" });
      }
    }).observe(list, { childList: true });
  }

  /* ─────────── F3 比較頁規格比例條：同單位的數值列，在數值下方畫比例長條，捲進畫面時長出來 ─────────── */
  function specBars(){
    const table = document.getElementById("cmp-table");
    if (!table) return;
    const NUM = /^\D{0,3}?(\d[\d,]*(?:\.\d+)?)\s*([^\d\s（(,，、／/~–\-][^\s（(,，、／/]*)?/;
    const apply = () => {
      for (const tr of table.querySelectorAll("tr[data-spec-row]")){
        if (tr.hasAttribute("data-same") || tr.dataset.moBars) continue;
        const cells = [...tr.querySelectorAll("td.val")];
        const vals = cells.map(td => { const m = td.textContent.match(NUM); return m ? { v: parseFloat(m[1].replace(/,/g, "")), u: m[2] || "" } : null; });
        const ok = vals.filter(Boolean);
        if (ok.length < 2) continue;
        const unit = ok[0].u;
        if ((!unit && tr.dataset.specRow !== "3") || ok.some(x => x.u !== unit)) continue;   // 沒單位（如年份）不畫，座位數例外
        const max = Math.max(...ok.map(x => x.v));
        if (!(max > 0)) continue;
        tr.dataset.moBars = "1";
        cells.forEach((td, i) => {
          if (!vals[i]) return;
          const bar = document.createElement("span");
          bar.className = "mo-bar" + (vals[i].v === max ? " max" : "");
          bar.setAttribute("aria-hidden", "true");
          bar.style.setProperty("--w", (vals[i].v / max).toFixed(4));
          td.appendChild(bar);
        });
      }
    };
    apply();
    new MutationObserver(apply).observe(table, { childList: true });
  }

  /* ─────────── V1 3D 檢視器載入的 N1 轉速錶：載入中指針像引擎起動一樣爬升，模型就緒時到 100% ─────────── */
  function n1Gauge(){
    const ov = document.getElementById("overlay"), msg = document.getElementById("overlay-msg"), tag = ov && ov.querySelector(".tag");
    if (!ov || !msg || ov.classList.contains("hidden")) return;
    const R = 44, pt = a => { const r = a * Math.PI / 180; return `${(60 + R * Math.sin(r)).toFixed(2)} ${(60 - R * Math.cos(r)).toFixed(2)}`; };
    const ticks = Array.from({ length: 11 }, (_, i) => {
      const a = (-135 + 27 * i) * Math.PI / 180, r1 = i % 5 ? 36 : 33;
      return `<line x1="${(60 + r1 * Math.sin(a)).toFixed(1)}" y1="${(60 - r1 * Math.cos(a)).toFixed(1)}" x2="${(60 + 40 * Math.sin(a)).toFixed(1)}" y2="${(60 - 40 * Math.cos(a)).toFixed(1)}"/>`;
    }).join("");
    const g = document.createElement("div");
    g.className = "mo-n1";
    g.setAttribute("aria-hidden", "true");
    g.innerHTML = `<svg viewBox="0 0 120 120"><path class="mo-n1-track" d="M${pt(-135)} A${R} ${R} 0 1 1 ${pt(135)}" pathLength="100"/>` +
      `<path class="mo-n1-fill" d="M${pt(-135)} A${R} ${R} 0 1 1 ${pt(135)}" pathLength="100"/><g class="mo-n1-ticks">${ticks}</g>` +
      `<line class="mo-n1-red" x1="${pt(135).split(" ")[0]}" y1="${pt(135).split(" ")[1]}" x2="${(60 + 36 * Math.sin(135 * Math.PI / 180)).toFixed(1)}" y2="${(60 - 36 * Math.cos(135 * Math.PI / 180)).toFixed(1)}"/>` +
      `<line class="mo-n1-needle" x1="60" y1="64" x2="60" y2="22"/><circle class="mo-n1-hub" cx="60" cy="60" r="4.5"/></svg>` +
      `<div class="mo-n1-read"><span>N1</span><b>0.0</b><small>%</small></div><div class="mo-n1-phase">STARTER</div>`;
    ov.insertBefore(g, msg);
    const fill = g.querySelector(".mo-n1-fill"), needle = g.querySelector(".mo-n1-needle"), read = g.querySelector("b"), phase = g.querySelector(".mo-n1-phase");
    const show = pct => {
      fill.style.strokeDasharray = `${pct.toFixed(2)} 100`;
      needle.setAttribute("transform", `rotate(${(-135 + 2.7 * pct).toFixed(2)} 60 60)`);
      read.textContent = pct.toFixed(1);
      phase.textContent = pct >= 99.5 ? "STABLE" : pct < 15 ? "STARTER" : pct < 45 ? "IGNITION" : "SPOOL UP";
    };
    const t0 = performance.now();
    let state = "load", endFrom = 0, endT = 0, cur = 0;
    const step = now => {
      if (state === "error") return;
      if (tag && tag.textContent.trim() === "LOAD ERROR"){ state = "error"; show(0); phase.textContent = "START ABORTED"; return; }
      if (state === "load" && ov.classList.contains("hidden")){ state = "done"; endFrom = cur; endT = now; }
      if (state === "load") cur = 92 * (1 - Math.exp(-(now - t0) / 1600)) + (RM ? 0 : Math.sin(now / 90) * .25);
      else cur = Math.min(100, endFrom + (100 - endFrom) * Math.min(1, (now - endT) / 380));
      show(Math.max(0, cur));
      if (state === "load" || cur < 100) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }

  /* ─────────── F5 機型家族航路：家族捲進畫面時，一條航跡依序連過每個次型號，小飛機沿線飛到最後一型 ───────────
     航路畫在膠囊上方（弧線），換行處像出界再從下一行左側進場；經過的膠囊依序亮起。減少動態時只畫靜態航路。 */
  function variantsRoute(){
    const NS = "http://www.w3.org/2000/svg";
    const rows = [...document.querySelectorAll(".fam .var-chips")].filter(r => r.querySelectorAll(".v-chip").length >= 2);
    if (!rows.length) return;
    const geom = row => {
      const chips = [...row.querySelectorAll(".v-chip")];
      const pts = chips.map(c => ({ x: c.offsetLeft + c.offsetWidth / 2, y: c.offsetTop - 7 }));
      let d = `M${pts[0].x} ${pts[0].y}`;
      const marks = [0];
      for (let i = 1; i < pts.length; i++){
        const a = pts[i - 1], b = pts[i];
        d += Math.abs(a.y - b.y) < 4 ? ` Q${(a.x + b.x) / 2} ${a.y - 13} ${b.x} ${b.y}` : ` L${a.x + 22} ${a.y} M${b.x - 22} ${b.y} L${b.x} ${b.y}`;
        marks.push(d);
      }
      return { chips, d, marks };
    };
    const setup = row => {
      row.classList.add("mo-route");
      const svg = document.createElementNS(NS, "svg");
      svg.setAttribute("class", "mo-route-svg");
      svg.setAttribute("aria-hidden", "true");
      // 航線跟隨換行後的容器。量 scrollHeight 會把 SVG 自己的預設高度也算進去。
      svg.setAttribute("width", "100%");
      svg.setAttribute("height", "100%");
      svg.innerHTML = `<path class="mo-route-plan" pathLength="1"/><path class="mo-route-flown" pathLength="1"/><path class="mo-route-probe"/>`;
      row.prepend(svg);
      const plane = document.createElement("span");
      plane.className = "mo-route-plane";
      plane.setAttribute("aria-hidden", "true");
      plane.innerHTML = PLANE;
      row.appendChild(plane);
      const [plan, flown, probe] = svg.querySelectorAll("path");
      let g = null;
      const layout = () => {
        g = geom(row);
        plan.setAttribute("d", g.d);
        flown.setAttribute("d", g.d);
        plane.style.offsetPath = `path("${g.d}")`;
      };
      layout();
      if ("ResizeObserver" in window) new ResizeObserver(layout).observe(row);
      if (RM){ flown.style.strokeDashoffset = "0"; return; }
      const fly = () => {
        // 每個次型號在整條航路上的位置（用量測路徑長度換算），飛機經過時讓膠囊亮一下
        const total = flown.getTotalLength();
        const at = g.marks.map((m, i) => { if (!i) return 0; probe.setAttribute("d", m); return probe.getTotalLength() / total; });
        const DUR = Math.min(3200, 500 + 330 * (g.chips.length - 1));
        flown.animate([{ strokeDashoffset: 1 }, { strokeDashoffset: 0 }], { duration: DUR, easing: "cubic-bezier(.45,.05,.55,.95)", fill: "forwards" });
        plane.animate([{ offsetDistance: "0%", opacity: 0 }, { opacity: 1, offset: .08 }, { opacity: 1, offset: .9 }, { offsetDistance: "100%", opacity: 0 }],
          { duration: DUR + 250, easing: "cubic-bezier(.45,.05,.55,.95)", fill: "forwards" });
        g.chips.forEach((c, i) => c.animate([{ scale: 1 }, { scale: 1.07, offset: .4 }, { scale: 1 }],
          { duration: 420, delay: at[i] * DUR, easing: EASE }));
      };
      if (!("IntersectionObserver" in window)){ flown.style.strokeDashoffset = "0"; return; }
      const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)){ io.disconnect(); fly(); } }, { threshold: .7 });
      io.observe(row);
    };
    rows.forEach(setup);
  }

  /* ─────────── K1 小知識的 FMC 畫面：詳情裡的「小知識」補充改成駕駛艙 FMC 螢幕的綠字，打開時逐字打出 ─────────── */
  function fmcType(){
    const el = document.getElementById("kn-view-fact");
    if (!el) return;
    el.classList.add("mo-fmc");
    if (RM) return;
    let shown = null, timer = 0;
    new MutationObserver(() => {
      const full = el.textContent;
      if (full === shown) return;                       // 自己打的中間值
      clearTimeout(timer);
      if (!full){ shown = null; return; }
      el.style.minHeight = el.offsetHeight + "px";      // 先保留完整內容的高度，打字時對話框不會一直變高
      let i = 0;
      shown = "";
      el.textContent = "";
      el.classList.add("mo-typing");
      const done = () => { el.classList.remove("mo-typing"); el.style.minHeight = ""; };
      const tick = () => {
        if (el.textContent !== shown) return done();
        i += /[\x00-\x7f]/.test(full[i] || "") ? 2 : 1;   // 英數兩個一組，中日文一個字一格
        shown = full.slice(0, i);
        el.textContent = shown;
        if (i < full.length) timer = setTimeout(tick, 20); else done();
      };
      timer = setTimeout(tick, 300);
    }).observe(el, { childList: true, characterData: true, subtree: true });
  }

  /* ─────────── K2 小知識儀表通電自檢：儀表捲進畫面時，指針先掃到底再回到示範值；滑鼠移上或聚焦時再檢查一次 ───────────
     [選擇器, 動作, 相對示範位置的關鍵影格]：rotate 單位為度，x 為水平位移（px）。指針以 line 的起點為軸，其餘以錶面中心為軸。 */
  const SELFTEST = {
    asi: [[".kn-needle", "rotate", [-115, 95, 0]]],                                     // 零點 40° → 極速 250° → 示範值
    alt: [[".kn-needle-long", "rotate", [-660, 0]], [".kn-needle-short", "rotate", [-60, 0]]],
    vsi: [[".kn-needle", "rotate", [-65, 105, 0]]],                                     // 9 點鐘 0 fpm → 爬升滿刻度
    adf: [[".kn-needle", "rotate", [-470, 0]]],                                         // 繞一圈找電台
    standby: [[".kn-needle", "rotate", [-200, 25, 0]]],
    radalt: [[".kn-needle", "rotate", [-90, 18, 0]]],
    ai: [["g[clip-path]", "rotate", [-28, 9, 0]]],                                      // 陀螺儀豎立、地平線回正
    efis: [[".kn-ai-horizon", "rotate", [-25, 8, 0]]],
    hdg: [[".kn-hdg-letter", "rotate", [-120, 14, 0]]],
    tc: [[".kn-tc-wing", "rotate", [-18, 6, 0]], [".kn-tc-ball", "x", [14, -5, 0]]],
    dme: []
  };
  const DIGITS = { dme: 0, radalt: 2500 };      // 數字窗從這個值跑到示範值（無線電高度像進場時往下數）
  const gaugeIO = !RM && "IntersectionObserver" in window ? new IntersectionObserver(es => {
    for (const en of es) if (en.isIntersecting){ gaugeIO.unobserve(en.target); selfTest(en.target); }
  }, { threshold: .6 }) : null;
  function registerGauge(svg){
    const item = svg.closest(".kn-item");
    if (seen.has(svg) || !item || !SELFTEST[item.dataset.topic]) return;
    seen.add(svg);
    gaugeIO.observe(svg);
    item.addEventListener("pointerenter", () => selfTest(svg));
    item.addEventListener("focus", () => selfTest(svg));
  }
  function selfTest(svg){
    if (svg._moTest) return;
    const id = svg.closest(".kn-item").dataset.topic, DUR = 1300;
    svg._moTest = true;
    setTimeout(() => { svg._moTest = false; }, DUR);
    SELFTEST[id].forEach(([sel, kind, vals]) => svg.querySelectorAll(sel).forEach(el => {
      const line = el.matches("line");
      el.style.transformOrigin = `${line ? el.getAttribute("x1") : 95}px ${line ? el.getAttribute("y1") : 95}px`;
      const frames = vals.map(v => ({ [kind === "x" ? "translate" : "rotate"]: kind === "x" ? `${v}px 0` : `${v}deg`, easing: "cubic-bezier(.45,0,.25,1)" }));
      if (frames.length === 3) frames[1].offset = .48;
      el.animate(frames, { duration: DUR });
    }));
    const txt = id in DIGITS && svg.querySelector(".kn-kollsman-txt");
    if (!txt) return;
    const fin = txt.textContent, to = parseFloat(fin), from = DIGITS[id], dec = (fin.split(".")[1] || "").length, t0 = performance.now();
    const step = now => {
      const p = Math.min(1, (now - t0) / DUR);
      txt.textContent = p < 1 ? (from + (to - from) * (1 - Math.pow(1 - p, 3))).toFixed(dec) : fin;
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }

  /* ─────────── P1 衛星圖從高空下降（機場詳情）─────────── */
  function satDescent(){
    const host = document.getElementById("apt-p-sat");
    if (!host) return;
    const done = new WeakSet();
    new MutationObserver(() => {
      const box = host.querySelector(".apt-sat"), img = box && box.querySelector("canvas, img");
      if (!img || done.has(box)) return;
      done.add(box);
      const DUR = 1600, ease = "cubic-bezier(.2,.7,.2,1)";
      img.animate([{ transform: "scale(1.5)", filter: "blur(10px)", opacity: .35 }, { transform: "none", filter: "blur(0)", opacity: 1 }],
        { duration: DUR, easing: ease });
      const tag = document.createElement("span");
      tag.className = "mo-sat-alt";
      tag.setAttribute("aria-hidden", "true");
      box.appendChild(tag);
      const t0 = performance.now();
      const step = now => {
        if (!tag.isConnected) return;
        const p = Math.min(1, (now - t0) / DUR), ft = Math.round(10000 * Math.pow(1 - p, 2) / 50) * 50;
        tag.textContent = ft > 0 ? `ALT ${ft.toLocaleString("en-US")} FT` : "GND";
        if (p < 1) requestAnimationFrame(step);
        else tag.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 400, delay: 500, fill: "forwards" }).finished.then(() => tag.remove(), () => {});
      };
      requestAnimationFrame(step);
    }).observe(host, { childList: true, subtree: true });
  }

  /* ─────────── D4 跑道進近燈（觸控裝置沒有 hover：點跑道卡片播 3 秒）─────────── */
  function rabbitTap(){
    document.addEventListener("click", e => {
      const card = e.target.closest && e.target.closest(".rw-card");
      if (!card || !card.querySelector(".rw-als")) return;
      card.classList.add("mo-rabbit");
      clearTimeout(card._moRabbit);
      card._moRabbit = setTimeout(() => card.classList.remove("mo-rabbit"), 3000);
    });
  }

  /* ─────────── D1 撥桿開關的「喀」聲（座艙音效開啟時）─────────── */
  let tickCtx = null;
  function toggleTick(){
    document.addEventListener("change", e => {
      if (!e.target.matches || !e.target.matches(".cmp-difftoggle input")) return;
      try {
        if (localStorage.getItem("hangar_sound") !== "on") return;
        tickCtx = tickCtx || new AudioContext();
        const o = tickCtx.createOscillator(), g = tickCtx.createGain(), now = tickCtx.currentTime;
        o.type = "square";
        o.frequency.value = e.target.checked ? 1900 : 1300;
        g.gain.setValueAtTime(.06, now);
        g.gain.exponentialRampToValueAtTime(.0001, now + .04);
        o.connect(g).connect(tickCtx.destination);
        o.start(now); o.stop(now + .05);
      } catch (err) {}
    });
  }

  /* ─────────── E1 3D 檢視頁切換機型：標題下方的上一架／下一架，在標題區左右滑也能切換 ───────────
     順序與機隊頁預設相同（依名稱），只含有 3D 模型的機型。畫面其他地方的拖曳仍是旋轉模型。 */
  function viewerNav(){
    const id = new URLSearchParams(location.search).get("model"), brand = $(".v-header .brand");
    if (!id || !brand) return;
    fetch("data/fleet.json?v=525").then(r => r.json()).then(f => {
      const list = f.aircraft.filter(a => a.has3d !== false).sort((a, b) => a.name.localeCompare(b.name));
      const i = list.findIndex(a => a.id === id);
      if (i < 0 || list.length < 2) return;
      const prev = list[(i - 1 + list.length) % list.length], next = list[(i + 1) % list.length];
      const nav = document.createElement("nav");
      nav.className = "mo-mnav";
      nav.innerHTML = `<a class="mo-mprev" rel="prev"><span aria-hidden="true">‹</span><b></b></a><a class="mo-mnext"><b></b><span aria-hidden="true">›</span></a>`;
      const [pa, na] = nav.querySelectorAll("a");
      pa.href = "viewer.html?model=" + encodeURIComponent(prev.id);
      na.href = "viewer.html?model=" + encodeURIComponent(next.id);
      pa.querySelector("b").textContent = prev.name;
      na.querySelector("b").textContent = next.name;
      const label = () => {
        nav.setAttribute("aria-label", `${tx("prev")} / ${tx("next")}`);
        pa.title = `${tx("prev")}：${prev.name}`;
        na.title = `${tx("next")}：${next.name}`;
      };
      label();
      document.addEventListener("langchange", label);
      brand.appendChild(nav);
      // 在標題區（含這一列）左右滑：往左滑下一架、往右滑上一架；點連結會走 js/transition.js 的換頁過場
      let sx = 0, sy = 0, st = 0;
      brand.addEventListener("touchstart", e => { const p = e.touches[0]; sx = p.clientX; sy = p.clientY; st = Date.now(); }, { passive: true });
      brand.addEventListener("touchend", e => {
        const p = e.changedTouches[0], dx = p.clientX - sx, dy = p.clientY - sy;
        if (Math.abs(dx) > 50 && Math.abs(dy) < 40 && Date.now() - st < 700) (dx < 0 ? na : pa).click();
      });
    }).catch(() => {});
  }

  /* ─────────── 啟動 ─────────── */
  const FULL = !["viewer", "cockpit-a359", "editor", "404"].includes(page);
  if (page === "viewer"){ arriveZoom(); ready(viewerNav); ready(n1Gauge); }
  ready(() => {
    radioWatch();
    if (FULL){
      altimeter();
      runway();
      phonetic();
      radar();
      rabbitTap();
      toggleTick();
      towerCompare();
      specBars();
      if (!RM){
        reorder(); departZoom(); flyToTray(); satDescent(); tailFlip();
        if (page === "index"){ metarType(); rollHud(); }
      }
      if (page === "variants") variantsRoute();
      if (page === "knowledge") fmcType();
      if (page !== "index") document.querySelectorAll("h1[data-i18n]").forEach(h => setTimeout(() => flapTitle(h), 80));
    }
    scan();
    new MutationObserver(queueScan).observe(document.body, { childList: true, subtree: true });
  });
})();
