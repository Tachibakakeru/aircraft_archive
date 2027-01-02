"use strict";
/* ═══════════════════════════════════════════════
   主題切換（深色 / 淺色），偏好存 localStorage
   在 <html> 上加 data-theme="light"，CSS 依此覆蓋變數
   ═══════════════════════════════════════════════ */
(function(){
  // Keep unchanged models in the PWA cache. A new outline also changes the card and silhouette.
  const updatedSideGear = new Set(["h175", "seamax"]);
  const updatedWheelBays = new Set("m350 m500 citation citationm2 cj1 cj2 cj4 citationcj4 citationxls ascend arrow3 vl3".split(" "));
  const updatedGear = new Set("dh8a dh8b dh8c crj100 crj200 bonanza p180 erj135 erj140 erj145 sb20 sf34 stemmes12 f70 f100 ssj100 m350 m500".split(" "));
  const updatedHighlift = new Set("f70 f100 a380 b772 b772er b77l b773 b77w b77f b77wsf b779 b788 b789 b78x b731 b732 b733 b734 b735 an124 da50".split(" "));
  const updatedControls = new Set("b731 b732 atr72 atr72f l410uvp fireboss ssj100 p180 pac750 b461 bae146 b463 rj70 rj85 rj100 b717 dc10 md11 sf34 f8x emb203 a300b2 a300b4 dhc6300g dhc6-400 a342 a343 a345 a346 a359 a380 a338 a339 a35k b744 b762 b779 b78x tu214 il963".split(" "));
  const updatedFins = new Set("citation citationm2 citationcj3 citationcj4 citationxls citationlat citationlong c750 c750p ascend p180 calidus b721 b721c b721qc b727 b722a b722f atr72 atr72f vl3 da40".split(" "));
  const updatedWings = new Set("bn2 slinghw vl3 fdf2 an28 an38 b772 b772er b77l atr422 atr423 atr4232 atr424 atr42 atr426 atr72 atr72f".split(" "));
  const updatedTips = new Set("a342 a343 a345 a346 a380 il963 b764 f50 p180 ascend da40".split(" "));
  const updatedFans = new Set("a332 a332p2f a333 a338 a339 a345 a346 a359 a35k a380 b752 b753 belugaxl c750 c750p erj135 erj140 erj145".split(" "));
  const revisedEntries = new Set("citation citationxls citationlat citationlong denali p180 ascend".split(" "));
  const revised582 = new Set("b762 b763 b764 b763f b763bcf b772 b773 b788 b789 crj700 crj900 c909 b779 b78x cbj909 f70 f100".split(" "));
  window.aircraftAssetVersion = (id, fallback = 557) =>
    revised582.has(id) ? 582 :
    revisedEntries.has(id) ? 581 :
    id === "f8x" ? 580 :
    id === "phenom100ex" ? 579 :
    updatedFans.has(id) ? 578 :
    (id === "denali" || id === "h160") ? 576 : updatedSideGear.has(id) ? 575 : updatedWheelBays.has(id) ? 574 : updatedGear.has(id) ? 573 : updatedHighlift.has(id) ? 572 : updatedControls.has(id) ? 571 : updatedFins.has(id) ? 570 : updatedWings.has(id) ? 569 : updatedTips.has(id) ? 568 : id === "a321n" ? 567 : fallback;

  const KEY = "hangar_theme";
  const saved = localStorage.getItem(KEY);
  // 首次依系統偏好，之後尊重使用者選擇
  const initial = saved || (window.matchMedia &&
    window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark");
  document.documentElement.setAttribute("data-theme", initial);

  window.HangarTheme = {
    get(){ return document.documentElement.getAttribute("data-theme"); },
    set(t){
      document.documentElement.setAttribute("data-theme", t);
      localStorage.setItem(KEY, t);
    },
    // 舷窗遮光板（2026-12，樣式在 css/motion.css）：變暗時新畫面由上往下拉下，變亮時舊畫面往上收起。
    // 3D 檢視器切換後要立刻讀新顏色，View Transition 會延後套用，所以不用；減少動態效果時也直接切換。
    toggle(){
      const next = this.get() === "light" ? "dark" : "light";
      const html = document.documentElement;
      const plain = !document.startViewTransition || document.body.classList.contains("viewer") ||
        (window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches && localStorage.getItem("hangar_motion") !== "full");
      if (plain){ this.set(next); return next; }
      const cls = next === "dark" ? "mo-shade-down" : "mo-shade-up";
      html.classList.add(cls);
      const vt = document.startViewTransition(() => this.set(next));
      vt.ready.catch(() => {});   // 分頁在背景時瀏覽器會略過動畫（仍會切換主題），不要留下未處理的錯誤
      vt.finished.catch(() => {}).then(() => html.classList.remove(cls));
      return next;
    }
  };

  // PWA 離線快取（頁面自身路徑作為 scope，避免子路徑部署時跑掉）
  if ("serviceWorker" in navigator)
    navigator.serviceWorker.register("sw.js").catch(() => {});

  // 連回機隊列表的連結（不論是 viewer.html 等頁面的「← FLEET」麵包屑，
  // 還是 distance.html／airlines.html 工具列上的「✈️ 飛行器圖鑑」）原本
  // 都寫死 href="fleet.html"，點回去會遺失離開機隊列表時的搜尋／篩選
  // 狀態（跟瀏覽器「上一頁」不同，這是頁面自己的連結，網址本來就沒有
  // 帶查詢字串可還原）。fleet.html 每次篩選狀態變動時會把查詢字串存進
  // sessionStorage，這裡讀回來接到「所有」連到 fleet.html 的連結後面，
  // 不限定樣式或 class，讓從任何頁面回機隊列表都能停留在原本的搜尋結果。
  function restoreFleetBackLink(){
    const q = sessionStorage.getItem("hangar_fleet_query");
    if (!q) return;
    document.querySelectorAll('a[href="fleet.html"]').forEach(a => {
      a.href = "fleet.html?" + q;
    });
  }
  if (document.readyState === "loading")
    document.addEventListener("DOMContentLoaded", restoreFleetBackLink);
  else restoreFleetBackLink();
})();
