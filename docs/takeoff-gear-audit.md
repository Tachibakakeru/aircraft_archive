# 3D 起飛示範、輪架與風扇錐核對表

2026-12-22 · v289 · 210 型中 67 型有模型。65 型提供起飛示範，ASK 21 和直升機不播放。下表依已匯出的分件、材質和轉軸盤點，並列出可對照的實機照片。只有靜態貼圖的型號不代表風扇能轉。

- 23 型具備收放、機輪及引擎或螺旋槳轉軸。其餘 42 型仍以既有固定輪組或機體下緣作為支承基準。「缺輪軸」包含未建輪組、僅有外殼或門片，以及與機身合併的幾何，不代表實機沒有輪架。這些機型不能模擬獨立輪架俯仰。
- 起飛示範以機鼻方向為前。輪組接地時先抵消機身仰角，離地後才轉入懸垂姿態。相對機身縱軸的示意角為 A330neo 後軸低 14°、A350-900 前軸低 9°、A350-1000 後軸略低 4°、協和號前軸低 8°，Dreamlifter 翼下與機腹分別後軸低 45°、7°。方向比對下列照片，角度非工廠調校值。收輪前平順銜接既有收納軌跡，未模擬實機鎖定、油壓或所有載荷變化。僅 A330neo 的輪架俯仰有原生鉸鏈，其餘新增俯仰用於網站起飛示範。
- C-5M 保留水平轉向收納，An-225 有多組獨立輪對，未比照一般雙軸輪架。737 MAX 10 用原半槓桿行程。單軸左右雙輪沒有可前後傾斜的第二軸。
- 12 型加入 24 個轉子標記。同一款引擎可能有不同圖案，缺少清楚正面依據的保留原樣。旋轉標記可協助地勤察覺轉動，不能據此推斷防鳥擊效力或進入引擎危險區。見 [AeroSavvy 旋轉標記整理](https://aerosavvy.com/aircraft-engine-spirals/)。
- 以 Three.js r128 執行 `node tools/check_takeoff.cjs <three.min.js 的絕對路徑>`，驗證網站實際解碼、鉸鏈與接地。機體下緣近似值只作靜態示意。動態模型另看 [Blender 重建與檢測](../models/blender/README.md)。

## 實機對照

- [Airbus A330 起落架說明](https://www.aircraft.airbus.com/sites/default/files/2025-12/AC_A330_20251201.pdf#page=151)、[A330neo 後輪架](../assets/reference/a338/gear.jpg)、[Trent 7000](../assets/reference/a339/engine.jpg)、[A350-1000](../assets/reference/a35k/gear.jpg)。
- [LEAP-1B](https://commons.wikimedia.org/wiki/File:CFMI_LEAP-1B_on_a_TUI_Airways_Boeing_737_MAX_8_%28G-TUMH%29_at_Bristol_Airport,_July_2024.jpg)、[LEAP-1A](https://commons.wikimedia.org/wiki/File:CFM_International_LEAP_engine_on_a_2023_Airbus_A320neo_operated_by_EasyJet.jpg)、[Trent XWB](https://commons.wikimedia.org/wiki/File:Airbus_A350_A7-ALD_Rolls-Royce_Trent_XWB.jpg)、[LEAP-1C](https://commons.wikimedia.org/wiki/File:LEAP-1C_%28tight_crop%29.png)、[C-5M](https://commons.wikimedia.org/wiki/File:Lockheed_C-5M_Engines.jpg)、[D-18T](https://commons.wikimedia.org/wiki/File:D-18T_-_Antonov_An-225.JPG)。
- [Dreamlifter](https://commons.wikimedia.org/wiki/File:Boeing_Dreamlifter_Landing.jpg)、[A350-900](https://commons.wikimedia.org/wiki/File:Singapore_Airlines_A350-941_%289V-SML%29_on_approach.jpg)、[協和號左側](https://commons.wikimedia.org/wiki/File:Concorde_G-BOAB_on_final_approach_LBA_%288113907889%29.jpg)、[協和號右側](https://commons.wikimedia.org/wiki/File:G-BOAB_1_B.Ae-Aerospatiale_Concorde_102_British_Airways_MAN_13SEP98.jpg)、[協和號伸縮支柱](https://www.heritageconcorde.com/mainlandinggear)。

## 逐型結果

| 機型 | 起飛示範與輪架 | 風扇錐或動力 |
|---|---|---|
| [ATR 42](../viewer.html?model=atr42) | 缺輪軸 | 不適用 |
| [ATR 72-600F](../viewer.html?model=atr72f) | 單軸 | 不適用 |
| [ATR 72-600](../viewer.html?model=atr72) | 單軸 | 不適用 |
| [Airbus A220-100](../viewer.html?model=cs100) | 缺輪軸 | 靜態，未確認標記 |
| [Airbus A220-300](../viewer.html?model=cs300) | 缺輪軸 | 靜態，未確認標記 |
| [Airbus A318](../viewer.html?model=a318) | 缺輪軸 | 已有圖樣貼圖，靜態 |
| [Airbus A319](../viewer.html?model=a319) | 缺輪軸 | 已有圖樣貼圖，靜態 |
| [Airbus A319neo](../viewer.html?model=a319n) | 單軸 | 白色逗點 × 2 |
| [Airbus A320](../viewer.html?model=a320) | 缺輪軸 | 已有圖樣貼圖，靜態 |
| [Airbus A320neo](../viewer.html?model=a320n) | 單軸 | 白色逗點 × 2 |
| [Airbus A321XLR](../viewer.html?model=a321xlr) | 單軸 | 白色逗點 × 2 |
| [Airbus A321](../viewer.html?model=a321) | 單軸 | 已有圖樣貼圖，有轉軸 |
| [Airbus A321neo](../viewer.html?model=a321n) | 單軸 | 白色逗點 × 2 |
| [Airbus A330-200](../viewer.html?model=a332) | 缺輪軸 | 靜態，未確認標記 |
| [Airbus A330-300](../viewer.html?model=a333) | 缺輪軸 | 靜態，未確認標記 |
| [Airbus A330-800](../viewer.html?model=a338) | 後軸低 | 白色螺旋 × 2 |
| [Airbus A330-900](../viewer.html?model=a339) | 後軸低 | 白色螺旋 × 2 |
| [Airbus A340-300](../viewer.html?model=a343) | 缺輪軸 | 已有圖樣貼圖，靜態 |
| [Airbus A340-600](../viewer.html?model=a346) | 缺輪軸 | 已有圖樣貼圖，靜態 |
| [Airbus A350-1000](../viewer.html?model=a35k) | 後軸略低 | 金色螺旋 × 2 |
| [Airbus A350-900](../viewer.html?model=a359) | 前軸低 | 已有圖樣貼圖，有轉軸 |
| [Airbus A380](../viewer.html?model=a380) | 缺輪軸 | 靜態，未確認標記 |
| [Airbus Beluga](../viewer.html?model=beluga) | 缺輪軸 | 靜態，未確認標記 |
| [Antonov An-225 Mriya](../viewer.html?model=an225) | 獨立輪對 | 比照無明顯標記實拍 |
| [Aérospatiale / BAC Concorde](../viewer.html?model=concorde) | 前軸低、支柱伸縮 | Olympus 渦噴 |
| [BAe 146](../viewer.html?model=bae146) | 缺輪軸 | 靜態，未確認標記 |
| [Boeing 707-320](../viewer.html?model=b707) | 固定輪組 | 靜態，未確認標記 |
| [Boeing 717](../viewer.html?model=b717) | 固定輪組 | 靜態，未確認標記 |
| [Boeing 727-200](../viewer.html?model=b727) | 固定輪組 | 靜態，未確認標記 |
| [Boeing 737 MAX 10](../viewer.html?model=b3xm) | 半槓桿伸長 | 白色逗點 × 2 |
| [Boeing 737 MAX 7](../viewer.html?model=b37m) | 單軸 | 白色逗點 × 2 |
| [Boeing 737 MAX 8](../viewer.html?model=b38m) | 單軸 | 白色逗點 × 2 |
| [Boeing 737 MAX 9](../viewer.html?model=b39m) | 單軸 | 白色逗點 × 2 |
| [Boeing 737-600](../viewer.html?model=b736) | 缺輪軸 | 靜態，未確認標記 |
| [Boeing 737-700](../viewer.html?model=b737) | 缺輪軸 | 靜態，未確認標記 |
| [Boeing 737-800](../viewer.html?model=b738) | 缺輪軸 | 靜態，未確認標記 |
| [Boeing 737-900](../viewer.html?model=b739) | 缺輪軸 | 靜態，未確認標記 |
| [Boeing 747-400 Dreamlifter](../viewer.html?model=dreamlifter) | 翼下與機腹分開 | 未確認，保留原樣 |
| [Boeing 747-400](../viewer.html?model=b744) | 缺輪軸 | 靜態，未確認標記 |
| [Boeing 747-8](../viewer.html?model=b748) | 缺輪軸 | 靜態，未確認標記 |
| [Boeing 757-200](../viewer.html?model=b752) | 缺輪軸 | 靜態，未確認標記 |
| [Boeing 757-300](../viewer.html?model=b753) | 缺輪軸 | 靜態，未確認標記 |
| [Boeing 767-200](../viewer.html?model=b762) | 缺輪軸 | 靜態，未確認標記 |
| [Boeing 767-300](../viewer.html?model=b763) | 缺輪軸 | 靜態，未確認標記 |
| [Boeing 767-400](../viewer.html?model=b764) | 缺輪軸 | 靜態，未確認標記 |
| [Boeing 777-200](../viewer.html?model=b772) | 缺輪軸 | 靜態，未確認標記 |
| [Boeing 777-300](../viewer.html?model=b773) | 缺輪軸 | 靜態，未確認標記 |
| [Boeing 787-8](../viewer.html?model=b788) | 缺輪軸 | 已有圖樣貼圖，靜態 |
| [Boeing 787-9](../viewer.html?model=b789) | 缺輪軸 | 已有圖樣貼圖，靜態 |
| [Bombardier CRJ700](../viewer.html?model=crj700) | 缺輪軸 | 靜態，未確認標記 |
| [Bombardier CRJ900](../viewer.html?model=crj900) | 缺輪軸 | 靜態，未確認標記 |
| [Bombardier Dash 8 Q400](../viewer.html?model=q400) | 缺輪軸 | 不適用 |
| [COMAC C919](../viewer.html?model=c919) | 單軸 | 白色逗點 × 2 |
| [Cessna Citation](../viewer.html?model=citation) | 缺輪軸 | 靜態，未確認標記 |
| [Embraer 170](../viewer.html?model=e170) | 缺輪軸 | 靜態，未確認標記 |
| [Embraer 190](../viewer.html?model=e190) | 缺輪軸 | 靜態，未確認標記 |
| [Embraer E175](../viewer.html?model=e175) | 單軸 | 未確認，保留原樣 |
| [Embraer E190-E2](../viewer.html?model=e190e2) | 單軸 | 未確認，保留原樣 |
| [Embraer E195-E2](../viewer.html?model=e195e2) | 單軸 | 未確認，保留原樣 |
| [Leonardo AW139](../viewer.html?model=heli) | 不適用 | 不適用 |
| [Lockheed C-5M Super Galaxy](../viewer.html?model=c5m) | 輪架水平轉向 | 比照無明顯標記實拍 |
| [McDonnell Douglas DC-10-30](../viewer.html?model=dc10) | 固定輪組 | 靜態，未確認標記 |
| [McDonnell Douglas DC-9-30](../viewer.html?model=dc9) | 固定輪組 | 靜態，未確認標記 |
| [McDonnell Douglas MD-11](../viewer.html?model=md11) | 固定輪組 | 靜態，未確認標記 |
| [McDonnell Douglas MD-82](../viewer.html?model=md80) | 固定輪組 | 靜態，未確認標記 |
| [Piper PA-28](../viewer.html?model=pa28) | 缺輪軸 | 不適用 |
| [Schleicher ASK 21](../viewer.html?model=ask21) | 不適用 | 不適用 |
