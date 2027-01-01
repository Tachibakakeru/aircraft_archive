# 反推與反槳複查 v561–562

[逐型資料與預覽連結](reverse561.csv) · [本機對照](http://localhost:8000/models_src/reverse561/index.html#atr72) · [變更檔案](reverse561-files.md)

以 [v559 全機隊清單](reverse559.csv) 劃分。321 型中，上一輪改過 100 型噴射機，這次檢查另外 63 型噴射機及 43 型螺旋槳機。113 型未配置反推通道，其中 EMB-203 另以 v560 補手動油門。兩型概念機另列。這是模型通道的盤點，不能據此認定所有實機的選裝配置。

## EMB-203 手動動力控制

[Embraer CIP 203/019 Rev. 05 圖 9-1](https://www.embraer.com/media/0k1c45mc/cip_203-2016_rev_05.pdf#page=230)及 [2018 年 EMB-203 實機照片](https://aviationstore101.com.br/aeronave/aviao-agricola-embraer-ipanema-emb-203-ano-2018-3-100-h-t/)用於核對控制箱、三支桿及標示。進入[左側控制箱](http://localhost:8000/viewer.html?model=emb203&interior=4)可拖黑色油門，切回機外看轉速及加減速。黃色螺旋槳桿透過槳距顯示效果，紅色混合比桿只在座艙示範。未模擬恆速調速器、熄火或真實發動機性能。重建流程見 [Blender 說明](../models/blender/README.md)。

## 噴射反推

- 737-100／200 的連桿眼與 An-71／72／74 的支耳原本以封閉實體套住銷軸。修改內孔及相鄰零件後，五型原先共 76 組接觸紀錄在相同取樣中歸零。數量依網格對去重，排除設計上相連的連桿叉頭。
- 其餘 47 型依現有門片的形狀、旋轉軸和空間配置補受氣面、分片、邊緣或扣件。協和號在全開時上下襯板曾接觸，第二輪收薄尾緣後通過。既有 11 型保留原來的內構，亦重新檢查。
- 新增 5,156 個網格，共 590,080 個三角面。52 型更新網站、Blender 與 GLB，核對位置、父節點、幾何與既有 5,272 條 GLB 動畫軌。未改反推時序。
- 以網站矩陣逐 1% 測反推對機艙固定引擎結構及其他反推件，逐 5% 比對機身、翼、尾翼及相鄰襟翼、縫翼、擾流板、檢修及風扇罩的 21 個獨立位置。63 型複測均無所列非預期接觸。

### 機構依據與限制

[FAA 早期 737 案例](https://www.faa.gov/lessons_learned/transport_airplane/accidents/C-FPWC)、[MD-87 NTSB 動力組調查](https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=pdf&FileName=DCA22MA009-pp-fact-Rel.pdf&ID=15159079#page=5)與 [Concorde 實機引擎圖解](https://www.concordesst.com/02/02engines.html)用於辨識構型。商務機依 Safran 的 [G700／G800](https://www.safran-group.com/products-services/gulfstream-g700-g800-nacelles)、[Global 7500](https://www.safran-group.com/products-services/global-7500-nacelles)、[Global 5500／6500](https://www.safran-group.com/products-services/bombardier-global-55006500-thrust-reversers)、[Falcon 7X／8X](https://www.safran-group.com/products-services/falcon-f7xf8x-nacelles-and-duct) 與 [Citation Longitude](https://www.safran-group.com/news/cessna-citation-longitude-takes-flight-safran-nacelles-thrust-reversers-2016-10-17) 資料區分外觀及構型。

表內原廠資料、照片及同系列參考的證據範圍不同。沒有可量測圖面的支耳厚度、分片、螺栓數量和襯板曲率採展示比例。727 中央引擎的導流細節與 717 的 BR715 內部作動仍待精確圖面，保留原行程。

## 反槳及順槳

- 43 型共 386 片槳葉，量取各片網格展長約 75% 處的弦線。24 型修改，19 型保留。ATR 72、ATR 72 貨機、An-132 將原來只在瀏覽器生成的 36 組反槳軸一起寫入三格式。L-410 兩型調整葉片手性。An-70 保留前後對轉並檢查軸向間隔。
- 六葉 ATR 五型第二輪收窄槳根突出部分以消除干涉。ATR 72 重建客艙窗帶重複共面的三角面並保留 UV，ATR 72 貨機修正兩條反向面。從左右兩側比對新舊版本。
- 從全反槳經中立到順槳取 101 個位置核對槳葉間距，每個槳盤另取 11 個槳距位置及每葉間隔內 6 個方位，比對地面、引擎、機翼與機身。43 型複測均無所列非預期接觸。24 型核對 523 條動畫軌、146,063 個取樣，並檢查其他動畫未變。
- [ATR 槳距說明](https://www.atr-aircraft.com/about-us/turboprop/aviation-glossary/blade-pitch/)與 [BEA 報告第 22 頁](https://bea.aero/fileadmin/user_upload/9y-c140505.en_22_03_22.pdf#page=22)用於 568F 六葉槳的 −14°／78.5° 參考值。英國 CAA 的 [Dash 8-200](https://www.caa.co.uk/Documents/Download/3934/ca692457-336e-4190-840e-cd26cf498935/3278#page=15) 和 [Q400](https://www.caa.co.uk/Documents/Download/3934/ca692457-336e-4190-840e-cd26cf498935/3941#page=30) 分別供 −18.5°／77.5° 和 −19°／84.5° 參考。以上為全反槳／順槳的順序。
- [EASA R408](https://www.easa.europa.eu/sites/default/files/dfu/EASA-TCDS-P.002_Dowty_R_408_series_propellers-03-05032008.pdf#page=4)、[Dowty An-132D](https://www.dowty.com/news/the-antonov-an-132d-takes-off-with-dowty-propellers-r408-propeller-systems)、[Antonov An-70](https://www.antonov.com/en/article/an-70-25-rokiv-z-dnya-pershogo-polotu)、[EASA L-410](https://www.easa.europa.eu/en/downloads/7473/en#page=28)以及 [Hartzell 159 的 C208](https://intaerotechamt.com/Props/159.pdf#page=510)、[P-750](https://intaerotechamt.com/Props/159.pdf#page=1186)和 [PA-46-500TP](https://intaerotechamt.com/Props/159.pdf#page=1248)資料供核對構型及裝機差異。不同槳型、量測半徑、安裝及限位不可互推。尤其是 An-132、早期 Dash 8 及部分通航機，表中角度是模型行程，不能用於維修或飛行。
- 所有碰撞結果均限於指定零件、取樣點及展示姿態，未驗證全部連續狀態或全部機型的每一種選裝。預覽剖面只影響觀看，不修改模型。

## 重建

使用獨立工作副本，保留本輪工具，將待重建的 76 型三格式來源取自 `59c57136`。可改在 `models_src/reverse561/original/` 放入該版同名 JSON、BLEND、GLB 檔案，三種副檔名放同一層。已改過的檔案不可拿來當原稿。`models_src/` 是本機工作區，正式網站不依賴其中的檔案。

```powershell
$b = 'D:/blender.exe'
$three = (Resolve-Path 'models_src/qa309/node_modules/three/build/three.js').Path # Three r128
node tools/reverse561.cjs $three
& $b -b -t 2 --factory-startup --python-exit-code 1 -P tools/check_reverse561.py --
& $b -b -t 2 --factory-startup --python-exit-code 1 -P tools/reverse561.py -- --export
& $b -b -t 2 --factory-startup --python-exit-code 1 -P tools/verify_reverse561.py -- --install
node tools/reverse561.cjs $three
& $b -b -t 2 --factory-startup --python-exit-code 1 -P tools/check_reverse561.py --
& $b -b -t 2 --factory-startup --python-exit-code 1 -P tools/beta562.py -- --export
& $b -b -t 2 --factory-startup --python-exit-code 1 -P tools/check_beta562.py -- --install
node tools/check_thrust.cjs
node tools/check_flight_motion.cjs $three
node tools/check_takeoff.cjs $three
```

各步先確認成功，必要時在參數末端附機型 ID 縮小範圍。檢查程式的 `--install` 會在通過比對後逐型寫回工作副本。查看 `*-hits.json`、`*-verified.json` 及 `*-checked.json` 確認接觸與輸出。基準紀錄請先另存，複測會更新同名檔案。
