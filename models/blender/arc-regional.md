# 安托諾夫支線與短場機的駕駛艙、客艙

建模來源為 [arc_regional.py](../../tools/arc_regional.py)，由 [Archive](../../tools/archive_interiors.py) 呼叫。座標單位是公尺，右方為 +X，上方為 +Y，機鼻朝 −Z。各型分別設定風擋立柱、儀表板輪廓與錶位、操縱盤握把、腳蹬、動力台、座椅剖面和窗距。下列照片只用來核對外形、配置與色調。模型的織紋、儀表、窗框和家具均以幾何建立，未擷取照片作貼圖。

## 展示範圍

駕駛艙與後艙各有獨立的展示空間。第一個視角為左座，第六個開始看客艙。表內尺寸是後艙建模採用的寬與高。座位數只計入模型內展開的席位，包含機組員。不同年代的內裝及後裝航電會有差異，所選照片也不一定與外觀模型同一架。

| 機型 | 艙寬 × 艙高（m） | 前艙及其他工作席 | 後艙席位 | 展示合計 | 視角 |
| --- | --- | --- | --- | --- | --- |
| An-2 | 1.65 × 1.85 | 2 | 兩側各 6 | 14 | 11 |
| An-10 | 3.90 × 2.59 | 5 | 7 排，每排 3＋3 | 47 | 14 |
| An-14A | 1.53 × 1.60 | 1 名駕駛及右前乘客 | 3 排，每排 1＋1 | 8 | 12 |
| An-24 | 2.76 × 1.91 | 4 | 12 排，每排 2＋2 | 52 | 13 |
| An-28 | 1.74 × 1.60 | 2 | 左 6 組雙席，右 5 個單席 | 19 | 11 |
| An-38-100 | 1.74 × 1.70 | 2 | 左 8 組雙席，右 10 個單席 | 28 | 12 |
| An-140-100 | 2.60 × 1.90 | 2 | 13 排，每排 2＋2 | 54 | 11 |

## An-2｜活塞單發通用運輸型

