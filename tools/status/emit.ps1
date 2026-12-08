param([Parameter(Position=0)][string]$Message = "", [ValidateSet('info','warn','error')][string]$Level = 'info', [string]$Source = 'pipeline')
# emit.ps1 "message" [-Level info|warn|error] [-Source name]  -> appends a line to status\events.jsonl (UTF-8, no BOM). Never throws.
try {
    $f = 'D:\Claude\Projects\Diary\status\events.jsonl'
    if ($env:DIARY_EVENTS) { $f = $env:DIARY_EVENTS }
    $now = Get-Date
    $o = [ordered]@{ ts = $now.ToString('yyyy-MM-ddTHH:mm:sszzz'); epoch = [int][DateTimeOffset]::new($now).ToUnixTimeSeconds(); level = $Level; source = $Source; msg = $Message }
    $line = ($o | ConvertTo-Json -Compress) + "`n"
    $fs = [IO.File]::Open($f, [IO.FileMode]::Append, [IO.FileAccess]::Write, [IO.FileShare]::ReadWrite)
    $b = (New-Object Text.UTF8Encoding($false)).GetBytes($line)
    $fs.Write($b, 0, $b.Length); $fs.Close()
} catch { }
