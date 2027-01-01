# 天空檔案 SKY ARCHIVE

## 模型原始檔與網站部署

網站使用 321 型的 JSON，獨立 A350 駕駛艙另讀取 `models/glb/a359-cockpit.glb`。從 v566 起，其他 Blender 和 GLB 檔案在本機仍沿用原路徑，分開保存在 [模型標籤](https://github.com/Tachibakakeru/aircraft_archive/tags)。首次分流使用 [model-assets-v565](https://github.com/Tachibakakeru/aircraft_archive/tree/model-assets-v565/models)，目前版本見 `_redirects` 首行。若只需要網站，可使用 `git clone --depth 1 --single-branch`。歷史版本未改寫，完整 clone 仍會下載歷史大檔。

需要建模時，先取得對應標籤。以下以首次分流為例，後續請換成當前標籤。

```sh
git fetch origin tag model-assets-v565
python tools/model_archive.py restore
python tools/model_archive.py check
```

restore 僅補缺檔，check 檢查下載對照表與 main 的追蹤範圍。發布模型前執行 `python tools/model_archive.py audit`，會逐檔比對本機與標籤的內容，新增、修改或缺檔都會回報差異並以非零狀態結束。核對後建立新快照，再跑 check 與 audit，確認通過後才依序發布標籤和 main。已存在的舊檔請先自行備份及比對版本，避免覆蓋工作中模型。舊工作區第一次拉取分流版本前應先備份尚未提交的建模變更。

更新離線模型後，確認全部檔案與匯出結果，選未使用的版本標籤執行 `python tools/model_archive.py snapshot model-assets-vNNN`。這會在獨立索引建立本機存檔並更新精確下載路徑，不會自動推送。先推送該標籤，再提交 `_redirects` 及網站變更。不可移動已發布標籤。達到 [Pages 靜態轉址上限](https://developers.cloudflare.com/pages/configuration/redirects/) 前須另行規劃下載路徑。

互動式航空資料庫（Cloudflare Pages 靜態網站＋PWA，正式站
[aircraft-archive.pages.dev](https://aircraft-archive.pages.dev)，`main` 推送後自動部署）。

目前收錄：**184 個機型**（50 個有 3D 模型）、**85,587 座機場**、
**594 家航空公司**、**84 則航空小知識**。介面支援繁中／English／日本語與深淺色主題。

## 頁面

| 頁面 | 內容 |
|---|---|
| `index.html` | 首頁「出境大廳」：翻頁時鐘、今日出發翻牌看板、機長廣播、航線動畫、我的登機證夾 |
| `fleet.html` → `viewer.html?model=<id>` | 機型列表 → 3D 檢視器（部位解說、規格、標註點、時段場景、起飛示範） |
| `compare.html`／`versus.html`／`variants.html` | 機型比較、Boeing 對 Airbus、機型家族對照 |
| `airports.html` | 全球機場搜尋、跑道、衛星圖、METAR/TAF 即時天氣、收藏與登機證式比較 |
| `airlines.html` | 航空公司（呼號、樞紐、航線、Logo、收藏與比較） |
| `distance.html` | 機場距離計算 |
| `knowledge.html` | 航空小知識（轉盤、四類場景、圖說與授權） |
| `editor.html` | 資料編輯器（`/api/verify` 驗證、`/api/gh-save` 寫回 GitHub） |

本機預覽：`python server.py`（no-cache）後開 `http://localhost:8000`。
改動資源時同步更新引用的 `?v=N` 與 `sw.js` 的快取名稱。協作規則見 `AGENTS.md`，進度見 `Progress.md`。

## 專案結構（主要部分）

```
aircraft-archive/
├── *.html               各頁面（見上表）
├── css/                 sky.css 全站樣式、各頁樣式
├── js/                  home.js、transition.js、viewer.js（Three.js r128）等
├── functions/api/       Cloudflare Pages Functions：verify、gh-save、metar
├── data/
│   ├── fleet.json       機隊索引（列表頁卡片內容）
│   ├── <id>.json        各機型的部位文案（名稱/概述/規格/冷知識）
│   ├── airports.json    機場搜尋索引
│   ├── countries.json   國家代碼 → 名稱
│   └── details/         依國家分桶的機場明細＋跑道（airports.html 用）
├── models/
│   └── <id>.json        各機型幾何資料（convert_fr24.py 產出）
├── assets/
│   └── thumb_<id>.png   列表頁側視縮圖（make_thumb.py 產出）
└── tools/
    ├── convert_fr24.py  模型轉換器（glTF 1.0 → 部位分類 JSON）
    ├── build_airports.py 機場資料匯入（OurAirports → data/airports.json 等）
    └── make_thumb.py    縮圖產生器
```


## 編輯資料（站台密碼保護）

機型、機場、航空公司、航空小知識都可在站內編輯。進入編輯會要求輸入**站台編輯密碼**：

- 密碼由 Cloudflare Pages Function `functions/api/verify.js` 在伺服器端驗證，前端不保存密碼或其雜湊。
- 發布由 `functions/api/gh-save.js` 代為寫入 GitHub（Token 存在 Cloudflare 環境變數，不進前端），commit 後 Cloudflare Pages 自動重新部署。
- 編輯中的草稿存在瀏覽器 `localStorage`，按「儲存本機」才寫入；讀取時以伺服器主資料為底，逐筆套用本機覆寫。
- 後備方式：瀏覽器內設定自己的 GitHub Token（見下方「GitHub 直接更新」），或匯出 JSON 手動覆蓋 `data/` 後推送。
- 密碼、Token 不寫入程式碼、文件或 `Progress.md`。

## 模型壓縮格式（v2）

`convert_fr24.py` 輸出的模型 JSON 採壓縮格式（`meta.format = 2`）：

- **頂點去重**：合併位置與 UV 相同的重複頂點（fr24 模型常有 80–90% 冗餘）
- **位置量化**：float32 座標 → uint16（每部位獨立的偏移＋尺度反量化），
  誤差約 0.6 mm，肉眼不可辨
- **材質合併**：同色／同貼圖的 primitive 合併為單一 mesh，減少陣列數量
- **貼圖重編碼**：縮至最長邊 1024px、JPEG 品質 80（需要 Pillow）

整體效果：全 39 型模型由約 68 MB 壓縮至約 17 MB（-75%）。
檢視器 `viewer.js` 同時支援 v2 與舊版 v1 格式，自動判斷。

> 貼圖壓縮需要 Pillow：`pip install pillow --break-system-packages`
> 未安裝時會跳過貼圖壓縮，幾何壓縮仍照常運作。

## 批次處理全部機型

```bash
# 轉換 fr24 倉庫內所有模型
for f in fr24-3d-models/models/*.glb; do
  id=$(basename $f .glb)
  python3 tools/convert_fr24.py "$f" "models/${id}.json"
done

# 為所有模型產生縮圖
for f in models/*.json; do
  id=$(basename $f .json)
  python3 tools/make_thumb.py "$f" "assets/thumb_${id}.png"
done
```

轉換時加 `--views` 參數會額外輸出三視圖 PNG 供目視檢查分類。

## 新增機型 SOP

以新增 A380（id: `a380`）為例：

```bash
# 1. 取得模型（glTF 1.0 binary）
git clone --depth 1 https://github.com/Flightradar24/fr24-3d-models.git

# 2. 轉換 + 自動部位分類（同時輸出三視圖驗證 PNG）
python3 tools/convert_fr24.py fr24-3d-models/models/a380.glb models/a380.json

# 3. 目視檢查三視圖中各部位顏色是否正確
#    （橘=引擎 藍=主翼 琥珀=垂直尾翼 綠=水平尾翼 紫=起落架）
#    分類錯誤時調整 convert_fr24.py 的 NAME_RULES 或 classify() 閾值後重跑

# 4. 產生列表縮圖
python3 tools/make_thumb.py models/a380.json assets/thumb_a380.png

# 5. 撰寫部位文案 data/a380.json（複製 data/a320.json 修改）
#    partOrder 只列該機型實際存在的部位

# 6. 在 data/fleet.json 的 aircraft 陣列加入一筆索引
```

轉換器的部位分類採三層策略，依序：
1. **節點名稱關鍵字**（如 `EngineL`、`rudder`、`slat3`）
2. **父節點繼承**（引擎子零件自動歸引擎）
3. **材質名稱與幾何特徵推斷**（包圍盒位置、展幅、高度）

不同機型的建模結構差異很大，第 3 步的三視圖驗證務必執行。

## 部署（Cloudflare Pages）

1. 將本資料夾推上 GitHub repo
2. Cloudflare Dashboard → Workers & Pages → Create → Pages → 連結該 repo
3. Build settings 全部留空（純靜態，無建置步驟），Deploy
4. 在 Custom domains 綁定你的網域（DNS 已在 Cloudflare 代管會自動配置）

模型 JSON 較大（737 約 4.3 MB），Cloudflare 會自動以 Brotli 壓縮傳輸
（base64 幾何壓縮率約 25%，實際傳輸量小得多）。

> 也可部署至 Render Static Site，但免費方案有休眠冷啟動；
> 純靜態內容建議優先使用 Cloudflare Pages。

## 授權聲明

- 機場即時天氣：METAR／TAF 來自美國國家海洋暨大氣總署 NOAA 的 Aviation Weather Center（aviationweather.gov）公開資料，經 `functions/api/metar.js` 轉接與 5 分鐘快取；為美國政府公開資料，頁面上標註出處。跑道建議僅依風向估算。
- 航線動畫的點陣世界地圖：`data/landmask.json` 由 `assets/earth_daymap.jpg`（NASA Blue Marble，公有領域）以 `tools/build_landmask.py` 產生。
- 機型俯視剪影 `assets/silhouettes/*.png`：由站內各 3D 模型（`models/*.json`）以 `tools/build_silhouettes.py` 投影產生，屬各模型的衍生作品，沿用各模型原本的授權（以各版本實際使用的模型為準）。

- 首頁字體 **Barlow Condensed**（The Barlow Project Authors）與 **IBM Plex Mono**（IBM Corp.）採 **SIL Open Font License 1.1**，僅收錄未修改的拉丁子集 woff2 於 `assets/fonts/`，授權全文見同資料夾的 `OFL-*.txt`。

- 18 型可動版（A220-100／300、A318／319／320、A330-343、A300-600ST、707-320B、717、727-200、747-8I、757-300、DC-9-32、MD-82、DC-10-30、MD-11、Dash 8-402、BAe 146-200）由本專案 Blender 腳本建立，提供網站 JSON、Blender 與 GLB。建模依據與限制見 [模型文件](models/blender/README.md)。舊靜態版及其衍生素材的來源與授權記錄保留如下。
- 外部模型來源之一為 [Flightradar24/fr24-3d-models](https://github.com/Flightradar24/fr24-3d-models)，
  採 **GPL-2.0** 授權。本專案對模型的修改（格式轉換、部位分類）依同授權釋出，
  轉換工具 `tools/convert_fr24.py` 即為修改流程的完整原始碼。
- Boeing 707、717、727-200、McDonnell Douglas DC-10-30 舊靜態版取自
  [FlightGear FGAddon](https://sourceforge.net/p/flightgear/fgaddon/HEAD/tree/trunk/Aircraft/)
  官方機庫（707 為「Lake of Constance Hangar」707，Copyright M.Kraus，GPL-3.0；
  717、727-200、DC-10-30 為 FGAddon 官方機庫，GPL-2.0+）。本專案將原始 AC3D（`.ac`）格式
  轉換為站內部位分件 JSON，共用解析器 `tools/ac3d_lib.py` 與各機型轉換腳本
  `tools/convert_ac3d_*.py` 為完整原始碼；貼圖／識別標誌未沿用來源檔案。
- McDonnell Douglas MD-82、MD-11 舊靜態版取自第三方 FlightGear 社群維護專案
  [Octal450/MD-80](https://github.com/Octal450/MD-80)、
  [Octal450/MD-11](https://github.com/Octal450/MD-11)，皆為 **GPL-2.0** 授權
  （非 FGAddon 官方機庫，逐一確認過授權條款）。
- McDonnell Douglas DC-9-32 舊靜態版取自
  [FGMEMBERS-NONGPL/DC-9-32](https://github.com/FGMEMBERS-NONGPL/DC-9-32)，
  作者 **Lester Boffo**，採 **CC BY-NC-SA 4.0** 授權（非商業使用／具名歸屬／
  以同授權分享）——與其他機型的 GPL 授權不同，本站為非商業性質的興趣資料庫，
  符合此授權範圍；當時轉出的舊版 `models/dc9.json` 依 ShareAlike 條款同樣採
  CC BY-NC-SA 4.0 釋出，若他人取用此舊版 DC-9 模型資料，需比照遵守
  非商業／具名歸屬／同授權分享三項條件，與站上其餘 GPL 授權的機型不同。
- 網站程式碼與文案：自行撰寫。
- 航空小知識的 `assets/knowledge/six-pack-*.jpg` 為 [Meggar 的實機六儀表照片](https://commons.wikimedia.org/wiki/File:Six_flight_instruments.JPG)裁切版本；六張裁圖均依原圖的 [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) 授權分享。`tools/crop_knowledge_instruments.py` 記錄裁切座標；其他知識照片的作者與授權逐張列於 `data/knowledge.json`。
- `assets/knowledge/adf-b17-radio-compass.jpg` 裁自 [Pi3.124 拍攝的 B-17G ADF 儀表實照](https://commons.wikimedia.org/wiki/File:Automatic_Radio_Direction_Finder_R-5_ARN7_indicator.jpg)，依原圖 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 授權分享；裁切位置亦記於 `tools/crop_knowledge_instruments.py`。
- Three.js：MIT License，經 cdnjs 載入。

## GitHub 直接更新（後備方案）

編輯器的「⚙ GitHub」可設定直接 commit 到 repo，省去手動下載覆蓋：

1. **建立 Personal Access Token**（Fine-grained，推薦）
   - 到 https://github.com/settings/tokens?type=beta
   - Repository access 選 Only select repositories → 你的 repo
   - Permissions → Repository permissions → Contents 設為 **Read and write**
   - 產生後複製（只會顯示一次）
2. 在編輯器「⚙ GitHub」填入 owner、repo、branch（通常 main）、
   資料夾（data）、token，可先「測試連線」確認
3. 之後編輯完點「儲存」→ 直接 commit → Cloudflare Pages 自動重新部署

Token 只存在你的瀏覽器 localStorage，不會上傳到別處。未設定時「儲存」
自動退回下載 JSON 的方式。

### 架構可升級性

儲存邏輯集中在 `js/storage.js`，編輯器只呼叫 `Storage.save(id, data)`，
不直接依賴 GitHub。日後若要改用後端伺服器（方案 C）即時儲存，只需在
`storage.js` 新增一個 ServerStorage（`save` 內改為 POST 到你的 API），
編輯器程式碼完全不必更動。

## 新功能：比較、標註點、主題、詳細規格

### 機型比較（compare.html）
首頁「⇄ 比較」進入。可同時選最多 4 架機型並排比較,規格自動對齊分類,
同一列數值不同時以琥珀色標示差異。網址帶 `?ids=a320,b738` 可分享特定組合。

### 3D 標註點（hotspots）
檢視器的機體部位上直接浮現可點擊的標註點,不必只靠側邊面板。
點標註點等同點該部位;「標註點」按鈕可開關。

### 深/淺色主題
所有頁面右上「◐」切換,偏好記於瀏覽器,首次依系統偏好自動選擇。

### 詳細規格（維基風格分類規格表）
每個機型的 data JSON 新增 `specifications` 欄位,以分類（尺寸/重量/性能/
發動機等）組織詳細規格。檢視器「☰ 規格」開啟左側抽屜檢視;編輯器左側
「詳細規格」項可編輯,支援自訂分類與逐項增刪。目前 A220-100/300、A320、
737-800 已填入完整查證規格,其餘機型為骨架待補。

## 多語言（繁中 / English / 日本語）

所有頁面右上「繁中 / EN / 日本語」按鈕循環切換,偏好記於瀏覽器,首次依
瀏覽器語言自動選擇。

- **介面文字**（按鈕、標題、標籤）：三種語言完整翻譯,字典在 `js/i18n.js`。
- **內容文字**（機型解說、規格）：資料欄位支援 `{zh, en, ja}` 物件格式,
  未填的語言自動回退繁中。舊有的純字串格式仍相容(視為繁中)。

### 內容多語言化的資料格式

原本純字串的欄位可改寫為物件即支援多語言,例如部位名稱:

```json
"name": { "zh": "機身", "en": "Fuselage", "ja": "胴体" }
```

未改寫的欄位（仍是字串）會被當作繁中,在任何語言下都正常顯示。因此
可漸進式翻譯——先讓系統上線,再逐台逐欄補英日內容,不必一次到位。

目前 A320（部分部位）與 A320/737-800/A380/A220 的 tagline 已有英日示範,
其餘內容為繁中,切換語言時自動回退顯示。

## 詳細規格（維基機型規格等級）

737-800 已填入維基百科機型規格等級的完整資料（機組員、載客、尺寸、重量、
容量、性能、發動機共 6 類 29 項），可作為其他機型補完的格式範本。

## 機型家族與次型號對照（variants.html）

靜態參考頁，整理天空檔案 44 個條目所屬的機型家族與完整次型號系譜
（如 737NG 家族的 -600/-700/-800/-900），標出本站收錄哪一型、以及
ICAO/IATA 代號。內容為手動整理的參考資料，非資料驅動；家族說明目前
僅繁中，頁面外框（導覽/語言/主題）維持三語。

## 機場與跑道（airports.html）

獨立於機型頁面之外的第二個頂層介面，從首頁 `index.html` 或任一頁面的
「🏠 首頁」連結進入，不巢狀在機隊列表底下。

資料來源：[OurAirports](https://ourairports.com/data/)（Public Domain，
`davidmegginson/ourairports-data` 每日更新的鏡像）。**全量匯入**，不篩選
機型或代號——OurAirports 收錄的所有機場與跑道（含已關閉、無代號的小型
跑道）全數保留（移除 129 筆 `[Duplicate]` 重複資料後），目前共 **85,587 座機場**。

```
data/
├── airports.json           全量搜尋索引（僅列表需要的欄位，~11 MB）
├── countries.json          國家代碼 → 名稱
└── details/<ISO國碼>.json  依國家分桶的機場明細（座標/標高/行政區碼）
                             ＋跑道清單，點開機場才整批載入該國一次
```

搜尋索引刻意省略座標/標高/跑道等「detail-only」欄位以控制常駐 payload，
這些欄位與跑道清單合併進 `details/<國碼>.json`，開啟任一機場時才連座標
帶跑道一次抓齊，同國其他機場沿用快取不必重抓。

**衛星影像**：機場詳情面板顯示以機場座標為中心、3×3 圖磚拼接的空拍圖，
圖源為 [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9)
公開圖磚服務（免金鑰，供合理使用；非本專案附屬服務，若圖磚服務調整
政策或流量受限，畫面會單純顯示載入失敗，不影響其餘功能）。縮放級別
依機場類別（大型機場拉遠以涵蓋完整跑道群，小型機場拉近）。

重新匯入最新資料：

```bash
curl -sSL https://davidmegginson.github.io/ourairports-data/airports.csv -o /tmp/airports.csv
curl -sSL https://davidmegginson.github.io/ourairports-data/runways.csv -o /tmp/runways.csv
curl -sSL https://davidmegginson.github.io/ourairports-data/countries.csv -o /tmp/countries.csv
python3 tools/build_airports.py /tmp/airports.csv /tmp/runways.csv /tmp/countries.csv .
```

單一國家最大的明細檔案（美國，32,569 座機場含小型/已關閉）約 6.8 MB，
其餘多在數百 KB 以內，點開機場時才依國家整批載入，不影響列表頁初始
載入速度；但美國等大國第一次點開機場時的載入會明顯慢一些，屬於全量
匯入的既知取捨。
規格分類鍵目前以繁中共用（尺寸/重量/性能等），數值支援多語言物件。
# 協和號 Blender 試作模型

協和號另有 SKY ARCHIVE 原創教學試作：`models/blender/concorde.blend` 為可編修來源，`models/concorde.json` 為站內 v2 幾何。重建方式、12 組鉸鏈與目前精度限制見 [模型製作說明](models/blender/README.md)。未使用外部成品網格、航空公司 Logo 或未知授權紋理；形體依公開尺寸近似建立，尚非精密 CAD 或飛行模擬器。

# Dreamlifter Blender 試作模型

Boeing 747-400 LCF Dreamlifter 為 SKY ARCHIVE 原創試作（`models/blender/dreamlifter.blend` → `models/dreamlifter.json`）：依公開尺寸建立，並對照波音官方照片與公開三視圖修正外型（v2，2026-11-15），80 組鉸鏈可分別操作三段式襟翼、前緣克魯格襟翼、擾流板、副翼、升降舵、方向舵、18 輪起落架與擺尾貨艙門。未使用外部網格、Logo 或紋理；重建方式與已知限制見 [模型製作說明](models/blender/README.md)。

- **Antonov An-225** 的新版機模、貼圖與鉸鏈取自 Lee Elliott、Herbert Wagner 等人製作的 [FlightGear An-225](https://github.com/FGMEMBERS/AN-225/tree/57bd3c2c9b3e5b47e96c18fe7e1a9cc73c9719a4)。上游附 GPL v2 授權檔，動畫 XML 標示 GPL v3 或更新版本。本站改作、重建方法及差異記錄於 [模型來源說明](models/blender/README.md)。

ATR 72-600 的機身與貼圖衍生自 FlightGear ATR72（GPL v3）。Blender、GLB 與站內模型均保留該授權。作者、原始版本、實機參考及重建方式見 [模型說明](models/blender/README.md#atr-72-600-客機外部模型) 與 [授權全文](models/blender/COPYING-ATR72.txt)。
