# stop.ps1 [-Restart]  - stops ONLY the dashboard server (listener on 8765) and the collector (pid file). Touches nothing else.
param([switch]$Restart)
$dir = 'D:\Claude\Projects\Diary\tools\status'
$l = Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue
foreach ($c in $l) {
    $p = Get-CimInstance Win32_Process -Filter "ProcessId=$($c.OwningProcess)"
    if ($p -and $p.CommandLine -match 'serve\.py') { Stop-Process -Id $p.ProcessId -Force; "server stopped (pid $($p.ProcessId))" }
    else { "port 8765 is held by something that is not serve.py - left alone" }
}
$pidf = "$dir\collector.pid"
if (Test-Path $pidf) {
    $cp = [int](Get-Content $pidf | Select-Object -First 1)
    $p = Get-CimInstance Win32_Process -Filter "ProcessId=$cp" -ErrorAction SilentlyContinue
    if ($p -and $p.CommandLine -match 'collect_status\.py') { Stop-Process -Id $cp -Force; "collector stopped (pid $cp)" } else { "collector not running" }
    Remove-Item $pidf -ErrorAction SilentlyContinue
}
if ($Restart) { Start-Sleep -Seconds 2; & "$dir\start.ps1" }
