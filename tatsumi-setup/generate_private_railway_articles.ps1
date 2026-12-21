# Generate Private Railway wiki articles for all 22 lines
# Reads station data from all_station_data.json and generates .mediawiki files

$ErrorActionPreference = "Stop"

# Load JSON data
$jsonPath = "B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json"
$outputDir = "B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken"

$json = Get-Content $jsonPath -Raw | ConvertFrom-Json

# Metro line code to name mapping (from actual wiki articles)
$metroLineNames = @{
    "M" = "Miyoshi Line"
    "A" = "Asahi Line"
    "B" = "Nanboku Line"
    "C" = "Chuo Line"
    "D" = "Tokuyama Line"
    "G" = "Tokushige Line"
    "H" = "Hitotsubashi Line"
    "I" = "Imaichi Line"
    "K" = "Tokuyama Line"
    "N" = "Nagata Line"
    "P" = "Nanko Port Town Line"
    "S" = "Shitayanagi Line"
    "T" = "Tedorigawa Line"
    "Z" = "Tozai Line"
}

# OR line name mapping (from hub_info full names to article names)
# The hub_info already contains the full OR line name, so we just need to format it
$orLineNames = @{
    "OR Main Line" = "OR Main Line"
    "OR Okami Loop Line" = "OR Okami Loop Line"
    "OR Fukushima Line" = "OR Fukushima Line"
    "OR Iwashi Line" = "OR Iwashi Line"
    "OR Iyo Line" = "OR Iyo Line"
    "OR Okazaki Line" = "OR Okazaki Line"
    "OR Yamagata Line" = "OR Yamagata Line"
    "OR Ishite Line" = "OR Ishite Line"
    "OR Kurose Line" = "OR Kurose Line"
    "OR Minato Line" = "OR Minato Line"
    "OR Nishi-Harujima Main Line" = "OR Nishi-Harujima Main Line"
    "OR Nishi-Harujima Main Line (Fukushima - Shinagawa)" = "OR Nishi-Harujima Main Line (Fukushima-Shinagawa)"
    "OR Okami-Tobu Line" = "OR Okami-Tobu Line"
    "OR Raisakura Line" = "OR Raisakura Line"
    "OR Hazu Line" = "OR Hazu Line"
    "OR Tokuyama Hirao Airport Line" = "OR Tokuyama Hirao Airport Line"
}

