# SKY ARCHIVE — 專案作業地圖

## 每輪主動檢查效能（使用者長期要求）

- 凡新增或修改網頁功能、素材、資料、動畫或模型，先留效能基準，實作中及交付前主動比對桌機、手機和平板的載入與操作。涉及 PWA 時要包含加入主畫面的操作情境。使用者不必再次提醒。
- 按改動內容測試捲動、搜尋、換頁、拖曳、縮放及長時間重複操作。記錄首屏、長幀、輸入反應與資源負擔。3D 另驗證模型切換、旋轉、起飛、座艙及可動件，量測檔案大小、繪製呼叫、三角面和記憶體。新細節優先用相同部位、材質相容及相同行程的合併繪製，保留分件、點選、透明排序與動畫精度。
- 可用 `python tools/bench_viewer.py b717 b727 --channel reverse` 建立本機新舊對照，或加 `--compare-batches` 隔離測試合併繪製。沿用 Codex 的原預覽分頁開啟 `http://localhost:8000/models_src/viewer_perf/index.html`。只做不搶焦點的測試，完成後恢復原預覽。不操控使用者桌面，不將測試碼、量測資料或分析追蹤送到正式網站。
- 若有退步，先定位瓶頸、修正並以同一情境重測。在 Progress.md 和交付說明中標明測試環境、結果、限制及未解風險。視窗尺寸模擬不能當成手機或平板實機測試。分頁節流或樣本不足時，不得據以宣稱實機順暢。

## 這個專案在做什麼

「天空檔案 / SKY ARCHIVE」是部署在 Cloudflare Pages 的純靜態航空資料網站與 PWA。它有四個可獨立瀏覽、可經驗證後編輯並發布的資料庫：

1. **飛行器圖鑑**：321 個機型的資料、規格、家族、比較與可互動的 Three.js 3D 檢視器；本機 321 型可開啟 3D，含 319 型機體及 2 型標明限制的概念示意。
2. **機場與跑道**：85,587 座機場的搜尋、跑道、衛星圖、比較、收藏與資料編輯。
3. **全球航空公司**：目前 594 家航空公司的公司資料、呼號、機隊、樞紐、航線、收藏與航線地圖。
4. **航空小知識**：88 個三語航空知識條目，以座艙／飛航場景的可滑動互動 UI 呈現。

網站介面支援繁中、English、日文；內容欄位通常使用 `{ "zh", "en", "ja" }`，未翻譯時由 `I18N.field()` 回退繁中。

## 執行與部署

- 本機開發：`python server.py`，開啟 `http://localhost:8000`。`server.py` 對所有回應加上 `Cache-Control: no-cache, must-revalidate`，用來避免開發時讀到舊資源。
- 正式部署：GitHub `Tachibakakeru/aircraft_archive` 的 `main` 分支由 Cloudflare Pages 自動部署；無建置步驟。
- PWA：`sw.js` 管理離線快取。頁面採 network-first，資料／靜態檔採 stale-while-revalidate；改共用資源時要同步考量 `?v=N` 與 `CACHE` 名稱。
- 不要提交 `json token/`。該資料夾是使用者的 GitHub Token 備份，已列入 `.gitignore`。

## 主要入口

| 頁面 | 用途 | 主要程式 |
|---|---|---|
| `index.html` | 首頁「出境大廳」：全站搜尋、航線示意、登機證入口、每日出發看板、機長廣播、METAR 狀態列；設計紀錄見 `docs/homepage-concept.md` | `js/home.js`、`css/home.css`、`js/i18n.js`（`home.*`） |
| `fleet.html` | 機型清單、篩選、收藏與最近瀏覽 | 頁面內程式、`js/theme.js` |
| `viewer.html` | Three.js 機型檢視器，網址為 `?model=<id>` | `js/viewer.js` |
| `compare.html` | 最多四架機型比較 | `js/compare.js` |
| `variants.html` | 機型家族與次型號參考 | 頁面靜態內容、`js/i18n.js` |
| `versus.html` | Boeing / Airbus 兩機型部位與規格比較 | `js/versus.js` |
| `airports.html` | 機場、跑道、衛星圖、收藏、比較、編輯 | `js/airports.js` |
| `airlines.html` | 航空公司、機隊、航線圖、收藏、編輯 | `js/airlines.js`、`js/globe.js` |
| `knowledge.html` | 可無限滑動的航空知識互動場景；`?topic=<id>` 直接開啟條目 | `js/knowledge.js` |
| `editor.html` | 機型部位與規格的通用編輯器 | `js/editor.js` |

## 資料與資產

### 飛行器

- `data/fleet.json`：機型清單索引與卡片資料。
- `data/<id>.json`：機型文案、部位、規格、圖片；由 `viewer.html`、`editor.html` 使用。
- `models/<id>.json`：壓縮後 3D 幾何（格式 v2）。
- `assets/thumb_<id>.png`：機型卡片縮圖。
- `data/model_inventory.json`：由盤點工具產生的 3D 模型現況與缺模清單。
- `tools/convert_fr24.py`：glTF 1.0 → 站內 v2 模型格式。
- `tools/ac3d_lib.py` 與 `tools/convert_ac3d_*.py`：FlightGear AC3D 模型的解析與轉換。
- `tools/make_thumb.py`：由 `models/*.json` 產生縮圖。
- `tools/check_model_inventory.py`：依 `data/fleet.json` 與 `models/*.json` 重建 3D 模型盤點。
- `models/blender/concorde.blend`：協和號量產型教學模型 v455，2,328 個網格物件、71 組樞軸。主架先縮短再向內收，短艙上方為固定結構，升降副翼不能連動引擎。完整重建及驗收順序見 `models/blender/README.md`。
- `tools/add_a321_gear.py`：以 Airbus A321 公開技術資料為比例參考，在原 FR24 模型上產生六輪與三組可動起落架，直接輸出站內 v2 JSON；原模型只有輪艙門，腳本可重跑。此為展示用近似模型，不是原廠 CAD。修改後須更新 `viewer.js` 的模型 fetch 版號與 Service Worker 快取。
- `models/blender/dreamlifter.blend`（2026-11-15 試作 v2，已對照波音官方照片與公開三視圖修正機身輪廓、尾翼位置，並補上三段式襟翼、襟翼滑軌整流罩、輪艙門、擺尾鉸鏈整流罩）：747-400 LCF 原創模型，249 個網格、80 組鉸鏈、8 個滑桿通道（襟翼、克魯格襟翼、擾流板、副翼、升降舵、方向舵、起落架、擺尾貨艙門）。`tools/build_dreamlifter_blender.py` 以 `D:blender.exe` 重建並匯出 `models/dreamlifter.json`，`tools/check_dreamlifter_model.py` 驗證尺寸、接地、鉸鏈數與收輪後輪胎位置。v2 新增可選欄位 `surfaces[].parent`（鉸鏈掛在另一組鉸鏈下，viewer 以 `pivotById` 處理）；起飛示範也會驅動 `flaps`／`slats` 滑桿通道。細節與已知限制見 `models/blender/README.md`。
- `tools/build_a321_gear_blender.py`：使用本機 Blender 5.2（執行檔 `D:\blender.exe`）載入 A321 v2 模型，建立可編輯的 `models/blender/a321_gear.blend`（第 1 格伸出、第 61 格收起），並以機身網格檢查前輪收起後是否露出；新增輪組幾何仍以 `tools/add_a321_gear.py` 為來源。
- v2 的 `surfaces` 可附 `part`、`channel`、`angle`，搭配 `controls` 提供三語可動部位滑桿；未附這些欄位的舊模型沿用原有展開操縱面按鈕。
- 分段收放可用 `surfaces[].start` 延後旋轉，`e[].slide`／`slideEnd` 讓網格先沿母鉸鏈座標伸縮；Blender 與 viewer 必須保持同樣時序。碰撞檢查應涵蓋正負極限與中途姿態，不能只驗靜止幾何。
- `tools/check_knowledge.py`：驗證知識條目 ID 與三語欄位完整性；執行 `python tools/check_knowledge.py`。

### 機場

- `data/airports.json`：全庫搜尋索引（約 11 MB）。
- `data/airport_count.json`：首頁用的輕量機場數量。
- `data/details/<ISO>.json`：依國家分桶的跑道與詳細資料；開啟機場時才載入。
- `data/airport_codes.json`：ICAO/IATA → 機場名稱、城市、座標，用於航空公司編輯時的自動完成與連結。
- `data/countries.json`、`data/city_names.json`：國家與城市本地化。
- `data/airports_custom.json`、`data/airports_data_edits.json`：由站內編輯器發布的自訂機場與既有資料覆寫。
- `tools/build_airports.py`：匯入 OurAirports CSV，生成上述機場資料。

### 航空公司

- `data/airlines.json`：航空公司主資料（含 ICAO、IATA、Aviation Call Sign、機隊、樞紐、航線、三語介紹與 `tier` 分類；`cargo` 為貨運／快遞航空）。
- `data/airline_geo.json`：樞紐／航線文字到 ICAO 與座標的映射；決定是否可連到機場頁與畫在地球上。
- `js/airlines.js`：保留主資料為基底，再疊加本機草稿；不可用整份舊草稿取代伺服器資料。

### 航空小知識

- `data/knowledge.json`：88 筆主題，展示場景為 `instrument`、`runway`、`nav`、`systems`；各條目的 `category` 可為天氣、機場、導航、系統等內容分類。條目可附三語 `sections` 與 `sources`，用來呈現分段圖例與參考連結。
- `js/knowledge.js`：三份內容複製形成無縫輪轉、覆蓋式詳情與本機／發布編輯。
- `css/knowledge.css`：輪轉、儀表與互動場景外觀。
- 新增知識條目或其他內容頁時，圖片是可選欄位，但編輯器須提供網址加入、本機上傳及逐張移除；引用外部實拍圖時保留來源、作者／授權與三語圖說，不使用生成圖冒充實景。
- 如從多人共用的實拍照片裁出特定部件，須使用原圖像素裁切、標明裁切修改、保留原作者與授權連結，並確認每張裁圖只呈現對應條目。

## 共用核心

- `js/i18n.js`：全站 UI 字典與內容欄位回退。新增介面字串時三種語言都必須新增。
- `js/theme.js`：深淺色主題、Service Worker 註冊，以及回機隊時保留搜尋條件。
- `js/ui.js`：共用 UI 行為，例如最近瀏覽列的拖曳捲動，以及所有自動完成下拉選單的方向鍵／Enter／Esc 操作。
- 介面中所有可捲動區域與下拉選單都必須隱藏原生滾輪軸；保留滑鼠滾輪、拖曳、觸控與鍵盤操作。瀏覽器原生選單若無法隱藏捲軸，改用站內自訂選單，不需再向使用者確認。
- `js/auth.js`：編輯鎖。正式站優先用 `/api/verify` 與 Cloudflare 的 `EDITOR_PASSWORD`；本機才退回瀏覽器 SHA-256 雜湊。
- `js/storage.js`：所有編輯發布均透過 `Storage.save(id, data)`；優先 `/api/gh-save`，再退回使用者瀏覽器內的 GitHub Token，最後下載 JSON。
- `functions/api/verify.js`、`functions/api/gh-save.js`：Cloudflare Pages Functions。Cloudflare 環境變數需有 `EDITOR_PASSWORD`、`GH_OWNER`、`GH_REPO`、`GH_TOKEN`；`GH_BRANCH` 可選（預設 `main`）。
- `functions/api/metar.js`：`/api/metar?ids=RCTP`，轉接 aviationweather.gov 的 METAR／TAF，Cloudflare 快取 5 分鐘；不需環境變數。本機 `server.py` 沒有 `/api`，機場天氣會顯示「需部署到 Cloudflare」。

### 2026-11 全站 UI 改版新增的共用模組（設計紀錄：`docs/homepage-concept.md`、`docs/site-redesign.md`）

- `css/style.css`：子頁設計 token 改為亮藍天空／夜航深藍。**`--amber` 是歷史名稱，現在代表主強調色（天空藍）**；收藏用 `--gold`、警示 `--warn`、天空帶 `--sky-1/2/3`、`--sky-ink`、`--glass*`、標題字 `--display`。也定義 `data-ico="名稱"` 線條圖示系統（CSS mask、跟著文字顏色；**不要再用 emoji 當按鈕圖示**）、跑道進度條樣式。字體（Barlow Condensed、IBM Plex Mono 拉丁子集）自帶在 `assets/fonts/`。
- `css/home.css`＋`js/home.js`：首頁「出境大廳」（不載入 style.css，token 名稱自成一套：`--azure`、`--hero-ink`…）。含我的登機證夾（三種收藏）、翻牌看板（`tileCard`／`flapTo`／`swapRow`，字格 class `tile`＋`tt/tb/tft/tfb`）、看板與機長廣播的自動輪換（`makeAuto()`）。`home.css` 有 reduced-motion 全域關閉動畫的規則，要照常播放的動畫須在檔案末段的 reduced-motion 區塊用 `!important` 排除。
- `js/sitebar.js`（defer）：子頁頂部導覽列，會把頁面的 `#btn-lang`／`#btn-unit`／`#btn-theme` 搬進去；3D 檢視器不插入。
- `js/skytime.js`＋`css/sky.css`（全站）：依所選時區（`hangar_tz`）設定 `<html data-sky="dawn|day|dusk|night">` 改天空漸層；`[data-skyclock]` 時鐘（翻頁式；`compact` 為導覽列縮小版）、`[data-tzpicker]` 站內時區選單；派發 `skychange`、`tzchange`。`sky.css` 必須在 style.css／home.css 之後載入。**sky.css 全站載入，class 一律加前綴**（時鐘卡片是 `sk-flip`；曾因 `.flip` 撞名讓首頁看板代碼消失）。
- `js/transition.js`＋`css/transition.css`（全站，放 `<head>`）：換頁過場。前往左→右、上一頁右→左、下一頁左→右（依歷史紀錄位置判斷；會包裝 `history.replaceState` 保留 `txIdx`）。正式站是乾淨網址（`/airlines`，Cloudflare 會把 `*.html` 308 轉址），頁面判斷一律用去掉 `.html` 的檔名。`localStorage.hangar_tx = "off"` 可關閉。
- `js/extras.js`（defer）：座艙音效（Web Audio、預設關、`hangar_sound`）、首頁航空紀念日橫幅（`?date=MM-DD` 可預覽）、首頁 Logo 飛越、收藏蓋章。
- `js/routemap.js`＋`css/routemap.css`：點陣世界地圖＋大圓航線動畫元件（首頁隨機航線、航線規劃、距離計算共用），`setPlane()` 可換機型剪影。
- `js/runway.js`：大檔下載的跑道進度條（機場頁 `airports.json`；壓縮傳輸時用 `expectedBytes` 估算，資料大幅變動時更新 `js/airports.js` 裡的數值）。
- `js/metar.js`：機場詳情的即時天氣（自行解析 METAR、飛航類別、風向袋、建議跑道）。
- `404.html`：「航班取消」頁，用 `<base href="/">`（Cloudflare 對任何不存在的路徑回應此檔）。
- 新資料與產生工具：`data/route_airports.json`（`tools/build_route_airports.py`，1,172 座大型機場）、`data/landmask.json`（`tools/build_landmask.py`，0.5° 陸地遮罩）、`assets/silhouettes/*.png`＋`data/silhouettes.json`（`tools/build_silhouettes.py`，由 3D 模型產生俯視剪影並對應 184 機型）、`assets/earth_daymap_1k/2k.jpg`（地球漸進貼圖）、`assets/icon*.png`（App 圖示）。新增 3D 模型後要重跑 `build_silhouettes.py`。
- 常用 localStorage 鍵：`hangar_tz`、`hangar_route_speed`、`hangar_route_pin`、`hangar_al_view`、`hangar_vscene`、`hangar_sound`、`hangar_tx`、`hangar_anniv_dismiss`、`hangar_board_auto`、`hangar_pa_auto`（首頁看板／機長廣播自動輪換秒數，0 = 手動）。
- 動畫與「減少動態效果」：使用者明確要求首頁航線與換頁動畫在系統開啟 reduced-motion 時仍要播放（曾因此被誤認為沒有動畫），不要再以 reduced-motion 直接略過。
- Cloudflare Pages 部署偶爾卡在 initialize：先 Cancel 卡住的部署再 Retry；只改文件的提交可在訊息加 `[CF-Pages-Skip]` 避免多佔建置名額。

## 編輯與發布規則

1. 先以本機伺服器測試；不要用 `file://`，否則 `fetch` 會失敗。
2. 使用者要求本地檢查時，**不要 push**，直到明確同意。
3. 資料編輯必須明確按「儲存本機」才寫入草稿；關閉編輯器的未儲存修改應還原。
4. 發布時必須經 `requireAuth()`，並用 `Storage.save()`，不能將 Token 寫入資料檔或前端原始碼。
5. 新增／調整航空公司樞紐或航線後，補 `data/airline_geo.json`；可解析的機場才應產生連結。
6. 改動任何已被快取的 CSS、JS、資料 fetch URL 或 HTML 引用時，更新相關 `?v=N`；改快取策略時同步更新 `sw.js` 的 `CACHE` 名稱。
7. 修改 JSON 後先驗證：`Get-Content -Raw <file> | ConvertFrom-Json | Out-Null`。

## 3D 模型注意事項

- 新增模型的標準流程：來源／授權確認 → 轉換至 `models/<id>.json` → 產生縮圖 → 新增 `data/<id>.json` → 更新 `data/fleet.json` → 實際檢視部位分類與起落架。
- `viewer.js` 同時支援舊格式與 `meta.format = 2` 壓縮格式。
- 來源授權在 `README.md` 有記錄；新增模型不得沿用未取得適當授權的紋理或標誌。

## Antonov 與 C-5 家族（2026-11-27）

- 飛行圖鑑收錄 Antonov 歷史型錄的 23 個主要動力機型，以及 Lockheed C-5A／B／C／M。安特諾夫各設計支系及 C-5 主要改型在機型家族頁可直接點開詳情。以機型頁的來源及次型號條件為準，C-5C 的 1989 財政年度是交付時間。
- 本輪新增 26 個純資料條目。圖鑑共 210 個機型，50 個有 3D、160 個待補。使用 `python tools/check_model_inventory.py` 重建盤點。

## Blender 補建飛機模型備忘（2026-11-16）

- 協和號、Dreamlifter、A321neo 的可編輯來源在 `models/blender/`。可攜檔在 `models/glb/`，由 `tools/export_blender_glb.py` 從對應的 `.blend` 重建，保留分件、材質與一段示範動畫。若更新其中一架的來源，對應 GLB 與站內 JSON 一併重匯出。
- 獨立引擎轉子沿用 v2 `surfaces[]` 樞紐，`rpm` 為展示轉速。短艙和風道保持固定，Blender 與 GLB 示範時間軸需保留可動轉子。
- 預覽驗證只用 Codex 的內建網頁分頁，沿用既有的本機預覽。使用者要求停止擷取 Windows 桌面或操作其桌面視窗。
- 舵面驗收同時檢查滑桿數值與模型實際轉角。`Surface.hinged()` 接收弧度，呼叫端以 `rad()` 轉換度數。A321neo v3 的五個副翼、升降舵及方向舵鉸鏈均有角度回歸檢查。
- 現行範例：Dreamlifter 與 A321neo Cabin Flex／LEAP-1A 以 `surfaces[].motion` 安排輪艙門先打開、輪組移動、門再關閉。`tools/check_gear_clearance_blender.py` 在兩架的 `.blend` 抽樣 401 個姿態檢查門與輪組；A321neo v2 同時檢查輪胎對外殼、襟翼對滑軌整流罩的干涉，以及收輪後輪胎是否露出腹部。官方參考、重建指令與展示近似事項見 `models/blender/README.md`。

