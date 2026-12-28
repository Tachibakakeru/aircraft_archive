# 歷史機、特種運輸機與安托諾夫系列的推力控制

[建模入口](../../tools/archive_interiors.py)在產生原內裝後呼叫[推力台模組](../../tools/thrust_archive.py)。本組 40 型中 39 型有駕駛艙。每型附機型或動力依據、照片與控制配置的判讀，沒有把照片或手冊圖案做成材質。完整機艙選型另見[逐型複檢](review-archive.md)。

## 展示範圍

- 主油門沿原軸轉動。弧形側板、刻線、兩端止擋和中段凹槽以各機油門中心、軸距、掃角建構。中段位置按圖面相對比例配置，數值供拖曳吸附。只有明確的定位、限制位置或選定功率參考點才列出，中間讀數沒有換算成實機 EPR、扭矩或推力公斤數。
- 反推握把、槳距解鎖扣及飛行導引開關各有自己的軸或壓入方向，安裝在對應的動力桿或駕駛盤關節上。共軸機型保留同步油門，雙側聯動台也按原配置同步。反推主桿先回慢車，再用反推通道表示提起、展開及加力。反槳機型與 BelugaXL 在扳片解鎖後，由 aft 行程使主桿向後越過慢車。反槳機型將飛行慢車 FI 設在正推零點，後方琥珀色弧段上的中間白記號為地面慢車 GI，末端為反槳限制。個別發動機不做不對稱反推。
- `button` 表示有推力指令的開關或扳片，假設相應系統已備妥。`ga` 只演示復飛導引。`detent` 由前端位置觸發。`manual` 由人手推桿至起飛功率。一般自動進動的示範目標設為正行程 94%，ATR 起飛凹槽設為 78%。這些值與反推展開秒數是動畫參數。手冊所述的空地邏輯、單發限制、複飛條件和作動系統壓力未逐項模擬。
- 各機最後增加一個推力台近景，An-10 左右各有近景。原鏡位編號保留。儀表讀值與外模動作由共用檢視器解讀內裝資料。這份模型未包含任何實機操作程序或性能計算。

## 早期噴射客機

### b707 Boeing 707-320

