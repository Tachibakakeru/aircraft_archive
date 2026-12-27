# 通勤、貨運與商務機雙艙

六型均由 [ga_commute.py](../../tools/ga_commute.py) 的 `build(o,k)` 交給 [ga_interiors.py](../../tools/ga_interiors.py) 組裝。以公尺建模，右方為 +X、上方為 +Y、機首為 −Z。主儀表、中央台和後艙分組，椅列及滾輪用 `repeatZ` 展開。所有鏡位位於同一組艙體。第 1 至 5 鏡位看駕駛艙，第 6 至 10 鏡位看客艙或貨艙。數量含左右駕駛座。

| 圖鑑代碼 | 選定配置 | 艙內寬 × 高 | 展示席數 | 與外部相連的門 |
|---|---|---|---|---|
| dhc6-400 | Series 400，標準通勤 | 1.75 × 1.50 m | 2＋19 | 左後登機梯 |
| c408 | SkyCourier Freighter，選裝滾輪地板 | 1.96 × 1.80 m | 2 | 左後上掀貨門 |
| l410ng | NG，標準客運 | 1.87 × 1.65 m | 2＋19 | 左後貨客門 |
| p2012 | Traveller，Lycoming 客運 | 1.47 × 1.27 m | 2＋9 | 左後分片門 |
| p2012stol | STOL，Continental 客貨混載 | 1.47 × 1.27 m | 2＋5 | 左後分片門 |
| denali | Denali，六客座商務樣艙 | 1.60 × 1.47 m | 2＋6 | 左前登機梯 |

## DHC-6 Twin Otter Series 400

