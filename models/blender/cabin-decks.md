# 雙層客機、經典客機及區域客機的客艙示例

與 [第一批 40 型](passenger-cabins.md) 共用客艙檢視器。本批增加 19 型，合計 116 排、767 席、101 個視角。主層與上層呈現局部剖段，不推算全機容量。部分資料僅能核對座位表、照片頁的文字說明及機型規格。模型的配色、座距、櫃門斷面及示範行程是近似值，未取得個別飛機的內裝工程圖。參考照片沒有嵌入模型。

## 操作

- `viewer.html?model=a380&cabin=6` 進入上層。視角 1 至 4 依序為走道朝後、朝前、窗邊和餐桌。視角 5 為行李櫃或開放架。A380、747-400、747-8 可切換到 6 和 7 看上層走道、座椅。方向鍵可切換視角，Esc 返回全機。
- 18 型可在視角 5 點選一片實體門板或「開關櫃門」按鍵。行李、隔板、架底及鉸鏈座固定。示範上掀櫃門的實際轉角由模型定義，與各航司實際選配的下翻式行李箱或新款櫃型可有差異。707 採開放式衣帽架。
- 每型主層有一張可收放餐桌及閱讀燈，6 型有示範椅背螢幕。上層為靜態。示範行李櫃與餐桌在 Blender、GLB 時間軸內也可展開。網頁提供點擊、燈光及即時畫面。
- 表中斜線後為上層。舷窗跟隨既有機身網格，雙層依高度篩選。ATR 兩型的外窗位在貼圖內，內窗站距採近似。走道兩端隔簾用來標出示範區，沒有建立跨樓層動線。

