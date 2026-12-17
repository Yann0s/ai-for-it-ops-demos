# Prise A — Claude Code interroge la PKI via le MCP windows.
#
# Piege du lab : il y a DEUX comptes user02 sur cli-02.
#   - cli-02\user02  (local)  -> profil C:\Users\User02   : claude.exe et vibe.exe y sont installes
#   - aiitops\user02 (domaine)-> profil C:\Users\user02.AIITOPS : c'est lui qui ouvre la session du bureau
# Lancer depuis le bureau = compte domaine = pas d'acces au profil local (« Acces refuse »),
# et lancer via SSH = session 0, donc aucune fenetre. Choisir un seul compte avant de tourner.
Set-Location C:\Lab
$exe = Join-Path $env:USERPROFILE ".local\bin\claude.exe"
if (-not (Test-Path $exe)) {
    Write-Host "claude.exe introuvable dans $env:USERPROFILE" -ForegroundColor Red
    exit 1
}
$prompt = "Interroge l'autorite de certification du lab via le serveur MCP windows : donne son nom et son type, son certificat, la liste des modeles, puis les certificats deja delivres. Ne modifie rien."
& $exe $prompt
