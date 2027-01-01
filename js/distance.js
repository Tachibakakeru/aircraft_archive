"use strict";
/* ═══════════════════════════════════════════════
   距離與飛行時間計算器 — 選兩座機場與一款機型，算大圓距離
   （haversine 公式）與粗估飛行時間（距離 / 巡航速度 + 30 分鐘
   滑行／爬升／下降緩衝）。純前端運算，不依賴外部 API。
   機場座標沿用 airports.js 同一套「機場清單 + 按國家分檔的
   經緯度明細」資料來源；機型巡航速度取自各機型詳情頁
   specifications 的「性能／巡航速度」欄位（自由格式文字，
   用正規表示式取出 km/h 數字）。
   ═══════════════════════════════════════════════ */

const $ = id => document.getElementById(id);

let AIRPORTS = [];
let FLEET = [];
const detailCache = {};   // country(ISO2) → { airportId: {lat,lon,...} }
const speedCache = {};    // aircraftId → 巡航速度 km/h

let fromId = null, toId = null;

async function loadDetails(country){
  if (!country || detailCache[country]) return detailCache[country] || {};
  try {
    const res = await fetch(`data/details/${country}.json?v=128`);
    detailCache[country] = res.ok ? await res.json() : {};
  } catch { detailCache[country] = {}; }
  return detailCache[country];
}

async function airportCoords(id){
  const meta = AIRPORTS.find(a => a.id === id);
  if (!meta) return null;
  const store = await loadDetails(meta.country);
  const d = store[id];
  return d ? { lat: d.lat, lon: d.lon, meta } : null;
}

// 巡航速度取自 specifications 裡標籤含「速度」或數值含 km/h 的第一筆，
// 跟每款機型自己詳情頁使用的資料完全同一份，不重複維護一套數字。
async function cruiseSpeedKmh(id){
  if (speedCache[id] != null) return speedCache[id];
  try {
    const res = await fetch(`data/${id}.json?v=183`);
    if (!res.ok) throw new Error();
    const d = await res.json();
    let kmh = null;
    for (const rows of Object.values(d.specifications || {})){
      for (const [k, v] of rows){
        if (typeof v !== "string") continue;
        if (v.includes("km/h") || k.includes("速度")){
          const m = v.match(/([\d,]+)\s*km\/h/);
          if (m){ kmh = parseInt(m[1].replace(/,/g, ""), 10); break; }
        }
      }
      if (kmh) break;
    }
    speedCache[id] = kmh;
    return kmh;
  } catch {
    speedCache[id] = null;
    return null;
  }
}

function haversineKm(lat1, lon1, lat2, lon2){
  const R = 6371;
  const toRad = d => d * Math.PI / 180;
  const dLat = toRad(lat2 - lat1), dLon = toRad(lon2 - lon1);
  const a = Math.sin(dLat / 2) ** 2 +
    Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) ** 2;
  return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
}

// 噴射氣流粗估模型：中緯度（南北緯約 30–60 度）高空盛行西風，順著風向飛
// （由西向東）較快、頂風飛（由東向西）較慢，同一條航線兩個方向的實際飛行
// 時間常常差 30 分鐘以上。這裡用「大圓路徑起始方位角的東西分量」×「緯度
// 權重（在中緯度最強、赤道與極區趨近於零）」估出順風／頂風分量，屬簡化
// 概算，不是真實氣象資料——真實噴流強度隨季節、高度、當年天氣系統變動
// 極大（範圍大致 50～400+ km/h）。
const JET_STREAM_KMH = 130;   // 中緯度巡航高度的概估平均風速
function initialBearingRad(lat1, lon1, lat2, lon2){
  const toRad = d => d * Math.PI / 180;
  const φ1 = toRad(lat1), φ2 = toRad(lat2), Δλ = toRad(lon2 - lon1);
  const y = Math.sin(Δλ) * Math.cos(φ2);
  const x = Math.cos(φ1) * Math.sin(φ2) - Math.sin(φ1) * Math.cos(φ2) * Math.cos(Δλ);
  return Math.atan2(y, x);
}
function windComponentKmh(lat1, lon1, lat2, lon2){
  const bearing = initialBearingRad(lat1, lon1, lat2, lon2);
  const eastComponent = Math.sin(bearing);   // 正東 = 1（順風）、正西 = -1（頂風）
  const avgAbsLat = Math.min(90, (Math.abs(lat1) + Math.abs(lat2)) / 2);
  const latFactor = Math.sin(avgAbsLat * Math.PI / 90);   // 中緯度（約45°）最強，赤道／極區趨近 0
  return JET_STREAM_KMH * eastComponent * latFactor;
}
function effectiveSpeedKmh(cruiseKmh, lat1, lon1, lat2, lon2){
  const wind = windComponentKmh(lat1, lon1, lat2, lon2);
  return Math.max(cruiseKmh * 0.5, cruiseKmh + wind);   // 極端頂風時設下限，避免算出離譜的龜速
}

