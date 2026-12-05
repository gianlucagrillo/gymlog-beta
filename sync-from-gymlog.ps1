# Copies the working copy of Gym log (..\gymlog) into this test version.
# Same index.html (it switches to test mode from the /gymlog-beta/ address); own manifest and service worker.
# Usage: .\sync-from-gymlog.ps1   then commit and push this repo.
$ErrorActionPreference = 'Stop'
$src = Join-Path $PSScriptRoot '..\gymlog'
$dst = $PSScriptRoot

Copy-Item (Join-Path $src 'index.html') $dst -Force
Copy-Item (Join-Path $src 'icon-192.png') $dst -Force
Copy-Item (Join-Path $src 'icon-512.png') $dst -Force
Copy-Item (Join-Path $src 'img') $dst -Recurse -Force

$m = Get-Content (Join-Path $src 'manifest.json') -Raw | ConvertFrom-Json
$m.name = 'Winter Arc TEST'
$m.short_name = 'WA test'
$m.description = 'Test version of Winter Arc'
$m | ConvertTo-Json -Depth 5 | Set-Content (Join-Path $dst 'manifest.json') -Encoding utf8

# own cache name, bumped at every sync so the open test app reloads
$old = Join-Path $dst 'service-worker.js'
$n = 0
if (Test-Path $old) { if ((Get-Content $old -Raw) -match "gymlog-beta-cache-v(\d+)") { $n = [int]$Matches[1] } }
$sw = Get-Content (Join-Path $src 'service-worker.js') -Raw
$sw = $sw -replace "gymlog-cache-v\d+", ('gymlog-beta-cache-v' + ($n + 1))
$sw = $sw.Replace("k.indexOf('gymlog-cache-') === 0", "k.indexOf('gymlog-beta-cache-') === 0")
[IO.File]::WriteAllText($old, $sw)
Write-Host ('Test version ready: gymlog-beta-cache-v' + ($n + 1))
