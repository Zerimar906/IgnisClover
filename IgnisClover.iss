[Setup]
AppId={{8E9A4B12-7F3C-4D21-9A6E-1B5C8D4E2F90}
AppName=IgnisClover
AppVersion=12.0.0
AppPublisher=Zerimar_906
DefaultDirName={autopf}\IgnisClover
DefaultGroupName=IgnisClover
AllowNoIcons=yes
OutputDir=installer
OutputBaseFilename=IgnisClover_Setup
SetupIconFile=assets\clover.ico
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "dist\IgnisClover\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\IgnisClover"; Filename: "{app}\IgnisClover.exe"
Name: "{autodesktop}\IgnisClover"; Filename: "{app}\IgnisClover.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\IgnisClover.exe"; Description: "{cm:LaunchProgram,IgnisClover}"; Flags: nowait postinstall skipifsilent

; Nota: Los servidores y mundos en {userappdata}\IgnisCloverHost se conservan intactos al desinstalar o actualizar.