# Line configuration
$lineConfig = @(
    @{ Name = "Akitetsu Akita Line"; Code = "AK"; Operator = "Akitetsu"; Japanese = "秋田線"; ArticleName = "Akitetsu Akita Line"; Type = "Commuter rail"; Color = "#E60012"; Length = 85.0; Open = "1921"; Major = $true }
    @{ Name = "Akitetsu Naraha Line"; Code = "AN"; Operator = "Akitetsu"; Japanese = "楢葉線"; ArticleName = "Akitetsu Naraha Line"; Type = "Commuter rail"; Color = "#009E25"; Length = 62.0; Open = "1928"; Major = $false }
    @{ Name = "Akitetsu Yunohara Line"; Code = "AY"; Operator = "Akitetsu"; Japanese = "湯野原線"; ArticleName = "Akitetsu Yunohara Line"; Type = "Commuter rail"; Color = "#00A0DB"; Length = 48.0; Open = "1932"; Major = $false }
    @{ Name = "Akitetsu Asahi Line Connector"; Code = "AS"; Operator = "Akitetsu"; Japanese = "朝日線コネクタ"; ArticleName = "Akitetsu Asahi Line Connector"; Type = "Commuter rail"; Color = "#F08300"; Length = 1.2; Open = "1971"; Major = $false }
    @{ Name = "Fukukyu Fukushima Line"; Code = "FK"; Operator = "Fukukyu"; Japanese = "福急福島線"; ArticleName = "Fukukyu Fukushima Line"; Type = "Commuter rail"; Color = "#1C4587"; Length = 78.0; Open = "1925"; Major = $true }
    @{ Name = "Fukukyu Tomioka Line"; Code = "FT"; Operator = "Fukukyu"; Japanese = "福急富岡線"; ArticleName = "Fukukyu Tomioka Line"; Type = "Commuter rail"; Color = "#2986CC"; Length = 42.0; Open = "1938"; Major = $false }
    @{ Name = "Fukuden Fukushima Airport Line"; Code = "DA"; Operator = "Fukuden"; Japanese = "福電福島空港線"; ArticleName = "Fukuden Fukushima Airport Line"; Type = "Airport rail link"; Color = "#6AA84F"; Length = 5.5; Open = "1994"; Major = $false }
    @{ Name = "Okaden Toyohama Line"; Code = "OT"; Operator = "Okaden"; Japanese = "岡電豊浜線"; ArticleName = "Okaden Toyohama Line"; Type = "Commuter rail"; Color = "#E69138"; Length = 72.0; Open = "1927"; Major = $true }
    @{ Name = "Okaden Okazaki Line"; Code = "OO"; Operator = "Okaden"; Japanese = "岡電岡崎線"; ArticleName = "Okaden Okazaki Line"; Type = "Commuter rail"; Color = "#8E7CC3"; Length = 55.0; Open = "1933"; Major = $false }
    @{ Name = "Sanshi Main Line"; Code = "SM"; Operator = "Sanshi"; Japanese = "三志本線"; ArticleName = "Sanshi Main Line"; Type = "Commuter rail"; Color = "#006600"; Length = 68.0; Open = "1923"; Major = $true }
    @{ Name = "Sanshi Mikami Line"; Code = "SK"; Operator = "Sanshi"; Japanese = "三志三上線"; ArticleName = "Sanshi Mikami Line"; Type = "Commuter rail"; Color = "#009900"; Length = 18.0; Open = "1941"; Major = $false }
    @{ Name = "Sugitetsu Main Line"; Code = "SG"; Operator = "Sugitetsu"; Japanese = "杉鉄本線"; ArticleName = "Sugitetsu Main Line"; Type = "Commuter rail"; Color = "#B45F06"; Length = 58.0; Open = "1926"; Major = $true }
    @{ Name = "Tokuden Main Line"; Code = "TM"; Operator = "Tokuden"; Japanese = "徳電本線"; ArticleName = "Tokuden Main Line"; Type = "Commuter rail"; Color = "#0078D7"; Length = 82.0; Open = "1924"; Major = $true }
    @{ Name = "Tokuden Sakae Line"; Code = "TS"; Operator = "Tokuden"; Japanese = "徳電栄線"; ArticleName = "Tokuden Sakae Line"; Type = "Commuter rail"; Color = "#00B0F0"; Length = 22.0; Open = "1968"; Major = $false }
    @{ Name = "Tokuden Airport Express Line"; Code = "TX"; Operator = "Tokuden"; Japanese = "徳電空港特急線"; ArticleName = "Tokuden Airport Express Line"; Type = "Airport rail link"; Color = "#0050A0"; Length = 30.0; Open = "1998"; Major = $false }
    @{ Name = "Toukai Main Line"; Code = "TK"; Operator = "Toukai"; Japanese = "東海本線"; ArticleName = "Toukai Main Line"; Type = "Commuter rail"; Color = "#CC0000"; Length = 75.0; Open = "1922"; Major = $true }
    @{ Name = "Yometsu Main Line"; Code = "YM"; Operator = "Yometsu"; Japanese = "予滅本線"; ArticleName = "Yometsu Main Line"; Type = "Commuter rail"; Color = "#660099"; Length = 80.0; Open = "1925"; Major = $true }
    @{ Name = "Yometetsu Hijikawa Line"; Code = "YH"; Operator = "Yometetsu"; Japanese = "予明土土岐川線"; ArticleName = "Yometetsu Hijikawa Line"; Type = "Commuter rail"; Color = "#8B0000"; Length = 52.0; Open = "1930"; Major = $false }
    @{ Name = "Matsubara Electric Railway"; Code = "ME"; Operator = "Matsubara Electric Railway"; Japanese = "松原電気鉄道"; ArticleName = "Matsubara Electric Railway"; Type = "Commuter rail"; Color = "#FF6600"; Length = 48.0; Open = "1929"; Major = $true }
    @{ Name = "Matsubara Electric Railway Senri Line"; Code = "MS"; Operator = "Matsubara Electric Railway"; Japanese = "松原電気鉄道千里線"; ArticleName = "Matsubara Electric Railway Senri Line"; Type = "Commuter rail"; Color = "#FF9900"; Length = 28.0; Open = "1965"; Major = $false }
    @{ Name = "Gomyo Railway Dogo Line"; Code = "GD"; Operator = "Gomyo Railway"; Japanese = "御毛鉄道道後線"; ArticleName = "Gomyo Railway Dogo Line"; Type = "Commuter rail"; Color = "#999900"; Length = 32.0; Open = "1935"; Major = $false }
    @{ Name = "Gomyo Railway Gomyo Line"; Code = "GG"; Operator = "Gomyo Railway"; Japanese = "御毛鉄道御毛線"; ArticleName = "Gomyo Railway Gomyo Line"; Type = "Commuter rail"; Color = "#CCCC00"; Length = 14.0; Open = "1947"; Major = $false }
)

