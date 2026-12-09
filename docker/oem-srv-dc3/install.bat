@echo off
REM =========================================================
REM Post-install pour SRV-DC3 (Windows Server 2022)
REM Serveur NEUF destine a la demo MCP : reseau et acces uniquement.
REM PAS de renommage ni de promotion ici : win_rename_computer et
REM win_promote_to_dc font ce travail a l'episode, pilotes par l'agent.
REM =========================================================

echo [install.bat] Demarrage de la configuration post-install...

REM -- Config IP statique + DNS vers le premier controleur --
echo [install.bat] Configuration reseau statique...
netsh interface ip set address "Ethernet" static 192.168.10.253 255.255.255.0 192.168.10.254
netsh interface ip set dns "Ethernet" static 192.168.10.241 primary

REM -- WinRM (PowerShell Remoting) --
echo [install.bat] Activation de WinRM...
powershell -Command "Enable-PSRemoting -Force" >nul 2>&1
powershell -Command "Set-Item WSMan:\localhost\Client\TrustedHosts -Value '*' -Force" >nul 2>&1
netsh advfirewall firewall add rule name="WinRM HTTP" protocol=TCP dir=in localport=5985 action=allow
netsh advfirewall firewall add rule name="WinRM HTTPS" protocol=TCP dir=in localport=5986 action=allow

REM -- OpenSSH Server --
echo [install.bat] Installation de OpenSSH Server...
powershell -Command "Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0" >nul 2>&1
powershell -Command "Start-Service sshd" >nul 2>&1
powershell -Command "Set-Service -Name sshd -StartupType 'Automatic'" >nul 2>&1
netsh advfirewall firewall add rule name="OpenSSH" protocol=TCP dir=in localport=22 action=allow

REM -- RDP --
echo [install.bat] Activation du Bureau a distance...
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Terminal Server" /v fDenyTSConnections /t REG_DWORD /d 0 /f
netsh advfirewall firewall set rule group="Remote Desktop" new enable=Yes
netsh advfirewall firewall add rule name="RDP" protocol=TCP dir=in localport=3389 action=allow

REM -- Ping (ICMP) --
echo [install.bat] Autorisation ICMP (ping)...
netsh advfirewall firewall add rule name="ICMP Allow" protocol=icmpv4:8,any dir=in action=allow

REM -- PowerShell ExecutionPolicy --
powershell -Command "Set-ExecutionPolicy RemoteSigned -Scope LocalMachine -Force" >nul 2>&1

REM -- Desactiver l'UAC (lab, pas prod) --
echo [install.bat] Desactivation UAC pour le lab...
reg add "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System" /v EnableLUA /t REG_DWORD /d 0 /f

echo [install.bat] Configuration terminee. Redemarrage...
shutdown /r /t 10 /c "install.bat: redemarrage post-configuration"
