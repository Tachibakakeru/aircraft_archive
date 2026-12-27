"use strict";
/* ═══════════════════════════════════════════════
   機場與跑道 — 搜尋、篩選、機場明細（依國家整批載入）
   資料來源：OurAirports（Public Domain），見 tools/build_airports.py
   全量匯入：85,716 座機場、48,096 條跑道，未篩選類別或代號。
   ═══════════════════════════════════════════════ */

const $ = id => document.getElementById(id);
const MAX_RESULTS = 200;
const GLOBE_MAX = 3000;   // 地球標點上限，跟清單的 200 筆上限脫鉤（球體上稀疏點位不吃效能）

let AIRPORTS = [];
let COUNTRIES = {};
let CITY_NAMES = {};   // "city|country" → {zh, ja}（見 data/city_names.json 產生腳本）
const detailCache = {};   // country code → { ident: {lat,lon,elev,region,runways} }

// 城市層級的中／日文名稱查詢：城市名稱常見於多國（如 Richmond 美加澳南非
// 都有），一律連同國家代碼比對，避免把美國小鎮誤翻成同名的外國大城市；
// 「小地名, 大地名」寫法（如東京都各區 "Minato, Tokyo"）比對不到完整字串時，
// 退而比對逗號後的部分。只收錄有普遍認定譯名的世界主要城市／各國首都，
// 沒收錄的城市維持原文，不機翻猜測。
function cityLocalName(city, country){
  if (!city) return null;
  let hit = CITY_NAMES[`${city}|${country}`];
  if (!hit && city.includes(",")){
    const tail = city.split(",").pop().trim();
    hit = CITY_NAMES[`${tail}|${country}`];
  }
  return hit || null;
}

/* ── 機場⇄航空公司交叉連結：反查「以此機場為樞紐的航空公司」──
   資料來自 data/airline_geo.json（航空公司頁面用同一份離線比對結果），
   兩份小檔案惰性載入，只有真的開到有對應資料的機場才會抓公司名稱清單。 */
let HUB_INDEX = null;      // icao → [airlineId, ...]
let AIRLINE_NAMES = null;  // airlineId → { name, nameZh }
async function loadHubIndex(){
  if (HUB_INDEX) return HUB_INDEX;
  HUB_INDEX = {};
  try {
    const res = await fetch("data/airline_geo.json?v=139");
    const geo = res.ok ? await res.json() : {};
    Object.entries(geo).forEach(([airlineId, g]) => {
      (g.hubs || []).forEach(h => {
        (HUB_INDEX[h.icao] = HUB_INDEX[h.icao] || []).push(airlineId);
      });
    });
  } catch { /* 交叉連結為附加功能，載入失敗不影響機場頁主要功能 */ }
  return HUB_INDEX;
}
async function loadAirlineNames(){
  if (AIRLINE_NAMES) return AIRLINE_NAMES;
  AIRLINE_NAMES = {};
  try {
    const res = await fetch("data/airlines.json?v=139");
    const data = res.ok ? await res.json() : { airlines: [] };
    data.airlines.forEach(a => { AIRLINE_NAMES[a.id] = a; });
  } catch { /* 同上 */ }
  return AIRLINE_NAMES;
}

const CUSTOM_APT_KEY = "hangar_apt_custom";
function loadCustomAirports(){ try { return JSON.parse(localStorage.getItem(CUSTOM_APT_KEY) || "[]"); } catch { return []; } }
function saveCustomAirports(arr){ localStorage.setItem(CUSTOM_APT_KEY, JSON.stringify(arr)); }

const FAV_KEY = "hangar_apt_favs";
let FAVS = new Set(JSON.parse(localStorage.getItem(FAV_KEY) || "[]"));
function isFav(id){ return FAVS.has(id); }
function toggleFav(id){
  FAVS.has(id) ? FAVS.delete(id) : FAVS.add(id);
  localStorage.setItem(FAV_KEY, JSON.stringify([...FAVS]));
}

/* ── 加入比較（最多 4 座，就地開全頁彈窗比較，跟機型比較頁完全分開） ── */
const CMP_KEY = "hangar_apt_compare";
let CMP_LIST = JSON.parse(localStorage.getItem(CMP_KEY) || "[]");
function isInCompare(id){ return CMP_LIST.includes(id); }
function toggleCompare(id){
  if (CMP_LIST.includes(id)) CMP_LIST = CMP_LIST.filter(x => x !== id);
  else if (CMP_LIST.length < 4) CMP_LIST.push(id);
  else { alert(I18N.t("airports.cmp.limit")); return; }
  localStorage.setItem(CMP_KEY, JSON.stringify(CMP_LIST));
  renderCompareTray();
  if (!$("apt-cmp-modal").hidden) renderAptCmpPickers();
}
function renderCompareTray(){
  const tray = $("apt-cmp-tray");
  tray.hidden = !CMP_LIST.length;
  if (!CMP_LIST.length) return;
  // 2026-11：比較清單改為疊放的「登機證存根」（樣式在 css/airports.css「登機證式比較清單」）
  $("apt-cmp-chips").innerHTML = CMP_LIST.map((id, i) => {
    const a = AIRPORTS.find(x => x.id === id);
    const code = a ? (a.iata || a.icao || a.id) : id, sub = a ? (a.city || a.name || "") : "";
    return `<span class="apt-cmp-chip bp-stub"><span class="bp-k">${I18N.t("bp.pass")} ${i + 1}</span><b>${escapeHTML(code)}</b><small>${escapeHTML(sub)}</small><button data-id="${id}" title="${I18N.t("compare.remove")}" aria-label="${I18N.t("compare.remove")}" data-ico="x"></button></span>`;
  }).join("");
  $("apt-cmp-chips").querySelectorAll("button").forEach(b =>
    b.addEventListener("click", () => toggleCompare(b.dataset.id)));
}

let aptCmpDiffOnly = false;
const APT_CMP_TYPE_RANK = {
  large_airport: 0, medium_airport: 1, small_airport: 2,
  seaplane_base: 3, heliport: 4, balloonport: 5, closed: 6,
};
function aptCmpSearchScore(a, q){
  const typeRank = APT_CMP_TYPE_RANK[a.type] ?? 7;
  const name = a.name.toLowerCase();
  if ((a.icao && a.icao.toLowerCase() === q) || (a.iata && a.iata.toLowerCase() === q)) return typeRank;
  if (name.startsWith(q)) return 10 + typeRank;
  return 20 + typeRank;
}

function openAptCmpModal(){
  $("apt-cmp-modal").hidden = false;
  renderAptCmpPickers();
}
function closeAptCmpModal(){ $("apt-cmp-modal").hidden = true; }

function renderAptCmpPickers(){
  const wrap = $("apt-cmp-pickers");
  wrap.innerHTML = "";
  CMP_LIST.forEach((id, i) => {
    const meta = AIRPORTS.find(a => a.id === id);
    const box = document.createElement("div");
    box.className = "apt-cmp-picker";
    box.innerHTML = `
      <input type="text" class="apt-cmp-search" value="${meta ? meta.name.replace(/"/g, "&quot;") : ""}"
        placeholder="${I18N.t("compare.apt.search")}" autocomplete="off">
      <div class="apt-cmp-suggest" hidden></div>`;
    const input = box.querySelector(".apt-cmp-search");
    const suggest = box.querySelector(".apt-cmp-suggest");
    input.addEventListener("input", () => {
      const q = input.value.trim().toLowerCase();
      if (!q){ suggest.hidden = true; return; }
      const matches = AIRPORTS
        .filter(a =>
          a.name.toLowerCase().includes(q) ||
          (a.icao && a.icao.toLowerCase().includes(q)) ||
          (a.iata && a.iata.toLowerCase().includes(q)))
        .sort((a, b) => aptCmpSearchScore(a, q) - aptCmpSearchScore(b, q))
        .slice(0, 8);
      if (!matches.length){ suggest.hidden = true; return; }
      suggest.innerHTML = matches.map(a =>
        `<div class="apt-cmp-opt" data-id="${a.id}">
          <span class="apt-cmp-opt-name">${a.name}</span>
          <span class="apt-cmp-opt-code">${[a.icao, a.iata].filter(Boolean).join(" · ")}</span>
        </div>`).join("");
      suggest.hidden = false;
    });
    suggest.addEventListener("mousedown", async e => {
      const opt = e.target.closest(".apt-cmp-opt");
      if (!opt) return;
      CMP_LIST[i] = opt.dataset.id;
      localStorage.setItem(CMP_KEY, JSON.stringify(CMP_LIST));
      suggest.hidden = true;
      renderCompareTray(); renderAptCmpPickers(); await renderAptCmpTable();
    });
    input.addEventListener("blur", () => setTimeout(() => { suggest.hidden = true; }, 150));
    wrap.appendChild(box);
  });
  if (CMP_LIST.length < 4){
    const add = document.createElement("button");
    add.className = "cmp-add";
    add.textContent = I18N.t("compare.apt.add");
    add.addEventListener("click", () => {
      CMP_LIST.push("");
      renderAptCmpPickers();
      const inputs = wrap.querySelectorAll(".apt-cmp-search");
      inputs[inputs.length - 1].focus();
    });
    wrap.appendChild(add);
  }
  renderAptCmpTable();
}

