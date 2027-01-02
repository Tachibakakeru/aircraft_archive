# 商務機風扇旋向複查及模型驗證

觀察基準為機頭正視進氣口。ALF（aft looking forward）從機尾向前看，兩個視角的時鐘方向相反。此處只談低壓風扇，不從附件傳動軸、塗裝或影片中高速葉片的視覺殘影推算。

## Embraer Phenom 100EX　PW617F1-E

結論為正面逆時針。這是兩份官方文件交叉比對的結論，不是取得 F1-E 原廠維修手冊內頁。

- [NTSB DCA15MA029，動力組報告第 5 頁](https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=.PDF&FileName=Powerplant+Group+Chairman%27s+Report-Master.PDF&ID=40435722#page=5) 說明 PW617F-E 轉子由後向前觀察為順時針。
- [紐西蘭民航局 TAR 13/21B/17，第 3 節末段](https://www.aviation.govt.nz/assets/aircraft/type-acceptance-reports/PW617F-E.pdf#page=5) 明確指出 F1-E 沿用同一引擎，增推來自 N2 上限、軟體與燃油計量裝置限位的改動。第 4 節也列出共用的維修及零件手冊。
- [EASA PW617 系列型別資料](https://www.easa.europa.eu/en/downloads/7629/en) 第 III、V 節可核對低壓系統、P&WC 3072162 維修手冊及 ER 6331 安裝手冊。[jetAVIVA 實機展示 0:27](https://www.youtube.com/watch?v=PjFl5mkSR_M&t=27s) 為 100EX 機身與短艙參照，無法靠該鏡頭追蹤葉片。

## Dassault Falcon 8X　PW307D

三具風扇維持 v578 正視順時針。現有間接資料支持正視逆時針的可能性，但缺 D 型直接證據。[本機預覽](http://localhost:8000/models_src/power579/index.html) 的方向切換只作用在預覽上。未改正式模型、Blender 或 GLB。

- [Dassault 8X S/N 432 原廠規格第 4 頁](https://www.dassaultfalcon.com/app/uploads/2025/07/E-Catalogue-F8X-432-Light.pdf#page=4) 記載三具 PW307D。[EASA PW307 系列](https://www.easa.europa.eu/en/downloads/7735/en) 第 V 節列出 D 型維修手冊 30P3242、安裝手冊 30P3400，未取得可公開核對旋向的對應內頁。
- [ANAC EM-2003T04-03 第 5、6 頁](https://sistemas.anac.gov.br/Certificacao/Produtos/Espec/EM-2003T04-03i.pdf#page=5) 第 9 註的 CW／CCW 是面向附件安裝座的傳動方向，不能外推至風扇。
- [Falcon 7X 訓練教材副本，ATA 72 Engine Overview](https://www.scribd.com/document/702082638/F7X-SDD-Powerplant) 的順時針描述限於由後向前看 PW307A。[P&WC 發表資料](https://www.globenewswire.com/news-release/2014/05/19/1419094/0/en/Pratt-Whitney-Canada-Launches-PW307D-Turbofan-Engine-to-Power-New-Dassault-Falcon-8X-Business-Jet.html) 與 [BCA 試飛報告 PW307D Turbofans](https://assets.informa.com/digitaleditions/BCA/BCA_201511.pdf#page=81) 支持 D 型由 A 型改良，尚未明載 D 型旋向。
- [Bank Angle 標示 Falcon 8X 的實機影片](https://www.youtube.com/watch?v=sbOqrpARHpo&t=48s) 抽看 0:48、0:53、1:13、1:37、2:01。側發角度、陰影與模糊使扇葉或單一錐帽標記難以連續追蹤。中央 S 形進氣道也不提供直視風扇的視線。仍需原廠明示，或已確認機型且未鏡像的靜止至起轉連續特寫。

## 重建及複驗

- 以 v578 及 model-assets-v578 為基線，Blender 背景執行 `-b --factory-startup --python-exit-code 1 -P tools/power579.py`。沿用 power578 的驗證器，將三種格式先輸出至 models_src/power579/phenom100ex/，重開比對成功後再分別複製到 models、models/blender、models/glb。安裝完成後不要將離線檔加入 main。
- 兩個軸均指向 -X，將兩處展示轉速由 533 改為 -533，淨方向為 +X。以檢視器逐幀追蹤原本朝上的參考向量，在 3%、15%、75%、100% 各跑 120 步，每步 1/60 秒。相鄰向量叉積的 X 分量均由負轉正。沒有調整真機額定轉速、葉型或其他機構。
- 2 條離線動畫共 482 個取樣，GLB 與 Blender 四元數比對通過。全庫 675 條 GLB 旋向檢查通過。兩型的啟停與整流罩、適用的反推測試通過，停轉開罩與關罩旋轉的網格抽樣未見干涉。這不保證任意組合的連續淨空。