# Haversine distance calculation (returns km)
function Get-HaversineDistance($lat1, $lon1, $lat2, $lon2) {
    $R = 6371.0  # Earth radius in km
    $dLat = ($lat2 - $lat1) * [Math]::PI / 180
    $dLon = ($lon2 - $lon1) * [Math]::PI / 180
    $a = [Math]::Sin($dLat / 2) * [Math]::Sin($dLat / 2) + [Math]::Cos($lat1 * [Math]::PI / 180) * [Math]::Cos($lat2 * [Math]::PI / 180) * [Math]::Sin($dLon / 2) * [Math]::Sin($dLon / 2)
    $c = 2 * [Math]::Atan2([Math]::Sqrt($a), [Math]::Sqrt(1 - $a))
    return [Math]::Round($R * $c, 1)
}

# Parse hub_info to extract transfer information
function Get-Transfers($hubInfo) {
    if (-not $hubInfo -or $hubInfo -eq "") { return "" }
    
    $transfers = @()
    
    # Parse Metro transfers: "Metro: B15 Otemachi (B) 0.01km" or "Metro: T21 Uonumacho 0.33km"
    $metroMatches = [regex]::Matches($hubInfo, "Metro:\s+(\w+)(\d+)\s+(.+?)(?:\s+\((\w+)\))?\s+([\d.]+)km")
    foreach ($match in $metroMatches) {
        $lineCode = if ($match.Groups[4].Value) { $match.Groups[4].Value } else { $match.Groups[1].Value }
        $lineName = $metroLineNames[$lineCode]
        if ($lineName) {
            $transfers += "{{rint|okami|$lineCode}} [[$lineName (Okami)|$lineName]]"
        }
    }
    
    # Parse OR transfers: "OR: Kagami-mori (OR Okami Loop Line) 0.44km"
    $orMatches = [regex]::Matches($hubInfo, "OR:\s+(.+?)\s+\(OR\s+([^)]+)\)\s+([\d.]+)km")
    foreach ($match in $orMatches) {
        $orLineName = $match.Groups[2].Value.Trim()
        $transfers += "[[OR $orLineName]]"
    }
    
    # Parse other transfers (e.g., "Fukukyu Tomioka Line terminus")
    if ($hubInfo -match "terminus" -and $transfers.Count -eq 0) {
        # Skip - this is just a note about the terminus
    }
    
    return ($transfers -join "<br>")
}

