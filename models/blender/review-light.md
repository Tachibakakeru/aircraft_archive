# 通航與渦槳機第二輪內裝複查

[原配置與基礎資料](light-interiors.md)列有各型選用的航電與排數。本輪修改[連續艙體、操作與鏡位](../../tools/light_interiors.py)，新增[控制件、窗框和內裝細部](../../tools/light_detail.py)。每型以同一份內裝 JSON 供網頁及後續匯出使用。規格、手冊圖和照片的用途分列如下。原廠產品圖可能含展示渲染，二手機或同系列實拍只補可比較部位。沒有把照片或廠徽貼入模型。

- 每型保留九個鏡位。第六景移到前排椅背後或對坐區內，第七景移到末排肩線附近，避免隔著座背看儀表。第八、九景查看出風口及側壁。風擋兩角改沿弧線逐段封邊。側窗有內外唇口，中間留空。
- 每型維持八組活動件，包含雙側操縱、動力、襟翼、主電源、照明和兩個出風口。腳蹬、配平輪、輔助桿、桌板與椅背屬固定展示。襟翼操作件採外模連續輸入，槽位及顏色只供辨識。行程、踏板尺寸、窗框斜率、座位間距及小開關位置依影像估算。未校準為適航或操作資料。
- 本組的 `seats` 沿用只計後排席位的欄位定義。文中總座數含兩個前座。木飾與椅面滾邊為外觀選配。共用同型控制頭、同機身艙段或固定件時，保留其幾何，未為降低比對數字而移位。

### c172 Cessna 172 Skyhawk

