"use strict";
/* ═══════════════════════════════════════════════
   機型對比：兩架機型逐部位並排對比
   直接讀取既有 data/<id>.json 的 parts（name/summary/fact/images），
   不另建資料結構——編輯照片/文字沿用 editor.html 既有機制。
   ═══════════════════════════════════════════════ */

const PART_ORDER = ["overview", "cockpit", "windshield", "fuselage", "rct", "engine", "wingtip", "wing", "vstab", "hstab", "gear"];
const $ = id => document.getElementById(id);
const F = v => I18N.field(v);

let fleet = null;
const dataCache = {};
let idA = "b738", idB = "a320";
let pickerA = null, pickerB = null;

(async () => {
  fleet = await (await fetch("data/fleet.json?v=302")).json();
  fleet.aircraft.sort((a, b) => a.name.localeCompare(b.name, "en", { numeric: true, sensitivity: "base" }));

  const params = new URLSearchParams(location.search);
  const pa = params.get("a"), pb = params.get("b");
  if (pa && fleet.aircraft.some(x => x.id === pa)) idA = pa;
  if (pb && fleet.aircraft.some(x => x.id === pb)) idB = pb;
  if (!fleet.aircraft.some(x => x.id === idA)) idA = fleet.aircraft[0].id;
  if (!fleet.aircraft.some(x => x.id === idB)) idB = fleet.aircraft[1] ? fleet.aircraft[1].id : fleet.aircraft[0].id;

  await Promise.all([loadData(idA), loadData(idB)]);
  I18N.apply();
  renderPickers();
  render();
  entrance();

  $("btn-theme").addEventListener("click", () => window.HangarTheme.toggle());
  I18N.mountSelector($("btn-lang"));
  document.addEventListener("langchange", () => { I18N.apply(); renderPickers(); render(); });
})();

async function loadData(id){
  if (dataCache[id]) return dataCache[id];
  const d = await (await fetch(`data/${id}.json?v=${["a321xlr", "a321n", "e190e2", "atr72f", "b37m", "b38m", "b39m", "b3xm", "e175", "e195e2", "c919", "a35k", "a338", "a339", "b78x", "b779", "b77f", "b763f", "c909", "c5a", "c5b", "c5c", "g500", "g600", "g700", "global5500", "global6500", "global7500", "cl650", "g400", "g800", "cl3500", "global8000", "c172", "c182", "c182t", "c206", "c208", "c208b", "archerlx", "archerdx", "da20", "da40", "kodiak900", "sr20", "sr22", "sr22t", "p2010", "pmentor", "velise", "slingtsi", "rv10", "rv14", "citationm2", "citationcj3", "citationcj4", "citationxls", "citationlat", "citationlong", "m350", "m500", "pilot100i", "bonanza"].includes(id) ? 302 : id === "a319n" ? 273 : id === "a320n" ? 271 : 183}`)).json();
  dataCache[id] = d;
  return d;
}

function craftMeta(id){ return fleet.aircraft.find(a => a.id === id); }

function syncUrl(){
  history.replaceState(null, "", `?a=${idA}&b=${idB}`);
}

function renderPickers(){
  if (!pickerA) pickerA = AircraftPicker.mount($("vs-pick-a"), fleet.aircraft, idA, async id => {
    idA = id; await loadData(id); syncUrl(); render(); entrance("a");
  });
  if (!pickerB) pickerB = AircraftPicker.mount($("vs-pick-b"), fleet.aircraft, idB, async id => {
    idB = id; await loadData(id); syncUrl(); render(); entrance("b");
  });
  pickerA.set(idA);
  pickerB.set(idB);
}

function craftHeadHtml(id){
  const m = craftMeta(id);
  return `<div class="vs-head">
    <img class="vs-head-thumb" src="${m.thumb}" alt="${m.name}">
    <h2>${m.name}</h2>
    <div class="vs-head-mfr">${m.manufacturer.toUpperCase()}</div>
    <a class="vs-head-link" href="viewer.html?model=${id}">3D ↗</a>
  </div>`;
}

