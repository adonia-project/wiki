$baseDir = 'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken'

# Find and delete duplicate files
$hatoyamaFiles = Get-ChildItem -Path $baseDir -Filter '*Hatoyama*'
$konoeFiles = Get-ChildItem -Path $baseDir -Filter '*Konoe*'

Write-Host "Hatoyama files found: $($hatoyamaFiles.Count)"
foreach ($f in $hatoyamaFiles) {
    Write-Host "  $($f.Name) - $($f.Length) bytes"
}

Write-Host "Konoe files found: $($konoeFiles.Count)"
foreach ($f in $konoeFiles) {
    Write-Host "  $($f.Name) - $($f.Length) bytes"
}

# Delete the smaller files (duplicates without macron)
# The correct files are the larger ones (with macron in filename)
foreach ($f in $hatoyamaFiles) {
    if ($f.Length -lt 8050) {
        Remove-Item $f.FullName -Force
        Write-Host "Deleted smaller Hatoyama file: $($f.Name)"
    }
}

foreach ($f in $konoeFiles) {
    if ($f.Length -lt 8000) {
        Remove-Item $f.FullName -Force
        Write-Host "Deleted smaller Konoe file: $($f.Name)"
    }
}

Write-Host "Cleanup done!"
