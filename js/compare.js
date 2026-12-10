"use strict";
/* ═══════════════════════════════════════════════
   機型比較：選多架 → 抓 specifications → 並排成表
   同一列數值不同時以琥珀色標示差異
   ═══════════════════════════════════════════════ */

let fleet = null;
const dataCache = {};   // id → data json
let selected = [];      // 目前比較的機型 id 陣列

const $ = id => document.getElementById(id);

(async () => {
  fleet = await (await fetch("data/fleet.json?v=259")).json();
  fleet.aircraft.sort((a, b) => a.name.localeCompare(b.name, "en", { numeric: true, sensitivity: "base" }));

  // 初始：網址帶 ?ids=a320,b738 或預設兩架
  const urlIds = (new URLSearchParams(location.search).get("ids") || "").split(",").filter(Boolean);
  selected = urlIds.length ? urlIds : ["a320", "b738"];
  selected = selected.filter(id => fleet.aircraft.some(a => a.id === id));
  if (!selected.length) selected = [fleet.aircraft[0].id];

  await Promise.all(selected.map(loadData));
  I18N.apply();
  renderPickers();
  renderTable();

  $("btn-theme").addEventListener("click", () => window.HangarTheme.toggle());

  I18N.mountSelector($("btn-lang"));
  document.addEventListener("langchange", () => {
    I18N.apply(); renderPickers(); renderTable();
  });

  const btnUnit = $("btn-unit");
  const syncUnit = () => { btnUnit.textContent = I18N.UNIT_NAMES[I18N.getUnit()]; };
  syncUnit();
  btnUnit.addEventListener("click", () => I18N.cycleUnit());
  document.addEventListener("unitchange", () => { syncUnit(); renderTable(); });

  $("cmp-diff").addEventListener("change", e => {
    const wrap = $("cmp-table-wrap");
    const left = wrap.scrollLeft;
    const toolbarBottom = document.querySelector(".cmp-topbar").getBoundingClientRect().bottom;
    const rows = [...$("cmp-table").querySelectorAll("[data-spec-row]:not([hidden])")];
    const anchor = rows.find(row => row.getBoundingClientRect().bottom > toolbarBottom);
    const top = anchor?.getBoundingClientRect().top;
    const preserveRow = anchor && rows[0].getBoundingClientRect().top <= toolbarBottom;
    diffOnly = e.target.checked;
    applyDifferenceFilter();
    wrap.scrollLeft = left;
    syncCompareOverflow();
    if (!preserveRow) return;
    const index = Number(anchor.dataset.specRow);
    const remaining = [...$("cmp-table").querySelectorAll("[data-spec-row]:not([hidden])")];
    const replacement = remaining.find(row => Number(row.dataset.specRow) >= index) || remaining.at(-1);
    if (!replacement) return;
    window.scrollBy({top:replacement.getBoundingClientRect().top - top, behavior:"instant"});
  });
  $("cmp-table-wrap").addEventListener("scroll", syncCompareOverflow, {passive:true});
  const observer = new ResizeObserver(syncCompareOverflow);
  observer.observe($("cmp-table-wrap"));
  observer.observe($("cmp-table"));
})();

function syncCompareOverflow(){
  const wrap = $("cmp-table-wrap");
  const max = wrap.scrollWidth - wrap.clientWidth;
  const hint = $("cmp-scroll-hint");
  hint.hidden = max <= 1;
  hint.querySelector(".cmp-scroll-directions").textContent =
    wrap.scrollLeft <= 1 ? "→" : wrap.scrollLeft >= max - 1 ? "←" : "← →";
  wrap.tabIndex = hint.hidden ? -1 : 0;
}
function applyDifferenceFilter(){
  const rows = [...$("cmp-table").tBodies[0]?.rows || []];
  let hasVisibleRow = false;
  for (const row of rows.reverse()){
    if (row.classList.contains("cat-row")){
      row.hidden = !hasVisibleRow;
      hasVisibleRow = false;
    } else {
      row.hidden = diffOnly && row.hasAttribute("data-same");
      hasVisibleRow ||= !row.hidden;
    }
  }
}
let diffOnly = false;

async function loadData(id){
  if (dataCache[id]) return dataCache[id];
  const d = await (await fetch(`data/${id}.json?v=183`)).json();
  dataCache[id] = d;
  return d;
}

function craftMeta(id){ return fleet.aircraft.find(a => a.id === id); }

// 從 specifications.尺寸 取出以公尺為單位的數值
function dimM(id, label){
  const rows = (dataCache[id] && dataCache[id].specifications && dataCache[id].specifications["尺寸"]) || [];
  const r = rows.find(x => x[0] === label);
  if (!r) return null;
  const m = String(r[1]).match(/([\d.]+)\s*m(?![m²³a-z])/);   // 公尺，排除 mm/m²/m³
  return m ? parseFloat(m[1]) : null;
}