[原廠規格](<https://cessna.txtav.com/en/piston/cessna-skyhawk>)、[儀表板](<https://cessna.txtav.com/-/media/cessna/images/aircraft/piston/skyhawk/avionics/skyhawk-cockpit.jpg>)、[內裝](<https://cessna.txtav.com/-/media/cessna/images/aircraft/piston/skyhawk/interior-gallery/172-int-2.jpg>)、[後窗機史](<https://www.cessnaflyer.org/cessna-models/cessna-singles/cessna-172/skyhawk-domination.html>)。雙屏下方有黑、紅兩支推拉鈕。照片可見立式輪心、分離頭枕、門側拉手與肩帶。

改為窄配平台、帶滾花的混合比鈕、沿刻槽上下滑動的襟翼柄，補實際開孔的後風擋、椅背手冊袋與門側凹槽。與 Skylane 共用拱形盤架和踏板格紋。後窗斜度、扣具和袋內手冊為示意。

### c182 Cessna 182 Skylane

[原廠規格](<https://cessna.txtav.com/en/piston/cessna-skylane>)、[儀表板](<https://cessna.txtav.com/-/media/cessna/images/aircraft/piston/skylane/avionics/garmin-nxi-hero.jpg>)、[操縱盤近照](<https://cessna.txtav.com/-/media/cessna/images/aircraft/piston/skylane/interior-gallery/182-int-2.jpg>)、[後座與接口](<https://cessna.txtav.com/-/media/cessna/files/brochures/piston/skylane_brochure.pdf#page=6>)。定速槳增加藍色旋鈕，駕駛盤有淺色梯形輪心。後排兩側是突出的杯座，可透過兩席上方看見後窗。

改三支同軸推拉鈕的握端和盤心，增配平輪、兩柱頭枕、窗下杯座、斜肩帶及尾部實窗。與 T182T 保留同系飛控和後艙骨架。頭枕支柱間距及耳機座數量未核定。

### c182t Cessna Turbo Skylane T182T

[原廠規格](<https://cessna.txtav.com/en/piston/cessna-turbo-skylane>)、[儀表板](<https://cessna.txtav.com/-/media/cessna/images/aircraft/piston/turbo-skylane/avionics/turbo_skylane_avionics_dashboard.jpg>)、[內裝](<https://cessna.txtav.com/-/media/cessna/images/aircraft/piston/turbo-skylane/interior-gallery/t182-int-2.jpg>)、[T182T 供氧配置](<https://calgaryflyingclub.com/cfc-assets/uploads/2021/11/Cessna-T182T-Groundschool.pdf#page=63>)。三色發動機控制、斜收後側窗與兩席間的大後窗與普通 182 接近。教材顯示前頂板兩口及兩側後窗上方各一口。

保留 Skylane 控制組，另做瓶壓表、前後四個氧氣接口與罩殼，調整兩側杯座和後窗下緣。採有裝供氧的版本，教材與照片未必同年，氧管和機尾鋼瓶未展開。

### c206 Cessna Turbo Stationair HD 206

[原廠規格](<https://cessna.txtav.com/en/piston/cessna-turbo-stationair-hd>)、[儀表板](<https://cessna.txtav.com/-/media/cessna/images/aircraft/piston/stationair/avionics/garmin-nxi-hero.jpg>)、[內裝](<https://cessna.txtav.com/-/media/cessna/images/aircraft/piston/stationair/interior-gallery/206-int-2.jpg>)、[六席與雙貨門規格卡](<https://cessna.txtav.com/-/media/cessna/files/product-cards/piston/turbo_stationair_hd_product_card.pdf#page=2>)。三支推拉鈕、雙圓風口、兩列後座和深色托頸墊可辨。

沿用 Cessna 推拉與襟翼機構，改立式中央台下緣、增加低位選擇器、分層頸墊、第三排杯槽與右側貨門內把手。照片不能確定門閂連桿長度，固定內把手未模擬整扇門開合或快拆座椅。

### c208 Cessna Caravan 208

[原廠規格](<https://cessna.txtav.com/en/turboprop/caravan>)、[儀表板](<https://cessna.txtav.com/-/media/cessna/images/aircraft/turboprop/caravan/avionics/208_caravan_cockpit.jpg>)、[內裝](<https://cessna.txtav.com/-/media/cessna/images/aircraft/turboprop/caravan/interior-collection/canyon.jpg>)、[208B 同系手冊](<https://data.tmorris.net/aviation/poh/rsv/doc/cessna-poh/Cessna_208_C208B-G1000_Grandcaravan_POH-PIM_2008.pdf#page=406>)。三大屏下可見後伸的台座、左壁多排電氣開關、座後告示袋和通道兩側地板軌。

補左壁斷路器、中央配平輪、側置襟翼把、燃油選擇頂板及前向通勤座背袋與踏軌。同系手冊只用來核對控制台位置。採四排雙座，未建高密度三列配置。

### c208b Cessna Grand Caravan EX

[原廠規格](<https://cessna.txtav.com/en/turboprop/grand-caravan-ex>)、[Saddle Sport](<https://cessna.txtav.com/-/media/cessna/images/aircraft/turboprop/caravan-ex/interior-collection/grandcaravanex_saddlesport.jpg>)、[會客區](<https://cessna.txtav.com/-/media/cessna/images/aircraft/turboprop/caravan-ex/interior-gallery/grand-caravan-ex-interior-dkgy_0186.jpg>)、[Caravan 駕駛艙](<https://cessna.txtav.com/-/media/cessna/images/aircraft/turboprop/caravan/avionics/208_caravan_cockpit.jpg>)、[EX 實拍](<https://www.flyingmag.com/photo-gallery-photos-cessna-208b-cessna-grand-caravan-ex/>)。EX 影像有頂部燃油選擇、側壁杯座、伸出的單側桌與後段布簾。

沿用 208 三屏、推力組與斷路器結構，在加長艙對坐區做右側桌板、下撐桿、接線座、椅座箱和兩側束簾。首排方向依選配展示，側桌和布簾合併了不同套裝的可見特徵。

### bonanza Beechcraft Bonanza G36

[原廠規格](<https://txtav.com/-/media/textron-aviation/images/demo-downloads/bonanza/bonanza-g36-specification-and-description.pdf>)、[G36／G58 座艙與艙門圖，第 4、9–10 頁](<https://blog.le-parnass.com/catalogue_pdf/beeachcraftg36g58.pdf>)。可見淺色開口盤、右側直排三圓表、擋風玻璃下的小羅盤、雙開門內襯及分離頭枕。

新做象牙色梯形盤心、單組下排控制、突起的羅盤座和後排座腳箱。對坐區補側壁杯槽、長軟墊及平織肩帶。與 Baron 同族的艙寬及操縱盤外形有圖可比，保留共用。舊型錄的內飾與現行 NXi 設備可能跨年。

再對照 [G36 E-4099 前艙第 4 頁](<https://www.guardianjet.com/userfiles/files/specs/Bonanza%20G36/2025%2005%2014%20Bonanza%20G-36%20SN_E-4099%20Final%20Spec.pdf#page=4>)，修正為寬黑油門柄、高位藍槳距、低位紅混合比、台座控制面及縱紋寬腳蹬。保留右側三圓表及左盤端鈕。耳機遮住的桿根與煞車樞軸僅按比例估算。

### baron Beechcraft Baron G58

[原廠規格](<https://txtav.com/-/media/textron-aviation/images/demo-downloads/baron/baron-g58-specification-and-description.pdf>)、[G36／G58 前後艙圖，第 4、9–10 頁](<https://blog.le-parnass.com/catalogue_pdf/beeachcraftg36g58.pdf>)、[G58 設備表](<https://txtav.com/-/media/textron-aviation/images/demo-downloads/baron/baron-g58-specification-and-description.pdf#page=24>)、[TH-2331 實機圖第 5–6、11–16 頁](<https://www.banyanair.com/wp-content/uploads/2016/11/2012-G58-Baron-2331-Spec-Sheet.pdf#page=5>)。G58 說明書列四個可拆式客座、左壁雙杯座和照明。機長盤有數位計時器，客艙實拍可比對同一張桌收起和展開時的形狀。

保留同系盤架，按雙發增兩組引擎開關、六桿分色握端、計時器凹框和拇指開關。對坐區配置左側燈條、杯托、木質雙葉桌與後方寬織帶行李網。另依 [TH-2224 NXi 改裝實拍第 4 頁](<https://static1.squarespace.com/static/5d814022eeb48e4ca961db65/t/657345ea9c97301954e485f1/1702053371523/2008%2BBeechcraft%2BBaron%2BG58%2BTH-2224%2BSpec%2B2023.pdf#page=4>)將右側三圓表改成一個圓形電子備表外框和下方接口。此處以固定圓表近似電子畫面。與 G36 同樣有雙屏、窄中央鍵列及開口雙盤，故沿用架構。TH-2331 的機長計時器亦可在 TH-2224 看到。後者的腳蹬被下緣遮住，保留原有簡化踏板，無法判定其零件與 G36 是否相同。

### kingair260 Beechcraft King Air 260

[原廠規格](<https://beechcraft.txtav.com/en/king-air-260>)、[儀表板](<https://beechcraft.txtav.com/-/media/beechcraft/images/aircraft/king-air/260/avionics/kingair260_avionicsthumb.jpg?w=400&hash=6078F198C18ED436DA8CE8B60D68E37A>)、[內裝](<https://beechcraft.txtav.com/-/media/beechcraft/images/aircraft/king-air/260/before-and-after-interiors/ka260-ba-cabin-before.jpg>)、[BY-451 前櫃照片](<https://www.guardianjet.com/userfiles/files/20241008_KA260_BY-451_Spec.pdf#page=8>)、[操縱台圖](<https://studylib.net/doc/27875332/ptm-beechcraft-king-air-250-260>)。中央升高備表、兩側電氣板和飛控中心鍵區清楚。登機照片顯示前部木質飲料櫃。

將襟翼柄放到狀態桿後方，增鍵盤、踏板橫軸與圓窗內圈。單座對側設三層櫃、杯槽，會客區設單桌。與 360 共用 Fusion 與雙發控制。櫃體朝向、單座方向和末排未按 BY-451 逐件還原。

### kingair360 Beechcraft King Air 360

[原廠規格](<https://beechcraft.txtav.com/en/king-air-360>)、[儀表板](<https://beechcraft.txtav.com/-/media/beechcraft/images/aircraft/king-air/360/avionics/360_avionics_thumb.jpg?w=400&hash=1C3B74682A44EA12E899009F13D4AF60>)、[內裝](<https://beechcraft.txtav.com/-/media/beechcraft/images/aircraft/king-air/360/interior-touches/ka360-crimson-interior.jpg?la=en&h=950&w=1900&hash=57EB18C0F20C5CF5C218847E7EBD089F>)、[操縱台家族參考](<https://studylib.net/doc/27875332/ptm-beechcraft-king-air-250-260>)。三大屏和高位備表旁另有提示區，雙會客艙具有圓窗、寬肩座椅和深色側台。

保留 260 盤心與鍵組，重做圓窗環、窗下長飾條及腰墊，前後會客區各展開一張相反側的雙葉桌。桌板為固定位置。照片支持雙對坐，未確認兩桌同時展開的選配限定。

### kingair360er Beechcraft King Air 360ER

[原廠規格](<https://beechcraft.txtav.com/en/king-air-360er>)、[360 儀表板](<https://beechcraft.txtav.com/-/media/beechcraft/images/aircraft/king-air/360/avionics/360_avionics_thumb.jpg?w=400&hash=1C3B74682A44EA12E899009F13D4AF60>)、[350ER 內艙對照](<https://beechcraft.txtav.com/-/media/beechcraft/images/aircraft/king-air/350er/interior-carousel/ka350er-int-details-3.jpg?la=en&h=400&w=800&hash=C2F86B56CA01D6D3D4F11F4476680656>)、[360ER 原廠任務型錄](<https://specialmissions.txtav.com/-/media/special-missions/brochures/special_missions_king_air_360er_brochure.pdf#page=8>)。任務型錄明列最多 13 名乘客、雙地軌和可重排座位。原產品相簿的運兵席檔名含 350ER。

保留同機身 360 的航電、襟翼柄與圓窗，後艙採六排雙座加單座，增獨立頭枕、兩條地軌、側軌和地面標示。座椅輪廓借用 350ER，特定任務機的排距及門檻標記仍待核實。

### m700 Piper M700 Fury

[原廠規格](<https://www.piper.com/model/m700-fury/>)、[前後艙第 10–11、14 頁](<https://www.piper.com/wp-content/uploads/2024/02/2026_M700_Brochure.pdf>)、[試飛照片](<https://aopa.org/news-and-media/all-news/2024/june/pilot/piper-m700-fury-unleashed>)、[M500 襟翼位置](<https://www.scribd.com/document/870531356/Manual-Piper-PA-46-500TP-M500-NXi>)。G3000 三屏和下方一對觸控器、深色對坐椅、內凹側台、兩端杯槽及褶式遮陽簾可辨。

加寬動力握把和端鈕，加入平台刻度、中央鍵組、半收褶簾及側台帶拉手的收納面。與 M500 共用渦槳動力與狀態桿概念，未確定襟翼選擇器尺寸及座套選配批次。

### m500 Piper M500

[原廠規格](<https://www.piper.com/wp-content/uploads/2026/01/2026_M500_Brochure.pdf>)、[駕駛艙第 8–9 頁](<https://www.piper.com/wp-content/uploads/2026/01/2026_M500_Brochure.pdf#page=8>)、[後座與供電第 10 頁](<https://www.piper.com/wp-content/uploads/2026/01/2026_M500_Brochure.pdf#page=10>)、[M500 襟翼位置](<https://www.scribd.com/document/870531356/Manual-Piper-PA-46-500TP-M500-NXi>)。有三片 NXi 螢幕、低位開關列和動力／狀態桿。後艙圖可見末排連續座墊、窄中央填墊及側台插座。

補左右盤頭、伸出的渦槳握把及右側襟翼選擇器，為末排加入連接座墊、中央背墊和雙杯座。M 系共用截面與窗距。側台照明、充電規格與藏線未依機號查證。

### m350 Piper M350

[原廠規格](<https://www.piper.com/wp-content/uploads/2021/02/2021_M350-Spec-Book_Lo-Res.pdf>)、[三桿與駕駛艙](<https://www.piper.com/wp-content/uploads/2021/02/2021_M350-Spec-Book_Lo-Res.pdf#page=2>)、[座椅與杯槽](<https://www.piper.com/wp-content/uploads/2026/01/2026_M350_Brochure.pdf#page=10>)、[D-ELCI 選配](<https://www.aircraft.com/aircraft/256050221/d-elci-2021-piper-m350>)。三屏之下有獨立的槳距和混合比控制。對坐椅側可見杯槽與狹長收納，D-ELCI 列右側書寫桌。

沿用 PA-46 的窗洞和盤臂，另做活塞版三種握把、低位圓鈕、右側雙葉桌與桌下接口。不同年式的型錄及二手設備表合併展示，桌葉尺寸及展開角未能核實。

### archerlx Piper Archer LX

[原廠規格](<https://www.piper.com/model/archer-lx/>)、[OE-KSN 實機圖集](<https://europeanaircraftsales.com/aircraft-for-sale/2021-piper-archer-lx-oe-ksn/>)、[原廠座艙與後座](<https://www.piper.com/wp-content/uploads/2022/03/2022_Archer-LX-Single-Sheet-np.pdf>)。OE-KSN 可見雙屏、黑紅兩支控制桿、開孔式腳蹬和有頭枕的縫線椅背。

改弧形握把與輪心、左側備表、雙色動力把和弓形踏板，補可見的頭枕支柱、椅面縫線及後排連座。與 DX 共用 PA-28 盤架和手動襟翼幾何。儀表板右方留白和座面紋路依所選照片簡化。

### archerdx Piper Archer DX

[原廠規格](<https://www.piper.com/model/archer-dx/>)、[柴油版試飛實拍](<https://www.fliegermagazin.de/flugzeuge/pilot-report-piper-pa-28-archer-dx/>)、[原廠前後席](<https://www.piper.com/wp-content/uploads/2022/05/2022_Archer-DX-Single-Spec-Sheet_no-pricing_web.pdf#page=2>)。試飛機採單桿和亮色槽板，左端有電子備表。俯視照片可見低背白座、斜帶和兩排間的紅色筒件。

重做單桿長槽、左端備表、拱形腳蹬、低背一體式椅頂和側牆接頭，加座間滅火器。PA-28 操縱臂和手動襟翼可共用。試飛機與現售 NXi 面板有年式差異。

### pilot100i Piper Pilot 100i

[原廠規格](<https://www.piper.com/model/pilot-100i/>)、[儀表板](<https://www.piper.com/wp-content/uploads/2019/01/21_20_Pilot-100i_Panel_24-1024x474.jpg>)、[內裝](<https://www.piper.com/wp-content/uploads/2019/01/20_Pilot-100i_Interiors_07-1650x1100.jpg>)、[飛行手冊乘員席說明](<https://www.tampabayaviation.com/wp-content/uploads/2023/11/Pilot-100i-e-POH.pdf#page=239>)。照片顯示單大屏、上置 G5、窄電台組及右側留白。手冊明定第三席位於後艙中央。

把偏左的觀察席改回中線，左右留出固定軌。補下方鍵列、低背椅、斜帶與座間滅火器。因屬 PA-28 訓練機，保留拱形腳蹬和手動襟翼。單座滑軌與扶手距離按圖估算。

### seminole Piper PA44 Seminole

[原廠規格](<https://www.piper.com/model/seminole/>)、[儀表板](<https://www.piper.com/wp-content/uploads/2019/01/21_Seminole_Avionics_03-300x200.jpg>)、[內裝](<https://www.piper.com/wp-content/uploads/2019/01/Seminole-Interior_FX.jpg>)。原廠照片顯示左側小型備表、中心六個分組發動機手柄、四個開孔腳蹬及白色雙人後座。

移除舊版照搬的右側三圓表，改左端電子備表及右方小型鍵列，重畫三對握端和踏板，補連座墊、低背與斜帶。保留與 PA-28 外形近似的操縱盤及手動襟翼。照片解析度不足以復原右方所有按鍵。

### sr20 Cirrus SR20 G7+

[原廠規格](<https://cirrusaircraft.com/aircraft/sr-series/>)、[系列座艙](<https://cirrusaircraft.com/wp-content/uploads/2024/01/sr-series-g7-panel-with-phone-scaled.jpg.webp>)、[G7+ 原廠型錄](<https://cirrusaircraft.com/wp-content/uploads/2024/02/SRSeries_G7_ProductBrochure_2026.pdf>)、[後座分區手冊](<https://cfi.thomas-daniel.com/POH/pdf/SR22_G7_Touch%2B_PIM.2025-05-07.pdf#page=61>)、[螢幕選配](<https://planeandpilotmag.com/cirrus-unveils-the-g7-editions-of-the-sr20-sr22-and-sr22t/>)。系列照片顯示短側盤、雙觸控器和頭頂緊急按鈕。採較小雙屏與原廠 2+1 後座。

把襟翼選擇器移到中央台，增加旋鈕、燃油選擇、雙側噴口、收尖後窗，後排改共用底墊與兩片分割靠背。座艙圖及後座比例借用 G7+ 系列和 SR22 手冊。未查得這架 SR20 的獨立配色與中央座附件。

### sr22 Cirrus SR22 G7+

[原廠規格](<https://cirrusaircraft.com/aircraft/sr-series/>)、[系列座艙](<https://cirrusaircraft.com/wp-content/uploads/2024/01/sr-series-g7-panel-with-phone-scaled.jpg.webp>)、[G7+ 原廠型錄](<https://cirrusaircraft.com/wp-content/uploads/2024/02/SRSeries_G7_ProductBrochure_2026.pdf>)、[後座分區手冊](<https://cfi.thomas-daniel.com/POH/pdf/SR22_G7_Touch%2B_PIM.2025-05-07.pdf#page=61>)、[G7+ 系列設備](<https://cirrusaircraft.com/story/cirrus-unveils-2026-sr-series-g7-aircraft/>)。大屏版本仍保留兩側操縱器與雙觸控器。手冊顯示後排共用座墊，中央窄位位在較寬的左側靠背範圍。

新做電動配平拇指鈕、側盤頭和中央扶手，後座按六四分割加背架、中央扣件及充電面板。保留與 SR22T 相同的盤架和寬屏。後艙造型也參考 N114RJ，未確認每一插座的電氣規格。

### sr22t Cirrus SR22T G7+

[原廠規格](<https://cirrusaircraft.com/aircraft/sr-series/>)、[N114RJ 前後艙](<https://jatoaviation.com/jato-aircraft/n114rj-2025-cirrus-sr22-turbo-t-g7plus>)、[系列型錄](<https://cirrusaircraft.com/wp-content/uploads/2024/02/SRSeries_G7_ProductBrochure_2026.pdf>)、[供氧系統補冊](<https://takeflightsandiego.com/assets/documents/SR22T%20O2%20Supplement.pdf#page=10>)。實拍可見短側盤、兩片觸控器、兩高一低後排頭墊和不等寬背板。供氧補冊將分配口放在頂襯。

與 SR22 共用已修正的側盤、中央旋鈕和分割座架。增加頂部四口供氧座與燈，調整後窗外緣和斜帶導扣。補冊只作設備位置參考，沒有證明 N114RJ 實裝同一版本的供氧座。

### da40 Diamond DA40 NG

[原廠規格](<https://www.diamondaircraft.com/en/private-owners/aircraft/da40/tech-specs/>)、[前艙](<https://www.diamondaircraft.com/fileadmin/_processed_/2/9/csm_DA40-NG_Highight-2_Propulsion-and-Avionics_Bild-6_a8f2f654e2.jpg>)、[內裝](<https://www.diamondaircraft.com/fileadmin/_processed_/2/8/csm_DA40-NG_Highlight-1_Design_Bild-0_Teaser_Interior-Design_58a7c09064.jpg>)、[前後座第 8 頁](<https://www.diamondaircraft.com/fileadmin/diamondaircraft/documents/da40/DA40_NG_Product_Folder_2025_SCREEN.pdf#page=8>)、[桿頭教材](<https://hasslo.org/wp-content/uploads/2021/06/SE-MIO-Diamond-DA40-NG_-Handout_V5_2-6.pdf#page=101>)。所選 NG 有雙屏、上方圓表、中央單支動力桿、桿頭紅鈕和橫分墊。後排是連座。

降低擋表的拱形罩，增配平分鍵、紅色選擇器、橫向腳踏、連座台和橫分桶椅墊。側窗改後緣收尖。與 DA42 共用部分操縱桿構造。備表依較早配置，未把現行選配都裝上。

### da42 Diamond DA42 VI

[原廠規格](<https://www.diamondaircraft.com/en/private-owners/aircraft/da42/overview/>)、[前艙](<https://www.diamondaircraft.com/fileadmin/_processed_/8/3/csm_DA42-VI_Highlight_3_Propulsion-and-Avionics_Bild_0_Teaser_Garmin_NXi_8b3c7c758a.jpg>)、[內裝](<https://www.diamondaircraft.com/fileadmin/_processed_/e/2/csm_DA42-VI_pax-seating-row_DSC_3865_b77df9d77b.jpg>)、[DA42 NG 飛行手冊](<https://www.riedel.aero/wp-content/uploads/dgiga/70115-DA42-NG-AFM-r6-complete.pdf#page=356>)。VI 照片可見上方電子備表、右側斷路器、兩支並排黑色動力柄及操縱桿。後排照片可見連墊、外側小紅筒和行李束帶。

清出備表下緣，做雙握柄、三燈襟翼選擇器、座墊嵌片、收尖窗和後座腳邊滅火器。共用 Diamond 桿頭與頭枕輪廓，襟翼依 NG 同系手冊。VI 的指示燈標字和完整行李綁法未核定。

### da50 Diamond DA50 RG

[原廠規格](<https://www.diamondaircraft.com/en/private-owners/aircraft/da50/overview/>)、[前艙](<https://www.diamondaircraft.com/fileadmin/_processed_/d/4/csm_DA50RG_cockpit_DSC5587_web_1150be5441.jpg>)、[內裝](<https://www.diamondaircraft.com/fileadmin/_processed_/4/2/csm_DA50RG-interior_DSC3134_8e3f2135a8.jpg>)、[五席及折椅圖](<https://www.diamondaircraft.com/fileadmin/diamondaircraft/documents/da50/DA50_RG_Product_Folder_2025_SCREEN.pdf>)。RG 的備表位於兩屏之間，中台可見黑色單桿和紅色控制。型錄列後排三席、六四分割和後方行李區。

增中央台後段、單組燃油選擇、分區靠背及下方轉軸，將側壁改成一片漸縮後窗，補桶椅插墊。與 DA62 共用較寬艙身的座背構造及中央備表配置。轉軸僅示意分段，椅背未做折疊動畫。

再核對[原廠操縱台第 6–7 頁](<https://www.diamondaircraft.com/fileadmin/diamondaircraft/documents/da50/DA50_RG_Product_Folder_2025_SCREEN.pdf#page=6>)和[腳蹬近照第 19 頁](<https://www.diamondaircraft.com/fileadmin/diamondaircraft/documents/da50/DA50_RG_Exterior_and_Interior_Design_2023_SCREEN.pdf#page=19>)。依單具 CD-300 的配置，在左屏下做單組起動與控制件、中央藍色回平鈕、中台單槽與橫柄、腳蹬紅色連桿和調整導軌。保留單支動力桿，遮光罩上方增加風擋中柱。電動調整行程及開關功能未模擬。

### da62 Diamond DA62

[原廠規格](<https://www.diamondaircraft.com/en/private-owners/aircraft/da62/overview/>)、[前艙](<https://www.diamondaircraft.com/fileadmin/_processed_/1/0/csm_DA62-propulsion-avionics-overview_0167992_2eb3572999.jpg>)、[內裝](<https://www.diamondaircraft.com/fileadmin/_processed_/3/6/csm_DA62-business-seating_DSC3457b_79e684f61a.jpg>)、[後排同系分割說明](<https://www.diamondaircraft.com/fileadmin/diamondaircraft/documents/da50/DA50_RG_Product_Folder_2025_SCREEN.pdf#page=4>)。實拍顯示中置備表、機頂中央窗柱、分離肩墊和後艙側邊支撐。原廠亦展示商務配置，本站選三排七座。

以雙發配兩支握柄和兩組紅色選擇件，重做三人座下架、末排扶手調整件和後側兩段窗。與 DA50 共用中排分割骨架，第三排依七席方案推估。商務座照片不作七席排距依據。

[DA62 原廠座艙第 4–5 頁](<https://www.diamondaircraft.com/fileadmin/diamondaircraft/documents/da62/DA62_Product_Folder_2025_SCREEN.pdf#page=4>)、[踏板與扶手第 19 頁](<https://diamondaircraft.es/wp-content/uploads/2015/02/DA62_Exterior_and_Interior_Design_2023_SCREEN_01.pdf#page=19>)和 [N84LT 前艙第 9 頁](<https://www.fargojet.com/wp-content/uploads/2020/06/2018-DA62-N84LT-MP-spec-R2.pdf#page=9>)可見雙圓形起動件、雙動力柄、下層成排斷路器及彎折的桿身。將兩組引擎控制排回左屏下方，避開襟翼指示燈，補雙槽橫柄、上方旋鈕、中央配平輪及風擋中柱。第七景從末排兩頭枕間看過中排。兩型都採上下兩片踏板及電動調整架，桿頭與踏板保留同構，連桿、腳墊、樞軸依可見範圍簡化。

### tbm910 Daher TBM 910

[原廠資料](<https://www.daher.com/en/daher-upgrades-its-very-fast-turboprop-aircraft-family-with-the-tbm-910/>)、[原廠指南前後艙，第 9–12、25–27 頁](<https://aerista.com/wp-content/uploads/2023/12/TBM-910-Essential-Guide.pdf>)、[試飛機構說明](<https://www.aopa.org/news-and-media/all-news/2017/october/pilot/turbine-panel-power-tbm-910>)。NXi 面板保留實體鍵。動力桿在小寫 h 形槽切換狀態與功率。客艙有厚頭枕、深色扶手和抽出式杯架。

加中央實體鍵、握把側鈕、分岔槽及右側襟翼柄，對坐區補外伸杯架及分層頭墊。與 960 共用 TBM 盤架及艙體。桿件只沿功率一側動作，未模擬向右切換的啟動流程。

### tbm960 Daher TBM 960

[原廠規格](<https://www.tbm.aero/page/tbm960>)、[駕駛艙](<https://www.tbm.aero/medias_front/pages/tbm960/dashboard-2022-retouches-RVB.jpg>)、[原廠客艙圖](<https://www.tbm.aero/medias_front/pages/tbm960/cabine-jour.png>)、[操縱台圖](<https://www.tbm.aero/documents/file/123#page=83>)。G3000 下方為雙觸控器，遮光罩中央有獨立按鈕，操縱台右方是襟翼選擇。原廠客艙圖在窗柱間有小控制面板。

新增罩上按鈕、EPECS 單桿握頭、操縱台側柄、窗柱雙指示面、杯槽和展開桌。保留 910 對坐幾何和盤臂，不套用其 h 形切換槽。客艙面板只做固定表面，未模擬溫控。

### kodiak100 Daher Kodiak 100 III

[原廠規格](<https://prod-kodiak.daher.com/en/aircraft/kodiak-100>)、[前艙](<https://prod-kodiak.daher.com/uploads/media/1920x/08/338-k100%20cockpit.webp?v=1-0>)、[內裝](<https://prod-kodiak.daher.com/uploads/media/1920x/05/125-k100%20cabin.webp?v=2-0>)、[Series III 型錄](<https://kodiak.aero/wp-content/uploads/2022/07/2022_Kodiak_100_Series_III_Brochure.pdf>)、[撥片控制參考](<https://simworksstudios.com/docs/kodiak-100-manuals/kodiak-100-aircraft-manual/>)。原廠照片有寬輪心、低位藍色開關列、三主屏及有走道的前向座。可見個別頭枕和頂側風口。

做斜肩盤、襟翼撥片、配平輪及藍色開關座，增地板槽、獨立頭枕、側牆接頭和座腳箱。與 900 共用相近控制頭，仍保留不同窗距。襟翼柄位置另參考模擬器手冊，無法核實真機行程。

### kodiak900 Daher Kodiak 900

[原廠規格](<https://prod-kodiak.daher.com/en/aircraft/kodiak-900>)、[前艙](<https://prod-kodiak.daher.com/uploads/media/1920x/08/68-k900%20cockpit.webp?v=2-0>)、[內裝](<https://prod-kodiak.daher.com/uploads/media/1920x/02/72-k900%20cabin.webp?v=2-0>)、[原廠型錄](<https://kodiak.aero/wp-content/uploads/2022/07/2022-K900-12x12-072222_2.pdf>)。三屏上方控制列和下方開關可辨。長艙照片有較寬走道、淺色斜帶、大型獨立頭枕、後壁及座位接口。

保留 Kodiak 的輪心與中央控制台，加入上方分區、每段側壁的空氣與耳機接口、走道側鉸鏈鈕和獨立深色後壁。側壁插孔採代表數，襟翼把依 100 同系位置推估。未重現每套選配的線路。

### pc12pro Pilatus PC-12 PRO

[原廠規格](<https://www.pilatus-aircraft.com/en/pc-12>)、[PRO 駕駛艙及桌板，第 13、18–19 頁](<https://www.pilatus-aircraft.com/assets/files/Brochures/PC-12-PRO/PC-12-PRO-Brochure.pdf>)、[操縱件編號圖](<https://www.pilatus-aircraft.com/assets/files/PC-12-PRO-Just-The-Facts-2025-web.pdf#page=11>)。原廠圖中握把自白色上橫臂下垂。三大屏搭配兩個次顯示器，左端另有小備表。客艙照片有中央折縫桌板及高背椅。

重建上橫臂、下垂握把、端鈕、左端小表、左側動力桿及右側獨立槽中的黑色襟翼柄。補對坐折桌、鉸件、側箱及遮陽簾。沿用共通小型鍵帽與連續艙體建法。以六客席方案展示，桌板支撐結構、踏板與備表讀數為近似。

## 重建與檢查

由專案根目錄以 `python -B tools/light_interiors.py` 產生本組 30 份 `models/interiors/<id>.json`。本輪只將上列 30 個 ID 傳給 [Blender 檢查器](../../tools/check_executive_interiors.py)，命令如下。

```powershell
D:\blender.exe -b -t 2 --python-exit-code 1 -P tools/check_executive_interiors.py -- c172 c182 c182t c206 c208 c208b bonanza baron kingair260 kingair360 kingair360er m700 m500 m350 archerlx archerdx pilot100i seminole sr20 sr22 sr22t da40 da42 da50 da62 tbm910 tbm960 kodiak100 kodiak900 pc12pro
```

- 每組活動件抽樣 101 點，雙側操縱另配五個俯仰位置。第一輪找到活塞 Cessna 風口與開關、172 扶手與輪緣、M700 旋鈕與襟翼柄的干涉，已調整位置或機構，修正後 30 型均通過。也檢查側窗中心和相機前方。
- 從實際 JSON 建立離線射線圖，逐型檢查九景。前艙上角及 King Air 圓窗的反面已修正。另查靜態頂點是否侵入儀表面前方，據此降低 DA40／42 儀表罩拱高，避免遮到上排備表。這些是有限取樣，未窮舉靜態接縫、視角自由移動或任意連續姿態。
- 以[去色幾何比對工具](../../tools/check_interior_reuse.py)的公分格方法分別比對儀表及操縱台、客座與陳設，以及相對樞軸的活動件。兩組高重疊機型另按照片複核，結果見下表。Diamond 各型桿頭、PA-28／44 手拉襟翼、同系 Skylane 推拉控制等仍可完全相同。若無實機差異證據，不為降低重疊率而改變外形。此檢查不衡量還原精度。

## 高重疊組件複核

原體素掃描提示 Bonanza／Baron 82.8%、DA50／DA62 81.5%。下表另用 `cells` 計算 1 公分**頂點格**交集除以聯集，固定件取 `Avionics` 與 `Quadrant`，活動件先減各自樞軸。兩種範圍的數字不可當成同一指標的前後差值。

| 配對 | 固定儀表與操縱台（複核前 → 後） | 動力組（複核後） | 左／右操縱（複核後） |
|---|---:|---:|---:|
| G36／G58 | 84.8% → 68.6% | 13.1% | 73.1%／91.3% |
| DA50 RG／DA62 | 82.2% → 75.0% | 36.0% | 100%／100% |

Diamond 的[原廠改版說明](https://www.diamondaircraft.com/en/about-diamond/newsroom/news/article/diamond-aircraft-to-unveil-new-product-enhancements-across-multiple-aircraft-at-aero-friedrichshafen-2026/)將兩型列為採用同款新握把的機型。此處按較早期照片採共同彎桿、紅色解除鈕與配平開關，沒有按 2026 皮革改版重刻，也不能由外觀推定零件互換性。

四型皆重建 JSON，通過 Blender 101 點抽查、36 個鏡位射線、儀表遮擋及重建一致性檢查。
