# v558　A330neo 與 An-178 的反推內構

## A330-800、A330-900　Trent 7000

[Airbus A330 Aircraft Characteristics，2025 年 12 月，§2-12-0](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2025-12/AC_A330_20251201.pdf#page=217) 的 Trent 7000 段說明兩半 C 形旁通道之間有上、下分隔壁。液壓機構帶動滑套和阻流門，風扇氣流經格柵轉向。這一段和同章 Trent 700 的四扇翻門構型不同。[Safran A330neo 短艙資料](https://www.safran-group.com/products-services/airbus-a330neo-nacelles) 用來核對供應型號與外觀。

[Airbus A330 MPD Rev 26，2021 年 7 月，§2-78](https://www.portail-navigabilite.online/espace_inspecteurs/uploads/mpd_a330v1_r26_i00.pdf#page=416) 的工作項目可確認以下部件存在。

- 783100-N1-1 適用 -800、-900，涉及主鎖與同步軸。模型增加鎖體和同步軸護套，未模擬鎖止邏輯或軸內傳動。
- 783200-N1-1 指定 Trent 7000，涉及格柵、阻流門與其機構、滑套內面等。模型維持滑套和阻流門不同的運動曲線，新增固定筒身、環形導套、活塞桿與滑套連接座。桿端跟隨同側滑套，收回時進入中空筒身。
- 同節的防火、密封和定位磨耗件作為分隔壁防護面、封條、導軌耐磨片的依據。模型保留兩側旁通空間，支架末端接到滑套內襯。

| 機型 | 實機影像 | 本機查看重點 |
| --- | --- | --- |
| [A330-800](http://localhost:8000/models_src/reverse558/index.html#a338) | [9K-API 進場](https://commons.wikimedia.org/wiki/File:9K-API_JFK_Landing_31R_KU_A330_841_Al_Shuwai_Small_Beacon_(52785354119).png)、[F-WWYS 著陸](https://www.jetphotos.com/photo/9952237) | 用作動筒近觀切換收起和半程，觀察固定筒身、活塞桿與滑套接點。 |
| [A330-900](http://localhost:8000/models_src/reverse558/index.html#a339) | [RP-C3906 短艙](https://commons.wikimedia.org/wiki/File:Rolls-Royce_Trent_7000_on_RP-C3906_MNL_2023-08-05.jpg)、[Corsair 換發照片](https://www.gate7.online/post/maintenance-d-un-airbus-a330neo-corsair) | 左側剖視比對翼下上分隔壁、下部接縫與阻流門，切至正後方查看兩半流道。 |

兩型採相同發動機原理，分別以該機風扇中心、機長和掛架定位。外部照片可核對安裝與分縫，無法據此數出內部零件。每半六片阻流門、每半一組可見液壓作動器、行程、支座與護套走向皆為教學取樣。未取得這組短艙對應的原廠零件分解圖，未將其他引擎的數量當作 Trent 7000 規格。

## An-178　D-436-148FM

[安托諾夫機型頁](https://www.antonov.com/en/aircraft/an-178)、[機型型錄](https://antonov.com/en/file/hADqQn7lEwEJs?inline=1) 和 [Motor Sich 的 FM／FM-1 資料](https://motorsich.com/ukr/products/aircraft/tde/d-436-148fm-fm-1/) 用來辨識型號。[FM 飛試紀錄](https://www.wing.com.ua/content/view/16104/38/) 說明換發時間，避免從較早的首飛照片推斷 FM 內部佈局。

- [右側斜前方照片](https://defence-ua.com/people_and_company/dp_antonov_zamovilo_sche_chotiri_novih_dviguniv_d_436_148fm-4021.html)、[從排氣端看同側](https://defence-ua.com/media/contentimages/71760d62d5ab28dc.jpg) 和 [另一張實拍](https://www.wing.com.ua/content/view/29968/38/) 可見格柵分區、帶肋的灰色封板、兩端金屬箍與縱向凹槽。
- [另一側實拍](https://defence-ua.com/media/illustration/articles/d3061e6fbed6fac0.jpg) 在對應位置仍看得到葉片。[較早展品](https://www.ato.ru/content/motor-sich-pokazal-dvigatel-dlya-178) 也呈現這種格柵。模型按引擎自身左右配置，兩具引擎均把封板置於機體右舷方向。
- 在 [An-178 預覽](http://localhost:8000/models_src/reverse558/index.html#an178) 選「展開」和「封板近觀」，再看「左引擎」。切換「對照舊版」可看到原先的整圈等距格柵。新格柵實際留出開口，封板下方已移除葉片。套筒後移時格柵保持固定。

公開照片能證實展品的兩側差異。沒有找到可確認裝機分區及精確尺寸的 FM 版 AMM／IPC。格柵細分、螺栓間距和支座尺寸依照片估算。每具十二片阻流門源自 [D-436-148 同族資料](https://www.redstar.gr/ru/letatelnye-aparaty-rossii/aviatsionnye-dvigateli/turboreaktivnyj-dvuhkonturnyj-dvigatel-d-436-148.html)，FM 的實際片數和行程仍待確認。

## 驗證界線

- [重建步驟](../models/blender/README.md#v558-反推內構) 使用相同的 v556 底檔，同步輸出站內模型、Blender 與 GLB。未套用模型剖切到可攜檔案。近觀剖視只在本機預覽中隱藏部分幾何。
- 活動網格與固定短艙、其他活動件每 1% 抽樣。另交叉檢查獨立操作的翼面和檢修罩，並逐格核對 GLB 關節。抽樣有其間隔，示範運動不作為實機維修或適航資料。
