# Airbus A330、A340 雙人駕駛艙

[建模腳本](../../tools/deck_wbairbus.py) 的 `build(o,k)` 只裝配駕駛艙。以公尺建模，X 向右、Y 向上、機頭朝 −Z。下列照片均已實際開啟比對，僅用來看比例和設備位置。幾何由截面、曲面、面板及機件組成，沒有照片材質、航空公司標誌或生成影像。

## 逐型實拍及原廠規格

| 機型 | 實機照片 | 規格 | 判讀與取捨 |
|---|---|---|---|
| `a332` A330-200 | [Aer Lingus EI-DAA](https://www.flickr.com/photos/39204858%40N03/3607607493)、[Emirates 正面近照](https://www.flickr.com/photos/docadvert/3999269332) | [Airbus A330 AC][ac330]，雙發 | 以 EI-DAA 的風擋、頂燈、頭枕及中央台後緣為主，以 Emirates 補看左側備用空速、高度、姿態、無線電磁指示器和雙推力手柄。保留較厚的主表外框、副駕駛側拉桌和後方紙卷。紙卷內容不明，僅表現外形。 |
| `a333` A330-300 | [Delta，Mitchell Boon](https://www.flickr.com/photos/128318569%40N06/20218786749/)、[SWISS 夜航](https://www.flickr.com/photos/26436024%40N06/6694672015/) | [Airbus A330 AC][ac330]，雙發 | Delta 的近照可辨整合式備用儀表、下方方框內的圓形指針表、收起的雙桌板、中央踏板調整座、條紋椅墊與左、右無線電台。SWISS 供比對通電後的顯示器排列。 |
| `a338` A330-800 | [Uganda Airlines，New Vision 倫敦首航](https://www.newvision.co.ug/category/news/uganda-airlines-makes-historic-touchdown-at-l-NV_211054)、[AirNav Radar／Just Planes 雨中進場](https://www.airnavradar.com/blog/weather-on-final-at-johannesburg-in-the-cockpit-of-uganda-airlines-a330neo) | [Airbus A330 AC][ac330]，兩具 Trent 7000 | 前照可見棕色分片遮陽板、整合式備用表下方留白、雙資料鏈小屏、兩具引擎主開關與後方第三台 MCDU。側照可見左窗支架，模型右側參照對稱配置。副駕駛桌板拉出，平板無內容。 |
| `a339` A330-900 | [TAP CS-TUA，altinomh](https://www.flickr.com/photos/altinomh/42225699535) | [Airbus A330 AC][ac330]，兩具 Trent 7000 | 依試飛階段照片可見的淺色方形側桿防塵套、雙側小平台、中央踏板調整座、腳踏區、條紋椅墊及後右長蓋板。遮陽板與拉桌收起，未加窗側平板。試飛機的標示與個別設備未照搬。 |
| `a343` A340-300 | [SWISS HB-JMJ](https://www.flickr.com/photos/26436024%40N06/6719396445) | [Airbus A340-200/-300 AC][ac343]，四具 CFM56-5C | 近照顯示上方四組引擎讀值、三具獨立備用圓表和下方指針表。四支窄握把及四具主開關分列，保留機長側拉桌與條紋座墊。頂板後段未完整入鏡，參照四發家族配置。 |
| `a346` A340-600 | [Lufthansa，Twining07](https://www.flickr.com/photos/136278079%40N04/53046357705/) | [Airbus A340-500/-600 AC][ac346]，四具 Trent 500 | 由後向前可辨四個紅色引擎防火護蓋、左側獨立 APU 護蓋、整合式備用儀表下方指針表、四發中央台、右窗旁支架、厚頭枕及椅背救生衣位置。機長側被人員遮住的部件以同系機補足。 |

[ac330]: https://www.airbus.com/sites/default/files/2022-08/Airbus-Commercial-Aircraft-AC-A330.pdf
[ac343]: https://www.airbus.com/sites/default/files/2022-08/Airbus-Commercial-Aircraft-AC-A340-200-300.pdf
[ac346]: https://www.airbus.com/sites/default/files/2022-08/Airbus-Commercial-Aircraft-AC-A340-500_600.pdf

## 共用範圍與操作

- 依 [Airbus 駕駛艙共通性說明](https://www.airbus.com/sites/default/files/2021-10/A330neo-cockpit-commonality-with-A350-innovations.pdf) 與上述照片，保留兩片前風擋、四片側窗、兩側桿、兩組腳踏、遮光罩中央 FCU、兩側 EFIS 控制、左右各一組 PFD 與 ND、中央上下 ECAM。座椅導軌、腰靠、頭枕、扶手及腳踏區共用骨架。機身長短不改變此處站距。
- A330 與 A340 分用雙發及四發中央台。依發動機數改變推力桿握把、滑槽、刻度肋、配平輪間距、主開關及旁側無線電模組寬度。A340 多中央主起落架指示。頂板分為雙發、四發兩種，分別使用兩個、四個引擎防火護蓋，另設左側 APU 護蓋。各型警告燈、線路與按鍵數均經簡化。
- A330neo 兩型共用中央台，A340 兩型共用四發中央台。兩款 neo 的主儀表配置相同，網格差異包含拉桌狀態。早期 A330 的紙卷、側窗支架、椅墊、遮陽板及桌板狀態屬所選照片或展示選擇，不能據此辨識次型。A330-800 另有 [正面原圖](https://newvision-media.s3.amazonaws.com/cms/ec478a80-296b-4632-bc45-f7dda11de673.jpg) 與 [側面影像](https://cdn.airnavradar.com/blog/Caio/Weather%20JustPlanes%20Video%200314/_n3x7jCfs4c-HD.jpg) 可對照。
- 五個視角依序為全景、機長、副駕駛、中央台與頂板。七組機械動件為兩側桿、整組推力桿、襟翼桿、減速板桿及兩枚展示開關。兩桿共用滾轉和俯仰輸入，推力同步，頂板兩開關控制展示螢幕和燈光。實機側桿的獨立輸入與優先權、各引擎獨立推力及真實電路未模擬。
- 網頁動態面板為兩個 `pfd`、兩個 `nav`、上下兩個 `eng`、一個 `mcp`，有整合式備用表的四型另加 `standby`。依現有檢視器的垂直位置判定，下方 `eng` 顯示系統頁。實體圓表、踏板、配平輪、資料鏈及三台 MCDU、其他鍵帽與開關均為靜態示意。尺寸、眼位、開口角度與操作行程依照片估算，無原廠座艙施工圖，不能用於訓練或工程定位。

## 駕駛艙單獨驗證

以 `Airliner('a320')` 作為空容器，改成目標 ID 後直接呼叫本模組，不執行客艙組裝。六型皆通過回傳欄位、五視角、七組動件、雙軸側桿、主飛行顯示器數目、頂點有限值、索引範圍與單網格頂點數檢查。以 0.5 mm 取整後的頂點集合比較，不計顏色，整艙及主儀表組各有六組、中央台四組、頂板兩組。此計數包含展示配件，不能推論六種航電系統。

Blender 5.2.1 背景模式沿用 `check_executive_interiors.py` 的碰撞程序，單艙測試只調整客艙、乘客動件及視角總數條件。每組抽樣 101 點，兩支側桿另配五段俯仰，未檢出活動網格與固定件相交或動件間的三角形掃掠範圍重疊。另核對五個鏡頭近端、兩座各三扇窗的中心視線，以及全景、左右座至中央和各自儀表的九點視線。已調整遮光罩下緣、備用表旋鈕、前方中央台坡度與頂板鏡頭。

上述檢查涵蓋已取樣的機械行程及視線，未涵蓋全部靜態接縫、整合客艙、網頁繪圖或成品匯出。整合時請核對 A340 的上方 ECAM 兩側引擎弧線，四組讀值要全部容納於網頁畫布內。
