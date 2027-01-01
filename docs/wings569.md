# 主翼與水平尾翼複查 v569

基準為 d63e12eb 與 model-assets-v568。對圖鑑 321 型依站內幾何產生主翼、水平尾翼的俯視和正面投影，檢查左右差異、翼弦向外反增、前緣方向與舵面缺口。旋翼、鴨翼、無尾布局和概念機分開判讀。只對下表 17 型做外形修正，其餘機型未從這輪篩查確認同類錯誤。全機隊篩查不能取代逐型工程圖比對。

## 逐型參考與修正

| 機型 | 模型 | 參考 | 本次調整 |
|---|---|---|---|
| BN-2B Islander | `bn2` | [原廠資料](https://britten-norman.com/britten-norman-products/islander/) · [實機](https://britten-norman.com/app/uploads/2024/10/Aircraft-over-mountains-scaled.jpg) | 主翼外段的前緣改為近直線，保留引擎安裝位置、襟翼及副翼鉸鏈。 |
| Sling High Wing | `slinghw` | [原廠資料](https://slingaircraft.com/wp-content/uploads/2025/10/Sling-HW-Brochure-2025_compressed-.pdf#page=7) · [實機](https://slingaircrafturuguay.com/assets/img/hw-2.jpg) | 水平尾翼外段收窄，前緣略向後掠，重建圓弧端帽。 |
| JMB VL3 Evolution | `vl3` | [原廠資料](https://www.jmbaircraft.com/en/vl3) · [實機](https://persianaviator.com/wp-content/uploads/2022/08/JMB_Brochures-Aircraft_2022_V8_final.pdf#page=23) | 修正水平尾翼向外變寬的輪廓，增加前緣後掠，端帽採較小圓角。 |
| Flight Design F2 | `fdf2` | [原廠資料](https://flightdesignusa.com/wp-content/uploads/2022/11/F2-MM-Rev-00.pdf#page=42) · [實機](https://flightdesign.com/flightdesignf2) | 按維修手冊第 42 頁將平尾全寬調至 3.15 公尺，前緣拉直並重做圓弧翼尖。 |
| Antonov An-28 | `an28` | [原廠資料](https://www.antonov.com/en/history/an-28) · [實機](https://aircrafttotal.nl/assets/images/UR-28768_Antonov_An.28_%287724173412%29.jpg) | 雙垂尾之間的水平尾翼改為向外收窄，保留中央接點與升降舵軸。 |
| Antonov An-38 | `an38` | [原廠資料](https://www.antonov.com/en/history/an-38) · [實機](https://aerotur.aero/storage/app/media/uploaded-files/An-38-5.jpg) | 依 An-38 外形單獨修正平尾前緣，防冰帶跟隨新曲面。 |
| Boeing 777-200 | `b772` | [原廠資料](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/777-200-200ER-300_Rev_E.pdf#page=20) · [實機](https://www.skytamer.com/Boeing_777-200.html) | 縮小平尾內側與升降舵之間的楔形缺口，保留配平和升降舵偏轉所需的間隙。 |
| Boeing 777-200ER | `b772er` | [原廠資料](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/777-200-200ER-300_Rev_E.pdf#page=20) · [實機](https://aeroxplorer.com/viewphoto.php?id=26158) | 縮小平尾內側與升降舵之間的楔形缺口，保留配平和升降舵偏轉所需的間隙。 |
| Boeing 777-200LR | `b77l` | [原廠資料](https://www.boeing.com/resources/boeingdotcom/commercial/airports/acaps/777-200LR-300ER-F_Rev_G.pdf) · [實機](https://www.aerotelegraph.com/airlines/emirates-bekommt-gegenwind-in-mexiko/qj5qmzw) | 縮小平尾內側與升降舵之間的楔形缺口，保留配平和升降舵偏轉所需的間隙。 |
| ATR 42-200 | `atr422` | [42-300 系列參考](https://www.atr-aircraft.com/wp-content/uploads/2020/07/42-300.pdf) · [實機](https://www.airhistory.net/photo/749901/F-WEGA) | 補齊兩側平尾外端過大的三角缺口，避開升降舵平衡角的運動範圍。原型機依實照和早期 42 系列規格估算。 |
| ATR 42-300 | `atr423` | [原廠資料](https://www.atr-aircraft.com/wp-content/uploads/2020/07/42-300.pdf) · [實機](https://www.flugzeug-bild.de/bild/passagierflugzeuge~atr-avions-de-transport-regional~4272/98004/private-cs-dto-atr-atr-42-300-17072016-gva.html) | 補齊兩側平尾外端過大的三角缺口，避開升降舵平衡角的運動範圍。 |
| ATR 42-320 | `atr4232` | [原廠資料](https://www.atr-aircraft.com/wp-content/uploads/2020/07/42-320.pdf) · [實機](https://www.pictaero.com/en/pictures/picture%2C320916) | 補齊兩側平尾外端過大的三角缺口，避開升降舵平衡角的運動範圍。 |
| ATR 42-400 | `atr424` | [EASA 型別資料](https://www.easa.europa.eu/en/downloads/7358/en) · [實機](https://skybrary.aero/aircraft/at44) | 補齊兩側平尾外端過大的三角缺口，避開升降舵平衡角的運動範圍。依型別資料與照片估算。 |
| ATR 42-500 | `atr42` | [原廠資料](https://www.atr-aircraft.com/wp-content/uploads/2020/07/42-500.pdf) · [實機](https://www.metrotvnews.com/read/NP6CLyjr-profil-indonesia-air-transport-pemilik-pesawat-atr-42-500-yang-jatuh-di-bulusaraung) | 補齊兩側平尾外端過大的三角缺口，避開升降舵平衡角的運動範圍。 |
| ATR 42-600 | `atr426` | [原廠資料](https://www.atr-aircraft.com/wp-content/uploads/2020/07/Factsheets_-_ATR_42-600.pdf) · [實機](https://www.atr-aircraft.com/presspost/hac-takes-delivery-of-first-atr-42-600/) | 補齊兩側平尾外端過大的三角缺口，避開升降舵平衡角的運動範圍。 |
| ATR 72-600 | `atr72` | [原廠資料](https://www.atr-aircraft.com/wp-content/uploads/2020/07/Factsheets_-_ATR_72-600.pdf) · [實機](https://www.journal-aviation.com/actualites-industrie-aeronautique/aegean-commande-deux-nouveaux-atr-72-600-a-loccasion-dune-livraison-20251007.html) | 補齊兩側平尾外端過大的三角缺口，避開升降舵平衡角的運動範圍。 |
| ATR 72-600F | `atr72f` | [原廠資料](https://www.atr-aircraft.com/wp-content/uploads/2022/06/ATR_Fiche72-600F-3.pdf) · [實機](https://www.atr-aircraft.com/aircraft-services/aircraft-family/atr-72-600f-freighter/) | 補齊兩側平尾外端過大的三角缺口，避開升降舵平衡角的運動範圍。 |

另參考 [Islander 三視圖](https://aviationsmilitaires.net/media/views/islander_3v.jpg)、[An-28](https://skybrary.aero/sites/default/files/AN28_3D.jpg)、[An-38](https://doc8643.com/static/img/aircraft/3D/AN38.jpg) 與 [ATR 系列型別資料](https://www.easa.europa.eu/en/downloads/7358/en)。照片只供比對，未加進網站。ATR 42-200 原型與 -400 的公開資料缺乏端部剖面，保留展示近似。除有標註的尺寸外，翼型曲面、前緣角度、整流片及動作縫隙是依現有幾何與公開外觀推估，不能當作原廠製造公差。

## 重建與驗收

1. 取用上述基準版本的 17 組 JSON、Blender、GLB，保留本版腳本。在專案根目錄執行 `blender -b --python-exit-code 1 -P tools/refine_wings569.py`。完成的模型有 wings569 標記，不可疊加執行。輸出到 `models_src/wings569/<id>/`。
2. 替換前執行 `blender -b --python-exit-code 1 -P tools/check_wings569.py`，驗證鉸鏈設定、動畫取樣資料、變更網格與動作淨空。驗證後依副檔名將檔案複製到 models、models/blender、models/glb，保留暫存目錄，使用相同檢查指令加 `-- --installed` 檢查安裝後的檔案。縮圖與剪影也依同組 ID 重建。模型大檔按封存流程另行發布。
3. 三種格式共對照 150 組變更網格。777 的平尾配平物件使用局部座標，沿用原始父節點。第一版後緣延伸量 0.034 在升降舵大角度產生碰撞，降至 0.021 後通過。此值為機長正規化至 12 的單位。
4. 針對變更處與相鄰可動面，每組沿行程檢查 101 點，有母鉸鏈時另測負極限、中立、正極限。合計 12,524 個位置，未發現涉及修正區域的交疊。此為離散檢查，未窮舉整架飛機所有關節的任意組合。17 型另通過檢視器分批繪製和起飛示範檢查。
5. 本機內建瀏覽器測試 ATR 42-500、Flight Design F2 升降舵。兩輪各 8 組，新舊版、390×844 與 1280×720 皆無 ≥50 ms 影格。新版手機尺寸 P95 為 ATR 8.6／7.6 ms、F2 12.2／7.7 ms。ATR 每幀多 1 次繪製、1,144 個三角面，F2 繪製次數不變、多 2,896 個三角面。僅模擬尺寸，未測手機硬體。
