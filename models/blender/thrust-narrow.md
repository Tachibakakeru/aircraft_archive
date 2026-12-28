# 窄體與區域客機的起飛、重飛與反推

`tools/thrust_narrow.py` 在機內模型完成後替換原先和握把合併的固定拉桿。各機照片及機體圖表用來核對台座位置和外形，桿位及功能另查操縱資料。照片沿用 [前一輪逐型檢視](review-narrow.md) 的出處。新增零件均以程式建模，沒有使用原照片、手冊圖或文字作貼圖。

在「推力桿與定位槽」視角可看握把下方和反推扳片。軌道上的白線、凹口與斜肩標示行程端點及中間定位。手冊未列中間止點時，只做兩端限位。內藏凸輪、鎖銷及回彈力以可見輪廓和動作次序表示，按鍵直徑、行程、拉桿弧度與支臂間隙皆為展示近似。桿角資料用來分配相對行程，除另述外不代表模型按原角度轉動。

- `detent` 以桿位選取起飛推力。`button` 展示自動油門已可用時按鍵帶桿。`ga` 只切換指引顯示，推力仍由操作者控制。
- `lift` 的反推桿另繞小軸轉動，主桿保持慢車。`latch` 先提片，再帶主桿過慢車往後。`beta` 對應螺槳的地面變距及反槳區。`aft` 為後退與正推行程之比。
- 各引擎採聯動展示。反推鎖定、轉速、儀表與展開時間由共用檢視器處理，無獨立引擎失效、航機狀態或控制電腦模擬。未標明時間依據的機型採共用展示時間。連結中的訓練資料可能是非原廠鏡像或僅能查閱摘要，不能用於操作飛機。

### cs100 Airbus A220-100

早期 CS100 是雙桿、五屏的 C Series 佈局。按後側 TO/GA、提起前側解鎖片、主桿退入反推，作動依 CS300 同系資料。照片未量出開關行程。地面按鍵示範合併了人工預推與 ATS 接手。