[Viking 2018 年技術規格，第 1、2、7、9、12 頁](https://www.vikingair.com/sites/default/files/Viking-Twin-Otter-Series-400-Technical-Specifications-R-01-2018.pdf) 的座艙照可見淺色 Y 形中央柱及朝後的按鍵台。兩側主飛行屏與上下疊放的中央導航、系統屏組成 Primus Apex 的 T 形配置。依 [Viking 舊版技術說明第 7 頁](https://dh0f9za0kua5m.cloudfront.net/uploads/2019/07/Fixed-wing-Viking-DHC6-400.pdf#page=7) 將兩支動力桿、兩支螺槳桿及兩支紅色燃油桿置於頭頂，左前另設電氣面板。燃油桿固定，襟翼選擇桿另設於頂台，行程依展示空間估算。

依[原廠十九人座位圖](https://dh0f9za0kua5m.cloudfront.net/uploads/2019/07/Fixed-wing-Viking-DHC6-400.pdf#page=12)排五列左單右雙，第六列只留右座，最後三座以後隔板支架支撐。圖示最後一排固定在放下位置。另核對 [Aerosoft 手冊所收實拍，第 22 頁](https://manuals.aerosoft.com/files/Manual_Aerosoft-Aircraft-Twin-Otter_MSFS_eng.pdf#page=22) 的藍色椅墊、腰帶、管架和側壁縱肋。該照片另有選裝設備，只取椅型和內襯特徵。[第 47 頁的腳蹬近照](https://manuals.aerosoft.com/files/Manual_Aerosoft-Aircraft-Twin-Otter_MSFS_eng.pdf#page=47) 可辨認上懸支臂、上下兩段止滑橫踏及中央外殼，照片未確認為 400 型，按家族近似。共用 Y 架維持固定，俯仰以兩側套筒同步伸縮呈現。

## Cessna 408 SkyCourier

[Textron 貨機規格與艙內照片](https://cessna.txtav.com/-/media/cessna/files/product-cards/turboprop/skycourier_freighter_product_card.pdf#page=2)及[貨運版型錄](https://absoluteaviation.co.za/wp-content/uploads/2023/02/skycourier_freighter_brochure.pdf#page=3)列出可容納三個 LD3 的貨艙、2.21 × 1.75 m 貨門及三個 12 吋 G1000 NXi 顯示器。對照[駕駛艙正面照片](https://cessna.txtav.com/-/media/cessna/images/aircraft/turboprop/skycourier-freight/interior-gallery/skycourier_freight_intgallery1.jpg)與[按鍵特寫](https://cessna.txtav.com/-/media/cessna/images/aircraft/turboprop/skycourier-freight/interior-gallery/skycourier_freight_intgallery2.jpg)，建出兩列垂直音訊鍵、銀色握把、雙腳臂和橫踏、低位斷路器、鍵盤、左側配平輪、三對引擎操縱桿及偏右後方白色襟翼柄。最右兩支小柄保留靜態。

外模有後貨門通道，故採雙駕駛貨機。機組後方有隔網，無客窗，空艙展示橘色地坪、縱向滾輪、紅鎖、門檻轉運盤及上掀貨門。滾輪間距、隔網結構和鎖件數量依照片估算，貨櫃與裝卸程序未模擬。

## Aircraft Industries L 410 NG

[原廠型錄第 4、7、8 跨頁](https://www.let.cz/documents/katalog-L410-NG_nahled.pdf#page=4)及[英文版剖面](https://www.let.cz/documents/L410NG.pdf#page=4)用來核對橢圓艙、0.76 m 座距和 1.25 m 貨門寬。[儀表實拍](https://www.let.cz/documents/katalog-L410-NG_nahled.pdf#page=7)顯示上方備用儀表與圓錶、三具 G3000 大屏、雙直立觸控面板、兩支獨立操縱柱、綠環雙組桿及左右配平輪。襟翼依中央台右後方的短柄做成寬面撥片。腳蹬參考 [L 410 UVP-E20 手冊圖 7-21](https://x-plane.hu/L-410/download/L410%20Flight%20Manual.pdf#page=372) 的雙柱兩側直立矩形踏面。此圖來自前代機，踏面止滑紋、連桿、撥片角度及起落架手柄行程均為近似。

按[客艙實拍及座位俯視圖](https://www.let.cz/documents/katalog-L410-NG_nahled.pdf#page=8)排列右側七排雙座、左側五排單座。保留圓頂米色椅背、弧形腰部縫線、後門前的空間及後部隔間。隔間只做外觀。左右門片合併為一組上掀門體，門洞高度縮到弧形襯板下緣。

## Tecnam P2012 Traveller

採圖鑑的 Lycoming TEO-540-C1A 雙發。[原廠 Traveller 介紹](https://tecnam.com/aircraft/p2012-traveller/)及[系列型錄第 3、8 跨頁](https://tecnam.com/wp-content/uploads/2020/11/Brochure-P2012-series-250327-w.pdf#page=8)的 Lycoming 照片可辨認自動檢查區、電子引擎控制與四條桿槽。只設兩支油門和兩支藍色螺槳桿。[早期原廠儀表照片](https://www.tecnam.com/wp-content/uploads/2020/10/P2012-SF-200925W.pdf#page=11)補足頂台紅色燃油選擇器、下方鍵盤及前面板的相對位置。

前四排各兩席，門對面另留一席。由[原廠剖面和椅型照片](https://tecnam.com/wp-content/uploads/2020/11/Brochure-P2012-series-250327-w.pdf#page=3)採用棕邊、黑色收腰縫紋、杯環、扶手、椅背手機槽和 USB 插座。高度取完成面 1.27 m，圖上另標 1.35 m 的較高位置。[Cape Air 機型手冊摘頁](https://www.capeair.com/flying_with_us/p2012config.pdf#page=2)說明九位乘客、兩位機組與左後複合主門。系列新型錄另述滑門，本展示依現有外模採上掀與下翻兩片，未模擬其他門套件。

## Tecnam P2012 STOL

[原廠 STOL 規格與座艙資料](https://tecnam.com/aircraft/p2012-stol/)及[系列型錄上半部 Continental 儀表照片](https://tecnam.com/wp-content/uploads/2020/11/Brochure-P2012-series-250327-w.pdf#page=8)對應 Continental GTSIO-520-S。另建外側測試區、加寬中央台及紅色雙混合比桿，混合比固定，油門與藍色螺槳桿可動。[原廠 Combi 配置圖](https://tecnam.com/wp-content/uploads/2020/11/Brochure-P2012-series-250327-w.pdf#page=7)右側五席，左側四個獨立貨箱取代四席。箱蓋、束帶、扣具及標籤為示意。官網與型錄的貨箱容積標示不同，未用展示幾何推論容量或載重。

兩型 P2012 共用 SPACE 的 G1000 NXi 主屏排列、MD302、GFC 700、頂台、操縱盤及基本椅型。差異集中在引擎控制、桿槽與客貨配置。兩者共用的腳蹬依[家族設備表](https://tecnam.com/wp-content/uploads/2020/11/P2012-SMP-Sentinel-Brochure-220412-W.pdf#page=25)呈現踏面、趾煞連桿和雙側支座，電動襟翼為短柄開關。該表屬 Sentinel，腳蹬支架與開關精確位置無法由上述正面照片量得。

## Beechcraft Denali

[Textron 2025 年型錄第 3 至 6 頁](https://cessna.txtav.com/-/media/beechcraft/files/brochures/txtav_beechcraft_denali_brochure.pdf#page=5)與[原廠照片與配置](https://beechcraft.txtav.com/en/denali)顯示三具 14 吋 G3000、兩具觸控器及整合螺槳控制的 GE Catalyst 單動力桿。依駕駛艙照片下緣做成一體黑色踏腳區、帶護套的短彎臂及橫紋踏板。中央台另有左側配平輪、右側襟翼選擇器，沒有獨立螺槳桿。

選六席商務樣艙，前兩排面對面，後排朝前。參照型錄的灰色獨立頭枕、外側肩帶、木質窗台雙杯槽及展開的兩片式桌板，前門對面加茶點櫃。桌板固定。寬高與長度依[早期 Denali 型錄第 6 頁](https://tadistributors.com/wp-content/uploads/2017/11/Cessna-Denali-Brochure.pdf#page=6)估定，現行型錄仍標註初步資料。照片與展示艙無法證明最終交付規格。

## 驗收範圍

照片只用於比對形狀、配置和材質，未複製貼圖。艙內與外部為獨立幾何，動件沿用對應控制值。門縫、門高、鉸鏈、踏板行程、窗數與窗距依展示空間及照片調整。方向舵腳蹬不另模擬煞車油壓，按鍵字樣及指示燈簡化，儀表電源與照明各保留一個可動開關。離散行程與鏡位射線抽查不涵蓋所有視角、裝飾件彼此接觸或載運安全。

隔離重建六型共 70 席、60 個鏡位、92 組關節、29 個動態顯示面。Blender 5.2.1 執行 `check_executive_interiors.collision`，每組 101 點，操縱盤另交叉五段俯仰，皆通過。窗框回折面與內襯接縫修正後，按 460 × 292 畫面每兩像素抽一條視線，60 個鏡位合計 2,014,800 條，首次命中模型反面為零。

用 `check_interior_reuse.cells` 比對 1 公分頂點格，排除顏色並展開重複椅列。兩型 P2012 靜態駕駛艙重合約 91.6%，後艙約 62.6%。移到各自樞軸後，兩型的腳蹬、操縱盤及襟翼開關相同，動力桿約 52.5%。六型內跨機系腳蹬最高約 8.0%，襟翼控制最高約 9.6%。這些數字用來找出共用幾何，無法衡量與實機的相似程度。
