# v570 垂直尾翼和方向舵

## 檢查範圍

以 v569 機隊 321 型為基準，先看逐型側投影與分件，再檢查活動。292 型有方向舵控制，其餘 29 型為直升機，未把尾旋翼當成方向舵。對 34 型修正個案列出依據。沒有把 321 型都當成有獨立原廠尺寸圖可用。

- 22 型有可見的外形調整。7 型 Citation 以機頂尾翼座附近為基準重定位垂尾截面、舵軸和配平片或參考點。727 的上下兩段各自保留偏轉空間。ATR 72 使用現有家族結構，依軸線補上下護罩。DA40 上端延伸保留平尾活動空間。
- 18 型換上有配平片切口的舵面後，Blender 承襲舊的父層逆矩陣，又扣掉一次鉸鏈位置，GLB 也帶出相同錯誤。修正後，中立時舵面和機體共享座標原點。與外形調整重疊 6 型，故總數為 34 型。共用匯出工具已同步修正。
- 實機圖片用於比例和方向比對，照片版權屬原攝影者，不隨模型散布。公開圖通常無舵縫公差和護罩內部尺寸。此處以側視輪廓和模型活動空間估算，非原廠 CAD。通用 Citation 沿用原模型的 XLS 基準，M2、CJ3、XLS、X、727 改型、Phenom 300、SR 系列等部分照片或三視圖為同系列交叉參考，不能據此判定某一架飛機的改裝狀態。CJ1 至 CJ4 另參考型別證書做型號辨識。只修離線位移的 12 型以網站的中立舵面為幾何基準。

## 各型資料

