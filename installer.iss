; Script de instalacion para Wallpaper by Monitor
; Requiere: Inno Setup 6.x
; Compilar con: iscc installer.iss

[Setup]
AppName=Wallpaper by Monitor
AppVersion={#AppVersion}
AppVerName=Wallpaper by Monitor {#AppVersion}
VersionInfoCompany=AmadoRamos
VersionInfoCopyright=Copyright 2026
AppPublisher=AmadoRamos
DefaultDirName={autopf}\WallpaperByMonitor
DefaultGroupName=WallpaperByMonitor
AllowNoIcons=yes
OutputBaseFilename=WallpaperByMonitor_v{#AppVersion}_Setup
OutputDir=output\
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
UninstallFilesDir={app}
SetupIconFile=wallpaper_by_monitor\images\logo.ico

[Languages]
Name: "spanish"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Crear acceso directo en el escritorio"; GroupDescription: "Accesos directos:"; Flags: unchecked

[Files]
Source: "dist\Wallpaper by Monitor\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs

[Icons]
Name: "{group}\Wallpaper by Monitor"; Filename: "{app}\Wallpaper by Monitor.exe"; WorkingDir: "{app}"
Name: "{group}\Desinstalar Wallpaper by Monitor"; Filename: "{uninstallexe}"
Name: "{userdesktop}\Wallpaper by Monitor"; Filename: "{app}\Wallpaper by Monitor.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\Wallpaper by Monitor.exe"; Description: "Iniciar Wallpaper by Monitor"; Flags: postinstall skipifsilent

[UninstallRun]
Filename: "{app}\Wallpaper by Monitor.exe"; Parameters: "/uninstall"; Flags: runhidden

[Code]
var
  AppDataPath: string;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
  begin
    AppDataPath := ExpandConstant('{userappdata}\WallpaperByMonitor');
    CreateDir(AppDataPath);
  end;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usPostUninstall then
  begin
    AppDataPath := ExpandConstant('{userappdata}\WallpaperByMonitor');
    if DirExists(AppDataPath) then
    begin
      DelTree(AppDataPath, True, True, True);
    end;
    RegDeleteValue(HKCU, 'Software\Microsoft\Windows\CurrentVersion\Run', 'Wallpaper by Monitor');
  end;
end;

function NeedRestart(): Boolean;
begin
  Result := False;
end;