// ── 尺寸比例對照（同比例側影，附成人參考） ──
function renderSizeCompare(){
  const host = $("cmp-size");
  const COLORS = ["#3d95ff", "#ffb547", "#3fcf9a", "#a98bff"];   // 分類色：第一架用站內主色藍，其餘維持高辨識度
  const items = selected.map((id, i) => ({
    id, name: craftMeta(id).name, color: COLORS[i % COLORS.length],
    L: dimM(id, "全長"), H: dimM(id, "機高")
  })).filter(a => a.L && a.H);
  if (items.length < 2){ host.innerHTML = ""; return; }

  const HUMAN = 1.8;
  const maxL = Math.max(...items.map(a => a.L));
  const maxH = Math.max(...items.map(a => a.H));
  const vbW = 960, labelW = 156, padR = 24, drawW = vbW - labelW - padR;
  const pxPerM = Math.min(drawW / maxL, 120 / maxH);   // 長度或高度取較嚴者，兩軸同比例
  const rowSlot = maxH * pxPerM + 30;

  const silhouette = (a, yb) => {
    const w = a.L * pxPerM, h = a.H * pxPerM, x0 = labelW;
    const fb = yb - h * 0.06, ft = fb - Math.max(h * 0.32, 5);   // 機身上下緣
    const finX = x0 + w * 0.80;
    return `
      <path d="M ${x0 + w * 0.03},${fb} Q ${x0},${(fb + ft) / 2} ${x0 + w * 0.11},${ft}
               L ${x0 + w},${ft} L ${x0 + w},${fb} Z" fill="${a.color}" opacity="0.9"/>
      <path d="M ${finX},${ft} L ${x0 + w},${yb - h} L ${x0 + w},${ft} Z" fill="${a.color}" opacity="0.9"/>`;
  };

  let y = 6, body = "";
  items.forEach(a => {
    const yb = y + rowSlot - 22;
    body += `<text x="${labelW - 12}" y="${yb - 8}" text-anchor="end" class="cs-name">${a.name}</text>
             <text x="${labelW - 12}" y="${yb + 8}" text-anchor="end" class="cs-dim">${a.L} m</text>
             ${silhouette(a, yb)}`;
    y += rowSlot;
  });
  // 成人參考
  const yb = y + 30;
  const hh = HUMAN * pxPerM, hw = Math.max(hh * 0.28, 3), hx = labelW;
  body += `<text x="${labelW - 12}" y="${yb - 4}" text-anchor="end" class="cs-dim">${I18N.t("compare.size.human")}</text>
           <circle cx="${hx + hw / 2}" cy="${yb - hh + hw * 0.5}" r="${hw * 0.5}" fill="var(--muted)"/>
           <rect x="${hx + hw * 0.2}" y="${yb - hh + hw}" width="${hw * 0.6}" height="${hh - hw}" rx="${hw * 0.3}" fill="var(--muted)"/>`;

  host.innerHTML = `<div class="cs-head">${I18N.t("compare.size")}</div>
    <svg viewBox="0 0 ${vbW} ${y + 48}" class="cs-svg" preserveAspectRatio="xMidYMid meet">${body}</svg>`;
}

