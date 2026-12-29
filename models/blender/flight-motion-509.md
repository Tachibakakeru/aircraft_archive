# 飛控動畫與機械間隙檢查 v509

## 範圍

[原有動作方向表](flight-motion.md) 是 v508 網站的基準。v509 依同一份 `js/flight-controls.js` 與檢視器的鉸鏈矩陣重算 Blender 和 GLB。圖鑑原有 210 型，另有 [本機新增的七個民用次型](../../docs/civil-aircraft-coverage.md)。全庫包括兩型概念示意。

- 173 型全機與 13 組獨立內裝需套用方向、配平或聯動更新。其餘原有機型保留既有動畫。檔案更動還包括新增的內裝及局部幾何修整。全機以第 9／23 格測俯仰、39／53 測滾轉、69／83 測方向、99／113 測配平。留意原有地面及引擎動畫可能同時運行。從機尾向前看，右滾時右副翼上、左副翼下。檢查 GLB 的四元數時允許相反號表示同一旋轉。
- 匯出後重新讀入 Blender，GLB 共比對 15,136 個旋轉樣本。內裝由座艙控制軸重建。不需要重匯出的檔案只檢查存在性與結構，沒有逐格重驗所有舊動畫。此處的動作均為展示用近似，沒有飛行性能或維修認證。
- 起飛檢查 217 型，包括 161 組可收放起落架、131 組反推或反槳，另驗 27 型直升機。777-300ER 抬頭改用後輪軸為支點。機外動作檢查包含 2,993 個控制通道、14,579 組關節、8,031 項斷言。66 型全機客艙剖面經 Blender 逐一檢驗，補上先前缺失的 A340-300 剖面。全機剖面與獨立客艙模型的數量不同。

## 幾何修正

- A340-300、A340-600、A380 垂尾根部。L 410 NG 前輪叉與輪組內側。Pilot 100i、Bonanza 方向舵端部。DA20、DA40、Velis Electro 方向舵下緣沿原鉸鏈方向讓位。
- Bonanza、M350、M500 左右升降舵原本在中立位即與配平片重疊。按原翼型重排截面，保留靠近配平片兩端的窄側壁。原有六對網格在修整後的中立及採樣位置皆未再檢出交叉。
- 21 型前輪管線下段改到連桿側，左右轉向時不再掃過活塞。包含 747-400、Dreamlifter、767-200／300／300F／400、C909、CRJ700／900／1000、Challenger 3500／650、G400／500／600／700／800 和 Global 5500／6500／7500／8000。
- 既有 C-5A／B／C／M 的輪艙門接縫、跪姿伸縮管及尾門開啟路徑同步修整。C-5M 專項另測 20 片艙門、101 個機翼位置、46 個收放位置、91 個裝載姿態。
- 原有 35 型作局部幾何修整，另對新增 CRJ1000 的前輪管線做相同處理。本輪沒有新增軍機。

## 接觸紀錄與限制

前後兩次完整掃描原有 210 型。第一次中立位沒有、運動時出現的網格接觸為 496 組。修整後保留 371 組，移除 125 組，沒有增加其他接觸組。新 7 型另有 E195 兩側圓弧導槽和導桿接合。計數單位是不同節點與命名網格對，同一對在不同姿態出現多次只計一次。

217 型機外 40,994 姿態、艙內 15,244 姿態，合計 56,238，候選碰撞對測試 820,135 次。艙內沒有新增的接觸。機外 31 型共 373 組運動時接觸，依部位分類如下。

| 部位 | 組數 | 判讀時應注意 |
|---|---:|---|
| 起落架組件 | 162 | 耳軸、銷、固定套環及伸縮支柱，端點可能位於接頭內 |
| 裝卸開關箱 | 147 | An-124 及 An-225 按鍵按入面板的行程 |
| 致動器及滑軌 | 30 | 套筒、導桿和弧形導槽 |
| 配平接縫 | 20 | 尾翼根部及整流罩接合，包括 Beluga 極限位 |
| 輪轂與扇葉 | 12 | 葉根進入輪轂 |
| 門與鉸臂 | 2 | 臂端穿入門板的安裝點 |

以上是接觸類別，並非逐項完成工程判定。未排除裝配簡化造成的局部交疊。中立位即有接觸的 21,731 組也保留在明細，尚未逐一目視驗證。掃描以實際三角網格及相對變換為準。機外每一方向採樣 10、25、40、50、60、75、90、100%，混合操控另測襟翼與副翼、縫翼、擾流板、起落架，收輪與轉向，配平與升降舵及部分艙門組合。旋轉和座艙另採樣。離散採樣無法排除兩個樣本之間、完全包覆、同一剛體內部或未列的多軸組合。

## 重跑

由專案根目錄執行，Three.js 使用 r128 相容的 CommonJS 檔。範例的模型 ID 可改，整批執行前先確認輸出資料夾。原始外模與艙內輸出都要留可還原的版本。

```powershell
$qa = 'models_src/qa509'
$three = '../models_src/qa309/node_modules/three/build/three.js'
node tools/check_flight_motion.cjs $three
node tools/flight_poses.cjs $three "$qa/poses"
& D:\blender.exe -b --factory-startup --python-exit-code 1 -P tools/scan_flight_motion.py -- $qa
node tools/check_takeoff.cjs $three
& D:\blender.exe -b --factory-startup --python-exit-code 1 -P tools/check_passenger_cabins.py
python tools/report_flight_contacts.py $qa
```

- `tools/sync_flight_motion.py` 是寫入工具。Blender 背景模式加 `-- <qa> [型號...]`。需先有對應的 poses。輸出在 sync 子目錄，供彙整工具讀取。變更鋁殼、鉸鏈或控制定義之後重新產生 poses。
- `tools/fit_flight_clearances.py` 是 v508 到 v509 的幾何遷移，會寫入模型。只對未套用的來源執行，不要對已交付的檔案重複縮放。beforeFit 保存每台遷移前的三個檔案，若有新建模需使用新的工作目錄。A340-300 先修外殼再補座艙。
- 新民航機的建模入口為 `build_airbus_quad.py`、`build_widebody_c909.py` 及 `build_e175_blender.py`。三者使用 Blender 並於 `--` 後傳入單一機型。獨立艙內以 Python 執行 `widebody_interiors.py` 或 `airliner_interiors.py`，再用 Blender 執行 `export_executive_interiors.py`。先保留未裝客艙的 models 目錄，以其上一層作為 SKY_EQUIPMENT_BASE，再用 `fit_airlift_equipment.py` 將樣本艙段裝入全機，最後同步動作、重測。
- 本機 [預覽](http://localhost:8000/models_src/qa509/index.html)、[逐型檢查表](http://localhost:8000/models_src/qa509/coverage.csv) 和 [逐網格接觸明細](http://localhost:8000/models_src/qa509/contacts.csv) 在 Git 忽略的工作區。