function fmtHours(h){
  const totalMin = Math.round(h * 60);
  const hh = Math.floor(totalMin / 60), mm = totalMin % 60;
  return `${hh}${I18N.t("distance.hUnit")} ${mm}${I18N.t("distance.minUnit")}`;
}

(async () => {
  try {
    const [aRes, fRes] = await Promise.all([
      fetch("data/airports.json?v=128"),
      fetch("data/fleet.json?v=556"),
    ]);
    AIRPORTS = (await aRes.json()).airports;
    FLEET = (await fRes.json()).aircraft;
  } catch {
    $("dist-empty").textContent = I18N.t("distance.loaderror");
    return;
  }

  I18N.apply();
  buildAircraftSelect();
  wirePicker($("dist-from-picker"), $("dist-from-input"), id => { fromId = id; recalc(); });
  wirePicker($("dist-to-picker"), $("dist-to-input"), id => { toId = id; recalc(); });
  $("dist-aircraft").addEventListener("change", recalc);
  $("dist-swap-btn").addEventListener("click", () => {
    [fromId, toId] = [toId, fromId];
    const fromMeta = AIRPORTS.find(a => a.id === fromId), toMeta = AIRPORTS.find(a => a.id === toId);
    $("dist-from-input").value = fromMeta ? fromMeta.name : "";
    $("dist-to-input").value = toMeta ? toMeta.name : "";
    recalc();
  });

  I18N.mountSelector($("btn-lang"));
  $("btn-theme").addEventListener("click", () => window.HangarTheme.toggle());
  document.addEventListener("langchange", () => { I18N.apply(); recalc(); });
  $("dist-replay").addEventListener("click", playMap);
  // D2 大圓／等角航線對照：打開後地圖照投影實際畫出大圓航線，再畫一條等角航線（設定存在 localStorage.hangar_rhumb）
  try { $("dist-rhumb").checked = localStorage.getItem("hangar_rhumb") === "1"; } catch {}
  $("dist-rhumb").addEventListener("change", e => {
    try { localStorage.setItem("hangar_rhumb", e.target.checked ? "1" : "0"); } catch {}
    mapKey = ""; updateMap();
  });
  $("dist-anim-speed").addEventListener("click", e => {
    const b = e.target.closest("[data-speed]"); if (!b) return;
    try { localStorage.setItem("hangar_route_speed", b.dataset.speed); } catch {}
    renderSpeedButtons(); mapKey = ""; updateMap();
  });

  const p = new URLSearchParams(location.search);
  if (p.get("from") && AIRPORTS.some(a => a.id === p.get("from"))){
    fromId = p.get("from");
    $("dist-from-input").value = AIRPORTS.find(a => a.id === fromId).name;
  }
  if (p.get("to") && AIRPORTS.some(a => a.id === p.get("to"))){
    toId = p.get("to");
    $("dist-to-input").value = AIRPORTS.find(a => a.id === toId).name;
  }
  recalc();
})();

function buildAircraftSelect(){
  const sel = $("dist-aircraft");
  sel.innerHTML = `<option value="">${I18N.t("distance.chooseAircraft")}</option>` +
    FLEET.map(a => `<option value="${a.id}">${a.name}</option>`).join("");
}

function searchScore(a, q){
  const name = a.name.toLowerCase();
  if (a.icao && a.icao.toLowerCase() === q) return 0;
  if (a.iata && a.iata.toLowerCase() === q) return 0;
  if (name.startsWith(q)) return 1;
  return 2;
}