function partCardHtml(id, pid){
  const d = dataCache[id];
  const part = d.parts && d.parts[pid];
  if (!part){
    return `<div class="vs-card vs-card-empty">
      <div class="vs-empty-msg">${I18N.t("versus.noparts")}</div>
      <a class="vs-card-edit" href="editor.html?model=${id}">${I18N.t("versus.edit")}</a>
    </div>`;
  }
  const images = part.images || [];
  const imgHtml = images.length
    ? `<div class="vs-card-gallery">${images.map(img => `<figure class="vs-card-fig">
        <img src="${img.src}" alt="${F(img.caption) || F(part.name)}" loading="lazy">
        ${(F(img.caption) || img.source) ? `<figcaption>${F(img.caption) || ""}${img.source ? `<a href="${img.source}" target="_blank" rel="noopener noreferrer">${I18N.t("media.source")}</a>` : ""}${img.licenseUrl && img.license ? `<a href="${img.licenseUrl}" target="_blank" rel="noopener noreferrer">${img.license}</a>` : ""}</figcaption>` : ""}
      </figure>`).join("")}</div>`
    : `<div class="vs-card-fig vs-card-fig-empty">${I18N.t("versus.noimage")}</div>`;
  const summary = F(part.summary) || "";
  const fact = F(part.fact) || "";
  const bullets = part.bullets || [];
  return `<div class="vs-card">
    ${imgHtml}
    <p class="vs-card-summary">${summary}</p>
    ${bullets.length ? `<div class="vs-card-clues"><b>${I18N.t("versus.clues")}</b><ul>${bullets.map(x => `<li>${F(x)}</li>`).join("")}</ul></div>` : ""}
    ${fact ? `<p class="vs-card-fact" data-ico="bulb">${fact}</p>` : ""}
    <a class="vs-card-view" href="viewer.html?model=${id}&part=${pid}">${I18N.t("versus.viewpart")}</a>
    <a class="vs-card-edit" href="editor.html?model=${id}">${I18N.t("versus.edit")}</a>
  </div>`;
}

function partNameFor(pid){
  const da = dataCache[idA], db = dataCache[idB];
  const pa = da.parts && da.parts[pid], pb = db.parts && db.parts[pid];
  return F((pa && pa.name) || (pb && pb.name)) || pid;
}

function render(){
  $("vs-heads").innerHTML = `<div class="vs-head-spacer"></div>${craftHeadHtml(idA)}${craftHeadHtml(idB)}<div class="vs-clash" aria-hidden="true">VS</div>`;

  let html = "";
  PART_ORDER.forEach(pid => {
    const da = dataCache[idA].parts, db = dataCache[idB].parts;
    if (!(da && da[pid]) && !(db && db[pid])) return;   // 兩邊都沒有這個部位就整列略過
    html += `<div class="vs-row">
      <div class="vs-row-label">${partNameFor(pid)}</div>
      ${partCardHtml(idA, pid)}
      ${partCardHtml(idB, pid)}
    </div>`;
  });
  $("vs-rows").innerHTML = html;
}

/* F6 VS 進場：兩架機型從左右兩側滑進來對峙，中間的「VS」隨後重重蓋下；換其中一架時只有那一側重新進場。
   減少動態效果（html.mo-rm，由 js/motion.js 設定）時不播。 */
function entrance(side){
  if (document.documentElement.classList.contains("mo-rm")) return;
  const heads = $("vs-heads").querySelectorAll(".vs-head");
  const lag = document.querySelector(".tx") ? 700 : 0;   // 換頁過場的布幕還蓋著時，等它滑開一大半再進場（js/transition.js）
  [[heads[0], -1, "a"], [heads[1], 1, "b"]].forEach(([el, dir, s]) => {
    if (!el || (side && side !== s)) return;
    el.animate([
      { translate: `${dir * 70}px 0`, opacity: 0 },
      { translate: `${dir * -6}px 0`, opacity: 1, offset: .72 },
      { translate: "0 0" }
    ], { duration: 640, delay: lag + (!side && dir > 0 ? 90 : 0), easing: "cubic-bezier(.2,.8,.2,1)", fill: "backwards" });
  });
  const vs = $("vs-heads").querySelector(".vs-clash");   // 兩張機型卡交界上的 VS 徽章
  if (vs) vs.animate([
    { scale: 2.8, opacity: 0, rotate: "-12deg" },
    { scale: .88, opacity: 1, rotate: "0deg", offset: .7 },
    { scale: 1 }
  ], { duration: 460, delay: lag + (side ? 281 : 480), easing: "cubic-bezier(.4,0,.7,1)", fill: "backwards" });
}
