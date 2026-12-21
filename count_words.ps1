$content = Get-Content 'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Honda Shigenori.mediawiki' -Raw
$words = ($content -split '\s+' | Where-Object { $_ -ne '' }).Count
Write-Output "Word count: $words"
Write-Output "Char count: $($content.Length)"