| 機型 ID | 修正內容 | 規格或系列圖 | 實機外形 |
|---|---|---|---|
| `citation` | 固定垂尾後緣、離線位移 | [規格與機型資料](<https://tadistributors.com/wp-content/uploads/2016/03/SD-XLS-Unit-6172-to-TBD-2015-Oct.pdf>)  | [照片](<https://eclair.aero/about-us/news/expansion-of-fleet-with-cessna-citation-xls-gen2>) |
| `citationm2` | 後掠、舵縫與鉸鏈、離線位移 | [規格與機型資料](<https://cessna.txtav.com/-/media/cessna/files/product-cards/citation/citation_m2_gen3_product_card.ashx#page=2>) [系列圖](<https://africair.com/wp-content/uploads/2016/03/SD-M2-Unit-0900-to-TBD-2015-Oct.pdf#page=8>) | [照片](<https://aircraftexchange.com/jet-aircraft-for-sale/details/9092/2024-cessna-citation-m2>) |
| `citationcj3` | 後掠、舵縫與鉸鏈、離線位移 | [規格與機型資料](<https://cessna.txtav.com/-/media/cessna/files/product-cards/citation/citation_cj3_gen3_product_card.ashx#page=2>) [系列圖](<https://tadistributors.com/wp-content/uploads/2016/03/SD-CJ3-Unit-0451-to-TBD-2015-Oct.pdf#page=8>) | [照片](<https://aircraftexchange.com/jet-aircraft-for-sale/details/5168/2006-cessna-citation-cj3>) |
| `citationcj4` | 後掠、舵縫與鉸鏈、離線位移 | [規格與機型資料](<https://cessna.txtav.com/-/media/cessna/files/product-cards/citation/citation_cj4_gen3_product_card.ashx#page=2>) [系列圖](<https://tadistributors.com/wp-content/uploads/2016/03/SD-CJ4-Unit-0200-to-TBD-2015-Oct.pdf#page=8>) | [照片](<https://www.avionews.it/item/1260714-cessna-citation-cj4-gen3-prototype-aircraft-takes-flight.html>) |
| `citationxls` | 固定垂尾後緣、離線位移 | [規格與機型資料](<https://tadistributors.com/wp-content/uploads/2016/03/SD-XLS-Unit-6172-to-TBD-2015-Oct.pdf>)  | [照片](<https://eclair.aero/about-us/news/expansion-of-fleet-with-cessna-citation-xls-gen2>) |
| `citationlat` | 後掠、舵縫與鉸鏈、離線位移 | [規格與機型資料](<https://tadistributors.com/wp-content/uploads/2016/03/SD-Latitude-Unit-0031-to-TBD-2015-Oct.pdf#page=8>)  | [照片](<https://holsteinaviation.com/citation-latitude-sn-680a-0249>) |
| `citationlong` | 後掠、舵縫與鉸鏈 | [規格與機型資料](<https://cessna.txtav.com/-/media/cessna/files/product-cards/citation/citation_longitude_product_card.pdf#page=2>)  | [照片](<https://aircraftexchange.com/jet-aircraft-for-sale/details/3655/2020-cessna-citation-longitude>) |
| `c750` | 後掠、舵縫與鉸鏈 | [規格與機型資料](<https://winglet-technology.com/brochure/CitationXPlus_Specs_Description.pdf#page=6>)  | [照片](<https://www.jetaviva.com/aircraft/2007-cessna-citation-750-x/>) |
| `c750p` | 後掠、舵縫與鉸鏈 | [規格與機型資料](<https://winglet-technology.com/brochure/CitationXPlus_Specs_Description.pdf#page=6>)  | [照片](<https://www.guardianjet.com/aircraft-for-sale-listings/aircraft-for-sale.cfm?aid=Cessna-Citation+X+-502-333>) |
| `ascend` | 固定垂尾後緣 | [規格與機型資料](<https://cessna.txtav.com/en/citation/ascend>)  | [照片](<https://www.rtx.com/news/news-center/2025/10/14/textron-aviation-debuts-cessna-citation-ascend-powered-by-rtxs-pratt-whitney>) |
| `p180` | 固定垂尾後緣 | [規格與機型資料](<https://www.piaggioaerospace.it/yep-content/media/PiaggioAerospace_AvantiEVO.pdf#page=2>)  | [照片](<https://www.flyfinland.fi/view/28689>) |
| `calidus` | 固定垂尾後緣 | [規格與機型資料](<https://www.auto-gyro.com/wp-content/uploads/2023/downloads/POH/Calidus/POH%20Calidus%20912%20914%20Version%204.1%20english.pdf>)  | [照片](<https://www.flugzeug-bild.de/bild/kleinflugzeuge~tragschrauber~autogyro-europe-caldius/97674/autogyro-calidus-d-mnyc-startet-in-mueggenhausen.html>) |
| `b721` | 雙舵段間隙 | [規格與機型資料](<https://www.boeing.com/content/dam/boeing/v2/airports/acaps/727.pdf>)  | [照片](<https://www.jetphotos.com/photo/512823>) |
| `b721c` | 雙舵段間隙 | [規格與機型資料](<https://www.boeing.com/content/dam/boeing/v2/airports/acaps/727.pdf>)  | [照片](<https://www.generalaviationalbum.ca/boeing-727-171c-c-fpxd-53028-1.html>) |
| `b721qc` | 雙舵段間隙 | [規格與機型資料](<https://www.boeing.com/content/dam/boeing/v2/airports/acaps/727.pdf>)  | [照片](<https://airlinersgallery.smugmug.com/Airlines-Caribbean/Airlines-Haiti/Hanair-Haiti-National-Airlines>) |
| `b727` | 雙舵段間隙 | [規格與機型資料](<https://www.boeing.com/content/dam/boeing/v2/airports/acaps/727.pdf>)  | [照片](<https://www.dusinfo.net/showpic.php?id=13879>) |
| `b722a` | 雙舵段間隙 | [規格與機型資料](<https://www.boeing.com/content/dam/boeing/v2/airports/acaps/727.pdf>)  | [照片](<https://www.planespotters.net/photo/1135087/cp-2294-lloyd-aereo-boliviano-lab-boeing-727-2j4-adv>) |
| `b722f` | 雙舵段間隙 | [規格與機型資料](<https://www.boeing.com/content/dam/boeing/v2/airports/acaps/727.pdf>)  | [照片](<https://aeroxplorer.com/viewphoto.php?id=36827>) |
| `atr72` | 上下鉸鏈護罩 | [規格與機型資料](<https://www.atr-aircraft.com/wp-content/uploads/2020/07/Factsheets_-_ATR_72-600.pdf>)  | [照片](<https://www.atr-aircraft.com/presspost/atr-delivers-first-atr-72-600-to-air-corsica-with-brand-new-pw127xt-engine/>) |
| `atr72f` | 上下鉸鏈護罩 | [規格與機型資料](<https://www.atr-aircraft.com/wp-content/uploads/2022/06/ATR_Fiche72-600F-3.pdf>)  | [照片](<https://www.atr-aircraft.com/aircraft-services/aircraft-family/atr-72-600f-freighter/>) |
| `vl3` | 固定垂尾後緣 | [規格與機型資料](<https://www.jmbaircraft.com/en/vl3>)  | [照片](<https://www.jmbaircraft.de/second-hand-flugzeug.html>) |
| `da40` | 修整舵縫並延長舵頂 | [規格與機型資料](<https://www.diamondaircraft.com/en/private-owners/aircraft/da40/tech-specs/>)  | [照片](<https://www.aircraft.com/aircraft/196639825/n197ds-2005-diamond-da40>) |
| `l410ng` | 離線位移 | [規格與機型資料](<https://www.let.cz/documents/katalog-L410-NG_ang.pdf#page=19>)  | [照片](<https://www.flugzeug-bild.de/name/galerie/kategorie/Passagierflugzeuge~Let~L-410.html>) |
| `phenom300ev` | 離線位移 | [規格與機型資料](<https://embraer.com/media/prehi32t/114-2025-brochure-phenom-300e-18-fb-eletronic.pdf#page=10>)  | [照片](<https://www.planespotters.net/photo/1823705/ok-pha-atmospherica-aviation-embraer-phenom-300e-emb-505>) |
| `cj1` | 離線位移 | [EASA 型證](<https://www.easa.europa.eu/en/downloads/7368/en#page=8>)  | [照片](<https://www.aircraft.com/aircraft/192262845/2002-cessna-citation-cj1>) |
| `cj2` | 離線位移 | [EASA 型證](<https://www.easa.europa.eu/en/downloads/7368/en#page=22>)  | [照片](<https://aircraftexchange.com/jet-aircraft-for-sale/details/6074/2003-cessna-citation-cj2>) |
| `cj3` | 離線位移 | [EASA 型證](<https://www.easa.europa.eu/en/downloads/7368/en#page=33>)  | [照片](<https://globaljet.aero/en/cessna-citation-cj3>) |
| `cj4` | 離線位移 | [EASA 型證](<https://www.easa.europa.eu/en/downloads/7368/en#page=43>)  | [照片](<https://www.planespotters.net/photo/942426/d-cjkp-private-cessna-525c-citationjet-cj4>) |
| `m500` | 離線位移 | [規格與機型資料](<https://www.piper.com/wp-content/uploads/2021/02/2021_M500-Spec-Book_Lo-Res.pdf>)  | [照片](<https://www.aeronavesavenda.com/piper-m500-2020-syncjet/>) |
| `m350` | 離線位移 | [規格與機型資料](<https://www.piper.com/wp-content/uploads/2021/02/2021_M350-Spec-Book_Lo-Res.pdf>)  | [照片](<https://aviationweek.com/business-aviation/aircraft-propulsion/20twenty-pipers-high-flying-m350-piston-single>) |
| `sr22` | 離線位移 | [規格與機型資料](<https://cirrusaircraft.com/aircraft/sr-series/>)  | [照片](<https://www.aircraft.com/aircraft/241635437/n564ba-2024-cirrus-sr22-g7>) |
| `sr22t` | 離線位移 | [規格與機型資料](<https://cirrusaircraft.com/aircraft/sr-series/>)  | [照片](<https://www.rodbearden.com/Oshkosh%202022/Aircraft%20C/Cirrus%20SR22T%20N274MT%202.html>) |
| `p2010` | 離線位移 | [規格與機型資料](<https://tecnam.com/aircraft/p2010-tdi/>)  | [照片](<https://www.planesalesusa.com/details/Listing/Single-Engine-Propeller/12816/2016-Tecnam-P2010-Aircraft>) |
| `an14` | 離線位移 | [規格與機型資料](<https://www.antonov.com/en/history/an-14>)  | [照片](<https://an-14.ru/>) |

## 重建與驗證

1. 在 v569 模型與對應的 model-assets-v569 本機來源上，以 Blender 背景模式執行 `-b --factory-startup --python-exit-code 1 -P tools/refine_fins570.py`。只執行一次，輸出到 `models_src/fins570/<id>/`。後緣調整以 21 個姿態求可行行程，再留餘量，不縮限舵角。
2. 執行 `-b --factory-startup --python-exit-code 1 -P tools/check_fins570.py -- --stage --full`，檢視輸出 `after.json` 的接觸件名稱。通過後以同名檔安裝模型、Blender 與 GLB，僅將有變更的七列 kit.json 合併至 models/yaw-kit.json。縮圖使用 make_thumb.py 的深度模式，剪影使用 build_silhouettes.py。正式發布時須先封存 68 個來源與可攜檔的變更，核對遠端標籤及轉址。
3. 安裝後移除 --stage 重驗。34 型各取 101 個方向舵姿態，其餘有方向舵者各 21 個，獨立配平片加驗兩端及中立。比對方向舵與固定垂尾、固定平尾三角面。51 型有軸件或連桿的裝配接觸。未見舵葉穿過固定翼面。這是離散姿態檢查，未涵蓋所有動件任意組合。Blender 逐檔檢查中立位置與新網格，GLB 核對位置及改軸的四元數。
4. 網站另跑 check_flight_motion.cjs 全機隊，check_viewer_batches.cjs 及 check_takeoff.cjs 針對改動的 34 型。三者均以本機 Three.js 路徑為第一參數。

## 本機測試與檔案索引

Citation M2 與 ATR 72 以 v569 為基準，各以 1280×720、390×844、820×1180 連續操作方向舵。12 組皆達 0.99 行程，均無 ≥50 毫秒的影格。新版 P95 幀間隔 7.1 至 8.1 毫秒。首幀有波動，M2 桌面 629 → 777 毫秒，手機尺寸 572 → 470 毫秒。各組測試一次，無法藉此推論實體手機或冷啟動效能。

以下是 v570 網站、工具和本機模型檔。暫存比對圖、參考資料、測試輸出和模型中間產物集中於 `models_src/fins570/`，不納入正式站。

<details>
<summary>展開逐檔清單</summary>

- `Progress.md`
- `assets/silhouettes/b721.png`
- `assets/silhouettes/b721c.png`
- `assets/silhouettes/b721qc.png`
- `assets/silhouettes/b722a.png`
- `assets/silhouettes/b722f.png`
- `assets/silhouettes/b727.png`
- `assets/silhouettes/c750.png`
- `assets/silhouettes/c750p.png`
- `assets/silhouettes/citation.png`
- `assets/silhouettes/citationlat.png`
- `assets/silhouettes/citationlong.png`
- `assets/silhouettes/citationxls.png`
- `assets/silhouettes/da40.png`
- `assets/thumb_ascend.png`
- `assets/thumb_atr72.png`
- `assets/thumb_atr72f.png`
- `assets/thumb_b721.png`
- `assets/thumb_b721c.png`
- `assets/thumb_b721qc.png`
- `assets/thumb_b722a.png`
- `assets/thumb_b722f.png`
- `assets/thumb_b727.png`
- `assets/thumb_c750.png`
- `assets/thumb_c750p.png`
- `assets/thumb_calidus.png`
- `assets/thumb_citation.png`
- `assets/thumb_citationcj3.png`
- `assets/thumb_citationcj4.png`
- `assets/thumb_citationlat.png`
- `assets/thumb_citationlong.png`
- `assets/thumb_citationm2.png`
- `assets/thumb_citationxls.png`
- `assets/thumb_da40.png`
- `assets/thumb_p180.png`
- `assets/thumb_vl3.png`
- `compare.html`
- `distance.html`
- `docs/fins570.md`
- `fleet.html`
- `js/theme.js`
- `js/viewer.js`
- `models/ascend.json`
- `models/atr72.json`
- `models/atr72f.json`
- `models/b721.json`
- `models/b721c.json`
- `models/b721qc.json`
- `models/b722a.json`
- `models/b722f.json`
- `models/b727.json`
- `models/blender/an14.blend`
- `models/blender/ascend.blend`
- `models/blender/atr72.blend`
- `models/blender/atr72f.blend`
- `models/blender/b721.blend`
- `models/blender/b721c.blend`
- `models/blender/b721qc.blend`
- `models/blender/b722a.blend`
- `models/blender/b722f.blend`
- `models/blender/b727.blend`
- `models/blender/c750.blend`
- `models/blender/c750p.blend`
- `models/blender/calidus.blend`
- `models/blender/citation.blend`
- `models/blender/citationcj3.blend`
- `models/blender/citationcj4.blend`
- `models/blender/citationlat.blend`
- `models/blender/citationlong.blend`
- `models/blender/citationm2.blend`
- `models/blender/citationxls.blend`
- `models/blender/cj1.blend`
- `models/blender/cj2.blend`
- `models/blender/cj3.blend`
- `models/blender/cj4.blend`
- `models/blender/da40.blend`
- `models/blender/l410ng.blend`
- `models/blender/m350.blend`
- `models/blender/m500.blend`
- `models/blender/p180.blend`
- `models/blender/p2010.blend`
- `models/blender/phenom300ev.blend`
- `models/blender/sr22.blend`
- `models/blender/sr22t.blend`
- `models/blender/vl3.blend`
- `models/c750.json`
- `models/c750p.json`
- `models/calidus.json`
- `models/citation.json`
- `models/citationcj3.json`
- `models/citationcj4.json`
- `models/citationlat.json`
- `models/citationlong.json`
- `models/citationm2.json`
- `models/citationxls.json`
- `models/da40.json`
- `models/glb/an14.glb`
- `models/glb/ascend.glb`
- `models/glb/atr72.glb`
- `models/glb/atr72f.glb`
- `models/glb/b721.glb`
- `models/glb/b721c.glb`
- `models/glb/b721qc.glb`
- `models/glb/b722a.glb`
- `models/glb/b722f.glb`
- `models/glb/b727.glb`
- `models/glb/c750.glb`
- `models/glb/c750p.glb`
- `models/glb/calidus.glb`
- `models/glb/citation.glb`
- `models/glb/citationcj3.glb`
- `models/glb/citationcj4.glb`
- `models/glb/citationlat.glb`
- `models/glb/citationlong.glb`
- `models/glb/citationm2.glb`
- `models/glb/citationxls.glb`
- `models/glb/cj1.glb`
- `models/glb/cj2.glb`
- `models/glb/cj3.glb`
- `models/glb/cj4.glb`
- `models/glb/da40.glb`
- `models/glb/l410ng.glb`
- `models/glb/m350.glb`
- `models/glb/m500.glb`
- `models/glb/p180.glb`
- `models/glb/p2010.glb`
- `models/glb/phenom300ev.glb`
- `models/glb/sr22.glb`
- `models/glb/sr22t.glb`
- `models/glb/vl3.glb`
- `models/p180.json`
- `models/vl3.json`
- `models/yaw-kit.json`
- `tools/check_fins570.py`
- `tools/refine_fins570.py`
- `tools/sync_yaw.py`
- `versus.html`
- `viewer.html`

</details>
