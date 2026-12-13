#ifndef MyAppVersion
  #define MyAppVersion "1.0.4"
#endif

[Setup]
AppId={{E6B97536-BC23-4D7F-B70B-D844804F61DF}
AppName=Catarina Midia
AppVersion={#MyAppVersion}
AppPublisher=Catarina FM
DefaultDirName=C:\Catarina Automação FM\CATARINA MIDIA
DefaultGroupName=Catarina Midia
DisableProgramGroupPage=yes
DisableDirPage=no
UsePreviousAppDir=yes
PrivilegesRequired=admin
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\installer
OutputBaseFilename=CatarinaMidia-{#MyAppVersion}-Setup-x64
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
CloseApplications=no
RestartApplications=no
AlwaysRestart=no
SetupIconFile=..\dist\Catarina Midia.ico
UninstallDisplayIcon={app}\Catarina Midia.exe
SetupLogging=yes

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Tasks]
Name: "desktopicon"; Description: "Criar atalho na área de trabalho"; GroupDescription: "Atalhos:"; Flags: checkedonce

[Dirs]
Name: "{app}\DADOS"; Permissions: users-modify; Flags: uninsneveruninstall

[Files]
Source: "..\dist\*"; DestDir: "{app}"; Excludes: "DADOS,DADOS\*"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Catarina Midia"; Filename: "{app}\Catarina Midia.exe"; IconFilename: "{app}\Catarina Midia.ico"; WorkingDir: "{app}"
Name: "{autodesktop}\Catarina Midia"; Filename: "{app}\Catarina Midia.exe"; IconFilename: "{app}\Catarina Midia.ico"; WorkingDir: "{app}"; Tasks: desktopicon

[Messages]
brazilianportuguese.WelcomeLabel2=Este instalador prepara o Catarina Mídia para uso no computador do ar. Feche o Catarina Mídia em todos os computadores antes de instalar ou atualizar. Não é necessário fechar o Catarina Automação FM. Os cadastros em DADOS serão preservados.
brazilianportuguese.FinishedLabel=O Catarina Mídia foi instalado. Para acesso pela rede, compartilhe a pasta Catarina Automação FM somente com os operadores autorizados e crie os atalhos nos computadores clientes. Consulte LEIA_PRIMEIRO.txt.

[Code]
function ActiveEditorLock(): Boolean;
begin
  Result := FileExists(ExpandConstant('{app}\DADOS\edicao.lock'));
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
  NeedsRestart := False;
  if ActiveEditorLock() then
    Result := 'A base DADOS possui um bloqueio de edição. Feche o Catarina Mídia no PC do ar e nos demais computadores. Se houver um bloqueio residual, verifique todas as sessões antes de removê-lo. Não feche o Catarina Automação FM.';
end;

function InitializeUninstall(): Boolean;
begin
  Result := not ActiveEditorLock();
  if not Result then
    MsgBox('Feche o Catarina Mídia em todos os computadores antes de desinstalar. A pasta DADOS será preservada.', mbError, MB_OK);
end;
