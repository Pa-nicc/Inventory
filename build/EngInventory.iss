[Setup]
AppId={{358012EC-2C32-4CCC-839A-8C6D635BDAB5}
AppName=Engineering Equipment Inventory
AppVersion=1.0.1
DefaultDirName={autopf}\EngInventory
DefaultGroupName=EngInventory
OutputDir=..\installer
OutputBaseFilename=EngInventory_Setup_1.0.1
Compression=lzma
SolidCompression=yes
PrivilegesRequired=admin
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayIcon={app}\EngInventory.exe

[Tasks]
Name: "desktopicon"; Description: "Create a desktop icon"; Flags: unchecked

[Files]
Source: "..\dist\EngInventory\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{group}\Engineering Inventory"; Filename: "{app}\EngInventory.exe"
Name: "{autodesktop}\Engineering Inventory"; Filename: "{app}\EngInventory.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\EngInventory.exe"; Description: "Launch Engineering Inventory"; Flags: nowait postinstall skipifsilent