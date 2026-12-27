# A350、A380 與 787 駕駛艙實機對照

[建模程式](../../tools/deck_wbmodern.py) 的 `build(o,k)` 只建立駕駛艙。公尺制，X 向右、Y 向上、機鼻朝 −Z。以下實拍均已開圖逐型比對，照片只供辨識設備、外形和相對位置。幾何由程式放樣，沒有把照片、圖紙、標誌或生成圖用作材質。

## 逐型依據

全長用來辨別機型。加長段不改變駕駛艙的比例。兩型 A350 和三型 787 的數字分別取自同一份原廠比較表。

| 機型 | 規格 | 實機照片與取捨 |
|---|---|---|
| `a359` A350-900 | [Airbus 規格表第 3 頁](https://mediaassets.airbus.com/pm_38_914_914160-5r00v49u0t.pdf?fileName=airbus-a350-family-facts-and-figures-june-2026.pdf#page=3)，66.80 m，雙 Trent XWB-84 | [Joao Carlos Medau 拍攝的 F-WWYB](https://commons.wikimedia.org/wiki/File:Airbus_A-350_XWB_F-WWYB_cockpit_view.jpg) 是[早期試驗機](https://www.aviationwa.org.au/2014/07/27/airbus-a350-development-aircraft-to-visit-perth-on-9-august-2014/)。左座可辨側桿的階梯護套、前方轉向手輪、外側資訊屏、鍵盤、掌托和中央台後段的兩支高升力與減速控制桿。儀表採飛航與導航並列的示範頁，未重現試飛畫面。 |
| `a35k` A350-1000 | [Airbus 規格表第 3 頁](https://mediaassets.airbus.com/pm_38_914_914160-5r00v49u0t.pdf?fileName=airbus-a350-family-facts-and-figures-june-2026.pdf#page=3)，73.78 m，雙 Trent XWB-97 | [英航交機報導](https://samchui.com/2019/07/29/inside-the-british-airways-a350-1000/) 的[左後方全景](https://samchui.com/wp-content/uploads/2019/07/P1344261-800x600.jpg) 補足右側外屏、腳槽、雙座扶手與下中央屏兩側的小型備用表。相對於 F-WWYB，實拍兩側外屏顯示不同圖表，主要硬體配置一致。兩型共用此組幾何，保留獨立型名。 |
| `a380` A380-800 | [Airbus 尺寸表](https://www.airbus.com/sites/default/files/2025-01/airbus-a380-facts-and-figures-february-2022.pdf#page=3)，72.7 m，四發。[Airbus 駕駛艙說明](https://www.airbus.com/en/products-services/commercial-aircraft/passenger-aircraft/a380) 列出八片主儀表顯示器。 | [F-WWDD 左側近照](https://commons.wikimedia.org/wiki/File:Airbus_A380_F-WWDD_cockpit.jpg) 對照外側附加資訊屏、各自獨立的直式 PFD 和 ND、側桿及鍵盤。[漢莎航空法蘭克福地面照](https://commons.wikimedia.org/wiki/File:Airbus_A380_Cockpit.jpg) 補足上中央引擎屏、下排三屏、四支黑色推力桿、四個主開關及寬頂板。外側兩片資訊屏與備用表另計。 |
| `b788` 787-8 | [Boeing 家族規格](https://www.boeing.com/Commercial/787)，56.7 m，雙發 | [N787BA 正面實拍](https://commons.wikimedia.org/wiki/File:Boeing_787-8_N787BA_cockpit.jpg) 可見雙抬頭顯示器支架、四片前屏、中央下方大屏、兩側直式電子飛行包、淺色椅墊與開孔踏板。以這架早期機作為頂板與側台參考，未加入試驗設備。 |
| `b789` 787-9 | [Boeing 家族規格](https://www.boeing.com/Commercial/787)，62.8 m，雙發 | [Hans Cathcart 的聯合航空洛杉磯至墨爾本紀錄](https://www.airlinereporter.com/2015/12/flying-the-worlds-longest-787-dreamliner-flight-united-to-melbourne/) 的[正面](https://www.airlinereporter.com/wp-content/uploads/2015/12/ua10.jpg)、[中台](https://www.airlinereporter.com/wp-content/uploads/2015/12/ua3.jpg) 與[抬頭顯示器](https://www.airlinereporter.com/wp-content/uploads/2015/12/ua11.jpg) 可辨雙白色推力把手、小反推握片、右側襟翼槽、雙燃油開關及通訊台。與 -8 採相同結構。畫面分區可換頁，模型只取一例。 |
| `b78x` 787-10 | [Boeing 家族規格](https://www.boeing.com/Commercial/787)，68.3 m，雙發 | [聯合航空首航報導](https://www.airlinereporter.com/2019/03/dash-ten-out-of-ten-uniteds-787-10-inaugural-from-sfo-to-newark/) 的[駕駛艙後視照](https://www.airlinereporter.com/wp-content/uploads/2019/02/IMG_0477-754x503.jpeg) 顯示左窗橫式平板、頭枕後框、右盤與後台。模型將固定式電子飛行包改為窗邊支架和平板，右座依左座鏡射。此項為照片所見選配，未推定全體 -10 均如此。機組員遮蔽部分參照 -9。 |

## 共用範圍與展示限制

- [Airbus FAST 的 A380 駕駛艙圖解 F5](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2022-04/Airbus-FAST_Special_A380-Nov16.pdf#page=22) 說明四具引擎中僅內側兩具有反推。模型將反推握片置於第 2、3 支推力桿，握片造型與尺寸為近似。
- [Airbus 六屏及觸控選配說明](https://www.airbus.com/sites/g/files/jlcbta136/files/94de923005caadf7827419dddca63e70_EN-Airbus-delivers-first-A350s-with-touchscreens.pdf#page=1) 佐證 A350 的雙外屏與下中央屏。A350 採五上一下，A380 主儀表採五上三下。兩者分別放樣窗柱、座位站距、主屏框、備用表、台寬、頂板和推力台，保留側桿與鍵盤游標控制器的共同構造。
- [Boeing 駕駛艙介紹](https://www.boeing.com/commercial/787/by-design) 說明雙 HUD 與可攜式電子飛行包。[紐西蘭民航局 787 型別接受報告](https://www.caa.govt.nz/assets/aircraft/type-acceptance-reports/Boeing_787.pdf#page=11) 說明 -10 與 -9 共用第 41 段駕駛艙。三型採四片風擋與側窗、相同的盤柱、四上一下主屏、內側鍵盤和推力台。HUD 保留投影座與透視框，無光學投影。
- 一片玻璃可以包含兩個獨立畫面。網站 `displays` 計的是畫面分區，另含備用表和自動駕駛窗。`touch`、`keys` 是示範頁種類，不能據此判定實機觸控選配。下屏為配合網頁垂直畫布而減少傾斜，幾何底板與按鍵列保留高低差。Blender 與 GLB 在整合匯出時補上靜態螢幕示意，動態讀值由網頁繪製。
- 每型有總覽、正副駕駛、中央台與頂板五個視角。左右操縱器各一組，側桿繞雙軸，盤柱以轉盤及軸向滑移示意。雙發或四發推力桿同動，襟翼、減速板各一組。頂板前端兩個放大開關供展示螢幕電源與燈光，合計七組。反推握片隨推力桿移動，踏板、轉向手輪、燃油開關、其他按鍵及備用圓表為靜態。
- 開口、眼位、儀表和座椅尺寸、行程與顏色依照片近似。頂板按區域安排，沒有逐鍵復原標示或電路。未建跳椅、機組休息區、專用試飛裝置及真實航電邏輯。僅供圖鑑展示。
