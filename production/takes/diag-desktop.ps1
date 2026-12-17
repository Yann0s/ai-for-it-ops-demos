# Diagnostic : qui ouvre la session du bureau et peut-elle lire le profil local ?
$out = "C:\Lab\diag-desktop.txt"
"whoami : " + (whoami) | Out-File -Encoding utf8 $out
"profil : " + $env:USERPROFILE | Out-File -Append -Encoding utf8 $out
"claude (profil courant) : " + (Test-Path (Join-Path $env:USERPROFILE ".local\bin\claude.exe")) | Out-File -Append -Encoding utf8 $out
