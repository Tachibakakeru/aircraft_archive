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
    next: { zh: "下一架", en: "Next", ja: "次の機種" },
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
    snap = { t: performance.now(), m: new Map() };
    for (const sel of LISTS){
      const list = $(sel);
      if (!list) continue;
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
    fetch("data/fleet.json?v=259").then(r => r.json()).then(f => {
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
  if (page === "viewer"){ arriveZoom(); ready(viewerNav); }
  ready(() => {
    if (FULL){
      altimeter();
      runway();
      phonetic();
      radar();
      rabbitTap();
      toggleTick();
      if (!RM){ reorder(); departZoom(); flyToTray(); }
      if (page !== "index") document.querySelectorAll("h1[data-i18n]").forEach(h => setTimeout(() => flapTitle(h), 80));
    }
    scan();
    new MutationObserver(queueScan).observe(document.body, { childList: true, subtree: true });
  });
})();
