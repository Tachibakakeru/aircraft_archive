# SKY ARCHIVE — Claude Code 作業說明

完整專案作業地圖見 `AGENTS.md`；本檔與 `AGENTS.md` 的新增段落保持同步。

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

## 持續紀錄規則（2026-11-14 新增）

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