async function renderAptCmpTable(){
  const table = $("apt-cmp-table");
  const ids = CMP_LIST.filter(Boolean);
  if (!ids.length){ table.innerHTML = ""; return; }

  const metaOf = {};
  ids.forEach(id => { metaOf[id] = AIRPORTS.find(a => a.id === id); });
  const countries = [...new Set(ids.map(id => metaOf[id] && metaOf[id].country).filter(Boolean))];
  const [, notesArr] = await Promise.all([
    Promise.all(countries.map(loadDetails)),
    Promise.all(ids.map(fetchPublished)),
  ]);
  const detailOf = id => {
    const m = metaOf[id];
    const store = detailCache[(m && m.country) || "ZZ"] || {};
    return store[id] || null;
  };
  const notesOf = {};
  ids.forEach((id, i) => { notesOf[id] = notesArr[i]; });

  let html = "<thead><tr><th></th>";
  // 2026-11：每一欄的表頭做成一張登機證（樣式在 css/airports.css「比較視窗的登機證表頭」，航空公司頁共用）
  ids.forEach((id, i) => {
    const m = metaOf[id];
    const code = m.iata || m.icao || id;
    const sub = [m.city, countryName(m.country)].filter(Boolean).join(" · ");
    html += `<th><div class="craft-head bp-head">
      <div class="bp-top"><span class="bp-k">BOARDING PASS · ${I18N.t("bp.pass")} ${i + 1}</span><button class="remove" data-id="${id}">${I18N.t("compare.remove")}</button></div>
      <b class="bp-code">${escapeHTML(code)}</b>
      <h2>${escapeHTML(m.name)}</h2>
      <div class="bp-foot"><span class="mfr">${[m.icao, m.iata].filter(Boolean).join(" · ") || "—"}</span><span class="bp-sub">${escapeHTML(sub)}</span><i class="bp-bar" aria-hidden="true"></i></div>
    </div></th>`;
  });
  html += "</tr></thead><tbody>";

  const fmtFt = ft => ft == null ? null : I18N.specValue(`${Math.round(ft * 0.3048)} m (${Math.round(ft)} ft)`);

  html += catBlockAptCmp(I18N.t("compare.basic"), [
    [I18N.t("compare.apt.country"), id => countryName(metaOf[id].country)],
    [I18N.t("compare.apt.city"), id => metaOf[id].city || "—"],
    [I18N.t("compare.apt.type"), id => I18N.t("airports.type." + metaOf[id].type)],
  ], ids);

  html += catBlockAptCmp(I18N.t("compare.apt.location"), [
    [I18N.t("compare.apt.elev"), id => { const d = detailOf(id); return d && d.elev != null ? fmtFt(d.elev) : null; }],
    [I18N.t("compare.apt.coords"), id => { const d = detailOf(id); return d ? `${d.lat.toFixed(4)}, ${d.lon.toFixed(4)}` : null; }],
  ], ids);

  html += catBlockAptCmp(I18N.t("compare.apt.facilities"), [
    [I18N.t("compare.apt.catIls"), id => (notesOf[id] && notesOf[id].catIls) || null],
    [I18N.t("compare.apt.terminals"), id => (notesOf[id] && notesOf[id].terminals) || null],
  ], ids);

  html += catBlockAptCmp(I18N.t("compare.apt.runways"), [
    [I18N.t("compare.apt.rwCount"), id => {
      const d = detailOf(id);
      return d && d.runways ? d.runways.filter(r => !r.closed).length : null;
    }],
    [I18N.t("compare.apt.rwLongest"), id => {
      const d = detailOf(id);
      if (!d || !d.runways || !d.runways.length) return null;
      const longest = Math.max(0, ...d.runways.filter(r => !r.closed).map(r => r.len || 0));
      return longest ? fmtFt(longest) : null;
    }],
    [I18N.t("compare.apt.rwSurf"), id => {
      const d = detailOf(id);
      if (!d || !d.runways) return null;
      const surfs = [...new Set(d.runways.filter(r => !r.closed && r.surf).map(r => surfName(r.surf)))];
      return surfs.length ? surfs.join(" / ") : null;
    }],
    [I18N.t("compare.apt.rwLit"), id => {
      const d = detailOf(id);
      return d && d.runways ? d.runways.filter(r => !r.closed && r.lit).length : null;
    }],
  ], ids);

  html += "</tbody>";
  table.innerHTML = html;

  table.querySelectorAll(".remove").forEach(btn => {
    btn.addEventListener("click", () => {
      CMP_LIST = CMP_LIST.filter(x => x !== btn.dataset.id);
      localStorage.setItem(CMP_KEY, JSON.stringify(CMP_LIST));
      renderCompareTray(); renderAptCmpPickers();
      if (!CMP_LIST.length) closeAptCmpModal();
    });
  });
}

function catBlockAptCmp(catName, rows, ids){
  let rowsHtml = "";
  rows.forEach(([label, getter]) => {
    const vals = ids.map(getter);
    const strVals = vals.map(v => v == null ? null : String(v));
    const allSame = strVals.every(v => v === strVals[0]);
    if (aptCmpDiffOnly && allSame) return;
    rowsHtml += `<tr><td class="label-cell">${label}</td>`;
    strVals.forEach(v => {
      if (v == null) rowsHtml += `<td class="val na">—</td>`;
      else rowsHtml += `<td class="val${!allSame ? " diff" : ""}">${v}</td>`;
    });
    rowsHtml += "</tr>";
  });
  if (!rowsHtml) return "";
  return `<tr class="cat-row"><td colspan="${ids.length + 1}">${catName}</td></tr>` + rowsHtml;
}

/* ── 機場資料編輯（本機草稿） ── */
const APT_EDIT_LS_KEY = "hangar_apt_data_edits";
function loadAptDataEdits(){ try { return JSON.parse(localStorage.getItem(APT_EDIT_LS_KEY) || "{}"); } catch { return {}; } }
function getAptDataEdit(id){ return loadAptDataEdits()[id] || null; }
function setAptDataEdit(id, edit){
  const store = loadAptDataEdits();
  if (edit && Object.keys(edit).length) store[id] = edit; else delete store[id];
  localStorage.setItem(APT_EDIT_LS_KEY, JSON.stringify(store));
}

/* ── 機場備註／照片（本機自訂內容，僅存於使用者瀏覽器） ── */
const NOTES_KEY = "hangar_apt_notes";
function loadNotesStore(){
  try { return JSON.parse(localStorage.getItem(NOTES_KEY) || "{}"); } catch { return {}; }
}
function getNotes(id){
  const n = loadNotesStore()[id];
  return n || { text: "", images: [] };
}
function setNotes(id, notes){
  const store = loadNotesStore();
  if (!notes.text && !(notes.images && notes.images.length)) delete store[id];
  else store[id] = notes;
  localStorage.setItem(NOTES_KEY, JSON.stringify(store));
}
function escapeHTML(s){
  return String(s).replace(/[&<>"']/g, c => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;" }[c]));
}

