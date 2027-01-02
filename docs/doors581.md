# v581 登機門與登機梯

[本機七型比較](http://localhost:8000/models_src/doors581/index.html) · [全圖鑑掃描結果](doors581.csv)

## 選型及依據

檢查入口、艙門、貨艙坡道、座艙罩及登機梯。321 型中 320 型有符合條件的控制通道。YMF-5 敞篷機沒有相應通道。逐型查證集中在七個地面穿透案例。實拍用來確認門板開啟形式和踏面外觀，沒有複製圖像。既有機身尺寸、門洞及機身曲面沿用站內模型。表內角度取自模型行程，沒有原廠限位角、連桿尺寸或公差資料。此處的間隙以正規化機長 12 表示。

機型 | 參考資料 | 模型調整 | 最低 Y
---|---|---|---
Piaggio P.180 Avanti EVO | [Piaggio 規格頁 18](https://www.deluca.aero/wp-content/uploads/2016/11/PIAGGIO-EVO.pdf#page=18) · [AIN 實機](https://www.ainonline.com/aviation-news/business-aviation/2022-07-19/oyonnair-inks-order-medevac-piaggio-avanti-evo) | 依 53 × 24 英寸門的上下兩片設計，上門繞前緣向機頭外擺約 108°，下門翻下 119°，兩級踏面。保留門洞比例，兩片先後次序為示範 | 0.08695
Citation XLS+（citation，560XL） | [560XL 訓練資料](https://pdfcoffee.com/citxlxls-pv2-pdf-free.html) · [XLS+ 機體資料](https://www.jetcraft.com/wp-content/uploads/2023/08/2014-Cessna-Citation-XLS-sn-560-6171-Available-through-Jetcraft.pdf#page=5) · [照片](https://www.avbuyer.com/aircraft/private-jets/cessna-citation/xls-plus) | 原整片下翻，改 114.15°，四個圓桿改有支架的踏面 | 0.00946
Citation XLS Gen2 | [Textron 型號說明](https://media.txtav.com/214089-cessna-citation-xls-gen2-achieves-faa-certification-begins-deliveries/) · [機型資料](https://www.jubilantenpro.com/Uploads/prospectus/33pfile_pc-xls-gen2.pdf#page=1) · [航展實拍](https://www.globalair.com/articles/a-look-inside-the-cessna-citation-xls-gen2-during-its-north-american-show-debut-at-nbaa-bace/5161) | 560XL 同系，依各自下緣求得 114.15°，保留內鎖 | 0.00946
Citation Ascend | [原廠手冊](https://txtav.com/-/media/cessna/files/brochures/citation/txtav_cessna_ascend_brochure.pdf#page=5) · [原廠圖片](https://media.txtav.com/assets/231202/) · [交付照片](https://www.globalair.com/articles/cessna-citation-ascend-enters-service-with-first-customer-delivery/11725) | 114.15°，保留既有獨立尺度 | 0.00946
Citation Latitude | [Textron](https://cessna.txtav.com/en/citation/latitude) · [操作手冊節錄](https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=.PDF&FileName=Excerpts+-+Operating+Manual-Master.PDF&ID=40485299#page=1) · [實機](https://www.avconjet.com/flotte/cessna-citation-latitude/) | 111.50°，踏板側緣避開固定扶手 | 0.00967
Citation Longitude | [Textron](https://cessna.txtav.com/en/citation/longitude) · [原廠簡介](https://pacificjetcorp.aero/wp-content/uploads/2024/01/longitude_brochure.pdf#page=3) · [機隊照片](https://jet.smartwings.com/cs/flotila/) | 112.60°，第二級行程另查扶手 | 0.00902
Beechcraft Denali | [Textron](https://media.txtav.com/assets/236500/) · [原型介紹](https://www.flyingmag.com/first-look-cessna-denali/) · [Oshkosh 實拍](https://photorecon.net/beechcrafts-denali-displayed-at-the-2023-eaa-airventure-oshkosh/) | 140.95°，保留折疊扶手與原有踏面，校正三格式終點 | 0.00924

Citation 沿用既有四階配置，踏面及支架依各自曲面配置。各年代的選裝件、收折扶手、電動升降及鎖扣細節未完全模擬。XLS+ 及 Gen2 參照相同型別的資料，部分官網只提供型號規格和外觀。

## 重建及驗收

1. 在隔離的 v580 工作樹（6ee9c0ee 與 model-assets-v580）從根目錄執行 Blender 背景指令 `blender -b --factory-startup --python-exit-code 1 -P tools/doors581.py`。若有 models_src/doors581/before/，優先採用該處的原始檔。輸出在 models_src/doors581/機型/。重開 7 份 Blender，逐幀查 GLB 8 軌 2315 點及新網格座標。
2. 三份輸出同步到 models、models/blender、models/glb，再執行 `blender -b --factory-startup --python-exit-code 1 -P tools/check_doors581.py`。各型 401 個姿態，對固定機身、駕駛艙及附近機翼做三角形相交抽樣，另查踏板與門外皮、相鄰踏板、上下門。Denali 兩鉸耳與銷的同軸接合持續 401 點，銷心對旋轉軸 Y/Z 偏差小於 1e-6。未把這類裝配接觸視作穿出外殼。
3. `node tools/check_doors581.cjs <three.js>` 輸出 JSONL。沿用 viewer 解碼與鉸鏈，320 型 2726 個帶網格的樞軸組，正向每 5%、雙向另掃負向，檢查座標、地面、包圍盒改變與復位。未見低於 Y=0 或整段包圍盒不動。這是單一通道初篩，不能排除任意姿態接觸。七型以外沒有宣稱已逐一實拍比對。
4. 三種結構取 P.180、Longitude、Denali 做四種尺寸版本對照。P.180 新增獨立門組，多 3 次繪製，減 176 三角面。Longitude 繪製次數持平，減 112 面。Denali 不改網格。詳見 Progress.md。離線模型封存於 model-assets-v581。