- 來源：[arjun988/blender-skills](https://github.com/arjun988/blender-skills/tree/904f095d8f36a6e72adaebb08d07f884a074743d)（MIT，已核對此版）。開始補建缺少的機型、重做外型或調整可動部位時，先從 `data/model_inventory.json` 確認缺模，讀本節與 `models/blender/README.md`，按任務查上游對應技能。本節已整理成可直接採用的流程。
- **比例先行｜`blender-director` 的 [reference-image-match](https://github.com/arjun988/blender-skills/blob/904f095d8f36a6e72adaebb08d07f884a074743d/.claude/skills/references/reference-image-match.md)、`vehicle-artist`**：確認實際次型號，優先用原廠尺寸、三視圖及多角度實拍。以公尺建立機身站位，先對準翼展、機鼻、翼根、垂尾、引擎和接地姿態，再做細節。以正投影側／頂／正面比比例，以同角度斜視照片核對曲面；先校正視角，再判斷形狀誤差。標記資料不足的部位與示意尺寸。
- **幾何與材質｜`hard-surface`、`asset-optimization`，有貼圖時再用 `uv-workflow`／`materials`**：分開機身、玻璃、短艙、輪組與各可動面。沿用協和號與 Dreamlifter 的截面放樣和對稱產生方法；左右動作有差異時分開處理。接縫、門框和整流罩以版型特徵及可辨識度決定細節量。只簡化不影響輪廓、部位點選或鉸鏈的網格，檢查退化面、非預期開口、法線、三角面數、材質數與匯出大小。
- **機械動作｜`rigging`、`animation`**：用 Empty、局部旋轉軸及父子鉸鏈表示組件，對應站內 `surfaces[].parent`、`start`、`e[].slide`／`slideEnd`。依可查證的機構設定方向與先後順序；輪艙門只在輪組有足夠淨空時讓輪組進出。逐段檢查端點與多個中途姿態，尤其在輪艙門與起落架交會時；示意角度明確標註。
- **匯出與驗收｜`export-pipeline`、`qa-review`**：優先沿用本機 Blender 背景模式與現有 Python 建模腳本，保留可編輯的 `.blend`，交付原生 v2 JSON、縮圖與剪影並更新圖鑑索引及盤點。Blender 使用公尺、機鼻 +X、Z 向上；網站為機鼻 +X、Y 向上、機長正規化為 12。除檢查比例、接地、索引及鉸鏈外，須在原本機預覽分頁檢查多角度成品、部位點選、滑桿全行程及適用的起飛示範。上游遊戲引擎／FBX 設定不直接套用；MCP 有可用連線時可輔助預覽，現有建模管線可獨立執行。

## UI／動畫 Skills（2026-11-07 17:31 新增）

- 來源為 [emilkowalski/skills](https://github.com/emilkowalski/skills)（MIT）與 `modern-web-guidance`（見表）。專案安裝記錄在 `skills-lock.json`，更新專案技能用 `npx skills@latest update -p`。
- 在此專案的 Codex 或 Claude Code 對話中，直接寫「用 `技能名稱` 檢查／修正某個頁面，交付某種結果」。已安裝的技能也可由代理依任務選用。Codex 可讀 `.agents/skills/<名稱>/SKILL.md`，Claude Code 可讀 `.claude/skills/<名稱>/SKILL.md`。

| Skill | 用途 | 本專案適用處 |
|---|---|---|
| `emil-design-eng` | 介面細節與動畫決策總原則 | 全站緩動曲線、時長、陰影 |
| `improve-animations` | 全站動畫稽核，產出 `plans/NNN-*.md` 實作計畫（本身不改程式） | 定期稽核 CSS／JS 動畫 |
| `animation-performance` | 掉幀診斷、只動 transform／opacity | 3D 檢視器、地球儀、機場頁大檔載入時的動畫 |
| `choreograph` | 多元素進場順序與時間差 | 換頁過場、首頁區塊進場、翻牌看板 |
| `mobile-native` | 讓網頁在手機上更像原生 App | PWA、安全區域、觸控 hover |
| `break-ui` | 用極端資料壓力測試版面 | 超長機場名、空搜尋結果、594 家航空公司列表 |
| `modern-web-guidance` | Chrome／Edge／Firefox／MDN 維護的現代網頁寫法指引（2026-11-14 新增，來源 [GoogleChrome/modern-web-guidance](https://github.com/GoogleChrome/modern-web-guidance)，Apache-2.0） | 改 HTML／CSS／前端 JS 前查最新寫法；`npx -y modern-web-guidance@latest legacy-scan .` 掃過時寫法 |

- 稽核範例：「用 `improve-animations quick` 檢查全站動畫，先列優先順序」或「用 `improve-animations plan` 為跑道進度條寫一份效能改善計畫」。計畫放在 `plans/`，`plans/README.md` 為總表。要改程式時，可另請代理依指定計畫實作。2026-11-07 的首次稽核記在 `Progress.md`。
- 單點任務範例：「用 `animation-performance` 診斷機場頁載入時的掉幀」；「用 `choreograph` 安排首頁看板的進場順序」；「用 `mobile-native` 檢查 iPhone 點擊後的 hover 殘留」；「用 `break-ui` 在本機預覽測試超長機場名和空結果，先列問題」；「用 `emil-design-eng` 評估搜尋面板的開關速度」。
- 套用技能時以本專案既有決定為準。首頁航線、換頁過場、翻頁時鐘與翻牌看板在 reduced-motion 下照常播放。過場保留既定的 0.9／1.0 秒及 `--tx-ease`，跑道起飛與翻牌下落沿用現有 ease-in。詳見 `AGENTS.md` 的共用核心說明。
- `.claude/skills/` 與 `.agents/skills/` 已列入 `.gitignore`，Git 只追蹤 `skills-lock.json`。可在專案根目錄用 `npx skills list` 查看安裝狀態。換電腦時用 `npx skills experimental_install --frozen-lockfile` 從鎖定檔還原至 `.agents/skills/` 並驗證內容雜湊。Claude Code 若需要自己的安裝目錄，可用 `npx skills@latest add emilkowalski/skills -s <名稱> -a claude-code --copy -y`，並檢查這次安裝是否更新鎖定檔。詳見 [Skills CLI 指令文件](https://github.com/vercel-labs/skills/blob/main/docs/commands.md)。

## 持續紀錄規則

- `Progress.md` 是本專案的工作日誌與待辦單。每次本 task 回答涉及檢查、決策、改動、測試、提交或發現新問題時，都要同步更新。
- 更新時記錄日期、範圍、結果與未解事項；不要記錄 Token、密碼或其他機密。
- 開始新工作前先讀 `Progress.md`，避免覆蓋使用者未提交的資料或重做已完成工作。
- 每次回答都要即時更新 `Progress.md`，條目標題或內容附日期與時間（YYYY-MM-DD HH:MM）；回答結尾條列本輪改動。`AGENTS.md` 與 `CLAUDE.md` 的新增段落保持同步。

- An-225 可動版的來源、授權、重建與限制見 models/blender/README.md。tools/build_an225.py 轉換指定版本的 FlightGear 機模，tools/build_an225_blender.py 同步產生可編輯 Blender 與 GLB。改動後執行 check_an225_model.py 與 check_an225_clearance_blender.py 檢查機體尺寸、裝載接地與輪胎對艙門的淨空。

## C-5M Super Galaxy 可動模型（2026-12-01）

- C-5M 已有站內 v2 模型、可編輯 Blender 與含動畫的 GLB。圖鑑目前 210 型、51 型有 3D、159 型待補。重建使用 `tools/build_c5m_blender.py`，驗證使用 `tools/check_c5m_blender.py`。規格依據、裝卸時序與近似項目見 `models/blender/README.md`。

### A350-900 外部與座艙連動

- 外部以 Flightradar24 原模型分件、保留貼圖，再補三組起落架、輪艙、雙發與飛控。以 `python tools/build_a359.py` 重建站內模型，Blender 背景執行 `tools/build_an225_blender.py -- a359` 重建外部 Blender 與 GLB；以 `tools/check_an225_clearance_blender.py -- a359` 驗證收輪淨空。
- `cockpit-a359.html` 的雙桿可同步或分推，`js/a359-instruments.js` 將推力、側桿與外部部件位置畫在座艙螢幕上。座艙與外部頁透過連結的 URL fragment 保留部件狀態。網頁上的 N1 與側桿提示供地面操作展示。

### 每次建模驗收：襟翼與滑軌整流罩

- 每次新增或修改有襟翼的機型，先確認左右翼各滑軌的固定前段、活動後段與相鄰襟翼。轉換外部模型時依幾何位置辨識，尤其留意翼根整流罩可能被來源檔命名為艙門。
- 檢查收起、放下、收回及中途位置，逐一比對左右翼的襟翼與前後罩、前罩與後罩。有縫翼或其他相鄰可動件時也檢查獨立與聯動操作。檢查實際匯出的網格，在本機預覽從翼後與翼下核對。A350-900 可執行 `blender -b --python-exit-code 1 -P tools/check_a359_flap_clearance.py`，每 1% 抽樣一次。

### ATR 72-600 外部模型

以 tools/build_atr72.py 從指定版本的 FlightGear ATR72 建立站內模型和貼圖，以 tools/build_an225_blender.py -- atr72 匯出 Blender 與 GLB。規格、地面操作、來源與授權見 models/blender/README.md。修改飛控時執行 tools/check_atr72_blender.py，同時檢查獨立的配平片、左右滾轉擾流板與副翼的方向、螺旋槳變距、起落架、艙門，以及襟翼對滑軌整流罩的淨空。

## 全站動效 motion.js（2026-12-10）

- `js/motion.js`＋`css/motion.css` 載入於首頁、機隊、機場、航空公司、知識、比較、家族、對比、距離、3D 檢視器。內容：捲動連動淡入淡出（支援 `animation-timeline: view()` 的瀏覽器往回捲時反向淡出，其他瀏覽器一次性進場）、頁首航程進度條（FL 高度）、頁尾降落跑道與 GO AROUND、子頁翻牌標題、首頁登機證數字跳動、搜尋框 ICAO 音標、機型卡縮圖飛進 3D 檢視器、列表篩選／排序重排、雷達空狀態（NO TRAFFIC／RADAR STANDBY）、機場與航空公司加入比較的飛行票根、機場詳情跑道羅盤的彩色跑道燈（有燈光的跑道：白色邊燈、黃色警示段、綠色入口燈、紅色末端燈、白色進近橫排與順序閃光燈；平常微亮，滑鼠移上或點一下全亮並依序閃，羅盤由 `js/airports.js` 的 `compassSVG()` 畫）。品牌字標由 `js/extras.js` 的 `renderBrand()` 套到首頁 `.brand` 與子頁 `.site-brand`：SKY ARCHIVE 的 K 為起飛、A 為三角翼、I 為俯視跑道；副標文字含「空」時（中文、日文）框進舷窗，樣式在 `css/sky.css`。網站圖示（`assets/icon.svg`、`icon-180/192/512.png`）使用 2026-11 的圓框版：天空藍底、白色圓框、虛線航跡與爬升中的飛機（2026-12-11 從 commit `32e4763` 還原）。2026-12 的舷窗三角翼版保留在 `assets/icon-window/`，由 `python tools/make_icons.py` 產生到該資料夾；要換回舷窗版時，把該資料夾的四個檔案複製到 `assets/`。改圖示後，各頁與 manifest 的 `?v=` 要加一（目前是 4）。首頁手機版（≤760px）的登機證與熱門航點為橫滑對齊卡片列，寫在 `css/home.css`。另有：首頁主視覺穿雲爬升（捲動時雲層以不同速度下移、天色變深）、登機證捲入時從票口印出與滑鼠移上撕開票根、比較頁「只顯示差異」的駕駛艙撥桿開關（樣式在 `css/compare.css`，座艙音效開啟時有喀聲）、3D 檢視頁標題下的上一架／下一架（依名稱、只含有 3D 的機型，標題區可左右滑）。深淺色切換的舷窗遮光板寫在 `js/theme.js` 的 `toggle()`（3D 檢視器不用）。第二輪（2026-12-11）：首頁 METAR 電傳打字、航線 HUD 數字滾動與代碼翻牌、航線圖飛機航行燈（`js/routemap.js` 的 `NAV_LIGHTS`，換剪影時由 `setPlane` 重擺；樣式在 `css/routemap.css`）；機場詳情衛星圖從高空下降與高度讀數、跑道羅盤指針擺動回正（`compassSVG()` 的 `.rw-needle`）；航空公司機尾牆依序翻出；比較頁同單位規格的比例條；3D 檢視器載入的 N1 轉速錶（載入失敗顯示 START ABORTED）；距離頁飛行中的剩餘航時與距離（`RouteMap.play` 新增 `onFly` 回呼）；全站塔台廣播 `window.SkyTower.say()`（機場／航空公司加入或移出比較時廣播，航空公司頁原本的提示也改走這裡，編輯器頁的 `.toast` 改成同樣式）。第三輪：機隊時間軸改成虛線計畫航路，捲動時實線航跡畫下、年份節點點亮（CSS 具名 view timeline `--mo-tl`）；比較頁「俯視比例疊圖」（`js/compare.js` 的 `renderTopCompare()`，用剪影 alpha 量翼展像素再依 `data/silhouettes.json` 翼展換算，機頭對齊，換機型時平滑縮放）；機型家族頁每個家族的航路與小飛機（motion.js `variantsRoute()`，換行時下一行從左側續飛）；機場天氣風向袋依風速／陣風擺動與天氣小畫面（`js/metar.js` 的 `sceneSVG()`，晴、雲、雨、雪、冰雹、雷雨、霧靄；卡片窄於 400px 時縮在右上角）；小知識詳情的補充改為 FMC 綠字並逐字打出（motion.js `fmcType()`）。第四輪（2026-12-11）：小知識儀表通電自檢（motion.js `SELFTEST`，捲進畫面或滑鼠移上時指針先掃到底再回示範值，DME 與無線電高度數字跟著跑）；航空公司詳情的機隊比例長條（`css/airlines.css` `.al-fleet-bar`）；斷線與恢復連線的塔台廣播（motion.js `radioWatch()`，NORDO／RADIO CONTACT）；404 頁的等待航線（寫在 `404.html` 內，該頁不載入 motion.js，自己讀 `hangar_motion`）；機型卡滑鼠移上時抬頭離地（`css/motion.css`，以縮圖寬 50%、高 69% 的主輪為軸）；機場跑道羅盤的風向箭頭與較適合跑道（`js/airports.js` `markWind()`，用 `AptWeather.render()` 回傳的風與跑道；有燈光的那一端進近燈全亮，沒有燈光的畫綠色落地箭頭；只依風向推算，不代表機場實際使用中的跑道）；航空公司航線地圖的弧線依序畫出、小飛機沿線飛（`js/globe.js` `setRoutes()`／`stepRoutes()`；Three.js 是延遲載入，模組層級不能 `new THREE.*`）；3D 檢視器「繞機檢查」（`js/viewer.js` `startWalk()`，機鼻 +X、左翼 -Z，依序停機鼻、左側、機尾、右側）。工具列整合（2026-12-11）：機隊、機場、航空公司頁的 `.fleet-toolbar.tb` 只留搜尋、檢視切換（`.tb-chip`，`aria-pressed`）與「篩選」「工具」抽屜（`.tb-drawer`，由 `js/sitebar.js` 的 `toolbar()` 開合，篩選數字由各頁 applyAll 後呼叫 `SkyToolbar.sync()`）；樣式與動畫在 `css/style.css`「工具列整合」。繞機檢查只被會搶鏡頭的控制鈕停止，開始時自動收起面板。
- 第五輪（2026-12-11）：首頁搜尋起飛（`js/home.js` 的 `takeoff()`／`go()`：按 Enter 或搜尋時「出發」與「目的地」之間的小飛機滑行後拉起、身後畫虛線航跡，再用合成的連結點擊換頁，所以搜尋也有換頁過場；窄螢幕隱藏小飛機時直接換頁）；首頁「機上工具」卡的圖示滑鼠移上動畫（`css/motion.css` H4）；對比頁 VS 進場（`js/versus.js` 的 `entrance()`，兩架從左右滑入，兩張機型卡交界上的 `.vs-clash` 徽章蓋下（絕對定位借格線定位，不佔格子，否則 B 卡會被擠到下一列），換其中一架只重播那一側；換頁布幕還在時延後 700 ms）；比較頁航程圈（`js/compare.js` 的 `renderRangeMap()`：以選定樞紐為中心的方位等距投影點陣圖，航程取自規格表「飛行距離／航程」的 km 數，圓內樞紐亮綠點；出發機場存在 localStorage `hangar_range_from`；比較頁因此另載 `js/routemap.js` 借用 `RouteMap.loadMask()`）；距離頁大圓／等角航線對照（`RouteMap.setRhumb()`、`RouteMap.rhumbKm()`；打開時大圓航線不加美化弧度，設定存在 `hangar_rhumb`）。效能：`js/globe.js` 與 `js/routemap.js` 用 IntersectionObserver，畫面外時不重畫（飛行時間照常前進）。本機 `server.py` 也提供 `/api/metar`（轉接 aviationweather.gov，格式同 `functions/api/metar.js`），重新啟動 `python server.py` 後本機預覽就有真實天氣。
- 系統開啟「減少動態效果」時，這批新效果關閉或改成單純淡入；既有的換頁過場、翻頁時鐘、翻牌看板照常播放。網址加 `?motion=full` 可在這類裝置上預覽完整動效（記在 localStorage `hangar_motion`），`?motion=auto` 恢復跟隨系統。
- 新增會重新渲染的列表時，若要有重排動畫，把容器 id 加進 motion.js 的 `LISTS`；項目以 `[data-cmp-id]`、`data-id` 或第一個連結的 href 對應。

### Embraer E195-E2 外部模型

以 Blender 執行 `tools/build_e195e2_blender.py` 重建原始模型與站內 JSON。使用該 .blend 執行 `tools/check_e195e2_blender.py` 驗證輪艙、滑軌與飛控，再執行 `tools/export_blender_glb.py` 更新可攜動畫檔。尺寸來源、行程與抽樣範圍見 `models/blender/README.md`。

### 舊機型地勤部件後處理

修改 A321、A321neo、A350-900、協和號、Dreamlifter、ATR 72-600、An-225 或 C-5M 的基礎模型後，執行 tools/add_ground_access.py 與 tools/check_ground_access.py，同步站內模型、Blender 與 GLB。指令、各機型適用的門板，以及比對範圍見 models/blender/README.md。

### Airbus A320neo LEAP-1A（2026-12-13）

A320neo 與 A321neo 共用建模程式。使用 Blender 依序執行 `tools/build_a321neo_blender.py -- a320n`、`tools/add_ground_access.py -- a320n`，保留兩處機型參數。第一步省略參數會產生 A321neo。對完成的 a320neo.blend 執行 check_gear_clearance_blender.py，再執行 check_ground_access.py -- a320n。檢查輪艙、單縫襟翼與滑軌、縫翼與吊架、反推套筒及各扇艙門。重建指令及展示限制見 models/blender/README.md。此版圖鑑共 210 型，54 型已有 3D，156 型待補。

### Airbus A319neo LEAP-1A（2026-12-13）

以 Blender 依序執行 `tools/build_a321neo_blender.py -- a319n`、`tools/add_ground_access.py -- a319n`。採每側一扇翼上出口，右側前、後兩扇貨艙門。共用機翼以軸距定位，尾段以全長定位。修改前緣縫翼要驗證 20 根滑軌的兩端，在整段行程中都留在各自的縫翼與翼盒內。執行 check_gear_clearance_blender.py 及 check_ground_access.py，並核對 GLB 的滑軌平移動畫。指令及限制見 models/blender/README.md。

### Airbus A321XLR LEAP-1A（2026-12-13）

以 Blender 依序執行 `tools/build_a321neo_blender.py -- a321xlr`、`tools/add_ground_access.py -- a321xlr`。此型內側單縫、外側雙縫，每翼兩個固定翼上出口。主輪尺寸與 A321neo 不同，調整樞軸或翼身整流罩後應執行 check_gear_clearance_blender.py 與 check_ground_access.py。後中央油箱為獨立部位 `rct`，資料中的 `internal: true` 讓檢視器僅在選取時透視，關閉時恢復視角。檢查手機直向與桌面側欄都能看到油箱。指令、來源及近似範圍見 models/blender/README.md。

### E190-E2、ATR 72-600F、737 MAX 7／8／9（2026-12-22）

- E190-E2 使用 build_e195e2_blender.py -- e190e2。737 MAX 7／8／9 使用 build_737max_blender.py -- b37m、b38m 或 b39m。每型在新的 Blender 背景程序中重建，再開啟對應 .blend 執行 check_e195e2_blender.py、export_blender_glb.py。737 主輪外側刻意外露，前輪必須完全遮蔽。
- ATR 72-600F 由 build_atr72f.py 讀取現有 ATR 72-600 站用模型重建。Blender 使用 build_an225_blender.py -- atr72f 匯出，跑 check_atr72_blender.py 和 check_ground_access.py，均加 -- atr72f。
- 新增或修改可動模型時，除干涉檢查外，逐段確認艙門及其外緣不會穿過展示地面。縫翼導軌前後兩端要各自留在縫翼與翼盒內。各型參考、指令及示意限制詳見 models/blender/README.md。

- 737 MAX 前後腹艙門依 Boeing D6-38A004 §2.7.7 的剖面與淨開口驗收。重建 MAX 衍生型時維持上緣鉸鏈、整片向內上收，並檢查門把下方淨高。只檢查是否穿模無法發現門板半開擋住通道的問題。

### 737 MAX 10 與 E175（2026-12-22）

- 以 Blender 背景模式執行 tools/build_737max_blender.py -- b3xm 或 tools/build_e175_blender.py。開啟各自的 .blend 執行 tools/check_e195e2_blender.py，再用 tools/export_blender_glb.py 匯出。MAX 10 要驗主輪離地伸長及收輪前縮回。E175 採第一代加大翼尖版，獨立檢查內外襟翼和滑軌罩。
- 跨軟體優先使用 models/glb/ 的單檔動畫，編修使用 models/blender/ 原檔。驗收須檢查外部資源、空白場景回匯及可動件變換。網站滑桿由 viewer.js 控制，分享前查各機型的來源及授權。

### 擾流板槽與輪艙門驗收（2026-12-22）

- 補機型時要核對擾流板下面原本是翼梁、襟翼、凹槽或通孔。新建翼盒優先使用 Surface.spoiler_box() 及 spoiler()，不要把薄片直接疊在完整上蒙皮上。對照實機後保留翼下蒙皮，分別看襟翼收起、後移時的透視。從翼後上方拉滿兩支滑桿再檢查，展開預設僅帶 35% 擾流板。
- 主輪要核對放下、過渡、完全收起三種實機照片，辨別輪面是否外露、內門是否關回、支柱旁護板的位置和大小。E175、737 MAX 主輪輪面外露，E190-E2／E195-E2 有內門。逐型檢查輪胎、支柱、開口邊條、整流罩及相鄰襟翼。不要用整片後翻擋板代替外側護板。
- 詳見 models/blender/README.md。以 Blender 執行 tools/check_spoiler_bays.py 驗網站成品與 GLB，並保留各機型原本的行程檢查。

### C919 與 A350-1000（2026-12-22）

- 圖鑑現有 210 型，其中 65 型有 3D，145 型待補。兩機外部在 Blender 背景模式用 tools/build_c919_a35k_blender.py 加 -- c919 或 -- a35k 重建。機身站位、翼面分段、輪距、主輪軸數及輪門外形須依各機對照，不可整機等比例縮放。
- 用各自的 .blend 執行 tools/check_e195e2_blender.py 驗 301 姿態，再以 tools/export_blender_glb.py 匯出。兩機完成後跑 tools/check_spoiler_bays.py。每次輪艙修形也要從翼根上方看後梁，檢查下表面切口有無穿透上蒙皮。實機依據和示意限制見 models/blender/README.md。

### A330neo、轉子標記及起飛接地（2026-12-22）

- 210 型中已有 67 型有 3D，143 型待補。以 tools/build_c919_a35k_blender.py 加 -- a339 或 -- a338 重建。Trent 7000 旋轉標記內建於生成器。另十型重建時須在外部模型、地勤部件和擾流板凹槽完成後，再以 Blender 執行 tools/fit_spinner_marks.py -- 機型ID。對照 [重建說明](models/blender/README.md)。
- 逐型查證風扇錐實拍、主輪架離地前後的傾斜方向和收納順序。勿把單軸輪加上前後輪架角，勿把旋轉辨識標記一律當作防鳥擊裝置。起飛示範在既有幀迴圈內先算滑桿再套輪架姿態，退回時復位。修改舊輪架網格順序要檢查 js/viewer.js 的 takeoffSupport、輪架桿件與轉軸。用 Three.js r128 跑 tools/check_takeoff.cjs，逐型結果和限制見 [輪架與引擎盤點](docs/takeoff-gear-audit.md)。

### 波音寬體與 C909（2026-12-22）

- 圖鑑共 210 型，72 型有 3D，138 型待補。b78x、b779、b77f、b763f、c909 以 Blender 執行 tools/build_widebody_c909.py -- 機型ID。重建、試驗與來源見 models/blender/README.md。
- 建模與修改後一併驗證反推收放前降速、部分展開鎖速、完全展開後可加速、收輪與反推互鎖。按實機判斷旋轉標記、輪架前後軸姿態與半槓桿支點。可摺翼尖的航行燈須查證燈位。執行 tools/check_e195e2_blender.py、tools/check_spoiler_bays.py 及 tools/check_takeoff.cjs，並以實際檢視器核對。

### C-5 原型系列與七款公務機（2026-12-22）

- 圖鑑 210 型中 82 型有 3D、128 型待補。C-5A／B／C 沿用 tools/build_c5m_blender.py，以 -- c5a、c5b 或 c5c 指定，驗收後再用 tools/add_ground_access.py 加機組入口。原 C-5M 預設流程不變。TF39 的前級轉子與環形固定導流葉須分開。
- tools/build_business_jets.py 支援 g500、g600、g700、global5500、global6500、global7500、cl650，搭配 tools/check_e195e2_blender.py 與 tools/export_blender_glb.py。公務機左右主輪各為單軸雙輪。先從正、側面排除遠側主輪在照片中造成的重疊，再判定是否需要多軸俯仰。反推須區分雙瓣與平移套筒，兩種都要驗證轉速連鎖。來源和限制見 models/blender/README.md。


### 同家族機型建模與共用檢查（2026-12-22）

- 逐型比對原廠尺寸、可取得的多視圖及同型號實機照片。區分原廠工程圖、原廠示意、第三方線圖與照片推估。記下機號、客窗、艙門、風擋、翼根、翼尖、尾翼、引擎站位與軸距。翼展相同不能當作其餘部件相同的證據。相同實機構造也不必刻意改形。
- 執行 `python tools/audit_model_reuse.py` 與 `--by-axis` 版本比對站內網格，再對照 [共用檢查](docs/model-reuse-audit.md)。檢視器會把機長正規化，跨型號比較要以公尺統一比例看側、頂、正三向。六款公務機的依據、推估和重建流程見 [模型說明](models/blender/README.md)。

### 公務機補建與引擎吊架檢查（2026-12-23，v298）

- 圖鑑共 210 型，86 型有 3D、124 型待補。用 `tools/build_business_jets.py` 重建 g400、g800、cl3500 或 global8000。G400 是 2024 年首飛的新世代機種。Global 7500 和 8000 尺寸相同，按實拍機號記錄窗列，勿用窗數單獨判定型別。
- 每次修改後機身、發動機站位或整流罩，核對兩側吊架內端與機身、外端與固定短艙的接合。以對應 .blend 執行 `tools/check_e195e2_blender.py`，另查活動風扇罩、反推門全行程。吊架不能只接在活動罩上。來源、示意值與步驟見 [模型說明](models/blender/README.md)。

### 2026-12-23｜v299 固定起落架單發機

- 210 型中 96 型有 3D，114 型待補。以 Blender 背景執行 `tools/build_ga_blender.py -- <id>` 重建 c172、c182、c182t、c206、c208、c208b、archerlx、archerdx、da20、da40。以對應的 .blend 執行 `tools/check_ga_blender.py` 後再執行 `tools/export_blender_glb.py`。詳見 models/blender/README.md。
- `fixedGear` 保留三輪接地與旋轉，不建輪艙或輪架俯仰。`takeoffFlaps: 0` 略過放襟翼階段。定距槳只有轉速，可變距槳將葉片掛在轉軸下。Caravan 以 `betaProp` 連鎖正槳距、低轉速與反推，滾轉擾流板共用副翼通道，左右分別檢查。T206H 以 `flapDoorLock` 互鎖襟翼與貨門。再次修改時測試來回操作及切換途中的指令。
- 這批每架配十個三語部位及十張有來源的局部實拍。DA20、DA40 的模型和規格分別採 C1 與 NG，系列索引仍保留。

### v300｜第二批固定腳單發機（2026-12-23）

- 圖鑑 210 型，106 型有模型，104 型待補。GA 管線再加入 kodiak900、sr20、sr22、sr22t、p2010、pmentor、velise、slingtsi、rv10、rv14。每型要同步生成 Blender、v2、動畫 GLB、縮圖與剪影，並檢查十個部位的三語說明與實拍授權。重建與選型依據見 models/blender/README.md。
- P-Mentor 艙罩和 Kodiak 900 襟翼用 surfaces[].travel，分別測旋轉與平移，注意 Blender 到網站的軸序及縮放。Velis 左右襟副翼用父子樞紐疊加下偏和滾轉。betaProp 表示正反槳距連鎖，不代表有滾轉擾流板。機腹艙蓋、門框、支柱、主輪和襟翼要做中途淨空檢查。
- 以 tools/check_ga_blender.py 檢查各 .blend，另以 tools/check_takeoff.cjs 驗證檢視器，試匯入動畫 GLB 並檢查 v2 解碼後的退化三角形。舊型號可能缺新旗標，保留既有行為。

### v301｜GA 曲面與分扇艙門（2026-12-23）

- 這批十型連同 c208、c208b 共十二型。重建與檢查見 models/blender/README.md。辨型先比對原廠三視圖與實拍的駕駛窗外形、窗數、輪軸、翼根與尾段。沿機身長度取足截面，保留尾錐、垂尾根、輪罩與翼尖的曲率，避免把連續彎曲的翼尖做成獨立直板。
- 兩款 Caravan 的左貨門下扇繞垂直軸向前開 180°，和右側登機梯、Kodiak 900 左側踏階不同。改動時以 check_ga_blender.py 檢查門片、窗數、輪架根部、機腹蓋和襟翼軌罩。這十二型用 make_thumb.py 的 --solid 選項重建卡片。

### 3D 盤點與回報（2026-12-23）

- 每輪完成時執行 `python tools/check_model_inventory.py`，回報「待建模數／全圖鑑數」及已有 3D 數。核對 `data/model_inventory.json` 的 staticModels（無可動節點）與 legacyMotionModels（有節點但未配獨立控制或轉子）。早期純外觀模型只列入待辦，缺模補完後才回頭處理。不可將只有展開動畫的機型算作全靜態。

### v302｜Citation、PA-46、Pilot 100i 與 Bonanza

- 圖鑑 210 型，已有 116 型，待建 94 型。新十型的尺寸和放樣參數在 `tools/light_specs.py`。原廠資料版次、實機照片來源及建模限制見 `models/blender/README.md`。逐架重建後執行 `tools/check_light_aircraft.py` 檢查艙門和翼面，再用 `tools/check_light_glb.py` 回匯驗證。
- PA-46 的上門與下門分設鉸鏈，留意踏階和襟翼的距離。M500 行李區從客艙進入。M2、CJ3、CJ4 和 XLS 有下翼面減速板。不可把所有 Citation 都設成有反推或雙輪。

### 行李門與引擎淨空（v303）

- 每次變更貨艙門、行李門、尾置引擎、吊架或反推後，執行 Blender 背景檢查 `tools/check_cargo_engines.py`，以實際站內網格抽樣門與引擎附件各自的完整行程。另按機型測試門框、翼根、機腹、踏階、把手及內襯。Longitude 先內移再上收，Latitude 向下翻開。詳見 `models/blender/README.md`。

### 引擎檢查蓋與內部（v304）

- 新增或修改引擎檢查蓋時，外皮必須按艙口分割，合上時由活動蓋補回。按動力類型補機匣、汽缸或馬達、管路等可見設備，檢查左右兩側、蓋板厚度、內框、前輪收放與相鄰行李門。風扇罩下方保留獨立機匣。
- Blender 背景執行 `tools/check_engine_access.py`，用 `-- --detail` 查看每扇開口的設備取樣數。近距離遮擋警示須核對實際網格，另在原本機分頁確認合蓋、半開與全開。改動後同步重建 JSON、Blender 與 GLB，ATR 72 兩型及協和號的後處理見 `models/blender/README.md`。

### 可動門窗（v305）
- 駕駛側窗、客窗、膠條與內側窗面依實際位置歸到門扇鉸鏈，切勿固定在機身。上下分扇須判定高度。檢查開門正反面與中間姿態。Blender 背景執行 tools/check_door_windows.py 篩查門上方的固定深色網格，另按機型驗證鉸鏈及 GLB。貼圖式玻璃仍須目視。

### 旋翼機、滑翔機與公務機批次（2026-12-24，v306–307）

- 本機 166／210 型有 3D，44 型待補。50 型清單及逐型對照來源見 tools/airframe_references.json，重建、抽測與構型差異見 models/blender/README.md。tools/airframe_photo_crops.json 記錄實拍範圍及授權。保留參考機型標記與既有手動資料。
- Blender 背景執行 tools/build_airframe_batch.py -- --export 加機型 ID。直升機及滑翔機用 tools/check_airframe_batch.py -- --glb 加 ID。固定翼按類型載入 .blend 執行 check_light_aircraft.py 或 check_ga_blender.py。全批用 check_light_glb.py 回匯檢查。
- 主旋翼直徑與旋轉包絡全長分開。主尾槳變距須繞槳葉長軸，測整圈與不同槳距對機身、尾翼和涵道間隙。座艙、滑門與玻璃同動。滑翔機測主輪收妥前最後 1%、減速板槽和翼面，收納式動力先停槳對正再折支架。檢查展示頁、站內幾何及 GLB 對應，不能只看閉合端點。

### 2026-12-24｜v308 模型複查

- 同系列先比對比例、照片及輪廓，不為了區別型號硬改共用的實機外殼。另查風擋、動力、窗列、尾樑、尾翼、輪數與收妥時外露狀態。用 `python tools/check_airframe_profiles.py` 掃描本批 50 型整機網格、壓縮後退化面與近似機身；可加 `--before <舊模型資料夾>`。幾何指紋只用來篩選，仍需側視、斜視及機腹對照。
- 固定翼用 `tools/light_wells.py` 在翼盒和腹部切出輪艙。雙主輪不代表雙前輪或完整輪蓋。收放須同時檢查輪胎、輪叉、支柱、內外門板對翼面、艙壁的掃掠，並沿用襟翼滑軌檢查。除了 Blender 驗證，17 型可收輪輕機及噴射機也須執行 `check_airframe_batch.py -- --glb` 加型號，重驗壓縮後的輪胎。模型來源、例外與驗收範圍見 models/blender/README.md。

### 2026-12-24｜v311 旋翼與起飛示範

- 有幾何的機型都要提供「起飛示範」。檢視器讀取 `meta.rotorcraft` 啟用垂直離地、懸停、過渡與爬升。主、尾軸從各槳距樞紐取得槳數，WebGL 殘影跟著軸向及轉速變化。模型檔的低速展示值和檢視器的視覺轉速分開，勿當作實機操作限制。
- 滑翔機用 `meta.sailplane` 記錄正規化翼展。無動力構型顯示拖纜、拖曳與脫鉤，有可收動力支架及馬達的構型先展槳再加速，停槳對正後才收回。舊 ASK 21 以機型代碼回退。轉換舊版 `heli` 後另執行 `python tools/rig_legacy_heli.py` 分離原網格的兩個轉軸。
- 新增機型後執行 `node tools/check_takeoff.cjs <Three.js r128 模組絕對路徑>`，驗證起飛按鈕、動畫階段、接地、旋翼殘影與還原。另在原本機分頁檢查起飛時的鏡頭、機翼與進度面板。

### 2026-12-24｜圖鑑最後 44 型的建模與檢查

- 本機版 210／210 項有可載入的模型，含 42 型新實機外觀研究與 C929、C939 兩個例外。C929 取早期 CR929 比例，C939 為假想示意。兩者都保留概念標記，C939 的縮放參數不得匯入規格或同比例疊圖。18 型早期靜態模型與 25 型只有舊式聯動的機型仍待精修，清單見 `data/model_inventory.json`。
- `tools/fleet44.py` 記錄各機型放樣站位，`tools/fleet44_references.json` 記錄參考範圍。用 Blender 背景執行 `tools/build_airframe_batch.py -- --export <機型 ID ...>` 產生 Blender、GLB 與站內模型，然後執行 `python tools/integrate_fleet44.py`、`python tools/check_model_inventory.py`。詳見 `models/blender/README.md`。
- 往後新建機型同時檢查風擋、客艙玻璃與機身，尺寸座標只轉換一次。用 `tools/check_fleet44.py` 對封裝後的網格抽樣，比對左右襟翼與前後罩、引擎短艙、縫翼、輪胎與艙門等。每次變更同步驗證 GLB 的可動節點與時間取樣、檢視器的收輪及起飛。版本 v314 的檢視器讀取 `meta.viewExtent` 及 `meta.tailwheel`。

### 2026-12-24｜44 型第二輪驗收

- 對同系列先分開比對主機身、風擋、翼面、尾翼、短艙與輪組的實際網格。名稱、材質和分件數不能當作外形不同的依據。共用實機結構保留共用，差異要能指向特定部件。King Air 360／360ER 共用基本機身與翼面，ER 有獨立短艙油箱及輪組尺寸。Tecnam P2006T NG、P2012 Traveller、P2012 STOL 的翼尖各自設定。
- Blender 背景執行 `tools/check_fleet44_motion.py`。要驗證固定件接合與活動件淨空，兩項缺一不可。尤其檢查 V 尾腹鰭、背負引擎支座與雙垂尾的尾樑，不能只看左右尾翼彼此相接。收輪後由輪組多方向投射射線檢查外露，另跑原本的門與輪組、滑軌罩與襟翼抽樣。修改後再匯出三種模型檔、重做縮圖和剪影。

### 兩批 94 型逐架複核（2026-12-24）

- L 410 NG 使用 `tools/build_l410ng.py`、`tools/transport_parts.py` 與 `tools/check_l410ng_motion.py`。主輪收進機身下側整流罩，兩側輪距 3.65 m、前後相距 3.67 m，五葉槳的兩條軸線間距 4.82 m。NG 取消舊型大型翼尖油箱。逐型換用專屬腳本時，`build_airframe_batch.py`、`check_fleet44.py` 與 `check_fleet44_motion.py` 一起更新，重跑批次前確認不會被共用外形覆蓋。
- 以 `python tools/audit_fleet94.py models_src/qa317/current.json` 核對各輪組到根節點的父鉸鏈，與同一目錄中保留的 baseline.json 比較。初篩不能取代輪艙包覆、支柱位移、機構干涉或實機資料核對。收放式機型必須查明每根輪架的收放方向、輪艙開口和艙門時序，不可用隱藏或整組平移代替。
- BelugaXL 獨立使用 `tools/paint_belugaxl.py`、`tools/build_belugaxl.py`。經 `tools/build_airframe_batch.py -- --export belugaxl` 重建，檢查 `tools/check_belugaxl_motion.py`。機頭以 A330-743L 為準，駕駛艙在主貨門下方。白鯨眼睛是塗裝，風擋另建。兩批逐型精修仍進行中，未經逐型驗證不得用總量代表完成數。
- Vision Jet G3 使用 `tools/build_visionjet.py` 和 `tools/check_visionjet_motion.py`。前輪向前收入雙門內，兩側主輪向內旋入開放式輪窩。檢查前輪的十向遮蔽、主輪上方翼板以及下方開口。不可照搬有全罩門機型的遮蔽判定。V 尾的兩片舵面需同時驗俯仰、偏航與配平，襟翼的 50% 與 100% 對應 15° 與 39°。
- ACJ TwoTwenty 為 BD-500-1A10（BCS1）。專用 `tools/build_acj220.py`、`tools/check_acj220_motion.py`。以 `tools/check_transport_motion.py` 同時套用母鉸鏈、分段旋轉、整組平移及各網格的滑移。獨立掃描各通道後還要在不同開度組合測試縫翼對反推套筒與維修罩、襟翼對相鄰控制面及輪架、方向舵對升降舵。貨艙門在剛離開門框的前 4% 行程另行加密取樣。ACJ 的前輪艙四扇門關閉時須完整遮蔽輪胎，主輪則保留下方開口。

### Baron G58 · 逐型複核

- `tools/build_airframe_batch.py -- --export baron` 會執行專屬 `tools/build_baron.py`。用 Blender 背景執行 `tools/check_baron_motion.py -- 230` 驗證尺寸、三輪鉸鏈、艙門、全收遮蔽及螺旋槳各槳距掃掠。原廠圖 1 的 2.92 m 為橫向主輪距，前後軸距以側視圖比例估計。依 G58 飛行員訓練手冊，起飛示範襟翼維持收起。
- 有些輪艙門在滑桿為零時已打開。`tools/make_thumb.py` 的 `parked_groups` 按鉸鏈階層和 motion 零點繪製停機姿態。新的分件同時檢查右側窗戶、門框、雙側內門在輪架伸出及收妥時的閉合，禁用輪胎瞬間消失的作法。

### King Air 260、360、360ER · 逐型複核

- Blender 背景執行 `tools/build_airframe_batch.py -- --export kingair260 kingair360 kingair360er` 轉交 `tools/build_kingair.py`，然後執行 `tools/check_kingair_motion.py -- 190 kingair260 kingair360 kingair360er` 和 `tools/check_light_glb.py -- kingair260 kingair360 kingair360er`。前輪後收，雙輪主架前收入短艙。檢查輪門與支柱、檢修蓋與排氣管、槳盤、襟翼、行李艙與鉸鏈內襯。
- 260、360 採選配翼上行李艙，360ER 後短艙為加油口與油箱隆起。ER 大貨門含下放式梯門。站內互鎖與外匯動畫須先歸零內門才可開外門，反向亦然。不可把兩扇獨立打開。三視圖適用範圍與近似值見 `models/blender/README.md`。

### Piper PA-44-180 Seminole 與起飛時序（v335）

- Blender 背景執行 `tools/build_airframe_batch.py -- --export seminole`，由 `tools/build_seminole.py` 建立雙發對轉、全動平尾及獨立冷卻襟翼。再執行 `tools/check_seminole_motion.py -- 241` 與 `tools/check_light_glb.py -- seminole`。前輪向後收進雙門，主架向內折，從機腹可見收妥主輪胎側，須按機型選用遮蔽檢驗。
- 網頁收輪前等待轉向回中，收輪過程限制轉向，GLB 在放輪完成後才展示偏轉。起飛示範的輪架已由飛行時間曲線控制，不重疊使用手動滑桿緩動。修改後執行 `tools/check_takeoff.cjs` 複查，並比較起飛爬升與手動收放。

### Diamond DA42-VI 與 DA62（v337）

- 以 Blender 背景執行 `tools/build_airframe_batch.py -- --export da42 da62`，來源為 `tools/build_diamond.py`。前者為一體式前掀座艙罩與四座，後者為固定風擋、左右鷗翼門與七座，兩者都有左後門。主輪內折，前輪向前收進雙門。保留前行李艙與輪艙分界、主支柱護板對轉軸的空間。
- `tools/check_diamond_motion.py -- 241 da42 da62` 驗收輪架弧線、門框、螺旋槳掃掠、襟翼和配平。`tools/check_light_glb.py -- da42 da62` 的角度基準取匯入後第 0 格。差動舵面按負極限、中立、正極限三點建模，同時檢查 JSON、GLB 與 `tools/check_takeoff.cjs`，不可將上下行程視作相同。實際尺寸來源與近似事項見 `models/blender/README.md`。

### Tecnam P2006T NG 及跨格式收輪驗證（v341）

- `tools/build_p2006t.py` 以 EASA.A.185 第 19 版 B 節與 Tecnam I-EASC 實照為準。三扇機門與一扇行李艙門分開，前門跟槳盤在檢視器中互鎖。主輪內折、下方可見，鼻輪前收、短門先閉、兩側後閉。重建與檢查見 `models/blender/README.md` 及 `tools/check_p2006t_motion.py`。在控制器和 GLB 中核對停槳相位、變距、轉向歸中、活塞與中空缸筒的對心。
- 連動收輪需顯式將 Blender 已插入的關鍵格設為 LINEAR，沿用 `tools/transport_parts.py` 的 `linear_gear_motion()`。匯出後以 `python tools/check_gear_timing.py` 逐格比對 GLB 和模型的局部鉸鏈角度。新機型應按其展示時間增列時鐘和採樣範圍。檢驗收放端點時注意 GLB 第一格的 1/60 秒偏移與匯入幀率，不能只比較最接近的整數格。

### ICON A5 三葉槳版（v344）

- 以 Blender 背景執行 `tools/build_airframe_batch.py -- --export icona5`，接著執行 `tools/check_icona5_motion.py -- 241`、`tools/check_light_glb.py -- icona5` 及一般 Python 的 `tools/check_gear_timing.py icona5`。以 1,510 lb 版本為準，參考與限制見 models/blender/README.md。主輪收進 Seawings 後從下方仍可見，鼻輪要完全遮蔽。不可套用全封閉測試到三輪。
- 折翼按拉出、前緣朝上、後轉、前推及翼尖就位分段。檢視器應先讓螺旋槳停轉、起落架放妥、襟副翼回中，回復動力前先展翼。翼尖跟隨原有機翼鉸鏈，網格用 detailPart 分辨可點部位，標記與燈光用 movingAnchors、movingLights 跟隨。修改後以 tools/check_takeoff.cjs 及預覽驗證。

### Antonov An-8 量產型（v347）

- An-8 由 `tools/build_an8.py` 獨立生成，以 CCCP-13361 為外觀參考。量產型後貨門分左右外翻及中央上收，另架卸貨軌道。十輪向後旋入三座輪艙，雙軸主輪台車反轉保持水平是展示近似。操作及來源見 models/blender/README.md。
- 以 `python tools/check_antonov_geometry.py` 初篩 22 型的部件站位。型錄標示的尺寸和從線圖估量的站位分開處理，凡有缺角、不同次型等情形，需另找對應參考。不能用外接框或單一線圖通過取代實機核對。
- 除逐段掃掠及收輪遮蔽檢驗，另查固定輪艙頂、拱架、軸承座、貨艙地板和地軌是否穿出機體。以側面、腹側、飛行中俯視確認模型沒有外露內構。測試見 `tools/check_an8_motion.py`，GLB 的前輪和兩側雙軸輪組須回讀世界座標。

### Antonov An-10／An-12（v349）

- 四發共用機鼻與前段站位，後機身、尾翼與艙門按外形分型。An-10 採早期端板、可收尾撐、兩道左客門與右側雙滑門。An-12 使用貨艙地板、三片尾門及較高的垂直尾翼。四葉槳盤直徑 4.50 m，內、外槳盤前後錯開。兩者主輪向機腹內轉、前輪向後，勿套用 An-8 全後收的機構。尺寸、角度來源和近似項目見 models/blender/README.md。
- 由 `tools/build_airframe_batch.py -- --export an10 an12` 呼叫 `tools/build_an10_an12.py`。以 `tools/check_an10_an12_motion.py -- 241 an10 an12`、`tools/check_light_glb.py -- an10 an12`、`tools/check_gear_timing.py`、`tools/check_takeoff.cjs` 檢核。後續封閉式輪艙除掃掠外，從每組輪軸各頂點檢查正交、面對角及空間對角共 26 向射線，並檢查窄護板放下時有沒有擋住輪胎。圓弧護板避免以單一大凹面封邊。副翼與同側片狀擾流板的正、反向行程要在網頁與 GLB 兩種輸出核對。

### Antonov An-24／An-26（v354）

- 兩架共用前機身站位，分開建造翼根位置、平尾、垂尾、後機身、起落架門、機輪及艙內配置。An-24 採 46815，An-26 參照 CCCP-27205，詳見 models/blender/README.md。不要把兩架改成同一機體只換塗裝，也不要直接複製到 An-30、An-32 和 An-132。
- 在 Blender 背景執行 `tools/build_airframe_batch.py -- --export an24 an26` 會呼叫 `tools/build_an24_an26.py`。用 `tools/check_an24_an26_motion.py -- 241 an24 an26` 檢查三組前收雙輪、各 26 向遮蔽、輪艙小門、連桿、飛控與艙門。再跑 `tools/check_light_glb.py -- an24 an26`、`tools/check_gear_timing.py`、`tools/check_antonov_geometry.py`、`tools/check_takeoff.cjs`。An-26 尾坡道須測兩個方向，正向連同導軌後段放至地面，負向放平、降低、向前收。網頁及 GLB 都要量連桿兩臂在關鍵格之間的接點，不能只驗關鍵格或目測。
- 所有機型的襟翼除了全行程穿模，也要從機翼正上方確認收妥後沒有長條透空。新機型量測中立姿態的實際輸出網格，按翼型另訂容許縫寬。塗裝跨過艙門時，固定蒙皮和門板的色帶須分段銜接。機艙打開後應檢查門檻、隔艙及機腹從兩側與機尾看是否有不該透視的縫。

### Antonov 航測機與高置雙發（2026-12-24 12:34 臺北，v358）

- An-30 使用抬高的駕駛艙、多層觀測機鼻、五扇攝影窗外蓋、右側輔助排氣和獨立的鏡頭座。An-32 與 An-132D 的機翼、尾翼、風擋、艙門、引擎站位和塗裝分開。兩型由 `tools/antonov_power.py` 分別產生 4.7 m 四葉槳及 4.115 m 六葉槳和短艙。An-132D 依出廠照，公開資料無法確認的內構與時間均作近似。三視圖若裁切機鼻或省略輪組，改從其他視圖共同可見的軸線量相對距離，不能採圖邊為起點。資料與重建步驟見 models/blender/README.md。
- Blender 背景跑 `tools/build_airframe_batch.py -- --export an30 an32 an132`、`tools/check_an24_an26_motion.py -- 241 an30 an32 an132`、`tools/check_light_glb.py -- an30 an32 an132`，再跑時間、站位與起飛檢查。網頁對有分葉變距的這批 Antonov 顯示轉速相關槳盤，停轉要恢復實體葉片。An-30 另測 photo_ports，An-132D 前輪門須驗固定軸與活動軸套的同軸度、軸向覆蓋及門板連接，兩端伸出量可不同。補遮縫內襯後重跑整個行程，特別看軸蓋通過輪艙口的瞬間。

- 2026-12-24 12:46（臺北）輪軸篩檢。Blender 背景執行 `-P tools/check_fleet94_wheels.py -- models_src/qa317/wheelsfinal359.json` 可重測兩批 94 型。加機型 ID 時只測該組，需另給輸出檔名。使用實際輪軸樞紐，抽查收輪行程與胎面接觸，收妥後逐胎面頂點向 26 個方向驗遮蔽。接觸可能是預定安裝位置，開放輪井也會有通視，均須依實機與各機專用檢查判讀。收妥後從斜角看封邊，改完重跑輪架、門、前後緣及軸蓋全行程。不得用隱藏輪胎或整組垂直平移替代機械收放。

- 2026-12-24 13:04（臺北）An-22A／An-70 的尾翼由 tools/antonov_tails.py 分型產生。重建後用 Blender 背景執行 `-P tools/check_antonov_tails.py -- 241`，檢查左右分段、雙鉸鏈的父子轉角、固定尾翼與機身接合、舵面極限與後艙坡道。另測 GLB、輪胎對機體與收妥遮蔽。尾翼或一般飛控通過均不能代替完整輪架試驗。前輪在兩型舊版機身內有干涉，未列整機通過。依據與推定見 models/blender/README.md。

- 2026-12-24 13:53（臺北）An-22A 改用 tools/build_an22.py，經 tools/build_airframe_batch.py -- --export an22 重建。保留側艙通道、折疊支柱及前後相反的收輪方向。tools/check_an22_motion.py -- 240 搭配尾翼、引擎、GLB 及起落架時序檢查。新增 tools/check_fleet94_wings.py，在中立位對左右翼實際三角面做 96 道剖面，標記待複查的透縫，須確認周圍結構後再調整。詳見 models/blender/README.md。

- 2026-12-24 14:16（臺北）BelugaXL 的 XLWing 由 tools/build_belugaxl.py 獨立重建。tools/check_belugaxl_motion.py -- 240 同時檢查襟翼、擾流板、副翼、起落架、縫翼與發動機鄰件的組合，以及每支伸縮滑軌的前後接合。其他有襟翼的機型也要檢查整流罩是否懸空，翼面中立時除了沿翼弦量透縫，斜縫另從垂直縫線的方向複量。

### An-70 逐機建模 · 2026-12-24 14:44（臺北）

- UR-NTK 由 `tools/build_an70.py` 專用圖版產生，透過 `tools/build_airframe_batch.py -- --export an70` 更新三種格式。與 An-22A 只共用必要的曲面、槳葉與尾翼工具，SV-27 的反推變距和雙列槳數必須獨立驗證。引用及限制見 models/blender/README.md。
- `tools/check_an70_motion.py -- 120` 檢查七軸 14 輪、前輪轉向、雙鉸鏈襟翼及整流罩、艙門與連桿。確認輪胎和輪轂端蓋在實際輪艙斷面內，分別檢驗位移、遮蔽及接觸。關門重疊邊另抽樣每個時序節點（含 59/60），同步回讀 GLB。不可以終點遮蔽取代中途碰撞檢查。

- 2026-12-24 14:58（臺北） An-70 的主襟翼、後段襟翼、前緣分別設 8、8、12 組支承。`tools/check_an70_motion.py` 逐組量 121 個位置，另查套筒咬合長度、接銷中心及軌道與翼盒蒙皮、擾流板槽的交錯。重建後同時回讀 GLB 及檢查收放時序。

### 2026-12-24 15:33（臺北）｜An-124-100 輪架試件

- `tools/ruslan_gear.py` 暫時只建本機試件，輸出 `models_src/qa317/ruslan/models/`。圖鑑整機尚未換版。合併時沿用前輪向前收、五排獨立內收主輪、上掀門帶動前艙井、放輪後閉合的前叉開口及主輪下門。參考及估測範圍見 models/blender/README.md。
- `tools/check_ruslan_gear.py -- --fixture 180` 在 Blender 背景執行，檢查所有左右輪胎、輪轂、支腳、斜撐及艙門。不能只抽左側，右前輪曾在斜視方向漏出。裝載需連動全機俯仰、五排主支柱伸縮、前架折收與支腳高度，並在整機時加入收輪和裝載互鎖。需分開驗證整機外殼、坡道及 GLB。

### 2026-12-24 17:03（臺北）｜An-124-100 圖鑑整機

- 以 Blender 背景執行 `-P tools/build_airframe_batch.py -- --export an124`，由 `tools/build_an124.py`、`ruslan_gear.py`、`ruslan_wing.py`、`ruslan_d18.py` 重建 UR-82029 全機。獨立試裝可用 `-P tools/build_an124.py -- --stage`。依據、試件和估測限制見 models/blender/README.md。
- `tools/check_an124_motion.py -- 144` 及 `-- --wing 145` 檢查整機、前後橋、四段油缸、12 組輪架遮蔽、主支柱與支腳貼地、兩舵極限與兩翼滑軌。GLB 用 `tools/check_light_glb.py -- an124` 及 `python tools/check_gear_timing.py an124` 核對。主輪第三排是支點，兩支 oleo_?2 自身在前傾時的設計伸縮量為零。
- 站內 `kneelPivot` 以機身座標共用旋轉中心，和起飛、視角旋轉分層。切換前艙裝載與後橋、登機梯、轉向、反推或收輪，須等現有動件確實歸位。模型繪製只合併同一剛體內的不透明無貼圖網格，保留三角面、顏色、分件與拾取。重跑 `tools/check_takeoff.cjs` 及本機檢查前傾姿態下啟動及停止示範。

### An-72 起落架獨立驗證（2026-12-24 17:40）

- 先執行 Blender 背景模式 -P tools/coaler_gear.py -- --fixture，再以 -P tools/check_coaler_gear.py -- --fixture 180 驗證。models_src/qa317/coaler/models 只存輪架試件，不得當成全機。機身整合後重驗輪胎入艙、雙向裝載支腳、四個拖臂轉平與前輪左右極限回正的短門淨空。雙向的 Blender 時間軸要保留小數格，否則滑動與旋轉的連桿可能失配。

### An-72 量產機身合裝（2026-12-24 18:11）

- Blender 背景跑 tools/build_an72.py 及 tools/check_an72.py -- 180 --blend。暫存在 models_src/qa317/coaler/body/，完整合裝且檢查後才更換圖鑑整機。cargo_aft 正值下放，負值使坡道前滑，收輪需等裝卸及前門回零。核對 Blender 動畫時要包含輪胎自轉，除樞軸外也比對偏心點才能看出旋轉誤差。

### An-72 T 形尾翼與主翼依據（2026-12-24 18:23）

- tools/coaler_tail.py 隨 tools/build_an72.py 建立機身與尾翼，機長量到平尾中央整流罩尾端，尾錐較短。以 Blender 背景執行 tools/check_coaler_tail.py -- 130，檢查兩段方向舵、後段上下舵片、雙向配平、兩側升降舵與反向補償片、倒置前緣縫翼收放與導槽。示範的配平需包含兩端。更新主翼時保持尾翼縫翼與襟翼聯動，驗收滑軌與槽壁。
- tools/coaler_planform.py 是主翼幾何與角度參數，尚未合裝。內段及外段襟翼參考 An-74 的不同連桿角度，須區分局部鉸鏈角度與相對機翼的絕對角度。次型號差異及來源衝突記在 models/blender/README.md。

### An-72 長翼量產型 v370（2026-12-24 19:04）

- 以 Blender 背景執行 `tools/build_airframe_batch.py -- --export an72`。主程式 `tools/build_an72.py` 整合 `coaler_gear`、`coaler_tail`、`coaler_planform`、`coaler_wing` 和 `coaler_d36`。主翼採長翼型，D-36 的 32 片前排風扇為估測，勿與 49 片導流葉混淆。前排葉片、反推斗、側罩各自有軸。站內 `rigidBatches` 僅合併同部位、同軸的不透明兄弟網格，獨立玻璃另繪。`slidingRamp` 把兩個方向的坡道、前門、維修罩與輪架互鎖。
- 驗證用 Blender 背景執行 `tools/check_an72.py -- 192 --blend --site`、`tools/check_coaler_wing.py -- 100 --blend --site` 和 `tools/check_light_glb.py -- an72`，另跑 `python tools/check_gear_timing.py an72`、`node tools/check_takeoff.cjs <Three.js r128 路徑>`。曾在約 88% 行程發現弧蓋擦過固定折邊，後續保留每片 1,201 角度掃描與全機混合檢查。平移軸起點應減去父軸座標，無父軸時保留絕對起點。量產型和原型機照片、實測模型與參考估值的區別見 models/blender/README.md。

### An-74 翼上極地型（2026-12-24 19:31）

- 早期 An-74 的型錄頁混有翼下 TK-300 圖，須以同期三視圖與 CCCP-58642 的兩側實拍分辨。tools/build_an74.py 在 An-72 共用機構上另建機鼻截面、兩處左側通透觀察窗、工作台、分件紅帶與機號。規格差異及重建指令見 models/blender/README.md。
- 輪艙整流罩還要從機內檢查。可動件之外，對照側艙內襯、甲板、貨艙折椅與支架，避免固定輪艙罩伸進客貨艙。改共用件後以 Blender 背景執行 tools/check_an72.py -- 192 an72 --site --blend 及同命令 an74，並驗證 GLB。極地凸窗須驗證兩側玻璃與通孔視線，活動塗裝和鉸鏈要一同移動。

### An-71 第 03 號機（2026-12-24 19:58）

- 以 tools/build_an71.py 重建 CCCP-780361。站位按短機身自機鼻量，參考低解析度線圖時分開翼根與進氣口。前掠垂尾、低置平尾、右側進氣道、機腹噴口及操作席獨立建模，沒有貨運型的尾門與裝載支腳。雷達盤罩的角度與主發轉速分離。兩台主發加尾部一具助推引擎，轉子通道只有兩具。
- 共用輪架與高翼時，確認輪艙上側回折面與外殼相接，從機內外兩側檢視。額外抽查固定開口的射線視野，避免無動畫的外殼遮住噴口。組裝及驗證指令、原廠圖和估測限制見 models/blender/README.md。保留本機預覽，不操作使用者桌面。

### Antonov An-140-100（2026-12-24 20:46 臺北）

- `tools/build_an140.py` 使用專用的 `regional_gear.py`、`regional_wing.py`、`regional_power.py`。既有索引 ID `an140` 對應長翼型，參考 НАУ 圖 1.1 及表 1.1、Aviacor 和實機近照。原始型與長翼型翼展不同。前輪向前收，兩組主輪側向內折，收妥後外輪蓋仍可見。前輪轉正、五組地面設備及輪架要等實際動作完成才能互相切換。左右攔截板分別示範，左右翼襟翼各有兩段及附屬導流片。
- 以 Blender 背景 `-P tools/build_airframe_batch.py -- --export an140` 重建。用 `-P tools/check_an140.py -- 100 --site --source`、`-P tools/check_engine_access.py -- --detail an140`、`-P tools/check_light_glb.py -- an140`、`python tools/check_gear_timing.py an140` 驗證。後續也檢查艙內地板對下機身曲面、進排氣口和減速箱、登機梯腳輪、支架前後罩及高轉速殘影。展示用轉速、角度及近似項目見 models/blender/README.md。

### An-148-100｜2026-12-25 02:58（臺北）

- `tools/build_an148.py` 組合 `an148_gear.py`、`an148_wing.py` 和 `an148_power.py`。以 Blender 背景執行 `tools/build_airframe_batch.py -- --export an148` 同步網站、Blender 與動畫 GLB，然後跑 `tools/check_an148.py -- 100 --site --source`、`tools/check_light_glb.py -- an148`、`tools/check_gear_timing.py an148` 和起飛回歸。限制與來源見 models/blender/README.md。
- T 尾除了逐一測舵，必須交叉測左右升降舵和方向舵全行程。留意斜切上端的非平面封面，必要時依弦向分格，避免自動三角化跨過凹口。登機梯除踏板也測伸縮撐桿、扶手和銷軸擦框，主輪收回要依實機檢查可見護板與周圍開口。An-158、An-178 須另核對段長、舷窗、出口、翼端與起落架站位。

### Antonov An-158 · UR-NTN

- 由 Blender 背景執行 `tools/build_airframe_batch.py -- --export an158`。沿用 An-148 的機構，`tools/build_an158.py` 另定前後機身站位、99 席客艙、前後服務門、上下翼端板及隨方向舵偏轉的塗裝。機身按 29.13 + 1.15 + 0.55 = 30.83 m，與原廠歷史頁 31.63 m 並列，勿把整機等比縮放。更動 An-148 系列模組後兩型都須複驗。
- 以 Blender 執行 `tools/check_an148.py -- 100 --an158 --site --source` 及 `tools/check_light_glb.py -- an158`。尾部塗裝必須裁到各自的三角面與樞軸，檢查正負極限時是否碰觸凹槽。收輪前關閉六個機身開口及引擎維修罩，保留原型機的雙片翼端外形。

### Antonov An-178 UR-EXP（2026-12-25 03:48 臺北，本機 v377）
- `tools/build_an178.py` 搭配 `an178_gear.py`、`an178_load.py`。重建使用 Blender 背景執行 `tools/build_airframe_batch.py -- --export an178`，完成量化清理後再跑 `tools/check_an178.py -- 100 --site --source`，另驗 GLB、起飛與反推。匯出尚未完成時不要同時測試寫入中的 JSON。
- 四支獨立輪架向內折收。裝卸用 `loading` 讓機身繞前輪軸俯仰，兩排拖臂各自補償。上門、下坡道、延伸板同一行程。機翼加寬段須移動擾流板鉸鏈與縫翼根部，複查吊架位置。機組門白邊要留出下鉸鏈缺口，複查開門 99–100%。與 An-148／158 共用的參數需還原。

### Antonov An-2 客貨運型（2026-12-25 04:13 臺北，本機 v379）
- 由 Blender 背景執行 `tools/build_airframe_batch.py -- --export an2`。專用建模檔為 `tools/build_an2.py`、`an2_frame.py`、`an2_radial.py`、`an2_surfaces.py`。以 `tools/check_an2.py -- 100 --site --source` 驗證機身、艙門、引擎、飛控和匯出，再檢查 GLB、引擎維修及起飛。前後端同時使用 `tailRise` 和 `tailRotation`，量測三視圖站位及生成剪影前需還原飛行基準線。不要拿停機長度和含槳尖的完整投影混比。
- `cargo_aft` 負值為內開客門，正值先上掀貨門再折下小門作撐板。自動縫翼不直接綁定襟翼。全襟翼時副翼下垂 16°，最大上偏 12°、下偏 30°。檢查母子轉軸時只插入對應通道的時序節點。拆卸式引擎罩檢查要同時套用 travel 和轉角。

### Antonov An-14A（2026-12-25 04:42 臺北，本機 v380）
- 原廠 An-14 型錄列 22.06 m，Aviaexport 量產圖另列 21.99 m。機體按後者和 81550 實照，新腳本 `tools/build_an14.py`、`an14_frame.py`、`an14_power.py`、`an14_surfaces.py`，用 Blender 背景執行 `tools/build_airframe_batch.py -- --export an14`。
- 執行 `tools/check_an14.py -- 100 --site --source --engine --detail` 和 `tools/check_light_glb.py -- an14`。檢查斜軸雙門淨空、螺槳變距、側罩與短艙、獨立滑座、襟翼帶動副翼下垂與斜軸尾翼。展向位置不可由迴圈裡的橫向偏移量覆寫。尾翼端蓋分開邊緣，避免大平面封蓋的三角面干擾曲面法線。地板和客艙家具另查對外殼的穿模。

### An-28（2026-12-25 05:06 臺北，本機 v382）
- 以 `tools/build_an28.py`、`an28_frame.py`、`an28_surfaces.py`、`an28_power.py` 建置。執行 `tools/check_an28.py -- 100 --site --source --engine --detail` 及 `tools/check_light_glb.py -- an28`。尺寸差異見 models/blender/README.md。
- 後艙門為雙向行程，正值為登機、負值為裝貨。反槳軸在每片槳距軸的上層，須啟用 betaProp。副翼的母軸依襟翼角度下垂，meta.rollTravel 分別限制兩個方向的相對偏轉。站內、GLB、Blender 和碰撞檢查的插值要同步。逐型精修後比對全庫反推型數，避免換模型時無意丟掉反槳。

### An-38-100（2026-12-25 05:25 臺北，本機 v384）
- 重建用 `tools/build_airframe_batch.py -- --export an38`，子模組為 `tools/build_an38.py`、`an38_frame.py`、`an38_power.py`、`an38_surfaces.py` 及共用的 `an28_surfaces.py`。Blender 執行 `tools/check_an38.py -- 100 --site --source --engine --detail` 及 `tools/check_light_glb.py -- an38`。兩側門反向開啟，尾貨門滑至機腹下，檢查下沉、放平、前移和三軌淨空。襟翼 25° 起副翼向上行程降至 19°40′。原廠型錄和 006 章尺寸差異見 models/blender/README.md。

### DHC-6 Twin Otter Series 400（v385）

- tools/build_otter.py、otter_frame.py、otter_power.py、otter_surfaces.py 按 Viking 原廠三視圖重建 C-GVKI 輪式長鼻型。可用 Blender 背景執行 tools/build_airframe_batch.py -- --export dhc6-400。驗收工具及來源見 models/blender/README.md。
- 保留襟翼外段連動副翼、右升降舵配平片兩端 ±12°、左右客窗 7／8、左後登機梯與後折貨門共用開口。meta.aftDoorOverlap 只在後折貨門與後行李艙蓋共用開啟空間時使用，反向指令須等實際行程歸零，不能只改滑桿。同步驗證網頁、Blender 及 GLB 時序。

### Cessna 408 貨機與裝載通道（2026-12-25 06:12，臺北）

- SkyCourier 採有翼撐的 N408FE 貨機。以 Blender 背景執行 tools/build_airframe_batch.py -- --export c408、tools/check_courier.py -- 100 --site --source --engine --detail、tools/check_light_glb.py -- c408。數據依據和示意項目見 models/blender/README.md。
- 貨機檢查須包含貨門開口、門框、艙內地板、機腹及主輪整流罩對裝載通道的淨空。C408 以 LD3 外包矩形查驗橫向進門、前推、三個停放站位。測試固定部件時也要檢查內部容積，外部看不出伸入艙內的干涉。

### Tecnam P2012 兩版（2026-12-25 06:39，臺北）
- Blender 背景執行 tools/build_airframe_batch.py -- --export p2012 p2012stol、tools/check_traveller.py -- 100 --site --source --engine --detail p2012 p2012stol、tools/check_light_glb.py -- p2012 p2012stol。重建保留不同翼型、螺旋槳、排氣、配平與 15°／30° 起飛襟翼，左後上下門須和相鄰行李門獨立及聯動驗證。來源與限制見 models/blender/README.md。

### CubCrafters 尾輪雙機（2026-12-25 07:00，臺北）
- Blender 背景執行 tools/build_airframe_batch.py -- --export xcub carboncub、tools/check_cubpair.py -- 100 --site --source --engine --detail xcub carboncub、tools/check_light_glb.py -- xcub carboncub。依水平基準驗證三向尺寸。維持鋁板／管架兩套主輪、恆速／定距槳區別，檢查窗扇與襟翼及尾舵交叉行程，從後方核對頂窗與背梁共邊。起飛先抬尾再抬頭。

### Extra NG 與螺旋槳盤（2026-12-25 07:18，臺北）
- D-EXNG 以原廠側視圖、AMM 06-10、EASA.A.620 為準。Blender 背景執行 tools/build_airframe_batch.py -- --export extrang、tools/check_extrang.py -- 100 --site --engine --source --detail extrang、tools/check_light_glb.py -- extrang。尾輪與方向舵連動、雙座右掀、右升降舵配平、無襟翼。特別檢查副翼下偏時助力片與翼盒。
- js/viewer.js 對已複核附 propellerBlades 的 revision ≥ 3 模型啟用槳盤。定距槳須把槳葉與槳轂分批繪製，反轉雙排槳依每排實際片數。tools/check_takeoff.cjs 驗證停轉、部分模糊、全速及可動件互鎖。

### COMAC 雙通道概念展示（2026-12-25 07:41）
- C929 依早期 CR929 方案尺寸和 2026 新加坡航展模型分開註明依據。C939 是假想比例，不得將網站繪圖單位、輪架數或機構寫成原廠資料。兩型必須保留 concept 標示。
- Blender 背景執行 tools/build_airframe_batch.py -- --export c929 c939、tools/check_comac_studies.py -- 100 --site --engine --source c929 c939 與 tools/check_light_glb.py -- c929 c939。注意主輪支座對側門、兩片門的接邊、不同軸距、兩側滑軌與後罩。滑動件只按相同滑動向量與起迄行程合批，勿將活塞與外筒、滑軌與固定翼盒焊死。

### Airbus H125（2026-12-25 07:56）
- 交付版用 tools/build_airframe_batch.py -- --export h125，獨立腳本 tools/build_h125.py、h125_frame.py、h125_drive.py，不用早期通用直升機外殼。背景驗收 tools/check_h125.py -- 100 --site --source、tools/check_light_glb.py -- h125、tools/check_airframe_batch.py -- --glb h125。H125 高滑橇版：左右前門寬度不同，左後滑門、右後延伸門與三個行李艙。baggageSliderLock 控制左滑門與行李艙互鎖，轉子須在行李艙與動力艙實際關妥後才能啟動。

### H130 EC130 T2（2026-12-25 08:07）
- 以 tools/build_airframe_batch.py -- --export h130 建立。tools/build_h125.py 依型號分派至 h130_frame.py 與 h130_drive.py，雙後滑門、左座配置、十葉涵道旋翼及固定導流葉。與 H125 共用主槳與引擎基礎組件。驗收 tools/check_h125.py -- 100 --site --source h130，再跑 check_airframe_batch.py -- --glb h125 h130、check_light_glb.py -- h125 h130 與 check_takeoff.cjs。切勿從艙門互鎖推定尾槳塗色。

### Airbus H135（2026-12-25 08:20）
- T3H 高滑橇救護版在 tools/h135_frame.py、h135_drive.py，與 H130 共用 fenestron.py 的一公尺涵道截面工具。tools/build_airframe_batch.py -- --export h135。以 check_h125.py -- 100 --site --source h135 驗關節與擔架通行，再以 check_light_glb.py -- h135、check_airframe_batch.py -- --glb h135 及 check_takeoff.cjs 驗收。早期 EC135 的 10.20 m 旋翼不可套到 T3H。

### Airbus H140、H145 D-3（2026-12-25 08:32）
- 用 tools/build_airframe_batch.py -- --export h140 h145。tools/light_twins.py 與 twin_drive.py 分開處理高尾門 T 尾救護艙及低滑橇八客座。檢查 tools/check_h125.py -- 100 --site --source h140（再執行 h145）、check_light_glb.py -- h140 h145、check_airframe_batch.py -- --glb h140 h145。重建涵道時保留各型直徑與底部外形，不得共用尾翼輪廓。

### Airbus H160（2026-12-25 08:45）
- tools/h160_frame.py、h160_drive.py。用 build_airframe_batch.py -- --export h160 重建，check_h125.py -- 100 --site --source h160 檢查機輪實際離地、槳軸傾角與收放軌跡。fenestron.py 的 cant 須同時旋轉導葉、軸線與整圈涵道。可收輪直升機高度用接地輪胎計算。

### Airbus H175（2026-12-25 08:57）
- tools/h175_frame.py、h175_drive.py。以 build_airframe_batch.py -- --export h175 重建，check_h125.py -- 100 --site --source h175 檢查。尾槳同時變距與旋轉時核對下方平尾，前輪全收要查甲板，動力艙開啟初段要查主軸座。

### Airbus H215、H225（2026-12-25 09:12）
- tools/puma_frame.py、puma_drive.py。AS332 L1 與 EC225 LP 的主槳和尾槳葉數恰好相反。前滑客艙門與右舷吊車分開，檢查罩向下展成平台，勿改回上掀。check_h125.py 量測尾槳掃掠範圍與側艙寬度，主輪全收仍允許部分胎面露出。

### Bell 505、407GXi（2026-12-25 09:25）
- tools/bell_singles.py 與 bell_drive.py 分開定義兩機站位與機構。check_h125.py 檢查三／五門、固定右窗、旋翼投影半徑、主軸傾角、滑橇外寬及前端到尾槳掃掠後緣。重建後複查門檻、槳距連桿和固定伺服桿。

### Bell 429、SUBARU Bell 412EPX（2026-12-25 09:39）
- tools/bell_utility.py 與 utility_drive.py。429 檢查後對開門與尾樑下緣、剪刀尾槳。412EPX 檢查全動平尾、右行李艙與門下伸縮踏板。build_h125.py 的動畫和 check_h125.py 讀回須同步驗證 elevators 的負行程。

### Bell 525 Relentless（2026-12-25 09:50）
- tools/relentless_frame.py、relentless_drive.py 與 bell_drive.py。check_h125.py -- 100 --all bell525 核對 3.05 m 尾槳和 3.58 m 平尾，注意艙門在 13% 附近的間距。

### AW109 Trekker、AW119Kx（2026-12-25 10:01）
- 以 tools/build_h125.py 和 check_h125.py -- 100 --all <id> 重建與檢查。Trekker 長客艙、雙窗、雙發和 Kx 的固定窄窗、單發與雙排氣口須分開驗收。前門鉸鏈前移，後滑門與左行李門互鎖。

### AW169、AW189（2026-12-25 10:18）
- tools/leonardo_medium.py 和 leonardo_drive.py 分開處理短鼻八席與海上運輸十六席構型。兩型尾槳皆在右側。獨立驗收機身、旋轉包絡、輪艙外寬與安定面翼幅。比對輪胎可見高度、檢修罩及加油口和舷窗。

### Kopter AW09（2026-12-25 10:27）
- 以 tools/kopter_frame.py、kopter_drive.py 重建。斜開後艙門 140°，檢查與後滑橇支架的中段淨空、離地高度、前門 70° 和兩側滑座。drive 的前後點檢罩須能露出減速箱及單發本體。

### Robinson R22 Beta II、R44 Raven II、Cadet 與 R66 NxG（2026-12-25 10:47）
- 用 tools/robinson_frame.py、robinson_drive.py，沿用 build_h125 / check_h125。擴充旋翼機時須測試無獨立行李門的機型，內部風扇不應出現外部槳盤。核對實拍是否符合指定次型號及新舊平尾。

### MD Helicopters MD 500E 與 MD 530F（2026-12-25 11:01）
- MD 500E 與 MD 530F 由 md500_frame.py、md500_drive.py 經 build_h125 / check_h125 建置及測試。尺寸表與圖面滑橇高度要分辨。測轉速含方向，驗證變距桿和伺服桿分處斜盤兩側。

### Sikorsky S-92A+ 海上運輸（2026-12-25 11:19）
- 以 s92_frame.py、s92_drive.py 經 build_h125 / check_h125 建置驗證。前輪向前、主輪向後。尾槳掃掠要檢查右平尾斜撐。check_light_glb 取樣須含 5.28 秒以涵蓋下坡道。

### Schleicher ASK 21 B（2026-12-25 11:32）
- 滑翔機經 build_sailplanes.py 建置，ASK 21 B 外型見 ask21b_frame.py，通用結構見 glider_structure.py。check_glider.py 驗證完整行程、輪胎、投影面積、偏角與減速板間隙。匯入 GLB 須抽查約 3.5 秒的後艙罩。

### Alexander Schleicher AS 33 Me（2026-12-25 11:51）
- as33me_frame.py＋racing_glider.py。check_glider.py 額外驗證收槳、收輪與彎度加副翼。check_takeoff.cjs 驗證低幀率時的停槳和收納時序。

### Schempp-Hirth Ventus-3 Sport 與 Arcus（2026-12-25 11:57）
- 各機型用獨立 *_frame.py。兩型共享 schempp_glider.py 的分段構造，不沿用同一幅翼面。check_glider.py 需驗證內裝對機腹、側開罩、襟副翼聯動與收輪後的外露。

### Pipistrel Explorer（2026-12-25 12:14）
- Explorer 採 build_tourers.py 分派，從 explorer_frame.py 與 tourer_parts.py 建立。先以 --stage explorer 試裝，再跑 check_tourers.py --stage --source 100 explorer。以 64 段胎面驗證滑跑接地，行李門初開 3–4% 和鷗翼門內緣必須納入試驗。

### Sling 2 與 Explorer 翼根複驗（2026-12-25 12:22）
- Sling 2 使用 sling2_frame.py，採 912 iS／DUC FLASH 地面調距。檢查 check_tourers.py 的主翼、平尾、垂尾及輪架接合，另跑聯動舵角和前輪轉向檢查。無變距關節的 Prop blade 隨轉速淡出，輪轂與槳帽保持可見。

### Daher Kodiak 100 Series III（2026-12-25 12:40）
- Kodiak 100 由 tools/kodiak100_frame.py 建模。以 build_tourers.py --stage kodiak100 試裝，check_tourers.py --stage --source 100 kodiak100 檢查六組雙槽滑軌、踏板水平、反槳和差動副翼，另驗 check_light_glb.py 的 2.86 秒反槳及 3.52 秒階梯。

### Diamond DA50 RG（2026-12-25 13:03）
- DA50 RG 改由 tools/da50_frame.py 建立。Blender 背景跑 tools/build_tourers.py --stage da50 及 tools/check_tourers.py --stage --source 100 da50。必驗收輪主輪下方外露、前輪六向封閉、雙縫襟翼與收輪全程，以及同一樞軸內的支柱與輪架整流罩。

### Piper M700 Fury（2026-12-25 13:26）
- tools/m700_frame.py 以 tools/turbine_single.py 的 PT6 與收放組件建模。背景執行 tools/build_tourers.py --stage m700 和 tools/check_tourers.py --stage --source 100 m700。檢查轉向回正、前輪平收和主輪底面外露、反槳、順槳，並核對 15° 起飛襟翼。

### Daher TBM 910 與 960（2026-12-25 13:50）
- tools/tbm_frame.py、turbine_single.py。Blender 背景模式執行 build_tourers.py --stage <id> 及 check_tourers.py --stage --source 100 <id>（tbm910、tbm960）。同時檢查前行李門、引擎側罩與駕駛艙門，塗裝切口須跟隨艙門。三組機輪收妥後應完全遮蔽。

### Pilatus PC-12 PRO 與 Kodiak 100 複查（2026-12-25 14:17）
- Blender 背景執行 build_tourers.py --stage <id> 與 check_tourers.py --stage --source 100 <id>。pc12pro 須檢查主輪護板閉合末段及翼下外露輪面；kodiak100 要交叉掃描貨門和襟翼的中間位置。Rig.sample 的 group 僅指定待檢查件，場景裡其餘部件必須依同一設定姿態更新，包括子鉸鏈。

### Beechcraft Denali（2026-12-25 14:37）
- Blender 以 build_tourers.py --stage denali 重建，check_tourers.py --stage --source 100 denali 驗證；貨門撐桿用兩端連接點計算伸縮量，檢查整段行程與 T 尾複合偏轉。

### Pilatus PC-24（2026-12-25 15:08）
- Blender 以 build_bizjets.py --stage pc24 重建，check_bizjets.py --stage --source 100 pc24 驗證。注意主輪外側胎面可見，前輪完全隱藏。修改滾轉輔助須同時驅動 panel、jack、ram。GLB 檢查須納入短時動作的全部關鍵時間。

### HondaJet Elite II（2026-12-25 15:35）
- tools/build_bizjets.py --stage hondajet 建立 HA-420，tools/check_bizjets.py --stage --source 100 hondajet 驗證。注意翼上吊架、尾錐與地面擾流板分開、固定導流片與四連桿。除了收輪六方向遮蔽，須驗證兩舵同時偏轉及連桿閉合偏差。

### Embraer Phenom 100EX / 300EV（2026-12-25 16:17）
- tools/build_bizjets.py 與 tools/check_bizjets.py 支援 phenom100ex 和 phenom300ev。驗收主輪面向下可見、前輪收妥、翼根門緣、平行拉桿、Fowler 連桿與雙舵組合。300EV 滾轉輔助由 rollSpoilerDeadband 設定，須驗證兩側方向、死區和手動展開上限。

### Embraer Praetor 500E / 600E（2026-12-25 16:41）
- tools/praetor_frame.py 由 tools/build_bizjets.py 重建。兩型均用 tools/check_bizjets.py 檢查雙輪六向遮蔽、前後輪側撐及襟翼連桿、內外翼襟翼和空中／地面擾流角度、反推與維修開口。每次修改連桿，除相交外也要核對兩個接點全程沒有分離。

### Dassault Falcon 2000LXS / 900LX（2026-12-25 17:05）
- tools/falcon_classic.py 配合 tools/build_bizjets.py 及 tools/check_bizjets.py。連桿平移先投影至垂直鉸鏈軸的平面，逐點驗證活塞和連桿的另一端。900LX 僅中央反推，兩側固定。2000LXS 兩側都能反推。用機腹、尾端及靠近左側短艙的畫面確認行李艙與輪艙。

### Falcon 6X、8X、10X 與五型 Falcon 主輪艙（2026-12-25 17:48）
- tools/falcon_x.py 與 tools/falcon_classic.py 共用主起落架機構，改輪艙時重驗 f2000lxs、f900lx、f6x、f8x、f10x。保留隨腿外板、獨立肩門、內門與遮縫邊條，檢查輪胎放下時的側面可見性、收妥後的六向遮蔽及全行程。6X 必測襟副翼混合，8X 僅中央反推，10X 為試飛構形。tools/audit_fleet94.py 的比對區分滑翔機固定輔輪與可收主輪，不能只靠輪組數量推定收放方式。

### 舊靜態模型可動化（2026-12-25 22:37 臺北，本機 v442）
- 18 型為 cs100、cs300、a318、a319、a320、a333、beluga、b748、b753、dc9、md80、dc10、md11、q400、bae146、b707、b717、b727。站內共 210 型，缺模及純靜態均為 0。尚有 25 型僅有舊式可動機構，清單以 data/model_inventory.json 為準。不要執行舊的靜態轉換腳本覆蓋新版。
- 依 models/blender/README.md 的逐型資料和測試指令重建。工具入口 tools/build_airframe_batch.py，通用組件 classic_transport.py、classic_shell.py 等。檢查 tools/check_acj220_motion.py、tools/check_classic_motion.py、tools/check_light_glb.py、tools/check_gear_timing.py、tools/check_takeoff.cjs。新機型不只查活動件，還要注意鼻輪艙頂板穿過機鼻、門片折疊時最低高度、發動機吊架和翼面是否確實相連。機尾作動筒須檢查中途位置的同軸和搭接，主架與中央輪前後錯位時需檢查起飛抬頭時的接地補償。
- 每次修改翼展或翼梢版本，核對機型資料、fleet.json、俯視 PNG 和 silhouettes.json 比例及載入版號。models_src/qa429/ 是本機對照工作區，含參考資料、原版、日誌，勿納入正式部署。

### 收輪與配平驗收（2026-12-26 01:31 臺北，v443）
- 收輪後除六面檢查，從輪軸及輪罩斜側檢查支柱開槽、翼根回邊和輪艙頂板。BD-500 主輪保留外側胎面，不能用整片艙門遮蓋。修改輪艙時同步驗證放襟翼後的淨空。
- 依機型區分可變安定面、升降舵中立位偏移及配平片。必須確認雙向行程、雙側對稱、父子鉸鏈、升降舵與方向舵同動，以及 GLB。Blender 背景執行 tools/check_transport_trim.py 會查上批 18 型與 ACJ220。其餘未獨立建模的配平機構見 Progress.md。

### 配平機構與驗收（2026-12-26 02:04，臺北）

- 俯仰配平需逐型比對實照、手冊及構型，先確認是否有飛行中可動配平片。配平片、可調平尾、彈簧鬆桿、助力舵面與直升機週期桿分開處理。正值表示抬頭，未公開的角度或連桿尺寸須標示示意。機型與來源見 [配平記錄](models/blender/pitch-trim.md)。
- v444 的 30 型使用 `tools/pitch_trim.py`。無獨立外置舵片時 `pitchBias` 可讓 trim 驅動既有舵面，滿桿時守住原止擋。盤點不可只看 surfaces 的 channel。驗收用 Blender 背景跑 `tools/check_pitch_trim.py`，並跑 `tools/check_takeoff.cjs`。同時檢查下偏、上偏和舵根、翼尖、鉸鏈的間隙，保留既有襟翼與輪艙檢查要求。

### 機構細節複檢（2026-12-26 05:11 臺北）

- 起落架依實機構型核對叉臂、輪軸、輪轂、煞車、管路、剪式連桿或腳輪軸套。檢查轉向正負極限、煞車件不跟輪胎旋轉、收入時輪架對艙門與貨艙地板。不能只放直桿和圓輪。固定輪架、滑橇依實機處理。
- 開罩後核對機匣、附件與管線，開貨門核對內襯、裝載面與可見支撐。襟翼滑軌的前罩、後罩及內部導桿都要測到蒙皮，全程每 1% 取樣。具名接合才可個別判讀。30 型紀錄見 models/blender/detail-inspection.md 與 tools/check_detail_motion.py。

### 可動模型的組合驗收（2026-12-26 16:27 臺北）

- 前輪區分固定上斜撐、隨動下叉、輪胎及內外門。轉向正負端點和途中都檢查支柱對門，並在收起後斜看門片縫隙。腳舵行程、差動煞車與自由偏轉分開紀錄，未核實的限位標示為示意。
- 襟翼與滑軌檢查保留每 1% 掃描，加入每 5% 配合副翼和擾流板各五個位置的分組檢查。滑軌入口要有實際孔位，不能把翼盒與整根軌道碰撞當作正常接合。開罩檢查還要確認蓋板內側及檢修口看得到的附件。


### 主輪艙內襯與前輪轉向驗收（2026-12-26）

- 收輪時也要獨立檢查輪艙內襯對艙門和輪胎，不只對照機身外殼。調整貨艙地板下方的輪艙頂板時，要維持外緣輪廓並核對關閉後的外觀。An-225 的兩項檢查及取樣範圍見 `models/blender/detail-inspection.md`。
- 腳舵連動、自由偏轉與地面移動限制分開處理。依模型轉彎半徑推算的角度要標示示意，不能用作原廠機械止擋值。以 `tools/check_ga_steering.py` 核對前輪接地與方向，另在檢視器驗證滑桿和方向舵的連動。

### A330-200（a332）與舊模型升級檢查

- A330-243 和 -343 共用 `tools/build_a333.py`，以 `tools/build_airframe_batch.py -- --export a332` 選擇短機身。尺寸、站位、參考及驗收指令見 `models/blender/README.md`。保留各機型獨立門窗、翼尖、起落架與貨艙設定。
- 日後檢查輪艙，除輪胎對門板、殼體的全行程測試，另從機腹朝上密集取樣收妥外表面。輪胎被遮住仍可能看見輪艙深處。左右各檢查鉸鏈尖端、兩側封邊與輪軸內側。襟翼除穿模，另檢查每一支滑軌在全行程都接合套筒與後罩。
- 以 `data/model_inventory.json` 的 `legacyMotionModels` 追蹤只有舊式展開動作的機型，與缺模型和未收錄真實機構的概念示意分開統計。

### 24 型舊機整備與伸縮機構驗收（v452）

- 詳見 `models/blender/legacy452.md` 的逐機規格、照片、重建指令和構型限制。保留機型自己的輪距、客貨門站位、發動機及反推配置。同一機身截面若有多層艙門，須一起切孔，再逐一從外側確認能看見內裝。
- 檢查前輪燈與門片在收輪初段的距離，並檢查煞車、轉向軸、支柱與輪架在壓縮末段的交疊。套筒依位移軸做中空內徑，勿用實心封蓋穿過活塞。用 `tools/check_legacy452.py` 取得實際網格接觸表，區別鉸接、密封和非預期干涉。另以 `tools/check_legacy_exports.py` 逐幀比對 GLB 與 JSON 收放，再跑全機隊起飛測試。

### 24 型第二輪複檢 v453

- 修改這 24 型的起落架、門片和襟翼時，依 `models/blender/legacy453.md` 的逐機表重跑。除每 1% 與各轉折點外，輪艙門開合前後各 4% 要加密取樣。檢查相鄰門片、輪胎、側壁、龍骨與前輪燈，調整鉸點後重新掃描輪組的全行程。
- 保留 `models/blender/legacy453-contacts.csv` 的 1,112 列原始紀錄。先用 `tools/check_legacy452.py` 掃描，再用 `tools/check_legacy_contacts.py` 比對。用 `tools/check_legacy_interfaces.py` 驗滑軌與兩端罩體的端面、側壁及連續搭接，並用 `tools/check_legacy_exports.py` 比對 GLB 與站內動畫。轉軸在不同時間軸的位移應與子件同步。

### v454｜全庫複檢

- 初掃用 `python tools/check_fleet454.py`。排除 v453 已驗的 24 型，186 型分開保留初掃摘要和逐件紀錄。修改後只以 `--stage after <機型...>` 重跑異動機型，不可把複掃結果當成初掃。舊檔缺少零件名稱時，先用背景 Blender 跑 `tools/map_fleet_meshes.py --`，按頂點、尺度與來源分件比對，搭配 `--stage named` 複核。詳見 models/blender/fleet454.md。
- heli 現為 AW139 長鼻、12 人座展示版，以 build_airframe_batch 的 h125 分派重建。核對主旋翼五葉、尾旋翼四葉、前雙輪與兩單主輪、兩具 PT6C-67C，以及滑門、行李門與機罩。機構位置依公開資料擬合。網頁和 Blender 的 travel 在父座標平移樞紐，slide 才在零件座標套用，碰撞驗證必須保持一致。

- v454 的 A321、A350-900、Dreamlifter 使用新外部幾何和原生輪架，重建以 `models/blender/fleet454.md` 為準。勿再用歷史 FR24 補輪或舊 Dreamlifter 時序覆蓋成品。An-225 在 v449 基礎上跑一次 `tools/refine_an225.py` 再用 Blender 匯出，輪胎與門板以外，收輪還要驗主架支柱對內壁、外殼及裝卸姿態下的伸縮接點。凍結版用 `python tools/report_fleet454.py --check` 比對模型雜湊與接觸組數，舊紀錄不可當新模型的豁免名單。

### 協和號量產客機 v455（2026-12-27）

- 以英航 100 席為示例。依 `models/blender/README.md` 分三步重建，在 Blender 背景依次跑 `tools/build_concorde_blender.py`（引用 `concorde_production.py`、`concorde_wells.py`）、`tools/add_ground_access.py -- concorde`，再載入新建的 `models/blender/concorde.blend` 跑 `tools/add_engine_bays.py`。最後一步才同步產出含機匣與地勤開口的 Blender、GLB、站內 JSON。
- 網站 `truckHardware` 讓輪軸、煞車與擋水板跟隨輪架，`elevonMix` 合併升降和滾轉後限幅。機鼻與遮風罩按順序收放，`takeoffNose` 為 0.55 時下垂 5°。協和號沒有傳統襟翼。反推與地勤開口分時展示。
- 驗收依序檢查 `check_concorde_model.py`、`check_legacy_exports.py concorde`、Blender 的 `check_concorde_clearance.py`、`check_ground_access.py -- concorde`、`check_engine_access.py -- concorde --detail` 與 `node tools/check_takeoff.cjs`。輪架只接受四組主輪軸與輪轂、前軸與叉、前軸與輪轂共六組機械接合。v454 歷史報告以 b118ce9 版本為準，後續重建使用新檢查結果。

### Dreamlifter / A321neo v456

- 以 `models/blender/README.md` 的 v456 指令為準。Dreamlifter 要先跑 `build_lcf454.py` 再跑 `add_ground_access.py`，A321neo 跑 `build_airframe_batch.py -- --export a321n`。新附件在 `tools/transport456.py`，不由初版的獨立試作腳本覆寫。
- 驗收時需由打開的擺尾看穿貨艙、由登機口看進客艙並沿走道檢視翼根。輪艙、翼盒與機腹整流罩均不得突出地板。貨艙斷面僅封下層，先退銷再擺尾。檢查站內模型用 Blender 跑 `check_transport456.py` 及 `check_legacy_interfaces.py`，再以 `python tools/check_jet454.py dreamlifter a321n` 比對 GLB。記錄固定接合處的 `transport456-contacts.csv` 只用於這兩架，發現新接觸要核對機構和畫面，不直接擴大容許清單。

### v457 重型運輸機複檢

- An-225 以 v454 的機構為底，執行 tools/mriya457.py 再匯出。機鼻前段輪艙封邊分左右掛在 forward-bay，不能固定在 visor，否則前輪會掃到。An-124-100 單獨以 tools/build_an124.py 建造。吊車不能擋住裝載通道。
- C-5A／B／C／M 共用 tools/build_c5m_blender.py 與 tools/galaxy457.py。C 型保留太空貨運改裝後的高貨艙，不能套用運兵艙。檢查後貨門內框對上緣與升降舵根部對方向舵，包含配平和反向極限組合。引擎附件要檢查對既有設備及開罩行程。
- 用 Blender 背景執行 tools/check_airlift457.py，指令與資料來源見 models/blender/README.md。airlift457-contacts.csv 只涵蓋這六型。對照鉸鏈與網格判讀新增或消失的接合，保留全收輪遮蔽、貨艙視線、全行程和 GLB 動畫檢查。

### 裝載設備與運兵艙 v458

- 17 型清單、來源與重建指令見 models/blender/README.md。重建原機後要以同一版的 JSON、Blender 為底跑 tools/fit_airlift_equipment.py，不能直接對已裝配的模型重複套件。機腹尾門滑車和天花板吊車是兩組機構。
- 吊車由 crane 移動母件，hoist 同步驅動捲筒、鉤組和鋼索。payout 僅沿鋼索局部 Y（Blender Z）伸長，導口不動。load_panel 只轉動選擇旋鈕。控制箱、吊軌和導口採各機型站位，不能穿越翼盒或艙門。An-132 要保留單軌雙車，An-178 要明示選配，C-5C 不可補上後段兵員艙。
- 每次異動用 tools/check_airlift_equipment.py 比對站內動畫、Blender 和 GLB，連同 tools/check_takeoff.cjs 測收輪互鎖、復位與起飛。近看鏡頭使用 meta.equipmentViews，記得檢查跪姿、沿軌移動及返回全機。


### 裝載按鍵、指針與主貨艙（v460）

- 16 型裝載操作盤使用 `meta.loadPanel` 與 `surfaces[].panel`。網頁按鍵及滑桿共用既有互鎖，`js/load-panel.js` 只驅動按壓、開關與燈號。指針從對應鉸鏈的 motion 和當前行程取值。檢查按鍵時要實測中途停止、復位、換視角、鏡頭跟隨及燈區。勿把模型控制方式當成實機操作程序。
- 六型貨機有 `meta.freightChannel`，固定起落架的 C408 只驗貨門。先按 models/blender/README.md 選乾淨基底，再跑 tools/fit_airlift_equipment.py、check_airlift_equipment.py、check_freight_decks.py、check_takeoff.cjs（會呼叫 check_load_panel.cjs）。新貨艙須從艙內往兩端確認固定翼根、龍骨、輪艙、舊門框不堵住通道，並核對主門連續行程抽樣。

### 經濟艙剖段（v462）

- 客機的經濟艙示例以 `meta.cabinSection` 標示，四個 `meta.equipmentViews` 依序為走道向後、向前、靠窗、椅背餐桌。網址參數 `cabin=1` 至 `cabin=4`，按 Esc 返回全機。每型一個示範座位，`lift_tray` 與 `tray` 驅動實體餐桌，閱讀燈和選配的即時椅背螢幕由 `js/cabin-inspection.js` 處理。進入客艙才繪製固定內裝，沿用三語文字，避免截面遮擋全機的部位點選。
- 在 `tools/passenger_cabins.py` 依個別機身調整排數、座距、艙段位置、窗框和曲面。用成對的乾淨機身 JSON、Blender 來源重建。參照 `models/blender/passenger-cabins.md` 執行 `tools/fit_airlift_equipment.py`、`tools/check_passenger_cabins.py` 及 `tools/check_takeoff.cjs`。檢查鏡頭、座位與窗框、隔簾、地板、機身與活動件淨空。不同年份及航空公司可選用不同設備，勿將示範排數與間距當成全機規格。

### 2026-12-27 15:33（臺北）｜客艙上層及行李櫃（v464）

- 新一批 19 型的站位、來源、選配與重建說明見 [客艙對照表](models/blender/cabin-decks.md)。加上 v462 共 59 型有局部客艙。以 tools/cabin_decks.py 定義配置，tools/passenger_cabins.py 建立幾何。保留原機身、起落架和翼面。重建這批採用 1c4cc0f 的乾淨來源，請勿將已有客艙的模型重複套用。
- viewer.html 的 cabin=5 為行李櫃或 707 的開放式置物架，A380、747-400 與 747-8 另有 cabin=6／7 上層走道與座椅。主層單一示範櫃門使用 overhead_bin，上層為靜態。針對新內裝與相鄰活動件跑 tools/check_passenger_cabins.py，另以 tools/check_takeoff.cjs 驗證櫃門視線、操作及起飛回歸。

### 25 型商務機雙艙模組（v471）

以 [逐型資料與重建指引](models/blender/executive-interiors.md) 為準。圖鑑資料 `interior: "executive"` 啟用 `js/executive.js`，由外部檢視器進入，網址 `viewer.html?model=g700&cabin=1` 直接進駕駛艙，6 是客艙。兩個獨立段使用公尺，與外部共用操縱狀態，保留原機身。重建順序為 `tools/executive_interiors.py`、Blender 背景執行 `tools/check_executive_interiors.py`、`tools/export_executive_interiors.py`。同步保存 `models/interiors/<id>.json` 和以 `_interior` 結尾的 Blender 及 GLB 檔。每次驗證五段俯仰與滾轉、兩側操縱器和套管、桌板全程、窗框開口、頂板開關、螢幕及機外聯動。不可用早期同名機或展示席數取代真機規格。

### 通航雙艙、商務機複檢及手機觸控（2026-12-27）

- `interior: "light"` 的 30 型駕駛艙和客艙是一個連續艙內展示空間。製作步驟、實機與選配限制見 [逐型資料](models/blender/light-interiors.md)。以 `python tools/light_interiors.py` 重建，和前批 25 型共用 Blender 驗收與匯出工具。網址 `viewer.html?model=pc12pro&cabin=1` 的視角 6 看客艙，8 看可動出風口。
- 各批先跑 `python tools/check_interior_reuse.py`，再按照片覆核接近的儀表、備用表、動力控制、座位及窗距。須區分同系合理共用和跨型誤用，不能只換色、改滾邊或以網格不同當成驗收證明。發現近似時記錄差異與仍共用的部分。另驗證 101 個位置、雙座俯仰及滾轉、遮擋、窗口、網頁聯動和重讀匯出檔。
- 手機與獨立安裝模式共用 `css/touch.css`。單指在地球上仍可捲頁，雙指操圖，「操作地圖」啟用單指轉動，再按「恢復捲頁」。衛星大圖單指平移，雙指以指間中心縮放。維護時執行 `node tools/check_touch.cjs`，另外驗證小螢幕的標題與內文都可捲動、背景鎖定、橫放及安全區。模擬觸控不等於手機實測。


### 單走道與支線客機 34 型雙艙（v480）

- `data/<id>.json` 新類別 `interior: airliner`，使用 `viewer.html?model=cs100&interior=1`。1 至 5 為駕駛艙、6 至 11 為客艙。33 型原有的機身剖視 `?cabin=1` 保留，A321neo 直接使用獨立內艙。light 與 executive 仍走 `?cabin=1`。原生 dialog 與全機共用畫布，網址在內艙模式由 executive.js 維護。
- 開始前讀 `models/blender/airliner-interiors.md` 和 `deck-airbus.md`、`deck-boeing.md`、`deck-regional.md`、`deck-classic.md`。以 `python tools/airliner_interiors.py <id>` 組裝指定駕駛艙、客艙，Blender 背景執行 `tools/export_executive_interiors.py`、`tools/check_executive_interiors.py` 並在 `--` 後指定機型。與外部模型分檔，網頁動態儀表不烘進 GLB。
- 椅列及側壁沿 Z 軸重複的網格用 repeatZ，網站採 InstancedMesh，Blender 共用底層網格。碰撞、重用檢查均需展開各站。每扇舷窗需同時檢查視線中心暢通與兩側內襯朝向艙內，窗邊鏡頭要避開頭枕。翻斗與掀蓋的行李櫃使用不同支點，行李必須跟對機構。每次檢查 `python tools/check_interior_reuse.py`，另核對高度相近的跨型座椅、窗位、頂板和儀表，排數、顏色或塗裝變化不能單獨證明結構差異。

### 22 型廣體客機雙艙（v482）

- 先讀 [廣體雙艙逐型對照](models/blender/widebody-interiors.md) 及其中連結的四組駕駛艙、上層和特殊艙段紀錄。客艙採節段展示，真機或樣艙、試飛站與不同營運商選裝各自標明。C929、C939 仍保留概念模型。獨立雙艙現為 111／210 型，原有外部模型內的座椅與 A350-900 專用駕駛艙不重算。
- 重建用 `python tools/widebody_interiors.py <id>`，接著以 Blender 背景模式執行 `tools/check_executive_interiors.py`、`tools/export_executive_interiors.py`，在 `--` 後傳入相同機型。側窗實際開孔、雙走道及所有座椅站位必須檢查。787 調光玻璃僅在網站改變透光度，DC-10 有額外十二支表針。可攜動畫遇到跨度超過半圈的樞軸須補途中關鍵格。
- 入口 `viewer.html?model=a380&interior=1`。廣體的 1–11 鏡位與單走道一致，第 12 位起從 `extraLabels` 依序取得三語標題。保持既有 `cabin` 連結及獨立 A350-900 舊座艙。修改共用基底後比對單走道回歸。以 `python tools/check_interior_reuse.py` 分查主板、中央台、整艙、單排座位與中央櫃。排數、配色或機身加長不能單獨當成結構差異。

### 27 型直升機雙艙（v485）

- [直升機內裝索引](models/blender/rotor-interiors.md) 連到六份逐型資料。圖鑑外部 210／210，獨立雙艙模組 138／210。兩座機保留雙座和置物區，醫療、搜救、勤務、海上運輸、商務與試展示配置分開標示。席次含駕駛，不能用最大載客量推算座椅排數。
- `python tools/rotor_interiors.py <id>` 建立公尺制艙內模型。`data/<id>.json` 用 `interior: "rotor"`，以 `viewer.html?model=h145&interior=1` 進入。各型依 `labels` 和 `views` 配對，後段可有額外飛控或艙門鏡位。旋翼轉速、總距、腳蹬與已綁定的門沿用外模通道。週期變距桿兩軸只在艙內使用，勿誤接外部水平安定面。
- 驗收用 Blender 背景執行 `tools/check_executive_interiors.py`、`tools/export_executive_interiors.py`，在 `--` 後附機型。斜鉸鏈用單一軸角，雙軸桿另按駕駛艙 X 軸疊加俯仰。用 `node tools/check_rotor_interiors.cjs <Three.js r128 CommonJS 路徑>` 比對網頁變換，用 `python tools/check_interior_reuse.py` 檢查整艙、儀表台、中央台與原點移到鉸鏈後的操縱桿。安全帶跨越椅背時逐段調整帶面方向，窗框各角參數與門的開孔、行程要分開檢查。

### 32 型商務、通航與滑翔機內裝（v487）

- `data/<id>.json` 的 `interior: "ga"` 啟用逐型鏡位，`viewer.html?model=pc24&interior=2` 開啟 PC-24 全景。第六鏡為客艙、貨艙、座椅或後座。完整索引、參考照片、配置及重建方式見 [雙艙文件](models/blender/ga-interiors.md)。本機獨立內裝共 170／210，未接這套入口的 40 型中包含舊式內部幾何及兩型概念示意。
- `tools/ga_interiors.py` 依組別呼叫六支 `ga_*.py`。使用外模通道、實際正負範圍與門名。無動力滑翔機不顯示動力。串列雙座分開判斷副螢幕，`js/ga-instruments.js` 只以靜止展示配合目前操縱量，網頁才有動態儀表。維護時先檢查是哪個次型及哪一套選配，不能以載客上限決定展示座數。
- 變更要同步重建內裝 JSON、Blender 和 GLB，跑 `check_executive_interiors.py`、`check_interior_reuse.py` 和 `check_rotor_interiors.cjs`（同時涵蓋 rotor 與 ga）。除駕駛艙、客艙完整幾何外，須把操縱件移回局部支點比較。保留同系硬體要註明依據，檢查前後座、側板的凹截面封端、門框、活動手柄與座墊間隙。

### 40 型歷史客機、貨機、安托諾夫與概念內裝（v491）

- 全庫 210 型都有機內入口。這批 40 型包含 38 型實機或原型配置、C929 的 2018 珠海 CR929 實尺寸展艙，以及 C939 的分區線框。後兩者不能標為量產實機。An-71 任務艙缺可信內部照片，An-74 展示跨次型配置，C-5C 有同系航電推估。逐型限制、照片和規格見 [40 型對照表](models/blender/archive-interiors.md) 及八份來源文件。
- `data/<id>.json` 的 `interior: "archive"` 指向 `tools/archive_interiors.py` 及八支 `arc_*.py`。第六鏡位進客艙、任務區或展廊。操縱盤、推力、艙門和裝卸設備依外模通道連動，協和號俯仰沿用 elevons。An-178 吊鉤平移、索身伸縮，An-148／158 餐桌與 C-5A／B／M 第十九鏡位設備由內裝獨立驅動。C939 只開放剖面操作。
- 變更需同步更新站內 JSON、Blender 及 GLB。使用 `check_executive_interiors.py` 的 101 點檢查、`check_interior_reuse.py` 的去色幾何比較和 `check_rotor_interiors.cjs` 的外模通道與儀表驗證。抽查不同站位，避免機械件和儀表開關誤連，近緣機型保留有依據的相同硬體。網頁動態儀表不隨 GLB 匯出。

### 210 型機內操作與複檢（2026-12-28，v494）

- 參考 `models/blender/interior-review.md` 與七份 `review-*.md`。按實際次型與用途區分，記錄共用及推估依據。C929 沿用 2018 展艙，C939 只有概念剖面。
- `js/cockpit-drag.js` 共用手勢，`js/executive.js` 按第一個可見網格選取，抓取後固定拖曳軸，沿用既有輸入及連鎖。獨立 `cockpit-a359.html` 以 GLB 動畫從屬關係識別左右握把。新控制需保留滑桿、鍵盤和原按鈕，補可命中的實體幾何及預設鏡位。被動表針不做輸入。
- 更新機內模型後同步匯出 JSON、Blender 與 GLB。依複檢索引執行 101 點行程、重複幾何、匯出回讀、鏡位視線與指標操作檢查。保留 `check_rotor_interiors.cjs` 的外模連動和儀表測試。

### 機內推力台、TO/GA 與反推（2026-12-28 05:33 臺北）

- [推力台逐型索引](models/blender/thrust-controls.md) 分開記錄定位槽、自動推力鍵、僅重飛指引、手動動力與反槳。新增機型先確認發動機版本、航電選配、反推引擎及實際操作件。不能把所有 GA 鍵都接成自動加速。
- 機內產生器經 tools/thrust_*.py 增加 thrust 設定及跟隨主桿的關節。js/thrust.js 供座艙輸入與狀態顯示，js/viewer.js 控制外部機構和轉速限制。改動時須驗證直接拖曳、動作中取消、反推收妥才恢復正推、動作順序、各引擎顯示和外部鏡頭同步。
- 執行 node tools/check_thrust.cjs，連同機內 101 點、視線、拖曳、匯出回讀和全機起飛檢查。獨立 A350-900 GLB 另驗證雙手柄、雙側桿與反推，勿把網頁邏輯誤當成 GLB 動畫。

### 手機 3D 操控、視角與前輪轉向（v500）

- 手機與矮螢幕使用 js/flight-controls.js、css/flight-controls.css。可動部位選單共用原本的 range，切換單一滑桿時保持事件和數值。拖動時避免縮放畫布或移動指下的控制項，結束或取消觸控要還原介面。機內新增視角時同步確認視角分類、數字直連、鍵盤和窄螢幕。比較頁從有效的 from 機型建立站內返回連結，保留原始鏡頭與部位。
- 外部 177 型有 steer，176 型機內提供轉向操作，C939 保持概念展示。108 型機內有可拖動手輪，共 147 件，詳見 tools/steering.py 及各家族建模腳本。畫面以飛行員視角左負右正，外部鉸鏈軸向在交界處換算。雙手輪同步，視角使用舵軸局部偏移，不把踏板、尾輪或未確認手輪的機型一律加裝手輪。A350-900 另有獨立座艙 GLB，須同步驗證 steer、steer-right 動畫及機內外連動。
- 手輪與輪胎角度為展示比例。改建時檢查手輪全行程、相鄰桿件與固定板、視線和可拖曳範圍，重跑 check_executive_interiors.py、check_interior_sightlines.py、check_cockpit_drag.cjs 和 check_thrust.cjs。航空小知識 tiller 直達 A380 手輪視角，調整順序後須重測該連結。
- v501 手輪拖曳及滾輪以抓到的握把在畫面上的移動方向為準，依鉸鏈、轉向符號與視角換算，勿將兩席鏡像握把一律設成同一方向。滑桿仍以機體左負右正表示。檢查 A380 第 19、20 視角與獨立 A350-900，空白處仍應可縮放。
- v502 起，機內外是否有轉向滑桿與座艙是否裝有獨立手輪分開統計。證據與待核對機型見 [前輪轉向手輪查核](models/blender/steering-audit.md)。Latitude 680A 的第 10 個座艙鏡位是機長側手輪。手輪、方向舵腳蹬與合用時的 ±81°、±7°、±85° 均指前輪角度。以 meta.noseSteering 和 FlightControls.axleTravel 在前輪混合，保留手輪的獨立位置。其他機型不直接套用這組數據。

### v503 座艙腳蹬和地面轉向

- [48 型逐架複核](models/blender/steering-48.md) 對照原先待查 5 型和同族 43 型。地面轉向分成腳蹬連動、自由偏轉、獨立示意。未能核實特定次型輸入裝置時保留獨立示意，不能根據前輪會轉動、官方宣傳圖或同系列資料推斷裝有手輪。
- js/flight-controls.js 的 pedalSetup 在建立外部鉸鏈前設定低速轉角及符號。linkedInput 處理地面雙向輸入，收輪時腳蹬不放下起落架。保留 Latitude 的手輪與腳蹬混合。內部腳蹬按座位的實際左右順序處理推動方向，向上拖或滾表示踩下該側，單擊回正。切換左右座、回到機外應維持輸入。窄螢幕要確認兩支踏板與下方滑桿同時可見。
- 重建用 tools/light_detail.py、tools/light_interiors.py、tools/executive_interiors.py，An-14 的踏桿接件在 tools/arc_regional.py。核對每一個活動踏板的全行程、近景和機外方向，再重匯座艙 Blender 與 GLB。擴大機外轉向行程要用 tools/check_pedal_steering.py 檢查中間角度的輪胎及輪叉接觸。驗證命令和證據限制見上表。

## 地面轉向 v504 · 2026-12-28 20:17

- [17 型逐機查核](models/blender/steering-17.md) 接續 v503。Archer LX、DX、M700 依維修手冊，T182T、King Air 360、360ER 依適用零件或序號交叉判讀，六型腳蹬在地面驅動前輪，三語顯示行程示意。原 48 型現為 33 型腳蹬連動、4 型自由偏轉、11 型獨立示意。無新增手輪。P2012 STOL 原廠系列型錄的 30° 包含煞車，先保留獨立，待 AFM 2012/888。
- T182T 的轉向環、銷釘、剪式連桿及活塞須跟隨 fork。勿再將 182T 自然進氣版的手冊角度寫成增壓版實測。重建用 Blender 背景執行 tools/build_airframe_batch.py -- --export c182t。以 tools/check_pedal_steering.py 驗證 10 型全行程，再用 tools/check_detail_motion.py、tools/check_cockpit_drag.cjs 驗證操縱面、輪叉、腳蹬及地面限制。

## 地面轉向 v505 · 2026-12-29 00:59

- [11 型來源與腳蹬視角](models/blender/steering-11.md)。原 48 型中 36 型腳蹬連動、4 型自由偏轉、8 型獨立。Praetor 500E／600E 依 FAA TC00062IB 第 9 頁的內裝變更及試飛報告展示低速 ±62°。XLS Gen2 依序號、56XFMB 適用性與訓練教材交叉判讀，限行程示意。Falcon 6X／10X 可標明數位控制，但輸入端未確認，維持前輪獨立。
- 勿由座艙照缺少手輪、差異表未提到轉向或舊版手冊的開放式序號直接推定新型機構。檢查轉向時，固定件也須依模型的 motion、parent 與 gear=0 求出放輪姿態，尤其是 Citation 原始網格關閉的輪艙門。Blender 背景執行 tools/check_pedal_steering.py，配合 tools/check_cockpit_drag.cjs 檢查控制方向、回正及機構限制。


### 地面轉向查核 v506（2026-12-29 03:03 臺北）

- 查閱 [8 型逐架查核](models/blender/steering-8.md)。原 48 型更新為 37 型腳蹬連動、4 型自由偏轉、7 型獨立展示。P2012 STOL 共用 AMM 第 32 章可支持地面腳蹬連動，畫面行程含差動煞車，未核實純腳蹬限位。PC-12 PRO 只依含煞車迴轉半徑換算獨立滑桿，保留 47G 操縱端待查。
- 前輪轉角、含煞車最小迴轉半徑與拖行限位須分開記錄。依半徑重建時，要以實際模型的軸距、輪距和轉軸傾角換算，再對兩側端點測量外側主輪與翼尖的軌跡。原廠系統說明只有數位轉向或煞車資訊時不推定駕駛輸入。


### 2026-12-29 06:26 · v507 轉向與滾轉

- 見 [七型來源與操作限制](models/blender/steering-7.md)。PC-12 PRO 試飛記錄支持方向舵輸入帶動駕駛盤。FlightControls.rollTravel 供座艙與機翼共用，0.16 是展示增益，不能回寫滾轉指令或連到前輪。7 型前輪仍獨立展示，未核實手輪或腳蹬轉向。全站 108 型共 147 支可動手輪。
- Citation M2／CJ3／CJ4 Gen3、Falcon 6X／10X、Denali、PC-12 PRO 的機外正向需由 FlightControls.wingSign 對應座艙。重匯出後跑 tools/check_cockpit_drag.cjs，比對兩翼後緣頂點。右滾時右副翼上、左副翼下。

### 2026-12-29 14:03 · v508 全機隊操縱方向

- [逐架清單、方向基準及驗證](models/blender/flight-motion.md)。以 FlightControls.surfaceSigns 取代 v507 的 wingSign 七型清單。在行程插值前統一主舵面輸入，保持原生配平偏置、非對稱角度與附屬連桿。右滾時右副翼上、左副翼下。襟翼下垂時相對相同襟翼設定的中性位置判斷。
- 座艙用 cockpitAxes 統一駕駛盤與操縱桿，pedalSides 按座位前後、左右配對腳蹬。修改控制或重匯出後執行 tools/check_flight_motion.cjs、tools/check_cockpit_drag.cjs 和 tools/check_thrust.cjs。另作視覺與干涉檢查。

### 2026-12-29 15:19｜民用機收錄順序及動作檔同步（v509 本機）

- 先補家族頁已列、圖鑑未獨立收錄的民用實機，再核對現役原廠型錄。完成民用範圍後才考慮新增軍機。既有軍機仍參加全庫維護。詳見 [民用機待查名單](docs/civil-aircraft-coverage.md)。不得靠複製既有模型或更改名稱拉高收錄數。
- 本機 217 型都有 3D，含 215 型實機題材與 2 型概念示意。v508 正式站基準 210 型。新機型須同時提供三語部位、實拍來源、外模、座艙、客艙、Blender 和 GLB、剪影與縮圖。不同次型的照片或配置要註明來源機型。
- 網站可動部位更新後，重算控制矩陣、同步 Blender 和 GLB 動畫，再以實際模型測試。除了檢查動作時才產生的交叉，也要查中立位已有的交叉，尤其是升降舵與配平片的讓位槽、轉向活塞和固定管線、襟翼與滑軌整流罩、輪艙門及貨艙門。參考 [v509 檢查方法](models/blender/flight-motion-509.md)。

### 2026-12-29｜民用支線機與舷窗驗收（v512）

- 圖鑑 227 型，225 型機體及兩型概念示意。ATR 42 保留 `atr42` 給 -500，-200、-300、-320、-400、-600 對應 `atr422 atr423 atr4232 atr424 atr426`。短機身 CRJ 用 `crj100 crj200`。早期 Dash 8 用 `dh8a dh8b dh8c`。
- 改客艙外窗時，先比對兩側艙門及逃生窗，逐站沿機身曲面投影密封圈和玻璃。不能把完整輪廓只取前幾個頂點，也不能讓原塗裝留下另一排窗。用 Blender 背景執行 `tools/check_regional_windows.py` 驗收，並核對兩側縮放視角。圖鑑卡片可用 `tools/make_thumb.py --depth` 逐像素判定深度。
- `images[].viewBox` 是原圖的左、上、寬、高、原寬、原高，單位為像素。檢視及對比頁由 `js/part-photos.js` 定位，替換網址須清除舊框。保留實拍照片作者、授權和拍攝機型。同系列替代照片必須在三語圖說標記。重建步驟與限制見 `models/blender/README.md`。

### 2026-12-29｜區域客機曲面與 BAe 146 / Avro RJ（本機 v514）

- 圖鑑 232 型，230 型機體加 2 型概念示意。BAe 146-100、-200、-300 分別使用 `b461 bae146 b463`，Avro RJ70、RJ85、RJ100 使用 `rj70 rj85 rj100`。RJ100 的 ICAO 為 RJ1H。翼下緊急出口依實機選配處理，不可依機長自動套用。
- 更換機身舷窗或艙門前，要一起清除舊窗槽和殘留的重疊外皮。除了用 `tools/check_regional_windows.py` 測試玻璃遮擋，也要看低角度側光、關門接線和機翼根部反光。ATR 42 的 `tools/check_atr_barrel.py` 可檢查中段與翼根相鄰面翻折，以及三處門扇全行程。重做翼根後還要跑 `tools/check_passenger_cabins.py`，避免整流罩內緣伸進頭頂行李櫃。短機身客艙示範餐桌要保留椅背後方的展開空間。
- 只使用本機內建預覽驗收。重建方式、資料來源與近似範圍見 `models/blender/README.md`。民用機候選清單由 `docs/civil-aircraft-coverage.md` 追蹤。

### 2026-12-29｜Boeing 707／727 民用系列（本機 v515）

- 圖鑑 243 型，含 241 型機體及 2 個概念示意。707 依序為 `b701 b701b b702 b703 b707 b703c b704`，727 為 `b721 b721c b721qc b727 b722a b722f`。b707 代表 -320B，渦噴 -320 使用 b703。b727 保留 -200 原網址。b722f 為無客窗原廠貨機。
- 來源及流程見 `models/blender/README.md`、`models/blender/arc-classic.md`。先備份乾淨機體，再加局部內裝、匯出和同步可動件。使用 `tools/check_boeing_skin.py` 驗證匯出的外皮、門框及舷窗，新增主貨門須測開到全程的 101 個位置。起飛輪架、工程師席、手輪、反推、襟翼滑軌與克魯格襟翼對吊架都要檢查。

### 2026-12-29｜707／727 外觀與分件複驗（本機 v517）

- 用 Boeing D6-58322、D6-58324 第 2.7 節對照各機身站位。機鼻共用 `build_b707.cockpit`，由 727 套機身高度差。十片玻璃要在實際外皮放樣，檢查側窗、眉窗及金屬框彼此的淨距。固定飾線在開口截斷，門上飾線、門窗與罩上標記各自綁到對應鉸鏈。
- 兩側外皮應共用拓樸，檢查每道開口邊界閉合、法線一致、無退化三角面與窗口遮擋。用 Blender 執行 `tools/check_boeing_skin.py`，各型執行 `tools/check_classic_motion.py -- 100 <id>`。用新版 `tools/flight_poses.cjs` 擷取相鄰通道交錯姿態，`tools/scan_flight_motion.py` 首幀也要套用檢視器變換，避免把綁定位置當成停機。記得從機鼻斜角檢查雨刷與眉窗、翼下檢查襟翼前緣及滑軌。

### DC-9 五系列（本機 v519）

- 飛行器圖鑑 247 型均有 3D，含 245 型機體與 2 型概念示意。系列入口 dc91、dc92、dc9、dc94、dc95 分別對應 DC-9-15、-21、-32、-41、-51。原 dc9 網址保留。
- 改動機型時，同時核對 tools/build_dc9_family.py 的外部機體、tools/cabin_decks.py 的全機展示段及 tools/arc_classic.py 的獨立機內。核對座距、展示排數、行李架形式和 data/<id>.json 說明。-15 使用固定前緣，-51 展示封閉式行李櫃，其餘四型展示開放式行李架。
- 來源、站位、匯出與驗收順序見 models/blender/README.md 及 models/blender/arc-classic.md。先保留未裝艙的機體再加裝內裝，完成後重新產生網頁姿態、同步動畫並檢查實際成品。

### DC-9 翼根與雙發驗收（本機 v520）

- 機體建模時以原廠 ACAP 2.3 各型離地圖校正翼尖、尾翼和引擎中心（G、H、J）。同機長不代表同翼展或高度。尾翼的外端下反、輪井蓋的肩部過渡須在側面和斜上方分別看。
- tools/check_boeing_skin.py 的 DC-9 檢查會排除輪井襯板，在匯出網格兩側各從側面、上方追蹤遮蔽，並檢查反推支架、鉸鏈與法蘭螺帽是否重複。更動輪井須與收輪測試一起執行。先完成全機展示段再驗證機內拖曳，因餐桌等控制通道來自整機檔。

### MD-80 與 MD-90（本機 v521）

- 目前圖鑑 252 型，250 型機體與兩個概念示意。MD-82 繼續使用 md80。新增 md81、md83、md87、md88、md90，後者為 MD-90-30。重建沿用 tools/build_dc9_family.py、tools/arc_classic.py 與 models/blender/README.md 的順序。逐型資料及實拍來源見 models/blender/arc-classic.md。
- 同長構型保留共用承力結構。以原廠機身站位和軸距定位翼盒、艙門與窗列。短機身另驗後出口到進氣口的窗距。MD-87 與 MD-90 的加高尾冠須連續放樣，避免將翼型公式延伸到弦長之外。JT8D 的反推門與 V2500 的滑動套筒分開驗證。
- 檢查混合艙等時，座椅、隔板、閱讀燈共用座位站位。MD-90-30 展示前艙三排、每排四座。原廠 158 席配置與 153 人航程條件分開記載。驗證機體、座艙與拖曳後再更新縮圖、剪影和盤點。

### MD 六型複查與家族頁驗收（本機 v522）

- 本機 252 型，250 型機體、2 型概念示意。新增、刪除、合併或更名機型時，**同一批更新家族頁**。以 `data/fleet.json` 機型 ID 比對，不以共用 ICAO 代號合併。維護 `variants.html` 手寫家族，或在 `tools/sync_variants.py` 的 SECTIONS 內指定新增機型的區段與家族，執行 `python tools/sync_variants.py` 後以 `python tools/sync_variants.py --check` 確認每型一個有效入口、無重複與失效的分類錨點。未收錄候選保留灰框。
- MD-81、82、83、87、88、90-30 完成匯出後跑 `python tools/check_md_family.py`。對照外部與獨立客艙的座距、儀表遮罩及短艙邊條所屬鉸鏈，另檢查壓縮後三角面和忽略材質名稱的幾何簽章。這些檢查不能取代實拍比對、局部近照和可動網格的掃掠檢查。重建順序見 `models/blender/README.md`，分型與限制見 `models/blender/arc-classic.md`。

## 747 Classic v523

- 本機 256 型，254 型機體及兩個概念示意。b741、b742、b743、b74s 為 -100、客運 -200B、-300、747SP。家族頁定位用 `variants.html#classic747`。B74S 留給 747SP，Dreamlifter 使用 BLCF。家族變動仍需執行 `python tools/sync_variants.py --check`。
- 外部依序執行 `tools/build_classic747.py`、`tools/fit_airlift_equipment.py`。兩艙用 `tools/arc_jumbo.py` 經 `tools/archive_interiors.py` 產生。必須等待機體客艙組裝完成，才跑壓縮網格、行李櫃等連動檢查。重建步驟和近似項目見 `models/blender/README.md`、`models/blender/arc-classic.md`。
- 大型機有機腹主輪架時，分開檢查伸縮減震筒、套筒環與保持水平的輪梁。收輪 45% 至 100% 要涵蓋中途姿態及轉向，不能只檢查輪胎對艙門。多層客艙應檢查頂層踏板、平台、扶手、樓板開口與天花板。

### 747 Classic 精修與多層客艙驗收 v524

- `tools/arc_jumbo.py` 同時供獨立內裝及 `tools/passenger_cabins.py` 的機身內嵌座艙取用本型椅組，兩種輸出必須同步重建。機體、內裝、動件重建順序見 `models/blender/README.md`，四型座位示例與近似處見 `models/blender/arc-classic.md`。
- 分型檢查不能只比名稱、塗色或排數。另比對去除排距與材質的座椅幾何，量左右扶手淨距，檢查出口前後通道、樓梯及工程師席視野。更換短艙時檢查扇葉間距、排氣錐重疊與鎖扣是否跟隨整流罩。

### DC-10 三發廣體與雙艙對照 v525

- dc1010、dc10、dc1040 分別為 -10、-30、-40。共用 DC10／D10，連結與試驗要依模型 id。保留 -30 原有網址。本機圖鑑 258 型，其中 256 型機體、2 型概念示意，缺模 0。
- 檢查 -10 沒有中央輪艙，-40 多出雙輪中央主架及前收時序。三具引擎的風扇、罩板、後段套筒與直通尾管、尾翼配平範圍都要驗。門上的色帶跟門片走。對照機身內嵌五排座椅與獨立客艙時，座位編排、間距和面料要一致。
- 執行 `python tools/check_dc10_series.py`，另用 Blender 背景檢查全行程、機身開口與內裝視角。步驟見 `models/blender/README.md`，構型、原廠規格和照片見 `models/blender/arc-classic.md`。

### DC-10 雙型第二輪驗收 v526

- dc1010 與 dc1040 的上、下方向舵各有後段子鉸鏈，每側升降舵的兩片都要跟隨配平。重建後在 Blender 背景執行 tools/check_dc10_series.py，另以 tools/check_boeing_skin.py 驗證風擋和雷達罩接縫、門把和色帶、二號進氣道與壓力殼。兩型共用件比較須消除正規化機長差異。重建與檢查見 models/blender/README.md。

### Piper PA-28 三型 · v527

- 既有 pa28 表示 Archer II。warrior2 是固定槳距的 PA-28-161，dakota 是六缸定速槳的 PA-28-236，arrow3 是低平尾、自然進氣的 PA-28R-201。使用 tools/build_piper_classics.py、tools/ga_interiors.py 和 tools/check_piper_classics.py。重建與原廠圖號見 models/blender/piper-classics.md。
- 驗收必須包含螺旋槳旋轉加變距、登機門掃過翼根、行李門上掀、前輪轉向與收放、主輪對翼面和艙門、全動平尾與反伺服片的組合。Arrow III 主輪外側可從翼下看見，切勿補上整片封板。

### Piper PA-28 三型第二輪 · v528

- Warrior II 的前輪角度用後期連桿規格。Dakota 和 Arrow III 為變距槳，Arrow III 才有收輪機構。依 2A13 檢查左右差動副翼、方向舵、全動平尾和反伺服配平片。更改罩蓋外形時要對齊斜向鉸鏈，機外與內裝以各型截面為準。
- 新增固定內件時要檢查實際匯出網格對機殼和風擋的間隙。活動件掃描不會檢出固定件穿出機腹、肩帶被縫線蓋住等問題。重建與檢查工具、來源及示意範圍見 models/blender/piper-classics.md。

## Cessna CitationJet 四型 · v530–532

- CJ1、CJ2、CJ3、CJ4 依序使用 `cj1`、`cj2`、`cj3`、`cj4`。請保留 `citationcj3` 和 `citationcj4` 給 Gen3。相同 ICAO 代碼不能用來合併不同世代的網址。圖鑑目前收錄 265 型，其中 263 型機體、2 型概念示意。
- 外部與雙艙的實機來源、重建流程和動作驗收見 [CitationJet](models/blender/citation-classics.md)。檢查舵面、拖臂銷和輪艙、右後出口、艙門窗和登機梯。CJ1／CJ2 的推力衰減板與 CJ4 的地面擾流板分別處理。保留 CJ2 右座圓錶、CJ4 非對稱客艙窗與左右各一具 FMS 鍵盤。
- 新增型號時以 `tools/flight_poses.cjs` 匯出姿態，再執行 `tools/scan_flight_motion.py` 和 `tools/check_citation_classics.py`。靜止時已接觸的鉸接件也要逐對核對名稱，勿將所有初始接觸一律略過。

## Citation X、X+ 與 C909 客改貨（本機 v533–536）

本機圖鑑 268 型，含 266 型機體和兩個概念示意，均有 3D。Model 750 的早期無小翼版和加長版分列 c750、c750p。ARJ21-700 P2F 與 C909 客改貨共用 c909f 一個條目，獨立於客機。來源、構型差異、重建和驗收指令見 [三型製作紀錄](models/blender/c750-c909f.md)。檢查最終量化網格的面積、全長、接地與動態干涉，保留既有型號的輸出精度。主貨艙入口用 `viewer.html?model=c909f&interior=8`，須核對門板、控制按鈕和機外狀態。

## v537 反推門支撐與驗收

- 反推除了測穿模，還要檢查懸空。從短艙沿固定側梁、軸座、活動接耳追到門板，兩側皆需銜接。從正側與後斜視角看收妥、中段及全開。滑動套筒檢查導軌，螺旋槳反槳檢查槳轂，不能一律改為桶式門。
- tools/reverser_mounts.py 在 export_model 完成各型短艙縮放後裝配。用 Blender 背景執行 tools/check_reverser_mounts.py，預設對 40 型的支撐及門板按 1% 抽樣，可在 -- 後指定機型。-- --screen 是全庫距離初篩，結果須依結構判讀。重建須同步 JSON、Blender 及含動畫 GLB。

## 民用機三組共 23 型（2026-12-30 22:55，v539）

圖鑑本機 291 型，289 型機體與 2 型概念示意，缺模 0。通勤、公務與特殊用途 8 型、經典支線 8 型、客改貨 7 型。規格、基底和來源見 `tools/civil539.json`。重建與驗收見 [逐型清單](docs/civil539.md)。修改後須同步外觀、內裝、Blender 與 GLB，另查 P.180 槳盤對襟翼、ERJ 輪艙門對輪胎及貨機主艙門內外連動。

## 直升機座艙與機外連動（v555）

28 型已具週期變距連動。v555 的 24 型另有槳距行程顯示，選配、資料與重建步驟見 [docs/deck555.md](docs/deck555.md)。改動旋翼控制時先檢查主軸轉向、各葉方位、總距端點限幅和腳蹬的平移或轉軸。只為可收放輪架加入收輪手柄。座艙 Blender 與 GLB 需一併匯出近景鏡頭。先重建座艙，再以 Blender 執行 `tools/sync_cyclic550.py -- <機型 ID>` 取得座艙姿態並更新機外 Blender、GLB，最後回讀鏡位及鉸鏈。旋翼專測可用 `node tools/check_rotor_interiors.cjs <Three.js 路徑> --rotor-only`。

## 民用機 A／B／C 30 型 · v556

本機圖鑑 321 型均有 3D，含 319 型實機與 2 型受限的概念示意。新增範圍在 `tools/catalog556.py` 的 IDS，選型、手冊、照片、可用圖面及近似處見 [逐型紀錄](docs/civil556.md)。維持家族各機型的尺寸、發動機、艙門與座艙配置，不能只複製同系列的網格。對缺圖的次型保持來源註記。

- 機外與內裝各有獨立的 JSON、Blender 與 GLB。先做系列建模，再做 `tools/detail556.py` 與三組接觸修正，重建步驟見 [Blender 說明](models/blender/README.md)。可用 `tools/build_silhouettes.py --only` 指定新機型，保留其他剪影。
- 修改任一關節或幾何後，用當前檢視器的 `--transport-sweep` 重建姿態，先檢查機翼前緣與引擎罩的互鎖、襟翼對支架／整流罩、起落架對艙門、艙罩對門框、腳蹬對前座，再測駕駛艙的拖曳與機外連動。旋翼機另查週期變距，自轉旋翼機單獨查旋翼頭及推進槳。以 `tools/verify_civil556.py --report` 核對匯出、索引及最終掃描。
- 反推斗須檢查固定支座至活動軸銷的連接、合攏接縫、左右安裝方向以及反推與襟翼的獨立中途位置。初代 737 用 `tools/check_jt8d_target.cjs` 和 `tools/check_jt8d_clearance.py` 複核。重建協和號與 Falcon 反推斗時須同步補回軸承，見 [反推支點重建](models/blender/README.md#後期-jt8d-與其他反推斗支點)。

## v557 反推機構與可攜動畫

- A318、A330（含兩款 P2F、兩款 neo）、BelugaXL 與 An-148／158／178 涵蓋 11 型。重建須以發動機選項區分反推方式。本站 A330-300P2F 採 CF6-80E1，A330-200P2F 採 Trent 700，勿互換短艙。見 [逐型依據](docs/reverse557.md) 及 [重建步驟](models/blender/README.md#v557-反推機構)。
- 反推連桿的 `fixedEnd` 以站內座標表示固定端，`linearTravel` 讓滑套平移與阻流門角度分開。匯出時對齊 Blender 首格，保留原門軸的實際取樣角度。用 `tools/check_reversers557.cjs` 逐格比較 GLB 與網頁，再用 `tools/refine_reversers557.py --clearance` 檢查相鄰網格。閉合時要從斜後方看尾環接縫及固定樑外側。

## v558 反推內構

- A330-800／900 的 Trent 7000 及 An-178 的 D-436-148FM 由 v556 原檔執行 `tools/refine_reversers557.py -- --v558 --export`，涵蓋 v557 機構與 v558 內構。請依 [重建步驟](models/blender/README.md#v558-反推內構) 同步三種格式。使用 `tools/check_nacelle558.py` 比對新增網格、父節點與作動筒行程，另做動畫與鄰件檢查。
- 凹形剖面須沿輪廓三角化。固定筒和活塞桿分開，檢查全伸仍有咬合量。FM 展品兩側格柵有別，避免套回均勻整圈或以機身中線鏡射。公開資料未確認裝機細節與門片數，[逐機來源及示意範圍](docs/reverse558.md) 需一併維護。

## v559 反推機構複查

- 以 [逐型查核表](docs/reverse559.csv) 及 [查核說明](docs/reverse559.md) 對應 321 型。本批 100 型以 d78b0d63 為基底，用 `tools/reverse559.py` 產生站內模型、Blender 和 GLB。先檢查機型指定的裝機發動機再選反推型式。Fokker 70／100 與 ERJ 135／140／145 使用上下門，A320P2F 使用 CFM56-5B 四扇樞軸門。近似尺寸與重建步驟見 `models/blender/README.md`。
- 反推複查須包含滑套、內部阻流門、連桿、固定件與相鄰襟縫翼、引擎維修罩。保留非反推部件和貼圖。剖視鏡頭應選中實際反推引擎，尤其 A380 只有兩具內側發動機。

## v560 EMB-203 左側引擎控制台

- `tools/ipanema560.py` 也由民用工作機產生器呼叫。黑色球頭的手動油門使用 `power`，黃色螺旋槳控制桿使用 `pitch` 示範槳距，紅桿為座艙內的 `mixture` 後拉量。刪除母型的反槳及 TO/GA 時要明確保留手動油門設定。
- [本機近觀](http://localhost:8000/viewer.html?model=emb203&interior=4) 可拖三桿。機外與機內的匯出都要讀同一份 `flight_poses.cjs` 輸出。重建、查證與限制見 `models/blender/README.md`。

### 反推與反槳複查 v561–562

- [逐型紀錄和重建順序](docs/reverse561.md)與 [106 型清單](docs/reverse561.csv)。噴射反推先以 `tools/reverse561.cjs` 讀網站的實際動作矩陣，再驗證銷軸孔、連桿、受氣面與相鄰活動件。改曲面後要複查全開和中間位置。
- 反槳和順槳用 `tools/beta562.py` 與 `tools/check_beta562.py` 比對葉片弦線、旋向、槳根、相鄰葉片和三格式軌道。已寫入模型的反槳樞軸不可再由前端重複建立。ATR 72 的窗帶重建在 `tools/atr_skin562.py`。示意角度不得視為實機操作或維修設定。


### 尾置引擎反推與外部 Blender 校時（v563–564）

- 727 六款採用 JT8D 固定格柵與內部雙擋流門，中央裝置安裝方向與左右相差 90°。717 BR715 保留上下樞軸門，作動筒用 tether 和 rigidAt 由兩端分別固定，活塞與套筒不伸縮變形。修改時保持網站、Blender、GLB 端點與時間一致，另測噴口開閉。
- Blender 烘焙動畫時先扣掉 GLB 此段的首個時間，再加場景起始格，避免重複計入第 1 格。禁止直接平移全部關鍵格。使用 tools/align_frames564.py 的 --confirm 重掃外部模型，普通稀疏與非等長軌道保留。七型反推驗證、校時重建、參考來源及限制見 [docs/jet563.md](docs/jet563.md)。

### v566 全機隊繪製與回歸驗收

- 站內 v2 預設在同一可選部位與鉸鏈內按塗色、貼圖、UV、透明裁切與滑移行程合併不透明分件。玻璃與引擎螺旋須保留獨立排序及顯示。已設定 rigidBatches 的混色批次保留逐頂點顏色，單色免配置額外色彩緩衝。需要逐件辨識時可明確設為 false。A350-1000 的兩支主輪架仍依靠原分件順序，改成明確 truckHardware 標記前不得合併。
- 執行 `node tools/check_viewer_batches.cjs <Three.js r128 路徑>` 比對 b4085cb0 與工作區檢視器，使用相同的當前模型。確認各機型沒有增加網格與幾何緩衝位元組，逐件核對三角面、法線、UV、色彩、選取部位、可見性與多姿態矩陣。另跑 check_takeoff、check_flight_motion 與 check_thrust，避免漏掉起飛才會重掛的輪組。
- `python tools/bench_viewer.py a321n an225 --baseline b4085cb0 --runs 1` 產生只供本機使用的桌機、手機、平板視窗對照。可另以 a35k b743 搭配 `--channel gear` 驗收。比較相同視角的繪製呼叫與幀間隔。合併後視錐裁切以整組為單位，局部畫面提交的三角面可略增，須另以全模型檢查確認細節一致。視窗模擬不可當成手機真機 FPS。

### Cloudflare Pages 與模型存檔（v566）

- main 只追蹤網站執行用的模型 JSON、貼圖、說明與獨立駕駛艙 models/glb/a359-cockpit.glb。其餘 .blend、.glb 保留本機原路徑，以不可覆寫的 model-assets-v版本 標籤另行存檔。禁止將所有匯出檔重新強制加入 main。首次分流為 model-assets-v565，對應 0a4c8315。舊下載路徑由 _redirects 指向該版 GitHub 原始檔。
- 新環境需編輯或檢查 Blender / GLB 時先依 _redirects 第一行取得標籤，git fetch origin tag <標籤> 後執行 python tools/model_archive.py restore（只補缺檔）和 check。已有舊檔時先確認版本，不可直接覆蓋使用者修改。
- 完成每輪建模仍須同步產生並驗收三種格式。有離線檔更新時執行 python tools/model_archive.py snapshot model-assets-v新版本（產生本機標籤及 _redirects），取得推送授權後先推送對應的 refs/tags/model-assets-v新版本 並確認遠端 SHA，再將 _redirects 與網頁更新一同推送到 main。純前端變動不用重建標籤。詳見 README.md。

### 3D 模型發布必做清單（v567，適用每次新增與修改）

- 使用者批准 PUSH 時，負責發布的代理須主動同步本批 Blender、GLB 與網站模型，無須使用者另行提醒。Git 不會自動包含被忽略的二進位檔。未批准前保留本機與預覽，不自動對外發布。禁止只推 main 就宣稱模型已全部同步。
- 建模前核對 _redirects 首行與本機標籤，檢查工作檔是否有前批未發布修改。逐型核對機外與內艙的實際檔名（例如 a321n 對應 a321neo.blend 和 a321neo.glb）。只改機外不用重寫未動的內艙。幾何或動作有變就同步實際 .blend、.glb、網站 JSON，另驗證尺寸、左右方向、可動件與動畫，外形有變再重製縮圖及剪影。A320 家族的 Sharklet 須由側視確認向機尾後掠，分別檢查各次型號的機鼻站位。
- 每批發布前跑 python tools/model_archive.py check 和 python tools/model_archive.py audit。audit 逐檔比對 Git 物件內容，首輪提示差異時逐項覆核。缺檔、非本批變動或格式未配對先查明，不能讓 snapshot 一起帶走。純網頁修改且沒有模型差異時沿用原標籤。
- 確認差異後用 snapshot 產生全新版本標籤，再跑 check、audit，兩者都須通過。先推該標籤，用 git ls-remote origin refs/tags/<標籤> 對照本機 SHA，再推包含 _redirects 的 main。檢查暫存清單不得混入離線二進位檔，唯一常駐例外是 models/glb/a359-cockpit.glb。不要強推、移動舊標籤或改寫歷史。驗證 Cloudflare 部署、正式站模型版本與對應檔案下載，將提交、標籤、測試結果分別寫入 Progress.md。

### 每次新增與編輯的效能驗收（v573）

- 任何會改變網站內容、資料、模型或操作的更新，都主動檢查 PC、手機與平板。選擇受影響的功能，用相同內容、視角、畫面尺寸與操作對照修改前後的首幀、互動延遲、幀間隔 P95、50 ms 以上長幀。3D 額外核對繪製次數、三角面及完整行程，手機 PWA 檢查觸控與捲動。只改文件時核對無執行影響。
- 偵測可重現卡頓時，自行定位載入、主執行緒、版面更新或 GPU 瓶頸，先修正再以相同條件複測。保留模型細節與可動部位，不以關閉動畫規避。進度日誌記錄量測結果與未測範圍，視窗模擬和實機測試分開說明。只使用 Codex 內建預覽與背景檢查，不操作使用者桌面。