(async () => {
  try {
    // 2026-11：約 11 MB 的機場資料改用「跑道進度條」顯示下載進度（js/runway.js），載完起飛
    const rw = typeof Runway !== "undefined" ? Runway.mount($("apt-loading"), { label: I18N.t("airports.loading.label") }) : null;
    window.__aptRunway = rw;
    const [aData, cRes] = await Promise.all([
      rw ? Runway.fetchJSON("data/airports.json?v=128", rw, { expectedBytes: 10948884 }) : fetch("data/airports.json?v=128").then(r => r.json()),
      fetch("data/countries.json?v=128"),
    ]);
    COUNTRIES = await cRes.json();
    AIRPORTS = aData.airports;
    // 合併已發布的自訂機場（airports_custom.json）
    try {
      const cr = await fetch("data/airports_custom.json");
      if (cr.ok) {
        const published = await cr.json();
        const pubIds = new Set(published.map(a => a.id));
        published.forEach(c => { if (!AIRPORTS.find(a => a.id === c.id)) AIRPORTS.push(c); });
        // 更新 localStorage，移除已發布的（避免重複）
        saveCustomAirports(loadCustomAirports().filter(c => !pubIds.has(c.id)));
      }
    } catch { /* airports_custom.json 不存在時忽略 */ }
    // 合併已發布的資料修改（airports_data_edits.json）
    try {
      const er = await fetch("data/airports_data_edits.json");
      if (er.ok) {
        const edits = await er.json();
        Object.entries(edits).forEach(([id, edit]) => {
          const apt = AIRPORTS.find(a => a.id === id);
          if (apt) Object.assign(apt, edit);
        });
      }
    } catch { /* 尚無已發布的資料修改時忽略 */ }
    // 合併本機自訂機場（未發布），跳過與資料庫重複的 id
    const customs = loadCustomAirports();
    const existingIds = new Set(AIRPORTS.map(a => a.id));
    customs.forEach(c => { if (!existingIds.has(c.id)) AIRPORTS.push(c); });
  } catch {
    if (window.__aptRunway) window.__aptRunway.fail(I18N.t("airports.loaderror")); else $("apt-loading").hidden = true;
    $("apt-list").innerHTML = "";
    $("apt-empty").hidden = false;
    $("apt-empty").textContent = I18N.t("airports.loaderror");
    return;
  }
  if (window.__aptRunway) window.__aptRunway.takeoff(); else $("apt-loading").hidden = true;
  try {
    const res = await fetch("data/city_names.json?v=128");
    if (res.ok) CITY_NAMES = await res.json();
  } catch { /* 城市層級翻譯為附加功能，載入失敗不影響主要頁面 */ }

  buildCountrySelect();
  buildTypeSelect();
  I18N.apply();
  applyAll();
  renderCompareTray();

  // 深連結：?icao=XXXX 直接開啟；帶 &globe=1（從航空公司頁樞紐/航線連結
  // 點過來）時順便切到 3D 地圖並飛向該機場，不用使用者自己再手動切換。
  const params = new URLSearchParams(location.search);
  const wantId = params.get("icao");
  if (wantId && AIRPORTS.some(a => a.id === wantId)){
    if (params.get("globe") === "1" && !globeMode) await toggleGlobeMode();
    openAirport(wantId);
  }

  $("apt-search").addEventListener("input", applyAll);
  wireCountryPicker();
  $("apt-type").addEventListener("change", applyAll);
  $("apt-fav-only").addEventListener("change", applyAll);
  // 2026-11 加速：手指碰到／滑鼠移到地圖按鈕就先下載 Three.js 與地球貼圖
  ["pointerenter", "touchstart", "focus"].forEach(ev => $("apt-view-toggle").addEventListener(ev, () => AptGlobe.preload(), { once: true, passive: true }));
  $("apt-view-toggle").addEventListener("click", toggleGlobeMode);
  $("apt-globe-rotate").addEventListener("click", () => {
    const on = AptGlobe.toggleAutoRotate();
    $("apt-globe-rotate").setAttribute("aria-pressed", String(on));
  });
  $("apt-globe-reset").addEventListener("click", () => AptGlobe.resetView());
  document.addEventListener("langchange", () => {
    I18N.apply(); buildCountrySelect(); applyAll();
    const panel = $("panel");
    if (panel.classList.contains("open") && panel.dataset.id) openAirport(panel.dataset.id);
  });

  I18N.mountSelector($("btn-lang"));
  $("btn-theme").addEventListener("click", () => window.HangarTheme.toggle());
  $("apt-p-close").addEventListener("click", closePanel);
  $("apt-p-fav").addEventListener("click", () => {
    const id = $("panel").dataset.id;
    if (!id) return;
    toggleFav(id);
    syncFavButton();
    applyAll();
  });
  $("apt-p-share").addEventListener("click", async () => {
    const id = $("panel").dataset.id;
    if (!id) return;
    const a = AIRPORTS.find(x => x.id === id);
    const url = `${location.origin}${location.pathname}?icao=${encodeURIComponent(id)}`;
    if (navigator.share){
      try { await navigator.share({ title: a ? a.name : id, url }); return; }
      catch { return; }   // 使用者取消分享，不當錯誤處理
    }
    try {
      await navigator.clipboard.writeText(url);
      alert(I18N.t("airports.detail.shareCopied"));
    } catch {
      window.prompt(I18N.t("airports.detail.shareCopyManual"), url);
    }
  });
  $("apt-p-cmp").addEventListener("click", () => {
    const id = $("panel").dataset.id;
    if (!id) return;
    toggleCompare(id);
    syncCmpButton();
  });
  $("apt-cmp-go").addEventListener("click", openAptCmpModal);
  $("apt-cmp-open").addEventListener("click", openAptCmpModal);
  $("apt-cmp-modal-close").addEventListener("click", closeAptCmpModal);
  document.addEventListener("keydown", e => {
    if (!$("sat-lightbox").hidden){ if (e.key === "Escape") closeSatLightbox(); return; }
    if (!$("apt-cmp-modal").hidden){ if (e.key === "Escape") closeAptCmpModal(); return; }
    if (e.key === "Escape") closePanel();
  });
  document.addEventListener("click", e => {
    if (!$("sat-lightbox").hidden) return;
    const panel = $("panel");
    // 地球畫布用滑鼠點擊會在 pointerup 之後多發一個原生 click 事件，晚於
    // 我們自己在 pointerup 觸發的 pick() 一拍——不排除的話，滑鼠點光點
    // 開面板後這裡會馬上把它關掉（觸控裝置沒有這個問題，這是「手機正常、
    // PC 沒反應」的根因）。
    if (e.target.closest("#apt-globe-canvas")) return;
    if (panel.classList.contains("open") && !panel.contains(e.target) && !e.target.closest(".apt-row"))
      closePanel();
  });

  // 衛星縮圖點擊 → 放大檢視（事件委派，涵蓋每次重繪的內容）
  document.addEventListener("click", e => {
    const sat = e.target.closest(".apt-sat");
    if (sat) openSatLightbox(parseFloat(sat.dataset.lat), parseFloat(sat.dataset.lon), parseInt(sat.dataset.zoom, 10));
  });
  $("sat-lb-close").addEventListener("click", e => { e.stopPropagation(); closeSatLightbox(); });
  $("sat-lb-in").addEventListener("click", e => { e.stopPropagation(); satZoomAt({ x: 0, y: 0 }, 1); });
  $("sat-lb-out").addEventListener("click", e => { e.stopPropagation(); satZoomAt({ x: 0, y: 0 }, -1); });
  $("sat-lb-home").addEventListener("click", e => { e.stopPropagation(); satRecenter(); });
  wireSatGestures();
  $("sat-lightbox").addEventListener("click", e => { e.stopPropagation(); if (e.target.id === "sat-lightbox") closeSatLightbox(); });

  // 機場資料編輯
  $("apt-p-data-edit").addEventListener("click", () => openDataEditor($("panel").dataset.id));
  $("apt-e-cancel").addEventListener("click", closeDataEditor);
  $("apt-e-save").addEventListener("click", saveDataEditLocal);
  $("apt-e-publish").addEventListener("click", publishDataEdits);

  // 機場備註／照片編輯
  $("apt-p-edit").addEventListener("click", () => openNotesEditor($("panel").dataset.id));
  $("apt-p-notes-cancel").addEventListener("click", closeNotesEditor);
  $("apt-p-notes-save").addEventListener("click", () => {
    const id = $("panel").dataset.id;
    if (!id) return;
    const text = $("apt-p-notes-text").value.trim();
    try { setNotes(id, { text, images: editingImages }); }
    catch { alert(I18N.t("airports.notes.savefail")); return; }
    renderNotesView(id);
    closeNotesEditor();
  });
  $("apt-p-notes-publish").addEventListener("click", async () => {
    const id = $("panel").dataset.id;
    if (!id) return;
    const text = $("apt-p-notes-text").value.trim();
    const notes = { text, images: editingImages };
    if (!text && !notes.images.length){ alert(I18N.t("airports.notes.empty")); return; }
    await requireAuth();   // 需通過與資料編輯器共用的密碼驗證，否則只會存在本機
    const btn = $("apt-p-notes-publish");
    const orig = btn.textContent;
    btn.disabled = true;
    btn.textContent = I18N.t("airports.detail.publishing");
    try {
      setNotes(id, notes);
      const result = await Storage.save("airport-notes/" + id, notes);
      alert(result.message);
      if (result.ok) delete publishedCache[id];
    } finally {
      btn.disabled = false;
      btn.textContent = orig;
    }
    renderNotesView(id);
    closeNotesEditor();
  });
  $("apt-p-notes-imgadd").addEventListener("click", () => {
    const input = $("apt-p-notes-imgurl");
    const url = input.value.trim();
    if (!url) return;
    editingImages.push(url);
    input.value = "";
    renderEditingImages();
  });
  $("apt-p-notes-imgfile").addEventListener("click", () => $("apt-p-notes-file").click());
  $("apt-p-notes-file").addEventListener("change", async e => {
    for (const file of e.target.files){
      const dataUrl = await downscaleImg(file, 1200, 0.8);
      if (dataUrl) editingImages.push(dataUrl);
    }
    renderEditingImages();
    e.target.value = "";
  });

  // 新增自訂機場
  $("apt-add-new").addEventListener("click", () => { $("apt-add-modal").style.display = "flex"; });
  $("apt-add-close").addEventListener("click", closeAddModal);
  $("apt-add-cancel").addEventListener("click", closeAddModal);
  $("apt-add-modal").addEventListener("click", e => { if (e.target === $("apt-add-modal")) closeAddModal(); });
  $("apt-add-save").addEventListener("click", saveCustomAirport);
  $("apt-add-publish").addEventListener("click", publishCustomAirports);
  document.addEventListener("keydown", e => {
    if (e.key === "Escape" && $("apt-add-modal").style.display !== "none") closeAddModal();
  });
})();

function closeAddModal(){
  $("apt-add-modal").style.display = "none";
  ["apt-add-name","apt-add-city","apt-add-country","apt-add-icao","apt-add-iata","apt-add-lat","apt-add-lon"].forEach(id => { $(id).value = ""; });
  $("apt-add-type").value = "large_airport";
}

async function publishCustomAirports(){
  await requireAuth();
  const customs = loadCustomAirports();
  // 合併已在 AIRPORTS 陣列中的已發布自訂機場（由 airports_custom.json 載入的）
  const allCustom = AIRPORTS.filter(a => a._custom);
  const result = await Storage.save("airports_custom", allCustom);
  alert(result.message);
}

function saveCustomAirport(){
  const name = $("apt-add-name").value.trim();
  if (!name){ alert("請填入機場名稱"); return; }
  const icao = $("apt-add-icao").value.trim().toUpperCase() || null;
  const iata = $("apt-add-iata").value.trim().toUpperCase() || null;
  const id = icao || ("custom-" + Date.now());
  if (AIRPORTS.some(a => a.id === id)){ alert("已有相同 ICAO 代碼的機場，請直接搜尋它。"); return; }
  const lat = parseFloat($("apt-add-lat").value);
  const lon = parseFloat($("apt-add-lon").value);
  const airport = {
    id, name,
    city:    $("apt-add-city").value.trim() || null,
    country: $("apt-add-country").value.trim().toUpperCase() || "ZZ",
    icao, iata,
    type:    $("apt-add-type").value,
    _custom: true,
    ...(isFinite(lat) && isFinite(lon) ? { lat, lon } : {}),
  };
  const customs = loadCustomAirports();
  customs.push(airport);
  saveCustomAirports(customs);
  AIRPORTS.push(airport);
  buildCountrySelect();
  applyAll();
  closeAddModal();
  openAirport(id);
}

function syncFavButton(){
  const id = $("panel").dataset.id;
  const on = id && isFav(id);
  const btn = $("apt-p-fav");
  btn.classList.toggle("on", !!on);
  btn.setAttribute("aria-pressed", String(!!on));
}

function syncCmpButton(){
  const id = $("panel").dataset.id;
  const on = id && isInCompare(id);
  const btn = $("apt-p-cmp");
  btn.classList.toggle("on", !!on);
  btn.setAttribute("aria-pressed", String(!!on));
}

// 機場中文／日文名稱：只收錄「有普遍認定譯名」的知名機場（見
// tools 產生腳本），其餘沒有收錄的機場維持原英文名稱，不機翻猜測。
// 機場層級的直接翻譯（見 tools 產生腳本）優先；查不到再退而用城市層級翻譯
// 當作次要參考（顯示「城市中文名」而非正式機場譯名，仍有助於搜尋辨識）。
function localName(a){
  const cur = I18N.get();
  if (cur !== "zh" && cur !== "ja") return null;
  const direct = cur === "zh" ? a.nameZh : a.nameJa;
  if (direct) return direct;
  const city = cityLocalName(a.city, a.country);
  return city ? city[cur] : null;
}
function airportLocalNamePlain(a){
  const local = localName(a);
  return local ? `${a.name}（${local}）` : a.name;
}
function airportLocalName(a){
  const local = localName(a);
  return local ? `${a.name} <span class="apt-name-local">${local}</span>` : a.name;
}

