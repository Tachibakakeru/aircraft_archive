# v572 前緣增升裝置與滑軌整流罩

基準為 55a06d40 與 model-assets-v571。見 [321 型檢查表](highlift572.csv)，每個改動機型另列原廠或型別資料、照片及技術補充連結。對照照片用於辨認外形，未重製成網站貼圖。檢查表中的鉸鏈數包含機構件，不能當作實機面板數。相鄰子型及改裝型的技術依據有沿用同系列資料，照片也可能只適用於同系列外觀。

## 改動與依據

- F70、F100 依 [FAA F.28 說明](https://www.govinfo.gov/content/pkg/FR-2002-07-25/pdf/02-18624.pdf#page=6) 重建固定前緣，移除活動面、導軌、對應動畫與滑桿，三語同步。後緣襟翼保留。
- A380 依 [Airbus 構型圖](https://www.aircraft.airbus.com/sites/default/files/2025-12/AC_A380_20251201.pdf#page=38) 區分下垂前緣和縫翼，移除左右內段共八根外滑桿。保持原來下垂運動。
- 777 八型及 787 三型每翼新增一片隨縫翼動作的密封克魯格襟翼、鉸鏈、支架與吊架側固定肩部，修短相鄰縫翼。參考 [NASA CR-4746 §2.1.7](https://ntrs.nasa.gov/api/citations/19960052267/downloads/19960052267.pdf#page=69)、[Boeing 777-9 MMEL 提案](https://www.boeing.com/content/dam/boeing/boeingdotcom/commercial/mmel/777_9_FAA_PMMEL_02262026_5Ea.pdf#page=462) 及 [EASA 787-8/-9](https://www.easa.europa.eu/en/downloads/17067/en)。早期 777-200、-200ER、-300 以公開設計角度 35°／31.6° 分內外段，修正靠翼根及吊架的端部。角度是模型軸旋轉量。未將此數據外推至所有 777。787-8/-9 密封片翼展按 23 英吋，-10 沿用該尺寸。777 密封片寬、各型弦長、支架、連動時序及 143° 示意翻轉角依模型空間配合，未取得製造尺寸。
- [737-100/-200](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737_RevA.pdf#page=27) 和 [737 Classic](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737CL_REV_E.pdf) 左右各修一處內側整流罩。以後罩前端為基準調前罩尾段高度與縱向間隙，保留活動後罩行程。前罩接口原先垂直落差約為罩高一成。
- [An-124](https://www.antonov.com/en/history/an-124-ruslan) 14 片與 [DA50 RG](https://www.diamondaircraft.com/en/private-owners/aircraft/da50/tech-specs/) 10 片後罩依各自襟翼下表面修薄，底線不變，固定耳及傳動件保留。整流罩間隙屬網格配合，原廠一般尺寸圖無法給出接縫公差。

## 驗證與重現

1. 用 v571 模型執行 `node tools/highlift_poses572.cjs <three.js> models_src/highlift572/poses`，再用 Blender 背景模式 `-b --python-exit-code 1 -P tools/check_highlift572.py -- before`。共 321 型 8,411 姿態，查單動與聯動，另查共享鉸鏈內的面板和罩體。148 型有 slats 通道，285 型有 flaps，36 型有具名 krueger 鉸鏈。無相應動作的機型做結構盤點。C929、C939 僅概念展示。
2. Blender 執行 `-b --factory-startup --python-exit-code 1 -P tools/refine_highlift572.py`，在 models_src/highlift572/各型號 暫存三種格式。確認成功才分別替換 models、models/blender、models/glb 對應檔案。重跑須使用 v571 原始三檔。若已備份至工作區 old 子目錄可傳入 `-- --from-backup <id> ...`。
3. 把環境變數 STEPS 設成 40，用相同 Node 指令改輸出至 models_src/highlift572/verify，尾端指定下列 21 個 ID。Blender 檢查腳本依次使用 `-- after`、`-- verify`。重測 3,349 姿態，含密封片與反推先後展開。無新增跨組接觸配對，同組 An-124 仍有固定耳接合。原有導軌、作動筒及支架接觸不代表穿模。離散取樣無法保證所有連續姿態。不代表已取得每型維修手冊。
4. 321 型運動回歸 15,352 項，21 型繪製合併與起飛測試。787-8、F70 在 1280×720、390×844、820×1180 的新舊版各一次，本次襟翼操作無 50 ms 以上畫格。390×844 的 P95 分別由 9.8 到 9.1、6.5 到 6.7 ms。內建瀏覽器尺寸模擬，非實機手機。
5. v571 封存 1,285 個轉址，v572 本機預期 42 檔差異。核准後才用專案模型封存流程先送出資產並核對，再更新正式轉址與網站。

## 逐型檔案

每列對應網站、Blender 與 GLB 三份檔案。

- `models/f70.json`、`models/blender/f70.blend`、`models/glb/f70.glb`
- `models/f100.json`、`models/blender/f100.blend`、`models/glb/f100.glb`
- `models/a380.json`、`models/blender/a380.blend`、`models/glb/a380.glb`
- `models/b772.json`、`models/blender/b772.blend`、`models/glb/b772.glb`
- `models/b772er.json`、`models/blender/b772er.blend`、`models/glb/b772er.glb`
- `models/b77l.json`、`models/blender/b77l.blend`、`models/glb/b77l.glb`
- `models/b773.json`、`models/blender/b773.blend`、`models/glb/b773.glb`
- `models/b77w.json`、`models/blender/b77w.blend`、`models/glb/b77w.glb`
- `models/b77f.json`、`models/blender/b77f.blend`、`models/glb/b77f.glb`
- `models/b77wsf.json`、`models/blender/b77wsf.blend`、`models/glb/b77wsf.glb`
- `models/b779.json`、`models/blender/b779.blend`、`models/glb/b779.glb`
- `models/b788.json`、`models/blender/b788.blend`、`models/glb/b788.glb`
- `models/b789.json`、`models/blender/b789.blend`、`models/glb/b789.glb`
- `models/b78x.json`、`models/blender/b78x.blend`、`models/glb/b78x.glb`
- `models/b731.json`、`models/blender/b731.blend`、`models/glb/b731.glb`
- `models/b732.json`、`models/blender/b732.blend`、`models/glb/b732.glb`
- `models/b733.json`、`models/blender/b733.blend`、`models/glb/b733.glb`
- `models/b734.json`、`models/blender/b734.blend`、`models/glb/b734.glb`
- `models/b735.json`、`models/blender/b735.blend`、`models/glb/b735.glb`
- `models/an124.json`、`models/blender/an124.blend`、`models/glb/an124.glb`
- `models/da50.json`、`models/blender/da50.blend`、`models/glb/da50.glb`
