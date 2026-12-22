param([switch]$Check, [string]$SourceDirectory, [string[]]$Models = @())
$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot

function Get-CommonsImageInfo($fileTitles, $width, $includeMetadata = $false) {
  $byTitle = @{}
  foreach ($title in @($fileTitles | Sort-Object -Unique)) {
    $escaped = [uri]::EscapeDataString($title)
    $size = if ($width -gt 0) { "?width=$width" } else { "" }
    $byTitle[$title] = @{ thumburl = "https://commons.wikimedia.org/wiki/Special:Redirect/file/${escaped}${size}" }
  }
  return $byTitle
}

function Get-ReferenceCrop($imageWidth, $imageHeight, $crop) {
  if ($crop.Count -ne 3 -or $imageWidth -le 0 -or $imageHeight -le 0) { throw "Invalid crop input" }
  $w = [int]($imageWidth * $crop[2]); $h = [int]($w * 9 / 16)
  $x = [int]($imageWidth * $crop[0]); $y = [int]($imageHeight * $crop[1])
  if ($w -le 0 -or $h -le 0 -or $x -lt 0 -or $y -lt 0 -or $x+$w -gt $imageWidth -or $y+$h -gt $imageHeight) { throw "Crop outside source image" }
  $outW = [Math]::Min(960, $w)
  return @{ X=$x; Y=$y; Width=$w; Height=$h; OutWidth=$outW; OutHeight=[Math]::Max(1,[int]($outW*$h/$w)) }
}

if ($Check) {
  $small = Get-ReferenceCrop 1000 750 @(.1,.2,.2)
  $large = Get-ReferenceCrop 5000 3500 @(.1,.2,.4)
  if ($small.OutWidth -ne 200 -or $large.OutWidth -ne 960) { throw "Crop must never upscale" }
  $rejected=$false
  try { Get-ReferenceCrop 1000 750 @(.9,.9,.5) | Out-Null } catch { $rejected=$true }
  if (!$rejected) { throw "Out-of-bounds crop was accepted" }
  if ((Get-CommonsImageInfo @('test.jpg') 0)['test.jpg'].thumburl.Contains('?width=')) { throw "Crops must use originals" }
  Write-Output 'Reference crop checks passed: original URL, no upscaling, bounds validation.'
  return
}

$photos = [ordered]@{
  "b738/overview.jpg" = "Boeing 737-800 (TC-SNR) 01.jpg"
  "b738/cockpit.jpg" = "The Flight Deck of the Boeing 737-800. (2956276002).jpg"
  "b738/fuselage.jpg" = "Forward fuselage of Virgin Australia (VH-YFC) Boeing 737-81D at Sydney Airport.jpg"
  "b738/engine.jpg" = "CFM-56 Lauda 737.jpg"
  "b738/wingtip.jpg" = "Winglet of Boeing 737-800.jpg"
  "b738/wing.jpg" = "Boeing 737-800 American Airlines, clean and shiny wing + winglet (4898075792).jpg"
  "b738/vstab.jpg" = "LN-RCY Boeing 737-800 Tail Scheme (7510635508).jpg"
  "b738/hstab.jpg" = "Boeing 737-800 Tail from Below.jpg"
  "b738/gear.jpg" = "737-800 main gear bay (3858029769).jpg"
  "a320/overview.jpg" = "Jetstar Airbus A320 VH-XNJ Perth 2023 (01).jpg"
  "a320/cockpit.jpg" = "Airbus A320-214 Vueling EC-HHA cockpit (5508849819).jpg"
  "a320/fuselage.jpg" = "Aft door of A320.jpg"
  "a320/engine.jpg" = "Philippine Airlines A320 Engine.jpg"
  "a320/wingtip.jpg" = "F-WWIQ Airbus A320 sharklet ILA 2012 07.jpg"
  "a320/wing.jpg" = "The Sharklet on our newest Airbus A320 (8657081970).jpg"
  "a320/vstab.jpg" = "Vertical stabilizer of A-320.jpg"
  "a320/hstab.jpg" = "Airbus-Höhenruder.jpg"
  "a320/gear.jpg" = "A320neo Nose Landing Gear.jpg"
  "b773/overview.jpg" = "Boeing 777-300ER, Geneva Airport, Le Grand-Saconnex (BL7C0540).jpg"
  "b773/cockpit.jpg" = "Boeing 777-200ER cockpit.jpg"
  "b773/fuselage.jpg" = "B-KPL Boeing 777 Cathay Pacific In OneWorld Colours Nose (9320566483).jpg"
  "b773/engine.jpg" = "Engine of Jet Airways Boeing 777-300ER.jpg"
  "b773/wingtip.jpg" = "Emirates 77W wing view, July 2015.jpg"
  "b773/wing.jpg" = "Emirates 77W wing view, July 2015.jpg"
  "b773/vstab.jpg" = "View of EVA Air Boeing 777-300ER tail.jpg"
  "b773/hstab.jpg" = "Boeing 777's Tail (2573279746).jpg"
  "b773/gear.jpg" = "B777 Landinggear (51127441259).jpg"
  "a359/overview.jpg" = "Airbus A350-941 F-WWCF MSN002 ILA Berlin 2016 17.jpg"
  "a359/cockpit.jpg" = "Airbus A-350 XWB F-WWYB cockpit view.jpg"
  "a359/fuselage.jpg" = "Airbus A350-900 (40862885025).jpg"
  "a359/engine.jpg" = "Airbus A350-941 F-WWCF MSN002 ILA Berlin 2016 23.jpg"
  "a359/wingtip.jpg" = "Airbus A-350 XWB F-WWYB winglet.jpg"
  "a359/wing.jpg" = "Airbus A350-941 F-WWCF MSN002 blended winglet ILA Berlin 2016 05.jpg"
  "a359/vstab.jpg" = "Airbus A350-941 F-WWCF MSN002 ILA Berlin 2016 18.jpg"
  "a359/hstab.jpg" = "Airbus A350-941 F-WWCF MSN002 ILA Berlin 2016 20.jpg"
  "a359/gear.jpg" = "Airbus A350-941 F-WWCF MSN002 main landing gear ILA Berlin 2016 06.jpg"
  "b789/overview.jpg" = "Qantas Boeing 787 VH-ZNM Perth 2026 (01).jpg"
  "b789/cockpit.jpg" = "Boeing 787-8 N787BA cockpit.jpg"
  "b789/fuselage.jpg" = "VN-A819 Boeing 787-9 Bamboo Airways LHR 23.3.22.jpg"
  "b789/engine.jpg" = "Boeing 787 engine chevrons.jpg"
  "b789/wingtip.jpg" = "Wingtip device of Boeing 787 (1).jpg"
  "b789/wing.jpg" = "Boeing 787 Dreamliner wing view.jpg"
  "b789/vstab.jpg" = "Vertical tail of B787 (1).jpg"
  "b789/hstab.jpg" = "Horizontal stabilizer of B787 (1).jpg"
  "b789/gear.jpg" = "Air India Boeing 787 Dreamliner N1008S PAS 2013 06 main landing gear.jpg"
  "a333/overview.jpg" = "AirAsia X Airbus A330 9M-XXQ Perth 2024 (02).jpg"
  "a333/cockpit.jpg" = "Airbus A330-302 Iberia EC-LYF cockpit (10983484845).jpg"
  "a333/fuselage.jpg" = "Airbus A330-300 (Air Canada) 333.jpg"
  "a333/engine.jpg" = "Rolls-Royce Trent 700 viewed from boarding gangway.jpg"
  "a333/wingtip.jpg" = "Wingtip device on a China Eastern Airlines Airbus A330-343.jpg"
  "a333/wing.jpg" = "02-JUL-2022 - QR184 VIE-DOH (A330-300 - A7-AEO) (04).jpg"
  "a333/vstab.jpg" = "Airbus A330 tail Leitwerk.jpg"
  "a333/hstab.jpg" = "China Eastern Airbus A330-300 B-6095 lining up at Taipei Songshan April 2026 3.jpg"
  "a333/gear.jpg" = "Landing gear on a Malaysian Airlines Airbus A330-300.jpg"
  "b748/overview.jpg" = "Lufthansa Boeing 747-8i at San Francisco September 2023.jpg"
  "b748/cockpit.jpg" = "Boeing 747-8I flight deck Beltyukov.jpg"
  "b748/fuselage.jpg" = "Boeing 747-8 Baden-Württemberg.jpg"
  "b748/engine.jpg" = "General Electric GEnx on 747-8I prototype.jpg"
  "b748/wingtip.jpg" = "2015 10 01 LH Boeing 747 8 D ABYT@EDDF left wingtip.jpg"
  "b748/wing.jpg" = "2015 10 01 LH Boeing 747 8 D ABYT@EDDF left wing.jpg"
  "b748/vstab.jpg" = "Boeing 747-8 of Korean Air at Los Angeles International Airport.jpg"
  "b748/hstab.jpg" = "Boeing 747-8F N5017Q inflight.jpg"
  "b748/gear.jpg" = "Boeing 747-8I landing gear.jpg"
  "a380/overview.jpg" = "Emirates Airbus A380 A6-EOG Perth 2024 (01).jpg"
  "a380/cockpit.jpg" = "Airbus A380 cockpit.jpg"
  "a380/fuselage.jpg" = "Airbus A380 front side.jpg"
  "a380/engine.jpg" = "A380 Engines.jpg"
  "a380/wingtip.jpg" = "British Airways Airbus A380-841 F-WWSK PAS 2013 10 Wingtip device.jpg"
  "a380/wing.jpg" = "A380 Wing.jpg"
  "a380/vstab.jpg" = "A380 Tail.jpg"
  "a380/hstab.jpg" = "A380-tail.JPG"
  "a380/gear.jpg" = "British Airways Airbus A380-841 F-WWSK PAS 2013 08 main landing gear.jpg"
  "b752/overview.jpg" = "Icelandair Boeing 757 TF-ISR Milan Malpensa 2024 (01).jpg"
  "b752/cockpit.jpg" = "Boeing 757-200 flight deck.jpg"
  "b752/fuselage.jpg" = "American Airlines B757-200 forward fuselage view in hangar.jpg"
  "b752/engine.jpg" = "British Airways B757 Heathrow Airport jet engine intake.jpg"
  "b752/wingtip.jpg" = "Boeing 757 winglet (4269906229).jpg"
  "b752/wing.jpg" = "Onboard the Boeing 757 (3390330324).jpg"
  "b752/vstab.jpg" = "Boeing 757-200 - Icelandair (tail).jpg"
  "b752/hstab.jpg" = "Icelandair tail at Oslo.jpg"
  "b752/gear.jpg" = "Ba b757-200 g-bpei closeup arp.jpg"
  "a321/overview.jpg" = "Finnair Airbus A321 OH-LZF Oslo Gardermoen 2024 (01).jpg"
  "a321/cockpit.jpg" = "Airbus A321 cockpit - G-EUXG British Airways.jpg"
  "a321/fuselage.jpg" = "Airbus A321-211, N827Q - open doors.jpg"
  "a321/engine.jpg" = "Airbus A321-231, Middle East Airlines (MEA) JP6762964.jpg"
  "a321/wingtip.jpg" = "Wingtip device of Airbus A-321-200.JPG"
  "a321/wing.jpg" = "Airbus A321 wingtip fence.jpg"
  "a321/vstab.jpg" = "TC-JRN Airbus A321 Turkish Airlines Tail (8633650011).jpg"
  "a321/hstab.jpg" = "TransAsia Airways Airbus A321-231 B-22612 Departing from Taipei Songshan Airport 20151003f.jpg"
  "a321/gear.jpg" = "Port side main landing gear of Finnair Airbus A321 OH-LZA.jpg"
  "b763/overview.jpg" = "Hawaiian Airlines (N592HA) Boeing 767-300ER at Sydney Airport.jpg"
  "b763/cockpit.jpg" = "AeroMexico Boeing 767-300ER cockpit.jpg"
  "b763/fuselage.jpg" = "Boeing 767-300ER United Airlines N656UA.jpg"
  "b763/engine.jpg" = "Air Canada Boeing 767-300ER with CF6-80 engines.jpg"
  "b763/wingtip.jpg" = "ALL NIPPON BOEING 767-300 WINGLETS AT NARITA AIRPORT TOKYO JAPAN JUNE 2012 (7456802526).jpg"
  "b763/wing.jpg" = "Boeing 767-323ER spoilers on descent to POS, AAL 1167, 11-29-12.jpg"
  "b763/vstab.jpg" = "ET-ALO at ADD.jpg"
  "b763/hstab.jpg" = "Ba b767-300 g-bnwa planform arp.jpg"
  "b763/gear.jpg" = "American Airlines B767-300ER main landing gear.jpg"
  "a332/overview.jpg" = "Airbus A330-200 Hainan AL (CHH) F-WWYJ - MSN 1168 - Will be B-6520 (5413679264).jpg"
  "a332/cockpit.jpg" = "13-08-06-Cockpit-d-alpa-a330-200.jpg"
  "a332/fuselage.jpg" = "KLM Airbus A330-200 PH-AOI nose section (3186787311).jpg"
  "a332/engine.jpg" = "Pratt & Whitney PW4000 turbofan with open cowling.jpg"
  "a332/wingtip.jpg" = "翼尖小翼02.JPG"
  "a332/wing.jpg" = "Window and wing inflight.jpg"
  "a332/vstab.jpg" = "KLM Airbus A330-200 PH-AOC tail (6924834528).jpg"
  "a332/hstab.jpg" = "Cyprus airways a330-200 5b-dbs arp.jpg"
  "a332/gear.jpg" = "VH-SSA 'Outback' Airbus A330-223 Strategic Airlines (7107083943).jpg"
  "b744/overview.jpg" = "Air New Zealand 747-400 sideview.jpg"
  "b744/cockpit.jpg" = "Boeing 747-400 cockpit.jpg"
  "b744/fuselage.jpg" = "KLM Boeing 747-400 PH-BFI nose section (10205055606).jpg"
  "b744/engine.jpg" = "Rolls Royce Trent jet engine, Qantas 747-400 (5381505855).jpg"
  "b744/wingtip.jpg" = "Winglet and nav light arp.jpg"
  "b744/wing.jpg" = "Elal 747-400 wing.jpg"
  "b744/vstab.jpg" = "KLM Boeing 747-400 PH-BFT tail (6972557066).jpg"
  "b744/hstab.jpg" = "Ba b747-400 g-bnle arp.jpg"
  "b744/gear.jpg" = "Boeing 747 main landing gear.jpg"
  "a346/overview.jpg" = "Etihad Airways Airbus A340-600 SYD Gilbert-1.jpg"
  "a346/cockpit.jpg" = "A340-642 flight deck.jpg"
  "a346/fuselage.jpg" = "G-VSHY Airbus A340-642 (cn 383) Virgin Atlantic Airways. (6100631197).jpg"
  "a346/engine.jpg" = "Iberia A340-600 Rolls-Royce Trent 500 engines.jpg"
  "a346/wingtip.jpg" = "Airbus A340-600 Wing.JPG"
  "a346/wing.jpg" = "A340-600 clean-wing bottom plan-view.jpg"
  "a346/vstab.jpg" = "Airbus A340-600 Tail assembly (8459395384).jpg"
  "a346/hstab.jpg" = "G-VBUG Airbus A346 Virgin Atlantic Tail (13891670573).jpg"
  "a346/gear.jpg" = "Thai airways a340-600 hs-tna takeoff arp.jpg"
  "b717/overview.jpg" = "Boeing 717, N483HA, Hawaiian Airlines.jpg"
  "b717/cockpit.jpg" = "N938AT Boeing 717 flight deck.jpg"
  "b717/fuselage.jpg" = "N937AT Boeing 717 Air Tran Nose (7438725424).jpg"
  "b717/engine.jpg" = "Boeing 717 MD95, Hawaiian, left port tail and engine, at gate (4389633539) (3).jpg"
  "b717/wingtip.jpg" = "11-APR-2022 - HA284 LIH-HNL (B717-200 - N488HA) (02).jpg"
  "b717/wing.jpg" = "Boeing 717 (1).jpg"
  "b717/vstab.jpg" = "EC-MGT 717 Volotea tailfin VGO.jpg"
  "b717/hstab.jpg" = "Air Tran Boeing 717 aka MD-95 - note tail surrface anhedral - frame 1049 (4906658072) (2).jpg"
  "b717/gear.jpg" = "QantasLink B717-231 (VH-NXO) departing Perth Airport.jpg"
  "cs100/overview.jpg" = "ITA Airways A220-100 EI-HLE 2024-06-15 Munich Airport p02.jpg"
  "cs100/cockpit.jpg" = "Bombardier CS100 (23463394635).jpg"
  "cs100/fuselage.jpg" = "Swiss, HB-JBC, Bombardier CS100 (31383514146).jpg"
  "cs100/engine.jpg" = "Bombardier CS100 at Brussels Airport (25272589779).jpg"
  "cs100/wingtip.jpg" = "Cabin window view of Swissair aircraft wings (24482756908).jpg"
  "cs100/wing.jpg" = "ITA Airways, I-ADVA, Airbus A220-100 (54007495525) at Milan Linate.jpg"
  "cs100/vstab.jpg" = "Swiss, HB-JBI, Airbus A220-100 (49580114558).jpg"
  "cs100/hstab.jpg" = "Swiss International Airlines HB-JBH BOMBARDIER CS100 A220-100 (Ank Kumar, Infosys Limited) 05.jpg"
  "cs100/gear.jpg" = "Bombardier CS100 (23437223616).jpg"
  "b737/overview.jpg" = "Southwest Boeing 737-700 N947WN BWI MD1.jpg"
  "b737/cockpit.jpg" = "Cockpit-737-700-by-RalfR.jpg"
  "b737/wingtip.jpg" = "Boeing 737-700 Southwest winglet, and headquarters, Love Field (2717214038) (3).jpg"
  "b737/wing.jpg" = "Southwest Starboard Wing (33198022825).jpg"
  "b737/vstab.jpg" = "Boeing 737-700 PH-BGP of KLM Tail (12291134464).jpg"
  "b737/hstab.jpg" = "Boeing 737-700, Southwest, winglets, from below (6190651480).jpg"
  "a319/overview.jpg" = "Ba a319-100 g-euog arp.jpg"
  "a319/cockpit.jpg" = "Airbus-319-cockpit.jpg"
  "a319/wingtip.jpg" = "Airbus A319 wintip.jpg"
  "a319/wing.jpg" = "A319 Port Wing (40736437962).jpg"
  "b736/overview.jpg" = "Boeing 737-600 (6778274137).jpg"
  "b736/cockpit.jpg" = "Cockpit-737-700-by-RalfR.jpg"
  "a318/cockpit.jpg" = "Airbus A318 Cockpit (8605111142).jpg"
  "a318/gear.jpg" = "Airbus A318 Landing Gear (8604009277).jpg"
  "b772/cockpit.jpg" = "Boeing 777-200ER cockpit.jpg"
  "a343/cockpit.jpg" = "A340-300 cockpit (8459431964).jpg"
  "beluga/cockpit.jpg" = "Airbus A300 panel.jpg"
  "dreamlifter/cockpit.jpg" = "Boeing 747-400 cockpit.jpg"
  "crj900/cockpit.jpg" = "Bombardier-crj-900-cockpit-by-RalfR.jpg"
  "crj900/overview.jpg" = "Air Canada Express Bombardier CRJ-900 C-FJFZ BWI MD1.jpg"
  "e190/cockpit.jpg" = "Cabine do Embraer 190.jpg"
  "e190/engine.jpg" = "Embraer E190 engine in-flight.jpg"
  "e190/wingtip.jpg" = "Embraer E190 wingtip.jpg"
  "e190/wing.jpg" = "Embraer E190 wing.jpg"
  "crj700/overview.jpg" = "D-ACPF.JPG"
  "crj700/cockpit.jpg" = "Bombardier-crj-900-cockpit-by-RalfR.jpg"
  "crj700/wing.jpg" = "Lufthansa D-ACPH.JPG"
  "e170/overview.jpg" = "Finnair Embraer 170 OH-LEK at HEL 17AUG2014.JPG"
  "e170/cockpit.jpg" = "Cockpit of LOT Embraer ERJ-175LR (SP-LIN).jpg"
  "e170/wing.jpg" = "Peoples Viennaline ERJ-170 OE-LMK LSZR 01.jpg"
  "q400/overview.jpg" = "Croatia Airlines Bombardier DHC-8-402 Q400 9A-CQC MUC 2015 01.jpg"
  "q400/cockpit.jpg" = "Q400 NextGen aircraft cockpit.jpg"
  "atr42/cockpit.jpg" = "ATR ATR-42-300, UTair Aviation AN1525686.jpg"
  "dc10/cockpit.jpg" = "DC-10 Cockpit.jpg"
  "md11/cockpit.jpg" = "Cockpit of McDonnell Douglas MD-11 (5306565461).jpg"
  "b762/cockpit.jpg" = "The Flight Deck of the 767-200 (3615228401).jpg"
  "b764/cockpit.jpg" = "Continental Airlines Boeing 767-400ER flight deck.jpg"
  "b739/cockpit.jpg" = "The Flight Deck of the Boeing 737-800. (2956276002).jpg"
  "b753/cockpit.jpg" = "Boeing 757-300 Cockpit.JPG"
  "b739/overview.jpg" = "United Boeing 737-900 N30401 BWI MD1.jpg"
  "b753/overview.jpg" = "United Boeing 757-300 N78866 take off from Runway 27 Boston Feb 2025.jpg"
  "cs300/overview.jpg" = "Air Canada A220-300.jpg"
  "cs300/cockpit.jpg" = "JetBlue A220 - cockpit.jpg"
  "b788/overview.jpg" = "United Boeing 787-8 N27908 IAD VA2.jpg"
  "b788/cockpit.jpg" = "Boeing 787-8 N787BA cockpit.jpg"
  "dc9/overview.jpg" = "AM Douglas DC-9-30 MM62012 Volandia 2024 (02).jpg"
  "dc9/cockpit.jpg" = "DC-9 Cockpit.jpg"
  "md80/overview.jpg" = "LZ-LDP MD-82 Bulgarian Air Charter SCQ.jpg"
  "md80/cockpit.jpg" = "ARNOSD5 (4679033164).jpg"
  "an225/overview.jpg" = "Antonov An-225 front left view.jpg"
  "an225/cockpit.jpg" = "An-225 Mrija - kokpit.jpg"
  "bae146/overview.jpg" = "BAe 146-200 Pingüino Rey CC-ACO.jpg"
  "bae146/cockpit.jpg" = "Avro RJ70 cockpit.jpg"
  "citation/overview.jpg" = "YU-RDA Cessna Citation 560 XLS+ Airpink at MSQ (2).jpg"
  "citation/cockpit.jpg" = "CitationXL-Cockpit.jpg"
  "pa28/overview.jpg" = "Piper PA-28-181 Archer II (D-EJFK) 04.jpg"
  "pa28/cockpit.jpg" = "Cockpit of Piper PA28-181 Archer II ‘G-SAPI’ (34105117476).jpg"
  "ask21/overview.jpg" = "ASK-21 Glider Towed (53787201215).jpg"
  "ask21/cockpit.jpg" = "Nicht serienmässiges Instrumentenbrett für grössere Personen mit Vario, E-Vario, Fahrtenmesser, Höhenmesser, Funkgerät, G-Kraft-Messer und Kompass 2014-05-04 19-23.jpg"
  "heli/overview.jpg" = "EGLK - AgustaWestland AW139 - Irish Air Corps - 277 - Flickr - lynothehammer1978.jpg"
  "heli/cockpit.jpg" = "AgustaWestland AW 139 helicopter cockpit.jpg"
  "b707/overview.jpg" = "Aerolineas Argentinas Boeing 707 LV-ISA 01.jpg"
  "b707/cockpit.jpg" = "Museum of Flight Boeing 707 cockpit.jpg"
  "b727/overview.jpg" = "N727US Boeing 727-223 Advanced of USAJet.jpg"
  "b727/cockpit.jpg" = "Boeing 727 cockpit Aviation museum (29097199906).jpg"
  "c909/overview.jpg" = "B-605U@PEK (20200802164325).jpg"
  "c919/overview.jpg" = "B-919X@PEK (20240829112234).jpg"
  "a319n/cockpit.jpg" = "Airbus A320-214 Vueling EC-HHA cockpit (5508849819).jpg"
  "a320n/cockpit.jpg" = "Airbus A320-214 Vueling EC-HHA cockpit (5508849819).jpg"
  "a320n/engine.jpg" = "D-AINU A320neo Lufthansa PW1100G SCQ.jpg"
  "a320n/wingtip.jpg" = "EC-NER A320neo Iberia winglet.jpg"
  "a320n/wing.jpg" = "Spirit Airbus A320neo N923NK planform.jpg"
  "a320n/vstab.jpg" = "D-AINU A320neo Lufthansa tailfin SCQ.jpg"
  "a320n/gear.jpg" = "A320neo Nose Landing Gear.jpg"
  "a321n/cockpit.jpg" = "Airbus A321 cockpit - G-EUXG British Airways.jpg"
  "a321n/engine.jpg" = "HL8534 engine NGO 2024-07-27.jpg"
  "a321n/wingtip.jpg" = "Airbus A321 LR neo TAP Air Portugal, Lisbon - Boston flight (51980371743).jpg"
  "e190e2/overview.jpg" = "Widerøe,_LN-WEA,_Embraer_E190-E2_@_HEL.jpg"
  "e190e2/cockpit.jpg" = "Embraer_E195-E2_cockpit.jpg"
  "atr72f/overview.jpg" = "Hannover_Airport_Swiftair_FedEx_Feeder_ATR_72-600F_EC-OID_(DSC08919).jpg"
  "atr72f/cockpit.jpg" = "PFD_of_ATR_72-600.jpg"
  "b37m/overview.jpg" = "EGLF_-_Boeing_737_Max_-_N720IS_(41646299740).jpg"
  "b37m/cockpit.jpg" = "737_Max_Cockpit.jpg"
  "b38m/overview.jpg" = "Air_Canada_737-8_MAX_C-FFJG_@YYZ.jpg"
  "b38m/cockpit.jpg" = "737_Max_Cockpit.jpg"
  "b39m/overview.jpg" = "United_Boeing_737-9_MAX_N17425_BWI_MD1.jpg"
  "b39m/cockpit.jpg" = "737_Max_Cockpit.jpg"
  "e175/overview.jpg" = "AlaskaAirlinesEmbraer175.jpg"
  "e175/cockpit.jpg" = "Cockpit_of_LOT_Embraer_ERJ-175LR_(SP-LIN).jpg"
  "b3xm/overview.jpg" = "N27751_B737_MAX_10,_Boeing_Field_09-15-26.jpg"
  "b3xm/cockpit.jpg" = "737_Max_Cockpit.jpg"
  "a321xlr/cockpit.jpg" = "Airbus A321 cockpit - G-EUXG British Airways.jpg"
}

