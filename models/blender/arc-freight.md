# 六型貨機的駕駛艙與主貨艙

`tools/arc_freight.py` 由 `tools/archive_interiors.py` 呼叫。模型以公尺建置，向右為 +X、向上為 +Y、機首朝 −Z。第 1 個視角在機長席，第 6 個進入主貨艙。座位數只計入可見的座椅，包含收起的摺椅。三語視角名稱與機構通道直接隨模型輸出。

## 比例與資料判讀

| 機型 | 主貨艙建模寬 × 高 × 長（m） | 可見座位 | 主貨門 | 機組或勤務入口 |
| --- | --- | ---: | --- | --- |
| A300-600ST | 7.10 × 6.70 × 39 | 2 | `nose_hatch` | `crew_door` 下層梯門 |
| A330-743L | 8.10 × 7.10 × 46 | 2 | `nose_hatch` | `crew_door` 下層梯門 |
| 747-400 LCF | 6.30 × 6.90 × 30 | 2 | `swingtail` | `crew_door` 把手 |
| 767-300F | 4.76 × 2.69 × 37.6 | 6 | `main_cargo` 左前 | `cabin_doors` 把手 |
| 777F | 5.82 × 3.16 × 44.3 | 2 | `main_cargo` 左後 | `cabin_doors` 把手 |
| ATR 72-600F | 2.55 × 1.91 × 17.8 | 2 | `cargo` 左前 | `service_door` 右後把手 |

