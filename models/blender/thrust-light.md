# 輕型機的起飛、復飛與反槳控制

本組 30 型按[座艙查核紀錄](review-light.md)比對。照片用來判讀控制件的相對位置，操作依據另列。網格均以公尺重建，沒有擷取照片、標誌或儀表圖案當貼圖。下文所說的行程、動作時間與按鈕尺寸均為教學近似，不可用於飛行操作。

- 18 型活塞機、兩款 Caravan、M500、M700、TBM 910 和兩款 Kodiak 採 `ga`，按鈕選擇飛行指引，油門由人手移動。TO 或 GA 能否接通自動駕駛依各套航電而異。三款 King Air、TBM 960 和 PC-12 PRO 採 `button`，只示範自動油門可用、已符合接通條件的狀態。右側或握把上的 A/T 脫離件為固定外觀。
- 全部為連續功率控制。IDLE 到 FULL 或 MAX 是行程端點，沒有虛設客機式 CL、FLX 檔位。Cessna 活塞機為面板式推拉，其餘有實體弧槽、邊軌、止擋與位置索引。12 型渦槳機另有慢車後的地面行程，`reverse` 的 β 類別表示以螺旋槳變距反推，未必有單獨 β 卡點。
- 渦槳機先由反槳輸入帶動提扣或桿套。前 18% 為解鎖預行程，接著功率桿以 `aft` 繼續向後，握把與按鈕共用同一樞軸。全程示意 1.6 秒，前段地面細槳距與負槳距分界、升程、外模槳角和動力顯示都未作機型認證值校準。可拖動件包括功率、復飛和有裝備的反槳部件。第 4 視角對準動力控制。
- [本組產生器](../../tools/light_interiors.py)呼叫[功率控制模組](../../tools/thrust_light.py)。動態指示、手勢、互鎖及外模時間曲線由網站共用程式處理。此處只記錄各型座艙控制件與選定的操作模式。

### c172 Cessna 172 Skyhawk

