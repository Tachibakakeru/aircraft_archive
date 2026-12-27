# 區域客機與商飛客機的駕駛艙

`tools/deck_regional.py` 的 `build(o, k)` 只建立駕駛艙。九個機型共用五種有照片依據的儀表及中央台配置。名稱依圖鑑 ID，C919 為單走道幹線客機。手工放樣窗柱、頂棚、座椅、盤柱和手柄，照片僅供觀察，未嵌入照片、商標或廠商面板圖。

## 逐型依據

下表的照片均曾開圖對照。「同系」指出另借了哪一型的角度。機型規格用於確認版本與航電組合，實際座艙尺寸、選配與各扳鈕位置仍有近似。

| 機型 | 照片及適用範圍 | 規格與建模取捨 |
|---|---|---|
| E170 `e170` | [伊丹 J-AIR 機庫開放日，E170 側視及全景](https://trico.jal.com/instantarticle/jaltalk/257898/)。站內 E170 條目實際配的是 E175。 | [J-AIR 機型資料](https://www.jair.co.jp/about/kizai.html)、[Primus Epic 初次認證與五面 10 × 8 吋螢幕](https://www.aviationtoday.com/2004/04/01/scan-11/)。中間一面引擎儀表，左右各一對直式螢幕。雙拱駕駛盤、斜角遮光罩、居中的低推力台及右後側襟翼柄。尾段電台採用 E190 範例，伊丹所見機體此處可為空白蓋板。 |
| E175 `e175` | [LOT SP-LIN，Oleg Belyakov](https://commons.wikimedia.org/wiki/File:Cockpit_of_LOT_Embraer_ERJ-175LR_\(SP-LIN\).jpg)，由中央台下方向前。另以 E170、E190 照片補被前景遮住的部分。 | [Embraer E175](https://www.embraer.com/e-jets/e175/en/)、[Honeywell E170／190 系統概覽](https://www.honeywellaerospace.com/content/dam/aerobt/en/documents/learn/platforms/airlines-%26-cargo/infographics/Embraer-170-190-ig.pdf)。以照片中的上揚雙臂、向下外展握把、淺色推力柄、備用儀表及中央窗柱為準，與 E170 共用第一代配置。 |
| E190 `e190` | [實機全景](https://commons.wikimedia.org/wiki/File:Cabine_do_Embraer_190.jpg)，可辨認中央台後段、雙鍵盤、左側黑黃把手及腳蹬。 | [Embraer E190](https://www.embraer.com/e-jets/e190/en/)、[Honeywell E-Jets 航電升級說明](https://www.honeywellaerospace.com/content/dam/aerobt/en/documents/landing-pages/brochures/6937-E-Jets-NGFMS-Brochure-revised-1-2023.pdf)。採第一代五面配置，中央螢幕兩側保留備用儀表與起落架柄。照片左上可見的抬頭顯示器未列入家族共用件。 |
| E190-E2 `e190e2` | [Joeri Veenhuizen 標為 E190-E2 的正面照片](https://www.flickr.com/photos/149435974%40N04/43563992552)。拍攝機的交付狀態未核實。站內條目則為同系 E195-E2。 | [E190-E2 規格](https://www.embraer.com/media/e5whgknk/e190-e2_spec.pdf)、[Primus Epic 2 航電](https://assets.informa.com/digitaleditions/BCA/BCA_201605.pdf#page=73)。四面橫式螢幕，中央只留窄列備用表、旋鈕與起落架柄。保留 E-Jet 盤柱、雙鍵盤與白色推力柄，改用照片可見的後段按鍵組。 |
| E195-E2 `e195e2` | [EneasMx 的 E195-E2 照片](https://commons.wikimedia.org/wiki/File:Embraer_E195-E2_cockpit.jpg)，機身識別牌 XA-MXA。可見頂板、左右窗柱把手和四面螢幕。中央台部分被紙張遮住，另對照上列 E190-E2。 | [Embraer E195-E2 規格](https://embraer.com/media/ue1bdfnq/e195-e2-spec-1.pdf)、[E2 規劃手冊及型號對照](https://www.embraer.com/media/vmsjxvk5/e-jets-e2_apm_e-jetse2.pdf#page=9)。與 E190-E2 共用四面配置。兩內側畫面借用網站的綜合導航與推力顯示。 |
| CRJ700 `crj700` | [Olivier Cabaret 的 CRJ700 左座近照](https://www.flyradius.com/bombardier-crj700/cockpit-flight-deck)，另用 CRJ900 全景補右座及頂板。 | [原廠 CRJ700 規格](https://mhirj.com/themes/bca/pdf/DDBC0550_May2019_CRJ700_WebFactsheet_En_V4.pdf#page=2)。Pro Line 4 六面配置，兩面中央屏上移，備用姿態儀夾在其間。窄艙、平底 U 形盤、直立檢查單夾、左側轉向把、低置雙推力柄。 |
| CRJ900 `crj900` | [Ralf Roletschek 的 CRJ900 全景](https://commons.wikimedia.org/wiki/File:Bombardier-crj-900-cockpit-by-RalfR.jpg)，站內 CRJ700 配圖同源。 | [MHIRJ CRJ900 規格](https://www.mhirj.com/themes/bca/pdf/MHIRJ_Factsheet_CRJ900_EN_web.pdf#page=2)、[六面顯示器資料](https://www.airport-technology.com/projects/crj900/)。沿用 CRJ700 六面板及雙直立盤柱，按照片安排推力台後的雙電台與分排旋鈕。中央右屏借用網站多功能顯示頁，未重製 EICAS 各頁。 |
| C909 `c909` | [新華社肖藝九，2024 年 10 月武漢天河機場 ARJ21 座艙](https://www.newsgd.com/node_1299786306/c844a537f0.shtml)（[武漢市政府刊圖](https://english.wuhan.gov.cn/H_1/NWP/202410/W020241027566872114965.png)）。[B-605U 外部](https://commons.wikimedia.org/wiki/File:B-605U@PEK_\(20200905164455\).jpg)確認側窗分柱。 | [商飛命名公告](https://english.comac.cc/news/latest/202411/20/t20241120_7396558.shtml)、[Pro Line 21 及五面顯示器](https://www.airport-technology.com/projects/arj21/)。五面直屏、外側圓表、左右弧形駕駛盤、分段側窗、藍色座墊、中央台雙電台與紅色保護件、頂板後排斷路器。採用改名前實機，未推定後續每批配備一致。 |
| C919 `c919` | [中新社孫自法，首架交付機 B-919A](https://www.ecns.cn/hd/2022-12-09/detail-ihchpurs8876255.shtml)（[座艙照片](https://www.ecns.cn/hd/2022/12/09/4aeb01bd0577417d833fa467b80bb816.jpg)）、[側窗外觀](https://commons.wikimedia.org/wiki/File:B-919A@PEK_\(20221226151718\).jpg)。 | [東航接收機的五面 15.4 吋螢幕與側桿](https://m.thepaper.cn/newsDetail_forward_21094261)、[AVIAGE SYSTEMS 供應範圍](https://www.aviagesystems.com/en/product/c919)。四面並排，下方第五面配兩側按鍵，左右外側各有一支可動側桿。深色儀表、中央雙推力柄與兩側游標控制、頂板兩側長燈。供應商欄指整合航電，未將所有設備歸給同一家。 |

## 可動範圍及限制

- 五個視角依序為總覽、左座、右座、中央台和頂板。兩座共同接收滾轉和俯仰，駕駛盤沿套管前後各 41 毫米，C919 側桿繞基座雙軸偏轉。兩具推力柄共用一組動作，擾流板和襟翼各有獨立手柄。這些幅度供網站展示。
- 頂板前排的左紅、右白兩鍵接網站儀表與照明。其他扳鈕、側台轉向把、腳蹬、起落架柄及防護蓋固定。頂板分區、螢幕圖形、鍵數、刻度、飛行管理鍵盤和各種指示燈均有簡化。下層顯示器調整為朝向駕駛員的直立面，以配合現有動態螢幕介面。
- 各型均以相片可見布局和公開規格為依據。未將產品發表時的樣艙、原型機或模擬機照片視為量產定案。未查得的尺度、椅背和後壁結構以視角、可用間距及同系列照片估算。這個獨立剖段不提供航電邏輯、操作程序或真機行程資料。
