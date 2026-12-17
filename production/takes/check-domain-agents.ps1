$ErrorActionPreference = "Continue"
$base = Join-Path $env:USERPROFILE ".local\bin"
"profil : $env:USERPROFILE"
"dossier : $base"
foreach ($n in @("claude", "vibe", "agy")) {
    $p = Join-Path $base "$n.exe"
    $existe = Test-Path $p
    "--- $n : $existe ($p)"
    if ($existe) {
        (Get-Item $p).Length
        & $p --version 2>&1 | Select-Object -First 3
    }
}
"--- config des agents"
Get-ChildItem $env:USERPROFILE -Force -Directory -ErrorAction SilentlyContinue |
  Where-Object { $_.Name -match '^\.(claude|vibe|agy|cursor|antigravity)' } | ForEach-Object Name
