$ErrorActionPreference = "Continue"
"=== .vibe/config.toml (lignes mcp/url)"
$v = "C:\Users\User02\.vibe\config.toml"
if (Test-Path $v) { Get-Content $v | Select-String -Pattern 'mcp|url|http|tool|server' | Select-Object -First 25 }
"=== .claude.json mcpServers"
$c = "C:\Users\User02\.claude.json"
if (Test-Path $c) {
  "taille : " + (Get-Item $c).Length
  $j = Get-Content $c -Raw | ConvertFrom-Json
  if ($j.mcpServers) { $j.mcpServers | ConvertTo-Json -Depth 4 }
  else { "pas de cle mcpServers a la racine" }
} else { ".claude.json absent" }
"=== fichiers .mcp.json de projet"
Get-ChildItem C:\Users\User02 -Recurse -Depth 2 -Filter "*.mcp.json" -ErrorAction SilentlyContinue | ForEach-Object FullName
