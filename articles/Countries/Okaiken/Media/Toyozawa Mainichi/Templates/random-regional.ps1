# random-regional.ps1 - Generate random regional brief locations
param(
    [int]$Count = 10,
    [string]$CsvPath = "C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\02_MUNI FINAL CSV AREA\AllCities_Consolidated.csv",
    [string]$ExcludeFile = "B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Media\Toyozawa Mainichi\Templates\used-cities.txt"
)

$csv = Import-Csv $CsvPath
$weighted = $csv | Where-Object { [int]$_.Population -gt 20000 }

$excluded = @()
if (Test-Path $ExcludeFile) {
    $excluded = Get-Content $ExcludeFile -ErrorAction SilentlyContinue
}

$candidates = @()
foreach ($row in $weighted) {
    $key = $row.PrefectureName + "/" + $row.CityName
    if ($excluded -notcontains $key) {
        $candidates += $row
    }
}

$industrial = @("Tokuyama Prefecture", "Kurosaki Prefecture", "Hirogawa Prefecture", "Seto Prefecture", "Sakai Prefecture", "Kofu Prefecture")

$indCandidates = @()
foreach ($row in $candidates) {
    if ($industrial -contains $row.PrefectureName) {
        $indCandidates += $row
    }
}

$results = @()
$usedKeys = @{}

# Pick 3 industrial
if ($indCandidates.Count -ge 3) {
    $picked = $indCandidates | Get-Random -Count 3
} else {
    $picked = $indCandidates
}
foreach ($item in $picked) {
    $results += $item
    $key = $item.PrefectureName + "/" + $item.CityName
    $usedKeys[$key] = $true
}

# Pick remaining with prefecture diversity
$remaining = $Count - $results.Count
$otherCandidates = @()
foreach ($row in $candidates) {
    $key = $row.PrefectureName + "/" + $row.CityName
    if (-not $usedKeys.ContainsKey($key)) {
        $otherCandidates += $row
    }
}

$otherPicked = $otherCandidates | Get-Random -Count $remaining
foreach ($item in $otherPicked) {
    $results += $item
}

# Output
Write-Output "REGIONAL_LOCATIONS"
foreach ($item in $results) {
    $line = ";" + $item.PrefectureName + " / " + $item.CityName
    Write-Output $line
}

# Update exclude file
$allUsed = @()
foreach ($item in $results) {
    $allUsed += $item.PrefectureName + "/" + $item.CityName
}
if (Test-Path $ExcludeFile) {
    $existing = Get-Content $ExcludeFile -ErrorAction SilentlyContinue
    $combined = $existing + $allUsed
    $combined | Select-Object -Last 70 | Set-Content $ExcludeFile -Encoding UTF8
} else {
    $allUsed | Set-Content $ExcludeFile -Encoding UTF8
}