$byTitle = Get-CommonsImageInfo $photos.Values 960 $true
# Keep the GFDL 1.2 flight-deck photograph verbatim; see ATTRIBUTION.md.
$gfdlCockpit = $photos['b764/cockpit.jpg']
$byTitle[$gfdlCockpit] = (Get-CommonsImageInfo @($gfdlCockpit) 0)[$gfdlCockpit]

Add-Type -AssemblyName System.Drawing
foreach ($entry in $photos.GetEnumerator()) {
  if ($Models.Count -and $entry.Key.Split('/')[0] -notin $Models) { continue }
  $dest = Join-Path $root ("assets/reference/" + $entry.Key)
  New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dest) | Out-Null
  $info = $byTitle[$entry.Value]
  if (-not $info) { throw "Wikimedia Commons file not found: $($entry.Value)" }
  if (-not (Test-Path $dest)) {
    if ($SourceDirectory -and (Test-Path -LiteralPath (Join-Path $SourceDirectory $entry.Value))) {
      $sourcePath = Join-Path $SourceDirectory $entry.Value
      if ($entry.Value -eq $gfdlCockpit) {
        Copy-Item -LiteralPath $sourcePath -Destination $dest
      } else {
        $image = [System.Drawing.Image]::FromFile($sourcePath)
        $outW = [Math]::Min(1600, $image.Width)
        $outH = [Math]::Max(1, [int]($outW * $image.Height / $image.Width))
        $bitmap = [System.Drawing.Bitmap]::new($outW, $outH)
        $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
        $graphics.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
        $graphics.DrawImage($image, 0, 0, $outW, $outH)
        $graphics.Dispose(); $image.Dispose()
        $bitmap.Save($dest, [System.Drawing.Imaging.ImageFormat]::Jpeg); $bitmap.Dispose()
      }
      continue
    }
    for ($attempt = 1; $attempt -le 4; $attempt++) {
      try {
        Invoke-WebRequest -Uri $info.thumburl -OutFile $dest -UserAgent "SKY-ARCHIVE/1.0 (reference photo downloader)"
        break
      } catch {
        if ($attempt -eq 4) { throw }
        Start-Sleep -Seconds (10 * $attempt)
      }
    }
    Start-Sleep -Seconds 6
  }
  if ((Get-Item $dest).Length -lt 10000) { throw "Downloaded file is unexpectedly small: $dest" }
}