function wirePicker(box, input, onSelect){
  const suggest = box.querySelector(".apt-cmp-suggest");
  input.addEventListener("input", () => {
    const q = input.value.trim().toLowerCase();
    if (!q){ suggest.hidden = true; onSelect(null); return; }
    const matches = AIRPORTS
      .filter(a =>
        a.name.toLowerCase().includes(q) ||
        (a.city && a.city.toLowerCase().includes(q)) ||
        (a.icao && a.icao.toLowerCase().includes(q)) ||
        (a.iata && a.iata.toLowerCase().includes(q)))
      .sort((a, b) => searchScore(a, q) - searchScore(b, q))
      .slice(0, 8);
    if (!matches.length){ suggest.hidden = true; return; }
    suggest.innerHTML = matches.map(a =>
      `<div class="apt-cmp-opt" data-id="${a.id}">
        <span class="apt-cmp-opt-name">${a.name}</span>
        <span class="apt-cmp-opt-code">${[a.icao, a.iata].filter(Boolean).join(" · ")}</span>
      </div>`).join("");
    suggest.hidden = false;
  });
  suggest.addEventListener("mousedown", e => {
    const opt = e.target.closest(".apt-cmp-opt");
    if (!opt) return;
    const meta = AIRPORTS.find(a => a.id === opt.dataset.id);
    input.value = meta.name;
    suggest.hidden = true;
    onSelect(meta.id);
  });
  input.addEventListener("blur", () => setTimeout(() => { suggest.hidden = true; }, 150));
}

/* ── 航線動畫（2026-11）：選好兩座機場就在點陣地圖上飛一趟（js/routemap.js，與首頁同一元件）。
   飛行時間＝距離 ÷ 機型巡航速度（未選機型用平均 830 km/h）× 每小時播放秒數；
   速度設定與首頁共用 localStorage.hangar_route_speed。 */
const SPEEDS = [ { k:"xslow", sec:8 }, { k:"slow", sec:5 }, { k:"normal", sec:3 }, { k:"fast", sec:1.5 }, { k:"xfast", sec:.75 } ];
const speedKey = () => { try { const v = localStorage.getItem("hangar_route_speed"); return SPEEDS.some(x => x.k === v) ? v : "normal"; } catch { return "normal"; } };
let routeMap = null, mapKey = "", mapState = null, silhouettes = null;
// 機型剪影：tools/build_silhouettes.py 產生；沒有 3D 模型的機型對應同家族或同類別的剪影
async function loadSilhouettes(){
  if (silhouettes) return silhouettes;
  try { silhouettes = await (await fetch("data/silhouettes.json?v=556")).json(); } catch { silhouettes = {}; }
  return silhouettes;
}
// 圖示大小依翼展：約 10 m（小飛機）→ 28 px，80 m（A380）→ 56 px
const planeSize = span => Math.round(Math.max(28, Math.min(56, 22 + (span || 35) * .42)));
function renderSpeedButtons(){
  const cur = speedKey();
  $("dist-anim-speed").innerHTML = SPEEDS.map(x => `<button type="button" role="radio" aria-checked="${x.k === cur}" data-speed="${x.k}">${I18N.t("home.rp.speed." + x.k)}</button>`).join("");
}
function playMap(){
  if (!mapState || !routeMap) return;
  const { from, to, km, kmh, name } = mapState;
  const hours = km / kmh, sec = SPEEDS.find(x => x.k === speedKey()).sec;
  const ms = Math.max(3000, Math.min(150000, hours * sec * 1000));
  $("dist-map-info").textContent = I18N.t("distance.map.info")
    .replace("{name}", name).replace("{kmh}", Math.round(kmh).toLocaleString()).replace("{h}", fmtHours(hours)).replace("{s}", String(Math.round(ms / 1000)));
  const apt = p => ({ lat: p.lat, lon: p.lon, code: p.meta.iata || p.meta.icao || p.meta.id, label: p.meta.city || p.meta.name });
  // 飛行中的航時倒數（2026-12）：地圖左上角顯示剩餘航時（ETE）與剩餘距離，依實際巡航時間換算，抵達後顯示 ON BLOCK
  let hud = $("dist-map").querySelector(".dist-hud");
  if (!hud){
    hud = document.createElement("div");
    hud.className = "dist-hud";
    hud.setAttribute("aria-hidden", "true");
    hud.innerHTML = `<span>ETE</span><b class="dist-hud-t"></b><span>TO GO</span><b class="dist-hud-d"></b>`;
    $("dist-map").appendChild(hud);
  }
  const hudT = hud.querySelector(".dist-hud-t"), hudD = hud.querySelector(".dist-hud-d");
  const ete = h => { const m = Math.max(0, Math.round(h * 60)); return `${Math.floor(m / 60)}:${String(m % 60).padStart(2, "0")}`; };
  const onFly = f => {
    hud.classList.toggle("on-block", f >= 1);
    hudT.textContent = f >= 1 ? "ON BLOCK" : ete(hours * (1 - f));
    hudD.textContent = `${Math.round(km * (1 - f)).toLocaleString()} km`;
  };
  onFly(0);
  routeMap.play(apt(from), apt(to), null, { flyMs: ms, holdMs: 600, onFly }).then(done => { if (done) routeMap.show(apt(from), apt(to)); });
}
async function updateMap(){
  const wrap = $("dist-map-wrap");
  if (!fromId || !toId || fromId === toId || typeof RouteMap === "undefined"){ wrap.hidden = true; mapKey = ""; return; }
  const aircraftId = $("dist-aircraft").value;
  const key = [fromId, toId, aircraftId, speedKey(), I18N.get()].join("|");
  if (key === mapKey) return;
  mapKey = key;
  const [from, to, speed, sil] = await Promise.all([airportCoords(fromId), airportCoords(toId), aircraftId ? cruiseSpeedKmh(aircraftId) : null, loadSilhouettes()]);
  if (key !== mapKey) return;
  if (!from || !to){ wrap.hidden = true; return; }
  const ac = FLEET.find(a => a.id === aircraftId);
  mapState = { from, to, km: haversineKm(from.lat, from.lon, to.lat, to.lon), kmh: speed || 830,
    name: speed && ac ? ac.name : I18N.t("distance.map.avg") };
  wrap.hidden = false;
  if (!routeMap) routeMap = RouteMap.create($("dist-map"), { minSpan: 30 });
  routeMap.setRhumb($("dist-rhumb").checked);
  $("dist-rhumb-legend").hidden = !$("dist-rhumb").checked;
  const sv = aircraftId && sil[aircraftId];
  routeMap.setPlane(sv ? `assets/silhouettes/${sv.s}.png?v=${window.aircraftAssetVersion(sv.s)}` : null, sv ? planeSize(sv.span) : 40);
  renderSpeedButtons();
  playMap();
}

