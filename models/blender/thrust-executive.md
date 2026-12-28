# 公務機推力控制、復飛與反推查核

本組 25 型沿用[前次逐架照片查核](review-executive.md)的機型與座艙年份，新增的零件由 [thrust_executive.py](../../tools/thrust_executive.py) 建立。照片用來確認握把輪廓、支數和所在位置；操作邏輯優先依原廠說明、主管機關文件、系統圖和試飛紀錄。資料有年代差異的地方逐項標示。未複製照片、原廠貼圖或商標。

## 展示操作與界限

- 第四視角從中央台上方向前看。正推桿共用一根展示軸，各自有開槽、弧形槽壁、刻線與活動指標。外側按鈕另做有孔套筒和可按壓的柱塞。手輪式 Falcon 的 GA 鍵在左右駕駛盤，請用正、副駕駛近景。所有多發機用單一推力通道同步操作。
- 數值 0 至 1 是模型行程，不代表 N1、推力百分比或實際桿角。槽旁 ID、CR、CL、TO、AP、MX、RV 分別是怠速、巡航、爬升、起飛、額外推力儲備、最大、反推的展示縮寫。刻線包含額定區參考點，只有有依據的止擋或定位點另做凹口。網頁吸附容差不代表實機阻力。
- `button` 展示已滿足自動油門使用條件時的推力反應。實機可能另需預位、手推到接手範圍或選定飛行階段，沒有模擬全部條件。`ga` 只作導引，不自動推桿。保留獨立的額定起飛點與最大／儲備點，未模擬單發失效。
- `lift` 表示另拉反推手柄；`latch` 表示提鎖後可越過慢車止擋。後者用活動提鎖與反推標記表示反向行程，未另實作整支主桿在怠速以後的後移。反推請求、先收正推、展開途中限制、鎖妥後加力及收妥再放行由共用檢視器控制。沒有逐架可靠的作動秒數，沿用共用展示時間；動態儀表不等同逐機 FADEC 或警告系統。全組均為渦扇機，不設反槳或 β 槽。
- 只有 Phenom 100EX、300E 與 Citation M2、CJ3、CJ4 的外模無反推通道。這五型保留正推及復飛操作，沒有加裝不存在的反推桿。兩型三發 Falcon 僅中央二號發動機反推。其餘 18 型為雙發反推。

### g400 Gulfstream G400

