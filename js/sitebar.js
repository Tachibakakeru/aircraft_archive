"use strict";
/* ═══════════════════════════════════════════════
   全站頂部導覽列（2026-11 改版，樣式見 css/style.css 的「全站導覽列」）
   - 在子頁最上方插入「SKY ARCHIVE」品牌＋四個資料庫連結，並標出目前所在的資料庫。
   - 把頁面原有的語言（#btn-lang）、單位（#btn-unit）、主題（#btn-theme）按鈕「搬進」導覽列：
     搬移 DOM 節點會保留原本綁定的事件，所以各頁程式不用改。
   - 3D 檢視器（body.viewer）是全螢幕場景，不插入導覽列。
   依賴 js/i18n.js（home.nav.* 與 home.brand 字串）。
   ═══════════════════════════════════════════════ */
(function(){
  const LINKS = [
    { href:"fleet.html",     key:"home.nav.fleet",     pages:["fleet.html","viewer.html","compare.html","versus.html","variants.html","editor.html"] },
    { href:"airports.html",  key:"home.nav.airports",  pages:["airports.html","distance.html"] },
    { href:"airlines.html",  key:"home.nav.airlines",  pages:["airlines.html"] },
    { href:"knowledge.html", key:"home.nav.knowledge", pages:["knowledge.html"] }
  ];
  const LOGO = '<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="18.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M6 25 Q20 6 34 18" fill="none" stroke="currentColor" stroke-width="1.6" stroke-dasharray="2 3"/><path fill="currentColor" transform="translate(13 9) scale(.6) rotate(55 12 12)" d="M21 16v-2l-8-5V3.5c0-.83-.67-1.5-1.5-1.5S10 2.67 10 3.5V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5l8 2.5z"/></svg>';
  const t = k => (typeof I18N !== "undefined" ? I18N.t(k) : k);
  const icons = ["cube", "route", "tail", "bulb"];

  function label(bar){
    bar.querySelector(".site-brand small").textContent = t("home.brand");
    bar.querySelectorAll(".site-nav-label").forEach((text, i) => { text.textContent = t(LINKS[i].key); });
  }

  function build(){
    if (document.body.classList.contains("viewer") || document.querySelector(".site-bar")) return;
    const page = (location.pathname.split("/").pop() || "index").toLowerCase().replace(/(?:\.html)?$/, ".html");
    const bar = document.createElement("header");
    bar.className = "site-bar";
    bar.innerHTML = `<div class="site-bar-in">
      <a class="site-brand" href="index.html">${LOGO}<span><b>SKY ARCHIVE</b><small></small></span></a>
      <nav class="site-nav" aria-label="SKY ARCHIVE">${LINKS.map((l, i) =>
        `<a href="${l.href}"${l.pages.includes(page) ? ' aria-current="page"' : ""}><span class="site-nav-icon" data-ico="${icons[i]}" aria-hidden="true"></span><span class="site-nav-label"></span><span class="site-nav-arrow" aria-hidden="true">↗</span></a>`).join("")}</nav>
      <div class="site-tools"><button type="button" class="site-clock" data-skyclock="compact" data-tzpicker></button></div>
    </div>`;
    document.body.prepend(bar);
    document.body.classList.add("has-site-bar");
    label(bar);
    const clk = bar.querySelector(".site-clock");
    clk.title = t("sky.tz.change");
    if (typeof SkyTime !== "undefined") SkyTime.renderClocks();

    const tools = bar.querySelector(".site-tools");
    ["btn-lang", "btn-unit", "btn-theme"].forEach(id => {
      const el = document.getElementById(id);
      if (!el) return;
      const from = el.parentElement;
      el.classList.add("site-tool");
      tools.appendChild(el);
      // 原工具列若只剩空白（例如距離計算頁），整列移除，避免留下空卡片
      if (from && from !== tools && !from.children.length && !from.textContent.trim()) from.remove();
    });
    document.addEventListener("langchange", () => { label(bar); clk.title = t("sky.tz.change"); });
  }

  /* ── 工具列整合（2026-12）：機隊、機場、航空公司頁的「篩選」「工具」按鈕各展開一個抽屜（.tb-drawer），一次只開一個；
     再按一次、Esc 或點工具列外面就收起。收起時抽屜設為 inert，Tab 不會跑進看不見的控制項。
     篩選按鈕上的數字＝篩選抽屜裡目前生效的設定數（data-tb-count 的隱藏欄位也算、data-tb-skip 不算，例如機場國家篩選）；各頁程式改了值（例如從網址還原）後呼叫 SkyToolbar.sync()。
     動畫與版面在 css/style.css 的「工具列整合」。 ── */
  function toolbar(){
    const bar = document.querySelector(".fleet-toolbar.tb");
    if (!bar) return;
    const toggles = [...bar.querySelectorAll(".tb-toggle")];
    const drawerOf = b => document.getElementById(b.getAttribute("aria-controls"));
    const isOpen = b => b.getAttribute("aria-expanded") === "true";
    const set = (b, open) => {
      const d = drawerOf(b);
      b.setAttribute("aria-expanded", String(open));
      d.classList.toggle("open", open);
      d.inert = !open;
      clearTimeout(d.settleTimer);
      d.classList.remove("settled");     // 展開動畫結束後才讓內容可以超出抽屜（例如國家建議清單）
      if (open) d.settleTimer = setTimeout(() => d.classList.add("settled"), 380);
    };
    toggles.forEach(b => {
      const d = drawerOf(b);
      d.inert = true;
      d.querySelectorAll(".tb-panel > *").forEach((el, i) => el.style.setProperty("--i", i));
      b.addEventListener("click", () => {
        const open = !isOpen(b);
        toggles.forEach(o => { if (o !== b && isOpen(o)) set(o, false); });
        set(b, open);
      });
    });
    // 工具抽屜裡按了開視窗的按鈕（比較、新增）就收起抽屜；連結會換頁，不用處理
    bar.addEventListener("click", e => {
      if (e.target.closest("button.tb-strip")) toggles.forEach(b => { if (isOpen(b)) set(b, false); });
    });
    document.addEventListener("keydown", e => {
      const b = e.key === "Escape" && toggles.find(isOpen);
      if (!b || !bar.contains(document.activeElement)) return;
      set(b, false);
      b.focus();
    });
    document.addEventListener("pointerdown", e => {
      if (!bar.contains(e.target)) toggles.forEach(b => { if (isOpen(b)) set(b, false); });
    });
    const badge = bar.querySelector(".tb-badge"), filt = badge && drawerOf(badge.closest(".tb-toggle"));
    const sync = () => {
      if (!filt) return;
      const n = [...filt.querySelectorAll("select, input")].filter(el => (el.type !== "hidden" || el.hasAttribute("data-tb-count")) && !el.hasAttribute("data-tb-skip") && !el.closest("[hidden]") &&
        (el.tagName === "SELECT" ? el.selectedIndex > 0 : el.type === "checkbox" ? el.checked : el.value.trim() !== "")).length;
      if (badge.textContent === String(n || "")) return;
      badge.textContent = n || "";
      badge.hidden = !n;
      if (n && !document.documentElement.classList.contains("mo-rm"))
        badge.animate([{ rotate: "x 90deg", opacity: .2 }, { rotate: "x 0deg", opacity: 1 }], { duration: 320, easing: "cubic-bezier(.3,.7,.3,1.3)" });
    };
    bar.addEventListener("input", sync);
    bar.addEventListener("change", sync);
    window.SkyToolbar = { sync };
    sync();
  }

  function init(){ build(); toolbar(); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