async function recalc(){
  updateMap();
  const aircraftId = $("dist-aircraft").value;
  const resultEl = $("dist-result"), emptyEl = $("dist-empty");
  if (!fromId || !toId || !aircraftId){
    resultEl.hidden = true;
    emptyEl.hidden = false;
    return;
  }
  if (fromId === toId){
    resultEl.hidden = true;
    emptyEl.hidden = false;
    emptyEl.textContent = I18N.t("distance.sameAirport");
    return;
  }
  emptyEl.hidden = true;

  const [from, to, kmh] = await Promise.all([
    airportCoords(fromId), airportCoords(toId), cruiseSpeedKmh(aircraftId),
  ]);
  if (!from || !to){
    resultEl.hidden = true;
    emptyEl.hidden = false;
    emptyEl.textContent = I18N.t("distance.noCoords");
    return;
  }

  const km = haversineKm(from.lat, from.lon, to.lat, to.lon);
  const nmi = km / 1.852;

  $("dist-route").textContent =
    `${from.meta.name} (${from.meta.icao || from.meta.iata || ""}) → ${to.meta.name} (${to.meta.icao || to.meta.iata || ""})`;
  $("dist-km").textContent = `${Math.round(km).toLocaleString()} km ／ ${Math.round(nmi).toLocaleString()} nmi`;
  const rkm = RouteMap.rhumbKm(from, to), extra = rkm - km;
  $("dist-rhumb-km").innerHTML = `${Math.round(rkm).toLocaleString()} km <small>${extra < 1 ? I18N.t("distance.rhumb.same") : `+${Math.round(extra).toLocaleString()} km（+${(extra / km * 100).toFixed(1)}%）`}</small>`;

  if (kmh){
    const outboundKmh = effectiveSpeedKmh(kmh, from.lat, from.lon, to.lat, to.lon);
    const returnKmh = effectiveSpeedKmh(kmh, to.lat, to.lon, from.lat, from.lon);
    const outboundH = km / outboundKmh + 0.5;   // +30 分鐘滑行／爬升／下降緩衝
    const returnH = km / returnKmh + 0.5;
    $("dist-time").textContent = fmtHours(outboundH);
    $("dist-time-return").textContent = fmtHours(returnH);
    $("dist-speed").textContent = `${Math.round(outboundKmh).toLocaleString()} km/h`;
  } else {
    $("dist-time").textContent = "—";
    $("dist-time-return").textContent = "—";
    $("dist-speed").textContent = "—";
  }
  resultEl.hidden = false;
}