function countryName(code){
  const c = COUNTRIES[code];
  if (!c) return code || "—";
  return c[I18N.get()] || c.en || code;
}

let COUNTRY_COUNTS = {};
function buildCountrySelect(){
  COUNTRY_COUNTS = {};
  AIRPORTS.forEach(a => { if (a.country) COUNTRY_COUNTS[a.country] = (COUNTRY_COUNTS[a.country] || 0) + 1; });
  $("apt-country-suggest").hidden = true;
  const cur = $("apt-country").value;
  const meta = COUNTRIES[cur];
  $("apt-country-input").value = cur && meta ? `${countryName(cur)} (${COUNTRY_COUNTS[cur].toLocaleString()})` : "";
}

// 國家篩選：文字輸入依「目前語言」的國名字首篩選（例：英文介面打 "J" 只列
// J 開頭的國家，"Ja" 再縮小到 Ja 開頭；中日文介面用該語言的國名字首比對）。
function renderCountrySuggest(q){
  const suggest = $("apt-country-suggest");
  const ql = q.trim().toLowerCase();
  const codes = Object.keys(COUNTRY_COUNTS)
    .filter(c => !ql || countryName(c).toLowerCase().startsWith(ql))
    .sort((a, b) => countryName(a).localeCompare(countryName(b)));
  if (!codes.length && ql){ suggest.hidden = true; return; }
  const allOpt = ql ? "" : `<div class="apt-cmp-opt" data-code="">
      <span class="apt-cmp-opt-name">${I18N.t("airports.filter.allCountries")}</span>
    </div>`;
  suggest.innerHTML = allOpt + codes.map(c =>
    `<div class="apt-cmp-opt" data-code="${c}">
      <span class="apt-cmp-opt-name">${countryName(c)}</span>
      <span class="apt-cmp-opt-code">${COUNTRY_COUNTS[c].toLocaleString()}</span>
    </div>`).join("");
  suggest.hidden = false;
}

function wireCountryPicker(){
  const hidden = $("apt-country"), input = $("apt-country-input"), suggest = $("apt-country-suggest");
  input.addEventListener("focus", () => renderCountrySuggest(""));
  input.addEventListener("input", () => renderCountrySuggest(input.value));
  suggest.addEventListener("mousedown", e => {
    const opt = e.target.closest(".apt-cmp-opt");
    if (!opt) return;
    const code = opt.dataset.code;
    hidden.value = code;
    input.value = code ? `${countryName(code)} (${COUNTRY_COUNTS[code].toLocaleString()})` : "";
    suggest.hidden = true;
    applyAll();
  });
  input.addEventListener("blur", () => {
    setTimeout(() => {
      suggest.hidden = true;
      // 使用者打了字但沒有從清單點選，還原成目前實際套用的篩選狀態，
      // 避免輸入框文字跟真正的篩選條件對不上。
      const code = hidden.value;
      input.value = code ? `${countryName(code)} (${(COUNTRY_COUNTS[code] || 0).toLocaleString()})` : "";
    }, 150);
  });
  // 清空文字框＋失焦＝清除篩選（比對照原生 <select> 的「所有國家」選項）
  input.addEventListener("keydown", e => {
    if (e.key === "Escape"){ input.value = ""; suggest.hidden = true; input.blur(); }
  });
}

function buildTypeSelect(){
  const sel = $("apt-type");
  const types = ["large_airport", "medium_airport", "small_airport", "seaplane_base", "heliport", "balloonport", "closed"];
  sel.innerHTML = `<option value="">${I18N.t("airports.filter.allTypes")}</option>` +
    types.map(t => `<option value="${t}">${I18N.t("airports.type." + t)}</option>`).join("");
}

function normVariants(s){ return s.replace(/台/g, "臺"); }
function applyAll(){
  const q = normVariants($("apt-search").value.trim().toLowerCase());
  const country = $("apt-country").value;
  const type = $("apt-type").value;
  const favOnly = $("apt-fav-only").checked;

  let list;
  if (!q && !country && !type && !favOnly){
    // 地圖模式下沒有篩選條件時，預設畫出全球大型機場，
    // 不然切到地圖只會看到一顆空球體；清單模式仍維持「請先搜尋」
    list = globeMode ? AIRPORTS.filter(a => a.type === "large_airport") : null;
  } else {
    list = AIRPORTS.filter(a => {
      if (favOnly && !isFav(a.id)) return false;
      if (country && a.country !== country) return false;
      if (type && a.type !== type) return false;
      if (!q) return true;
      const cityHit = cityLocalName(a.city, a.country);
      const hay = normVariants([
        a.name, a.nameZh, a.nameJa, a.city, countryName(a.country), a.icao, a.iata,
        cityHit && cityHit.zh, cityHit && cityHit.ja,
      ].filter(Boolean).join(" ").toLowerCase());
      return hay.includes(q);
    });
  }
  render(list);
  if (window.SkyToolbar) SkyToolbar.sync();   // 2026-12：工具列「篩選」按鈕上的生效數字
}

/* ── 3D 地球檢視：切換時惰性初始化，標示目前篩選結果的機場點位 ── */
let globeMode = false;
let globeReqId = 0;   // 篩選變動很快時，避免舊一批座標請求晚回來蓋掉新結果
async function toggleGlobeMode(){
  globeMode = !globeMode;
  $("apt-view-toggle").classList.toggle("active", globeMode);
  $("apt-view-toggle").setAttribute("aria-pressed", String(globeMode));
  $("apt-globe-wrap").hidden = !globeMode;
  $("apt-list").hidden = globeMode;
  if (globeMode && !AptGlobe.isReady())
    await AptGlobe.init($("apt-globe-wrap"), id => openAirport(id),
      on => $("apt-globe-rotate").setAttribute("aria-pressed", String(on)));
  else if (globeMode) AptGlobe.resize();
  applyAll();   // 重新套用目前篩選條件；render() 會依 globeMode 決定要不要順便更新地球標點
}

async function refreshGlobeMarkers(shown){
  const myReq = ++globeReqId;
  const countries = [...new Set(shown.map(a => a.country).filter(Boolean))];
  await Promise.all(countries.map(loadDetails));
  if (myReq !== globeReqId) return;   // 篩選條件已經又變了，這批結果過期
  const points = shown.map(a => {
    const store = detailCache[a.country || "ZZ"] || {};
    const d = store[a.id];
    return d ? { id: a.id, lat: d.lat, lon: d.lon, fav: isFav(a.id), code: a.icao || a.iata || "", type: a.type } : null;
  }).filter(Boolean);
  AptGlobe.setMarkers(points);
}

function render(list){
  const listEl = $("apt-list"), moreEl = $("apt-more"), emptyEl = $("apt-empty"), countEl = $("apt-count");

  if (list === null){
    listEl.innerHTML = ""; moreEl.hidden = true;
    emptyEl.hidden = false; emptyEl.textContent = I18N.t("airports.prompt").replace("{n}", AIRPORTS.length.toLocaleString());
    countEl.textContent = "";
    if (globeMode) refreshGlobeMarkers([]);
    return;
  }
  if (!list.length){
    listEl.innerHTML = ""; moreEl.hidden = true;
    emptyEl.hidden = false; emptyEl.textContent = I18N.t("airports.empty");
    countEl.textContent = "";
    if (globeMode) refreshGlobeMarkers([]);
    return;
  }
  emptyEl.hidden = true;
  const favOnlyMode = $("apt-fav-only").checked && !$("apt-search").value.trim() && !$("apt-country").value && !$("apt-type").value;
  list = list.slice().sort((a, b) => favOnlyMode
    ? countryName(a.country).localeCompare(countryName(b.country), "zh-Hant") || a.name.localeCompare(b.name)
    : (isFav(b.id) ? 1 : 0) - (isFav(a.id) ? 1 : 0) || a.name.localeCompare(b.name));
  const shown = list.slice(0, MAX_RESULTS);
  countEl.innerHTML = `${I18N.t("airports.count.showing")} <b>${shown.length.toLocaleString()}</b> / ${list.length.toLocaleString()}`;
  if (globeMode) refreshGlobeMarkers(list.slice(0, GLOBE_MAX));

  listEl.innerHTML = shown.map(a => {
    const codes = [a.icao, a.iata].filter(Boolean).map(c => `<span>${c}</span>`).join("");
    const loc = [a.city, countryName(a.country)].filter(Boolean).join(", ");
    const fav = isFav(a.id);
    const cmp = isInCompare(a.id);
    return `<div class="apt-row${a.type === "closed" ? " closed" : ""}" data-id="${a.id}" tabindex="0" role="button">
      <span class="apt-type-dot ${a.type}"></span>
      <span class="apt-main">
        <span class="apt-name">${airportLocalName(a)}</span>
        <span class="apt-loc">${loc}</span>
      </span>
      <button class="apt-row-cmp${cmp ? " on" : ""}" data-cmp-id="${a.id}" aria-pressed="${cmp}" title="${I18N.t("airports.detail.addCompare")}" aria-label="${I18N.t("airports.detail.addCompare")}" data-ico="compare"></button>
      <button class="apt-row-fav${fav ? " on" : ""}" data-fav-id="${a.id}" aria-pressed="${fav}" title="${I18N.t("fleet.fav")}" aria-label="${I18N.t("fleet.fav")}" data-ico="star"></button>
      <span class="apt-codes">${codes}</span>
    </div>`;
  }).join("");

  listEl.querySelectorAll(".apt-row").forEach(row => {
    row.addEventListener("click", e => {
      if (e.target.closest(".apt-row-fav") || e.target.closest(".apt-row-cmp")) return;
      openAirport(row.dataset.id);
    });
    row.addEventListener("keydown", e => {
      if (e.key === "Enter" || e.key === " "){ e.preventDefault(); openAirport(row.dataset.id); }
    });
  });
  listEl.querySelectorAll(".apt-row-fav").forEach(btn =>
    btn.addEventListener("click", e => {
      e.stopPropagation();
      toggleFav(btn.dataset.favId);
      applyAll();
    }));
  listEl.querySelectorAll(".apt-row-cmp").forEach(btn =>
    btn.addEventListener("click", e => {
      e.stopPropagation();
      toggleCompare(btn.dataset.cmpId);
      btn.classList.toggle("on", isInCompare(btn.dataset.cmpId));
      btn.setAttribute("aria-pressed", String(isInCompare(btn.dataset.cmpId)));
      if ($("panel").dataset.id === btn.dataset.cmpId) syncCmpButton();
    }));

  moreEl.hidden = globeMode || list.length <= MAX_RESULTS;
  if (!moreEl.hidden) moreEl.textContent = I18N.t("airports.more").replace("{n}", (list.length - MAX_RESULTS).toLocaleString());
}