$windowPhotos = @(
  @{ Dest="b738/window-front.jpg"; Title="Front view of boeing 737-800 of Ryanair at Orio al Serio International Airport, 2006.jpg"; Crop=@(.27,.23,.46) },
  @{ Dest="b738/window-side.jpg"; Title="Cockpit window of Qantas Boeing 737 (VH-VYE) taxiing prior to takeoff at SYD.jpg"; Crop=@(.26,.18,.68) },
  @{ Dest="a320/window-front.jpg"; Title="Finnair Airbus A320 OH-LXB Budapest 2006 (03).jpg"; Crop=@(.42,.38,.38) },
  @{ Dest="a320/window-side.jpg"; Title='Airbus A320-200 Airbus Industries (AIB) "House colors" F-WWBA - MSN 001 (10276181983).jpg'; Crop=@(.02,.25,.42) },
  @{ Dest="b773/window-front.jpg"; Title="Cockpit windows of an AA B773.jpg"; Crop=@(.03,.12,.92) },
  @{ Dest="b773/window-side.jpg"; Title="Boeing 777 nose from starboard side (2719420855) (2).jpg"; Crop=@(.50,.05,.42) },
  @{ Dest="a359/window-front.jpg"; Title="Airbus A350-941 F-WWCF MSN002 ILA Berlin 2016 17.jpg"; Crop=@(.50,.17,.30) },
  @{ Dest="a359/window-side.jpg"; Title="Airbus A350 cockpit windows (14274972354).jpg"; Crop=@(.03,.12,.92) }
  @{ Dest="b789/window-front.jpg"; Title="Front view of ANA Boeing 787-8 JA834A at Taipei Songshan Airport 20150101.jpg"; Crop=@(.39,.43,.22) }
  @{ Dest="b789/window-side.jpg"; Title="Cockpit windows of a Boeing 787 (3).jpg"; Crop=@(.08,.15,.84) }
  @{ Dest="a333/window-front.jpg"; Title="Airbus A330 Front View.jpg"; Crop=@(.28,.10,.44) }
  @{ Dest="a333/window-side.jpg"; Title="Airbus A330-343X, China Eastern Airlines JP7548435.jpg"; Crop=@(.48,.04,.46) }
  @{ Dest="b748/window-front.jpg"; Title="Lufthansa Boeing 747-8 20180513 3722.jpg"; Crop=@(.36,.18,.30) }
  @{ Dest="b748/window-side.jpg"; Title="Boeing 747 cockpit window from outside.jpg"; Crop=@(.02,.08,.94) }
  @{ Dest="a380/window-front.jpg"; Title="A380-front.JPG"; Crop=@(.29,.03,.42) }
  @{ Dest="a380/window-side.jpg"; Title="Airbus A380 front side.jpg"; Crop=@(.02,.08,.50) }
  @{ Dest="b752/window-front.jpg"; Title="Face to Face with Delta (N616DL) (8331933080).jpg"; Crop=@(.30,.15,.40) }
  @{ Dest="b752/window-side.jpg"; Title="The front end of a 757 (2710024227).jpg"; Crop=@(.03,.08,.62) }
  @{ Dest="a321/window-front.jpg"; Title="Delta A321 at Airbus Mobile.jpg"; Crop=@(.02,.10,.78) }
  @{ Dest="a321/window-side.jpg"; Title="Finnair Airbus A321 OH-LZF Oslo Gardermoen 2024 (02).jpg"; Crop=@(.47,.07,.46) }
  @{ Dest="b763/window-front.jpg"; Title="Boeing 767-300ER (Japan Airlines) 02.jpg"; Crop=@(.35,.42,.30) }
  @{ Dest="b763/window-side.jpg"; Title="Hawaiian Airlines (N592HA) Boeing 767-300ER at Sydney Airport.jpg"; Crop=@(.01,.29,.32) }
  @{ Dest="a332/window-front.jpg"; Title="Face to face (F-OONE) (14771492742).jpg"; Crop=@(.28,.12,.44) }
  @{ Dest="a332/window-side.jpg"; Title="KLM Airbus A330-200 PH-AOI nose section (3186787311).jpg"; Crop=@(.58,.17,.40) }
  @{ Dest="b744/window-front.jpg"; Title="Boeing 747 Jumbo front cockpit windows.jpg"; Crop=@(.00,.20,1.00) }
  @{ Dest="b744/window-side.jpg"; Title="KLM Boeing 747-400 PH-BFI nose section (10205055606).jpg"; Crop=@(.54,.08,.44) }
  @{ Dest="a346/window-front.jpg"; Title="A340-600 (13024845015).jpg"; Crop=@(.34,.34,.32) }
  @{ Dest="a346/window-side.jpg"; Title="G-VSHY Airbus A340-642 (cn 383) Virgin Atlantic Airways. (6100631197).jpg"; Crop=@(.02,.05,.42) }
  @{ Dest="b717/window-front.jpg"; Title="Boeing 717 MD95, Hawaiian, Honolulu, nose-on (4389641139) (3).jpg"; Crop=@(.05,.31,.90) }
  @{ Dest="b717/window-side.jpg"; Title="N937AT Boeing 717 Air Tran Nose (7438725424).jpg"; Crop=@(.55,.22,.42) }
  @{ Dest="cs100/window-front.jpg"; Title="Bombardier CS100 (23463413085).jpg"; Crop=@(.25,.24,.50) }
  @{ Dest="cs100/window-side.jpg"; Title="Swiss, HB-JBC, Bombardier CS100 (31383514146).jpg"; Crop=@(.00,.30,.38) }
  @{ Dest="b737/window-front.jpg"; Title="B-5265 Boeing 737-79P China Eastern Airlines Lining Up for Take Off - Head On (8613160786).jpg"; Crop=@(.34,.37,.32) }
  @{ Dest="b737/window-side.jpg"; Title="KLM Boeing 737-700 PH-BGF cockpit closeup (3517238451).jpg"; Crop=@(.48,.12,.48) }
  @{ Dest="b737/fuselage.jpg"; Title="Southwest Boeing 737-700 N947WN BWI MD1.jpg"; Crop=@(.18,.28,.65) }
  @{ Dest="b737/engine.jpg"; Title="Virgin Blue Boeing 737-700 SYD Spijkers.jpg"; Crop=@(.25,.38,.40) }
  @{ Dest="b737/gear.jpg"; Title="VH-VBY 'Virginia Blue' Boeing 737-7FE Virgin Blue (9046044503).jpg"; Crop=@(.28,.56,.43) }
  @{ Dest="a319/window-front.jpg"; Title="G-EZGM easyJet Airbus A319-111 - cn 4778 head-on taxiing.JPG"; Crop=@(.36,.48,.28) }
  @{ Dest="a319/window-side.jpg"; Title="Ba a319-100 g-euog arp.jpg"; Crop=@(.02,.30,.35) }
  @{ Dest="a319/fuselage.jpg"; Title="Hamburg Airport easyJet Airbus A319-111 G-EZAO (DSC08652).jpg"; Crop=@(.08,.27,.84) }
  @{ Dest="a319/engine.jpg"; Title="Hamburg Airport easyJet Airbus A319-111 G-EZAO (DSC08652).jpg"; Crop=@(.27,.42,.35) }
  @{ Dest="a319/vstab.jpg"; Title="Germanwings Airbus A319-112 D-AKNP STR 2016 01.jpg"; Crop=@(.65,.18,.32) }
  @{ Dest="a319/hstab.jpg"; Title="Adria Airways Airbus A319 (S5-AAR) @CDG, 2015-06-25.jpg"; Crop=@(.63,.22,.34) }
  @{ Dest="a319/gear.jpg"; Title="QantasLink Airbus A319 VH-8NP Perth 2025 (02).jpg"; Crop=@(.30,.52,.45) }
  @{ Dest="b736/window-front.jpg"; Title="SAS Boeing 737-600 parked at Kiruna Airport (DSCF0852).jpg"; Crop=@(.38,.35,.24) }
  @{ Dest="b736/window-side.jpg"; Title="Boeing 737-600 (6778274137).jpg"; Crop=@(.03,.42,.27) }
  @{ Dest="b736/fuselage.jpg"; Title="Boeing 737-600 (6778274137).jpg"; Crop=@(.09,.39,.73) }
  @{ Dest="b736/engine.jpg"; Title="Boeing 737-600 (6778274137).jpg"; Crop=@(.33,.53,.27) }
  @{ Dest="b736/wingtip.jpg"; Title="SAS Boeing 737-600 parked at Kiruna Airport (DSCF0852).jpg"; Crop=@(.10,.36,.28) }
  @{ Dest="b736/wing.jpg"; Title="SAS Boeing 737-600 parked at Kiruna Airport (DSCF0852).jpg"; Crop=@(.13,.33,.38) }
  @{ Dest="b736/vstab.jpg"; Title="Boeing 737-600 (6778274137).jpg"; Crop=@(.58,.18,.27) }
  @{ Dest="b736/hstab.jpg"; Title="Boeing 737-600 (6778274137).jpg"; Crop=@(.64,.35,.31) }
  @{ Dest="b736/gear.jpg"; Title="Boeing 737-600 (6778274137).jpg"; Crop=@(.33,.57,.34) }
  @{ Dest="a318/overview.jpg"; Title="Airbus A318-111 (F-GUGJ) 01.jpg"; Crop=@(.17,.33,.68) }
  @{ Dest="a318/window-front.jpg"; Title="Airbus A318 aterrizando pista 20L en SDU (8781193831).jpg"; Crop=@(.40,.39,.20) }
  @{ Dest="a318/window-side.jpg"; Title="Airbus A318-111 (F-GUGJ) 01.jpg"; Crop=@(.65,.45,.20) }
  @{ Dest="a318/fuselage.jpg"; Title="Airbus A318-122 (8360157259).jpg"; Crop=@(.05,.29,.84) }
  @{ Dest="a318/engine.jpg"; Title="Airbus A318-122 (8360157259).jpg"; Crop=@(.23,.45,.31) }
  @{ Dest="a318/vstab.jpg"; Title="Airbus A318-122 (8360157259).jpg"; Crop=@(.68,.20,.28) }
  @{ Dest="a318/hstab.jpg"; Title="Airbus A318-122 (8360157259).jpg"; Crop=@(.74,.43,.24) }
  @{ Dest="a318/wingtip.jpg"; Title="Airbus A318-122 (8360157259).jpg"; Crop=@(.47,.23,.31) }
  @{ Dest="a318/wing.jpg"; Title="Airbus A318-122 (8360157259).jpg"; Crop=@(.35,.25,.43) }
  @{ Dest="b772/overview.jpg"; Title="United Boeing 777-200 N77019 MD1.jpg"; Crop=@(.08,.27,.84) }
  @{ Dest="b772/window-front.jpg"; Title="Boeing 777-200 (Japan Airlines) JA704J (3220615977).jpg"; Crop=@(.34,.24,.32) }
  @{ Dest="b772/window-side.jpg"; Title="United Boeing 777-200 N77019 MD1.jpg"; Crop=@(.70,.37,.24) }
  @{ Dest="b772/fuselage.jpg"; Title="United Boeing 777-200 N77019 MD1.jpg"; Crop=@(.12,.34,.78) }
  @{ Dest="b772/engine.jpg"; Title="United Boeing 777-200 N77019 MD1.jpg"; Crop=@(.48,.47,.27) }
  @{ Dest="b772/wingtip.jpg"; Title="United Airlines - N772UA - Boeing 777-200 - San Francisco International Airport-0406.jpg"; Crop=@(.56,.54,.22) }
  @{ Dest="b772/wing.jpg"; Title="United Airlines - N772UA - Boeing 777-200 - San Francisco International Airport-0406.jpg"; Crop=@(.32,.27,.52) }
  @{ Dest="b772/vstab.jpg"; Title="United Boeing 777-200 N77019 MD1.jpg"; Crop=@(.06,.25,.24) }
  @{ Dest="b772/hstab.jpg"; Title="United Boeing 777-200 N77019 MD1.jpg"; Crop=@(.10,.37,.30) }
  @{ Dest="b772/gear.jpg"; Title="Boeing 777-200 center, aft, fuselage, wing root fairing, main gear and doors, etc. (2719420955) (3).jpg"; Crop=@(.02,.44,.50) }
  @{ Dest="a343/overview.jpg"; Title="South African Airways Airbus A340-313 ZS-SXE MUC 2015 06.jpg"; Crop=@(.05,.30,.90) }
  @{ Dest="a343/window-front.jpg"; Title="South African Airways Airbus A340-313 ZS-SXE MUC 2015 02.jpg"; Crop=@(.20,.38,.22) }
  @{ Dest="a343/window-side.jpg"; Title="Airbus A340-313X, Virgin Atlantic Airways JP359341.jpg"; Crop=@(.00,.18,.48) }
  @{ Dest="a343/fuselage.jpg"; Title="South African Airways Airbus A340-313 ZS-SXE MUC 2015 06.jpg"; Crop=@(.08,.34,.82) }
  @{ Dest="a343/engine.jpg"; Title="South African Airways Airbus A340-313 ZS-SXE MUC 2015 06.jpg"; Crop=@(.36,.46,.38) }
  @{ Dest="a343/wingtip.jpg"; Title="BLADE, ILA 2018, Schönefeld (1X7A5551).jpg"; Crop=@(.31,.15,.48) }
  @{ Dest="a343/wing.jpg"; Title="BLADE, ILA 2018, Schönefeld (1X7A5551).jpg"; Crop=@(.05,.15,.80) }
  @{ Dest="a343/vstab.jpg"; Title="South African Airways Airbus A340-313 ZS-SXE MUC 2015 06.jpg"; Crop=@(.05,.25,.25) }
  @{ Dest="a343/hstab.jpg"; Title="South African Airways Airbus A340-313 ZS-SXE MUC 2015 06.jpg"; Crop=@(.08,.38,.30) }
  @{ Dest="a343/gear.jpg"; Title="South African Airways Airbus A340-313 ZS-SXE MUC 2015 02.jpg"; Crop=@(.35,.51,.35) }
  @{ Dest="beluga/overview.jpg"; Title="Airbus Beluga Airbus A300B4-608ST F-GSTA (28858044414).jpg"; Crop=@(.04,.27,.92) }
  @{ Dest="beluga/window-front.jpg"; Title="Airbus A300-600ST Beluga F-GSTB 44675.jpg"; Crop=@(.35,.61,.30); Force=$true }
  @{ Dest="beluga/window-side.jpg"; Title="Airbus A300-600ST Beluga F-GSTA.jpg"; Crop=@(.18,.43,.20); Force=$true }
  @{ Dest="beluga/fuselage.jpg"; Title="Airbus Beluga A300-600ST open.jpeg"; Crop=@(.02,.18,.96) }
  @{ Dest="beluga/engine.jpg"; Title="Airbus A300-600ST Beluga F-GSTA.jpg"; Crop=@(.31,.49,.34) }
  @{ Dest="beluga/wingtip.jpg"; Title="Airbus A300-600ST Beluga 1 (1).jpg"; Crop=@(.00,.29,.38) }
  @{ Dest="beluga/wing.jpg"; Title="Airbus A300-600ST Beluga 1 (1).jpg"; Crop=@(.05,.29,.66) }
  @{ Dest="beluga/vstab.jpg"; Title="Airbus A300-600ST Beluga 1 (1).jpg"; Crop=@(.58,.13,.38) }
  @{ Dest="beluga/hstab.jpg"; Title="Airbus A300-600ST Beluga 1 (1).jpg"; Crop=@(.51,.31,.46) }
  @{ Dest="beluga/gear.jpg"; Title="Airbus A300-600ST Beluga F-GSTB 44675.jpg"; Crop=@(.27,.51,.46) }
  @{ Dest="dreamlifter/overview.jpg"; Title="Boeing Dreamlifter Landing.jpg"; Crop=@(.08,.35,.84) }
  @{ Dest="dreamlifter/window-front.jpg"; Title="Boeing Dreamlifter Landing.jpg"; Crop=@(.70,.52,.22); Force=$true }
  @{ Dest="dreamlifter/window-side.jpg"; Title="Boeing 747-400LCF Dreamlifter.jpg"; Crop=@(.67,.29,.27) }
  @{ Dest="dreamlifter/fuselage.jpg"; Title="747 400LCF DREAM LIFTER.jpg"; Crop=@(.10,.17,.80); Force=$true }
  @{ Dest="dreamlifter/engine.jpg"; Title="Boeing Dreamlifter Landing.jpg"; Crop=@(.39,.49,.34) }
  @{ Dest="dreamlifter/wingtip.jpg"; Title="Boeing 747-400LCF Dreamlifter.jpg"; Crop=@(.00,.48,.35); Force=$true }
  @{ Dest="dreamlifter/wing.jpg"; Title="Boeing Dreamlifter Landing.jpg"; Crop=@(.16,.36,.55) }
  @{ Dest="dreamlifter/vstab.jpg"; Title="Boeing 747-409(LCF) Dreamlifter, N249BA - PAE (21348697683).jpg"; Crop=@(.40,.02,.20); Force=$true }
  @{ Dest="dreamlifter/hstab.jpg"; Title="Boeing 747-409(LCF) Dreamlifter, N249BA - PAE (21348697683).jpg"; Crop=@(.20,.35,.60); Force=$true }
  @{ Dest="dreamlifter/gear.jpg"; Title="Boeing Dreamlifter Landing.jpg"; Crop=@(.39,.56,.40) }
  @{ Dest="crj900/window-front.jpg"; Title="THE CRJ-900 head on (2436749543).jpg"; Crop=@(.35,.42,.30) }
  @{ Dest="crj900/window-side.jpg"; Title="Air Canada Express Bombardier CRJ-900 C-FJFZ BWI MD1.jpg"; Crop=@(.02,.25,.27) }
  @{ Dest="crj900/fuselage.jpg"; Title="Air Canada Express Bombardier CRJ-900 C-FJFZ BWI MD1.jpg"; Crop=@(.06,.03,.76) }
  @{ Dest="crj900/engine.jpg"; Title="Air Canada Express Bombardier CRJ-900 C-FJFZ BWI MD1.jpg"; Crop=@(.63,.38,.25) }
  @{ Dest="crj900/wingtip.jpg"; Title="Air Canada Express Bombardier CRJ-900 C-FJFZ BWI MD1.jpg"; Crop=@(.38,.12,.34) }
  @{ Dest="crj900/wing.jpg"; Title="Lufthansa Regional Bombardier CRJ-900LR D-ACKK MUC 2015 01.jpg"; Crop=@(.37,.30,.39) }
  @{ Dest="crj900/vstab.jpg"; Title="Air Canada Express Bombardier CRJ-900 C-FJFZ BWI MD1.jpg"; Crop=@(.72,.20,.25) }
  @{ Dest="crj900/hstab.jpg"; Title="On nice looking tail (2813033694).jpg"; Crop=@(.08,.05,.84) }
  @{ Dest="crj900/gear.jpg"; Title="Lufthansa Regional Bombardier CRJ-900LR D-ACKK MUC 2015 01.jpg"; Crop=@(.22,.47,.44) }
  @{ Dest="e190/overview.jpg"; Title="Finnair Embraer 190 OH-LKP at HEL 05JUN2015.JPG"; Crop=@(.08,.19,.84) }
  @{ Dest="e190/window-front.jpg"; Title="PH-EZX KLM Cityhopper Embraer ERJ-190STD (ERJ-190-100) - cn 19000545 taxiing front view 13july2013 pic1.JPG"; Crop=@(.30,.40,.40) }
  @{ Dest="e190/window-side.jpg"; Title="Finnair Embraer 190 OH-LKP at HEL 05JUN2015.JPG"; Crop=@(.03,.39,.30) }
  @{ Dest="e190/fuselage.jpg"; Title="Finnair Embraer 190 OH-LKP at HEL 05JUN2015.JPG"; Crop=@(.08,.25,.80) }
  @{ Dest="e190/vstab.jpg"; Title="LV-CDY Embraer 190 Austral Tail (8164021706).jpg"; Crop=@(.05,.05,.90) }
  @{ Dest="e190/hstab.jpg"; Title="LV-CDY Embraer 190 Austral Tail (8164021706).jpg"; Crop=@(.02,.30,.96) }
  @{ Dest="e190/gear.jpg"; Title="PH-EZX KLM Cityhopper Embraer ERJ-190STD (ERJ-190-100) - cn 19000545 taxiing front view 13july2013 pic1.JPG"; Crop=@(.20,.54,.60) }
  @{ Dest="crj700/window-front.jpg"; Title="N154GJ (6961124918) (cropped).jpg"; Crop=@(.42,.26,.15) }
  @{ Dest="crj700/window-side.jpg"; Title="D-ACPF.JPG"; Crop=@(.83,.45,.15) }
  @{ Dest="crj700/fuselage.jpg"; Title="D-ACPF.JPG"; Crop=@(.32,.36,.66) }
  @{ Dest="crj700/engine.jpg"; Title="D-ACPF.JPG"; Crop=@(.21,.38,.18) }
  @{ Dest="crj700/wingtip.jpg"; Title="American Eagle CRJ-700 at Eugene Airport.jpg"; Crop=@(.20,.26,.24) }
  @{ Dest="crj700/vstab.jpg"; Title="D-ACPF.JPG"; Crop=@(.08,.25,.28) }
  @{ Dest="crj700/hstab.jpg"; Title="LH CRJ-700 D-ACPO EDDT.jpg"; Crop=@(.26,.39,.17) }
  @{ Dest="crj700/gear.jpg"; Title="N154GJ (6961124918) (cropped).jpg"; Crop=@(.35,.44,.29) }
  @{ Dest="e170/window-front.jpg"; Title="Peoples Viennaline ERJ-170 OE-LMK LSZR 01.jpg"; Crop=@(.47,.46,.105) }
  @{ Dest="e170/window-side.jpg"; Title="Finnair Embraer 170 OH-LEK at HEL 17AUG2014.JPG"; Crop=@(.10,.48,.14) }
  @{ Dest="e170/fuselage.jpg"; Title="Finnair Embraer 170 OH-LEK at HEL 17AUG2014.JPG"; Crop=@(.07,.40,.70) }
  @{ Dest="e170/engine.jpg"; Title="Finnair Embraer 170 OH-LEK at HEL 17AUG2014.JPG"; Crop=@(.36,.54,.18) }
  @{ Dest="e170/wingtip.jpg"; Title="Peoples Viennaline ERJ-170 OE-LMK LSZR 01.jpg"; Crop=@(.02,.43,.25) }
  @{ Dest="e170/vstab.jpg"; Title="Finnair Embraer 170 OH-LEK at HEL 17AUG2014.JPG"; Crop=@(.64,.22,.35) }
  @{ Dest="e170/hstab.jpg"; Title="Finnair Embraer 170 OH-LEK at HEL 17AUG2014.JPG"; Crop=@(.77,.46,.20) }
  @{ Dest="e170/gear.jpg"; Title="Peoples Viennaline ERJ-170 OE-LMK LSZR 01.jpg"; Crop=@(.38,.57,.25) }
  @{ Dest="q400/window-front.jpg"; Title="S2-AGU head on US-Bangla Airlines Q400 (24846202901).jpg"; Crop=@(.43,.48,.15) }
  @{ Dest="q400/window-side.jpg"; Title="9A-CQE Croatia Airlines Bombardier Dash 8 Q400 Zagorje at Zagreb Airport - nose.jpg"; Crop=@(.48,.30,.32) }
  @{ Dest="q400/fuselage.jpg"; Title="Croatia Airlines Bombardier DHC-8-402 Q400 9A-CQC MUC 2015 01.jpg"; Crop=@(.09,.24,.76) }
  @{ Dest="q400/engine.jpg"; Title="Flybe De Havilland Canada Dash 8-400 G-JEDW LHR 27-02-2020.jpg"; Crop=@(.39,.20,.36) }
  @{ Dest="q400/wingtip.jpg"; Title="Croatia Airlines Bombardier DHC-8-402 Q400 9A-CQC MUC 2015 01.jpg"; Crop=@(.58,.22,.16) }
  @{ Dest="q400/wing.jpg"; Title="Croatia Airlines Bombardier DHC-8-402 Q400 9A-CQC MUC 2015 01.jpg"; Crop=@(.46,.22,.28) }
  @{ Dest="q400/vstab.jpg"; Title="Croatia Airlines Bombardier DHC-8-402 Q400 9A-CQC MUC 2015 01.jpg"; Crop=@(.70,.42,.25) }
  @{ Dest="q400/hstab.jpg"; Title="Croatia Airlines Bombardier DHC-8-402 Q400 9A-CQC MUC 2015 01.jpg"; Crop=@(.73,.39,.23) }
  @{ Dest="q400/gear.jpg"; Title="Flybe De Havilland Canada Dash 8-400 G-JEDW LHR 27-02-2020.jpg"; Crop=@(.31,.45,.38) }
  @{ Dest="atr42/overview.jpg"; Title="Czech Airlines ATR 42-500 OK-KFN.jpg"; Crop=@(.32,.26,.49) }
  @{ Dest="atr42/window-front.jpg"; Title="ATR 42 (8372025625).jpg"; Crop=@(.52,.38,.12) }
  @{ Dest="atr42/window-side.jpg"; Title="ATR 42-500 of Hunnu Air.jpg"; Crop=@(.17,.47,.10) }
  @{ Dest="atr42/fuselage.jpg"; Title="ATR 42-500 of Hunnu Air.jpg"; Crop=@(.12,.28,.56) }
  @{ Dest="atr42/engine.jpg"; Title="ATR 42-500 of Hunnu Air.jpg"; Crop=@(.34,.34,.31) }
  @{ Dest="atr42/wingtip.jpg"; Title="Czech Airlines ATR 42-500 OK-KFN.jpg"; Crop=@(.59,.27,.12) }
  @{ Dest="atr42/wing.jpg"; Title="Czech Airlines ATR 42-500 OK-KFN.jpg"; Crop=@(.50,.28,.19) }
  @{ Dest="atr42/vstab.jpg"; Title="ATR 42-500 of Hunnu Air.jpg"; Crop=@(.59,.28,.28) }
  @{ Dest="atr42/hstab.jpg"; Title="ATR 42 (8372025625).jpg"; Crop=@(.25,.16,.32) }
  @{ Dest="atr42/gear.jpg"; Title="ATR 42 (8372025625).jpg"; Crop=@(.39,.51,.26) }
)

