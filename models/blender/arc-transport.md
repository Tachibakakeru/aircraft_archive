# 安托諾夫運輸機與任務機內艙

[建模程式](../../tools/arc_transport.py) 的 `build(o,k)` 以公尺建立獨立的前、後艙展示段。朝機頭是 −Z，右側是 +X，上方是 +Y。各段在端壁收尾，沒有建模兩段之間的通道。所有照片僅用來比對輪廓、設備和配色，無照片貼圖、儀表截圖、原廠標識或安全卡圖像隨模型發佈。

| 型號 | 展示配置 | 座位計算 | 後段模型寬 × 高（公尺） |
|---|---|---|---|
| An-26 | 側座運輸艙 | 前艙 5 ＋ 兩側各 12 | 2.74 × 1.82 |
| An-30 | 高置駕駛艙、下層機鼻、測繪艙 | 上層 4 ＋ 領航 1 ＋ 記錄 1 ＋ 隨行 8 | 2.64 × 1.89 |
| An-32 | An-32B 類比儀表與混合載貨 | 前艙 5 ＋ 左側 5 | 2.78 × 1.84 |
| An-132 | An-132D 驗證機 | 駕駛 2 ＋ 試飛席 1，收折座椅不計 | 2.75 × 1.81 |
| An-71 | 預警試驗構型 | 飛行 3 ＋ 任務 3 | 2.68 × 2.09 |
| An-72 | 兩側座椅與後方貨盤 | 前艙 4 ＋ 兩側各 13 | 2.74 × 2.19 |
| An-74 | An-74-200 前艙與 An-74D 會客艙 | 前艙 4 ＋ 會客區 11 ＋ 後座 8 | 2.63 × 2.02 |

表中數字描述實際畫出的座位與空間。機身外部規格用於辨識機型和比例，內襯厚度、局部站位、淨空、窗距和座距由照片估計。座位數不能用來推算任何一架實機的核定載客量或最低機組人數。

## An-26｜雙發運輸型