[Bombardier CS100 早期實機](https://commons.wikimedia.org/wiki/File:Bombardier_CS100_%2823463394635%29.jpg)、[Airbus A220-100 機體資料](https://mediaassets.airbus.com/pm_38_945_945825-4xwkn1oo4y.pdf?fileName=a220-aircraft-characteristics-publication-acp-oct-2026.pdf#page=75)。[A220 操作資料，18-09-1](https://www.scribd.com/document/683804861/Ilovepdf-Merged)、[C Series 自動油門訓練資料](https://www.scribd.com/document/492445419/Airbus-A220-Technical-Training-Manual-Avionics-Bombardier-CSeries-CS300)、[CS300 熟悉訓練，開關位置](https://www.scribd.com/document/492445630/Airbus-A220-Technical-Training-Manual-General-Familiarization-Bombardier-CSeries-CS300)。

### cs300 Airbus A220-300

N3008J 的推力台在兩側輸入面板之間，拍攝時有文件遮蔽。依系統資料製作白色寬握把、前扳片、桿背按鍵與外側 A/T 解除頭。IDLE 至 MAX 之間無 A320 的 CL 槽。按鍵展示假設已能接通 ATS。

[JetBlue N3008J](https://commons.wikimedia.org/wiki/File:JetBlue_A220_-_cockpit.jpg)、[Airbus A220-300 機體資料](https://mediaassets.airbus.com/pm_38_945_945825-4xwkn1oo4y.pdf?fileName=a220-aircraft-characteristics-publication-acp-oct-2026.pdf#page=119)。[A220 操作資料，18-09-1](https://www.scribd.com/document/683804861/Ilovepdf-Merged)、[C Series 自動油門訓練資料](https://www.scribd.com/document/492445419/Airbus-A220-Technical-Training-Manual-Avionics-Bombardier-CSeries-CS300)、[CS300 熟悉訓練，開關位置](https://www.scribd.com/document/492445630/Airbus-A220-Technical-Training-Manual-General-Familiarization-Bombardier-CSeries-CS300)。

### a318 Airbus A318

低角度實拍清楚顯示兩支黑桿、兩側配平輪和弧面滑道。以同系 A320 的角度重建止點，CL 25°、FLX/MCT 35°、TOGA 45°，提片通過慢車止擋後可後退至 −20°。紅色側鍵保留為解除鍵外形，未作 TO/GA。

[A318 推力台近照](https://commons.wikimedia.org/wiki/File:Airbus_A318_Cockpit_%288605111142%29.jpg)、[Airbus A318 控制台](https://www.aircraft.airbus.com/sites/default/files/2023-02/Airbus-Commercial-Aircraft-ARFC-A318.pdf#page=2)。[PR-MBK 調查報告，推力桿角度圖](https://airsafe.com/events/reports/tam-2007-flt3054.pdf#page=65)、[CFM 反推鎖扣](https://www.scribd.com/document/620123249/ATA-71-80-Manual-CFM-320)。

### a319 Airbus A319

easyJet 左後方照片可見兩輪夾住並排黑色短桿。沿用 ceo 的五個主要桿位，為前方提片各做滑軌與下緣防滑條。握把直徑和桿背凸緣依比例估計，未分 CFM56 與 V2500 的推力曲線。

[easyJet A319-111](https://commons.wikimedia.org/wiki/File:Airbus-319-cockpit.jpg)、[Airbus A319 與 A319neo 駕駛艙視界](https://www.airbus.com/sites/g/files/jlcbta136/files/2023-05/Airbus-techdata-AC-A319_0523.pdf#page=172)。[PR-MBK 調查報告，推力桿角度圖](https://airsafe.com/events/reports/tam-2007-flt3054.pdf#page=65)、[CFM 反推鎖扣](https://www.scribd.com/document/620123249/ATA-71-80-Manual-CFM-320)。

### a320 Airbus A320

依 EC-HHA 核對兩側配平輪及中間雙槽，再依事故報告 TLA 圖建 0、25、35、45° 前推行程與 20° 反向行程。起飛／重飛由前推最前端選擇，反推前須提起前緣扳片。未還原內部凸輪及彈力。

[Vueling A320-214 EC-HHA](https://commons.wikimedia.org/wiki/File:Airbus_A320-214_Vueling_EC-HHA_cockpit_%285508849819%29.jpg)、[Airbus A320 與 A320neo 控制台](https://www.aircraft.airbus.com/sites/default/files/2023-02/Airbus-Commercial-Aircraft-ARFC-A320.pdf#page=2)。[PR-MBK 調查報告，推力桿角度圖](https://airsafe.com/events/reports/tam-2007-flt3054.pdf#page=65)、[CFM 反推鎖扣](https://www.scribd.com/document/620123249/ATA-71-80-Manual-CFM-320)。

### a321 Airbus A321

G-EUXG 可辨認下 ECAM 和雙 MCDU，推力台下部受取景限制。與 A320 共用黑握把、前提片、外側解除鍵及對應角度的實體凹槽。機身加長不改變此處桿位，未另推定獨有止點。

[British Airways G-EUXG](https://commons.wikimedia.org/wiki/File:Airbus_A321_cockpit_-_G-EUXG_British_Airways.jpg)、[Airbus A321 各型控制台](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2025-01/AC_A321_0624.pdf#page=437)。[PR-MBK 調查報告，推力桿角度圖](https://airsafe.com/events/reports/tam-2007-flt3054.pdf#page=65)、[CFM 反推鎖扣](https://www.scribd.com/document/620123249/ATA-71-80-Manual-CFM-320)。

### a319n Airbus A319neo

參考 ACJ319neo 的駕駛艙，客機版精確台座細節仍缺。neo 教材可核對 IDLE、CL、FLX/MCT、TOGA 次序與反推鎖扣，採家族弧槽與提片。未按公務機照片推定特定航司改裝。

[Global Jet ACJ319neo，序號 10897，第 19 頁](https://globaljet.aero/sites/default/files/2024-05/Airbus%20ACJ319%20Neo_sn10897.pdf#page=19)、[Airbus A319neo 控制台](https://www.airbus.com/sites/g/files/jlcbta136/files/2023-05/Airbus-techdata-AC-A319_0523.pdf#page=375)。[A320 飛安調查圖解](https://airsafe.com/events/reports/tam-2007-flt3054.pdf#page=65)、[neo 推力桿資料](https://studylib.net/doc/28502997/ata-70-pw-320-neo-pdf-free)。

### a320n Airbus A320neo

LATAM 照片用於對照新一代面板與中央短桿比例。與 ceo 共用桿角，保留 IDLE 互鎖、前緣可提式反推片及側面紅鍵。未用角度直接推算 LEAP 或 PW 的 N1。

[LATAM Brasil A320neo，aeronauticapy.com](https://www.flickr.com/photos/141623095@N04/30556856270/)、[Airbus A320neo 規格](https://www.aircraft.airbus.com/en/aircraft/a320-family/a320neo)。[A320 飛安調查圖解](https://airsafe.com/events/reports/tam-2007-flt3054.pdf#page=65)、[neo 推力桿資料](https://studylib.net/doc/28502997/ata-70-pw-320-neo-pdf-free)。

### a321n Airbus A321neo

Transavia 交機照核對中央台、配平輪及螢幕相對位置。按 neo 操縱資料保留兩段中間定位與最前端 TOGA，雙提片解鎖後共同行經慢車。照片不足以判讀內部開關位置。

[Transavia 首架交機，Simone Chellini／Airways](https://www.airwaysmag.com/legacy-posts/transavia-first-a321neo)、[Airbus A321neo 駕駛艙視界](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2023-02/Airbus-techdata-AC_A321_0322%2520%282%29.pdf#page=199)。[A320 飛安調查圖解](https://airsafe.com/events/reports/tam-2007-flt3054.pdf#page=65)、[neo 推力桿資料](https://studylib.net/doc/28502997/ata-70-pw-320-neo-pdf-free)。

### a321xlr Airbus A321XLR

澳航首航實拍可辨識兩座間的控制台。依 A321neo 家族共用前向三個功率止點、零位及反推行程，保留雙紅色解除頭。未見 XLR 因增程油箱更改推力桿位的證據。

[Qantas 首航報導，第二張實拍](https://50skyshades.com/news/airlines/qantas-a321xlr-fleet-takes-to-the-skies-with-first-commercial-flights)、[Airbus XLR 控制台](https://www.aircraft.airbus.com/sites/default/files/2023-02/Airbus-tech-data-ARFC_A321_NEO_XLR_MAR2022.pdf#page=2)。[A320 飛安調查圖解](https://airsafe.com/events/reports/tam-2007-flt3054.pdf#page=65)、[neo 推力桿資料](https://studylib.net/doc/28502997/ata-70-pw-320-neo-pdf-free)。

### b736 Boeing 737-600

調查報告照片顯示配平輪與中央下屏。採 NG 共通控制架，米白橫握把下方設 TO/GA 鍵，前置雙臂另向上後方提起。反推止點資料來自 -700／800／900 手冊，無 -600 內部閂件尺寸。

[Boeing NG 規劃圖 §2.2.1](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737NG_REV_C.pdf#page=30)、[瑞典事故調查委員會第 12 頁圖 4](https://shk.se/download/18.2d6f089b18faca29dc81cf24/1699873195263/RL2010_08e.pdf#page=12)。[737 NG 操作手冊 7.20.16](https://toulouse747.com/wp-content/uploads/2018/12/Boeing-B737-700-800-900-Operations-Manual.pdf#page=736)、[英國 AAIB，G-TAWD 反推止點](https://assets.publishing.service.gov.uk/media/698c54d69db95e3291140b74/Boeing_737-8K5_G-TAWD_12-24.pdf#page=15)、[737 推力桿與開關](https://arvb.net/vault/B737-Engines)。

### b737 Boeing 737-700

本條是 -700。照片及手冊對照橫握把、配平輪和兩支正推桿。TO/GA 鍵跟隨主桿，反推拉桿以獨立軸抬起，正推保持連續。未把反推一、二段標成正推卡槽。

[Boeing NG 機型表](https://www.boeing.com/commercial/737ng)、[Ralf Roletschek 拍攝的 -700](https://commons.wikimedia.org/wiki/File:Cockpit-737-700-by-RalfR.jpg)。[737 NG 操作手冊 7.20.16](https://toulouse747.com/wp-content/uploads/2018/12/Boeing-B737-700-800-900-Operations-Manual.pdf#page=736)、[英國 AAIB，G-TAWD 反推止點](https://assets.publishing.service.gov.uk/media/698c54d69db95e3291140b74/Boeing_737-8K5_G-TAWD_12-24.pdf#page=15)、[737 推力桿與開關](https://arvb.net/vault/B737-Engines)。

### b738 Boeing 737-800

N734MA 與 G-TAWD 分別用作座艙及反推機構依據。握把下做可按壓的 TO/GA 與端面解除頭，反推從收起經互鎖再往後提。共用時序合併反推 1、2 與最大反推間的連續行程。

[Boeing NG 機型表](https://www.boeing.com/commercial/737ng)、[Miami Air International N734MA](https://commons.wikimedia.org/wiki/File:The_Flight_Deck_of_the_Boeing_737-800._%282956276002%29.jpg)。[737 NG 操作手冊 7.20.16](https://toulouse747.com/wp-content/uploads/2018/12/Boeing-B737-700-800-900-Operations-Manual.pdf#page=736)、[英國 AAIB，G-TAWD 反推止點](https://assets.publishing.service.gov.uk/media/698c54d69db95e3291140b74/Boeing_737-8K5_G-TAWD_12-24.pdf#page=15)、[737 推力桿與開關](https://arvb.net/vault/B737-Engines)。

### b739 Boeing 737-900

N302AS 全景可見中央推力台及雙輪，採 NG 共通槽座、推桿底部雙鍵和獨立反推橫把。照片是早期 -900，未據此重建 -900ER 特定改裝，互鎖解除角為示意。

[Boeing NG 機型表](https://www.boeing.com/commercial/737ng)、[Alaska N302AS，文中第 5 張，非 ER](https://community.infiniteflight.com/t/the-front-pilot-cockpit-looking/861148)。[737 NG 操作手冊 7.20.16](https://toulouse747.com/wp-content/uploads/2018/12/Boeing-B737-700-800-900-Operations-Manual.pdf#page=736)、[英國 AAIB，G-TAWD 反推止點](https://assets.publishing.service.gov.uk/media/698c54d69db95e3291140b74/Boeing_737-8K5_G-TAWD_12-24.pdf#page=15)、[737 推力桿與開關](https://arvb.net/vault/B737-Engines)。

### b37m Boeing 737 MAX 7

Farnborough 試飛機照片可見兩側暗色輪與雙桿，搭配參展紀錄辨別機型。沿用 MAX 成對 TO/GA 按鈕，反推以抬桿經互鎖展示。機械止點另借 NG 報告，未主張試飛機等同交付規格。

[2018 Farnborough 駕駛艙照](https://commons.wikimedia.org/wiki/File:737_Max_Cockpit.jpg)、[Boeing MAX 機型表](https://www.boeing.com/commercial/737max)、[波音當年參展紀錄](https://boeing.mediaroom.com/2018-07-09-Boeing-to-Showcase-the-Future-of-Aerospace-at-Farnborough-International-Airshow)。[737 MAX FCOM 公開轉載](https://studylib.net/doc/28408968/737max-fcom)、[737-800 反推互鎖圖](https://assets.publishing.service.gov.uk/media/698c54d69db95e3291140b74/Boeing_737-8K5_G-TAWD_12-24.pdf#page=15)。

### b38m Boeing 737 MAX 8

XA-MAG 實拍可辨識四大屏下的白色握把與配平輪。TO/GA 可按入、反推雙臂可提起，主桿無 Airbus 中間定位。逆推止點順序比照 NG，沒有用 NG 的液壓圖推定 LEAP 作動速度。

[Aeroméxico XA-MAG，Eduardo Perusquia Jr.](https://www.jetphotos.com/photo/8899205)、[Boeing MAX 機型表](https://www.boeing.com/commercial/737max)、[攝影者貼文與照片預覽](https://community.infiniteflight.com/t/aeromexico-737-max-8-welcome-event-pictures-xa-mag/194164)。[737 MAX FCOM 公開轉載](https://studylib.net/doc/28408968/737max-fcom)、[737-800 反推互鎖圖](https://assets.publishing.service.gov.uk/media/698c54d69db95e3291140b74/Boeing_737-8K5_G-TAWD_12-24.pdf#page=15)。

### b39m Boeing 737 MAX 9

Alaska 首航實拍用於核對底座相對操縱柱的位置。採 MAX 的 TO/GA 模式及雙反推拉桿，與 -8 共用相同握把下按鍵。照片未顯示內側連桿及棘輪。

[Boeing MAX 機型表](https://www.boeing.com/commercial/737max)、[Alaska Airlines 首班商業航班，Brian M. Westbrook 攝](https://www.geekwire.com/2021/like-fly-land-alaska-airs-first-commercial-737-max-9-flight/)。[737 MAX FCOM 公開轉載](https://studylib.net/doc/28408968/737max-fcom)、[737-800 反推互鎖圖](https://assets.publishing.service.gov.uk/media/698c54d69db95e3291140b74/Boeing_737-8K5_G-TAWD_12-24.pdf#page=15)。

### b3xm Boeing 737 MAX 10

依航展試飛機照片與 MAX 共通佈局保留雙桿及兩側端鍵。推力架採 -8 同系下壓鍵與獨立反推支臂，不另增加飛測設備開關。無量產 -10 分解圖可核實按鍵突出量。

[UK Aviation News，Nick Harding 拍攝的 Farnborough 試飛機](https://ukaviation.aero/boeing-737-10-up-close-and-personal-in-pictures/)、[Boeing MAX 機型表](https://www.boeing.com/commercial/737max)、[Aviation Week 的四型共通性說明](https://aviationweek.com/aerospace/gallery-inside-boeing-737-10-paris)。[737 MAX FCOM 公開轉載](https://studylib.net/doc/28408968/737max-fcom)、[737-800 反推互鎖圖](https://assets.publishing.service.gov.uk/media/698c54d69db95e3291140b74/Boeing_737-8K5_G-TAWD_12-24.pdf#page=15)。

### b752 Boeing 757-200

-200 全景確認中央雙桿。桿下外側做成左右相向按入的 GA 開關，搭配前置長臂反推橫把。起飛由模式面板選擇推力，這裡僅觸發 GA 指引。細部位置比照 NTSB 所攝 767，未模擬自動重飛增推。

[Boeing 757 規劃圖 §2.2.1](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/757_Rev_H.pdf#page=20)、[757-200 駕駛艙全景](https://commons.wikimedia.org/wiki/File:Boeing_757-200_flight_deck.jpg)。[757 操作手冊，頁 895](https://www.manualslib.com/manual/4369829/Boeing-757-200.html)、[NTSB 圖 7，767 同系握把底部實拍](https://www.ntsb.gov/investigations/AccidentReports/Reports/AAR2002.pdf#page=30)、[IPIAAM 引用的 757-200 起飛 EPR 操作](https://ipiaam.cv/documento/opendoc/1668087317_en.pdf#page=48)。

### b753 Boeing 757-300

Condor D-ABOA 全景核對雙桿台與兩側操作區。依 -200 手冊共用外側 GA 開關及獨立反推支臂，與 737 的起飛／重飛雙用鍵分開。按鍵外形借 767 同系實拍，未模擬不同引擎的 EPR 或 N1 選擇。

[Boeing 757 規劃圖 §2.2.2](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/757_Rev_H.pdf#page=21)、[Condor D-ABOA，JHenryW 攝](https://commons.wikimedia.org/wiki/File:Boeing_757-300_Cockpit.JPG)。[757 操作手冊，頁 895](https://www.manualslib.com/manual/4369829/Boeing-757-200.html)、[NTSB 圖 7，767 同系握把底部實拍](https://www.ntsb.gov/investigations/AccidentReports/Reports/AAR2002.pdf#page=30)、[IPIAAM 引用的 757-200 起飛 EPR 操作](https://ipiaam.cv/documento/opendoc/1668087317_en.pdf#page=48)。

### e170 Embraer 170

J-AIR 實拍用於核對推力桿在兩組輸入設備之間的位置。依 E190 同代資料設 IDLE、TO/GA、MAX，另做兩枚側鍵及反推解鎖扳片。借用 E190 的角度比例，未核實 CF34-8E 的實物止擋尺寸。

[伊丹 J-AIR 機庫開放日，E170 側視及全景](https://trico.jal.com/instantarticle/jaltalk/257898/)、[J-AIR 機型資料](https://www.jair.co.jp/about/kizai.html)。[E190 推力台與反推扳片](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Embraer_190-Powerplant.pdf#page=5)、[CF34 培訓圖，桿角](https://www.aviationconsultantsworldwide.com/E190Engines.pdf#page=11)、[自動飛行系統，TO 模式](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Embraer_190-Automatic_Flight_System.pdf#page=46)。

### e175 Embraer E175

SP-LIN 的直視照片可辨識寬白握把與分離桿身。TO/GA 按鈕在自動油門可用時帶桿至定位，保留再推至 MAX 的餘量。反推提片另動，解鎖後主桿退過 MIN REV。以 E190 資料補足桿角。

[LOT SP-LIN，Oleg Belyakov](https://commons.wikimedia.org/wiki/File:Cockpit_of_LOT_Embraer_ERJ-175LR_\(SP-LIN\).jpg)、[Embraer E175](https://www.embraer.com/e-jets/e175/en/)。[E190 推力台與反推扳片](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Embraer_190-Powerplant.pdf#page=5)、[CF34 培訓圖，桿角](https://www.aviationconsultantsworldwide.com/E190Engines.pdf#page=11)、[自動飛行系統，TO 模式](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Embraer_190-Automatic_Flight_System.pdf#page=46)。

### e190 Embraer 190

照片可見並排白握把及下方細桿。依培訓資料以 22° 為 IDLE、75° 為 TO/GA、85° 為 MAX，另做 12° 和 0.5° 對應的反推軌道凹位。按鍵只帶至 TO/GA，未重現 MAX REV 放手回彈。

[實機全景](https://commons.wikimedia.org/wiki/File:Cabine_do_Embraer_190.jpg)、[Embraer E190](https://www.embraer.com/e-jets/e190/en/)。[E190 推力台與反推扳片](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Embraer_190-Powerplant.pdf#page=5)、[CF34 培訓圖，桿角](https://www.aviationconsultantsworldwide.com/E190Engines.pdf#page=11)、[自動飛行系統，TO 模式](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Embraer_190-Automatic_Flight_System.pdf#page=46)。

### e190e2 Embraer E190-E2

E2 照片可見寬屏下的淺色橫向握把。二手角度表列 22、75、82°，依此改變 TO/GA 至 MAX 的剩餘距離，解除扳片後留出 21.5° 相對反推行程。E2 的 82° 尚無原廠圖複核，開關位置借 E1。

[Joeri Veenhuizen 標為 E190-E2 的正面照片](https://www.flickr.com/photos/149435974%40N04/43563992552)、[E190-E2 規格](https://www.embraer.com/media/e5whgknk/e190-e2_spec.pdf)。[E190-E2 推力角表，二手訓練彙整](https://v1prep.com/library/ejet-engines-and-apu.html)、[E190 扳片原理](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Embraer_190-Powerplant.pdf#page=5)、[E1 自動油門模式](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Embraer_190-Automatic_Flight_System.pdf#page=46)。

### e195e2 Embraer E195-E2

實拍可核對四屏和推力台相對位置。以 E190-E2 的 75／82° 資料配置按鍵目標和最大止擋，前緣提片與主桿同動。未取得 -195 專屬角度表，未演算 PW1900G 的 ATTCS 或備用推力。

[EneasMx 的 E195-E2 照片](https://commons.wikimedia.org/wiki/File:Embraer_E195-E2_cockpit.jpg)、[Embraer E195-E2 規格](https://embraer.com/media/ue1bdfnq/e195-e2-spec-1.pdf)。[E190-E2 推力角表，二手訓練彙整](https://v1prep.com/library/ejet-engines-and-apu.html)、[E190 扳片原理](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Embraer_190-Powerplant.pdf#page=5)、[E1 自動油門模式](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Embraer_190-Automatic_Flight_System.pdf#page=46)。

### crj700 Bombardier CRJ700

左座照片顯示低位中央台，雙桿空間另比對 -900 全景。設 IDLE、CLB、TOGA 和 MAX，側鍵只選飛行指引，實際推力由手推。前方另設扁頭反推把，後下方保留關車鎖扣外形。各槽間距按比例估計。

[Olivier Cabaret 的 CRJ700 左座近照](https://www.flyradius.com/bombardier-crj700/cockpit-flight-deck)、[原廠 CRJ700 規格](https://mhirj.com/themes/bca/pdf/DDBC0550_May2019_CRJ700_WebFactsheet_En_V4.pdf#page=2)。[CRJ700／900 動力系統](https://www.scribd.com/document/762554928/CRJ-700-900)、[FCOM，CLB、TOGA、MAX](https://www.scribd.com/document/688635287/FCOM-Rev-11)、[CRJ700 FCOM 反推時主桿鎖定](https://fr.scribd.com/doc/219042130/CRJ-700-FCOM)。

### crj900 Bombardier CRJ900

實拍可見淡色握把和左右操作區。依 700／900 系統說明共用四個前推位置和獨立反推拉桿，保留 TOGA 至 MAX 的超行程。未將 FLEX 當成另一機械槽，側鍵行程與止擋角度屬示意。

[Ralf Roletschek 的 CRJ900 全景](https://commons.wikimedia.org/wiki/File:Bombardier-crj-900-cockpit-by-RalfR.jpg)、[MHIRJ CRJ900 規格](https://www.mhirj.com/themes/bca/pdf/MHIRJ_Factsheet_CRJ900_EN_web.pdf#page=2)。[CRJ700／900 動力系統](https://www.scribd.com/document/762554928/CRJ-700-900)、[FCOM，CLB、TOGA、MAX](https://www.scribd.com/document/688635287/FCOM-Rev-11)、[CRJ700 FCOM 反推時主桿鎖定](https://fr.scribd.com/doc/219042130/CRJ-700-FCOM)。

### c909 COMAC C909 (ARJ21)

武漢 ARJ21 照片能辨認中央白色雙握把。商飛早期模擬機報導記載前推至 TO/GA，專利背景說明油門桿地面慢車鎖，因此採前推定位、解鎖片與主桿後移。專利主體是試驗限動器，本模型僅用其背景，沒有安裝試驗裝置。量產扳片輪廓、額外止點及按鍵未核實，ATTCS 不能單獨證明設有 TO/GA 鍵。

[新華社肖藝九，2024 年 10 月武漢天河機場 ARJ21 座艙](https://www.newsgd.com/node_1299786306/c844a537f0.shtml)、[商飛命名公告](https://english.comac.cc/news/latest/202411/20/t20241120_7396558.shtml)、[GE CF34-10A 與反推組件](https://www.geaerospace.com/sites/default/files/datasheet-CF34-10A.pdf#page=1)。[商飛試飛員模擬機操作](https://sc.comac.cc/dzzz/data/5/201001.pdf#page=6)、[慢車鎖技術背景，CN203601573U](https://patentimages.storage.googleapis.com/9d/70/52/0c24cdd7a2db16/CN203601573U.pdf#page=3)、[民航局 ATTCS 專用條件](https://www.caac.gov.cn/XXGK/XXGK/BZGF/ZYTJHHM/201511/P020151103341386019864.pdf#page=1)。

### c919 COMAC C919

B-919A 照片由後方向前拍，座椅遮住部分台座。依試飛訓練課件做兩組正推握把、背負式反推小桿、兩枚 TO/GA 和外端解除頭。慢車提起後有互鎖，採課件等待值 2.6 秒示意展開。課件是公開轉載，模型未複製電子鎖閾值、獨立伺服及監控迴路。

[中新社孫自法，首架交付機 B-919A](https://www.ecns.cn/hd/2022-12-09/detail-ihchpurs8876255.shtml)、[東航接收機的五面 15.4 吋螢幕與側桿](https://m.thepaper.cn/newsDetail_forward_21094261)、[CFM LEAP-1C 交付資料](https://www.cfmaeroengines.com/press-articles/cfm-delivers-first-leap-1c-to-comac)。[試飛機組動力裝置課件轉載，正反推桿及按鈕](https://www.renrendoc.com/paper/270498078.html)、[反推慢車互鎖及 2.6 秒等待](https://www.renrendoc.com/paper/287093594.html)、[獨立模擬器的推力台對照](https://docs.fycyc.com/knowledge-center/c919/cockpit/pedestal/tcq/)。

### q400 Bombardier Dash 8 Q400

NextGen 全景能區分左側動力桿和右側條件桿。做握把下雙扳片、盤側 GA 鍵、FLIGHT IDLE 與 RATING 槽，額定點後留緊急增力行程。提片後向後進入 β／反槳。未模擬槳距調速器、條件桿額定模式切換或扭矩限制。

[Q400 NextGen 正面全景](https://commons.wikimedia.org/wiki/File:Q400_NextGen_aircraft_cockpit.jpg)、[De Havilland 400 系列規格表](https://dehavilland.com/wp-content/uploads/2025/03/DHC_Dash8_Spec-Sheet_v10_DIGITAL.pdf#page=2)。[動力台圖與反槳範圍](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Q400-Power_Plant.pdf#page=30)、[RATING 後超行程](https://www.scribd.com/document/435904708/Q400-MTM-Vol2-ePub-r04)、[印度 AAIB，VT-SUL 的 GA 開關](https://www.aaib.gov.in/Reports/2017/Serious%20Incident/Accepted%20Report%20VT-SUL.pdf#page=21)。

### atr42 ATR 42

以 -600 為準，原廠航段照片只見部分中央台，舊 -300 只輔助辨識位置。按 ATR 資料製作左側雙動力桿、GA 鍵、FI 鎖扣、TO 槽及前方功率斜坡終點。GI 與最大反槳置於後移範圍，實際力矩及鎖扣輪廓未核實。

[曼谷降落實拍](https://www.atr-aircraft.com/wp-content/uploads/2021/04/Touchdown-bangkok-1024x768.jpg)、[ATR 42-600 規格](https://www.atr-aircraft.com/regional-mobility/regional-aircraft/atr-42-600/)。[ATR 76-30 訓練資料，TO 槽與功率斜坡](https://www.scribd.com/document/925377332/ATR-76-301-Rev02)、[PIA ATR 標準程序，重飛按鈕](https://crewserver1.piac.com.pk/Documents/Manual/ATR42/ATR.SOP.ED6.REV1.NOV.2024.pdf#page=112)。

### atr72 ATR 72-600

ATR 原廠照片可對照深色動力桿和右側條件桿的位置。共用 -600 系列 FI、TO 與 MAX PWR 順序，拉起扳片後向 GI 和反槳方向後移。GA 只給重飛指引，未把機組手動推至定位的動作自動化。未建模各段扭矩與飛行慢車電鎖的故障狀態。

[原廠座艙全景、夜間與右座特寫](https://www.atr-aircraft.com/innovation/cockpit/)、[ATR 72-600 規格](https://www.atr-aircraft.com/regional-mobility/regional-aircraft/atr-72-600/)。[ATR 76-30 訓練資料，TO 槽與功率斜坡](https://www.scribd.com/document/925377332/ATR-76-301-Rev02)、[PIA ATR 標準程序，重飛按鈕](https://crewserver1.piac.com.pk/Documents/Manual/ATR42/ATR.SOP.ED6.REV1.NOV.2024.pdf#page=112)。

### bae146 BAe 146

依調查報告的 146 駕駛艙確認中央四桿。外側 1、4 號握把的 TMS 解除鍵保留靜態外形。紅色 GA 按鈕隨兩座操縱盤運動，啟動指引時不改四桿推力。此型靠尾部減速板，無反推。按鍵細節由模擬手冊補足，未重現第一次解除自動駕駛、再次選擇 GA 的邏輯或襟翼限制。

[挪威調查報告圖 4，印刷頁 15](https://nsia.no/Aviation/Aviation/Published-reports/2012-04-eng?attach=1&pid=SHT-Report-ReportFile#page=16)、[EASA 型別資料](https://www.easa.europa.eu/sites/default/files/dfu/TCDS_EASA.A.182_BAe_146_Avro_146RJ_Iss_03_20150115.pdf#page=7)。[操縱盤上 GA 鍵，Just Flight 模擬手冊頁 27](https://downloads.justflight.com/products/JFF004045/146_Professional_XP12_manual.pdf#page=27)、[外側油門的 TMS 按鈕，模擬手冊](https://hangar45.net/wp-content/uploads/2025/01/146_Professional_MSFS_manual.pdf#page=167)、[英國 AAIB 5/2009，無反推的設計](https://assets.publishing.service.gov.uk/media/5422eb10e5274a1314000055/5-2009_EI-CZO.pdf#page=44)。

### b717 Boeing 717

N938AT 照片可見黑色雙桿及兩側輸入面板。依 717 訓練資料另建兩個 GA 鍵和上提式反推把，保留互鎖行程。GA 僅示範指引，未將按鍵當起飛選擇器，未複製 AUTO FLIGHT 自動推力或 EEC 保護邏輯。

[N938AT 駕駛艙實拍](https://commons.wikimedia.org/wiki/File:N938AT_Boeing_717_flight_deck.jpg)、[Boeing 歷史產品資料](https://www.boeing.com/content/dam/boeing/v2/company/history/pdf/Boeing_Products.pdf#page=4)。[717 技術培訓，油門台與雙 GA 按鈕](https://www.scribd.com/doc/39928606/b717)、[模擬器自動飛行模式補充](https://docs.tfdidesign.com/717/systems-guide)。