$windowPhotos += @(
  @{ Dest="dc10/overview.jpg"; Title="KLM DC-10-30 (6068067445).jpg"; Crop=@(.025,.13,.93) }
  @{ Dest="dc10/window-front.jpg"; Title="G-DMCA DC-10 Monarch (5894507206).jpg"; Crop=@(.10,.255,.83) }
  @{ Dest="dc10/window-side.jpg"; Title="Biman Bangladesh Airlines McDonnell Douglas DC-10-30 S2-ACO Landing at VGHS (8124284469).jpg"; Crop=@(.74,.365,.12) }
  @{ Dest="dc10/fuselage.jpg"; Title="McDonnell Douglas DC-10-30.jpg"; Crop=@(.01,.32,.75) }
  @{ Dest="dc10/engine.jpg"; Title="Biman Bangladesh Airlines McDonnell Douglas DC-10-30 S2-ACO Landing at VGHS (8124284469).jpg"; Crop=@(.365,.46,.20) }
  @{ Dest="dc10/wingtip.jpg"; Title='Swissair McDonnell Douglas DC-10-30 HB-IHH "Basel-Stadt" (26090378125).jpg'; Crop=@(.025,.415,.45) }
  @{ Dest="dc10/wing.jpg"; Title="Biman Bangladesh Airlines McDonnell Douglas DC-10-30 S2-ACO Landing at VGHS (8124284469).jpg"; Crop=@(.01,.45,.49) }
  @{ Dest="dc10/vstab.jpg"; Title="Biman Bangladesh Airlines McDonnell Douglas DC-10-30 S2-ACO Landing at VGHS (8124284469).jpg"; Crop=@(.065,.25,.28) }
  @{ Dest="dc10/hstab.jpg"; Title="Finnair McDonnell Douglas DC-10-30 tail.jpg"; Crop=@(.12,.49,.83) }
  @{ Dest="dc10/gear.jpg"; Title="Biman Bangladesh Airlines McDonnell Douglas DC-10-30 S2-ACO Landing at VGHS (8124284469).jpg"; Crop=@(.31,.55,.185) }
  @{ Dest="md11/overview.jpg"; Title="KLM McDonnell Douglas MD-11 PH-KCK Ingrid Bergman.jpg"; Crop=@(.01,.15,.98) }
  @{ Dest="md11/window-front.jpg"; Title="PH-KCE KLM Royal Dutch Airlines McDonnell Douglas MD-11 - cn 48559, taxiing 22july2013 pic-001.JPG"; Crop=@(.385,.39,.22) }
  @{ Dest="md11/window-side.jpg"; Title="KLM McDonnell Douglas MD-11 PH-KCK Ingrid Bergman.jpg"; Crop=@(.015,.29,.18) }
  @{ Dest="md11/fuselage.jpg"; Title="KLM McDonnell Douglas MD-11 PH-KCK Ingrid Bergman.jpg"; Crop=@(.015,.30,.50) }
  @{ Dest="md11/engine.jpg"; Title="KLM McDonnell Douglas MD-11 PH-KCK Ingrid Bergman.jpg"; Crop=@(.39,.46,.20) }
  @{ Dest="md11/wingtip.jpg"; Title="KLM McDonnell Douglas MD-11 PH-KCK Ingrid Bergman.jpg"; Crop=@(.70,.365,.22) }
  @{ Dest="md11/wing.jpg"; Title="KLM McDonnell Douglas MD-11 PH-KCK Ingrid Bergman.jpg"; Crop=@(.48,.40,.42) }
  @{ Dest="md11/vstab.jpg"; Title="KLM McDonnell Douglas MD-11 PH-KCK Ingrid Bergman.jpg"; Crop=@(.73,.39,.26) }
  @{ Dest="md11/hstab.jpg"; Title="KLM McDonnell Douglas MD-11 PH-KCK Ingrid Bergman.jpg"; Crop=@(.76,.58,.23) }
  @{ Dest="md11/gear.jpg"; Title='KLM - Royal Dutch Airlines McDonnell Douglas MD-11 PH-KCA "Amy Johnson" Toronto Pearson Street Festival (9744032460).jpg'; Crop=@(.09,.20,.82) }
)

# 767-200 / 767-400ER identification pair.
$windowPhotos += @(
  @{ Dest="b762/overview.jpg"; Title="Boeing 767-200 (Air Canada) Kluft Feb-2008 0374.jpg"; Crop=@(.025,.32,.57) }
  @{ Dest="b762/window-front.jpg"; Title="Gabon Airlines. Boeing 767-200. CDG.2010.JPG"; Crop=@(.62,.45,.17) }
  @{ Dest="b762/window-side.jpg"; Title="ATI International Boeing 767-200 N763CX BWI MD1.jpg"; Crop=@(.055,.42,.17) }
  @{ Dest="b762/fuselage.jpg"; Title="Boeing 767-200 (Air Canada) Kluft Feb-2008 0374.jpg"; Crop=@(.19,.43,.39) }
  @{ Dest="b762/engine.jpg"; Title="Gabon Airlines. Boeing 767-200. CDG.2010.JPG"; Crop=@(.245,.56,.17) }
  @{ Dest="b762/wingtip.jpg"; Title="ATI International Boeing 767-200 N763CX BWI MD1.jpg"; Crop=@(.51,.20,.21) }
  @{ Dest="b762/wing.jpg"; Title="ATI International Boeing 767-200 N763CX BWI MD1.jpg"; Crop=@(.39,.22,.32) }
  @{ Dest="b762/vstab.jpg"; Title="ATI International Boeing 767-200 N763CX BWI MD1.jpg"; Crop=@(.64,.15,.32) }
  @{ Dest="b762/hstab.jpg"; Title="ATI International Boeing 767-200 N763CX BWI MD1.jpg"; Crop=@(.76,.43,.21) }
  @{ Dest="b762/gear.jpg"; Title="ATI International Boeing 767-200 N763CX BWI MD1.jpg"; Crop=@(.43,.60,.20) }
  @{ Dest="b764/overview.jpg"; Title="Boeing 767-400ER N843MH of Delta Air Lines landing at Los Angeles International Airport, September 2023.jpg"; Crop=@(.02,.17,.97) }
  @{ Dest="b764/window-front.jpg"; Title="Delta Airlines - 767 400 (Quintin Soloviev - QFS AVIATION ).jpg"; Crop=@(.045,.355,.16) }
  @{ Dest="b764/window-side.jpg"; Title="Delta Airlines - 767 400 (Quintin Soloviev - QFS AVIATION).jpg"; Crop=@(.675,.39,.10) }
  @{ Dest="b764/fuselage.jpg"; Title="Delta Airlines - 767 400 (Quintin Soloviev - QFS AVIATION).jpg"; Crop=@(.275,.375,.51) }
  @{ Dest="b764/engine.jpg"; Title="Delta Airlines - 767 400 (Quintin Soloviev - QFS AVIATION).jpg"; Crop=@(.115,.465,.18) }
  @{ Dest="b764/wingtip.jpg"; Title="United Boeing 767-400ER N78060 MD1.jpg"; Crop=@(.22,.125,.34) }
  @{ Dest="b764/wing.jpg"; Title="United Boeing 767-400ER N78060 MD1.jpg"; Crop=@(.22,.125,.62) }
  @{ Dest="b764/vstab.jpg"; Title="Boeing 767-400ER N843MH of Delta Air Lines landing at Los Angeles International Airport, September 2023.jpg"; Crop=@(.675,.17,.32) }
  @{ Dest="b764/hstab.jpg"; Title="United Boeing 767-400ER N78060 MD1.jpg"; Crop=@(.045,.365,.30) }
  @{ Dest="b764/gear.jpg"; Title="Boeing 767-400ER N843MH of Delta Air Lines landing at Los Angeles International Airport, September 2023.jpg"; Crop=@(.43,.515,.15) }
)

# 737-900 (not -900ER) / 757-300; original-resolution crops.
$windowPhotos += @(
  @{ Dest="b739/window-front.jpg"; Title="United Boeing 737-900 N30401 BWI MD1.jpg"; Crop=@(.10,.315,.115) }
  @{ Dest="b739/window-side.jpg"; Title="United Boeing 737-900 N38403 BWI MD1.jpg"; Crop=@(.065,.49,.10) }
  @{ Dest="b739/fuselage.jpg"; Title="United Boeing 737-900 N38403 BWI MD1.jpg"; Crop=@(.11,.40,.46) }
  @{ Dest="b739/engine.jpg"; Title="United Boeing 737-900 N30401 BWI MD1.jpg"; Crop=@(.415,.43,.16) }
  @{ Dest="b739/wingtip.jpg"; Title="United Boeing 737-900 N30401 BWI MD1.jpg"; Crop=@(.75,.12,.20) }
  @{ Dest="b739/wing.jpg"; Title="United Boeing 737-900 N30401 BWI MD1.jpg"; Crop=@(.50,.12,.40) }
  @{ Dest="b739/vstab.jpg"; Title="United Boeing 737-900 N38403 BWI MD1.jpg"; Crop=@(.70,.16,.29) }
  @{ Dest="b739/hstab.jpg"; Title="United Boeing 737-900 N38403 BWI MD1.jpg"; Crop=@(.80,.43,.19) }
  @{ Dest="b739/gear.jpg"; Title="United Boeing 737-900 N30401 BWI MD1.jpg"; Crop=@(.39,.535,.20) }
  @{ Dest="b753/window-front.jpg"; Title="United Boeing 757-300 N77867 on final approach to Boston Feb 2022.jpg"; Crop=@(.79,.16,.12) }
  @{ Dest="b753/window-side.jpg"; Title="Icelandair Boeing 757 TF-ISX Oslo Gardermoen 2024 (01).jpg"; Crop=@(.72,.35,.095) }
  @{ Dest="b753/fuselage.jpg"; Title="Icelandair Boeing 757 TF-ISX Oslo Gardermoen 2024 (01).jpg"; Crop=@(.345,.29,.465) }
  @{ Dest="b753/engine.jpg"; Title="United Boeing 757-300 N77867 on final approach to Boston Feb 2022.jpg"; Crop=@(.40,.46,.145) }
  @{ Dest="b753/wingtip.jpg"; Title="United Boeing 757-300 N78866 take off from Runway 27 Boston Feb 2025.jpg"; Crop=@(.495,.145,.14) }
  @{ Dest="b753/wing.jpg"; Title="United Boeing 757-300 N78866 take off from Runway 27 Boston Feb 2025.jpg"; Crop=@(.31,.115,.48) }
  @{ Dest="b753/vstab.jpg"; Title="Icelandair Boeing 757 TF-ISX Oslo Gardermoen 2024 (01).jpg"; Crop=@(.27,.14,.20) }
  @{ Dest="b753/hstab.jpg"; Title="United Boeing 757-300 N77867 on final approach to Boston Feb 2022.jpg"; Crop=@(.145,.62,.36) }
  @{ Dest="b753/gear.jpg"; Title="United Boeing 757-300 N77867 on final approach to Boston Feb 2022.jpg"; Crop=@(.445,.62,.26) }
)

# A220-300 / 787-8. Some Commons source downloads use its documented
# 3840/1920px thumbnails; crop ratios work at either size without enlargement.
$windowPhotos += @(
  @{ Dest="cs300/window-front.jpg"; Title="Delta Air Lines Airbus A220-300 front view November 2024.jpg"; Crop=@(.43,.30,.15) }
  @{ Dest="cs300/window-side.jpg"; Title="Air Canada A220-300.jpg"; Crop=@(.055,.46,.10) }
  @{ Dest="cs300/fuselage.jpg"; Title="Delta Airbus A220-300 N328DU taxiing at Boston July 2026.jpg"; Crop=@(.405,.445,.335) }
  @{ Dest="cs300/engine.jpg"; Title="Delta Airbus A220-300 N328DU taxiing at Boston July 2026.jpg"; Crop=@(.438,.52,.16) }
  @{ Dest="cs300/wingtip.jpg"; Title="Air Canada A220-300.jpg"; Crop=@(.515,.285,.13) }
  @{ Dest="cs300/wing.jpg"; Title="Air Canada A220-300.jpg"; Crop=@(.365,.27,.37) }
  @{ Dest="cs300/vstab.jpg"; Title="Air Canada A220-300.jpg"; Crop=@(.69,.26,.29) }
  @{ Dest="cs300/hstab.jpg"; Title="Air Canada A220-300.jpg"; Crop=@(.815,.44,.175) }
  @{ Dest="cs300/gear.jpg"; Title="Delta Air Lines Airbus A220-300 front view November 2024.jpg"; Crop=@(.36,.43,.28) }
  @{ Dest="b788/window-front.jpg"; Title="The nose of Boeing 787-8 HS-TQB.jpg"; Crop=@(.625,.42,.26) }
  @{ Dest="b788/window-side.jpg"; Title="Cockpit windows of a Boeing 787 (1).jpg"; Crop=@(.10,.28,.70) }
  @{ Dest="b788/fuselage.jpg"; Title="United Boeing 787-8 N27908 IAD VA2.jpg"; Crop=@(.03,.38,.32) }
  @{ Dest="b788/engine.jpg"; Title="United Boeing 787-8 N20904 MD1.jpg"; Crop=@(.52,.46,.21) }
  @{ Dest="b788/wingtip.jpg"; Title="United Boeing 787-8 N20904 MD1.jpg"; Crop=@(.375,.035,.16) }
  @{ Dest="b788/wing.jpg"; Title="United Boeing 787-8 N20904 MD1.jpg"; Crop=@(.295,.02,.59) }
  @{ Dest="b788/vstab.jpg"; Title="United Boeing 787-8 N27908 IAD VA2.jpg"; Crop=@(.67,.08,.32) }
  @{ Dest="b788/hstab.jpg"; Title="United Boeing 787-8 N20904 MD1.jpg"; Crop=@(.02,.36,.31) }
  @{ Dest="b788/gear.jpg"; Title="United Boeing 787-8 N27908 IAD VA2.jpg"; Crop=@(.42,.59,.15) }
)

