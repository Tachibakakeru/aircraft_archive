# 寬體客機特殊艙段

[建模程式](../../tools/wide_special.py) 的 `build(o,k)` 接受 `a346`、`dc10`、`md11` 或 `b779`。主程式建立前 11 個視角後呼叫一次，將回傳的兩組繁中、英文、日文標籤依序接到第 12、13 頁籤。只用 `o.save`、`o.view`。各展區有地板、頂板、側壁與兩端封板，採公尺、+Y 向上、−Z 朝機鼻，座標在 Z 20 至 32 公尺之間。展區位置與主艙分開，不能據此量測實機站位。

所有零件均為程序生成的靜態網格，依材質合批，名稱以 `Annex ` 起頭。照片只供比對，未嵌入模型或用作貼圖。艙段長度、設備尺寸、顏色和照片外的收邊依畫面估計，燈箱、窗景和螢幕以固定色塊或幾何表現。模型不供維修、設備操作或逃生訓練使用。

## A340-600　漢莎航空下艙

[漢莎 2026 年 3 月座位圖與下層平面圖](https://www.lufthansa.com/content/dam/lh/documents/discover-lufthansa/lufthansa-fleet/346/202603_A346_8-56-28-189.pdf) 的 8／56／28／189 席版本顯示，樓梯向機鼻方向下行，左舷三間、右舷兩間。比對 [Matthew Klint 的親訪紀錄](https://liveandletsfly.com/lufthansa-a340-600-downstairs-lavatories/)。

- **下艙樓梯**依[梯口護門](https://liveandletsfly.com/wp-content/uploads/2026/09/Lufthansa-A340-600-Downstairs-Lavatory-11.jpeg)、[向下俯視](https://liveandletsfly.com/wp-content/uploads/2026/09/Lufthansa-A340-600-Downstairs-Lavatory-3.jpeg)和[頂部圖示](https://liveandletsfly.com/wp-content/uploads/2026/09/Lufthansa-A340-600-Downstairs-Lavatory-1.jpeg)製作開啟的護門、雙扶手、深色踏面、亮邊與弧頂。展示採 12 階，高差約 2.17 公尺，梯口側邊以內襯封閉。
- **盥洗室前廳**依[前廳全景](https://liveandletsfly.com/wp-content/uploads/2026/09/Lufthansa-A340-600-Downstairs-Lavatory-8.jpeg)和[端牆近照](https://liveandletsfly.com/wp-content/uploads/2026/09/Lufthansa-A340-600-Downstairs-Lavatory-4.jpeg)製作門鎖、占用指示、直立燈箱、握桿與橫紋端牆。保留五扇門，省略門後空間與後方儲藏通道。

## DC-10　National Airlines 下艙餐飲配置

依 [Roger Hall 分享的 National Airlines 下艙原照與圖說](https://www.linkedin.com/posts/rogerhall-lxm_lower-galley-on-dc10-back-in-the-day-elevators-activity-7087540406497779712-aJwv)製作。照片可見原圖說及航空公司署名，未確認攝影者。另參考[歷史影像 DC-10 Food Service 的鏡頭說明](https://www.youtube.com/watch?v=qLkUQSlcB7Q)，其中記載下艙備餐、上艙自升降機取出餐車的過程。

- **下艙廚房**呈現兩排櫃體、深色爐門、頂部旋鈕、長檯邊、橫向燈條和帶腳輪的餐車。黑白照片未提供配色，兩側設備數量與間距取展示值。
- **雙升降機**可見兩扇窄長觀察窗、門檻和中央控制柱。僅表現有下艙廚房與雙升降機的配置，未指定子型或註冊號。門固定關閉，後方沒有井道，按鍵排列為示意。

## MD-11　荷航 PH-KCI 機尾廚房

[Jeroen Stroes 於 2009 年 8 月 19 日拍攝的 PH-KCI 尾廚](https://www.jetphotos.com/photo/6665432)標明位置在二號引擎下方。兩個視角都以[這張實拍大圖](https://cdn.jetphotos.com/full/1/79934_1252440857.jpg)的同一個轉角為準。另比對 [Finnair OH-LGC 中段廚房](https://www.jetphotos.com/photo/236638)與 [Swiss 前廚房](https://www.jetphotos.com/photo/403199)，兩者的櫃面與電器配置不同。

- **機尾廚房**朝機尾看，左側為兩層開放格架、凹弧隔板與紅色止擋，沿檯面轉向藍色上櫃與四個淺色餐箱。下層黃、藍餐車部分拉出，保留原照的備餐狀態。
- **咖啡站**靠近三組沖煮器，分出濾杯、把手、出水閥、接水格柵、下方容器架及旁邊的控制列。空格總數、餐車拉出距離、簾幕與畫面外的隔牆依展示空間調整。未推定其他 MD-11 客機或貨機沿用此配置。

## 777-9　N779XW 試飛設備

[The MileLion 於 2022 年新加坡航展登機拍攝的紀錄](https://milelion.com/2022/02/15/first-look-inside-the-boeing-777x-at-the-singapore-airshow/)指明註冊號為 N779XW。機型背景另見[波音 777X 資料](https://www.boeing.com/Commercial/777X)。

- **試飛工作站**比對[中央計測席正面](https://milelion.com/wp-content/uploads/2022/02/PXL_20220213_084025271-1.jpg)與[窗邊獨立架](https://milelion.com/wp-content/uploads/2022/02/photo_2022-02-14_13-09-43.jpg)。中央配置兩張有側翼頭靠、交叉椅腳與紅帶背袋的座椅，面對實體儀表、撥桿、疊屏及鍵盤。靠窗另設單屏席、設備箱與地板警示條。
- **儀器機架**從反面看[機架、線束及露出的上方機體結構](https://milelion.com/wp-content/uploads/2022/02/PXL_20220213_083615041.jpg)。分出框架斜撐、橫置瓶體與支架、通風槽、資料插座、導線、地板固定條、隔熱襯層與線槽。舷窗以不透明亮面封底。
- 兩處工作席集中在同一短艙段，簡化了機架數量、設備安裝高度、艙壁及間距。螢幕曲線是自繪靜態圖形，沒有使用實際試飛數據。瓶體用途及接線定義未經確認。未建模[其他區域的壓艙水槽](https://milelion.com/wp-content/uploads/2022/02/PXL_20220213_083907687-1.jpg)，也不代表量產客艙。

## 獨立驗收

以空白的 `Airliner('a320')` 實例單獨呼叫各機型的 `build`，解碼 `save` 產生的量化頂點與索引，核對名稱、範圍、三語標籤、兩個視角與零新增動件。使用 Blender 5.2.1 背景模式、兩執行緒，依 +Y 向上重建八張視圖。每個鏡位的眼點至目標點之間均無遮擋，另抽測六個軸向及 96 個隨機方向，都有網格命中。此抽查不涵蓋任意移動鏡頭、整機匯出或實機手機效能。

| 機型 | 材質網格數 | 最大單網格頂點 | 展區三角面 |
|---|---:|---:|---:|
| A340-600 | 20 | 880 | 11,308 |
| DC-10 | 13 | 904 | 7,728 |
| MD-11 | 19 | 1,936 | 17,792 |
| 777-9 | 38 | 2,504 | 42,672 |