[新 G400 規格卡](https://assets.gulfstream.aero/downloads/g400.pdf#page=2)列雙 PW812GA、Symmetry。新款試飛機未找到可讀刻字的推力座特寫，依 [G500 同系實機第 10 頁](https://www.jetcraft.com/wp-content/uploads/2024/07/2020-Gulfstream-GVII-G500-sn-72030-Available-through-Jetcraft-4.pdf#page=10)的左右短柄、亮色橫頂及[系統指南第 14 章](https://www.scribd.com/document/479199808/Gulfstream-G500-Aircraft-Systems-Pilot-Guide)建立雙側 TO/GA、兩支上提式反推與怠速至起飛端點。無法證實新 G400 的彈簧行程；未用舊款 GIV 系列代替。

### g500 Gulfstream G500

[原廠規格](https://www.gulfstream.com/aircraft/gulfstream-g500/)及 [72030 第 10 頁](https://www.jetcraft.com/wp-content/uploads/2024/07/2020-Gulfstream-GVII-G500-sn-72030-Available-through-Jetcraft-4.pdf#page=10)可辨兩側觸控器之間的短型對稱推力柄。[G500 系統指南](https://www.scribd.com/document/479199808/Gulfstream-G500-Aircraft-Systems-Pilot-Guide)把每柄的 TO/GA、油門接通及斷開分列，反推採獨立手柄，沒有另一個可維持的反推慢車定位。建銀色頂肩、柄側按鍵、桿身開關與兩支上提桿。只演示一般起飛額定，未計算減推力。

### g600 Gulfstream G600

[原廠規格](https://gulfstream.com/en/aircraft/gulfstream-g600/)及 [73099 第 11 頁](https://www.jetcraft.com/wp-content/uploads/2026/08/Gulfstream-G600-sn-73099-Available-through-Jetcraft-2.pdf#page=11)可辨兩支並排短柄和各自的桿根。[GVII G500／600 設備表](https://www.scribd.com/document/746707892/Mmel-Gvii-g500-g600-Rev-4-Draft)可核對桿身和握柄開關。保留 G500 同族的雙側 TO/GA、弧槽及雙反推提柄，前推全程沒有另造 CLB 卡位；門鎖作動角和按鍵伸出量按照片估形。

### g700 Gulfstream G700

[原廠規格](https://www.gulfstream.com/aircraft/gulfstream-g700/)與 [Aviation Week 實機走訪](https://aviationweek.com/business-aviation/aircraft-propulsion/gallery-gulfstream-g700-walk-around)用以辨認雙發 Symmetry 中央台。[加拿大設備表第 19 頁](https://wwwapps2.tc.gc.ca/saf-sec-sur/2/MEL-LEM/tcbbs/mmels/G_VIII.pdf#page=19)分列握柄上的兩個 TO/GA 與桿身 A/T 按鍵。[Safran 短艙說明](https://www.safran-group.com/products-services/gulfstream-g700-g800-nacelles)確認每側兩門 PERT。做成雙側按鍵、雙提桿及兩條連續正推槽。提桿剖面沿用可見的家族輪廓，沒有套用固定減推力百分比。

### g800 Gulfstream G800

[原廠規格](https://gulfstream.com/en/aircraft/gulfstream-g800/)及[實機第 10 頁](https://www.airsource-partners.com/_img/planes/2/222_1.pdf#page=10)顯示短雙柄、中央窄隙與亮色上緣。依 [GVIII G700／800 共用設備表](https://wwwapps2.tc.gc.ca/saf-sec-sur/2/MEL-LEM/tcbbs/mmels/G_VIII.pdf#page=19)和 [Pearl 700 雙門反推](https://www.safran-group.com/products-services/gulfstream-g700-g800-nacelles)，保留與 G700 相同的握柄鍵、桿身件及上提反推。兩具引擎同步，未重建逐側液壓或反推故障時序。

### cl3500 Bombardier Challenger 3500

[原廠規格](https://bombardier.com/en/aircraft/challenger-3500)及 [20959 前艙第 6 頁](https://www.5x5trading.com/sites/default/files/2024-06/2023%20Bombardier%20Challenger%203500%2020959%20Brochure%20-%205x5%20Trading.pdf#page=6)顯示雙柄、窄中央台與淺色提片。[Bombardier ATA 76](https://smartpubs.aero.bombardier.com/viewer/api/resources/sfp-page/CH350MM/SFP/CH350/ch350/system-description/76/76-11-00/index.html)有適用 20937 起的自動油門操縱組，逐側列出反推觸發片、TO/GA、A/T 斷開與接通撥片；[ATA 78](https://smartpubs.aero.bombardier.com/viewer/api/resources/sfp-page/CH350MM/SFP/CH350/ch350/system-description/78/78-32-00/index.html)說明反推聯鎖。依[家族推力座圖](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Bombardier_Challenger_Global_300-Powerplant.pdf#page=17)標 IDLE、CLB、TO、APR，按鍵目標為 TO，保留 APR 超越段。展示弧長不按實際角度等比縮放。

### cl650 Bombardier Challenger 650

[原廠規格](https://bombardier.com/en/aircraft/challenger-650)及 [2017 年機第 9 頁](https://www.jetcraft.com/wp-content/uploads/2024/05/2017-Bombardier-Challenger-650-Available-Through-Jetcraft.pdf#page=9)確認推力組在中央台前段。[訓練資料圖 19-12](https://www.djetdail.fr/tuto_djetdail/site_tuto/site/file/source/fichiers/source/fichiers_tuto/Avions/Challenger_650/Docs%20Bombardier%20anglais/Challenger%20650%20Pilot%20Training%20Guide%20%5BEntertainment%5D.pdf#page=1117)可區分橫圓筒端面 TO/GA、前面 ATS 斷開鍵、反推柄和下方扳機。已分件建模，手柄上提控制反推，保留怠速至最大連續弧段。ATS 預位與實際接手有別，此處以 0.94 的示意目標保留上端餘量。圖本標明娛樂用途，只作構造參考。

### global5500 Bombardier Global 5500

[原廠規格](https://bombardier.com/en/aircraft/global-5500)與 [60047 前艙第 16 頁](https://cfsjets.com/wp-content/uploads/2025/05/2021-Global-5500-SN-60047Brochure-compressed.pdf#page=16)可辨 Vision 中央台上方的並排短握柄、其後雙游標控制面。[5500／6500 差異訓練圖文](https://www.scribd.com/document/933352449/Global-6500-5500-Differense-Cours)說明前向慢車、提鎖和後拉的順序。補兩枚外側 TO/GA、桿身小鍵與短圓形提片。標示正推兩端與越門方向，未把額定推力模式當成實體定位槽。

### global6500 Bombardier Global 6500

[原廠規格](https://bombardier.com/en/aircraft/global-6500)、[9861 第 12 頁](https://www.jetcraft.com/wp-content/uploads/2020/05/2019-Bombardier-Global-6500-sn-9861-Available-through-Jetcraft.pdf#page=12)和[家族操縱圖](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Global_Express_XRS-Power_Plant.pdf#page=33)可核對並排推力柄、反推提片及獨立的自動油門斷開鍵。依[差異資料](https://www.scribd.com/document/933352449/Global-6500-5500-Differense-Cours)與 5500 共用 Pearl 系列提片，取 45° 上提行程，正推與反推由同一主柄分區控制。提片後的擋塊及液壓解鎖只以展示階段表達。

### global7500 Bombardier Global 7500

[原廠規格](https://bombardier.com/en/aircraft/global-7500)及 [70023 第 12 頁](https://www.jetcraft.com/wp-content/uploads/2024/11/2020-Bombardier-Global-7500-sn-70023-Available-through-Jetcraft.pdf#page=12)顯示線傳駕駛艙中央台前段仍為雙推力柄。[加拿大 MMEL 第 50 頁](https://wwwapps2.tc.gc.ca/saf-sec-sur/2/MEL-LEM/tcbbs/mmels/BD_700_2.pdf#page=50)列兩個 TOGA 開關，[試飛報導](https://aviationweek.com/business-aviation/aircraft-propulsion/pilot-report-bombardier-global-7500)另說明預位後由人工前推至自動接手。建兩個按鍵和折角提片，與早期 Global 的橫圓提片分開。提片內部機構按同族近似；未把接手時的風扇轉速誤作桿位卡槽。

### global8000 Bombardier Global 8000

[原廠現行規格](https://bombardier.com/en/aircraft/global-8000)與[四區型錄](https://resources.globalair.com/specs/aircraftbrochures/4417_Brochure_Global_8000.pdf#page=28)配合 [7500／8000 共用 MMEL](https://wwwapps2.tc.gc.ca/saf-sec-sur/2/MEL-LEM/tcbbs/mmels/BD_700_2.pdf#page=50)核實雙 TOGA。近拍不足，依 [7500 實機第 12 頁](https://www.jetcraft.com/wp-content/uploads/2024/11/2020-Bombardier-Global-7500-sn-70023-Available-through-Jetcraft.pdf#page=12)的 Vision 輪廓共用雙握把、指槽及折邊釋放片；未從機名或高速性能推定額外超推卡位。8000 個別序號的提片角度、按鍵標示未核實。

### f2000lxs Dassault Falcon 2000LXS

[原廠規格](https://www.dassaultfalcon.com/aircraft/falcon-2000lxs/)、[2023 年機第 15 頁](https://www.thejetbusiness.com/pdf/J30TJB011_2023_Dassault_Falcon_2000LXS.pdf#page=15)可見淺色雙油門、圓盤心與盤耳開關組。[2000EX EASy AFCS 圖](https://www.easymanua.ls/dassault-aviation/falcon-2000ex-easy/manual?p=7)把復飛鍵列在駕駛盤，油門端另有斷開鍵。[同系引擎章](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/DASSAULT_FALCON_000DX-EX-Engines.pdf#page=21)說明每支有獨立反推柄。以 `ga` 隨兩側駕駛盤作動，雙發反推另掛主油門。MAX CLB 是參考標示，未模擬 STOP 或宣稱該架選裝自動復飛推力。

### f900lx Dassault Falcon 900LX

[原廠規格](https://www.dassaultfalcon.com/aircraft/falcon-900lx/)與 [247 號實機第 7 頁](https://www.jetcraft.com/wp-content/uploads/2017/01/2011-Falcon-900LX-sn-247-Available-through-Jetcraft-2.pdf#page=7)可見三支淺色橫筒柄及三個紅色小件。依 [900EX EASy 自動飛行章](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/F900EX-Autoflight.pdf#page=21)把 GA 鍵裝在兩側駕駛盤；[引擎章](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/F900EX-Engines.pdf#page=17)說明最大爬升是白色標記，只有二號引擎具反推。保留三條正推槽，只在中央裝反推提把。未由照片推定各紅色件都是反推開關；不同 EASy 軟體版本的油門接手條件未模擬。

### f6x Dassault Falcon 6X

[原廠資料](https://www.dassaultfalcon.com/app/uploads/2023/02/Falcon-6X-backgrounder_July-2022.pdf#page=8)、[簡報第 17 頁](https://www.corporatejetinvestor.com/wp-content/uploads/2023/09/12.40-SOLO-Dassault-Falcon-6X-update-PDF-copy.pdf#page=17)可見分段淺色雙柄和外側圓件。[試飛報導](https://www.bjtonline.com/business-jet-news/a-pilot-reviews-dassaults-falcon-6x)指出兩端機械止擋、靠前端的最大爬升軟定位，並記述按手柄側鍵後自動油門前進。以凹口、兩個側鍵、雙支提把和扁平反推指托呈現。爬升點固定為示意比例，未重建可變定位或燃油切斷鎖。

### f8x Dassault Falcon 8X

[原廠規格](https://www.dassaultfalcon.com/aircraft/falcon-8x/)及 [469 號第 10 頁](https://www.jetcraft.com/wp-content/uploads/2023/01/2021-Dassault-Falcon-8X-sn-469-Available-Through-Jetcraft-6.pdf#page=10)顯示三支並列柄，和 900LX 的駕駛盤配置不同。[FAA 訓練評估草案](https://www.faa.gov/sites/faa.gov/files/FSBR_DA-7X_Rev_6_Draft.pdf#page=50)提到推力桿上的復飛鍵；同型別 [7X 操作圖](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Falcon_7X-Automatic_Flight_Control_System.pdf#page=22)、[引擎圖](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Falcon_7X-Engines.pdf#page=25)用於確認一、三號桿的按鍵及二號桿反推。中央獨立拉柄，外側兩枚按鍵。採自動油門可用的展示狀態；早期軟體、每架 8X 的爬升標記和反推行程未逐一核定。

### phenom100ex Embraer Phenom 100EX

[原廠規格](https://www.embraer.com/executive-jets-our-aircraft/phenom-100ex/en/)與[原廠前艙第 17 頁](https://embraer.com/media/03xjembo/114-2024-brochure-phenom-100ex-40-fb-digital.pdf#page=17)可見兩支獨立淺色圓筒握把及槽邊的多條白線。刻字另依[同系操作資料](https://fr.scribd.com/document/756433648/Poh-2761-02-Rev06-Full-Volume01)及 [Flying 試飛文章](https://www.flyingmag.com/pilot-reports-jets-embraer-phenom-100/)。IDLE、MAX CRZ、CON/CLB、TO/GA、MAX 以白線對位，最大儲備另留行程。保留復飛導引按鍵，不自動推桿；未加反推。100EX 的觸感、標線間距及軟止擋彈力未量測。

### phenom300ev Embraer Phenom 300E

[原廠機型頁](https://www.embraer.com/executive-jets-our-aircraft/phenom-300ev/en/)、[300E 第 14 頁](https://embraer.com/media/prehi32t/114-2025-brochure-phenom-300e-18-fb-eletronic.pdf#page=14)與[實機近照第 15 頁](https://l33jets.com/wp-content/uploads/2026/10/Embraer-Phenom-300-50500412-Spec-Sheet-Latitude-33_Aviation.pdf#page=15)交叉核對。較早 300 可辨 MAX、TO/GA、CON/CLB、MAX CRZ、IDLE，[設備清單](https://wwwapps2.tc.gc.ca/saf-sec-sur/2/MEL-LEM/tcbbs/mmels/EMB_505.pdf#page=31)列兩枚 TO/GA 及另設的 A/T 斷開鍵。站內 ID 沿用 300EV，選[原廠提供的自動油門選配](https://embraer.com/media-center/en?detail=14004-Embraer-announces-new-autothrottle-feature-for-Phenom-300E&mediatype=NEWS&page=2)，加桿身斷開鍵與兩枚側鍵，額定位置在 MAX 之前。未加反推；非選配機的推力反應不同。

### praetor500e Embraer Praetor 500E

[原廠規格](https://www.embraer.com/executive-jets-our-aircraft/praetor-500e/en/)及[第 29 頁座艙與手部特寫](https://www.embraer.com/media/a1ubdore/brochure-praetor-500e-electronic.pdf#page=29)放大可辨握柄外端的 A/T DISC、下方桿身階面標示 TOGA，以及銀色指片。[EMB-545／550 設備表](https://www.scribd.com/document/913607096/MMEL-5000-ANAC-REV07-FULL-1753811752772)列雙 TO/GA；[操作評估](https://www.gov.br/anac/pt-br/assuntos/regulados/aeronaves/avaliacao-operacional/EMB_550_545_OE_Report_rev_12.pdf#page=22)用於核對同族配置。在兩側桿身階面裝 TO/GA 活動鍵，握柄端另留固定的 A/T DISC。補帶橫肋的銀色反推釋放片及額定／最大兩段。反推片轉角及爬升區間按同系近似，沒有證據把各個 FADEC 額定都做成硬止擋。

### praetor600e Embraer Praetor 600E

[原廠規格](https://www.embraer.com/executive-jets-our-aircraft/praetor-600e/en/)及[型錄第 22 頁](https://embraer.com/media/szcn4t4f/brochure-praetor-600e-electronic.pdf#page=22)顯示與 500E 相近的雙柄頂部與窄槽；[600 試飛資料](https://www.code7700.com/pdfs/bca/bca_pilot_report_embraer_praetor_600_2021-12.pdf)補同族參考。[ANAC 對 EMB-550 的特殊條件](https://www.anac.gov.br/assuntos/legislacao/legislacao-1/cesc-condicao-especial/ce-sc-no-25-012/%40%40display-file/arquivo_norma/CE%20SC%2025-012.pdf#page=1)區分 TO/GA 位置與自動增推系統。保留雙桿，依手部特寫把 TO/GA 安在握把下方的桿身，柄端另留 A/T DISC。補銀色反推指片與 MAX 餘量。反推觸發片外形依照片估算，未模擬故障時的 ATTCS 自動增推。


### citationm2 Cessna Citation M2 Gen3

[原廠規格](https://cessna.txtav.com/en/citation/m2)、[型錄第 6 頁](https://txtav.com/-/media/cessna/files/brochures/citation/citation_m2_gen3_brochure.pdf#page=6)顯示窄型雙座及中央觸控器後的握持位置，手掌擋住部分桿身。[Gen3 原廠公告](https://media.txtav.com/242587-the-future-of-flight-has-arrived-with-the-unveiling-of-the-next-generation-of-cessna-citation-business-jets/)確認 Garmin 自動油門。依[早期 M2 訓練資料](https://www.scribd.com/document/978510805/M2-Pilot-Training-Manual)採左手柄 TO/GA、IDLE、CRU、CLB、TO。保留窄門槽與白指標，不加反推。沿用舊版可見的按鍵位置，自動油門反應選新款，未核定最新卡位角。

### citationcj3 Cessna Citation CJ3 Gen3

[原廠規格](https://cessna.txtav.com/en/citation/cj3)和 [Gen3 型錄第 6 頁](https://cessna.txtav.com/-/media/cessna/files/brochures/citation/citation_cj3_gen3_brochure.pdf#page=6)確認 G3000 及全程自動油門，照片只看得清中央雙柄位置。依 [CJ3+ 原廠說明第 20 頁](https://tadistributors.com/wp-content/uploads/2016/03/SD-CJ3-Unit-0451-to-TBD-2015-Oct.pdf#page=20)和[同系訓練資料](https://pdfcoffee.com/cj3-ptm-4-pdf-free.html)保留左柄按鍵與巡航、爬升、起飛定位槽，與 M2 共用基本滑槽結構。未模擬截止位置，沒有反推；Gen3 是否改變內部限位機構尚待更近照片。

### citationcj4 Cessna Citation CJ4 Gen3

[原廠規格](https://cessna.txtav.com/en/citation/cj4)與[型錄第 6 頁](https://txtav.com/-/media/cessna/files/brochures/citation/citation_cj4_gen3_brochure.pdf#page=6)可見 PRIME 控制面下方的雙推力柄。[同系規格書第 13 頁](https://tadistributors.com/wp-content/uploads/2016/03/SD-CJ4-Unit-0200-to-TBD-2015-Oct.pdf#page=13)列出 IDLE、CRU、CLB、TO 和手柄上的起飛復飛鍵。[新款航電說明](https://txtav.com/CJ4-Gen2)確認自動油門。拆除原本容易看成反推片的兩個固定小耳，使用左側活動鍵。保留同系卡位，不能由型錄判斷每批實機的卡位阻力。

### citationxls Cessna Citation XLS Gen2

[原廠規格卡](https://d21buns5ku92am.cloudfront.net/69280/documents/45590-1633990213-Cessna%20Citation%20XLS%20Gen2%20Product%20Card-c477cd.pdf#page=2)、[第 6 頁座艙](https://africair.com/wp-content/uploads/2023/04/XLSGen2_Brochure.pdf#page=6)可辨 Pro Line 下方的中央台，握柄近景不完整。依 [XLS+ 規格](https://africair.com/wp-content/uploads/2016/03/SD-XLS-Unit-6172-to-TBD-2015-Oct.pdf#page=13)採起飛、爬升、巡航定位；[XLS 航電說明](https://manualzz.com/doc/54867994/cessna-citation-xls-manual)與[引擎章](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Cessna_Citation_XLS-Engines.pdf#page=8)分別支持兩側 GA 開關、獨立提桿與目標式反推。保留手控推力，GA 僅給導引。握把弧度、止擋行程與 Gen2 的細微改版未核實。

### citationlat Cessna Citation Latitude

[原廠規格](https://cessna.txtav.com/en/citation/latitude)及[型錄第 4 頁](https://txtav.com/-/media/cessna/files/brochures/citation/txtav_cessna_latitude_brochure.pdf#page=4)可見兩支握柄和雙側控制器。[Latitude 試飛報導](https://skiesmag.com/features/stand-up-performer/)說明正推僅慢車和起飛兩端，自動油門可接手；[ANAC 評估第 22 頁](https://www.gov.br/anac/pt-br/assuntos/regulados/aeronaves/avaliacao-operacional/RelAvOpReduzidoC680ALatitude.pdf#page=22)及[操作手冊節錄](https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=.PDF&FileName=Excerpts+-+Operating+Manual-Master.PDF&ID=40485299#page=3)說明反推展開後可後拉調節。模型做雙側 TO/GA、桿身鍵和雙提鎖，保留連續正推區。沒有仿造小 Citation 的巡航卡槽，後拉越門行程採共用示意。

### citationlong Cessna Citation Longitude

[原廠規格](https://cessna.txtav.com/en/citation/longitude)及[原廠第 6 頁](https://txtav.com/-/media/cessna/files/brochures/citation/txtav_cessna_longitude_brochure.pdf#page=6)確認中央台配置。[操作示意書第 63–64 頁](https://forums.flightsimulator.com/uploads/short-url/l1uF798k2IXMJ5eexUJHAGNLcns.pdf#page=63)的握把實拍顯示圓筒外端 TO/GA、前面 A/T DISC 及桿身預位鍵。依[實機試飛報導](https://aviationweek.com/business-aviation/aircraft-propulsion/pilot-report-flying-cessna-citation-longitude)採提鎖後後拉、系統自動調節反推；正推僅標兩端，未做虛構的中間硬定位。示意書為模擬器參考，實機反推隨速率衰減的曲線未移植。


## 驗證紀錄

這組 25 型輸出共 47 個活動 TO/GA 或 GA 按鍵、38 個反推柄或釋放片。兩側按鍵對應同一個展示訊號。四型採純導引 GA，其餘採自動油門展示。主桿外的斷開鍵、接通鍵和柄端裝飾均為固定細節。

- 以 Blender 背景執行 [101 點幾何檢查](../../tools/check_executive_interiors.py)，所有型號均通過。兩款盤上按鈕另測正負盤轉和五個伸縮位置。
- [視線檢查](../../tools/check_interior_sightlines.py)檢查 223 個視角，未報告隱藏關節、需轉頭的操作件或近景背面命中。
- 以實際網格另取 390 × 844 投影射線，確認中央台及兩側駕駛盤近景中各活動鍵、各反推提片及主桿在怠速、滿正推及適用的全反推姿態均有可直接命中的面。這項測試驗證幾何可達性，未包含瀏覽器手勢、光照、音效或外模時序驗收。