# DC-9-30 / MD-82: real-aircraft originals; museum supports/covers noted in captions.
$windowPhotos += @(
  @{ Dest="dc9/window-front.jpg"; Title="AM Douglas DC-9-30 MM62012 Volandia 2024 (01).jpg"; Crop=@(.775,.33,.13) }
  @{ Dest="dc9/window-side.jpg"; Title="AM Douglas DC-9-30 MM62012 Volandia 2024 (02).jpg"; Crop=@(.085,.32,.10) }
  @{ Dest="dc9/fuselage.jpg"; Title="AM Douglas DC-9-30 MM62012 Volandia 2024 (02).jpg"; Crop=@(.16,.32,.53) }
  @{ Dest="dc9/engine.jpg"; Title="AM Douglas DC-9-30 MM62012 Volandia 2024 (01).jpg"; Crop=@(.28,.42,.145) }
  @{ Dest="dc9/wingtip.jpg"; Title="AM Douglas DC-9-30 MM62012 Volandia 2024 (02).jpg"; Crop=@(.86,.44,.135) }
  @{ Dest="dc9/wing.jpg"; Title="AM Douglas DC-9-30 MM62012 Volandia 2024 (02).jpg"; Crop=@(.46,.24,.535) }
  @{ Dest="dc9/vstab.jpg"; Title="AM Douglas DC-9-30 MM62012 Volandia 2024 (01).jpg"; Crop=@(.135,.24,.285) }
  @{ Dest="dc9/hstab.jpg"; Title="AM Douglas DC-9-30 MM62012 Volandia 2024 (02).jpg"; Crop=@(.665,.28,.235) }
  @{ Dest="dc9/gear.jpg"; Title="AM Douglas DC-9-30 MM62012 Volandia 2024 (02).jpg"; Crop=@(.47,.55,.17) }
  @{ Dest="md80/window-front.jpg"; Title="Meridiana McDonnell Douglas MD-82 I-SMEL Volandia 2024 (01).jpg"; Crop=@(.09,.34,.145) }
  @{ Dest="md80/window-side.jpg"; Title="B-2136 at CAUC (20230621143941).jpg"; Crop=@(.76,.375,.12) }
  @{ Dest="md80/fuselage.jpg"; Title="Meridiana McDonnell Douglas MD-82 I-SMEL Volandia 2024 (01).jpg"; Crop=@(.22,.32,.55) }
  @{ Dest="md80/engine.jpg"; Title="B-2136 at CAUC (20230621143941).jpg"; Crop=@(.115,.455,.115) }
  @{ Dest="md80/wingtip.jpg"; Title="LZ-LDP MD-82 Bulgarian Air Charter SCQ.jpg"; Crop=@(.715,.48,.14) }
  @{ Dest="md80/wing.jpg"; Title="LZ-LDP MD-82 Bulgarian Air Charter SCQ.jpg"; Crop=@(.455,.32,.40) }
  @{ Dest="md80/vstab.jpg"; Title="Meridiana McDonnell Douglas MD-82 I-SMEL Volandia 2024 (01).jpg"; Crop=@(.70,.245,.25) }
  @{ Dest="md80/hstab.jpg"; Title="Meridiana McDonnell Douglas MD-82 I-SMEL Volandia 2024 (01).jpg"; Crop=@(.67,.23,.31) }
  @{ Dest="md80/gear.jpg"; Title="LZ-LDP MD-82 Bulgarian Air Charter SCQ.jpg"; Crop=@(.475,.55,.13) }
  @{ Dest="an225/window-front.jpg"; Title="Antonov An-225 Mriya (14402381751).jpg"; Crop=@(.30,.31,.40) }
  @{ Dest="an225/window-side.jpg"; Title="Antonov An-225 Mriya front.jpg"; Crop=@(.18,.15,.20) }
  @{ Dest="an225/fuselage.jpg"; Title="Antonov An-225 front left view.jpg"; Crop=@(.08,.31,.45) }
  @{ Dest="an225/engine.jpg"; Title="Antonov An-225 Mriya (14425906933).jpg"; Crop=@(.26,.35,.70) }
  @{ Dest="an225/wingtip.jpg"; Title="Antonov An-225 front left view.jpg"; Crop=@(.65,.30,.32) }
  @{ Dest="an225/wing.jpg"; Title="Antonov An-225 front left view.jpg"; Crop=@(.35,.20,.60) }
  @{ Dest="an225/vstab.jpg"; Title="The Antonov An-225 Mriya - back.JPG"; Crop=@(.15,.10,.82) }
  @{ Dest="an225/hstab.jpg"; Title="The Antonov An-225 Mriya - back.JPG"; Crop=@(.15,.34,.82) }
  @{ Dest="an225/gear.jpg"; Title="Antono An-225 undercarriages.JPG"; Crop=@(.02,.16,.96) }
  @{ Dest="bae146/window-front.jpg"; Title="BAe 146 G-JOTR IMG 8067 (31347110881).jpg"; Crop=@(.36,.45,.28) }
  @{ Dest="bae146/window-side.jpg"; Title="BAe 146-200 Pingüino Rey CC-ACO.jpg"; Crop=@(.16,.39,.22) }
  @{ Dest="bae146/fuselage.jpg"; Title="American Airlines BAe 146-200; N142AC, April 1988 BZE (4848631160).jpg"; Crop=@(.20,.32,.70) }
  @{ Dest="bae146/engine.jpg"; Title="BAe 146-200 Pingüino Rey CC-ACO.jpg"; Crop=@(.48,.38,.22) }
  @{ Dest="bae146/wingtip.jpg"; Title="BAe 146-200 Pingüino Rey CC-ACO.jpg"; Crop=@(.74,.22,.25) }
  @{ Dest="bae146/wing.jpg"; Title="BAe 146-200 Pingüino Rey CC-ACO.jpg"; Crop=@(.48,.25,.50) }
  @{ Dest="bae146/vstab.jpg"; Title="American Airlines BAe 146-200; N142AC, April 1988 BZE (4848631160).jpg"; Crop=@(.15,.18,.23) }
  @{ Dest="bae146/hstab.jpg"; Title="American Airlines BAe 146-200; N142AC, April 1988 BZE (4848631160).jpg"; Crop=@(.10,.20,.32) }
  @{ Dest="bae146/gear.jpg"; Title="BAe 146-200 Pingüino Rey CC-ACO.jpg"; Crop=@(.24,.48,.48) }
  @{ Dest="citation/window-front.jpg"; Title="Cessna Citation XLS N876AD FDK MD2.jpg"; Crop=@(.56,.26,.19) }
  @{ Dest="citation/window-side.jpg"; Title="Cessna Citation XLS N876AD FDK MD3.jpg"; Crop=@(.71,.28,.18) }
  @{ Dest="citation/fuselage.jpg"; Title="YU-RDA Cessna Citation 560 XLS+ Airpink at MSQ (2).jpg"; Crop=@(.12,.27,.76) }
  @{ Dest="citation/engine.jpg"; Title="YU-RDA Cessna Citation 560 XLS+ Airpink at MSQ (2).jpg"; Crop=@(.17,.41,.25) }
  @{ Dest="citation/wingtip.jpg"; Title="Cessna Citation XLS N876AD FDK MD3.jpg"; Crop=@(.00,.45,.25) }
  @{ Dest="citation/wing.jpg"; Title="Cessna 560XL Citation XLS+ (N415HS, cn 560-6110) (2-16-2025).jpg"; Crop=@(.32,.32,.60) }
  @{ Dest="citation/vstab.jpg"; Title="YU-RDA Cessna Citation 560 XLS+ Airpink at MSQ (2).jpg"; Crop=@(.00,.24,.22) }
  @{ Dest="citation/hstab.jpg"; Title="Cessna 560XL Citation XLS+ (N415HS, cn 560-6110) (2-16-2025).jpg"; Crop=@(.72,.37,.20) }
  @{ Dest="citation/gear.jpg"; Title="Cessna Citation XLS N876AD FDK MD2.jpg"; Crop=@(.30,.47,.40) }
  @{ Dest="pa28/window-front.jpg"; Title="Piper PA-28-181 Archer II (D-EHLY) 01.jpg"; Crop=@(.36,.24,.23) }
  @{ Dest="pa28/window-side.jpg"; Title="Piper PA-28-181 Archer II (D-EJFK) 03.jpg"; Crop=@(.28,.30,.22) }
  @{ Dest="pa28/fuselage.jpg"; Title="Piper PA-28-181 Archer II (D-EJFK) 03.jpg"; Crop=@(.20,.28,.60) }
  @{ Dest="pa28/engine.jpg"; Title="Piper PA-28-181 Archer II (D-EJFK) 04.jpg"; Crop=@(.10,.40,.25) }
  @{ Dest="pa28/wingtip.jpg"; Title="Piper PA-28-181 Archer II (D-EHLY) 01.jpg"; Crop=@(.75,.42,.22) }
  @{ Dest="pa28/wing.jpg"; Title="Piper PA-28-181 Archer II (D-EHLY) 01.jpg"; Crop=@(.35,.22,.48) }
  @{ Dest="pa28/vstab.jpg"; Title="Piper PA-28-181 Archer II (D-EJFK) 03.jpg"; Crop=@(.75,.20,.20) }
  @{ Dest="pa28/hstab.jpg"; Title="Piper PA-28-181 Archer II (D-EJFK) 03.jpg"; Crop=@(.73,.38,.24) }
  @{ Dest="pa28/gear.jpg"; Title="Piper PA-28-181 Archer II (D-EJFK) 04.jpg"; Crop=@(.12,.49,.45) }
  @{ Dest="ask21/window-front.jpg"; Title="ASK-21 Glider 1 (53787100709).jpg"; Crop=@(.38,.52,.26) }
  @{ Dest="ask21/window-side.jpg"; Title="ASK 21 bei der Startvorbereitung.jpg"; Crop=@(.14,.16,.38) }
  @{ Dest="ask21/fuselage.jpg"; Title="ASK-21 Glider Towed (53787201215).jpg"; Crop=@(.28,.18,.58) }
  @{ Dest="ask21/engine.jpg"; Title="Bugkupplung ASK 21 geschlossen-offen.jpg"; Crop=@(.08,.12,.84) }
  @{ Dest="ask21/wingtip.jpg"; Title="ASK-21 Glider 2 (53786781741).jpg"; Crop=@(.04,.14,.34) }
  @{ Dest="ask21/wing.jpg"; Title="ASK-21 Glider 2 (53786781741).jpg"; Crop=@(.08,.16,.82) }
  @{ Dest="ask21/vstab.jpg"; Title="G-CJKA.jpg"; Crop=@(.83,.45,.16) }
  @{ Dest="ask21/hstab.jpg"; Title="G-CJKA.jpg"; Crop=@(.76,.36,.23) }
  @{ Dest="ask21/gear.jpg"; Title="ASK-21 Glider 3 (53787201065).jpg"; Crop=@(.20,.48,.38) }
  @{ Dest="heli/window-front.jpg"; Title="RAF Northolt IMG 8100 (48859947286).jpg"; Crop=@(.28,.24,.42) }
  @{ Dest="heli/window-side.jpg"; Title="RAF Northolt IMG 8116 (48860148517).jpg"; Crop=@(.15,.31,.40) }
  @{ Dest="heli/fuselage.jpg"; Title="EGLK - AgustaWestland AW139 - Irish Air Corps - 277 - Flickr - lynothehammer1978.jpg"; Crop=@(.10,.30,.72) }
  @{ Dest="heli/engine.jpg"; Title="RAF Northolt IMG 8100 (48859947286).jpg"; Crop=@(.29,.12,.42) }
  @{ Dest="heli/wingtip.jpg"; Title="RAF Northolt IMG 8116 (48860148517).jpg"; Crop=@(.72,.23,.24) }
  @{ Dest="heli/wing.jpg"; Title="RAF Northolt IMG 8100 (48859947286).jpg"; Crop=@(.04,.05,.90) }
  @{ Dest="heli/vstab.jpg"; Title="EGLK - AgustaWestland AW139 - Irish Air Corps - 277 - Flickr - lynothehammer1978.jpg"; Crop=@(.78,.18,.18) }
  @{ Dest="heli/hstab.jpg"; Title="EGLK - AgustaWestland AW139 - Irish Air Corps - 277 - Flickr - lynothehammer1978.jpg"; Crop=@(.68,.28,.28) }
  @{ Dest="heli/gear.jpg"; Title="RAF Northolt IMG 8100 (48859947286).jpg"; Crop=@(.27,.50,.46) }
  @{ Dest="b707/window-front.jpg"; Title="Nose of Boeing 707-329 A OO-SJA.jpg"; Crop=@(.50,.15,.45) }
  @{ Dest="b707/window-side.jpg"; Title="Nose of Boeing 707-329 A OO-SJA.jpg"; Crop=@(.38,.16,.38) }
  @{ Dest="b707/fuselage.jpg"; Title="Aerolineas Argentinas Boeing 707 LV-ISA 01.jpg"; Crop=@(.08,.33,.78) }
  @{ Dest="b707/engine.jpg"; Title="P&W JT3D-3B engines on a RAAF Boeing 707.jpg"; Crop=@(.00,.05,1.00) }
  @{ Dest="b707/wingtip.jpg"; Title="TWA Starstream Boeing 707-331 wing over Bay of Bengal.jpg"; Crop=@(.55,.25,.43); Force=$true }
  @{ Dest="b707/wing.jpg"; Title="TWA Starstream Boeing 707-331 wing over Bay of Bengal.jpg"; Crop=@(.05,.22,.90); Force=$true }
  @{ Dest="b707/vstab.jpg"; Title="Aerolineas Argentinas Boeing 707 LV-ISA 01.jpg"; Crop=@(.65,.25,.30); Force=$true }
  @{ Dest="b707/hstab.jpg"; Title="Aerolineas Argentinas Boeing 707 LV-ISA 01.jpg"; Crop=@(.70,.40,.28) }
  @{ Dest="b707/gear.jpg"; Title="Boeing 707 landing gear.JPG"; Crop=@(.05,.30,.90) }
  @{ Dest="b727/window-front.jpg"; Title="N727US Boeing 727-223 Advanced of USAJet.jpg"; Crop=@(.10,.34,.27) }
  @{ Dest="b727/window-side.jpg"; Title="N727US Boeing 727-223 Advanced of USAJet.jpg"; Crop=@(.11,.35,.25) }
  @{ Dest="b727/fuselage.jpg"; Title="DHL Boeing 727-200(F) at Simón Bolívar International Airport, Caracas.jpg"; Crop=@(.14,.31,.72) }
  @{ Dest="b727/engine.jpg"; Title="B727 (4764445359).jpg"; Crop=@(.39,.50,.58) }
  @{ Dest="b727/wingtip.jpg"; Title="N727US Boeing 727-223 Advanced of USAJet.jpg"; Crop=@(.62,.42,.34) }
  @{ Dest="b727/wing.jpg"; Title="N727US Boeing 727-223 Advanced of USAJet.jpg"; Crop=@(.42,.42,.52) }
  @{ Dest="b727/vstab.jpg"; Title="B727 (4764445359).jpg"; Crop=@(.30,.05,.45) }
  @{ Dest="b727/hstab.jpg"; Title="B727 (4764445359).jpg"; Crop=@(.00,.10,.54) }
  @{ Dest="b727/gear.jpg"; Title="N727US Boeing 727-223 Advanced of USAJet.jpg"; Crop=@(.20,.47,.52) }
  @{ Dest="c909/cockpit.jpg"; Title="B-605U@PEK (20200905164455).jpg"; Crop=@(.03,.29,.31); Force=$true }
  @{ Dest="c909/window-front.jpg"; Title="B-605U@PEK (20200905164455).jpg"; Crop=@(.03,.30,.27); Force=$true }
  @{ Dest="c909/window-side.jpg"; Title="B-605U@PEK (20200905164455).jpg"; Crop=@(.04,.31,.27); Force=$true }
  @{ Dest="c909/fuselage.jpg"; Title="B-605U@PEK (20200802164331).jpg"; Crop=@(.08,.30,.68) }
  @{ Dest="c909/engine.jpg"; Title="ARJ21的CF34引擎.jpg"; Crop=@(.05,.14,.90) }
  @{ Dest="c909/wingtip.jpg"; Title="B-605U@PEK (20200802164325).jpg"; Crop=@(.62,.30,.35) }
  @{ Dest="c909/wing.jpg"; Title="B-605U@PEK (20200802164331).jpg"; Crop=@(.36,.30,.55) }
  @{ Dest="c909/vstab.jpg"; Title="B-605U@PEK (20200905164455).jpg"; Crop=@(.69,.21,.28); Force=$true }
  @{ Dest="c909/hstab.jpg"; Title="B-605U@PEK (20200905164455).jpg"; Crop=@(.69,.18,.28); Force=$true }
  @{ Dest="c909/gear.jpg"; Title="B-605U@PEK (20200628125529).jpg"; Crop=@(.25,.46,.50) }
  @{ Dest="c919/cockpit.jpg"; Title="B-919A@PEK (20221226151718).jpg"; Crop=@(.04,.25,.31) }
  @{ Dest="c919/window-front.jpg"; Title="B-919A@PEK (20221226151718).jpg"; Crop=@(.04,.24,.24) }
  @{ Dest="c919/window-side.jpg"; Title="China Eastern Comac C919 B-919G on final approach to Shanghai Hongqiao May 2026 1.jpg"; Crop=@(.77,.29,.21) }
  @{ Dest="c919/fuselage.jpg"; Title="China Eastern Comac C919 B-919G on final approach to Shanghai Hongqiao May 2026 1.jpg"; Crop=@(.17,.29,.67) }
  @{ Dest="c919/engine.jpg"; Title="B-919A@PEK (20221226151718).jpg"; Crop=@(.34,.42,.46) }
  @{ Dest="c919/wingtip.jpg"; Title="B-919A@PEK (20221226151718).jpg"; Crop=@(.66,.31,.31) }
  @{ Dest="c919/wing.jpg"; Title="B-919X@PEK (20240829112234).jpg"; Crop=@(.18,.22,.60) }
  @{ Dest="c919/vstab.jpg"; Title="China Eastern Comac C919 B-919G on final approach to Shanghai Hongqiao May 2026 1.jpg"; Crop=@(.08,.20,.25) }
  @{ Dest="c919/hstab.jpg"; Title="China Eastern Comac C919 B-919G on final approach to Shanghai Hongqiao May 2026 1.jpg"; Crop=@(.07,.36,.30) }
  @{ Dest="c919/gear.jpg"; Title="B-919X@PEK (20240829112234).jpg"; Crop=@(.42,.49,.38) }
  @{ Dest="a319n/overview.jpg"; Title="Hamburg-Finkenwerder Airport China Southern Airlines Airbus A319-153N B-32LM (DSC09591).jpg"; Crop=@(.02,.01,.96) }
  @{ Dest="a319n/window-front.jpg"; Title="Hamburg-Finkenwerder Airport China Southern Airlines Airbus A319-153N B-32LM (DSC09591).jpg"; Crop=@(.025,.40,.18) }
  @{ Dest="a319n/window-side.jpg"; Title="Hamburg-Finkenwerder Airport China Southern Airlines Airbus A319-153N B-32LM (DSC09609).jpg"; Crop=@(.02,.42,.18) }
  @{ Dest="a319n/fuselage.jpg"; Title="Hamburg-Finkenwerder Airport China Southern Airlines Airbus A319-153N B-32LM (DSC09609).jpg"; Crop=@(.04,.30,.70) }
  @{ Dest="a319n/engine.jpg"; Title="Hamburg-Finkenwerder Airport China Southern Airlines Airbus A319-153N B-32LM (DSC09591).jpg"; Crop=@(.30,.47,.28) }
  @{ Dest="a319n/wingtip.jpg"; Title="Hamburg-Finkenwerder Airport China Southern Airlines Airbus A319-153N B-32LM (DSC09636).jpg"; Crop=@(.25,.29,.28) }
  @{ Dest="a319n/wing.jpg"; Title="Hamburg-Finkenwerder Airport China Southern Airlines Airbus A319-153N B-32LM (DSC09636).jpg"; Crop=@(.20,.31,.50) }
  @{ Dest="a319n/vstab.jpg"; Title="Hamburg-Finkenwerder Airport China Southern Airlines Airbus A319-153N B-32LM (DSC09609).jpg"; Crop=@(.72,.14,.25) }
  @{ Dest="a319n/hstab.jpg"; Title="Hamburg-Finkenwerder Airport China Southern Airlines Airbus A319-153N B-32LM (DSC09636).jpg"; Crop=@(.02,.33,.30) }
  @{ Dest="a319n/gear.jpg"; Title="Hamburg-Finkenwerder Airport China Southern Airlines Airbus A319-153N B-32LM (DSC09636).jpg"; Crop=@(.43,.54,.20) }
  @{ Dest="a320n/overview.jpg"; Title="CC-AWR JetSMART Airbus A320neo in GIG.jpg"; Crop=@(.10,.27,.82) }
  @{ Dest="a320n/window-front.jpg"; Title="Airbus A320neo front view.jpg"; Crop=@(.21,.28,.38); Force=$true }
  @{ Dest="a320n/window-side.jpg"; Title="CC-AWR JetSMART Airbus A320neo in GIG.jpg"; Crop=@(.13,.49,.20) }
  @{ Dest="a320n/fuselage.jpg"; Title="CC-AWR JetSMART Airbus A320neo in GIG.jpg"; Crop=@(.13,.38,.72) }
  @{ Dest="a320n/hstab.jpg"; Title="Spirit Airbus A320neo N923NK planform.jpg"; Crop=@(.72,.35,.26) }
  @{ Dest="a321n/overview.jpg"; Title="Scoot Airbus A321neo 9V-NCB Perth 2019 (01).jpg"; Crop=@(.01,.01,.98) }
  @{ Dest="a321n/window-front.jpg"; Title="G-WUKM, Airbus A321neo of Wizz Air UK at London Luton Airport 2025 003.jpg"; Crop=@(.38,.27,.24) }
  @{ Dest="a321n/window-side.jpg"; Title="IndiGo Airbus A321neo VT-IUD Abu Dhabi, 2019 (01).jpg"; Crop=@(.07,.39,.23); Force=$true }
  @{ Dest="a321n/fuselage.jpg"; Title="EC-NYD A321neo Vueling ARN 01.jpg"; Crop=@(.08,.28,.84) }
  @{ Dest="a321n/wing.jpg"; Title="Delta Airbus A321neo N584DN departing Boston June 2025.jpg"; Crop=@(.20,.18,.60) }
  @{ Dest="a321n/vstab.jpg"; Title="Scoot Airbus A321neo 9V-NCB Perth 2019 (01).jpg"; Crop=@(.03,.35,.22) }
  @{ Dest="a321n/hstab.jpg"; Title="Scoot Airbus A321neo 9V-NCB Perth 2019 (01).jpg"; Crop=@(.02,.42,.30) }
  @{ Dest="a321n/gear.jpg"; Title="Delta Airbus A321neo N584DN departing Boston June 2025.jpg"; Crop=@(.37,.46,.30) }
  @{ Dest="a321xlr/overview.jpg"; Title="Hamburg-Finkenwerder Airport Airbus Industrie Airbus A321-251NY F-WXLR (DSC05146).jpg"; Crop=@(.02,.01,.96) }
  @{ Dest="a321xlr/window-front.jpg"; Title="Airbus A321XLR - Airbus Family Day 2024 Toulouse 06.jpg"; Crop=@(.44,.22,.36) }
  @{ Dest="a321xlr/window-side.jpg"; Title="Hamburg-Finkenwerder Airport Airbus Industrie Airbus A321-251NY F-WXLR (DSC05146).jpg"; Crop=@(.72,.37,.25) }
  @{ Dest="a321xlr/fuselage.jpg"; Title="Hamburg-Finkenwerder Airport Airbus Industrie Airbus A321-251NY F-WXLR (DSC05146).jpg"; Crop=@(.04,.02,.92) }
  @{ Dest="a321xlr/engine.jpg"; Title="Hamburg-Finkenwerder Airport Airbus Industrie Airbus A321-251NY F-WXLR (DSC05146).jpg"; Crop=@(.46,.47,.25) }
  @{ Dest="a321xlr/wingtip.jpg"; Title="Hamburg-Finkenwerder Airport Airbus Industrie Airbus A321-251NY F-WXLR (DSC05191).jpg"; Crop=@(.67,.32,.22); Force=$true }
  @{ Dest="a321xlr/wing.jpg"; Title="Hamburg-Finkenwerder Airport Airbus Industrie Airbus A321-251NY F-WXLR (DSC05191).jpg"; Crop=@(.34,.24,.58) }
  @{ Dest="a321xlr/vstab.jpg"; Title="Hamburg-Finkenwerder Airport Airbus Industrie Airbus A321-251NY F-WXLR (DSC05146).jpg"; Crop=@(.08,.15,.22) }
  @{ Dest="a321xlr/hstab.jpg"; Title="Hamburg-Finkenwerder Airport Airbus Industrie Airbus A321-251NY F-WXLR (DSC05146).jpg"; Crop=@(.03,.34,.27) }
  @{ Dest="a321xlr/gear.jpg"; Title="Hamburg-Finkenwerder Airport Airbus Industrie Airbus A321-251NY F-WXLR (DSC05191).jpg"; Crop=@(.34,.48,.34) }
)