// 每個國家的機場明細（座標／標高／行政區碼／跑道清單）合併成一檔，
// 點開該國第一座機場時整批載入、快取起來，同國其他機場不必再要求
async function loadDetails(country){
  const key = country || "ZZ";
  if (detailCache[key]) return detailCache[key];
  try {
    const r = await fetch(`data/details/${encodeURIComponent(key)}.json?v=128`);
    const d = r.ok ? await r.json() : {};
    detailCache[key] = d;
    return d;
  } catch { return {}; }
}

const M_PER_FT = 0.3048;
const SURF_NAMES = {
  ASP:      { zh: "瀝青", en: "Asphalt", ja: "アスファルト" },
  "ASPH-G": { zh: "瀝青", en: "Asphalt", ja: "アスファルト" },
  CON:      { zh: "混凝土", en: "Concrete", ja: "コンクリート" },
  TURF:     { zh: "草地", en: "Turf", ja: "芝地" },
  GRVL:     { zh: "碎石", en: "Gravel", ja: "砂利" },
  GRS:      { zh: "草地", en: "Turf", ja: "芝地" },
  DIRT:     { zh: "泥地", en: "Dirt", ja: "土" },
  WATER:    { zh: "水面", en: "Water", ja: "水面" },
  SAND:     { zh: "沙地", en: "Sand", ja: "砂地" },
};
function surfName(code){
  if (!code) return "—";
  const key = String(code).toUpperCase();
  return SURF_NAMES[key] ? I18N.field(SURF_NAMES[key]) : code;
}

