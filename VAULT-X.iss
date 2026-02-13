[Setup]
AppName=V.A.U.L.T-X Secure Vault
AppVersion=1.0
AppPublisher=Rohan Chettri
DefaultDirName={autopf}\VAULT-X
DefaultGroupName=VAULT-X
OutputDir=Output
OutputBaseFilename=VAULT-X-Installer
Compression=lzma
SolidCompression=yes
WizardStyle=modern
SetupIconFile=ASSETS\ICONS\vaultx.ico
LicenseFile=license.txt
UninstallDisplayIcon={app}\VAULT-X.exe

[Files]
Source: "dist\VAULT-X.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "ASSETS\*"; DestDir: "{app}\ASSETS"; Flags: recursesubdirs
Source: "VAULT\*"; DestDir: "{app}\VAULT"; Flags: recursesubdirs
Source: "HONEYPOT\*"; DestDir: "{app}\HONEYPOT"; Flags: recursesubdirs
Source: "ENCRYPTION\*"; DestDir: "{app}\ENCRYPTION"; Flags: recursesubdirs
Source: "auth\*"; DestDir: "{app}\auth"; Flags: recursesubdirs
Source: "config.py"; DestDir: "{app}"

[Icons]
Name: "{group}\VAULT-X"; Filename: "{app}\VAULT-X.exe"
Name: "{group}\Uninstall VAULT-X"; Filename: "{uninstallexe}"

[Run]
Filename: "{app}\VAULT-X.exe"; Description: "Launch VAULT-X"; Flags: nowait postinstall skipifsilent