前三型以 [Airbus 2022 年大型貨物運輸簡報第 6 頁](https://www.airbus.com/sites/g/files/jlcbta136/files/2022-01/Media%20presentation%20-%20Flying%20your%20outsized%20cargo.pdf#page=6)「Width × Height × Length」橫向表格為共同基準。該頁左欄把 ST 寬高對調，這裡取有剖面比較的表格。Dreamlifter 數值為 Airbus 的比較資料。後三型按下列艙位圖、貨門尺度與照片推估內襯包絡。表中尺寸及 `width`、`height` 供展示比例使用，均不可當作淨空或裝載依據。

## Airbus Beluga ST · `beluga`

以 [David Parker Brown 登上 Beluga 1 的紀錄](https://www.airlinereporter.com/2015/09/photo-tour-airbus-beluga-a300-600st/)為準。[駕駛艙實拍](https://www.airlinereporter.com/wp-content/uploads/2015/09/IMG_4140-640x427.jpg)可辨識上下排列的兩組 EFIS、傳統操縱盤、中央兩列圓錶與較低的兩具 ECAM。模型分開建立左右引擎錶、備用姿態和航向儀、前後兩對鍵盤、推力桿側面的短握把以及懸吊式橫紋腳蹬。圓錶只有指定的動態錶面連動。

[裝載控制站](https://www.airlinereporter.com/wp-content/uploads/2015/09/IMG_4160-640x427.jpg)提供紅褐色護板、雙橢圓蓋、斷路器與紅色按鈕的配置。[貨艙縱覽](https://www.airlinereporter.com/wp-content/uploads/2015/09/IMG_4151-640x427.jpg)用來判讀肋框、導軌和包覆貨件。遠端貨件以圓筒和三道托架表示，貨物內容及工裝固定方式未確認。機鼻內門示意上掀 61°。

## Airbus Beluga XL · `belugaxl`

[Piotr Bożyk 在土魯斯的機內報導](https://www.rynek-lotniczy.pl/wiadomosci/airbus-belugaxl-z-bliska-zajrzelismy-do-srodka-frachtowca-zdjecia-23612.html)收錄[駕駛艙](https://www.rynek-lotniczy.pl//img/20250316151923AirbusBelugaXLA330700TLSPiotrBozyk15kopia.jpg)與[主貨艙](https://www.rynek-lotniczy.pl//img/20250316150245AirbusBelugaXLA330700TLSPiotrBozyk11kopia.jpg)。按 A330 系統配置兩側並排飛航顯示器與中央上下 ECAM，保留側桿、扶手、側台多孔支架、長踏板、雙配平輪及中央台金色邊框平板。這具平板的軟體與用途無法由照片確認。

主艙留空，以密列淺色框架、肩部線管、側面燈盒、裝載開關盒、縱向地板條及黃黑止擋呈現尺寸和裝載路徑。機鼻內門示意上掀 60°。兩款 Beluga 的駕駛艙均低於主貨艙，梯門只展示踏面與扶手，未重建整套伸縮梯及作動筒。

## Boeing Dreamlifter · `dreamlifter`

依 [Boeing 747 救援圖第 40 頁，747.8.5](https://www.boeing.com/content/dam/boeing/v2/airports/arff/arff747.pdf#page=40)定位 LCF 的四支推力桿、燃油開關和四具滅火手柄。[NASA 的 747-400 座艙照片第 16 頁](https://ntrs.nasa.gov/api/citations/19990117006/downloads/19990117006.pdf#page=16)僅用於母型的站位參考。模型採雙操縱盤、雙臂腳蹬、六具主顯示器、三個直列備用錶和後櫃。未取得同一架 LCF 正面彩照，面板配色、備用錶細節與後櫃分格沿用母型估計。

[早期 LCF 主貨艙照片](https://newatlas.com/inside-the-747-400-large-cargo-freighter-lcf/6167/)可見近乎垂直的下側壁、裸露金屬拱頂、縱向管路、黃色標記和地板雙軌。模型另設尾段鎖銷、工作梯與分段管線。[AeroSavvy 側擺尾實拍](https://aerosavvy.com/wp-content/uploads/2022/01/dreamlifter.jpg)供開啟方向參考。內景只繞左側樞軸轉動尾部封框約 93°，外部尾段與地面支撐車不在此場景中。

## Boeing 767-300F · `b763f`

選用 [AeroSavvy 的 767 貨機機內採訪](https://aerosavvy.com/anatomy-freighter/)與 [Collins 757／767 大型顯示器改裝資料第 3 頁](https://www.collinsaerospace.com/-/media/CA/product-assets/marketing/b/Boeing/757-767-Large-Display-System#page=3)。[前方照片](https://aerosavvy.com/wp-content/uploads/2022/03/daytime-cockpit.jpg)有三個寬幅顯示面板，故以三個共用外框承載六個軟體顯示區。保留深色操縱盤、淺色推力握把、彎臂止滑踏板及側窗平板。[回望照片](https://aerosavvy.com/wp-content/uploads/2022/03/flight-deck-labeled2.jpg)中的觀察席、三張收合椅、頂櫃及右側維修面板另設近景。觀察席距離與椅背角度依照片估計，未建廁所與衣櫃內部。

[Boeing 767 機場規劃手冊 2.4.6](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/767_REV_K.pdf#page=41)與[客貨艙對照照片](https://aerosavvy.com/wp-content/uploads/2022/02/interior-pax-cargo3.jpg)用來判讀左前約 3.4 m 寬的貨門、雙列裝載區和內襯。採近空艙配置，保留六道滾輪、門口滾珠、後擋網與捲收繫帶。擋網形狀、收納位置為展示安排，LDS 改裝也僅代表部分機隊。

## Boeing 777F · `b77f`

依 [Lufthansa Cargo 航程紀錄](https://www.lufthansa-cargo.com/pt/-/around-the-world-with-88-tons.-39)的[駕駛艙實拍](https://www.lufthansa-cargo.com/documents/9099914/9421251/1525429.jpeg/7d4eca2d-d47c-9b78-27d7-e5a563fd6fad?t=1562058401000)及 [Boeing 777F 救援圖 777.1.5](https://www.boeing.com/content/dam/boeing/v2/airports/arff/arff777.pdf#page=17)，配置棕色主板、五具前方螢幕、中央台下顯示器、短雙推力桿、叉形減速板握把及燃油開關。腳蹬分成左右止滑面，下方有橫軸。紙本文件與側台配件依選定實機概括，未重建增派機組的休息空間。

[裝載照片](https://www.lufthansa-cargo.com/documents/9099914/9421251/1525431.jpeg/4d9cb64e-2893-c573-b0ff-e7ae4e5eae25?t=1562058401000)和[貨艙內景第 5 頁](https://www.lufthansa-cargo.com/documents/20184/38783/LCAG_777_en.pdf/2bd0950f-3b7f-45d8-807c-bc6f94f9480f#page=5)可見後左貨門、白色內襯、深色軌道、紅色邊鎖及中線照明。[Boeing 主艙平面圖 2.6.4](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/777-200LR-300ER-F_Rev_G.pdf#page=32)有 27 個 96 × 125 吋貨位。模型在前方擺放一對此尺寸的底盤與斜肩貨櫃，保留中線鎖具和其餘空間供觀察。未逐一重建全部貨位的鎖具型號。

## ATR 72-600F · `atr72f`

依 [ATR 的 −600 系列航電介紹](https://www.atr-aircraft.com/innovation/cockpit/)與[原廠座艙實拍](https://www.atr-aircraft.com/wp-content/uploads/2020/07/cockpit-ATR-75957MD-1024x682.jpg)，採五具直向顯示器，中央為引擎與警告顯示器，兩側分列多功能與主飛行顯示器。黑色操縱盤、窄中央台、鏤空橫桿腳蹬、雙動力桿、雙狀態桿與襟翼選擇桿分件建置。狀態桿以外部 `pitch` 通道表示聯動，省略實機的多段模式與調速邏輯。未另設獨立減速板桿。座艙照片來自共通的 −600 系列，特定貨運業者加裝設備未查證。

[ATR 72-600F 型錄第 1 至 2 頁](https://www.atr-aircraft.com/wp-content/uploads/2022/06/ATR_Fiche72-600F-3.pdf)列出無窗貨艙、2.94 × 1.80 m 貨門與 75 m³ 毛容積。型錄所列 7 個 LD3、5 個 88 × 108 吋貨盤或 9 個 88 × 62 吋貨盤為不同配置。本景按艙內照片呈現灰色導軌、門邊紅色封條、低頂弧面及右後勤務門。三組錯層紙箱、綁帶與棧板用來表現散貨裝載，未模擬滿載。

## 操作與驗證範圍

- 駕駛艙和貨艙分區展示，沿機身縱軸重新置中以符合網格量化範圍。兩區的間距、階差和門外視野經過簡化。駕駛艙窗框之間保留實際開口，貨艙側壁依各機型重新放樣。
- 六型均採雙駕駛員配置。初代 Beluga 的貨艙裝載站與 767 的維修面板各有獨立用途，未增設飛航工程師席。基礎圓角、管件、錶圈及沿縱軸重複的零件沿用既有幾何工具。照片、原廠圖和商標均未用作貼圖。
- 操縱盤以轉動與前後行程呈現滾轉和俯仰，XL 側桿採兩軸轉動。腳蹬反向連動。顯示、燈光、推力及艙門為互動示意，開關標誌、行程、門軸、燈號和顯示內容不具操作或維修用途。
- 在隔離目錄測試六型輸出。Blender 背景執行 `check_executive_interiors.py` 的 101 點行程檢查，並以 `sight.py` 對 84 個預設視角抽樣射線。兩者皆通過。另核對三語視角、網格命名、量化後三角形與正式 Archive 產生器的一致性。抽樣只涵蓋指定視角與行程。