| 機型 | ID | 排列 | 排數 | 示意座距（吋） | 取樣重點 | 資料 |
|---|---|---|---:|---:|---|---|
| Airbus A321 | `a321` | 3–3 | 7 | 30 | A321ceo 四門版，取兩組門區之間的客艙。 | [配置](https://www.lufthansa.com/content/dam/lh/documents/discover-lufthansa/lufthansa-fleet/321/202603_A321-200_200.pdf#page=1) · [照片／報導](https://maxingoutmemories.com/short-flights-with-good-views-review-of-lufthansa-a321-200-economy-flights-bud-muc-and-muc-zag/) |
| Airbus A380 | `a380` | 3–4–3 / 2–4–2 | 6 / 6 | 32 / 32 | 主層十座並排，上層取較早期的八座並排經濟艙。 | [配置](https://www.aircraft.airbus.com/sites/default/files/2025-12/AC_A380_20251201.pdf#page=50) · [照片／報導](https://dek-net.com/2018/06/03/singapore-airlines-a380-older-economy-class-review/) |
| Boeing 747-400 | `b744` | 3–4–3 / 2–2 | 7 / 2 | 31 / 64 | 主層經濟艙，較短的上層剖段展示雙人座。 | [配置](https://www.lufthansa.com/content/dam/lh/documents/discover-lufthansa/lufthansa-fleet/74e/seatmap_747-400_67c32p22m.pdf#page=1) · [照片／報導](https://www.solemateadventures.com/lufthansa-747-400-business-class-review-vancouver-frankfurt/) |
| Boeing 747-8 | `b748` | 3–4–3 / 2–2 | 8 / 4 | 31 / 64 | 上層沿駝峰加長展示範圍，座位含側檯及腳凳。 | [配置](https://www.lufthansa.com/xx/de/74h.html) · [照片／報導](https://thepointsguy.com/airline/reviews/lufthansa-748-biz-flight-review) |
| Boeing 757-200 | `b752` | 3–3 | 6 | 31 | 單走道、三人座組、示範椅背螢幕。 | [配置](https://www.delta.com/us/en/aircraft/boeing/757-200) · [照片／報導](https://commons.wikimedia.org/wiki/File%3AUnited_Airlines_B757-200_economy_class.jpg) |
| Boeing 757-300 | `b753` | 3–3 | 6 | 31 | 依加長機身艙門及翼上出口分布改動取樣位置。 | [配置](https://www.delta.com/us/en/aircraft/boeing/757-300) · [照片／報導](https://yourmileagemayvary.com/2024/09/12/our-unexpected-journey-on-deltas-super-long-757-300-aircraft/) |
| McDonnell Douglas DC-9-30 | `dc9` | 2–3 | 5 | 32 | 採五座並排，頭枕附淺色椅巾。照片取同族 32CF 客運配置。 | [配置](https://www.ntsb.gov/investigations/AccidentReports/Reports/AAR9503.pdf#page=48) · [照片／報導](https://commons.wikimedia.org/wiki/File%3ADouglas_DC-9-32CF_Airliner_interior_seats_EASM_4Feb2010_%2814587767481%29.jpg) |
| McDonnell Douglas MD-82 | `md80` | 2–3 | 7 | 31 | 左二右三，窄艙內用較短的櫃門視距。 | [配置](https://en.wikipedia.org/wiki/McDonnell_Douglas_MD-80) · [照片／報導](https://www.flickr.com/photos/perspectivephotography/2933051416/) |
| McDonnell Douglas DC-10-30 | `dc10` | 2–5–2 | 4 | 32 | 選用中央五座改艙配置。編排參考歷史資料，橙色取自紐航圖說。 | [配置](https://northwestairlineshistory.org/aircraft-mcdonnell-douglas-dc10/) · [照片／報導](https://ahs-nz.co.nz/wp-content/uploads/2023/08/AHSNZ-Vol-66-No-1-The-Aero-Historian-Mar-2023.pdf#page=26) |
| McDonnell Douglas MD-11 | `md11` | 3–3–3 | 7 | 31 | 以 KLM 更新後的九座並排配置示意，芬航照片供同族外觀參考。 | [配置](https://www.luchtvaartnieuws.nl/nieuws/categorie/2/airlines/klm-investeert-ruim-honderd-miljoen-in-bestaande-vloot?qt-sidebar_meest_gelezen=0) · [照片／報導](https://commons.wikimedia.org/wiki/File%3AFinnair_MD-11_Economy_cabin.jpg) |
| Bombardier Dash 8 Q400 | `q400` | 2–2 | 4 | 30 | 依機身上緣收弧修正櫃體深度，座距採 Porter 的例子。 | [配置](https://www.flyporter.com/en-us/about-porter/our-fleet/dash-8-400) · [照片／報導](https://commons.wikimedia.org/wiki/File%3AScandinavian_Commuter_Dash_8_Q400_interior.jpg) |
| ATR 42 | `atr42` | 2–2 | 3 | 30 | 採 42-600 四座配置作參考，剖段設在主輪艙後方。 | [配置](https://www.atr-aircraft.com/wp-content/uploads/2022/06/ATR_Fiche42-600-3.pdf#page=2) · [照片／報導](https://commons.wikimedia.org/wiki/File%3AInterior_of_ATR_42-600_for_Amakusa_Airlines_JA01AM.jpg) |
| BAe 146 | `bae146` | 2–3 | 3 | 32 | 採五座並排的 -200 示例，剖段在高翼後方。 | [配置](https://vault.fbi.gov/pacific-southwest-airlines-flight-1771/Pacific%20Southwest%20Airlines%20Flight%201771%20Part%2001%20%28Final%29#page=141) · [照片／報導](https://commons.wikimedia.org/wiki/File%3ABritish_Aerospace_BAe_146-200_inside.jpg) |
| Boeing 707-320 | `b707` | 3–3 | 5 | 34 | 早期開放式行李架、擋邊及椅巾。行李架參照同時代 707-420 影像圖說。 | [配置](https://aircraftinvestigation.info/airplanes/707-320B.html) · [照片／報導](https://www.flickr.com/photos/8348059%40N02/6223624308/) |
| Boeing 717 | `b717` | 2–3 | 5 | 31 | 短程五座並排，採椅背置物架及雙側頭頂櫃。 | [配置](https://www.delta.com/us/en/aircraft/boeing/717) · [照片／報導](https://commons.wikimedia.org/wiki/File%3AInterior_of_a_Delta_Air_Lines_Boeing_717-200_-_01.jpg) |
| Boeing 727-200 | `b727` | 3–3 | 7 | 34 | 長型 727-200 參考，三人座組、椅巾及傳統上掀櫃門。 | [配置](https://aircraftinvestigation.info/airplanes/Boeing_727-200.html) · [照片／報導](https://commons.wikimedia.org/wiki/File%3AInterior_de_un_B727_de_Iran_Aseman_Airlines.JPG) |
| COMAC C909 (ARJ21) | `c909` | 2–3 | 4 | 30 | 單走道五座並排，調整地板避開前貨艙。 | [配置](https://www.aerolopa.com/cz-c27) · [照片／報導](https://commons.wikimedia.org/wiki/File%3A%E5%8D%97%E8%88%AAARJ21%E8%88%B1%E5%86%85.jpg) |
| COMAC C919 | `c919` | 3–3 | 6 | 31 | 單走道六座並排，示範前段客艙及行李櫃。 | [配置](https://www.aerolopa.com/mu-919) · [照片／報導](https://airlinegeeks.com/2023/06/07/trip-report-flying-the-world-s-first-comac-c919/) |
| ATR 72-600 | `atr72` | 2–2 | 4 | 29 | 採 72-600 座距範例，避開機身兩側主輪艙。 | [配置](https://www.atr-aircraft.com/wp-content/uploads/2020/07/Factsheets_-_ATR_72-600.pdf#page=1) · [照片／報導](https://commons.wikimedia.org/wiki/File%3AInterior_ATR_72-600_Passaredo.JPG) |

## 維護及驗收

`tools/cabin_decks.py` 使用公尺記錄站位、機身剖面及地板高度，座距以吋輸入。`tools/passenger_cabins.py` 建立兩層各自的窗框、椅背與行李櫃，固定內裝用 `interior` 標示。既有 40 型的舊欄位仍能讀取。A321 的原始檔名與攜出檔名是 `a321_gear`。

用 `1c4cc0f` 提交的機身作乾淨來源，仿照 [客艙重建步驟](passenger-cabins.md#重建和測試) 設定 `SKY_EQUIPMENT_BASE`。使用 `tools/fit_airlift_equipment.py` 時，在 `--` 後提供上表的 ID。已裝內裝的來源會被拒絕，以免重複疊加。

`tools/check_passenger_cabins.py` 在匯出後讀回 v2、Blender 及 GLB，比對網格、動畫、窗框與椅背、艙內視線及活動件淨空。餐桌與櫃門各取 101 個位置，原有起落架、艙門、襟翼、縫翼等與新內裝各取 17 個位置。`tools/check_takeoff.cjs` 額外用 Three.js 檢查關門與開門的瞄準射線、轉角、中途位置及復位。本輪保留原機身和翼面，未重新建模翼面或重新量測所有外部組件間的間隙。
