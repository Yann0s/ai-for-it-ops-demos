$ErrorActionPreference = "Continue"
"claude : " + ((Get-Command claude -ErrorAction SilentlyContinue).Source)
"vibe   : " + ((Get-Command vibe -ErrorAction SilentlyContinue).Source)
"npm    : " + ((Get-Command npm -ErrorAction SilentlyContinue).Source)
"node   : " + ((Get-Command node -ErrorAction SilentlyContinue).Source)
"5985 vers ICA : " + (Test-NetConnection 192.168.10.230 -Port 5985 -InformationLevel Quiet)
"5986 vers ICA : " + (Test-NetConnection 192.168.10.230 -Port 5986 -InformationLevel Quiet)
"5985 vers DC  : " + (Test-NetConnection 192.168.10.241 -Port 5985 -InformationLevel Quiet)
"--- dossiers utilisateur"
Get-ChildItem C:\Users\User02 -Directory -ErrorAction SilentlyContinue | Where-Object Name -match 'claude|vibe|agent' | ForEach-Object FullName
