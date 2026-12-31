#define AppVersion "0.1.0"
[Setup]
AppId={{9D1EAA56-124C-46A7-93F1-79C2C69D056B}
AppName=GeoToolkit Planimétrico
AppVersion={#AppVersion}
AppPublisher=GeoToolkit
DefaultDirName={autopf}\GeoToolkit Planimetrico
DefaultGroupName=GeoToolkit Planimétrico
OutputDir={#OutputDir}
OutputBaseFilename=GeoToolkit_Planimetrico_Setup_0.1.0
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
UninstallDisplayIcon={app}\GeoToolkit.exe
[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
[Tasks]
Name: "desktopicon"; Description: "Criar atalho na área de trabalho"; Flags: unchecked
[Files]
Source: "{#DistDir}\GeoToolkit\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\GeoToolkit Planimétrico"; Filename: "{app}\GeoToolkit.exe"
Name: "{autodesktop}\GeoToolkit Planimétrico"; Filename: "{app}\GeoToolkit.exe"; Tasks: desktopicon
[Run]
Filename: "{app}\GeoToolkit.exe"; Description: "Abrir GeoToolkit Planimétrico"; Flags: nowait postinstall skipifsilent