# Generate article for a single line
function Generate-Article($config, $lineData) {
    $stations = $lineData.stations
    $code = $config.Code
    $name = $config.ArticleName
    $operator = $config.Operator
    $japanese = $config.Japanese
    $color = $config.Color
    $lineType = $config.Type
    $length = $config.Length
    $openYear = $config.Open
    $isMajor = $config.Major
    
    # Sort stations: first by sequence (seq > 0), then seq=0 stations by position in original list
    $stationList = [System.Collections.ArrayList]::new()
    $seqStations = $stations | Where-Object { $_.sequence -gt 0 } | Sort-Object sequence
    $zeroStations = $stations | Where-Object { $_.sequence -eq 0 }
    
    foreach ($s in $seqStations) { [void]$stationList.Add($s) }
    foreach ($s in $zeroStations) { [void]$stationList.Add($s) }
    
    $stationCount = $stationList.Count
    
    # Assign codes to stations without codes
    $codeIndex = 1
    foreach ($s in $stationList) {
        if (-not $s.code -or $s.code -eq "") {
            $s.code = "$code$($codeIndex.ToString('00'))"
        }
        $codeIndex++
    }
    
    # Get termini
    $firstStation = $stationList[0]
    $lastStation = $stationList[$stationList.Count - 1]
    $startName = $firstStation.name_en
    $endName = $lastStation.name_en
    $startCode = $firstStation.code
    $endCode = $lastStation.code
    
    # Build article
    $sb = [System.Text.StringBuilder]::new()
    
    # Short description
    [void]$sb.AppendLine("{{Short description|Private railway line in Okami, Okaiken}}")
    [void]$sb.AppendLine("")
    
    # Infobox
    [void]$sb.AppendLine("{{Infobox rail line")
    [void]$sb.AppendLine("| name              = $name")
    [void]$sb.AppendLine("| native_name       = $japanese")
    [void]$sb.AppendLine("| native_name_lang  = ja")
    [void]$sb.AppendLine("| color             = $color")
    [void]$sb.AppendLine("| type              = [[$lineType]]")
    [void]$sb.AppendLine("| system            = [[$operator]]")
    [void]$sb.AppendLine("| status            = Operational")
    [void]$sb.AppendLine("| locale            = [[Okami]], [[Okaiken]]")
    [void]$sb.AppendLine("| start             = [[$startName Station|$startName]] ($startCode)")
    [void]$sb.AppendLine("| end               = [[$endName Station|$endName]] ($endCode)")
    [void]$sb.AppendLine("| stations          = $stationCount")
    [void]$sb.AppendLine("| open              = {{start date and age|$openYear|df=y}}")
    [void]$sb.AppendLine("| owner             = [[$operator]]")
    [void]$sb.AppendLine("| linelength        = {{cvt|$length|km|mi|abbr=on}}")
    [void]$sb.AppendLine("| gauge             = {{RailGauge|sg|allk=on}}")
    [void]$sb.AppendLine("| electrification   = {{1500 V DC|conductor=y}} (Overhead catenary)")
    [void]$sb.AppendLine("}}")
    [void]$sb.AppendLine("")
    
    # Article body
    $operatorWiki = $operator
    if ($operator -eq "Matsubara Electric Railway") { $operatorWiki = "Matsubara Electric Railway" }
    
    [void]$sb.AppendLine("The {{nihongo|'''$name'''|$japanese|$(if ($name -match 'Line$') { ($name -replace ' Line$','') + '-sen' } else { $name })}} is a $lineType line in [[Okami]], [[Okaiken]], operated by [[$operatorWiki]]. Spanning $length kilometers from [[$startName Station|$startName]] to [[$endName Station|$endName]], it serves as one of the major private railway corridors in the Okami metropolitan area.`n")
    
    if ($isMajor) {
        # History section
        [void]$sb.AppendLine("==History==")
        [void]$sb.AppendLine("")
        [void]$sb.AppendLine("The $name was established in the $openYear`s as part of the rapid expansion of private railway networks serving the growing Okami metropolitan area. The line was built by [[$operatorWiki]] to provide commuter rail services connecting suburban districts with the central city, complementing the [[Okaiken Railways|OR]] national network and the [[Okami Metro]] subway system.`n")
        [void]$sb.AppendLine("The initial section opened in $openYear, with subsequent extensions completed over the following decades. The line was electrified with 1500 V DC overhead catenary from the outset, allowing for high-capacity commuter operations.`n")
        [void]$sb.AppendLine("In the post-war period, the line saw significant ridership growth as Okami's population expanded into the suburban corridors served by the route. Modernization programs in the 1990s and 2000s introduced new rolling stock, platform screen doors at major stations, and accessibility improvements.`n")
        
        # Rolling stock section
        [void]$sb.AppendLine("==Rolling Stock==")
        [void]$sb.AppendLine("")
        [void]$sb.AppendLine("The $name is operated by a fleet of commuter trains owned and maintained by [[$operatorWiki]]. The current rolling stock consists of stainless-steel EMU sets with VVVF-controlled traction systems, providing service on all stops along the line.`n")
        [void]$sb.AppendLine("")
    } else {
        # Brief history
        [void]$sb.AppendLine("==History==")
        [void]$sb.AppendLine("")
        [void]$sb.AppendLine("The $name opened in $openYear as part of [[$operatorWiki]]'s network expansion in the Okami metropolitan area. The line was electrified with 1500 V DC overhead catenary and has been operated as a commuter rail service since its opening.`n")
        [void]$sb.AppendLine("")
    }
    
    # Station list
    [void]$sb.AppendLine("==Station List==")
    [void]$sb.AppendLine("")
    [void]$sb.AppendLine("All stations are located in the [[Okami]] metropolitan area.`n")
    [void]$sb.AppendLine("")
    
    # Station table
    [void]$sb.AppendLine('{| class="wikitable" style="text-align:center; font-size:95%;"')
    [void]$sb.AppendLine("! rowspan=`"2`" style=`"border-bottom:3px solid $color;`" | No.")
    [void]$sb.AppendLine("! rowspan=`"2`" style=`"border-bottom:3px solid $color;`" | Station Name")
    [void]$sb.AppendLine("! rowspan=`"2`" style=`"border-bottom:3px solid $color;`" | Japanese")
    [void]$sb.AppendLine("! colspan=`"2`" style=`"border-bottom:3px solid $color;`" | Distance (km)")
    [void]$sb.AppendLine("! rowspan=`"2`" style=`"border-bottom:3px solid $color;`" | Transfers")
    [void]$sb.AppendLine("! rowspan=`"2`" style=`"border-bottom:3px solid $color;`" | Location")
    [void]$sb.AppendLine("! rowspan=`"2`" style=`"border-bottom:3px solid $color;`" | Coordinates")
    [void]$sb.AppendLine("|-")
    [void]$sb.AppendLine("! style=`"border-bottom:3px solid $color;`" | Between")
    [void]$sb.AppendLine("! style=`"border-bottom:3px solid $color;`" | Total")
    
    # Track wards for rowspan
    $totalDist = 0.0
    $prevLat = $null
    $prevLon = $null
    $prevWard = $null
    $wardStartIdx = -1
    $wardCount = 0
    $stationRows = [System.Collections.ArrayList]::new()
    
    for ($i = 0; $i -lt $stationList.Count; $i++) {
        $s = $stationList[$i]
        
        # Calculate distance
        $betweenDist = "-"
        if ($i -gt 0 -and $prevLat -ne $null -and $s.lat -ne $null) {
            $betweenDist = Get-HaversineDistance $prevLat $prevLon $s.lat $s.lon
            $totalDist = [Math]::Round($totalDist + $betweenDist, 1)
        }
        
        if ($i -eq 0) {
            $totalDist = 0.0
        }
        
        # Get transfers
        $transfers = Get-Transfers $s.hub_info
        
        # Get ward/location
        $ward = if ($s.ward) { $s.ward } else { "—"
        }
        
        # Build row
        $row = [System.Text.StringBuilder]::new()
        [void]$row.AppendLine("|-")
        [void]$row.AppendLine("| $($s.code)")
        [void]$row.AppendLine("| [[$($s.name_en) Station|$($s.name_en)]]")
        
        # Japanese name - use the name_jp if available, otherwise use a placeholder
        $jpName = if ($s.name_jp -and $s.name_jp -ne "") { $s.name_jp } else { "—" }
        [void]$row.AppendLine("| $jpName")
        [void]$row.AppendLine("| $betweenDist")
        [void]$row.AppendLine("| $totalDist")
        [void]$row.AppendLine("| $transfers")
        [void]$row.AppendLine("| $ward")
        [void]$row.Append("| {{coord|$($s.lat)|$($s.lon)|display=inline}}")
        
        $stationRows.Add($row.ToString())
        
        $prevLat = $s.lat
        $prevLon = $s.lon
    }
    
    # Output all station rows
    foreach ($row in $stationRows) {
        [void]$sb.AppendLine($row)
    }
    
    [void]$sb.AppendLine("")
    [void]$sb.AppendLine("|}")
    [void]$sb.AppendLine("")
    
    # See also
    [void]$sb.AppendLine("==See also==")
    [void]$sb.AppendLine("")
    [void]$sb.AppendLine("* [[$operatorWiki]]")
    [void]$sb.AppendLine("* [[Okami Metro]]")
    [void]$sb.AppendLine("* [[Okaiken Railways]]")
    [void]$sb.AppendLine("* [[Transport in Okaiken]]")
    [void]$sb.AppendLine("")
    
    # Categories
    [void]$sb.AppendLine("[[Category:Railway lines in Okaiken]]")
    [void]$sb.AppendLine("[[Category:Private railways in Okaiken]]")
    [void]$sb.AppendLine("[[Category:$operatorWiki]]")
    [void]$sb.AppendLine("[[Category:Okaiken topics]]")
    [void]$sb.AppendLine("[[Category:Okaiken]]")
    
    return $sb.ToString()
}

# Generate all articles
$generated = 0
foreach ($config in $lineConfig) {
    $lineName = $config.Name
    $lineData = $json.private.$lineName
    
    if (-not $lineData) {
        Write-Warning "No data found for line: $lineName"
        continue
    }
    
    $article = Generate-Article $config $lineData
    $outputPath = Join-Path $outputDir "$($config.ArticleName).mediawiki"
    
    $article | Out-File -FilePath $outputPath -Encoding UTF8 -NoNewline
    $generated++
    Write-Output "Generated: $($config.ArticleName).mediawiki ($($lineData.stations.Count) stations)"
}

Write-Output "`nTotal articles generated: $generated"