// ── 俯視比例疊圖（2026-12）：assets/silhouettes 的俯視剪影（機頭朝上、透明背景）換算成同一比例，機頭對齊疊放。
//   剪影 PNG 的縮放各自不同，所以載入後用 alpha 量出翼展實際佔幾個像素，再用 data/silhouettes.json 的翼展（公尺）換算。
//   每架剪影的元素會保留，換機型時既有剪影以 CSS transition 平滑縮放，新加入的淡入。顏色與上方側影相同。
let silData = null, topObserved = false;
const silBoxes = {};
function silMeasure(file){
  return silBoxes[file] || (silBoxes[file] = new Promise(resolve => {
    const img = new Image();
    img.onload = () => {
      const c = document.createElement("canvas"); c.width = img.width; c.height = img.height;
      const g = c.getContext("2d"); g.drawImage(img, 0, 0);
      const d = g.getImageData(0, 0, c.width, c.height).data;
      let x0 = c.width, x1 = -1, y0 = c.height, y1 = -1;
      for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++)
        if (d[(y * c.width + x) * 4 + 3] > 40){ if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
      resolve(x1 > x0 ? { size: img.width, x0, x1, y0, y1 } : null);
    };
    img.onerror = () => resolve(null);
    img.src = file;
  }));
}
async function renderTopCompare(){
  const host = $("cmp-top");
  if (!host) return;
  if (!silData){ try { silData = await (await fetch("data/silhouettes.json?v=259")).json(); } catch { silData = {}; } }
  const COLORS = ["#3d95ff", "#ffb547", "#3fcf9a", "#a98bff"];
  const want = selected.slice();
  const items = (await Promise.all(want.map(async (id, i) => {
    const s = silData[id];
    if (!s || !s.span) return null;
    const file = `assets/silhouettes/${s.s}.png?v=1`, b = await silMeasure(file);
    if (!b) return null;
    const mpp = s.span / (b.x1 - b.x0 + 1);   // 每個 PNG 像素代表幾公尺
    return { id, name: craftMeta(id).name, color: COLORS[i % COLORS.length], file, b, mpp, span: s.span, len: (b.y1 - b.y0 + 1) * mpp };
  }))).filter(Boolean);
  if (want.join() !== selected.join()) return;   // 等圖片時又換了機型，交給下一次重畫
  if (items.length < 2){ host.hidden = true; host.querySelectorAll(".ct-sil").forEach(el => el.remove()); return; }
  host.hidden = false;
  if (!host.querySelector(".ct-stage"))
    host.innerHTML = `<div class="cs-head"></div><div class="ct-stage" aria-hidden="true"></div><div class="ct-legend"></div><p class="ct-note"></p>`;
  host.querySelector(".cs-head").textContent = I18N.t("compare.top");
  host.querySelector(".ct-note").textContent = I18N.t("compare.top.note");
  const stage = host.querySelector(".ct-stage");
  const W = stage.clientWidth || 600, H = stage.clientHeight || 300, PAD = 14;
  const maxSpan = Math.max(...items.map(a => a.span)), maxLen = Math.max(...items.map(a => a.len));
  const ppm = Math.min((W - PAD * 2) / maxSpan, (H - PAD * 2) / maxLen);   // 每公尺幾個 CSS 像素
  const keep = new Set();
  // 面積大的先畫（在下層），小的疊在上面看得到
  items.slice().sort((a, b) => b.span * b.len - a.span * a.len).forEach((a, z) => {
    keep.add(a.id);
    let el = stage.querySelector(`.ct-sil[data-id="${CSS.escape(a.id)}"]`);
    const fresh = !el;
    if (fresh){ el = document.createElement("div"); el.className = "ct-sil"; el.dataset.id = a.id; stage.appendChild(el); }
    const px = a.b.size * a.mpp * ppm;   // 整張 PNG 在這個比例下的邊長
    el.style.width = el.style.height = px + "px";
    el.style.left = (W - px) / 2 + "px";
    el.style.top = (PAD - a.b.y0 * a.mpp * ppm) + "px";   // 機頭（剪影最上緣）對齊
    el.style.zIndex = z;
    el.style.setProperty("--c", a.color);
    el.style.webkitMaskImage = el.style.maskImage = `url("${a.file}")`;
    if (fresh) el.animate([{ opacity: 0, scale: .7 }, { opacity: 1, scale: 1 }], { duration: 520, easing: "cubic-bezier(.22,.61,.36,1)" });
  });
  stage.querySelectorAll(".ct-sil").forEach(el => { if (!keep.has(el.dataset.id)) el.remove(); });
  const legend = host.querySelector(".ct-legend");
  legend.textContent = "";
  items.forEach(a => {
    const row = document.createElement("span"), sw = document.createElement("i"), small = document.createElement("small");
    sw.style.background = a.color;
    small.textContent = `${a.span} m`;
    row.append(sw, a.name + " ", small);
    legend.appendChild(row);
  });
  if (!topObserved && "ResizeObserver" in window){
    topObserved = true;
    let lastW = W;
    new ResizeObserver(() => { const w = stage.clientWidth; if (Math.abs(w - lastW) > 2){ lastW = w; renderTopCompare(); } }).observe(stage);
  }
}

// ── 選擇器 ──
function renderPickers(){
  const wrap = $("cmp-pickers");
  wrap.innerHTML = "";
  selected.forEach((id, i) => {
    const input = document.createElement("input");
    input.placeholder = I18N.t("fleet.search");
    wrap.appendChild(input);
    AircraftPicker.mount(input, fleet.aircraft, id, async nextId => {
      selected[i] = nextId;
      await loadData(nextId);
      syncUrl(); renderTable();
    });
  });
  if (selected.length < 4){
    const add = document.createElement("button");
    add.className = "cmp-add";
    add.textContent = I18N.t("compare.add");
    add.addEventListener("click", async () => {
      const next = fleet.aircraft.find(a => !selected.includes(a.id));
      if (!next) return;
      selected.push(next.id);
      await loadData(next.id);
      syncUrl(); renderPickers(); renderTable();
    });
    wrap.appendChild(add);
  }
}

function syncUrl(){
  history.replaceState(null, "", `?ids=${selected.join(",")}`);
}

