# 全機隊操縱方向與行程檢查 · v508

比較基準為 v507 的 5cdc72b。共 210 型，183 型固定翼、27 型旋翼機。表中 163 型有機型相關的動作修正，各欄數目彼此重疊。另有全機隊共用的腳蹬操作與適用儀表顯示調整。

## 驗收方式

- 以駕駛員面向機頭為準。從機尾觀察時，右滾為右副翼上、左副翼下。抬頭時主升降舵上偏，向右偏航時方向舵後緣右偏。可參閱 [NASA 操縱面示例](https://www.grc.nasa.gov/WWW/K-12/BGA/Mike/airplane_parts_act.htm) 及 [FAA 飛行操縱與配平說明](https://www.faa.gov/sites/faa.gov/files/08_phak_ch6.pdf#page=11)。
- 機鼻 +X、上方 +Y、右舷 +Z。舊模型的鉸鏈軸與正負角約定不同，檢視器按模型主舵面決定輸入方向，再套用原有非對稱行程。維持協和號升降副翼混控、PC-12 PRO 腳蹬連動及固定翼配平片與可調水平尾翼的區別。旋翼機保留獨立的總距與循環變距邏輯。
- 在專案根目錄執行下列測試。Three.js 使用與檢視器同版的 r128，傳入絕對路徑或相對於 tools 的路徑。座艙測試使用 check_interior_sightlines.py 產生的命中紀錄。

```text
node tools/check_flight_motion.cjs <three.js>
node tools/check_cockpit_drag.cjs <three.js> <sightlines.log>
node tools/check_thrust.cjs
```

- 機外測試使用檢視器的行程函式與模型頂點，涵蓋 2,878 個通道、13,870 組關節（含執行時產生的關節）。對機構作中間點、極限、回正及有限值檢查，另有 7,583 項方向、聯動及可見性等斷言。包含放襟翼一半與全放時相對於下垂中性的滾轉方向、446 組風扇整流罩和 150 組平移反推套筒。旋轉件另檢查軸與轉速資料。
- 座艙測試涵蓋 3,109 個互動目標，包含 526 個腳蹬關節。推力與反推有 369 組測試。內建瀏覽器抽查 A350-900 機尾的正負滿舵與 PC-24 左座入口。
- 本輪修正網站播放端，不改原始模型及獨立匯出檔。測試沒有逐面計算所有組合的碰撞，也沒有逐架驗證原廠的最大角度、液壓時序或空速限制。兩型概念示意維持原限制。前輪轉向手輪數量和機型判定沿用 v507。

## 逐架變更

| 機型 | 部位 |
|---|---|
| Airbus A220-100 | 副翼、方向舵 |
| Airbus A220-300 | 副翼、方向舵 |
| Airbus A318 | 副翼、方向舵 |
| Airbus A319 | 副翼、方向舵 |
| Airbus A319neo | 副翼、方向舵 |
| Airbus A320 | 副翼、方向舵 |
| Airbus A320neo | 副翼、方向舵 |
| Airbus A321 | 副翼、方向舵 |
| Airbus A321neo | 副翼、方向舵 |
| Airbus A321XLR | 副翼、方向舵 |
| Airbus A330-200 | 副翼、升降舵、方向舵 |
| Airbus A330-300 | 副翼、升降舵、方向舵 |
| Airbus A330-800 | 副翼、升降舵、方向舵 |
| Airbus A330-900 | 副翼、升降舵、方向舵 |
| Airbus A340-300 | 副翼、升降舵、方向舵 |
| Airbus A340-600 | 副翼、升降舵、方向舵 |
| Airbus A350-1000 | 副翼、升降舵、方向舵 |
| Airbus A350-900 | 副翼、升降舵、方向舵 |
| Airbus A380 | 副翼、升降舵、方向舵 |
| Airbus ACJ TwoTwenty | 副翼、方向舵 |
| Airbus Beluga | 副翼、升降舵、方向舵 |
| Airbus BelugaXL | 副翼、升降舵、方向舵 |
| Aircraft Industries L 410 NG | 副翼、方向舵 |
| Alexander Schleicher AS 33 Me | 副翼、操縱桿／駕駛盤 |
| Alexander Schleicher ASK 21 B | 副翼、操縱桿／駕駛盤 |
| Antonov An-10 Ukraina | 副翼、俯仰配平、方向配平 |
| Antonov An-12 | 副翼、俯仰配平、方向配平 |
| Antonov An-124 Ruslan | 副翼 |
| Antonov An-132D | 副翼、俯仰配平、方向配平、操縱桿／駕駛盤 |
| Antonov An-14 Pchelka | 俯仰配平 |
| Antonov An-140 | 副翼、滾轉配平、單側擾流板 |
| Antonov An-148 | 副翼 |
| Antonov An-158 | 副翼 |
| Antonov An-178 | 副翼 |
| Antonov An-2 | 方向舵、俯仰配平、方向配平 |
| Antonov An-22 Antei | 副翼 |
| Antonov An-225 Mriya | 升降舵、方向舵、機輪滾動 |
| Antonov An-24 | 副翼、俯仰配平、方向配平 |
| Antonov An-26 | 副翼、俯仰配平、方向配平、操縱桿／駕駛盤 |
| Antonov An-28 | 方向舵、俯仰配平、方向配平 |
| Antonov An-30 | 副翼、俯仰配平、方向配平、操縱桿／駕駛盤 |
| Antonov An-32 | 副翼、俯仰配平、方向配平、操縱桿／駕駛盤 |
| Antonov An-38 | 方向舵、俯仰配平、方向配平 |
| Antonov An-70 | 副翼 |
| Antonov An-71 | 副翼、操縱桿／駕駛盤 |
| Antonov An-72 | 副翼、操縱桿／駕駛盤、後艙滑軌端點 |
| Antonov An-74 | 副翼、操縱桿／駕駛盤、後艙滑軌端點 |
| Antonov An-8 | 副翼、俯仰配平、方向配平 |
| ATR 42 | 升降舵、俯仰配平、方向配平 |
| ATR 72-600 | 升降舵、俯仰配平、方向配平 |
| ATR 72-600F | 升降舵、俯仰配平、方向配平 |
| BAe 146 | 副翼、升降舵、方向舵 |
| Beechcraft Baron G58 | 副翼、俯仰配平、方向配平 |
| Beechcraft Bonanza G36 | 副翼、俯仰配平 |
| Beechcraft Denali | 俯仰配平、方向配平 |
| Beechcraft King Air 260 | 副翼、俯仰配平、方向配平 |
| Beechcraft King Air 360 | 副翼、俯仰配平、方向配平 |
| Beechcraft King Air 360ER | 副翼、俯仰配平、方向配平 |
| Boeing 707-320 | 副翼、升降舵、方向舵 |
| Boeing 717 | 副翼、升降舵、方向舵 |
| Boeing 727-200 | 副翼、升降舵、方向舵 |
| Boeing 737 MAX 10 | 副翼、升降舵、方向舵 |
| Boeing 737 MAX 7 | 副翼、升降舵、方向舵 |
| Boeing 737 MAX 8 | 副翼、升降舵、方向舵 |
| Boeing 737 MAX 9 | 副翼、升降舵、方向舵 |
| Boeing 737-600 | 副翼、升降舵、方向舵 |
| Boeing 737-700 | 副翼、升降舵、方向舵 |
| Boeing 737-800 | 副翼、升降舵、方向舵 |
| Boeing 737-900 | 副翼、升降舵、方向舵 |
| Boeing 747-400 | 副翼、升降舵、方向舵 |
| Boeing 747-400 Dreamlifter | 副翼、升降舵、方向舵 |
| Boeing 747-8 | 副翼、升降舵、方向舵 |
| Boeing 757-200 | 副翼、升降舵、方向舵 |
| Boeing 757-300 | 副翼、升降舵、方向舵 |
| Boeing 767-200 | 副翼、升降舵、方向舵 |
| Boeing 767-300 | 副翼、升降舵、方向舵 |
| Boeing 767-300F | 副翼、升降舵、方向舵 |
| Boeing 767-400 | 副翼、升降舵、方向舵 |
| Boeing 777 Freighter | 副翼、升降舵、方向舵 |
| Boeing 777-200 | 副翼、升降舵、方向舵 |
| Boeing 777-300 | 副翼、升降舵、方向舵 |
| Boeing 777-9 | 副翼、升降舵、方向舵 |
| Boeing 787-10 | 副翼、升降舵、方向舵 |
| Boeing 787-8 | 副翼、升降舵、方向舵 |
| Boeing 787-9 | 副翼、升降舵、方向舵 |
| Bombardier Challenger 3500 | 副翼、升降舵、方向舵 |
| Bombardier Challenger 650 | 副翼、升降舵、方向舵 |
| Bombardier CRJ700 | 副翼、升降舵、方向舵 |
| Bombardier CRJ900 | 副翼、升降舵、方向舵 |
| Bombardier Dash 8 Q400 | 副翼、升降舵、方向舵 |
| Bombardier Global 5500 | 副翼、升降舵、方向舵 |
| Bombardier Global 6500 | 副翼、升降舵、方向舵 |
| Bombardier Global 7500 | 副翼、升降舵、方向舵 |
| Bombardier Global 8000 | 副翼、升降舵、方向舵 |
| Cessna 408 SkyCourier | 俯仰配平、方向配平、滾轉配平 |
| Cessna Citation | 副翼 |
| Cessna Citation Latitude | 副翼 |
| Cessna Citation Longitude | 副翼 |
| Cessna Citation XLS Gen2 | 副翼 |
| Cirrus Vision Jet G3 | 副翼 |
| COMAC C909 (ARJ21) | 副翼、升降舵、方向舵 |
| COMAC C919 | 副翼、升降舵、方向舵 |
| COMAC C929 | 副翼、升降舵、方向舵 |
| COMAC C939 | 副翼、升降舵、方向舵 |
| CubCrafters Carbon Cub SS | 俯仰配平 |
| CubCrafters XCub / NXCub | 俯仰配平 |
| Daher Kodiak 100 Series III | 副翼、俯仰配平 |
| Daher TBM 910 | 副翼、俯仰配平、方向配平 |
| Daher TBM 960 | 副翼、俯仰配平、方向配平 |
| Dassault Falcon 10X | 升降舵、俯仰配平 |
| Dassault Falcon 2000LXS | 副翼、升降舵、俯仰配平 |
| Dassault Falcon 6X | 升降舵、俯仰配平 |
| Dassault Falcon 8X | 副翼、升降舵、俯仰配平 |
| Dassault Falcon 900LX | 副翼、升降舵、俯仰配平 |
| De Havilland Canada DHC-6 Twin Otter Series 400 | 俯仰配平、方向配平 |
| Diamond DA42-VI | 副翼、俯仰配平、方向配平 |
| Diamond DA50 RG | 副翼 |
| Diamond DA62 | 副翼、俯仰配平、方向配平 |
| Embraer 170 | 副翼、升降舵、方向舵 |
| Embraer 190 | 副翼、升降舵、方向舵 |
| Embraer E175 | 副翼、升降舵、方向舵 |
| Embraer E190-E2 | 副翼、升降舵、方向舵 |
| Embraer E195-E2 | 副翼、升降舵、方向舵 |
| Embraer Phenom 100EX | 副翼、升降舵、方向配平 |
| Embraer Phenom 300EV | 副翼、升降舵、俯仰配平、滾轉輔助擾流板 |
| Embraer Praetor 500E | 副翼、升降舵、俯仰配平 |
| Embraer Praetor 600E | 副翼、升降舵、俯仰配平 |
| Extra NG | 俯仰配平 |
| Gulfstream G400 | 副翼、升降舵、方向舵 |
| Gulfstream G500 | 副翼、升降舵、方向舵 |
| Gulfstream G600 | 副翼、升降舵、方向舵 |
| Gulfstream G700 | 副翼、升降舵、方向舵 |
| Gulfstream G800 | 副翼、升降舵、方向舵 |
| HondaJet Elite II | 副翼、升降舵、俯仰配平、方向配平、滾轉配平 |
| ICON A5 | 副翼、俯仰配平 |
| Lockheed C-5A Galaxy | 方向舵 |
| Lockheed C-5B Galaxy | 方向舵 |
| Lockheed C-5C Galaxy | 方向舵 |
| Lockheed C-5M Super Galaxy | 方向舵 |
| McDonnell Douglas DC-10-30 | 副翼、升降舵、方向舵 |
| McDonnell Douglas DC-9-30 | 副翼、升降舵、方向舵 |
| McDonnell Douglas MD-11 | 副翼、升降舵、方向舵 |
| McDonnell Douglas MD-82 | 副翼、升降舵、方向舵 |
| Pilatus PC-12 PRO | 方向配平 |
| Pilatus PC-24 | 副翼、方向配平、滾轉配平、滾轉輔助擾流板 |
| Piper Archer DX | 俯仰配平 |
| Piper Archer LX | 俯仰配平 |
| Piper M350 | 副翼、俯仰配平 |
| Piper M500 | 副翼、俯仰配平 |
| Piper M700 Fury | 副翼、俯仰配平、方向配平 |
| Piper PA-28 | 俯仰配平 |
| Piper Pilot 100i | 副翼、俯仰配平 |
| Piper Seminole | 副翼、俯仰配平、方向配平 |
| Pipistrel Explorer | 副翼 |
| Schempp-Hirth Arcus | 副翼、操縱桿／駕駛盤 |
| Schempp-Hirth Ventus 3 | 副翼、操縱桿／駕駛盤 |
| Schleicher ASK 21 | 副翼、操縱桿／駕駛盤 |
| Sling 2 | 副翼 |
| Tecnam P-Mentor | 俯仰配平 |
| Tecnam P2006T NG | 副翼、俯仰配平、方向配平 |
| Tecnam P2010 | 俯仰配平 |
| Tecnam P2012 STOL | 俯仰配平、方向配平 |
| Tecnam P2012 Traveller | 俯仰配平、方向配平 |

## 本輪沒有個別方向或行程修正的 47 型

Airbus H125、Airbus H130、Airbus H135、Airbus H140、Airbus H145、Airbus H160、Airbus H175、Airbus H215、Airbus H225、Aérospatiale / BAC Concorde、Bell 407GXi、Bell 429、Bell 505 Jet Ranger X、Bell 525 Relentless、Cessna 172 Skyhawk、Cessna 182 Skylane、Cessna Caravan、Cessna Citation CJ3 Gen3、Cessna Citation CJ4 Gen3、Cessna Citation M2 Gen3、Cessna Grand Caravan EX、Cessna Turbo Skylane、Cessna Turbo Stationair HD、Cirrus SR20 G7+、Cirrus SR22 G7+、Cirrus SR22T G7+、Daher Kodiak 900、Diamond DA20 Series、Diamond DA40 Series、Leonardo AW09、Leonardo AW109 Trekker、Leonardo AW119Kx、Leonardo AW139、Leonardo AW169、Leonardo AW189、MD Helicopters MD 500E、MD Helicopters MD 530F、Pipistrel Velis Electro、Robinson R22 Beta II、Robinson R44 Cadet、Robinson R44 Raven II、Robinson R66 NxG、Sikorsky S-92A+、Sling TSi、Subaru Bell 412EPX、Van's Aircraft RV-10、Van's Aircraft RV-14 / 14A。