$windowPhotos += @(
  @{ Dest="e190e2/windshield.jpg"; Title="Widerøe,_LN-WEA,_Embraer_E190-E2_@_HEL.jpg"; Crop=@(0.037500,0.372654,0.144643) }
  @{ Dest="e190e2/fuselage.jpg"; Title="Widerøe,_LN-WEA,_Embraer_E190-E2_@_HEL.jpg"; Crop=@(0.160714,0.356568,0.353571) }
  @{ Dest="e190e2/engine.jpg"; Title="Widerøe,_LN-WEA,_Embraer_E190-E2_@_HEL.jpg"; Crop=@(0.307143,0.445040,0.228571) }
  @{ Dest="e190e2/wingtip.jpg"; Title="Widerøe,_LN-WEA,_Embraer_E190-E2_@_HEL.jpg"; Crop=@(0.751786,0.335121,0.178571) }
  @{ Dest="e190e2/wing.jpg"; Title="Widerøe,_LN-WEA,_Embraer_E190-E2_@_HEL.jpg"; Crop=@(0.453571,0.284182,0.458929) }
  @{ Dest="e190e2/vstab.jpg"; Title="Widerøe,_LN-WEA,_Embraer_E190-E2_@_HEL.jpg"; Crop=@(0.701786,0.276139,0.253571) }
  @{ Dest="e190e2/hstab.jpg"; Title="Widerøe,_LN-WEA,_Embraer_E190-E2_@_HEL.jpg"; Crop=@(0.746429,0.455764,0.250000) }
  @{ Dest="e190e2/gear.jpg"; Title="Widerøe,_LN-WEA,_Embraer_E190-E2_@_HEL.jpg"; Crop=@(0.317857,0.579088,0.251786) }
  @{ Dest="atr72f/windshield.jpg"; Title="Hannover_Airport_Swiftair_FedEx_Feeder_ATR_72-600F_EC-OID_(DSC08919).jpg"; Crop=@(0.669643,0.409524,0.237500) }
  @{ Dest="atr72f/fuselage.jpg"; Title="Hannover_Airport_Swiftair_FedEx_Feeder_ATR_72-600F_EC-OID_(DSC08919).jpg"; Crop=@(0.087500,0.228571,0.521429) }
  @{ Dest="atr72f/engine.jpg"; Title="Hannover_Airport_Swiftair_FedEx_Feeder_ATR_72-600F_EC-OID_(DSC08919).jpg"; Crop=@(0.289286,0.292063,0.342857) }
  @{ Dest="atr72f/wingtip.jpg"; Title="Hannover_Airport_Swiftair_FedEx_Feeder_ATR_72-600F_EC-OID_(DSC08919).jpg"; Crop=@(0.000000,0.326984,0.192857) }
  @{ Dest="atr72f/wing.jpg"; Title="Hannover_Airport_Swiftair_FedEx_Feeder_ATR_72-600F_EC-OID_(DSC08919).jpg"; Crop=@(0.000000,0.193651,0.483929) }
  @{ Dest="atr72f/vstab.jpg"; Title="Hannover_Airport_Swiftair_FedEx_Feeder_ATR_72-600F_EC-OID_(DSC08919).jpg"; Crop=@(0.000000,0.038095,0.394643) }
  @{ Dest="atr72f/hstab.jpg"; Title="Hannover_Airport_Swiftair_FedEx_Feeder_ATR_72-600F_EC-OID_(DSC08919).jpg"; Crop=@(0.033929,0.044444,0.289286) }
  @{ Dest="atr72f/gear.jpg"; Title="Hannover_Airport_Swiftair_FedEx_Feeder_ATR_72-600F_EC-OID_(DSC08919).jpg"; Crop=@(0.342857,0.555556,0.239286) }
  @{ Dest="b37m/windshield.jpg"; Title="EGLF_-_Boeing_737_Max_-_N720IS_(41646299740).jpg"; Crop=@(0.821429,0.275676,0.173214) }
  @{ Dest="b37m/fuselage.jpg"; Title="EGLF_-_Boeing_737_Max_-_N720IS_(41646299740).jpg"; Crop=@(0.614286,0.256757,0.321429) }
  @{ Dest="b37m/engine.jpg"; Title="EGLF_-_Boeing_737_Max_-_N720IS_(41646299740).jpg"; Crop=@(0.483929,0.383784,0.230357) }
  @{ Dest="b37m/wingtip.jpg"; Title="EGLF_-_Boeing_737_Max_-_N720IS_(41646299740).jpg"; Crop=@(0.110714,0.270270,0.210714) }
  @{ Dest="b37m/wing.jpg"; Title="EGLF_-_Boeing_737_Max_-_N720IS_(41646299740).jpg"; Crop=@(0.146429,0.172973,0.467857) }
  @{ Dest="b37m/vstab.jpg"; Title="EGLF_-_Boeing_737_Max_-_N720IS_(41646299740).jpg"; Crop=@(0.014286,0.278378,0.364286) }
  @{ Dest="b37m/hstab.jpg"; Title="EGLF_-_Boeing_737_Max_-_N720IS_(41646299740).jpg"; Crop=@(0.001786,0.489189,0.266071) }
  @{ Dest="b37m/gear.jpg"; Title="EGLF_-_Boeing_737_Max_-_N720IS_(41646299740).jpg"; Crop=@(0.432143,0.527027,0.262500) }
  @{ Dest="b38m/windshield.jpg"; Title="Air_Canada_737-8_MAX_C-FFJG_@YYZ.jpg"; Crop=@(0.023214,0.403175,0.153571) }
  @{ Dest="b38m/fuselage.jpg"; Title="Air_Canada_737-8_MAX_C-FFJG_@YYZ.jpg"; Crop=@(0.125000,0.346032,0.373214) }
  @{ Dest="b38m/engine.jpg"; Title="Air_Canada_737-8_MAX_C-FFJG_@YYZ.jpg"; Crop=@(0.319643,0.507937,0.207143) }
  @{ Dest="b38m/wingtip.jpg"; Title="Air_Canada_737-8_MAX_C-FFJG_@YYZ.jpg"; Crop=@(0.739286,0.330159,0.189286) }
  @{ Dest="b38m/wing.jpg"; Title="Air_Canada_737-8_MAX_C-FFJG_@YYZ.jpg"; Crop=@(0.444643,0.307937,0.444643) }
  @{ Dest="b38m/vstab.jpg"; Title="Air_Canada_737-8_MAX_C-FFJG_@YYZ.jpg"; Crop=@(0.605357,0.146032,0.364286) }
  @{ Dest="b38m/hstab.jpg"; Title="Air_Canada_737-8_MAX_C-FFJG_@YYZ.jpg"; Crop=@(0.725000,0.415873,0.273214) }
  @{ Dest="b38m/gear.jpg"; Title="Air_Canada_737-8_MAX_C-FFJG_@YYZ.jpg"; Crop=@(0.289286,0.600000,0.314286) }
  @{ Dest="b39m/windshield.jpg"; Title="United_Boeing_737-9_MAX_N17425_BWI_MD1.jpg"; Crop=@(0.046429,0.497890,0.128571) }
  @{ Dest="b39m/fuselage.jpg"; Title="United_Boeing_737-9_MAX_N17425_BWI_MD1.jpg"; Crop=@(0.532143,0.333333,0.310714) }
  @{ Dest="b39m/engine.jpg"; Title="United_Boeing_737-9_MAX_N17425_BWI_MD1.jpg"; Crop=@(0.316071,0.561181,0.203571) }
  @{ Dest="b39m/wingtip.jpg"; Title="United_Boeing_737-9_MAX_N17425_BWI_MD1.jpg"; Crop=@(0.528571,0.367089,0.185714) }
  @{ Dest="b39m/wing.jpg"; Title="United_Boeing_737-9_MAX_N17425_BWI_MD1.jpg"; Crop=@(0.407143,0.324895,0.292857) }
  @{ Dest="b39m/vstab.jpg"; Title="United_Boeing_737-9_MAX_N17425_BWI_MD1.jpg"; Crop=@(0.717857,0.101266,0.269643) }
  @{ Dest="b39m/hstab.jpg"; Title="United_Boeing_737-9_MAX_N17425_BWI_MD1.jpg"; Crop=@(0.773214,0.396624,0.225000) }
  @{ Dest="b39m/gear.jpg"; Title="United_Boeing_737-9_MAX_N17425_BWI_MD1.jpg"; Crop=@(0.042857,0.578059,0.208929) }
  @{ Dest="e175/windshield.jpg"; Title="AlaskaAirlinesEmbraer175.jpg"; Crop=@(0.723958,0.431325,0.161458) }
  @{ Dest="e175/wing.jpg"; Title="AlaskaAirlinesEmbraer175.jpg"; Crop=@(0.194792,0.354217,0.398958) }
  @{ Dest="e175/fuselage.jpg"; Title="AlaskaAirlinesEmbraer175.jpg"; Crop=@(0.432292,0.334940,0.372917) }
  @{ Dest="e175/wingtip.jpg"; Title="AlaskaAirlinesEmbraer175.jpg"; Crop=@(0.169792,0.392771,0.233333) }
  @{ Dest="e175/gear.jpg"; Title="AlaskaAirlinesEmbraer175.jpg"; Crop=@(0.394792,0.583133,0.165625) }
  @{ Dest="e175/engine.jpg"; Title="AlaskaAirlinesEmbraer175.jpg"; Crop=@(0.462500,0.546988,0.164583) }
  @{ Dest="e175/hstab.jpg"; Title="AlaskaAirlinesEmbraer175.jpg"; Crop=@(0.016667,0.363855,0.227083) }
  @{ Dest="e175/vstab.jpg"; Title="AlaskaAirlinesEmbraer175.jpg"; Crop=@(0.030208,0.091566,0.363542) }
  @{ Dest="b3xm/windshield.jpg"; Title="N27751_B737_MAX_10,_Boeing_Field_09-15-26.jpg"; Crop=@(0.005435,0.389251,0.157609) }
  @{ Dest="b3xm/wing.jpg"; Title="N27751_B737_MAX_10,_Boeing_Field_09-15-26.jpg"; Crop=@(0.331522,0.267101,0.440217) }
  @{ Dest="b3xm/fuselage.jpg"; Title="N27751_B737_MAX_10,_Boeing_Field_09-15-26.jpg"; Crop=@(0.484783,0.330619,0.403261) }
  @{ Dest="b3xm/wingtip.jpg"; Title="N27751_B737_MAX_10,_Boeing_Field_09-15-26.jpg"; Crop=@(0.580435,0.299674,0.206522) }
  @{ Dest="b3xm/gear.jpg"; Title="N27751_B737_MAX_10,_Boeing_Field_09-15-26.jpg"; Crop=@(0.429348,0.521173,0.167391) }
  @{ Dest="b3xm/engine.jpg"; Title="N27751_B737_MAX_10,_Boeing_Field_09-15-26.jpg"; Crop=@(0.319565,0.456026,0.217391) }
  @{ Dest="b3xm/hstab.jpg"; Title="N27751_B737_MAX_10,_Boeing_Field_09-15-26.jpg"; Crop=@(0.736957,0.372964,0.258696) }
  @{ Dest="b3xm/vstab.jpg"; Title="N27751_B737_MAX_10,_Boeing_Field_09-15-26.jpg"; Crop=@(0.656522,0.224756,0.336957) }
  @{ Dest="a35k/overview.jpg"; Title="Qatar_Airways_Airbus_A350-1000.jpg"; Crop=@(0,0.045,1) }
  @{ Dest="a35k/window-side.jpg"; Title="Qatar_Airways_Airbus_A350-1000.jpg"; Crop=@(0.008,0.378,0.119) }
  @{ Dest="a35k/window-front.jpg"; Title="G-XWBN(A35K)27R(CrashGate).jpg"; Crop=@(0,0.331,0.155) }
  @{ Dest="a35k/engine.jpg"; Title="G-XWBN(A35K)27R(CrashGate).jpg"; Crop=@(0.39,0.438,0.198) }
  @{ Dest="a35k/fuselage.jpg"; Title="Qatar_Airways_Airbus_A350-1000.jpg"; Crop=@(0.04,0.218,0.456) }
  @{ Dest="a35k/wing.jpg"; Title="Airbus_A350-1000_in_flight._(42693188735).jpg"; Crop=@(0.022,0.184,0.576) }
  @{ Dest="a35k/wingtip.jpg"; Title="Qatar_Airways_Airbus_A350-1000.jpg"; Crop=@(0.614,0.237,0.197) }
  @{ Dest="a35k/gear.jpg"; Title="Qatar_Airways_Airbus_A350-1000.jpg"; Crop=@(0.43,0.504,0.143) }
  @{ Dest="a35k/vstab.jpg"; Title="Qatar_Airways_Airbus_A350-1000.jpg"; Crop=@(0.74,0.25,0.26) }
  @{ Dest="a35k/hstab.jpg"; Title="Airbus_A350-1000_in_flight._(42693188735).jpg"; Crop=@(0.01,0.443,0.241) }
  @{ Dest="a339/overview.jpg"; Title="Delta_A330-900_N406DX_on_final_approach_at_Boston_Oct_2024_2.jpg"; Crop=@(0.005,0.005,0.99) }
  @{ Dest="a339/fuselage.jpg"; Title="Virgin_Atlantic_Airbus_A330-900_G-VEII_IAD_VA1.jpg"; Crop=@(0.022,0.207,0.431) }
  @{ Dest="a339/engine.jpg"; Title="Rolls-Royce_Trent_7000_on_RP-C3906_MNL_2023-08-05.jpg"; Crop=@(0.15,0.241,0.71) }
  @{ Dest="a339/wing.jpg"; Title="Delta_A330-900_N406DX_on_final_approach_at_Boston_Oct_2024_1.jpg"; Crop=@(0.38,0.111,0.581) }
  @{ Dest="a339/wingtip.jpg"; Title="Delta_A330-900_N406DX_on_final_approach_at_Boston_Oct_2024_2.jpg"; Crop=@(0.637,0.083,0.259) }
  @{ Dest="a339/gear.jpg"; Title="Virgin_Atlantic_Airbus_A330-900_G-VEII_IAD_VA1.jpg"; Crop=@(0.392,0.536,0.218) }
  @{ Dest="a339/vstab.jpg"; Title="Virgin_Atlantic_Airbus_A330-900neo_G-VLDY_on_final_approach_to_Boston_Feb_2025.jpg"; Crop=@(0.699,0.247,0.295) }
  @{ Dest="a339/hstab.jpg"; Title="Delta_A330-900_N406DX_on_final_approach_at_Boston_Oct_2024_2.jpg"; Crop=@(0.747,0.448,0.242) }
  @{ Dest="a339/window-front.jpg"; Title="RP-C3906_cockpit_MNL_2023-08-05.jpg"; Crop=@(0.015,0.13,0.95) }
  @{ Dest="a339/window-side.jpg"; Title="Virgin_Atlantic_Airbus_A330-900neo_G-VLDY_on_final_approach_to_Boston_Feb_2025.jpg"; Crop=@(0.002,0.357,0.135) }
  @{ Dest="a338/overview.jpg"; Title="5X-NIL_Airbus_A330-841Neo_Uganda_Airlines_LGW_24.10.25_(54876645146).jpg"; Crop=@(0,0.063,1) }
  @{ Dest="a338/fuselage.jpg"; Title="9K-APF_Airbus_A330-841_Kuwait_Airways_Frankfurt_22.6.22.jpg"; Crop=@(0.018,0.355,0.46) }
  @{ Dest="a338/engine.jpg"; Title="9K-API_JFK_Landing_31R_KU_A330_841_Al_Shuwai_Small_Beacon_(52785354119).png"; Crop=@(0.221,0.349,0.21) }
  @{ Dest="a338/wing.jpg"; Title="9K-API_JFK_Landing_31R_KU_A330_841_Al_Shuwai_Small_Beacon_(52785354119).png"; Crop=@(0.36,0.146,0.51) }
  @{ Dest="a338/wingtip.jpg"; Title="9K-API_JFK_Landing_31R_KU_A330_841_Al_Shuwai_Small_Beacon_(52785354119).png"; Crop=@(0.629,0.123,0.264) }
  @{ Dest="a338/gear.jpg"; Title="5X-NIL_Airbus_A330-841Neo_Uganda_Airlines_LGW_24.10.25_(54876645146).jpg"; Crop=@(0.37,0.554,0.211) }
  @{ Dest="a338/vstab.jpg"; Title="5X-NIL_Airbus_A330-841Neo_Uganda_Airlines_LGW_24.10.25_(54876645146).jpg"; Crop=@(0.677,0.231,0.316) }
  @{ Dest="a338/hstab.jpg"; Title="9K-API_JFK_Landing_31R_KU_A330_841_Al_Shuwai_Small_Beacon_(52785354119).png"; Crop=@(0.727,0.4,0.266) }
  @{ Dest="a338/window-front.jpg"; Title="RP-C3906_cockpit_MNL_2023-08-05.jpg"; Crop=@(0.105,0.228,0.788) }
  @{ Dest="a338/window-side.jpg"; Title="5X-NIL_Airbus_A330-841Neo_Uganda_Airlines_LGW_24.10.25_(54876645146).jpg"; Crop=@(0.008,0.407,0.139) }
  @{ Dest="b78x/overview.jpg"; Title="KLM_Boeing_787-10_PH-BKK_IAD_VA1.jpg"; Crop=@(0.025,0.012,0.9); Force=$true }
  @{ Dest="b78x/fuselage.jpg"; Title="(SGP-Singapore)_Singapore_Airlines_Boeing_787-10_9V-SCU_@_WSSS_2025-11-19.jpg"; Crop=@(0.47,0.24,0.53); Force=$true }
  @{ Dest="b78x/engine.jpg"; Title="KLM_Boeing_787-10_PH-BKK_IAD_VA1.jpg"; Crop=@(0.373,0.428,0.19); Force=$true }
  @{ Dest="b78x/wing.jpg"; Title="British_Airways_Boeing_787-10_G-ZBLF_MD1.jpg"; Crop=@(0.19,0.019,0.542); Force=$true }
  @{ Dest="b78x/wingtip.jpg"; Title="British_Airways_Boeing_787-10_G-ZBLF_MD1.jpg"; Crop=@(0.211,0.023,0.221); Force=$true }
  @{ Dest="b78x/gear.jpg"; Title="KLM_Boeing_787-10_PH-BKK_IAD_VA1.jpg"; Crop=@(0.259,0.57,0.172); Force=$true }
  @{ Dest="b78x/vstab.jpg"; Title="(SGP-Singapore)_Singapore_Airlines_Boeing_787-10_9V-SCU_@_WSSS_2025-11-19.jpg"; Crop=@(0.002,0.187,0.331); Force=$true }
  @{ Dest="b78x/hstab.jpg"; Title="KLM_Boeing_787-10_PH-BKK_IAD_VA1.jpg"; Crop=@(0.592,0.486,0.36); Force=$true }
  @{ Dest="b78x/window-front.jpg"; Title="KLM_Boeing_787-10_PH-BKK_IAD_VA1.jpg"; Crop=@(0.048,0.307,0.099); Force=$true }
  @{ Dest="b78x/window-side.jpg"; Title="(SGP-Singapore)_Singapore_Airlines_Boeing_787-10_9V-SCU_@_WSSS_2025-11-19.jpg"; Crop=@(0.866,0.43,0.134); Force=$true }
  @{ Dest="b78x/cockpit.jpg"; Title="KLM_Boeing_787-10_PH-BKK_IAD_VA1.jpg"; Crop=@(0.029,0.268,0.212); Force=$true }
  @{ Dest="b779/overview.jpg"; Title="N779XY_B777-9,_Boeing_Field_09-15-26.jpg"; Crop=@(0,0.06,0.999); Force=$true }
  @{ Dest="b779/fuselage.jpg"; Title="N779XX_B777-9,_Boeing,_Boeing_Field_09-15-26.jpg"; Crop=@(0.007,0.342,0.47); Force=$true }
  @{ Dest="b779/engine.jpg"; Title="Boeing_777-9_front_view.jpg"; Crop=@(0.687,0.49,0.313); Force=$true }
  @{ Dest="b779/wing.jpg"; Title="777X_Roll-Out_(40407369583).jpg"; Crop=@(0.025,0.099,0.803); Force=$true }
  @{ Dest="b779/wingtip.jpg"; Title="777X_Roll-Out_FoldingWingtip.jpg"; Crop=@(0.47,0.016,0.529); Force=$true }
  @{ Dest="b779/gear.jpg"; Title="N779XY_B777-9,_Boeing_Field_09-15-26.jpg"; Crop=@(0.392,0.522,0.21); Force=$true }
  @{ Dest="b779/vstab.jpg"; Title="N779XX_B777-9,_Boeing,_Boeing_Field_09-15-26.jpg"; Crop=@(0.615,0.21,0.378); Force=$true }
  @{ Dest="b779/hstab.jpg"; Title="N779XY_B777-9,_Boeing_Field_09-15-26.jpg"; Crop=@(0.68,0.365,0.32); Force=$true }
  @{ Dest="b779/window-front.jpg"; Title="Boeing_777-9_front_view.jpg"; Crop=@(0.157,0.143,0.363); Force=$true }
  @{ Dest="b779/window-side.jpg"; Title="777X_Roll-Out_(46457914305).jpg"; Crop=@(0,0.21,0.242); Force=$true }
  @{ Dest="b779/cockpit.jpg"; Title="N779XX_2020_BOEING_777-9_s_n_64241_(51892164803).jpg"; Crop=@(0.426,0.135,0.572); Force=$true }
  @{ Dest="b77f/overview.jpg"; Title="Frankfurt_Airport_Lufthansa_Cargo_Boeing_777-F_D-ALFG_(DSC03193).jpg"; Crop=@(0.004,0,0.992); Force=$true }
  @{ Dest="b77f/fuselage.jpg"; Title="Lufthansa_Cargo_Boeing_777F_(D-ALFE)_at_Frankfurt_Airport.jpg"; Crop=@(0.549,0.246,0.445); Force=$true }
  @{ Dest="b77f/engine.jpg"; Title="Lufthansa_Cargo_Boeing_777F_D-ALFI.jpg"; Crop=@(0.537,0.525,0.315); Force=$true }
  @{ Dest="b77f/wing.jpg"; Title="Frankfurt_Airport_Lufthansa_Cargo_Boeing_777-F_D-ALFG_(DSC03193).jpg"; Crop=@(0.135,0.215,0.452); Force=$true }
  @{ Dest="b77f/wingtip.jpg"; Title="Frankfurt_Airport_Lufthansa_Cargo_Boeing_777-F_D-ALFG_(DSC03193).jpg"; Crop=@(0.112,0.197,0.217); Force=$true }
  @{ Dest="b77f/gear.jpg"; Title="Frankfurt_Airport_Lufthansa_Cargo_Boeing_777-F_D-ALFG_(DSC03193).jpg"; Crop=@(0.41,0.548,0.194); Force=$true }
  @{ Dest="b77f/vstab.jpg"; Title="Lufthansa_Cargo_Boeing_777F_(D-ALFE)_at_Frankfurt_Airport.jpg"; Crop=@(0.015,0.173,0.342); Force=$true }
  @{ Dest="b77f/hstab.jpg"; Title="Lufthansa_Cargo_Boeing_777F_(D-ALFE)_at_Frankfurt_Airport.jpg"; Crop=@(0,0.382,0.245); Force=$true }
  @{ Dest="b77f/window-front.jpg"; Title="Lufthansa_Cargo_Boeing_777F_D-ALFI.jpg"; Crop=@(0.022,0.411,0.221); Force=$true }
  @{ Dest="b77f/window-side.jpg"; Title="Frankfurt_Airport_Lufthansa_Cargo_Boeing_777-F_D-ALFG_(DSC03193).jpg"; Crop=@(0.837,0.354,0.161); Force=$true }
  @{ Dest="b77f/cockpit.jpg"; Title="AeroLogic_777F.jpg"; Crop=@(0.19,0.383,0.28); Force=$true }
  @{ Dest="b763f/overview.jpg"; Title="N174FE_B767-300F,_FedEx,_Salt_Lake_City_07-23-26_(55472197622).jpg"; Crop=@(0.002,0.03,0.996); Force=$true }
  @{ Dest="b763f/fuselage.jpg"; Title="FedEx_Boeing_767-300F_N285FE_lining_up_at_Boston_December_2025.jpg"; Crop=@(0.089,0.325,0.468); Force=$true }
  @{ Dest="b763f/engine.jpg"; Title="UPS_Airlines_B767-300F_(N328UP)_landing_at_San_Jose_International_Airport.jpg"; Crop=@(0.329,0.416,0.236); Force=$true }
  @{ Dest="b763f/wing.jpg"; Title="N174FE_B767-300F,_FedEx,_Salt_Lake_City_07-23-26_(55472197622).jpg"; Crop=@(0.318,0.299,0.464); Force=$true }
  @{ Dest="b763f/wingtip.jpg"; Title="N174FE_B767-300F,_FedEx,_Salt_Lake_City_07-23-26_(55472197622).jpg"; Crop=@(0.547,0.342,0.225); Force=$true }
  @{ Dest="b763f/gear.jpg"; Title="UPS_Boeing_767-300F_N339UP_on_final_approach_to_Boston_July_2026_2.jpg"; Crop=@(0.403,0.504,0.2); Force=$true }
  @{ Dest="b763f/vstab.jpg"; Title="FedEx_Boeing_767-300F_N285FE_lining_up_at_Boston_December_2025.jpg"; Crop=@(0.633,0.223,0.36); Force=$true }
  @{ Dest="b763f/hstab.jpg"; Title="N357UP_UNITED_PARCEL_SERVICE_(UPS)_BOEING_767-300F_(49837083226).jpg"; Crop=@(0.018,0.401,0.295); Force=$true }
  @{ Dest="b763f/window-front.jpg"; Title="UPS_Airlines_B767-300F_(N328UP)_landing_at_San_Jose_International_Airport.jpg"; Crop=@(0.006,0.328,0.2); Force=$true }
  @{ Dest="b763f/window-side.jpg"; Title="UPS_Boeing_767-300F_N339UP_on_final_approach_to_Boston_July_2026_2.jpg"; Crop=@(0.05,0.427,0.123); Force=$true }
  @{ Dest="b763f/cockpit.jpg"; Title="Boeing_767-300F_Glass_Cockpit.jpg"; Crop=@(0,0.114,1); Force=$true }
  @{ Dest="c5a/cockpit.jpg"; Title="Lockheed_C-5A_Galaxy_(27575220753).jpg"; Crop=@(0.608,0.12311,0.31); Force=$true }
  @{ Dest="c5a/window-front.jpg"; Title="Lockheed_C-5A_Galaxy_(27575220753).jpg"; Crop=@(0.664,0.14873,0.188); Force=$true }
  @{ Dest="c5a/fuselage.jpg"; Title="137th_Airlift_Squadron_-_Lockheed_C-5A_Galaxy_69-0001.jpg"; Crop=@(0.327,0.38517,0.368); Force=$true }
  @{ Dest="c5a/engine.jpg"; Title="Lockheed_C-5A_Galaxy_(27575220753).jpg"; Crop=@(0.228,0.63503,0.142); Force=$true }
  @{ Dest="c5a/wing.jpg"; Title="Lockheed_C-5A_Galaxy_(27575220753).jpg"; Crop=@(0.057,0.25772,0.476); Force=$true }
  @{ Dest="c5a/wingtip.jpg"; Title="137th_Airlift_Squadron_-_Lockheed_C-5A_Galaxy_69-0001.jpg"; Crop=@(0.7285,0.45019,0.205); Force=$true }
  @{ Dest="c5a/gear.jpg"; Title="137th_Airlift_Squadron_-_Lockheed_C-5A_Galaxy_69-0001.jpg"; Crop=@(0.394,0.54792,0.208); Force=$true }
  @{ Dest="c5a/vstab.jpg"; Title="Lockheed_C-5A_Galaxy_(27575220753).jpg"; Crop=@(0.349,0.21466,0.278); Force=$true }
  @{ Dest="c5a/hstab.jpg"; Title="Lockheed_C-5A_Galaxy_(27575220753).jpg"; Crop=@(0.3435,0.1475,0.273); Force=$true }
  @{ Dest="c5a/window-side.jpg"; Title="Lockheed_C-5A_Galaxy_(27575220753).jpg"; Crop=@(0.667,0.19257,0.14); Force=$true }
  @{ Dest="c5b/cockpit.jpg"; Title="A_right_side_view_of_a_75th_Airlift_Squadron_(75th_AS)_C-5B_Galaxy_aircraft_landing_on_base_F-3282-SPT-92-000167-XX-0696.jpg"; Crop=@(0.545,0.25856,0.41); Force=$true }
  @{ Dest="c5b/window-front.jpg"; Title="A_right_side_view_of_a_75th_Airlift_Squadron_(75th_AS)_C-5B_Galaxy_aircraft_landing_on_base_F-3282-SPT-92-000167-XX-0696.jpg"; Crop=@(0.705,0.27382,0.23); Force=$true }
  @{ Dest="c5b/fuselage.jpg"; Title="A_right_side_view_of_a_75th_Airlift_Squadron_(75th_AS)_C-5B_Galaxy_aircraft_landing_on_base_F-3282-SPT-92-000167-XX-0696.jpg"; Crop=@(0.245,0.2582,0.65); Force=$true }
  @{ Dest="c5b/engine.jpg"; Title="A_right_side_view_of_a_75th_Airlift_Squadron_(75th_AS)_C-5B_Galaxy_aircraft_landing_on_base_F-3282-SPT-92-000167-XX-0696.jpg"; Crop=@(0.301,0.41423,0.296); Force=$true }
  @{ Dest="c5b/wing.jpg"; Title="81bm_-_United_States_Air_Force_Lockheed_C-5B_Galaxy;_86-0024@ZRH;27.01.2000_(5326775089).jpg"; Crop=@(0.25,0.28082,0.6); Force=$true }
  @{ Dest="c5b/wingtip.jpg"; Title="81bm_-_United_States_Air_Force_Lockheed_C-5B_Galaxy;_86-0024@ZRH;27.01.2000_(5326775089).jpg"; Crop=@(0.584,0.42651,0.254); Force=$true }
  @{ Dest="c5b/gear.jpg"; Title="A_right_side_view_of_a_75th_Airlift_Squadron_(75th_AS)_C-5B_Galaxy_aircraft_landing_on_base_F-3282-SPT-92-000167-XX-0696.jpg"; Crop=@(0.35,0.53783,0.34); Force=$true }
  @{ Dest="c5b/vstab.jpg"; Title="81bm_-_United_States_Air_Force_Lockheed_C-5B_Galaxy;_86-0024@ZRH;27.01.2000_(5326775089).jpg"; Crop=@(0.005,0.17803,0.39); Force=$true }
  @{ Dest="c5b/hstab.jpg"; Title="81bm_-_United_States_Air_Force_Lockheed_C-5B_Galaxy;_86-0024@ZRH;27.01.2000_(5326775089).jpg"; Crop=@(0.0015,0.21777,0.263); Force=$true }
  @{ Dest="c5b/window-side.jpg"; Title="A_right_side_view_of_a_75th_Airlift_Squadron_(75th_AS)_C-5B_Galaxy_aircraft_landing_on_base_F-3282-SPT-92-000167-XX-0696.jpg"; Crop=@(0.6895,0.28979,0.199); Force=$true }
  @{ Dest="c5c/overview.jpg"; Title="Travis_loadmasters_load_a_Space_Container_Transportation_System_onto_a_C-5C_Galaxy_modified_for_space_cargo.jpg"; Crop=@(0.005,0.00456,0.99); Force=$true }
  @{ Dest="c5c/cockpit.jpg"; Title="Lockheed_C-5A_Galaxy_(27575220753).jpg"; Crop=@(0.608,0.12311,0.31); Force=$true }
  @{ Dest="c5c/window-front.jpg"; Title="Lockheed_C-5A_Galaxy_(27575220753).jpg"; Crop=@(0.664,0.14873,0.188); Force=$true }
  @{ Dest="c5c/fuselage.jpg"; Title="Travis_loadmasters_load_a_Space_Container_Transportation_System_onto_a_C-5C_Galaxy_modified_for_space_cargo.jpg"; Crop=@(0.175,0.42949,0.57); Force=$true }
  @{ Dest="c5c/engine.jpg"; Title="Lockheed_C-5A_Galaxy_(27575220753).jpg"; Crop=@(0.228,0.63503,0.142); Force=$true }
  @{ Dest="c5c/wing.jpg"; Title="Lockheed_C-5A_Galaxy_(27575220753).jpg"; Crop=@(0.057,0.25772,0.476); Force=$true }
  @{ Dest="c5c/wingtip.jpg"; Title="137th_Airlift_Squadron_-_Lockheed_C-5A_Galaxy_69-0001.jpg"; Crop=@(0.7285,0.45019,0.205); Force=$true }
  @{ Dest="c5c/gear.jpg"; Title="Travis_loadmasters_load_a_Space_Container_Transportation_System_onto_a_C-5C_Galaxy_modified_for_space_cargo.jpg"; Crop=@(0.1765,0.75941,0.195); Force=$true }
  @{ Dest="c5c/vstab.jpg"; Title="Travis_loadmasters_load_a_Space_Container_Transportation_System_onto_a_C-5C_Galaxy_modified_for_space_cargo.jpg"; Crop=@(0.295,0.09478,0.49); Force=$true }
  @{ Dest="c5c/hstab.jpg"; Title="Travis_loadmasters_load_a_Space_Container_Transportation_System_onto_a_C-5C_Galaxy_modified_for_space_cargo.jpg"; Crop=@(0.42,0,0.38); Force=$true }
  @{ Dest="c5c/window-side.jpg"; Title="A_right_side_view_of_a_75th_Airlift_Squadron_(75th_AS)_C-5B_Galaxy_aircraft_landing_on_base_F-3282-SPT-92-000167-XX-0696.jpg"; Crop=@(0.6895,0.28979,0.199); Force=$true }
  @{ Dest="g500/overview.jpg"; Title="N2320C_(55104865502).jpg"; Crop=@(0.01,0.08661,0.98); Force=$true }
  @{ Dest="g500/cockpit.jpg"; Title="Gulfstream_GVII-G500_G500_(N142HC,_cn_72008)_(10-20-2022).jpg"; Crop=@(0.5365,0.30527,0.381); Force=$true }
  @{ Dest="g500/window-front.jpg"; Title="Gulfstream_GVII-G500_G500_(N142HC,_cn_72008)_(10-20-2022).jpg"; Crop=@(0.5885,0.30652,0.205); Force=$true }
  @{ Dest="g500/fuselage.jpg"; Title="Gulfstream_Aerospace_G500_-_G-VII_(c-n_72135,_N309EL)_2025-11-05_Andre_Gerwing_Collection_ID_027264.jpg"; Crop=@(0.255,0.28801,0.55); Force=$true }
  @{ Dest="g500/engine.jpg"; Title="Gulfstream_GVII-G500_G500_(N142HC,_cn_72008)_(10-20-2022).jpg"; Crop=@(0.2,0.42875,0.24); Force=$true }
  @{ Dest="g500/wing.jpg"; Title="N2320C_(55104865502).jpg"; Crop=@(0.288,0.35702,0.448); Force=$true }
  @{ Dest="g500/wingtip.jpg"; Title="N2320C_(55104865502).jpg"; Crop=@(0.642,0.41791,0.178); Force=$true }
  @{ Dest="g500/gear.jpg"; Title="N2320C_(55104865502).jpg"; Crop=@(0.375,0.52654,0.25); Force=$true }
  @{ Dest="g500/vstab.jpg"; Title="BAIRLINE_FLUG_GMBH_GULFSTREAM_G500_OE-LUB_(52889731126).jpg"; Crop=@(0.593,0.28222,0.332); Force=$true }
  @{ Dest="g500/hstab.jpg"; Title="BAIRLINE_FLUG_GMBH_GULFSTREAM_G500_OE-LUB_(52889731126).jpg"; Crop=@(0.6745,0.23271,0.277); Force=$true }
  @{ Dest="g500/window-side.jpg"; Title="N2320C_(55104865502).jpg"; Crop=@(0.0885,0.3793,0.151); Force=$true }
  @{ Dest="g600/overview.jpg"; Title="Gulfstream_G600_N715VM_IAD_VA2.jpg"; Crop=@(0.12859,0.00067,0.7428180019782394); Force=$true }
  @{ Dest="g600/cockpit.jpg"; Title="Gulfstream_G600_N715VM_IAD_VA2.jpg"; Crop=@(0.02,0.20145,0.34); Force=$true }
  @{ Dest="g600/window-front.jpg"; Title="Gulfstream_G600_N715VM_IAD_VA2.jpg"; Crop=@(0.055,0.19035,0.178); Force=$true }
  @{ Dest="g600/fuselage.jpg"; Title="Gulfstream_Aerospace_G600_-_G-VII_(c-n_73001,_I-GATC)_2025-03-17_Andre_Gerwing_Collection_ID_023051.jpg"; Crop=@(0.425,0.36014,0.45); Force=$true }
  @{ Dest="g600/engine.jpg"; Title="Gulfstream_G600.jpg"; Crop=@(0.2545,0.41624,0.217); Force=$true }
  @{ Dest="g600/wing.jpg"; Title="Gulfstream_Aerospace_G600_-_G-VII_(c-n_73001,_I-GATC)_2025-03-17_Andre_Gerwing_Collection_ID_023051.jpg"; Crop=@(0.17,0.3106,0.52); Force=$true }
  @{ Dest="g600/wingtip.jpg"; Title="Gulfstream_G600.jpg"; Crop=@(0.0185,0.42632,0.203); Force=$true }
  @{ Dest="g600/gear.jpg"; Title="Gulfstream_G600_N715VM_IAD_VA2.jpg"; Crop=@(0.41,0.46178,0.28); Force=$true }
  @{ Dest="g600/vstab.jpg"; Title="Gulfstream_G600.jpg"; Crop=@(0.075,0.28319,0.31); Force=$true }
  @{ Dest="g600/hstab.jpg"; Title="Gulfstream_Aerospace_G600_-_G-VII_(c-n_73001,_I-GATC)_2025-03-17_Andre_Gerwing_Collection_ID_023051.jpg"; Crop=@(0.07,0.24499,0.32); Force=$true }
  @{ Dest="g600/window-side.jpg"; Title="Gulfstream_G600.jpg"; Crop=@(0.725,0.43607,0.16); Force=$true }
  @{ Dest="g700/overview.jpg"; Title="Gulfstream_Aerospace_G700_(c-n_87081,_A7-CHI)_2026-11-19_Andre_Gerwing_Collection_ID_032216.jpg"; Crop=@(0.005,0.08239,0.99); Force=$true }
  @{ Dest="g700/cockpit.jpg"; Title="Gulfstream_G700_(53899688088).jpg"; Crop=@(0.115,0.28698,0.41); Force=$true }
  @{ Dest="g700/window-front.jpg"; Title="Gulfstream_G700_(53899688088).jpg"; Crop=@(0.133,0.36647,0.224); Force=$true }
  @{ Dest="g700/fuselage.jpg"; Title="Gulfstream_GVI-G700_G700_(N706GD,_cn_87006)_(10-20-2022).jpg"; Crop=@(0.215,0.24953,0.57); Force=$true }
  @{ Dest="g700/engine.jpg"; Title="Gulfstream_G700_(53899688088).jpg"; Crop=@(0.475,0.3123,0.35); Force=$true }
  @{ Dest="g700/wing.jpg"; Title="Gulfstream_Aerospace_G700_(c-n_87081,_A7-CHI)_2026-11-19_Andre_Gerwing_Collection_ID_032216.jpg"; Crop=@(0.18,0.3369,0.6); Force=$true }
  @{ Dest="g700/wingtip.jpg"; Title="Gulfstream_Aerospace_G700_(c-n_87081,_A7-CHI)_2026-11-19_Andre_Gerwing_Collection_ID_032216.jpg"; Crop=@(0.502,0.28354,0.25); Force=$true }
  @{ Dest="g700/gear.jpg"; Title="Gulfstream_Aerospace_G700_(c-n_87081,_A7-CHI)_2026-11-19_Andre_Gerwing_Collection_ID_032216.jpg"; Crop=@(0.3235,0.5595,0.243); Force=$true }
  @{ Dest="g700/vstab.jpg"; Title="Gulfstream_Aerospace_G700_(c-n_87081,_A7-CHI)_2026-11-19_Andre_Gerwing_Collection_ID_032216.jpg"; Crop=@(0.645,0.28236,0.35); Force=$true }
  @{ Dest="g700/hstab.jpg"; Title="Gulfstream_GVI-G700_G700_(N706GD,_cn_87006)_(10-20-2022).jpg"; Crop=@(0.65,0.29656,0.34); Force=$true }
  @{ Dest="g700/window-side.jpg"; Title="Gulfstream_GVI-G700_G700_(N706GD,_cn_87006)_(10-20-2022).jpg"; Crop=@(0.0615,0.40739,0.165); Force=$true }
  @{ Dest="global5500/overview.jpg"; Title="Bombardier_BD-700-1A11_Global_5500_(c-n_60109,_YL-VIK)_2026-08-14_Andre_Gerwing_Collection_ID_030797.jpg"; Crop=@(0.005,0.0823,0.99); Force=$true }
  @{ Dest="global5500/cockpit.jpg"; Title="Bombardier_BD-700-1A11_Global_5500_(c-n_60109,_YL-VIK)_2026-08-14_Andre_Gerwing_Collection_ID_030797.jpg"; Crop=@(0.72,0.4103,0.26); Force=$true }
  @{ Dest="global5500/window-front.jpg"; Title="Bombardier_BD-700-1A11_Global_5500_(c-n_60109,_YL-VIK)_2026-08-14_Andre_Gerwing_Collection_ID_030797.jpg"; Crop=@(0.82,0.45093,0.14); Force=$true }
  @{ Dest="global5500/fuselage.jpg"; Title="N880JV_20240204.jpg"; Crop=@(0.2,0.32748,0.48); Force=$true }
  @{ Dest="global5500/engine.jpg"; Title="N880JV_20240204.jpg"; Crop=@(0.582,0.46543,0.172); Force=$true }
  @{ Dest="global5500/wing.jpg"; Title="Bombardier_BD-700-1A11_Global_5500_(c-n_60109,_YL-VIK)_2026-08-14_Andre_Gerwing_Collection_ID_030797.jpg"; Crop=@(0.16,0.3206,0.52); Force=$true }
  @{ Dest="global5500/wingtip.jpg"; Title="Bombardier_BD-700-1A11_Global_5500_(c-n_60109,_YL-VIK)_2026-08-14_Andre_Gerwing_Collection_ID_030797.jpg"; Crop=@(0.2285,0.22207,0.225); Force=$true }
  @{ Dest="global5500/gear.jpg"; Title="Bombardier_BD-700-1A11_Global_5500_(c-n_60119,_OY-VVO)_2025-05-16_Andre_Gerwing_Collection_ID_023698.jpg"; Crop=@(0.409,0.5352,0.22); Force=$true }
  @{ Dest="global5500/vstab.jpg"; Title="Bombardier_BD-700-1A11_Global_5500_(c-n_60109,_YL-VIK)_2026-08-14_Andre_Gerwing_Collection_ID_030797.jpg"; Crop=@(0.025,0.26233,0.35); Force=$true }
  @{ Dest="global5500/hstab.jpg"; Title="Bombardier_BD-700-1A11_Global_5500_(c-n_60119,_OY-VVO)_2025-05-16_Andre_Gerwing_Collection_ID_023698.jpg"; Crop=@(0.685,0.20924,0.31); Force=$true }
  @{ Dest="global5500/window-side.jpg"; Title="N880JV_20240204.jpg"; Crop=@(0.175,0.47671,0.15); Force=$true }
  @{ Dest="global6500/overview.jpg"; Title="Bombardier_BD-700-1A10_Global_6500_(c-n_60148,_s-n_106148,_064)_2026-11-19_Andre_Gerwing_Collection_ID_032203.jpg"; Crop=@(0.005,0.0824,0.99); Force=$true }
  @{ Dest="global6500/cockpit.jpg"; Title="Bombardier_Global_6500_N650SS_FDK_MD2.jpg"; Crop=@(0.046,0.42098,0.266); Force=$true }
  @{ Dest="global6500/window-front.jpg"; Title="Bombardier_Global_6500_N650SS_FDK_MD2.jpg"; Crop=@(0.11,0.41547,0.14); Force=$true }
  @{ Dest="global6500/fuselage.jpg"; Title="Bombardier_Global_6500_‘CS-GLI’_(53695811492).jpg"; Crop=@(0.2,0.31592,0.46); Force=$true }
  @{ Dest="global6500/engine.jpg"; Title="Bombardier_Global_6500_N650SS_FDK_MD2.jpg"; Crop=@(0.517,0.44885,0.188); Force=$true }
  @{ Dest="global6500/wing.jpg"; Title="Bombardier_BD-700-1A10_Global_6500_(c-n_60148,_s-n_106148,_064)_2026-11-19_Andre_Gerwing_Collection_ID_032203.jpg"; Crop=@(0.26,0.27378,0.56); Force=$true }
  @{ Dest="global6500/wingtip.jpg"; Title="Bombardier_Global_6500_N650SS_FDK_MD2.jpg"; Crop=@(0.87,0.50022,0.13); Force=$true }
  @{ Dest="global6500/gear.jpg"; Title="106148_Bombardier_Global_6500_Swedish_AF_ARN_01.jpg"; Crop=@(0.4045,0.5732,0.265); Force=$true }
  @{ Dest="global6500/vstab.jpg"; Title="Bombardier_Global_6500_‘CS-GLI’_(53695811492).jpg"; Crop=@(0.615,0.29077,0.33); Force=$true }
  @{ Dest="global6500/hstab.jpg"; Title="Bombardier_BD-700-1A10_Global_6500_(c-n_60148,_s-n_106148,_064)_2026-11-19_Andre_Gerwing_Collection_ID_032203.jpg"; Crop=@(0.7,0.20189,0.28); Force=$true }
  @{ Dest="global6500/window-side.jpg"; Title="Bombardier_Global_6500_‘CS-GLI’_(53695811492).jpg"; Crop=@(0.0705,0.39401,0.173); Force=$true }
  @{ Dest="global7500/overview.jpg"; Title="Bombardier_BD-700-2A12_Global_7500_(c-n_70122,_T7-AAA7)_2026-04-06_Andre_Gerwing_Collection_ID_028218.jpg"; Crop=@(0.005,0.0824,0.99); Force=$true }
  @{ Dest="global7500/cockpit.jpg"; Title="Bombardier_BD-700-2A12_Global_7500_(c-n_70074,_N3TS)_2026-09-09_Andre_Gerwing_Collection_ID_031060.jpg"; Crop=@(0.11,0.24346,0.3); Force=$true }
  @{ Dest="global7500/window-front.jpg"; Title="Bombardier_BD-700-2A12_Global_7500_(c-n_70074,_N3TS)_2026-09-09_Andre_Gerwing_Collection_ID_031060.jpg"; Crop=@(0.175,0.26986,0.19); Force=$true }
  @{ Dest="global7500/fuselage.jpg"; Title="Bombardier_BD-700-2A12_Global_7500_(c-n_70208,_T-787)_2025-03-24_Andre_Gerwing_Collection_ID_023167_(cropped).jpg"; Crop=@(0.41,0.18605,0.48); Force=$true }
  @{ Dest="global7500/engine.jpg"; Title="Bombardier_BD-700-2A12_Global_7500_(c-n_70218,_C-GXNZ)_2026-10-19_Andre_Gerwing_Collection_ID_031779.jpg"; Crop=@(0.472,0.42222,0.246); Force=$true }
  @{ Dest="global7500/wing.jpg"; Title="Bombardier_BD-700-2A12_Global_7500_(c-n_70122,_T7-AAA7)_2026-04-06_Andre_Gerwing_Collection_ID_028218.jpg"; Crop=@(0.205,0.33331,0.49); Force=$true }
  @{ Dest="global7500/wingtip.jpg"; Title="Bombardier_BD-700-2A12_Global_7500_(c-n_70074,_N3TS)_2026-09-09_Andre_Gerwing_Collection_ID_031061.jpg"; Crop=@(0.529,0.1725,0.352); Force=$true }
  @{ Dest="global7500/gear.jpg"; Title="Bombardier_BD-700-2A12_Global_7500_(c-n_70074,_N3TS)_2026-09-09_Andre_Gerwing_Collection_ID_031060.jpg"; Crop=@(0.2205,0.51103,0.237); Force=$true }
  @{ Dest="global7500/vstab.jpg"; Title="Bombardier_BD-700-2A12_Global_7500_(c-n_70218,_C-GXNZ)_2026-10-19_Andre_Gerwing_Collection_ID_031779.jpg"; Crop=@(0.23,0.24813,0.36); Force=$true }
  @{ Dest="global7500/hstab.jpg"; Title="Bombardier_BD-700-2A12_Global_7500_(c-n_70122,_T7-AAA7)_2026-04-06_Andre_Gerwing_Collection_ID_028218.jpg"; Crop=@(0.015,0.23236,0.35); Force=$true }
  @{ Dest="global7500/window-side.jpg"; Title="Bombardier_BD-700-2A12_Global_7500_(c-n_70208,_T-787)_2025-03-24_Andre_Gerwing_Collection_ID_023167_(cropped).jpg"; Crop=@(0.835,0.39939,0.15); Force=$true }
  @{ Dest="cl650/overview.jpg"; Title="Bombardier_CL-600-2B16_-_Challenger_650_(c-n_6185,_CS-CLC)_2025-11-06_Andre_Gerwing_Collection_ID_027308.jpg"; Crop=@(0.005,0.08242,0.99); Force=$true }
  @{ Dest="cl650/cockpit.jpg"; Title="Bombardier_CL-600-2B16_-_Challenger_650_(c-n_6138,_CS-CLA)_2024-07-12_Andre_Gerwing_Collection_ID_020335.jpg"; Crop=@(0.55,0.3581,0.36); Force=$true }
  @{ Dest="cl650/window-front.jpg"; Title="Bombardier_CL-600-2B16_-_Challenger_650_(c-n_6138,_CS-CLA)_2024-07-12_Andre_Gerwing_Collection_ID_020335.jpg"; Crop=@(0.65,0.36717,0.22); Force=$true }
  @{ Dest="cl650/fuselage.jpg"; Title="Netjets_Bombardier_Challenger_650_N238QS_BWI_MD1.jpg"; Crop=@(0.135,0.26666,0.53); Force=$true }
  @{ Dest="cl650/engine.jpg"; Title="Bombardier_CL-600-2B16_-_Challenger_650_(c-n_6185,_CS-CLC)_2025-11-06_Andre_Gerwing_Collection_ID_027308.jpg"; Crop=@(0.245,0.36455,0.25); Force=$true }
  @{ Dest="cl650/wing.jpg"; Title="Netjets_Bombardier_Challenger_650_N238QS_BWI_MD1.jpg"; Crop=@(0.19,0.26175,0.56); Force=$true }
  @{ Dest="cl650/wingtip.jpg"; Title="Netjets_Bombardier_Challenger_650_N238QS_BWI_MD1.jpg"; Crop=@(0.491,0.25582,0.264); Force=$true }
  @{ Dest="cl650/gear.jpg"; Title="Netjets_Bombardier_Challenger_650_N238QS_BWI_MD1.jpg"; Crop=@(0.39,0.54075,0.24); Force=$true }
  @{ Dest="cl650/vstab.jpg"; Title="Netjets_Bombardier_Challenger_650_N238QS_BWI_MD1.jpg"; Crop=@(0.6,0.18119,0.38); Force=$true }
  @{ Dest="cl650/hstab.jpg"; Title="Bombardier_CL-600-2B16_-_Challenger_650_(c-n_6185,_CS-CLC)_2025-11-06_Andre_Gerwing_Collection_ID_027308.jpg"; Crop=@(0.035,0.24237,0.35); Force=$true }
  @{ Dest="cl650/window-side.jpg"; Title="Netjets_Bombardier_Challenger_650_N238QS_BWI_MD1.jpg"; Crop=@(0.1485,0.38503,0.169); Force=$true }
)