[安托諾夫機型史與規格](https://www.antonov.com/en/history/an-26) 列出全長 23.8 公尺、翼展 29.20 公尺，以及可下放或向機腹滑收的尾門。選用 AI-24VT 雙主發動機的傳統前艙。[前方儀表](https://commons.wikimedia.org/wiki/File:Antonov_An-26_Cockpit_%2837437188370%29.jpg)及[中央台近照](https://commons.wikimedia.org/wiki/File:Antonov_An-26%2C_Russia_-_Air_Force_AN1791345.jpg)可見黑色圓表群、中央上凸的遮光罩、淺色握柄、側管和後端紅色雙把手。模型將兩支主動力桿聯動，保留紅把手的外形。

[領航台](https://commons.wikimedia.org/wiki/File:An-26-navigator.jpg)與[通信台](https://commons.wikimedia.org/wiki/File:An-26-radioman.jpg)分別對照側窗、圖板、旋鈕群和桌面。[載員艙](https://commons.wikimedia.org/wiki/File:Antonow_An-26_inside_Dmitry_Belov_1898.jpg)及[尾門與滑車](https://commons.wikimedia.org/wiki/File:An-26-ramp.jpg)用於比對淺藍長椅、分段腰帶、雙軌、黃色菱形標示和後壁格柵。領航員的突出觀測窗簡化成圓角通孔，尾門以關閉時的內側結構呈現。

## An-30｜航空攝影測繪型

[原廠測繪用途與機組資料](https://www.antonov.com/en/history/an-30)說明不同相機與攝影高度可供製作比例尺 1:3,000 至 1:200,000 的地圖。依[上層駕駛艙實拍](https://aviationsmilitaires.net/media/pictures/800px-Wizyta_An-30_w_Polsce_4.jpg)保留較平的儀表台上緣、告警區旁的檢查卡、深色儀表與褐色座椅。[機鼻實照](https://commons.wikimedia.org/wiki/File:Antonov_An-30%2C_Ministry_of_Emergency_Situations_of_Ukraine_AN2018863.jpg)可見多段窗框、雙目觀測器與橫管。領航席設在下層機鼻，右方另有圖板。

依[記錄設備艙](https://commons.wikimedia.org/wiki/File:Antonov_An-30%2C_Ministry_of_Emergency_Situations_of_Ukraine_AN2311405.jpg)和[隨機採訪照片](https://www.airlinereporter.com/2017/02/sometimes-just-need-special-survey-plane/)配置側桌、機架、地板開口與後方 2＋2 座椅。五個攝影孔各有獨立窗緣和滑蓋，連動外模的 `photo_ports`。兩對加一個中央孔的間距、滑移方向與高低艙落差屬展示推估，未還原特定相機的光路或安裝架。

## An-32｜採 An-32B 早期儀表

[原廠機型說明](https://www.antonov.com/en/history/an-32)記載此型從 An-26 發展，提升發動機功率與增升能力，並配置貨艙滾輪軌道。[原廠改裝資料](https://antonov.com/en/upgrade)另列升級項目。模型採雙 AI-20 系列動力、傳統圓表。[實機前艙照片](https://commons.wikimedia.org/wiki/File:An-32_cockpit_%2812573880933%29.jpg)可辨藍灰色台面、中央高置顯示器、左右上緣的小表盒、藍椅及左駕駛盤的三角形中央護墊。照片無法確證生產批次。

後艙設兩組滾輪軌道、錯開的兩塊貨盤、箱體、交叉綁帶、五個左側座位與頂部吊車。這是用來展示人貨混載空間的範例，貨盤規格、繫留點與承載能力均未經裝載文件核定。

## An-132｜UR-EXK 驗證機

[原廠歷史](https://www.antonov.com/en/history/an-132d)記載全長 24.53 公尺的 An-132D 於 2017 年首飛，動力採兩具 PW150A。[規劃機型的性能資料](https://www.antonov.com/en/aircraft/an-132)與驗證機的展示狀態分開看待。依[巴黎航展 UR-EXK 專訪](https://achtungskyhawk.com/2017/07/03/photo-file-desert-rose-antonov-an-132d-ur-exk/)的[正面實拍](https://achtungskyhawk.com/wp-content/uploads/2017/06/as_urexk_lbg_002.jpg)、[頂板](https://achtungskyhawk.com/wp-content/uploads/2017/06/as_urexk_lbg_004.jpg)及[貨艙](https://achtungskyhawk.com/wp-content/uploads/2017/06/as_urexk_lbg_006.jpg)建模。

保留四面 Primus Epic 主螢幕、中間備援儀表、雙鍵盤、四支黃色握柄、帶外露線纜的直立操縱柱與黃色圓形試驗蓋。後艙採灰白護板、折起的側座、低位引導燈和偏置黃線。試飛員席及記錄架的位置屬推估，兩組手柄分別由 `power` 與 `pitch` 示意。

## An-71｜預警原型機

[原廠資料](https://www.antonov.com/en/history/an-71)列全長 23.5 公尺，並記載 An-72 衍生關係。對照[博物館實機](https://commons.wikimedia.org/wiki/File:Antonov_An-71_Kiyv_2019_01.jpg)、[原型機照片及三視圖](https://testpilot.ru/rossiya/antonov/an-71/)與[試飛史及內部配置記述](https://military.wikireading.ru/16689)。後者說明前段機身至第 23 框沿用 An-72、三名任務員及三個設備區，試驗期間有數次設備更換。

**未找到能核實為 An-71 的內艙實拍。** 前艙參照 [An-72 右席](https://commons.wikimedia.org/wiki/File:An-72-first-officer.jpg)的窗柱與操縱柱，中央台以類比監視表、旋鈕和測試開關推估。兩具 D-436K 主發動機配對動作，另計一具 RD-38A 助推發動機，沒有虛構第三支常用推力桿。後方右側三席顯示台、左側機架、實心隔板、計算設備區、網隔板與後部機組依文字重建。螢幕格線、鍵盤、冷卻器和踏面均為示意，無法對應特定試飛架次。

## An-72｜短場運輸型

[原廠規格](https://antonov.com/en/history/an-72)列全長 28.07 公尺，說明翼上發動機噴流與襟翼的增升關係。以[副駕駛側實拍](https://commons.wikimedia.org/wiki/File:An-72-first-officer.jpg)及[正面照片](https://jmodels.net/wp-content/uploads/2026/02/antonovan72-4.jpg)對照，採雙操縱盤夾板、前窗紅色拉環、儀表上方附加接收器、右側小型顯示器和木質置物板。中央台左側放直立小型終端與資料卡，右側設數字鍵盤，中央為淺色雙握柄。

[運輸艙照片](https://jmodels.net/wp-content/uploads/2026/02/antonovan72-5.jpg)與[圖集說明](https://jmodels.net/de-hombres-y-maquinas/aire-air/antonov-an-72/)可見深藍側座、淺褐腰板、橙色吊運機構與地板雙軌。模型後端另置一塊綁帶貨盤，座位數及貨物位置為展示選擇。

## An-74｜運輸衍生會客型

[原廠型史](https://www.antonov.com/en/history/an-74)列基本型全長 28.01 公尺。前艙主要對照 [An-74-200 實拍](https://commons.wikimedia.org/wiki/File:Antonov_An-74-200%2C_Alliance_Avia_%28Yamal_Airlines%29_AN0191541.jpg)，另以 [An-74T](https://commons.wikimedia.org/wiki/File:Antonov_An-74T%2C_Antonov_Airlines_JP7503031.jpg)交叉比對。選取前者的右前窗折簾、淺色側台、黃色動力握柄、左側深遮光罩、右側鍵盤、帶斜紋護蓋和後伸開關托盤。

後艙取材自 [An-74D RA-74048 搭乘紀錄](https://www.frequentflyers.ru/2021/03/09/74048/)的[前段會客區](https://www.frequentflyers.ru/wp-content/uploads/2021/03/8D655CB1-C767-4365-A683-D3362CF994DC-1024x768.jpeg)、[座位示意圖](https://www.frequentflyers.ru/wp-content/uploads/2021/03/2878FD09-9E4D-4C99-AB45-D320F40B8969-768x1024.jpeg)與[後排實拍](https://www.frequentflyers.ru/wp-content/uploads/2021/03/D8FF9D43-12F1-4615-8F82-DA169D4E46DD-1024x768.jpeg)。前段八張皮椅與三人沙發、最前方一對舷窗、木桌及展示櫃，隔門後兩排藍色 2＋2 座椅與行李架。座位方向、櫃體及後艙長度經簡化。前後艙綜合兩個衍生型，沒有證據證明 RA-74048 使用相同駕駛艙。

## 共用範圍與檢查

- 同系列沿用窗框截面、座椅骨架、圓表與開關等零件。An-26、30、32 的伸縮操縱管與中央台側管同源。An-72、74 保留 D-36 雙發的基本儀表排列、六孔踏板、操縱柱與襟翼選擇桿。An-71 的襟翼桿也沿用這套估計幾何。三者的中央台設備各自建模。
- 操縱盤滾轉時以軸向滑移示意俯仰，左右踏板反向動作。配平、襟翼和動力桿行程僅供展示。`display`、`light` 為網站示範開關，`cabin_doors` 驅動內把手，完整門扇由外模處理。有 `crane` 的運輸艙沿頂軌移動吊車。儀表畫面由檢視器另繪。
- 每型 16 個三語視角，第一個為機長席，第六個切入後艙。以隔離的 GA 介面產生暫存資料，透過 Blender 背景模式進行 101 點關節抽樣與預設鏡位射線檢查。這些檢查只覆蓋所抽樣的動作與視角。