// ── 比較表 ──
function renderTable(){
  const table = $("cmp-table");
  table.style.setProperty("--aircraft-count", selected.length);
  const empty = $("cmp-empty");
  renderSizeCompare();
  renderTopCompare();
  if (!selected.length){ table.innerHTML = ""; empty.style.display = "block"; return; }
  empty.style.display = "none";

  // 收集所有出現過的規格分類與項目（以第一架的順序為主，補上其他架多出的）
  const catOrder = [];
  const catRows = {};   // cat → [label,...]（去重保序）
  selected.forEach(id => {
    const spec = dataCache[id].specifications || {};
    for (const [cat, rows] of Object.entries(spec)){
      if (!catRows[cat]){ catRows[cat] = []; catOrder.push(cat); }
      rows.forEach(([label]) => {
        if (!catRows[cat].includes(label)) catRows[cat].push(label);
      });
    }
  });

  // 快速查表：id → cat → label → value
  const lookup = {};
  selected.forEach(id => {
    lookup[id] = {};
    const spec = dataCache[id].specifications || {};
    for (const [cat, rows] of Object.entries(spec)){
      lookup[id][cat] = {};
      rows.forEach(([label, val]) => { lookup[id][cat][label] = val; });
    }
  });

  // 表頭
  let html = '<colgroup><col class="cmp-label-column">' +
    '<col class="cmp-aircraft-column">'.repeat(selected.length) + '</colgroup><thead><tr><th></th>';
  selected.forEach(id => {
    const m = craftMeta(id);
    html += `<th scope="col"><div class="craft-head">
      <img class="thumb" src="${m.thumb}" alt="${m.name}">
      <h2>${m.name}</h2>
      <div class="mfr">${m.manufacturer.toUpperCase()}</div>
      <div>
        <button class="remove" data-id="${id}">${I18N.t("compare.remove")}</button>
        <a class="view-link" href="viewer.html?model=${id}">3D ↗</a>
      </div>
    </div></th>`;
  });
  html += "</tr></thead><tbody>";

  // 基本資訊列（來自 fleet）
  html += catBlock(I18N.t("compare.basic"), [
    [I18N.t("compare.mfr"), id => craftMeta(id).manufacturer],
    [I18N.t("compare.category"), id => I18N.field(craftMeta(id).category)],
    [I18N.t("compare.firstflight"), id => craftMeta(id).firstFlight],
    [I18N.t("compare.seats"), id => craftMeta(id).seats],
  ]);

  // 詳細規格各分類
  let specRow = 4;
  catOrder.forEach(cat => {
    let rowsHtml = "";
    catRows[cat].forEach(label => {
      const rowIndex = specRow++;
      const vals = selected.map(id => (lookup[id][cat] && lookup[id][cat][label]) || null);
      const strVals = vals.map(v => v == null ? null : I18N.specValue(I18N.field(v)));
      const allSame = strVals.every(v => v === strVals[0]);
      rowsHtml += `<tr data-spec-row="${rowIndex}"${allSame ? " data-same" : ""}><th scope="row" class="label-cell">${I18N.spec(I18N.field(label))}</th>`;
      strVals.forEach(v => {
        if (v == null) rowsHtml += `<td class="val na">—</td>`;
        else rowsHtml += `<td class="val${!allSame ? " diff" : ""}">${v}</td>`;
      });
      rowsHtml += "</tr>";
    });
    if (rowsHtml)
      html += `<tr class="cat-row"><td colspan="${selected.length + 1}">${I18N.spec(cat)}</td></tr>` + rowsHtml;
  });

  html += "</tbody>";
  table.innerHTML = html;
  applyDifferenceFilter();
  syncCompareOverflow();

  // 綁定移除
  table.querySelectorAll(".remove").forEach(btn => {
    btn.addEventListener("click", () => {
      selected = selected.filter(x => x !== btn.dataset.id);
      if (!selected.length) selected = [fleet.aircraft[0].id];
      syncUrl(); renderPickers(); renderTable();
    });
  });
}

// 產生一組來自 fleet 的資訊列（getter 版）
function catBlock(catName, rows){
  let rowsHtml = "";
  rows.forEach(([label, getter], index) => {
    const vals = selected.map(getter);
    const allSame = vals.every(v => v === vals[0]);
    rowsHtml += `<tr data-spec-row="${index}"${allSame ? " data-same" : ""}><th scope="row" class="label-cell">${label}</th>`;
    vals.forEach(v => {
      if (v == null || v === "—") rowsHtml += `<td class="val na">—</td>`;
      else rowsHtml += `<td class="val${!allSame ? " diff" : ""}">${v}</td>`;
    });
    rowsHtml += "</tr>";
  });
  if (!rowsHtml) return "";
  return `<tr class="cat-row"><td colspan="${selected.length + 1}">${catName}</td></tr>` + rowsHtml;
}