[原廠規格](<https://cessna.txtav.com/en/piston/cessna-skyhawk>)、[座艙照片](<https://cessna.txtav.com/-/media/cessna/images/aircraft/piston/skyhawk/avionics/skyhawk-cockpit.jpg>)、[172S 手冊](<https://dentoncap.org/wp-content/uploads/2018/07/N998CP-C172S-G1000-POH-Sections-6-9.pdf#page=38>)、[Garmin Nav III](<https://static.garmin.com/pumac/190-00384-12_0A_Web.pdf#page=67>)。

172S Nav III 面板下緣是黑油門與紅混合比兩支推拉鈕。小黑 GA 鈕在油門左上，旁邊紅拉鈕為備用靜壓。補有開孔的摩擦環和獨立面板按鈕，保留手推全油門。圖示為 GFC 700 配置，早期訓練機未必有 GA。

### c182 Cessna 182 Skylane

[原廠規格](<https://cessna.txtav.com/en/piston/cessna-skylane>)、[座艙照片](<https://cessna.txtav.com/-/media/cessna/images/aircraft/piston/skylane/avionics/garmin-nxi-hero.jpg>)、[CAP 控制面板近照](<https://txwg.cap.gov/media/cms/TXWG_CAP_Cessna_182T_Introduction_V_A1B9EF3951799.pdf#page=52>)、[Garmin Nav III](<https://static.garmin.com/pumac/190-00384-12_0A_Web.pdf#page=67>)。

182T 自然進氣型照片可見黑、藍、紅三鈕。依 CAP 局部照把 GA 留在面板上，推動黑鈕時按鈕不會跟移。藍色調速器維持原位，沒有反槳功能。各批按鈕間距以照片推估。

### c182t Cessna Turbo Skylane T182T

[原廠規格](<https://cessna.txtav.com/en/piston/cessna-turbo-skylane>)、[座艙照片](<https://cessna.txtav.com/-/media/cessna/images/aircraft/piston/turbo-skylane/avionics/turbo_skylane_avionics_dashboard.jpg>)、[182T 手冊對照](<https://spartanflightacademy.com/wp-content/uploads/2025/10/182T-poh.pdf#page=241>)、[Garmin Nav III](<https://static.garmin.com/pumac/190-00384-12_0A_Web.pdf#page=67>)。

T182T 照片可辨黑色油門上方獨立按鈕、藍調速與紅混合比，沿用 182T 的 Nav III 安裝及摩擦鎖。渦輪增壓仍靠駕駛手調功率。功能依同系列 Garmin 文件，未模擬增壓限制或特定機號的配線。

### c206 Cessna Turbo Stationair HD 206

[原廠規格](<https://cessna.txtav.com/en/piston/cessna-turbo-stationair-hd>)、[座艙照片](<https://cessna.txtav.com/-/media/cessna/images/aircraft/piston/stationair/avionics/garmin-nxi-hero.jpg>)、[T206H 控制件圖](<https://www.aeroelectric.com/Reference_Docs/Cessna/cessna-poh/Cessna_206_C206H-TC-T206H_2011_stationairtc_specifications.pdf#page=11>)。

T206H 規格圖在下緣列出摩擦鎖、調速、混合比與 GA 開關。依 HD 正面照保留面板上偏左的 GA 鈕與較長推桿。以 2011 T206H 對照位置，未假設所有 HD 批次都同一套 AFCS。

### c208 Cessna Caravan 208

[原廠規格](<https://cessna.txtav.com/en/turboprop/caravan>)、[座艙照片](<https://cessna.txtav.com/-/media/cessna/images/aircraft/turboprop/caravan/avionics/208_caravan_cockpit.jpg>)、[208 手冊](<https://c-98.vilsystem.com/INSP_C-98/operacoes/POH%20C-98%20Caravinha/section%207%20-%20Airplane%20and%20Systems%20Descriptions.pdf#page=44>)、[G1000 訓練手冊](<https://studylib.net/doc/26165566/flightsafety-208g1000-ptm>)、[208B 提扣](<https://studylib.net/doc/28334279/solenta>)。

照片中黑功率桿在藍槳速與紅狀態桿左側。208 手冊把慢車以下分為槳距控制與反槳。依 208B 技術訓練資料在黑握把下做提扣與中空導套，GA 在握把側面，整桿沿曲槽向後。早期 600 shp 手冊僅用於核對機構，提扣外形與當代 208 的適用批次待核。

### c208b Cessna Grand Caravan EX

[原廠規格](<https://cessna.txtav.com/en/turboprop/grand-caravan-ex>)、[座艙照片](<https://cessna.txtav.com/-/media/cessna/files/brochures/turboprop/grand_caravan_ex_brochure.pdf#page=6>)、[208/208B/EX 訓練資料](<https://studylib.net/doc/25952785/ptm-c208>)、[試飛](<https://www.aeroresourcesinc.com/uploads/200903-2009%20Cessna%20208B%20Grand%20Caravan.pdf#page=3>)、[208B 提扣](<https://studylib.net/doc/28334279/solenta>)。

EX 的 PT6A-140 以功率桿向後選擇地面槳距及反槳。用 208/208B/EX 共用訓練資料和 EX 原廠第 6 頁座艙照片核對三桿相對位置，保留握把側 GA、下方提扣與慢車肩。提扣參考早期 208B，EX 的彈簧阻力與空檔位置沒有量測。

### bonanza Beechcraft Bonanza G36

[原廠規格](<https://txtav.com/-/media/textron-aviation/images/demo-downloads/bonanza/bonanza-g36-specification-and-description.pdf>)、[座艙照片](<https://www.guardianjet.com/userfiles/files/specs/Bonanza%20G36/2025%2005%2014%20Bonanza%20G-36%20SN_E-4099%20Final%20Spec.pdf#page=4>)、[Garmin 指南](<https://static.garmincdn.com/pumac/G1000%3ABeechcraftBonanza_CockpitReferenceGuide_A36_G36SystemSoftwareVersion0458.05_.pdf#page=43>)、[G36 手冊補篇](<https://device.report/m/5e3a013f2e5d237395acbdbcb74c7e749a967dd45db9fc52f7adb0f272492d09>)。

G36 E-4099 實機可見黑色橫握把和高藍槳速桿。Garmin 列有面板與油門兩種 GA 安裝，按 A36/G36 手冊補篇選油門左端，縮短左端讓指鈕避開駕駛盤。不能由該照片判定此機一定裝在桿上。油門連續調節，無反槳。

### baron Beechcraft Baron G58

[原廠規格](<https://txtav.com/-/media/textron-aviation/images/demo-downloads/baron/baron-g58-specification-and-description.pdf>)、[座艙照片](<https://static1.squarespace.com/static/5d814022eeb48e4ca961db65/t/657345ea9c97301954e485f1/1702053371523/2008%2BBeechcraft%2BBaron%2BG58%2BTH-2224%2BSpec%2B2023.pdf#page=4>)、[G58 手冊](<https://manualzz.com/doc/54716267/beechcraft-baron-g58-pilot-operating-handbook>)。

G58 的雙發六桿，手冊指定 GA 在左油門左側。按鍵裝到左支後彎握把端，雙黑桿各有行程槽，保留成對藍、紅柄。照片取 TH-2224，是否完全符合現行 NXi 批次未知，網站兩發仍同步。

### kingair260 Beechcraft King Air 260

[原廠規格](<https://beechcraft.txtav.com/en/king-air-260>)、[座艙照片](<https://beechcraft.txtav.com/-/media/beechcraft/images/aircraft/king-air/260/avionics/kingair260_avionicsthumb.jpg?w=400&hash=6078F198C18ED436DA8CE8B60D68E37A>)、[360 雙桿特寫](<https://www.aopa.org/-/media/Images/AOPA-Main/News-and-Media/Publications/Pilot-Magazine/2021/2109/2109t_king_001.jpg?as=1&hash=FA255725A9C840F2C5E2802CDF1EEDF6&mh=675&mw=1200>)、[250/260 訓練手冊](<https://studylib.net/doc/27875332/ptm-beechcraft-king-air-250-260>)、[實飛](<https://www.aopa.org/news-and-media/all-news/2021/september/pilot/beechcraft-king-air-360>)。

訓練手冊第 7 章圖 7-21 把左 GA 與右 A/T 脫離分開。雙功率桿位於左側，增加雙軌、下方三角殼與右側脫離帽。ThrustSense 工作時 GA 可推進雙桿。地面細槳距與反槳共一條後拉行程，手柄細節參照 360 近照。

### kingair360 Beechcraft King Air 360

[原廠規格](<https://beechcraft.txtav.com/en/king-air-360>)、[座艙照片](<https://beechcraft.txtav.com/-/media/beechcraft/images/aircraft/king-air/360/avionics/360_avionics_thumb.jpg?w=400&hash=1C3B74682A44EA12E899009F13D4AF60>)、[360 雙桿特寫](<https://www.aopa.org/-/media/Images/AOPA-Main/News-and-Media/Publications/Pilot-Magazine/2021/2109/2109t_king_001.jpg?as=1&hash=FA255725A9C840F2C5E2802CDF1EEDF6&mh=675&mw=1200>)、[實飛](<https://www.aopa.org/news-and-media/all-news/2021/september/pilot/beechcraft-king-air-360>)、[雙止擋原理](<https://kingairmagazine.com/article/the-ground-fine-power-lever-stop-why-some-king-airs-have-it-and-others-do-not/>)。

AOPA 實飛描述按左桿 GA 同時帶起飛指引與雙發功率，特寫可見右側脫離鈕與下方鉚釘。補左右黑筒握把的側鈕、窄軌、慢車與 GROUND FINE 肩。兩次越檔簡化成連續提拉，沒有模擬摩擦力與單發保護。

### kingair360er Beechcraft King Air 360ER

[原廠規格](<https://beechcraft.txtav.com/en/king-air-360er>)、[360 座艙照片](<https://beechcraft.txtav.com/-/media/beechcraft/images/aircraft/king-air/360/avionics/360_avionics_thumb.jpg?w=400&hash=1C3B74682A44EA12E899009F13D4AF60>)、[360 雙桿特寫](<https://www.aopa.org/-/media/Images/AOPA-Main/News-and-Media/Publications/Pilot-Magazine/2021/2109/2109t_king_001.jpg?as=1&hash=FA255725A9C840F2C5E2802CDF1EEDF6&mh=675&mw=1200>)、[原廠認證公告](<https://investor.textron.com/news-releases/news-details/2020/Beechcraft-King-Air-360360ER-achieves-FAA-type-certification-ushering-in-new-era-of-turboprop-leadership-and-paving-the-way-for-customer-deliveries-10-05-2020/default.aspx>)、[360 實飛](<https://www.aopa.org/news-and-media/all-news/2021/september/pilot/beechcraft-king-air-360>)。

原廠認證公告同列 360 和 360ER 的 ThrustSense。沿用 360 的握把近照，左 GA、右脫離與兩組地面行程相同，藍槳速桿留足淨空。未找到能辨識 ER 專用把手的特寫，未因航程配置虛構另一套控制。

### m700 Piper M700 Fury

[原廠規格](<https://www.piper.com/model/m700-fury/>)、[座艙照片](<https://www.piper.com/wp-content/uploads/2024/02/2026_M700_Brochure.pdf#page=10>)、[試飛](<https://www.aopa.org/news-and-media/all-news/2024/june/pilot/piper-m700-fury-unleashed>)、[701TP 維修手冊](<https://www.scribd.com/document/1091992664/AMM-1-767-120-PA-46-701TP-MM-20250919-Vol-1>)、[設備清單](<https://www.sprinkle.com/aircraft/manuals/piper-12/piper-m700-571/checklist/master-minimum-equipment-list-mmel-12087>)、[一般自動油門選配](<https://www.piper.com/wp-content/uploads/2026/01/2026_M700_Brochure.pdf#page=10>)。

試飛資料描述越過慢車肩進入 β 與反槳，清單列 Reverse、BETA、flight idle 至 MCP。維修手冊區分緊急降落伺服與 Normal Use AT。此處用前者，握把側 TO/GA 給導引，駕駛手推。原廠另列全程自動油門，未裝入本示例。鈕位借 M500，未確認選配型的自動加油條件。

### m500 Piper M500

[原廠規格](<https://www.piper.com/wp-content/uploads/2026/01/2026_M500_Brochure.pdf>)、[座艙照片](<https://www.piper.com/wp-content/uploads/2026/01/2026_M500_Brochure.pdf#page=8>)、[M500 實飛](<https://www.flyingmag.com/aircraft-turboprops-we-fly-piper-meridian-m500/>)、[NTSB 所附手冊節錄](<https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=.PDF&FileName=Pilot%27s+Operating+Handbook+-+Excerpts+for+manual+over-ride+operation+of+engine-Master.PDF&ID=40447973#page=18>)。

實飛報告明述按功率桿側鈕後仍須自行加油。Meridian 手冊節錄描述提起越過慢車，後方有 β 和反槳區。補黑握把側鍵、升降滑座及後段限位，保留紅狀態桿。依同家族機構推估升程，未重建鋼索。

### m350 Piper M350

[原廠規格](<https://www.piper.com/wp-content/uploads/2021/02/2021_M350-Spec-Book_Lo-Res.pdf>)、[座艙照片](<https://www.piper.com/wp-content/uploads/2021/02/2021_M350-Spec-Book_Lo-Res.pdf#page=2>)、[M350 手冊](<https://www.scribd.com/document/878304912/M350-VB-2747-PA-46-350P-M350-NXi>)、[實飛](<https://www.iaopa.eu/CKFinderJava/userfiles/files/gamag/dec15/dec15.pdf#page=27>)。

PA-46-350P 是增壓活塞機，照片可見黑油門、藍槳速、紅混合比。補黑握把左端 TO/GA 及無後退區的扇形導槽。耦合復飛提供姿態導引，功率仍手調。側鈕位置依手冊與 PA-46 握把推估。

### archerlx Piper Archer LX

[原廠規格](<https://www.piper.com/model/archer-lx/>)、[座艙照片](<https://europeanaircraftsales.com/aircraft-for-sale/2021-piper-archer-lx-oe-ksn/>)、[ATP GFC 700 教材](<https://s3.amazonaws.com/atp-program-docs/documents/gfc-700-afcs-supplement.pdf#page=4>)。

LX 以 OE-KSN 座艙雙屏、黑紅雙桿為外形參考。按 ATP 教材把起飛／復飛鈕放在黑桿端部，直推增加功率，無反槳槽。示範裝 GFC 700 的選配，未確認照片機序號上的指鈕細節。

### archerdx Piper Archer DX

[原廠規格](<https://www.piper.com/model/archer-dx/>)、[座艙照片](<https://www.fliegermagazin.de/flugzeuge/pilot-report-piper-pa-28-archer-dx/>)、[Piper 訓練機型錄](<https://europeanaircraftsales.com/wp-content/uploads/2020/04/2020-Trainer-Brochure.pdf#page=7>)、[Archer 操作資料](<https://www.scribd.com/document/838195829/Piper-Archer-Standardization-Manual-May-2024-Revision-1-pdf>)。

DX 的柴油 FADEC 用單一功率桿。保留寬單槽，側鈕跟隨單桿，沒有另加混合比或反槳。耦合復飛依 Piper 訓練機型錄，握把鈕位置比照 Archer 系列，未取得該架 DX 特寫。

### pilot100i Piper Pilot 100i

[原廠規格](<https://www.piper.com/model/pilot-100i/>)、[座艙照片](<https://www.piper.com/wp-content/uploads/2019/01/21_20_Pilot-100i_Panel_24-1024x474.jpg>)、[100i 飛行手冊](<https://www.tampabayaviation.com/wp-content/uploads/2023/11/Pilot-100i-e-POH.pdf#page=216>)。

原廠 G3X 面板照可見低位黑紅雙桿，100i 手冊列地面 TO、空中 GA，耦合時仍需駕駛加功率。採黑桿側向短行程開關，紅混合比不隨動。護環的厚度與材質為估計。

### seminole Piper PA44 Seminole

[原廠規格](<https://www.piper.com/model/seminole/>)、[座艙照片](<https://www.piper.com/wp-content/uploads/2019/01/21_Seminole_Avionics_03-300x200.jpg>)、[PA-44 第 7 章](<https://www.desu.edu/sites/business/files/document/11/seminole_section_7.pdf#page=43>)。

PA-44-180 六桿中左油門內有選配 TO/GA，提供初始姿態指令。兩條窄油門槽分離，只有左黑把設按鈕，保留成對變距與混合比。可順槳不代表可反槳，未模擬左右發分推。

### sr20 Cirrus SR20 G7+

[原廠規格](<https://cirrusaircraft.com/aircraft/sr-series/>)、[G7 系列座艙照片](<https://cirrusaircraft.com/wp-content/uploads/2024/01/sr-series-g7-panel-with-phone-scaled.jpg.webp>)、[SR20 G7+ 手冊](<https://www.copa.fyi/manuals/G7%2B%20SR20%20-%20PIM.pdf#page=137>)。

採 Perspective Touch+，手冊第 15 章寫明 TO/GA 在握把底面。把舊式側端外形改為向上按的下置鍵，與紅混合比區隔。原廠系列照用於位置比對，Safe Return 的伺服不代表日常 GA 自動加油。

### sr22 Cirrus SR22 G7+

[原廠規格](<https://cirrusaircraft.com/aircraft/sr-series/>)、[G7 系列座艙照片](<https://cirrusaircraft.com/wp-content/uploads/2024/01/sr-series-g7-panel-with-phone-scaled.jpg.webp>)、[SR22 G7+ 手冊](<https://www.copa.fyi/manuals/G7%2B%20SR22%20-%20PIM.pdf#page=139>)、[Touch+ 說明](<https://takeflightsandiego.com/assets/documents/G2000%20Perspective%20Touch%20%2B.pdf#page=137>)。

G7 系列中台保留功率與混合比兩桿。比對 SR22 手冊及 Touch+ 補篇，使用握把下方按鈕和連續功率槽，不套用舊代側鈕。用共同座艙照片，未量測 SR22 獨立鍵帽尺寸。

### sr22t Cirrus SR22T G7+

[原廠規格](<https://cirrusaircraft.com/aircraft/sr-series/>)、[G7 系列座艙照片](<https://cirrusaircraft.com/wp-content/uploads/2024/01/sr-series-g7-panel-with-phone-scaled.jpg.webp>)、[SR22T G7+ 手冊](<https://www.copa.fyi/manuals/legacy/G7%2B%20SR22T%20-%20PIM.pdf#page=139>)。

渦輪增壓 SR22T 的 G7+ 手冊也把 TO/GA 設於握把下緣。中央握柄、下置按鈕與 SR22 共用，扳動油門時整組同行。增壓及失能自動降落未作常態自動推力，未模擬增壓排氣閥。

### da40 Diamond DA40 NG

[原廠規格](<https://www.diamondaircraft.com/en/private-owners/aircraft/da40/tech-specs/>)、[座艙照片](<https://www.diamondaircraft.com/fileadmin/_processed_/2/9/csm_DA40-NG_Highight-2_Propulsion-and-Avionics_Bild-6_a8f2f654e2.jpg>)、[NG 座艙型錄](<https://www.diamondaircraft.com/fileadmin/diamondaircraft/documents/da40/DA40_NG_Product_Folder_2025_SCREEN.pdf#page=8>)、[NG 飛行手冊](<https://www.scribd.com/document/1093102650/DA40-NG-AFM-pdf>)、[Garmin DA40](<https://static.garmincdn.com/pumac/G1000%3ADiamond_CockpitReferenceGuide_DA40_DA40F0369.10orlater_.pdf#page=45>)。

選 DA40 NG 的 AE300 單桿，保留中央一支黑圓握把，在左端裝導引鈕和開孔護圈。以 NG 飛行手冊和 DA40 系列 Garmin 指南對照，並非所有 NG 都有同一套選配。柴油控制單元不提供反槳。

### da42 Diamond DA42 VI

[原廠規格](<https://www.diamondaircraft.com/en/private-owners/aircraft/da42/overview/>)、[座艙照片](<https://www.diamondaircraft.com/fileadmin/_processed_/8/3/csm_DA42-VI_Highlight_3_Propulsion-and-Avionics_Bild_0_Teaser_Garmin_NXi_8b3c7c758a.jpg>)、[Garmin DA42](<https://static.garmin.com/pumac/190-00649-04_b.pdf#page=349>)。

VI 照片中兩支黑色筒柄緊鄰。依 Garmin 左油門說明，只在左端設 GA，兩支功率桿各有獨立導槽。飛行指引與引擎控制分開，不模擬左右發獨立功率。

### da50 Diamond DA50 RG

[原廠規格](<https://www.diamondaircraft.com/en/private-owners/aircraft/da50/overview/>)、[座艙照片](<https://www.diamondaircraft.com/fileadmin/diamondaircraft/documents/da50/DA50_RG_Product_Folder_2025_SCREEN.pdf#page=6>)、[FLYER 實飛](<https://flyer.co.uk/feature/summer-2022-flight-test-diamond-aircraft-da50rg/>)。

實飛文章明確區分握柄後面的方向配平和側面 GA。做出分體翹板、側向按鈕與單一弧槽。CD-300 單桿控制不另裝藍紅桿。配平翹板只顯示外形，按鈕直徑依照片估計。

### da62 Diamond DA62

[原廠規格](<https://www.diamondaircraft.com/en/private-owners/aircraft/da62/overview/>)、[座艙照片](<https://www.fargojet.com/wp-content/uploads/2020/06/2018-DA62-N84LT-MP-spec-R2.pdf#page=9>)、[Garmin NXi 指南](<https://www.manualzz.com/doc/55789697/garmin-g1000-nxi---diamond-da62-pilot-s-guide>)。

G1000 NXi 指南指定左手油門。搭配 N84LT 中央台照片，雙桿各在一條窄軌，GA 位於左端，與 DA50 的單桿後配平把手不同。AE330 雙發同動，未還原各批次開關線路。

### tbm910 Daher TBM 910

[原廠規格](<https://www.daher.com/en/daher-upgrades-its-very-fast-turboprop-aircraft-family-with-the-tbm-910/>)、[座艙照片](<https://aerista.com/wp-content/uploads/2023/12/TBM-910-Essential-Guide.pdf#page=12>)、[AOPA 實飛](<https://www.aopa.org/news-and-media/all-news/2017/october/pilot/turbine-panel-power-tbm-910>)、[TSB 附錄 C](<https://tsb.gc.ca/eng/rapports-reports/aviation/2021/a21w0090/a21w0090.html>)、[910 飛行手冊](<https://pdfcoffee.com/tbm-910-flight-manual-pdf-free.html>)。

維持機械式 H 形槽。左腿前推控制功率，慢車後方為 β 與反槳。右腿是狀態位置示意，不做橫向啟動程序。復飛按鈕提供導引，功率須手推，未沿用 940 的自動油門。慢車提起量依 910 手冊機構估算。

### tbm960 Daher TBM 960

[原廠規格](<https://www.tbm.aero/page/tbm960>)、[座艙照片](<https://www.tbm.aero/medias_front/pages/tbm960/dashboard-2022-retouches-RVB.jpg>)、[原廠 PIM 圖 7.6.3](<https://www.tbm.aero/documents/file/123#page=747>)、[SIMCOM 復飛程序](<https://tbmowners.org/wp-content/uploads/2025/08/SIMCOM-TBM-960-Flight-Profiles.pdf#page=16>)。

原廠 PIM 圖 7.6.3 可分辨單柄、下提反槳橫扳機、TO/GA 和 AT DISC。做出獨立提扣、側按鍵與脫離鈕外殼。手冊的 REV 由 FADEC 調槳，沒有另設獨立 β 檔。採 SIMCOM 所列 A/T 已接通復飛情境，未接通時仍須手推。

### kodiak100 Daher Kodiak 100 III

[原廠規格](<https://prod-kodiak.daher.com/en/aircraft/kodiak-100>)、[座艙照片](<https://prod-kodiak.daher.com/uploads/media/1920x/08/338-k100%20cockpit.webp?v=1-0>)、[DOI 檢查資料](<https://www.doi.gov/sites/default/files/uploads/doi-kodiak-engineruns-rigging-tr01.pdf#page=12>)、[Quest 導引說明](<https://skiesmag.com/press-releases/questannouncesgarminautopilotforkodiak/>)。

原廠圖可見橫向黑握把與藍紅控制件。Quest 說明復飛時需按側鍵並前推，DOI 檢查程序則描述從慢車抬桿進 β。加圓筒握把、提套和後段弧槽。滑座升程及反槳末段依照片推估。

### kodiak900 Daher Kodiak 900

[原廠規格](<https://prod-kodiak.daher.com/en/aircraft/kodiak-900>)、[座艙照片](<https://prod-kodiak.daher.com/uploads/media/1920x/08/68-k900%20cockpit.webp?v=2-0>)、[900 系統清單](<https://assets.zyrosite.com/AMqlDGRO1gf6oW0V/kodiak-900-YanqKXnQVQTgnanB.pdf#page=10>)、[AIN 實飛](<https://www.ainonline.com/aviation-news/business-aviation/2022-12-01/pilot-report-daher-kodiak-900>)。

原廠照片仍見黑、藍、紅三桿。試飛報導提及滑行用 β，型錄列 GFC 700 耦合復飛。故保留側鍵、慢車肩及後退行程，側鍵與提套參照 100，未核實兩代零件料號或 PT6A-140A 的反槳角。

### pc12pro Pilatus PC-12 PRO

[原廠規格](<https://www.pilatus-aircraft.com/en/pc-12>)、[座艙照片](<https://www.pilatus-aircraft.com/assets/files/Brochures/PC-12-PRO/PC-12-PRO-Brochure.pdf#page=13>)、[PRO 控制件圖](<https://www.pilatus-aircraft.com/assets/files/PC-12-PRO-Just-The-Facts-2025-web.pdf#page=11>)、[NGX 機構](<https://s3728f283e85acd32.jimcontent.com/download/version/1616612210/module/9061527920/name/Pilatus%20PC-12%20Aircraft%20Pilot%20Information%20Manual%20Part%202.pdf#page=20>)、[NGX 側鈕](<https://s3728f283e85acd32.jimcontent.com/download/version/1616612210/module/9061527920/name/Pilatus%20PC-12%20Aircraft%20Pilot%20Information%20Manual%20Part%202.pdf#page=237>)、[NGX 自動油門](<https://s3728f283e85acd32.jimcontent.com/download/version/1616612210/module/9061527920/name/Pilatus%20PC-12%20Aircraft%20Pilot%20Information%20Manual%20Part%202.pdf#page=247>)、[PRO 試飛](<https://www.flyingmag.com/we-fly-pilatus-pc-12-pro/>)。

PRO 圖例可見單支 PCL、右側襟翼與新式 G3000 PRIME，原廠列數位自動油門。左側 TO/GA、慢車越檔及地面反槳依同引擎的 PC-12/47E NGX 手冊。採自動油門已選用的情境，不能據此推定單按 GA 可在地面解除所有待命條件。PRO 的按鈕細節及軟體門檻待核。

## 座艙端驗收

- 依 `review-light.md` 的 30 個 ID 限定檢查範圍。JSON 解析、ID 與外模反槳通道核對通過。[Blender 幾何檢查](../../tools/check_executive_interiors.py)按每段 101 點取樣，另以實際樞軸組合檢查提扣與握把、滑座與弧槽，包含初始接觸。
- [視線檢查](../../tools/check_interior_sightlines.py)共檢查 282 個可動目標，都有至少一個預設鏡頭可直接命中。另限定第 4 視角對準功率桿、TO/GA 鈕和反槳控制，核對 30 型慢車與全推、12 型滿反槳，合計 72 個姿態。這項檢測使用輸出網格的射線，不涵蓋網頁控制列遮擋或觸控容差。