[安托諾夫機型沿革](https://www.antonov.com/en/history/an-2)及 [An-2／An-3 分型尺寸表](https://www.airlines-inform.com/commercial-aircraft/an-2.html)用來區分 ASh-62IR 單發型與後來的渦槳改型。取 [YAK UK 的乘員配置](https://yakuk.com/aircraft/2/)作為 2 名機組員、12 名乘客的參考。

- [駕駛艙照片](https://cdn.airlines-inform.ru/images/photos/upload/blog/08e/DSC_0136.jpg)可見中央隆起的深色錶板、淺色操縱盤與紅色手柄。模型在盤下加煞車把，中央台分開製作橫握式油門、綠色螺槳控制球及紅色混合比旋鈕。前兩者分別連動 `power` 與 `pitch`。
- [後艙照片](https://cdn.airlines-inform.ru/images/photos/upload/blog/f18/DSC_0135.jpg)用於圓窗、裸露隔框和兩側相向折椅。座距與支腳依照片估算。左後大門內另有登機小門，`cargo_aft` 的正負行程只帶動內把手。大小門依序開啟的機構留給外觀模型。

## An-10｜四發「烏克蘭」客機

[原廠沿革與百人級設計](https://www.antonov.com/en/history/an-10)及[俄文機體剖面說明](https://avsim.ucoz.org/publ/1-1-0-17)提供尺度參考。最大艙寬約 3.9 m、高約 2.6 m。展示涵蓋一段中央客艙和左側登機區，**42 個客席只代表七排樣段**。完整機身另有其他客艙和服務空間。

- [Igor Kolokolov 在莫尼諾拍攝的 CCCP-11213](https://igor113.wordpress.com/2014/02/20/%D0%BC%D1%83%D0%B7%D0%B5%D0%B9-%D0%B2%D0%B2%D1%81-%D0%BC%D0%BE%D0%BD%D0%B8%D0%BD%D0%BE-%D0%B3%D0%BE%D0%B4-2013-%D1%87-39-%D1%87-2-%D0%B0%D0%BD-10-%D0%B2%D0%BD%D1%83%D1%82%D1%80%D0%B8/)可逐站辨識[中央四組動力錶](https://i0.wp.com/cdn1.share.slickpic.com/u/IgorKolokolov/_1004/org/GN5Q5670/web.jpg)、[左側四連油門](https://i0.wp.com/cdn1.share.slickpic.com/u/IgorKolokolov/_1004/org/GN5Q5686/web.jpg)及[右側油門與配平輪](https://i0.wp.com/cdn1.share.slickpic.com/u/IgorKolokolov/_1004/org/GN5Q5688/web.jpg)。兩組四支油門設在駕駛員外側，同步控制四具 AI-20，兩座之間留空。
- [駕駛座後方](https://i0.wp.com/cdn1.share.slickpic.com/u/IgorKolokolov/_1004/org/GN5Q5668/web.jpg)、[電台](https://i0.wp.com/cdn1.share.slickpic.com/u/IgorKolokolov/_1004/org/GN5Q5666/web.jpg)和[玻璃機鼻](https://i0.wp.com/cdn1.share.slickpic.com/u/IgorKolokolov/_1004/org/GN5Q5680/web.jpg)分別參照製作工程師、通信員和低位領航站。機鼻另設環框、放射狀支柱、圖桌和儀器。館藏機部分設備缺失，桌面、線路與通道採簡化復原。
- [原廠客艙實拍](https://www.antonov.com/media/airplanes/airplane-gallery-550-1559657694545.jpg)可見三加三座位、白色頭巾、圓窗簾及高護桿開放行李架。模型補入兩件示意手提行李。左側客門以單軸內開近似，未重建完整門鎖機構。

## An-14A｜單人操縱的「小蜜蜂」

參照[安托諾夫 An-14](https://www.antonov.com/en/history/an-14)與 [John Stroud 的蘇聯運輸機資料](https://www.scribd.com/doc/177797965/1968-John-Stroud-Soviet-Transport-Aircraft-Since-1945)採雙 AI-14RF、單駕駛及 7 名乘客。客艙約長 3.1 m，右前座計作乘客。

- [實機儀表板](https://www.opoccuu.com/an-14.29.jpg)顯示左席黑色操縱盤自錶板水平伸出，右邊有無線電、儀器和下方交叉補強板。模型保留左席握把肋紋、滾筒腳蹬、偏左雙油門及右前座膝部空間，只做一套飛控。
- 依[艙內配置剖圖](https://cdn.airlines-inform.ru/images/review_list/upload/iblock/5f5/an-14-cutaway.jpg)和[館藏實機尾門照片](https://kpopov.ru/military/ulk_avia_museum_13/dsc_3102.jpg)安排六個獨立後座、地板導軌與向後傾斜的雙扇門。兩扇門沿各自的斜軸外轉，連動 `cargo_aft`。門軸偏距、張角和頭枕尺寸為展示估值。

## An-24｜雙發支線客機

[安托諾夫 An-24](https://www.antonov.com/en/history/an-24)與 [1995 年 An-24／An-24RV 飛行手冊第 31 頁](https://www.airwar2.ru/other/bibl/an24rle.pdf#page=31)供機型及機組職位參考。按[第 165 頁圖 7.5](https://www.airwar2.ru/other/bibl/an24rle.pdf#page=165)區分雙發動力操作件。採正副駕駛、領航員與飛航工程師四席，未配置另派的通信員。

- [實機駕駛艙](https://cdn.airlines-inform.ru/images/photos/upload/blog/28d/DSC03499.jpg)用於綠色分區錶板、黑色雙盤、盤下雙片構件、中央成對 AI-24 儀表及遮光板上方的附加設備。上方導航畫面代表後裝設備。後方另設領航桌、工程師儀表與開關列。
- [客艙照片](https://cdn.airlines-inform.ru/images/photos/upload/blog/4f7/DSC03482.jpg)可見藍色座椅、白色椅頭、藍簾及淺藍包邊的開放行李架。依[座位圖](https://www.airlines-inform.com/upload/iblock/e0b/An-24-seats.gif)和[艙寬高資料](https://www.flightscheckin.net/antonov-an-24-seat-map/)取 48 席，另以 [NASA 收錄報告第 34 頁](https://ntrs.nasa.gov/api/citations/19770022198/downloads/19770022198.pdf#page=34)核對四座並排的剖面尺度。不同批次有其他座數，左後門只近似內開行程。

## An-28｜短場客貨兩用型

參照[原廠機史](https://antonov.com/en/history/an-28)與[艙內尺寸及載客量](https://www.airlines-inform.com/commercial-aircraft/an-28.html)，取 TVD-10B 雙渦槳客運型。保留雙席側和單席側各自的排距，讓走道偏向右方。

- [駕駛艙實拍](https://www.biysk-liceum.ru/odarennie-deti/proekty/Bel_avia/img/an/an28/cock.png)可見淡色方形操縱盤、上方羅盤和中央黃、紅兩組把手。模型做出高直握把、直肋腳蹬、兩個方頭動力桿及固定的紅色輔助操作件。
- [客艙內景](https://www.biysk-liceum.ru/odarennie-deti/proekty/Bel_avia/img/an/an28/salon.png)和[登機口](https://www.biysk-liceum.ru/odarennie-deti/proekty/Bel_avia/img/an/an28/enter.png)用於低頂通風口、薄靠背、尾部不等寬雙扇門和收起的梯子。座椅前後錯位與踏階間距採估值。外觀的登機、貨運兩種 `cargo_aft` 行程只在內艙帶動紅色門柄，尾門及梯子維持收妥姿態。

## An-38-100｜加長客運型

[原廠 An-38 資料](https://www.antonov.com/en/history/an-38)列出 27 客席。[Jane’s 機型資料](https://janes.migavia.com/ukr/antonov/an-38.html)另載通常為 26 席，27 席可選。模型採 TPE331-14GR 雙發、26 席配置，艙寬參考[尺寸表](https://www.airlines-inform.com/commercial-aircraft/an-38.html)。高度、兩側不等排距及座椅折疊支架均為近似。

- [駕駛艙實拍](https://bibimot.ru/uploads/posts/2023-01/2023-01-12_12-41-37.png)用於深藍灰色板面、淺色短柄操縱盤、左側成對發動機錶和中央小型導航設備。模型在導航畫面下另置鍵盤，油門有帶環紋的橫握把，腳蹬採有孔面板。
- [後艙實拍](https://bibimot.ru/uploads/posts/2023-01/2023-01-12_12-00-48.png)及[前隔板折椅](https://bibimot.ru/uploads/posts/2023-01/2023-01-12_12-33-29.png)顯示花布靠背和可收折設備。以自行設計的幾何色塊表現織物，另做後部雙層行李架、導軌和左側帶窗登機門。只連動登機門，未模擬整艙改裝貨運的折收過程。

## An-140-100｜52 席客機

[原廠客運型資料](https://antonov.com/en/history/an-140)列出 52 名乘客，[烏克蘭製造商規格表](https://uma-corp.com/uk/node/29)列出最大艙寬 2.6 m、高 1.9 m。選用兩具 TV3-117VMA-SBM1 的客運布局。

- [實機駕駛艙](https://aviarf.ru/wp-content/uploads/2017/01/kabina-pilota-an-140-1-600x399.jpg)可見藍綠板面、中央兩列各四只圓錶、黃色雙油門及駕駛盤上的圖卡。模型分別製作直立盤柱、圖卡夾、油門小扳柄、配平輪與中央後段按鍵。
- [客艙實拍](https://aviarf.ru/wp-content/uploads/2017/01/salon-laynera-an-140-2-600x393.jpg)用於兩側各兩席的淺藍高背椅、扇形頭靠、椅背桌及曲面封閉式行李櫃。後艙安排 13 排。左側梯門的踏階隨整片門向外下翻，省略聯桿、活動扶手及地面接觸機構。座距與行李櫃深度依照片估算。

## 連動及驗證界線

七型均以操縱盤轉動表示滾轉，前後行程表示俯仰。各型的盤徑、外形、軸套、行程和腳蹬支架依各自空間調整。支柱式操縱盤也以短直線位移近似俯仰，未重建地板下的傳動。動態圓錶由檢視器繪製，其餘刻度、指針、開關和照明僅供辨識配置。各活動件角度與位移供展示，不能當作操作或維修數據。

以隔離目錄的實際輸出執行 Blender 背景檢查。七型在 [101 點行程檢查](../../tools/check_executive_interiors.py)均無回報碰撞。另檢查 84 個視角的背面射線和 100 個重複窗位的窗心及兩側壁板，並核對網格名稱、三角形面積與頂點上限。這些結果涵蓋本批內艙幾何，未涵蓋瀏覽器畫面或外觀模型與內艙之間的實體裝配。