function compassSVG(le, he, lit){
  const hdg = (le && le.hdg != null) ? le.hdg : (he && he.hdg != null ? (he.hdg + 180) % 360 : null);
  if (hdg == null) return "";
  const cx = 40, cy = 40, r = 30;
  const rad = (hdg - 90) * Math.PI / 180, ux = Math.cos(rad), uy = Math.sin(rad);
  // 有燈光的跑道：跑道縮短一些，畫出示意的機場燈光（css/motion.css 的 D4）——
  // 兩側跑道邊燈（白，近端最後三分之一為黃色警示段）、跑道頭綠色入口燈、內側紅色末端燈，
  // 延長線上的進近燈橫排（白）與順序閃光燈（滑鼠移上、觸控點一下時由遠到近依序閃）。
  const len = lit ? r * .72 : r;
  const x1 = cx - ux * len, y1 = cy - uy * len, x2 = cx + ux * len, y2 = cy + uy * len;
  let als = "";
  if (lit){
    const px = -uy, py = ux;   // 跑道的垂直方向
    const dot = (along, side, cls, rr = .9, extra = "") =>
      `<circle class="${cls}" cx="${(cx + ux * along + px * side).toFixed(1)}" cy="${(cy + uy * along + py * side).toFixed(1)}" r="${rr}"${extra}/>`;
    let g = "";
    for (let k = -3; k <= 3; k++) for (const side of [-4.4, 4.4])
      g += dot(len * k / 3.4, side, Math.abs(k) === 3 ? "lt-yel" : "lt-edge", .75);
    for (const s of [-1, 1]){
      // 每一端的入口燈、末端燈與進近燈各包一組，METAR 推算出較適合的那一端可以單獨點亮（markWind）
      g += `<g class="rw-end" data-end="${s < 0 ? "le" : "he"}">`;
      for (const side of [-3, -1, 1, 3]) g += dot(s * (len + 1.4), side, "lt-thr", .85);
      for (const side of [-2, 0, 2]) g += dot(s * (len - 1.3), side, "lt-end", .75);
      for (const side of [-4.5, -2.25, 2.25, 4.5]) g += dot(s * r * 1.02, side, "lt-bar", .75);
      [1.3, 1.18, 1.06, .94].forEach((d, i) => { g += dot(s * r * d, 0, "lt-sfl", 1.05, ` style="--i:${i}"`); });
      g += "</g>";
    }
    als = `<g class="rw-als">${g}</g>`;
  }
  // 跑道與燈光包在 .rw-needle 裡：打開時像羅盤指針從正北擺到跑道方向，晃幾下才定住（css/motion.css 的 P2）。
  // 跑道兩端對稱，起擺角取 0–180° 之間，擺動幅度不會超過半圈。
  const esc = v => String(v ?? "").replace(/[&<>"']/g, "");
  return `<svg class="rw-compass" viewBox="0 0 80 80" data-hdg="${hdg}" data-len="${len}" data-le="${esc(le && le.id)}" data-he="${esc(he && he.id)}">
    <circle class="ring" cx="${cx}" cy="${cy}" r="${r}"/>
    <text class="n-label" x="${cx}" y="8" text-anchor="middle">N</text>
    <g class="rw-needle" style="--from:${-(((hdg % 180) + 180) % 180).toFixed(1)}deg">
    <line class="strip" x1="${x1.toFixed(1)}" y1="${y1.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}"/>
    ${als}
    </g>
  </svg>`;
}

/* 2026-12 P4：即時天氣回來後，在每張跑道卡的羅盤外圈畫風向箭頭（從風吹來的方向指向羅盤中心，風越大越長），
   逆風最大的那一端（與天氣卡「目前較適合 ○○ 跑道」相同）加上綠色落地方向箭頭，有燈光的跑道那一端進近燈全亮並依序閃幾次。
   這是依風向推算的較適合跑道，不一定是機場實際使用中的跑道。無風、風向不定時不畫。樣式在 css/motion.css。 */
function markWind(host, { wind, best }){
  if (!host || !wind || wind.dir == null || wind.spd < 3) return;
  const NS = "http://www.w3.org/2000/svg";
  const pt = (deg, r) => { const a = (deg - 90) * Math.PI / 180; return [40 + r * Math.cos(a), 40 + r * Math.sin(a)]; };
  const f = v => v.toFixed(1);
  host.querySelectorAll(".rw-compass").forEach(svg => {
    svg.querySelectorAll(".rw-wind, .rw-land").forEach(el => el.remove());
    // 箭頭只畫在羅盤外圈（半徑 31–39.5），不蓋住跑道；風越大越長、越粗
    const k = Math.min(wind.spd, 35), L = 5 + k * .1, w = 1.3 + k * .03, hw = 2.2 + k * .03;
    const [tx, ty] = pt(wind.dir, 39.5), [hx, hy] = pt(wind.dir, 39.5 - L);
    const ux = (hx - tx) / L, uy = (hy - ty) / L, bx = hx - ux * 3.6, by = hy - uy * 3.6;
    const arrow = document.createElementNS(NS, "g");
    arrow.setAttribute("class", "rw-wind" + (wind.gust ? " gust" : ""));
    arrow.style.cssText = `--dx:${f(-ux * 6)}px;--dy:${f(-uy * 6)}px`;
    arrow.innerHTML = `<line x1="${f(tx)}" y1="${f(ty)}" x2="${f(bx)}" y2="${f(by)}" stroke-width="${f(w)}"/>` +
      `<path d="M${f(hx)} ${f(hy)}L${f(bx - uy * hw)} ${f(by + ux * hw)}L${f(bx + uy * hw)} ${f(by - ux * hw)}Z"/>`;
    svg.appendChild(arrow);
    if (!best) return;
    const end = svg.dataset.le === best.id ? "le" : svg.dataset.he === best.id ? "he" : "";
    if (!end) return;
    svg.closest(".rw-card")?.classList.add("rw-fav-card");
    const lights = svg.querySelector(`.rw-end[data-end="${end}"]`);
    if (lights){ lights.classList.add("rw-fav"); return; }
    // 沒有燈光的跑道：在進場那一側、跑道頭外面畫綠色落地方向箭頭，指向落地方向（跟著 .rw-needle 一起擺動）
    const hdg = +svg.dataset.hdg, len = +svg.dataset.len;
    const land = end === "le" ? hdg : (hdg + 180) % 360;
    const a = (land - 90) * Math.PI / 180, lx = Math.cos(a), ly = Math.sin(a);
    const ax = 40 - lx * (len + 5.5), ay = 40 - ly * (len + 5.5);    // 從跑道頭往進場方向退 5.5
    const chev = document.createElementNS(NS, "path");
    chev.setAttribute("class", "rw-land");
    chev.setAttribute("d", `M${f(ax - lx * 3 - ly * 3.2)} ${f(ay - ly * 3 + lx * 3.2)}L${f(ax)} ${f(ay)}L${f(ax - lx * 3 + ly * 3.2)} ${f(ay - ly * 3 - lx * 3.2)}`);
    chev.style.cssText = `--lx:${f(-lx * 3)}px;--ly:${f(-ly * 3)}px`;
    (svg.querySelector(".rw-needle") || svg).appendChild(chev);
  });
}

function runwayCardHTML(rw){
  const idents = [rw.le && rw.le.id, rw.he && rw.he.id].filter(Boolean).join(" / ") || "—";
  const lenM = rw.len != null ? Math.round(rw.len * M_PER_FT) : null;
  const widM = rw.wid != null ? Math.round(rw.wid * M_PER_FT) : null;
  const dims = rw.len != null
    ? `${rw.len} × ${rw.wid || "—"} ft　(${lenM} × ${widM || "—"} m)`
    : I18N.t("airports.detail.nodims");
  return `<div class="rw-card${rw.closed ? " closed" : ""}">
    ${compassSVG(rw.le, rw.he, rw.lit && !rw.closed)}
    <div class="rw-head"><span class="rw-idents">${idents}</span><span class="rw-surf">${surfName(rw.surf)}</span></div>
    <div class="rw-dims">${dims}</div>
    <div class="rw-flags">
      <span class="rw-flag${rw.lit ? " on" : ""}">${I18N.t("airports.flag.lit")}</span>
      <span class="rw-flag${rw.closed ? " on" : ""}">${I18N.t("airports.flag.closed")}</span>
    </div>
  </div>`;
}

/* ── 衛星影像（Esri World Imagery，公開免金鑰）──
   依機場類別選縮放級別，取以機場為中心、寬 3 塊圖磚的範圍，同時涵蓋機場全貌與跑道配置。

   2026-11 加速：改回讀「圖磚」，但不再用 CSS Grid 擺放多張 <img>。
   - 舊問題：多張 <img> 用 CSS Grid 拼貼時，手機瀏覽器（子像素捨入、retina 縮放、記憶體壓力）
     會把圖磚排得對不上，看起來整張亂拼。後來改用 export 端點抓「一整張」影像解決錯位，
     但 export 每次都由伺服器即時繪製、無法被 CDN 快取，載入常要一秒以上。
   - 現在：圖磚由 CDN 與 Service Worker（sw.js 的 TILE_CACHE）快取，平行下載後以「整數像素
     座標」畫進同一張 <canvas>。畫面上始終只有一張點陣圖，沒有任何排版拼接，所以不會錯位；
     第二次打開同一座機場直接從快取取圖。
   - 任何圖磚載入失敗時，退回原本的 export 單張影像。 */
const SAT_ZOOM = {
  large_airport: 13, medium_airport: 14, small_airport: 15,
  seaplane_base: 14, heliport: 16, balloonport: 15, closed: 14,
};
const SAT_TILE = 256;
const esriTileURL = (z, y, x) => `https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/${z}/${y}/${x}`;
// 備援：export 端點一次回傳整張影像（較慢、不能快取，但同樣不會錯位）
function esriExportURL(lat, lon, z, tilesAcross, px){
  const R = 20037508.34;   // Web Mercator 半週長（公尺）
  const cx = lon * R / 180;
  const cy = Math.log(Math.tan((90 + lat) * Math.PI / 360)) / (Math.PI / 180) * R / 180;
  const half = (40075016.6856 / (2 ** z)) * (tilesAcross / 2);   // tilesAcross 塊圖磚的一半寬（公尺）
  const bbox = [cx - half, cy - half, cx + half, cy + half].map(v => v.toFixed(2)).join(",");
  return `https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export` +
    `?bbox=${bbox}&bboxSR=3857&imageSR=3857&size=${px},${px}&format=jpg&f=image`;
}
// 先以 CORS 載入（Service Worker 才能快取），伺服器不給 CORS 時改用一般載入（仍可畫進 canvas 顯示）
function loadTileImage(url){
  const attempt = cors => new Promise((resolve, reject) => {
    const im = new Image();
    if (cors) im.crossOrigin = "anonymous";
    im.decoding = "async";
    im.onload = () => resolve(im);
    im.onerror = reject;
    im.src = url;
  });
  return attempt(true).catch(() => attempt(false));
}
// 以 (lat, lon) 為中心、寬 tilesAcross 塊圖磚，拼成一張 canvas；圖磚一到就畫上（漸進顯示）。
// 回傳 { canvas, done }，done 在全部圖磚處理完後 resolve 成功與否。
function buildSatCanvas(lat, lon, z, tilesAcross, before){
  const n = 2 ** z, T = SAT_TILE, size = tilesAcross * T;
  const latR = Math.max(-85.0511, Math.min(85.0511, lat)) * Math.PI / 180;
  const gx = (lon + 180) / 360 * n * T;                                                    // 全球像素座標
  const gy = (1 - Math.log(Math.tan(latR) + 1 / Math.cos(latR)) / Math.PI) / 2 * n * T;
  const left = Math.round(gx - size / 2), top = Math.round(gy - size / 2);                 // 先取整，之後每塊位移都是整數
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = size;
  const ctx = canvas.getContext("2d");
  if (before) before(ctx, left, top);   // 例如：先把上一張影像縮放後畫上當佔位，圖磚到了再蓋過去
  const jobs = [];
  for (let ty = Math.floor(top / T); ty <= Math.floor((top + size - 1) / T); ty++){
    if (ty < 0 || ty >= n) continue;
    for (let tx = Math.floor(left / T); tx <= Math.floor((left + size - 1) / T); tx++){
      const wx = ((tx % n) + n) % n;                                                       // 跨換日線時經度環繞
      const dx = tx * T - left, dy = ty * T - top;
      jobs.push(loadTileImage(esriTileURL(z, ty, wx))
        .then(im => { ctx.drawImage(im, dx, dy, T, T); return true; })
        .catch(() => false));
    }
  }
  return { canvas, left, top, done: Promise.all(jobs).then(r => r.every(Boolean)) };
}
// 把衛星圖放進容器：先放 canvas 漸進顯示；有圖磚失敗就換成 export 單張影像。
// isCurrent() 回傳 false 代表使用者已切到別的機場／縮放，不再更新畫面。
function mountSat(box, lat, lon, z, tilesAcross, exportPx, { swapWhenDone = false, isCurrent = () => true } = {}){
  const { canvas, done } = buildSatCanvas(lat, lon, z, tilesAcross);
  canvas.className = "apt-sat-canvas";
  if (!swapWhenDone){ box.innerHTML = ""; box.classList.remove("loaded"); box.appendChild(canvas); }
  done.then(ok => {
    if (!isCurrent()) return;
    if (ok){
      if (swapWhenDone){ box.innerHTML = ""; box.appendChild(canvas); }
      box.classList.add("loaded");
      return;
    }
    const img = new Image();
    img.alt = "";
    img.onload = () => { if (!isCurrent()) return; box.innerHTML = ""; box.appendChild(img); box.classList.add("loaded"); };
    img.src = esriExportURL(lat, lon, z, tilesAcross, exportPx);
  });
}
function satelliteHTML(lat, lon, type){
  if (lat == null || lon == null) return "";
  const z = SAT_ZOOM[type] || 14;
  return `<div class="apt-sat" role="button" tabindex="0" data-lat="${lat}" data-lon="${lon}" data-zoom="${z}"></div>
    <div class="apt-sat-credit">${I18N.t("airports.sat.hint")} · Imagery © Esri, Maxar, Earthstar Geographics</div>`;
}
function renderSatellite(container, lat, lon, type){
  container.innerHTML = satelliteHTML(lat, lon, type);
  const box = container.querySelector(".apt-sat");
  if (!box) return;
  const key = `${lat},${lon}`;
  container.dataset.satKey = key;
  mountSat(box, lat, lon, parseInt(box.dataset.zoom, 10), 3, 640, { isCurrent: () => container.dataset.satKey === key });
}

/* ── 衛星影像放大檢視：可拖曳移動、在指定位置縮放（2026-11） ──
   做法仍是「整張 canvas」，不回到多張 <img> 用 CSS 拼貼（手機會錯位）：
   - 畫面顯示 5 塊圖磚寬，實際畫 7 塊（四周各多 1 塊），拖曳時邊緣不會馬上露白。
   - 手勢進行中只對目前這張 canvas 套 CSS transform（平移／縮放），即時跟手；
     放開後依手勢換算新的中心點與縮放級別，重畫一張新 canvas。
   - 新 canvas 先把舊影像依座標縮放畫上當佔位，再由圖磚逐塊蓋上，所以切換時不會閃白或跳動。
   - 操作：滑鼠拖曳／單指拖曳移動；滾輪、雙指捏合、雙擊（雙點）在該位置縮放；＋－按鈕以中心縮放；
     方向鍵移動、＋／－鍵縮放；「回到機場」重新置中。 */
const SAT_VIEW = 5, SAT_RENDER = 7, SAT_ZMIN = 2, SAT_ZMAX = 19;
let satState = null;
const satToGlobal = (lat, lon, z) => {
  const n = 2 ** z * SAT_TILE, r = Math.max(-85.0511, Math.min(85.0511, lat)) * Math.PI / 180;
  return { x: (lon + 180) / 360 * n, y: (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * n };
};
const satFromGlobal = (x, y, z) => {
  const n = 2 ** z * SAT_TILE;
  return { lat: Math.atan(Math.sinh(Math.PI * (1 - 2 * y / n))) * 180 / Math.PI, lon: x / n * 360 - 180 };
};
function openSatLightbox(lat, lon, zoom){
  const g = satToGlobal(lat, lon, zoom);
  satState = { home: { lat, lon, z: zoom }, gx: g.x, gy: g.y, z: zoom, cur: null, req: 0, anim: false, scale: 1 };
  const box = $("sat-lightbox-grid");
  box.innerHTML = ""; box.classList.remove("loaded");
  $("sat-lightbox").hidden = false;
  satRender();
  box.focus({ preventScroll: true });
}
function satGeom(){
  const S = $("sat-lightbox-grid").clientWidth || 600;
  const scale = satState?.scale ?? 1;
  return { S, f: scale*S / (SAT_VIEW * SAT_TILE), C: scale*S * SAT_RENDER / SAT_VIEW };   // f：每個圖磚像素在畫面上的 CSS 寬；C：canvas 的 CSS 邊長
}
function satRender(){
  const st = satState; if (!st) return;
  const my = ++st.req, box = $("sat-lightbox-grid"), old = st.cur;
  // 緯度方向不超出世界範圍
  const N = 2 ** st.z * SAT_TILE;
  st.gy = Math.max(0, Math.min(N, st.gy));
  st.gx = ((st.gx % N) + N) % N;
  const level = st.z + Math.log2(st.scale);
  $("sat-lightbox-zoom").textContent = "z" + +level.toFixed(2);
  $("sat-lb-in").disabled = level >= SAT_ZMAX; $("sat-lb-out").disabled = level <= SAT_ZMIN;
  const { lat, lon } = satFromGlobal(st.gx, st.gy, st.z);
  const built = buildSatCanvas(lat, lon, st.z, SAT_RENDER, (ctx, L1, T1) => {
    if (!old) return;
    const k = 2 ** (st.z - old.z);   // 舊影像的像素 → 新影像的像素
    try { ctx.drawImage(old.canvas, old.left * k - L1, old.top * k - T1, old.canvas.width * k, old.canvas.height * k); } catch (e) {}
  });
  const { C } = satGeom();
  built.canvas.className = "sat-lb-canvas";
  Object.assign(built.canvas.style, { width: C + "px", height: C + "px", left: (-(C - box.clientWidth) / 2) + "px", top: (-(C - box.clientWidth) / 2) + "px" });
  box.querySelectorAll("canvas,img").forEach(el => el.remove());
  box.appendChild(built.canvas);
  st.cur = { canvas: built.canvas, left: built.left, top: built.top, z: st.z };
  built.done.then(() => { if (satState === st && st.req === my) box.classList.add("loaded"); });
}
// 手勢預覽：只對目前 canvas 套 transform。O：縮放中心、T：平移（皆為相對方框中心的 CSS px）
function satPreview(O, T, k, animate){
  const st = satState; if (!st || !st.cur) return;
  const c = st.cur.canvas, { C } = satGeom();
  c.style.transition = animate ? "transform .18s ease-out" : "none";
  c.style.transformOrigin = `${O.x + C / 2}px ${O.y + C / 2}px`;
  c.style.transform = `translate(${T.x}px, ${T.y}px) scale(${k})`;
}
// 手勢結束：算出現在畫面正中央對應的地點，保留整數圖磚與手指縮放比例之間的差額
function satCommit(O, T, k){
  const st = satState; if (!st) return;
  const { f } = satGeom();
  const q = { x: O.x - (T.x + O.x) / k, y: O.y - (T.y + O.y) / k };
  const dz = Math.max(SAT_ZMIN - st.z, Math.min(SAT_ZMAX - st.z, Math.floor(Math.log2(k * st.scale) + .25)));
  const m = 2 ** dz;
  st.scale *= k / m;
  st.gx = (st.gx + q.x / f) * m; st.gy = (st.gy + q.y / f) * m; st.z += dz;
  satRender();
}
// 以某一點（相對方框中心）為中心縮放一級，帶短暫動畫
function satZoomAt(O, dz){
  const st = satState; if (!st || st.anim) return;
  const level = st.z + Math.log2(st.scale);
  dz = Math.max(SAT_ZMIN - level, Math.min(SAT_ZMAX - level, dz));
  if (!dz) return;
  st.anim = true;
  satPreview(O, { x: 0, y: 0 }, 2 ** dz, true);
  setTimeout(() => { if (st !== satState) return; st.anim = false; satCommit(O, { x: 0, y: 0 }, 2 ** dz); }, 190);
}
function satPan(dx, dy){
  const st = satState; if (!st || st.anim) return;
  st.anim = true;
  satPreview({ x: 0, y: 0 }, { x: dx, y: dy }, 1, true);
  setTimeout(() => { if (st !== satState) return; st.anim = false; satCommit({ x: 0, y: 0 }, { x: dx, y: dy }, 1); }, 190);
}
function wireSatGestures(){
  const box = $("sat-lightbox-grid");
  const rel = e => { const r = box.getBoundingClientRect(); return { x: e.clientX - r.left - r.width / 2, y: e.clientY - r.top - r.height / 2 }; };
  let width = 0;
  new ResizeObserver(() => {
    if (!satState || !box.clientWidth || box.clientWidth===width) return;
    width = box.clientWidth;
    const c=satState.cur?.canvas;
    if (!c) return;
    box.dispatchEvent(new Event("satclear"));
    const {C} = satGeom();
    const shift=(width-C)/2+"px";
    Object.assign(c.style,{width:C+"px",height:C+"px",left:shift,top:shift,transform:"none",transition:"none"});
  }).observe(box);
  const pts = new Map();
  let g = null, lastTap = null, multi = false;
  box.addEventListener("satclear", () => {
    pts.clear(); g = lastTap = null; multi = false;
    box.classList.remove("dragging");
  });
  const begin = () => {
    const a = [...pts.values()];
    if (a.length >= 2){
      const mid = { x: (a[0].x + a[1].x) / 2, y: (a[0].y + a[1].y) / 2 };
      g = { pinch: true, O: mid, mid0: mid, d0: Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y) || 1, T: { x: 0, y: 0 }, k: 1 };
    } else if (a.length === 1){
      g = { pinch: false, O: { x: 0, y: 0 }, start: { ...a[0] }, T: { x: 0, y: 0 }, k: 1, t0: performance.now(), moved: 0 };
    }
  };
  const finish = () => { if (g && (g.T.x || g.T.y || g.k !== 1)) satCommit(g.O, g.T, g.k); g = null; };
  box.addEventListener("pointerdown", e => {
    if (!satState || satState.anim || (e.pointerType === "mouse" && e.button !== 0)) return;
    box.setPointerCapture(e.pointerId);
    if (g) finish();
    if (pts.size) { multi = true; lastTap = null; }
    pts.set(e.pointerId, rel(e));
    begin();
    box.classList.add("dragging");
  });
  box.addEventListener("pointermove", e => {
    if (!pts.has(e.pointerId) || !g) return;
    pts.set(e.pointerId, rel(e));
    const a = [...pts.values()];
    if (g.pinch && a.length >= 2){
      const mid = { x: (a[0].x + a[1].x) / 2, y: (a[0].y + a[1].y) / 2 };
      const d = Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y);
      const level = satState.z + Math.log2(satState.scale);
      g.k = Math.max(2 ** (SAT_ZMIN-level), Math.min(2 ** (SAT_ZMAX-level), d / g.d0));
      g.T = { x: mid.x - g.mid0.x, y: mid.y - g.mid0.y };
    } else if (!g.pinch){
      g.T = { x: a[0].x - g.start.x, y: a[0].y - g.start.y };
      g.moved = Math.max(g.moved, Math.hypot(g.T.x, g.T.y));
    }
    satPreview(g.O, g.T, g.k, false);
  });
  const up = e => {
    if (!pts.has(e.pointerId)) return;
    const p = pts.get(e.pointerId);
    pts.delete(e.pointerId);
    // 輕點兩下（觸控）＝在該點放大
    if (e.type !== "pointerup") lastTap = null;
    if (e.type === "pointerup" && !multi && g && !g.pinch && e.pointerType !== "mouse" && g.moved < 8 && performance.now() - g.t0 < 300){
      const now = performance.now();
      if (lastTap && now - lastTap.t < 320 && Math.hypot(p.x - lastTap.x, p.y - lastTap.y) < 30){ g = null; lastTap = null; satZoomAt(p, 1); }
      else lastTap = { t: now, x: p.x, y: p.y };
    }
    finish();
    if (pts.size) begin();          // 雙指放開一指後，剩下那一指繼續拖曳
    else { multi = false; box.classList.remove("dragging"); }
  };
  box.addEventListener("pointerup", up);
  box.addEventListener("pointercancel", up);
  box.addEventListener("lostpointercapture", up);
  box.addEventListener("dblclick", e => { e.preventDefault(); satZoomAt(rel(e), e.shiftKey ? -1 : 1); });
  box.addEventListener("wheel", e => {
    if (!satState) return;
    e.preventDefault();
    if (Math.abs(e.deltaY) < 2) return;
    satZoomAt(rel(e), e.deltaY < 0 ? 1 : -1);
  }, { passive: false });
  box.addEventListener("keydown", e => {
    const step = box.clientWidth / 4;
    const map = { ArrowLeft: [step, 0], ArrowRight: [-step, 0], ArrowUp: [0, step], ArrowDown: [0, -step] };
    if (map[e.key]){ e.preventDefault(); satPan(...map[e.key]); }
    else if (e.key === "+" || e.key === "="){ e.preventDefault(); satZoomAt({ x: 0, y: 0 }, 1); }
    else if (e.key === "-" || e.key === "_"){ e.preventDefault(); satZoomAt({ x: 0, y: 0 }, -1); }
  });
}
function satRecenter(){
  const st = satState; if (!st) return;
  const g = satToGlobal(st.home.lat, st.home.lon, st.z);
  st.gx = g.x; st.gy = g.y;
  satRender();
}
function closeSatLightbox(){ $("sat-lightbox-grid").dispatchEvent(new Event("satclear")); $("sat-lightbox").hidden = true; $("sat-lightbox-grid").innerHTML = ""; $("sat-lightbox-grid").classList.remove("loaded"); satState = null; }

/* ── 機場備註／照片：檢視與編輯 ── */
let editingImages = [];
const publishedCache = {};
async function fetchPublished(id){
  if (id in publishedCache) return publishedCache[id];
  try {
    const r = await fetch(`data/airport-notes/${encodeURIComponent(id)}.json?v=128`);
    publishedCache[id] = r.ok ? await r.json() : null;
  } catch { publishedCache[id] = null; }
  return publishedCache[id];
}
async function renderNotesView(id){
  const view = $("apt-p-notes-view");
  const local = getNotes(id);
  const hasLocal = local.text || (local.images && local.images.length);
  let notes = local, badge = "";
  if (hasLocal){
    badge = `<div class="apt-notes-badge local">${I18N.t("airports.detail.badgeLocal")}</div>`;
  } else {
    const pub = await fetchPublished(id);
    if (pub && (pub.text || (pub.images && pub.images.length))){
      notes = pub;
      badge = `<div class="apt-notes-badge published">${I18N.t("airports.detail.badgePublished")}</div>`;
    }
  }
  if ($("panel").dataset.id !== id) return;   // 使用者已切到別座機場，避免非同步結果寫錯面板
  const text = I18N.field(notes.text);   // 已發布內容為 {zh,en,ja}，本機草稿為純字串，field() 兩者皆可處理
  if (!text && !(notes.images && notes.images.length)){
    view.innerHTML = `<div class="apt-notes-empty">${I18N.t("airports.detail.noNotes")}</div>`;
    return;
  }
  const imgs = (notes.images || []).map(src => `<img src="${escapeHTML(src)}" alt="">`).join("");
  view.innerHTML = badge +
    (text ? `<p class="apt-notes-text">${escapeHTML(text)}</p>` : "") +
    (imgs ? `<div class="apt-notes-gallery">${imgs}</div>` : "");
}
function renderEditingImages(){
  const el = $("apt-p-notes-imgs");
  el.innerHTML = editingImages.map((src, i) =>
    `<div class="apt-notes-imgitem"><img src="${escapeHTML(src)}" alt=""><button type="button" data-i="${i}" class="apt-notes-imgdel" title="移除" aria-label="移除" data-ico="x"></button></div>`
  ).join("");
  el.querySelectorAll(".apt-notes-imgdel").forEach(btn =>
    btn.addEventListener("click", () => { editingImages.splice(+btn.dataset.i, 1); renderEditingImages(); }));
}
function openDataEditor(id){
  if (!id) return;
  const base = AIRPORTS.find(x => x.id === id) || {};
  const edit = getAptDataEdit(id) || {};
  const a = { ...base, ...edit };
  $("apt-e-name").value = a.name || "";
  $("apt-e-namezh").value = a.nameZh || "";
  $("apt-e-nameja").value = a.nameJa || "";
  $("apt-e-city").value = a.city || "";
  $("apt-e-country").value = a.country || "";
  $("apt-e-iata").value = a.iata || "";
  $("apt-e-type").value = a.type || "large_airport";
  $("apt-data-edit").hidden = false;
  $("apt-p-data-edit").hidden = true;
}
function closeDataEditor(){
  $("apt-data-edit").hidden = true;
  $("apt-p-data-edit").hidden = false;
}
function collectFormEdit(id){
  const edit = {};
  const name = $("apt-e-name").value.trim(); if (name) edit.name = name;
  const nameZh = $("apt-e-namezh").value.trim(); if (nameZh) edit.nameZh = nameZh;
  const nameJa = $("apt-e-nameja").value.trim(); if (nameJa) edit.nameJa = nameJa;
  const city = $("apt-e-city").value.trim(); if (city) edit.city = city;
  const country = $("apt-e-country").value.trim().toUpperCase(); if (country) edit.country = country;
  const iata = $("apt-e-iata").value.trim().toUpperCase(); if (iata) edit.iata = iata;
  edit.type = $("apt-e-type").value;
  setAptDataEdit(id, edit);
}
function saveDataEditLocal(){
  const id = $("panel").dataset.id;
  if (!id) return;
  collectFormEdit(id);
  closeDataEditor();
  openAirport(id);
}
async function publishDataEdits(){
  const id = $("panel").dataset.id;
  if (id && !$("apt-data-edit").hidden) collectFormEdit(id);
  const allEdits = loadAptDataEdits();
  if (!Object.keys(allEdits).length){ alert("沒有本機修改需要發布。"); return; }
  const btn = $("apt-e-publish");
  btn.disabled = true;
  const orig = btn.textContent;
  btn.textContent = "發布中…";
  try {
    await requireAuth();
    const result = await Storage.save("airports_data_edits", allEdits);
    if (result.ok){
      Object.entries(allEdits).forEach(([id, edit]) => {
        const apt = AIRPORTS.find(a => a.id === id);
        if (apt) Object.assign(apt, edit);
      });
      localStorage.removeItem(APT_EDIT_LS_KEY);
      alert(result.message || "發布成功！");
      const curId = $("panel").dataset.id;
      if (curId) openAirport(curId);
    } else {
      alert(result.message || "發布失敗。");
    }
  } finally {
    btn.disabled = false;
    btn.textContent = orig;
  }
}

function openNotesEditor(id){
  if (!id) return;
  const notes = getNotes(id);
  $("apt-p-notes-text").value = notes.text || "";
  editingImages = (notes.images || []).slice();
  renderEditingImages();
  $("apt-p-notes-view").hidden = true;
  $("apt-p-edit").hidden = true;
  $("apt-p-notes-edit").hidden = false;
}
function closeNotesEditor(){
  $("apt-p-notes-edit").hidden = true;
  $("apt-p-notes-view").hidden = false;
  $("apt-p-edit").hidden = false;
}
// 上傳照片先縮圖壓縮，避免 localStorage 塞爆
function downscaleImg(file, maxW, quality){
  return new Promise(resolve => {
    const img = new Image();
    img.onload = () => {
      const scale = Math.min(1, maxW / img.width);
      const c = document.createElement("canvas");
      c.width = Math.round(img.width * scale);
      c.height = Math.round(img.height * scale);
      c.getContext("2d").drawImage(img, 0, 0, c.width, c.height);
      resolve(c.toDataURL("image/jpeg", quality));
    };
    img.onerror = () => resolve("");
    img.src = URL.createObjectURL(file);
  });
}

async function openAirport(id){
  const base = AIRPORTS.find(x => x.id === id);
  if (!base) return;
  const _draft = getAptDataEdit(id);
  const a = _draft ? { ...base, ..._draft } : base;
  const panel = $("panel");
  panel.dataset.id = id;
  syncFavButton();
  syncCmpButton();
  closeDataEditor();
  closeNotesEditor();
  renderNotesView(id);
  $("apt-p-type").textContent = I18N.t("airports.type." + a.type) || a.type;
  $("apt-p-name").textContent = airportLocalNamePlain(a);
  $("apt-p-loc").textContent = [a.city, countryName(a.country)].filter(Boolean).join(", ");

  const badges = [a.icao, a.iata].filter(Boolean).map(c => `<span class="apt-badge">${c}</span>`);
  $("apt-p-badges").innerHTML = badges.join("");

  $("apt-p-info").innerHTML = "";
  $("apt-p-sat").innerHTML = "";
  $("apt-p-wx").innerHTML = "";
  const rwEl = $("apt-p-runways");
  rwEl.innerHTML = `<div class="apt-empty" style="padding:20px 0">${I18N.t("viewer.loading")}</div>`;
  if(!panel.classList.contains("open")) panel.scrollTop=0;
  panel.classList.add("open");
  panel.setAttribute("aria-hidden", "false");

  const byIdent = await loadDetails(a.country);
  const d = byIdent[a.id] || {};
  // 自訂機場：detail 檔無資料時，回退到機場物件直接存的座標
  const lat = d.lat ?? a.lat ?? null;
  const lon = d.lon ?? a.lon ?? null;
  if (lat != null && lon != null) { d.lat = lat; d.lon = lon; }

  if (globeMode && typeof AptGlobe !== "undefined" && AptGlobe.isReady()) AptGlobe.focusOn(lat, lon);

  renderSatellite($("apt-p-sat"), d.lat, d.lon, a.type);

  const info = $("apt-p-info");
  const rows = [
    [I18N.t("airports.detail.coords"), (d.lat != null && d.lon != null) ? `${d.lat}, ${d.lon}` : "—"],
    [I18N.t("airports.detail.elevation"), d.elev != null ? `${d.elev} ft (${Math.round(d.elev * M_PER_FT)} m)` : "—"],
    [I18N.t("airports.detail.region"), d.region || "—"],
  ];
  rows.forEach(([k, v]) => {
    const row = document.createElement("div"); row.className = "spec-row";
    const dt = document.createElement("dt"); dt.textContent = k;
    const dd = document.createElement("dd"); dd.textContent = v;
    row.append(dt, dd); info.appendChild(row);
  });

  const rws = d.runways || [];
  rwEl.innerHTML = rws.length
    ? rws.map(runwayCardHTML).join("")
    : `<div class="apt-empty" style="padding:20px 0">${I18N.t("airports.detail.norunways")}</div>`;

  // 即時天氣（js/metar.js）：用 ICAO 代碼查 METAR；切到別的機場時不再更新
  if (typeof AptWeather !== "undefined")
    AptWeather.render($("apt-p-wx"), (a.icao || (/^[A-Z]{4}$/.test(a.id) ? a.id : "")).toUpperCase(), rws, () => panel.dataset.id === id)
      .then(res => { if (res && panel.dataset.id === id) markWind(rwEl, res); }, () => {});
  history.replaceState(null, "", `?icao=${encodeURIComponent(id)}`);
  renderHubAirlines(id);
}

async function renderHubAirlines(id){
  const titleEl = $("apt-p-airlines-title"), listEl = $("apt-p-airlines");
  titleEl.hidden = true;
  listEl.innerHTML = "";
  const hubIndex = await loadHubIndex();
  const airlineIds = hubIndex[id];
  if (!airlineIds || !airlineIds.length) return;
  if ($("panel").dataset.id !== id) return;   // 期間使用者已切到別的機場

  const names = await loadAirlineNames();
  if ($("panel").dataset.id !== id) return;
  titleEl.hidden = false;
  listEl.innerHTML = airlineIds.map(aid => {
    const a = names[aid];
    const label = a ? (I18N.get() === "zh" && a.nameZh ? a.nameZh : a.name) : aid;
    return `<a class="apt-p-airline-chip" href="airlines.html?id=${encodeURIComponent(aid)}">${label}</a>`;
  }).join("");
}

function closePanel(){
  const panel = $("panel");
  panel.classList.remove("open");
  panel.setAttribute("aria-hidden", "true");
  history.replaceState(null, "", location.pathname);
  if (typeof AptGlobe !== "undefined") AptGlobe.clearGroundPatch();
}