$windowByTitle = Get-CommonsImageInfo ($windowPhotos | ForEach-Object Title) 0

Add-Type -AssemblyName System.Drawing
foreach ($photo in $windowPhotos) {
  if ($Models.Count -and $photo.Dest.Split('/')[0] -notin $Models) { continue }
  $dest = Join-Path $root ("assets/reference/" + $photo.Dest)
  New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dest) | Out-Null
  if ((Test-Path $dest) -and -not $photo.Force) { continue }
  $info = $windowByTitle[$photo.Title]
  if (-not $info) { throw "Wikimedia Commons file not found: $($photo.Title)" }
  $raw = [System.IO.Path]::GetTempFileName()
  try {
    if ($SourceDirectory -and (Test-Path -LiteralPath (Join-Path $SourceDirectory $photo.Title))) {
      Copy-Item -LiteralPath (Join-Path $SourceDirectory $photo.Title) -Destination $raw
    } else { for ($attempt = 1; $attempt -le 4; $attempt++) {
      try { Invoke-WebRequest -Uri $info.thumburl -OutFile $raw -UserAgent "SKY-ARCHIVE/1.0 (reference photo downloader)"; break }
      catch { if ($attempt -eq 4) { throw }; Start-Sleep -Seconds (10 * $attempt) }
    } }
    $image = [System.Drawing.Image]::FromFile($raw)
    $crop = Get-ReferenceCrop $image.Width $image.Height $photo.Crop
    if ($crop.Width -lt 480) { Write-Warning "$($photo.Dest): only $($crop.Width) source pixels; choose a closer/higher-resolution photo." }
    $bitmap = [System.Drawing.Bitmap]::new($crop.OutWidth, $crop.OutHeight)
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    $graphics.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $graphics.DrawImage($image, [System.Drawing.Rectangle]::new(0, 0, $crop.OutWidth, $crop.OutHeight), [System.Drawing.Rectangle]::new($crop.X, $crop.Y, $crop.Width, $crop.Height), [System.Drawing.GraphicsUnit]::Pixel)
    $graphics.Dispose(); $image.Dispose()
    $bitmap.Save($dest, [System.Drawing.Imaging.ImageFormat]::Jpeg); $bitmap.Dispose()
  } finally { Remove-Item -LiteralPath $raw -Force -ErrorAction SilentlyContinue }
  if (!$SourceDirectory) { Start-Sleep -Seconds 6 }
}

Write-Host "Downloaded and checked $($photos.Count + $windowPhotos.Count) reference photos."
