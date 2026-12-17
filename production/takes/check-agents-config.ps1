$ErrorActionPreference = "Continue"
"--- .claude"
Get-ChildItem C:\Users\User02\.claude -Force -ErrorAction SilentlyContinue | Select-Object -First 10 Name, Length | Format-Table -AutoSize | Out-String
$f = "C:\Users\User02\.claude.json"
if (Test-Path $f) { "taille .claude.json : " + (Get-Item $f).Length }
$v = "C:\Users\User02\.vibe\config.toml"
if (Test-Path $v) { "--- .vibe/config.toml"; Get-Content $v | Select-Object -First 40 }
Get-ChildItem C:\Users\User02\.vibe -Force -ErrorAction SilentlyContinue | Select-Object -First 10 Name | Format-Table -AutoSize | Out-String
"--- mcp dans les fichiers de config"
Get-ChildItem C:\Users\User02\.claude,C:\Users\User02\.vibe -Recurse -Include *.json,*.toml -ErrorAction SilentlyContinue |
  Where-Object Length -lt 200000 |
  ForEach-Object { $c = Get-Content $_.FullName -Raw -ErrorAction SilentlyContinue; if ($c -match 'mcp') { $_.FullName } }
