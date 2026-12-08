# start.ps1 [-Only server|collector]  - idempotent: starts the dashboard server and the collector detached/hidden if not already running.
param([ValidateSet('both','server','collector')][string]$Only = 'both')
$py  = 'D:\AI\envs\ditto\Scripts\pythonw.exe'
$dir = 'D:\Claude\Projects\Diary\tools\status'
$env:PYTHONUTF8 = '1'
if ($Only -ne 'collector') {
    $l = Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue
    if ($l) { "server: already listening on 8765 (pid $($l[0].OwningProcess))" }
    else { Start-Process -FilePath $py -ArgumentList @('-X','utf8',"$dir\serve.py") -WindowStyle Hidden; "server: started" }
}
if ($Only -ne 'server') {
    $pidf = "$dir\collector.pid"; $alive = $false
    if (Test-Path $pidf) {
        $cp = [int](Get-Content $pidf -ErrorAction SilentlyContinue | Select-Object -First 1)
        if ($cp -and (Get-Process -Id $cp -ErrorAction SilentlyContinue)) { $alive = $true; "collector: already running (pid $cp)" }
    }
    if (-not $alive) { Start-Process -FilePath $py -ArgumentList @('-X','utf8',"$dir\collect_status.py") -WindowStyle Hidden; "collector: started" }
}
