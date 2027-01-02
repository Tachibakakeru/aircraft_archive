# 動力系統檢查 v578

[321 型分項紀錄](power578.csv)　[本機檢視](http://localhost:8000/models_src/power578/index.html)

## 檢視器和離線動畫

- 317 型具 675 組動力轉子，另 4 型為無動力滑翔機。321 型包含兩型示意模型。312 型具 1,112 組開罩或維修蓋樞軸，208 型具 6,062 組反推或反槳樞軸。樞軸包含連桿等從動件。
- 啟動時檢查罩蓋目前位置。282 型先前只將目標設為關閉，轉子會在關妥前轉動。修正使用共用地面展示邏輯，並保留摺翼、旋翼及入口限制。這項互鎖是展示設計，不表示實機具同款自動保護。
- 51 型離線角度曲線每幀跨越半圈，GLB 四元數選擇較短旋轉方向後產生來回跳動。依原始加減速曲線和各自展示轉速重設角行程。沒有用實機額定轉速在低幀率下硬播。18 型重設旋向，4 型同時校時，共改 65 對外部模型。保留網格、材質、其他動畫及座艙來源。模型中數值代表展示用轉速。
- 從機尾向前看，以下選用的低壓風扇應逆時針，機頭正視為順時針。方向依技術資料，實拍輔助辨認引擎配置及安裝位置。靜態照片或螺旋塗裝不足以證實運轉方向。未據此推斷其他子型，也沒有更改葉型。

| 模型選用的動力 | 站內機型 | 技術依據 |
|---|---|---|
| Trent 700 | A330-200、-300、-200P2F、BelugaXL | [EASA E.042 第 6 頁](https://www.easa.europa.eu/sites/default/files/dfu/EASA%20E%20042%20TCDS%20issue%2007.pdf#page=6) 與 [既有型別選擇](reverse557.md)。-300P2F 模型為 CF6，未套用 |
| Trent 7000 | A330-800、-900 | [EASA E.036 p.11](https://www.easa.europa.eu/sites/default/files/dfu/TCDS_E_036_issue_24.pdf#page=11) |
| Trent 500 | A340-500、-600 | [EASA E.060](https://www.easa.europa.eu/sites/default/files/dfu/EASA%20E%20060%20TCDS%20issue%2005_final.pdf) 確認系列，旋向取自 [A340-500/600 訓練文件副本](https://pdfcoffee.com/a340-56rr71-80b121feb2013-pdf-free.html) |
| Trent XWB | A350-900、-1000 | [EASA E.111 p.6](https://www.easa.europa.eu/sites/default/files/dfu/EASA%20E111%20TCDS%20issue%2012_Trent%20XWB.pdf#page=6) |
| Trent 900 | A380 | [EASA E.012 p.8](https://www.easa.europa.eu/en/downloads/7779/en#page=8)，四發同向，僅內側兩發反推 |
| RB211-535 | 757-200、-300 | [Boeing 機場規劃資料](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/757_Rev_H.pdf#page=13) 確認動力選項，旋向用 [757 系統課程副本](https://id.scribd.com/document/483867449/B757-Systems-Course)。採站內 RB211 構型，未推及 PW2000 |
| AE3007A / C | ERJ 135、140、145、Citation X、X+ | [巴西 ANAC EM-9608 p.2](https://sistemas.anac.gov.br/certificacao/produtos/Espec/EM-9608-09i.pdf#page=2)、[FAA TE6CH 轉錄](https://openairdocs.org/tcds/TE6CH) 的 Fan shaft rotation (ALF) |

## 重建及限制

用 v577 網站與 model-assets-v576 的離線來源，在專案根目錄執行 Blender 背景模式 `-b --python-exit-code 1 -P tools/power578.py`。產物位於 `models_src/power578/<id>/`。重開 Blender 比對時間、旋向、轉速標記與 GLB 取樣後，同名 .blend、.glb、.json 分別安裝到 models/blender、models/glb、models。不要在已調整的來源上重複套用。發布前另走模型封存與查核流程。

- 將本機 Three.js r128 路徑作為首個參數，各執行 node tools/check_power578.cjs、check_takeoff.cjs、check_flight_motion.cjs。包含啟動、開關罩、反推、回收與自轉旋翼例外。Calidus 上旋翼只在示範時預旋，並非手動油門直驅。反推操作以原有 30、60、120 Hz 測試核對降轉、解鎖及收回。
- Blender 背景執行 tools/screen_power578.py。旋轉總成包含子件，測關罩時 0、9、23、47、71 度，以及停轉時 0、25、50、75、100% 開度。以模型基準姿態做三角網格抽樣，不是所有部件任意組合的連續碰撞證明。舊 check_engine_access.py 依賴 Powerplant 字首，無法辨識 An-10 的 Reducer、Flange、Oil line，不能當作缺件證據。
- 逐型 CSV 整合既有圖鑑規格與來源索引。共用介面和離線時間軸錯誤由實際位置與相鄰幀查出。照片不一定是同一架次或客改貨後的照片，部分使用同系列參照。沒有逐一取得全庫的原廠維修手冊。尚未證實的商務機旋向（例如 PW617F1-E 和 PW307D）不直接套用其他子型資料。

- 執行 `python tools/check_glb578.py`，比對全部 675 條動力轉子 GLB 四元數的最短弧方向與網站轉軸，結果沒有反向增量。