[波音 707 機場規劃資料，PDF 第 21、23 頁](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/707.pdf#page=23)及[博物館保存機 G-APFJ](https://commons.wikimedia.org/wiki/File:Museum_of_Flight_Boeing_707_cockpit.jpg)可對照四發構型與窄距四連推力台。選傳統手推油門，以前後止擋表示慢車與起飛，沒有加裝現代 TO/GA 按鍵。分離原先與桿身合併的四個反推短柄，保留淺色主把、深色小筒及金屬軸。[駕駛艙廣角](https://www.flickr.com/photos/peteredin/9111579924)看不到內部連鎖，手柄轉角與外模套筒時差均為近似。

### b727 Boeing 727-200

[波音 727 機場規劃資料，PDF 第 24–26 頁](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/727.pdf#page=26)、[727-200 主儀表板實拍](https://www.flickr.com/photos/billmorrow/7686937892)及[727 操作手冊第 48 頁圖](https://static1.squarespace.com/static/567433669cadb6ac8da3ff92/t/59e6b199bff20023c1888504/1508291100186/Introduction%2Bto%2BSimulation-Aircraft%2BInstruments%2Band%2BSystems-ilovepdf-compressed.pdf#page=53)可見三連推力台及通往飛行指引電腦的 GA 開關。採手推起飛、兩外側復飛開關只給導引。三個指扳分別抬起，反推建立依[反推連鎖說明](https://static1.squarespace.com/static/567433669cadb6ac8da3ff92/t/59e6b199bff20023c1888504/1508291100186/Introduction%2Bto%2BSimulation-Aircraft%2BInstruments%2Band%2BSystems-ilovepdf-compressed.pdf#page=64)分成慢車與展開後加力。小鈕方位依圖估算，不推定所有操作人都選用這套飛行指引。

### dc9 Douglas DC-9-30

[道格拉斯 DC-9 機場規劃資料，PDF 第 24、31 頁](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/DC9.pdf#page=24)、[Midwest Express DC-9-30 駕駛艙](https://www.flickr.com/photos/kb2qqm/4278499228/)和[NTSB AAR-74-03 的 FD-109 說明](https://www.ntsb.gov/investigations/AccidentReports/Reports/AAR74-03.pdf#page=21)顯示早期裝機可在油門上使用掌壓式復飛開關。本機取改裝前的掌壓版本，兩個短行程壓片只送出 GA 導引，起飛仍手推。兩個前置反推把配合外模斗門。實拍和報告的營運人不同，未還原後期更換的開關。

### md80 McDonnell Douglas MD-82

[MD-82 儀表實拍](https://www.flickr.com/photos/swfphotos/7315964048/)、[前中央台照片與編號 9、10 說明](https://www.hilmerby.com/md80/md_pedfwd.html)與[西班牙 CIAIAC 調查報告](https://asn.flightsafety.org/reports/2008/20080820_MD82_EC-HFP.pdf#page=50)供核對雙柄、TO／TO FLEX 功率選擇和 TO/GA。採具自動油門的構型，兩個壓片與握把端部的紅色解除鈕分開，另設兩支淺色反推指把。展示預設已選起飛模式，未模擬襟翼條件、自動油門預位或各級推力限制。

### concorde Aérospatiale／BAC Concorde

[英航協和號主板及工程師台照片](https://www.flyian.net/cockpit/pits/conc.htm)及[Mach 2 座艙圖解](https://www.grahamswebdesign.com/6Mach-2-magazine-Oct-2016.pdf#page=6)可見四條平行桿、前方反推把和後方再熱開關。[英航 Concorde Flying Manual 03.02.05（1977-05-04）](https://manuals.plus/m/ec27ce5af34ce5c070c14430e81375be75849c5f4bb437fc82df3e857d104682.pdf#page=147)的自動落地流程圖標示兩支或以上推力桿推至 MAX FWD 可進入復飛。[同手冊指示燈說明](https://manuals.plus/m/ec27ce5af34ce5c070c14430e81375be75849c5f4bb437fc82df3e857d104682.pdf#page=157)列出白色 GO-AROUND 指示。採四桿同步推至 MAX FWD 的前止擋，沿用 detent 事件傳送全前訊號，並無證據顯示此處另刻 TOGA 或設專用按鈕。展示未模擬進場模式前置條件。[反推斗機構](https://www.heritageconcorde.com/variable-exhaust-nozzles)供判讀斗門。未分開模擬再熱或內側發動機空中減速。

## 大型貨運機與 ATR

### beluga Airbus A300-600ST

[Airbus BelugaST 資料](https://mediaassets.airbus.com/pm_38_914_914238-jq301wwpbv.pdf?fileName=enbelugast-joins-aviation-heritage-at-aeroscopia-museum.pdf#page=1)和[駕駛艙實拍](https://www.airlinereporter.com/wp-content/uploads/2015/09/IMG_4140-640x427.jpg)顯示早期 A300 衍生座艙的雙黑柄。依[A300-600 操作手冊節錄](https://asn.flightsafety.org/reports/1998/19981211_A310_HS-TIA.pdf#page=107)及[日本事故調查對 GO lever 的說明](https://jtsb.mlit.go.jp/eng-air_report/B1816.pdf#page=57)，把後側小扳片和前方反推柄分開。GO 扳片在 ATS 已備妥時可引發推力動作，故採按鍵類別。未設 A330 式凹槽，無法確認貨運特裝機的全部 ATS 改裝細節。

### belugaxl Airbus A330-743L

[Airbus 機型與動力說明](https://www.airbus.com/sites/g/files/jlcbta136/files/e26a91179e94ae7db2e694451b2ad9b6_EN-BelugaXL-EIS.pdf#page=1)、[駕駛艙](https://www.rynek-lotniczy.pl//img/20250316151923AirbusBelugaXLA330700TLSPiotrBozyk15kopia.jpg)及[A330／A340 飛控資料](https://d10x.airbus.com/wp-content/uploads/2024/02/A330-A340-Family-Digest-Of-Available-Enhancements-2024-Digital.pdf#page=31)支持以 A330 系列電子推力台為基礎。依[推力台位置圖](https://cockpitseeker.com/wp-content/uploads/goodies/ac/A330/330FCOM1.pdf#page=280)配置 IDLE、CL、FLX/MCT 與 TOGA，兩支反推扳片繞前側轉軸抬起。原照片下半部被平板遮住，桿頭背面和各凹槽的公尺尺寸借同系配置估製。

### dreamlifter Boeing 747-400 LCF

[Boeing 747 救援圖第 40 頁，747.8.5](https://www.boeing.com/content/dam/boeing/v2/airports/arff/arff747.pdf#page=40)和[NASA 的 747-400 座艙照片第 16 頁](https://ntrs.nasa.gov/api/citations/19990117006/downloads/19990117006.pdf#page=16)可定位四連推力桿。[747 飛航手冊正常起飛頁](https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=.PDF&FileName=Operations+-+Attachment+27+-+B747+Normal+Takeoff+Procedures-Master.PDF&ID=40422086#page=2)與[747-400 開關組件教材](https://www.scribd.com/document/468094743/b747-4-34-60-b1-e)將指令開關放在二、三號桿。模型採兩個 TO/GA 按片及四支獨立反推指把，保留淺色滾筒。反推按[747 系列連鎖說明](https://landrover.narod.ru/gershon/AIRPLANTANK/747-400_operations_manual.pdf#page=512)處理。內側按鍵沿用客機版資料，未確認 LCF 改裝後的零件編號。

### b763f Boeing 767-300F

[AeroSavvy 的 767 貨機機內採訪](https://aerosavvy.com/anatomy-freighter/)、[前方照片](https://aerosavvy.com/wp-content/uploads/2022/03/daytime-cockpit.jpg)與[NTSB AAR-20/02 圖 7](https://www.ntsb.gov/investigations/AccidentReports/Reports/AAR2002.pdf#page=30)可見雙桿外側下方的拇指 GA 開關、前方反推扳片和左側減速板。另以[757／767 模式資料](https://www.convectivedigital.com/wp-content/uploads/2026/01/757-767-Study-Guide-Jan-2-2026.pdf#page=227)區分起飛推力選擇與 GA。按鈕設於兩支握把外下側，起飛不由這兩鈕觸發。系統的 GA 類別只顯示導引，未重現實機復飛時自動油門可能接手的條件。

### b77f Boeing 777F

[Lufthansa Cargo 航程紀錄](https://www.lufthansa-cargo.com/pt/-/around-the-world-with-88-tons.-39)、[駕駛艙實拍](https://www.lufthansa-cargo.com/documents/9099914/9421251/1525429.jpeg/7d4eca2d-d47c-9b78-27d7-e5a563fd6fad?t=1562058401000)及[777 自動油門系統說明](https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=pdf&FileName=Human+Performance+14-Exhibit+14B-Autothrottle+Description+from+B777+FCOM-Master.pdf&ID=398713#page=4)可核對雙發配置及自動油門的解除條件。選兩個前向短行程 TO/GA 壓片，保留兩端面和寬指把，反推按套筒開啟後再進入加力區處理。[777 機組資料](https://crewserver1.piac.com.pk/Documents/Manual/B777/777.FCOM.REV46.With.Bulletin.84.R2.pdf#page=140)來自同系列，未用 777X 的套筒百分比推定本機的連鎖點。

### atr72f ATR 72-600F

[ATR 72-600F 型錄第 1 至 2 頁](https://www.atr-aircraft.com/wp-content/uploads/2022/06/ATR_Fiche72-600F-3.pdf)、[原廠座艙實拍](https://www.atr-aircraft.com/wp-content/uploads/2020/07/cockpit-ATR-75957MD-1024x682.jpg)和[動力桿扇形位置圖](https://skybrary.aero/sites/default/files/bookshelf/5419.pdf#page=25)能分辨左側雙動力桿與右側狀態桿。採 FI、TO 凹槽與 MAX PWR 前止擋，另在 FI 後方配置 GI 與反槳區。依[ATR 72 操作手冊 GA 按鈕圖](https://aviation-is.better-than.tv/atr72fcom.pdf#page=121)在左右外端設向內按的復飛導引鈕，兩桿下方有地面範圍提扣。反槳改變槳距，無噴射反推斗。舊型手冊只作控制原理參考，未核定貨機的電氣修訂和陣風鎖行程。

## Lockheed Galaxy

### c5a C-5A

[美國空軍國家博物館的機型沿革與規格](https://www.nationalmuseum.af.mil/Visit/Museum-Exhibits/Fact-Sheets/Display/Article/1232198/lockheed-c-5a-galaxy/)與[中央儀表台](https://www.jetphotos.com/photo/125704)可辨 TF39 時代的飛行台。參照[C-5A／B 飛行手冊索引](https://www.usaf-sig.org/index.php/references/downloads/4-technical-orders/38-type-specific/61-c-5-galaxy-lockheed)及[機組訪談](https://www.jalopnik.com/what-it-is-like-to-fly-the-americas-biggest-jet-the-ga-1727650088/)，保留左右各四桿、深色外柄和舊式動力帶指標。每支主桿新增前側提把和握軸，兩側同步。只示範地面反推，不重建內側空中反推或未見特寫的自動油門開關。

### c5b C-5B

[美國空中機動司令部的 A／B／C 與 M 規格](https://www.amc.af.mil/About-Us/Fact-Sheets/Display/Article/977534/c-5-abc-galaxy-and-c-5m-super-galaxy/)、[86-0015 全景](https://www.jetphotos.com/photo/5649225)及[機組對內側反推的說明](https://www.jalopnik.com/what-it-is-like-to-fly-the-americas-biggest-jet-the-ga-1727650088/)供核對四具 TF39 與左右雙台。保留 B 型灰色握把、配對調速台及儀表游標，提把與 C-5A 沿用同系列幾何。手動起飛指令只代表這次可驗證的握把操作，未確認每一批次的接通按鍵和反推解鎖時差。

### c5c C-5C

[美國空軍 2014 年專文及實機照片](https://www.amc.af.mil/News/Features/Display/Article/787687/travis-two-c-5cs-designed-to-haul-special-cargo/)與[洛克希德馬丁 AMP 改裝說明](https://news.lockheedmartin.com/2004-06-07-U-S-Air-Force-C-5-Fleet-to-Gain-Advanced-Capabilities-as-Lockheed-Martin-Begins-Avionics-Upgrade-Installations)用於核對航太運輸改裝及 AMP 時序。缺少可辨認為 C-5C 的完整桿頭特寫，借[86-0015 全景](https://www.jetphotos.com/photo/5649225)的雙排位置和[前板及中央台近照](https://www.flickr.com/photos/avgeekjoe/37144415092)的現代化面板。保留 TF39，拆開兩台共八個原本固定的前向小柄，未把 C-5M 換發後的反推時序套入本型。示範手推起飛。

### c5m C-5M Super Galaxy

[洛克希德馬丁產品卡及座艙照片](https://www.lockheedmartin.com/content/dam/lockheed-martin/aero/documents/c5/c5_product_card_m11-1132343a.pdf#page=2)、[前板及中央台近照](https://www.flickr.com/photos/avgeekjoe/37144415092)及[美國空軍試飛說明](https://www.edwards.af.mil/News/Article/395898/c-5m-super-galaxy-completes-developmental-testing-in-alaska-australia/)記錄 F138 換發、自動油門及反推測試。兩個四連台各有四個可提起的獨立小柄。保留 AMP 幾何和全玻璃駕駛艙，縮短示意展開時間。現有照片無法確認專用 TO/GA 壓鈕的安裝點，因此只讓主桿手動到起飛功率，不表示實機缺少自動油門。

## 安托諾夫大型運輸機

### an8 An-8

[安托諾夫機史](https://antonov.com/en/history/an-8)、[俄文技術資料](https://aerospacetech.ru/civil-aviation/an-8)與[保存機駕駛艙實拍](https://airwar.ru/image/idop/craft/an8/an8-15.jpg)可辨兩具 AI-20D 及駕駛席外側的雙油門。兩側各補兩道弧槽，MG、PMG、NOM 和起飛位作相對功率參考。沒有查到用獨立提柄連續選擇負推力的證據。降落時的槳葉阻力和飛行小距止擋解除未另做反槳控制。

### an12 An-12

[Logistics Cluster 的 An-12 裝載資料](https://logcluster.org/en/documents/antonov-12-cub)、[主儀表板](https://airwar.ru/image/idop/craft/an12/an12-12.jpg)及[An-12 飛行空氣動力教材](https://djvu.online/file/YDfR4BMn1Kcyp)供核對四發配置與槳葉低距限制。保留 AI-20 系列的兩側聯動油門，各有四支密排小柄，依各自軸距分隔弧形導板。小距止擋解除後能產生制動阻力，不據此加入可調反槳行程。NOM 為額定參考，非實測凹槽。

### an22 An-22

由[原廠機史](https://antonov.com/en/history/an-22)、[An-22A 駕駛艙](https://airwar.ru/image/idop/craft/an22/an22-15.jpg)與[UR-09307 正面視角](https://www.ruudleeuw.com/an22-cpit2.jpg)確認四具 NK-12MA、對轉槳組及中央淺色油門列。按四套動力而非八副轉子布置，採四條窄槽、飛行慢車參考及前後止擋。照片無法判明低距限制機構的內部細節，未加入反槳提扣、TO/GA 開關或單獨的對轉控制。

### an70 An-70

[Jane’s 機型資料存檔](https://janes.migavia.com/ukr/antonov/an-70.html)、[主儀表板正面](https://commons.wikimedia.org/wiki/File:Cockpit_of_Antonov_An-70_%281%29.jpg)、[座艙另一視角](https://commons.wikimedia.org/wiki/File:Cockpit_of_Antonov_An-70.jpg)可核對四組 D-27 與中央四個黃色握把。[哈爾科夫航空大學槳扇教材](https://dspace.library.khai.edu/xmlui/bitstream/handle/123456789/7675/Kravchenko.pdf?isAllowed=y&sequence=1#page=19)用於辨認槳扇構造。保留既有 SV-27 變距反推通道，四桿下設短折臂提扣，後段留出地面與反槳區。實機試製批次及提扣的內部連桿資料不足，扳片、FI 後行程和時間為功能示意。

### an124 An-124

[伏爾加－第聶伯航空規格表](https://www.volga-dnepr.com/en/fleet/an-124/ts/)、[正副駕駛席實拍](https://airwar.ru/image/idop/craft/an124/an124-12.jpg)與[Motor Sich D-18T 技術頁](https://motorsich.com/files/92-D-18T.pdf#page=2)可對照四發、寬間距中央油門與發動機反推裝置。四支主桿設雙折臂、深色指板及兩道黃條，拉起時配合外模反推裝置。未取得逐台作動時間或可辨認的起飛模式開關近照，採手推到起飛位。

### an225 An-225

[安托諾夫機史](https://antonov.com/en/history/an-225-mriya)、[駕駛席實拍](https://airwar.ru/image/idop/craft/an225/an225-9.jpg)、[D-18T 動力資料](https://motorsich.com/files/92-D-18T.pdf#page=2)及[安東諾夫機長對反推的說明](https://www.avianews.com/interestingaviation/2022/01/04/how_reverse_thrust_works_on_an225_mriya/)可辨六發佈局及落地反推。保留六支黃柄，最外兩支依原台縮短，各自調整反推柄轉軸高度。六組動作由共用通道示範，沒有推定所有操作情境均需六發同時反推。起飛用手推前止擋。

## 活塞與區域渦槳機

### an2 An-2

[安托諾夫機型沿革](https://www.antonov.com/en/history/an-2)、[駕駛艙照片](https://cdn.airlines-inform.ru/images/photos/upload/blog/08e/DSC_0136.jpg)及[An-2 飛行手冊](https://aviaport33.narod.ru/files/RLE_An-2.pdf#page=32)可區分單具 ASh-62 的寬橫握柄、槳距與混合比控制。只在油門行程旁補前後擋塊與弧形槽，槳距桿不隨之倒轉。此構型沒有可供展示的反槳控制或 TO/GA 按鈕，採手動起飛功率。

### an10 An-10

[原廠沿革與百人級設計](https://www.antonov.com/en/history/an-10)、[中央四組動力錶](https://i0.wp.com/cdn1.share.slickpic.com/u/IgorKolokolov/_1004/org/GN5Q5670/web.jpg)、[左側四連油門](https://i0.wp.com/cdn1.share.slickpic.com/u/IgorKolokolov/_1004/org/GN5Q5686/web.jpg)與[試飛回憶錄](https://ru.djvu.online/file/4fi85UyHLXHcG)支持四具 AI-20、兩席外側配置。兩台各四個較寬短柄，各補五片弧板及左右獨立鏡位。飛行慢車和額定參考借同系 An-12，照片不能核定角度。螺旋槳制動沒有延伸成主動反槳。

### an14 An-14

[安托諾夫 An-14](https://www.antonov.com/en/history/an-14)、[實機儀表板](https://www.opoccuu.com/an-14.29.jpg)和[艙內配置剖圖](https://cdn.airlines-inform.ru/images/review_list/upload/iblock/5f5/an-14-cutaway.jpg)顯示兩具 AI-14RF 活塞動力及偏左的密排操縱桿。按兩個小握把的間距做低矮弧槽，保留旁側調節件。照片無法確定每個止擋的形狀，採手動起飛與慢車兩端，未加反槳或復飛按鈕。

### an24 An-24

[安托諾夫 An-24](https://www.antonov.com/en/history/an-24)、[實機駕駛艙](https://cdn.airlines-inform.ru/images/photos/upload/blog/28d/DSC03499.jpg)、[An-24 飛行手冊](https://www.airwar2.ru/other/bibl/an24rle.pdf#page=152)可見 AI-24 系列雙桿、黑白握把及慢車限制件。設地面慢車 MG、飛行慢車 PMG、額定 NOM 及起飛參考。飛行小距止擋和槳葉制動不等於持續可調的反槳。未加入負行程，額定位置按示意比率。

### an28 An-28

[原廠機史](https://antonov.com/en/history/an-28)、[駕駛艙實拍](https://www.biysk-liceum.ru/odarennie-deti/proekty/Bel_avia/img/an/an28/cock.png)與[1985 年飛行手冊](https://ru.djvu.online/file/0Y7Z4WmqyGY6r)用於辨認 TVD-10B、可反槳的 AV-24AN 及跨越飛行慢車限制的提扣。把固定淺色件換成可抬起的短橫柄，雙桿經 FI 往後進地面區。前段另作 NOM 參考，未套用後期西方換發版的油門台。

### an38 An-38-100

[原廠 An-38 資料](https://www.antonov.com/en/history/an-38)、[Jane’s 機型資料](https://janes.migavia.com/ukr/antonov/an-38.html)、[駕駛艙實拍](https://bibimot.ru/uploads/posts/2023-01/2023-01-12_12-41-37.png)和[An-38-100 技術資料](https://ru.scribd.com/document/1100256203/Samolet-An-38-100-rukovodstvo-po-tekhnicheskoi-ekspluatatsii-c-2)對應雙 TPE331 構型。保留較寬的黃銅色滾紋柄，另設短金屬臂、黑色小筒與反槳區。與 An-28 共用跨過慢車限制的表達方法。不同發動機的燃油及槳距調節曲線未作等效換算。

### an140 An-140

[原廠客運型資料](https://antonov.com/en/history/an-140)、[實機駕駛艙](https://aviarf.ru/wp-content/uploads/2017/01/kabina-pilota-an-140-1-600x399.jpg)、[事故調查報告](https://asn.flightsafety.org/reports/2014/20140810_A140_EP-GPA.pdf#page=21)和[AV-140 與操縱系統資料](https://www.biysk-liceum.ru/odarennie-deti/proekty/Bel_avia/aircraftbuilding/an/an140/an140.html)供核對 TV3-117VMA-SBM1、可反槳螺旋槳及上提式解鎖。原本固定在上方的小柄拆出，讓細臂和帶深色環的高位橫筒向上扳動，再讓主桿後移。反槳角度及不同生產批次的聯鎖時間未核實。

## 軍用運輸與測繪衍生型

### an26 An-26

[安托諾夫機型史與規格](https://www.antonov.com/en/history/an-26)、[中央台近照](https://commons.wikimedia.org/wiki/File:Antonov_An-26%2C_Russia_-_Air_Force_AN1791345.jpg)和[飛行手冊](https://an-26.com/literature/an26rle.pdf#page=112)可對照兩具 AI-24VT 與中央雙握把。按淺色柄和旁邊的細桿間距加定位導片及飛行慢車參考，不把 RU-19 輔助噴射動力接到主油門。著陸後解除螺旋槳小距限制的操作不做成可持續加力的反槳拉桿。

### an30 An-30

[原廠測繪用途與機組資料](https://www.antonov.com/en/history/an-30)、[上層駕駛艙實拍](https://aviationsmilitaires.net/media/pictures/800px-Wizyta_An-30_w_Polsce_4.jpg)和[An-24、26、30 維護資料](https://an-26.com/TU-24/18-19/TU-18-2.pdf#page=134)可比對抬高的駕駛艙以及同系動力桿機構。沿用 An-26 的雙握把與低位滾筒，依上層駕駛台原軸重建兩道弧槽。以手推到前止擋表示起飛，不加手冊未顯示的反推柄。不同改裝批號的警告訊號門檻未納入。

### an32 An-32

[原廠機型說明](https://www.antonov.com/en/history/an-32)、[實機前艙照片](https://commons.wikimedia.org/wiki/File:An-32_cockpit_%2812573880933%29.jpg)與[An-32B 飛行手冊](https://ru.scribd.com/document/917775639/02-05-RLEY-An-32B)對應高置 AI-20DM。保留中央台較粗的拉臂及雙桿間距，按原轉軸做慢車、額定及起飛位。螺旋槳小距制動不另做噴射式反推，沒有可核實的獨立反槳拉柄。手冊屬 B 型，未涵蓋全部升級機。

### an132 An-132D

[原廠歷史](https://www.antonov.com/en/history/an-132d)、[正面實拍](https://achtungskyhawk.com/wp-content/uploads/2017/06/as_urexk_lbg_002.jpg)及[原廠計畫型資料](https://www.antonov.com/en/aircraft/an-132)用於區分配 PW150A 的示範機與後續提案。兩支左側動力桿各自加低位折臂提扣、地面區和反槳止擋，與右側狀態桿分開。[英國 AAIB 的 DHC-8-402 同系動力資料](https://www.gov.uk/aaib-reports/dhc-8-402-dash-8-g-ecoz-1-november-2009)只用來交叉確認飛行慢車概念。示範機提扣尺寸、解鎖角與後行程借同系估算，另以斜前方近景露出兩個提扣。

## 高置發動機噴射機

### an71 An-71

[原廠資料](https://www.antonov.com/en/history/an-71)、[博物館實機](https://commons.wikimedia.org/wiki/File:Antonov_An-71_Kiyv_2019_01.jpg)與[原型機照片及三視圖](https://testpilot.ru/rossiya/antonov/an-71/)顯示高翼雙主發與尾部助推配置，未找到能辨識桿頭的原型機內照。以[An-72 右席](https://commons.wikimedia.org/wiki/File:An-72-first-officer.jpg)作位置替代，兩個主發握把前設高位紅色小扳柄。D-436K 的反推操作和額定位參考借 An-72，RD-38A 不接反推。此處沒有證據支持把第三具發動機當作第三支同步油門。

### an72 An-72

[原廠規格](https://antonov.com/en/history/an-72)、[副駕駛側實拍](https://commons.wikimedia.org/wiki/File:An-72-first-officer.jpg)、[正面照片](https://jmodels.net/wp-content/uploads/2026/02/antonovan72-4.jpg)及[同系 An-74-200 飛行手冊](https://nzdr.ru/data/media/biblio/voentech/teh/avia/%D0%A1%D0%B0%D0%BC%D0%BE%D0%BB%D1%91%D1%82%D1%8B/tehavia117.pdf#page=19)供核對 D-36 雙桿與向上提的反推控制。寬淺色油門前有兩個紅色小握板，連桿向前折起。設慢車、額定參考和手動起飛。解鎖角借同系估算，未另做低速退出反推的自動程序。

### an74 An-74-200

[原廠型史](https://www.antonov.com/en/history/an-74)、[An-74-200 實拍](https://commons.wikimedia.org/wiki/File:Antonov_An-74-200%2C_Alliance_Avia_%28Yamal_Airlines%29_AN0191541.jpg)與[An-74-200 飛行手冊](https://nzdr.ru/data/media/biblio/voentech/teh/avia/%D0%A1%D0%B0%D0%BC%D0%BE%D0%BB%D1%91%D1%82%D1%8B/tehavia117.pdf#page=19)可比對黃色雙柄與反推操作。保持 D-36 共用邏輯，依本機向後突出的螢幕遮罩縮短前臂和掃角，高位紅柄抬起後帶動外模反推。額定參考比率、遮罩間隙與實機作動秒數未量測。

## D-436 區域噴射機

### an148 An-148-100

[原廠歷史和實機照片](https://www.antonov.com/en/history/an-148)、[前儀表板](https://www.avianews.com/airlines/planes/antonov_an148/kabina.jpg)和[Motor Sich D-436-148 規格](https://motorsich.com/files/90-D-436-148.pdf#page=2)可見雙發與雙黃色油門。依[An-148-100 標準規格 22-10-05](https://www.airwar.ru/other/bibl/an148.pdf#page=89)，兩個駕駛盤各有一個「2 КРУГ」復飛鈕。設在盤上內側，隨駕駛盤滾轉與俯仰，保留外側紅鈕。兩組金屬反推拉桿跟隨主桿。開關面位置為近似，模型只發出復飛導引，未處理自動油門的接通條件。

### an158 An-158

[原廠圖集及規格](https://antonov.com/en/aircraft/an-158-100)、[雙座](https://antonov.com/media/aircraft/cargo-gallery-476-1559648554827.jpg)和[發動機規格](https://motorsich.com/files/90-D-436-148.pdf#page=2)核對加長客機及同系列動力。沿用[前儀表板](https://www.avianews.com/airlines/planes/antonov_an148/kabina.jpg)和[An-148-100 控制系統資料](https://www.airwar.ru/other/bibl/an148.pdf#page=89)，採駕駛盤復飛鈕和中央雙柄。較高的主握把和前緣附加件保留，分離兩個前方反推小滾筒。沒有確認 An-158 每批盤上按鍵的顏色和配置。

### an178 An-178

[原廠資料與運輸艙](https://antonov.com/en/aircraft/an-178)、[原廠 2017 型錄](https://antonov.com/en/file/hADqQn7lEwEJs?inline=1)及[2015 年駕駛艙實拍](https://commons.wikimedia.org/wiki/File:Antonov_An-178_cockpit.jpeg)用於辨別運輸原型。實拍頁本次無法取回原圖，細部分布沿用前輪記錄和[前儀表板](https://www.avianews.com/airlines/planes/antonov_an148/kabina.jpg)。D-436-148FM 雙桿的反推臂向前避開加高的握把，盤上按鈕隨較寬的兩支駕駛盤移動。復飛導引借[An-148 同系資料](https://www.airwar.ru/other/bibl/an148.pdf#page=89)，未取得原型機的專用復飛或反推線路圖。

## 概念型例外

### c929 C929／CR929 展示艙

[研製方公開說明](https://eng.yakovlev.ru/press-centre/releases/premiere-demonstration-of-full-sized-mock-up-of-russian-chinese-cr929-has-taken-place-during-zhuhai-/)和[左側桿及儀表](https://image.thepaper.cn/www/image/12/294/40.jpg)只能確認公開展示艙的側桿、顯示器與雙主柄。主桿僅設 IDLE 和 MAX，展示用反推指板配合現有外模。未見定型飛行手冊、起飛定位或自動油門開關的可核對資料，採手動全前。反推機構、展開時間均屬概念表達。

### c939 C939

[項目報導](https://www.scmp.com/economy/china-economy/article/3262476/china-begins-work-new-c939-widebody-jet-going-bigger-and-bolder-after-c919s-success)與[原廠產品列表](https://sadri.comac.cc/cpfw/cpjs/)無法核實實機飛行台、照片或發動機控制規格。現有內景是展覽空間，無機組席及油門台。即使概念外模留有反推動畫，本組也不在展館加入航空器操作件，略過 thrust、反推與復飛關節。
