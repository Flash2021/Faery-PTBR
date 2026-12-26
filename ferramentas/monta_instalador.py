# gera instalador/Faery_PTBR.iss e LEIAME.txt (modelo Miraculous) e copia os arquivos para instalador/arquivos
# antes: monta.py + repack do loc_eng.spk, splash_pt.py, girouette.py + 7z u do datapco.spk,
#        fazpatch.py backup/datapco.spk build/datapco.spk build/datapco.fpt (e o inverso para datapco_volta.fpt)
import hashlib, shutil, struct, os
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..')
h = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
GAME = 'C:/Program Files (x86)/Steam/steamapps/common/Faery - Legends of Avalon/'
A = 'instalador/arquivos/'
os.makedirs(A, exist_ok=True)

# arquivos trocados inteiros: (chave, caminho no jogo, original, traduzido)
INT = [('TEXTOS', 'packs\\loc_eng.spk', 'backup/loc_eng.spk', 'build/loc_eng.spk'),
       ('SPLASH_ENG', 'boot\\datapc\\textures\\splash_loading_text_eng.pssg.gz', 'backup/boot/splash_loading_text_eng.pssg.gz', 'build/boot/splash_loading_text_eng.pssg.gz'),
       ('SPLASH_USA', 'boot\\datapc\\textures\\splash_loading_text_usa.pssg.gz', 'backup/boot/splash_loading_text_usa.pssg.gz', 'build/boot/splash_loading_text_usa.pssg.gz')]
# executável corrigido (1 byte em 0x1745FC: 03 -> 08)
exe_o = open('backup/FaerySteam.exe', 'rb').read()
assert exe_o[0x1745FA:0x1745FD] == b'\x83\xc1\x03'
exe_pt = exe_o[:0x1745FC] + b'\x08' + exe_o[0x1745FD:]
open('build/FaerySteam.exe', 'wb').write(exe_pt)
for k, c, o, p in INT:
    shutil.copyfile(p, A + os.path.basename(p))
shutil.copyfile('build/FaerySteam.exe', A + 'FaerySteam.exe')

# patch do datapco.spk: ops C(off,len) copiadas do arquivo atual; D(len) lidas em sequência do .dat
def le_fpt(fpt, dat):
    b = open(fpt, 'rb').read(); assert b[:4] == b'FPT1'
    n = struct.unpack('<I', b[4:8])[0]; ops = []; dados = b[8 + 17 * n:]
    for i in range(n):
        t, o, l = struct.unpack('<BQQ', b[8 + 17 * i:8 + 17 * i + 17])
        ops.append(f'C,{o},{l}' if t == ord('C') else f'D,{l}')
    open(A + dat, 'wb').write(dados)
    return ';'.join(ops) + ';'
OPS_IDA = le_fpt('build/datapco.fpt', 'datapco_ida.dat')
OPS_VOLTA = le_fpt('build/datapco_volta.fpt', 'datapco_volta.dat')
MUNDO_SHA, MUNDO_SHA_PT = h('backup/datapco.spk'), h('build/datapco.spk')

consts = ''.join(f"  {k} = '{c}';\n  {k}_SHA = '{h(o)}';\n  {k}_SHA_PT = '{h(p)}';\n" for k, c, o, p in INT)
files = ''.join(f'Source: "arquivos\\{os.path.basename(p)}"; DestDir: "{{app}}\\{os.path.dirname(c)}"; Flags: ignoreversion uninsneveruninstall overwritereadonly\n' for k, c, o, p in INT)
KS = [k for k, *_ in INT]

iss = r'''; Instalador da tradução PT-BR de Faery: Legends of Avalon
; Gerado por ferramentas\monta_instalador.py; compilar: ISCC.exe Faery_PTBR.iss
; Troca packs\loc_eng.spk (textos) e as 2 telas "Carregando..." inteiros; o packs\datapco.spk (616 MB, cata-vento L S O N)
; recebe um patch pequeno, e o patch inverso fica em PTBR_Traducao para a desinstalação. Também corrige o FaerySteam.exe
; (1 byte, travamento em processadores com 10+ threads) e copia as DLLs do PhysX da pasta da NVIDIA, se faltarem.

#define AppVer "1.0"
#define Repo "Faery-PTBR"

#ifdef Teste
  #define MeuId "{{6F1C2A7E-0000-4B8D-9E35-F2A1C0D4B7AA}"
#else
  #define MeuId "{{6F1C2A7E-53B9-4B8D-9E35-F2A1C0D4B7E1}"
#endif

[Setup]
AppId={#MeuId}
AppName=Faery - Tradução PT-BR
AppVersion={#AppVer}
AppVerName=Faery - Tradução PT-BR {#AppVer}
AppPublisher=Flash21
DefaultDirName={code:GetGameDir}
AppendDefaultDirName=no
DirExistsWarning=no
DisableProgramGroupPage=yes
UsePreviousAppDir=no
DisableWelcomePage=no
DisableDirPage=yes
DisableReadyPage=no
UninstallFilesDir={app}\PTBR_Traducao
UninstallDisplayName=Faery - Tradução PT-BR
#ifdef Teste
PrivilegesRequired=lowest
#else
PrivilegesRequired=admin
#endif
WizardStyle=modern
WizardImageFile=imagens\wizard.bmp
WizardSmallImageFile=imagens\wizard_pequena.bmp
SetupIconFile=imagens\icone.ico
UninstallDisplayIcon={uninstallexe}
Compression=lzma2/max
SolidCompression=yes
LZMANumBlockThreads=4
OutputDir=saida
#ifdef Teste
OutputBaseFilename=teste
#else
OutputBaseFilename=Faery_Traducao_PTBR_v{#AppVer}
#endif
ShowLanguageDialog=no

[Languages]
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Messages]
WelcomeLabel2=Este assistente vai instalar em Faery: Legends of Avalon (versão Steam) a tradução para português do Brasil, feita a partir do francês, o idioma original do jogo. Quem joga com uma fada vê as falas no feminino.%n%nTambém corrige o travamento ao abrir em processadores com 10 ou mais threads.%n%nFeche o jogo antes de continuar.
FinishedHeadingLabel=Tradução instalada!
FinishedLabel=É só abrir o jogo pela Steam com o idioma em inglês (Propriedades > Idioma). O português entra no lugar do inglês.%n%nSe a Steam restaurar os arquivos ("Verificar integridade"), execute este instalador de novo.
FinishedLabelNoIcons=É só abrir o jogo pela Steam com o idioma em inglês (Propriedades > Idioma). O português entra no lugar do inglês.%n%nSe a Steam restaurar os arquivos ("Verificar integridade"), execute este instalador de novo.
BeveledLabel=Tradução PT-BR: Flash21

[Files]
@@FILES@@Source: "arquivos\datapco_ida.dat"; DestDir: "{tmp}"; Flags: dontcopy
Source: "arquivos\datapco_volta.dat"; DestDir: "{tmp}"; Flags: dontcopy
Source: "arquivos\FaerySteam.exe"; DestDir: "{tmp}"; Flags: dontcopy
Source: "imagens\creditos.bmp"; DestDir: "{tmp}"; Flags: dontcopy
Source: "LEIAME.txt"; DestDir: "{app}\PTBR_Traducao"; Flags: ignoreversion isreadme

[UninstallDelete]
Type: filesandordirs; Name: "{app}\PTBR_Traducao"

[Code]
const
  GAMEDIR = 'Faery - Legends of Avalon';
  GAMEEXE = 'FaerySteam.exe';
  PASTA = '';

@@CONSTS@@  ARQEXE = 'FaerySteam.exe';
  ARQEXE_SHA = '@@EXE_SHA@@';
  ARQEXE_SHA_PT = '@@EXE_SHA_PT@@';
  MUNDO = 'packs\datapco.spk';
  MUNDO_SHA = '@@MUNDO_SHA@@';
  MUNDO_SHA_PT = '@@MUNDO_SHA_PT@@';
  OPS_IDA = '@@OPS_IDA@@';
  OPS_VOLTA = '@@OPS_VOLTA@@';
  VOLTA = 'PTBR_Traducao\datapco_volta.dat';
  GUARDA = 'PTBR_Traducao\original\';
  MARCA = 'PTBR_Traducao\instalado.ini';
  PHYSX_DLLS = 'PhysXLoader.dll;PhysXDevice.dll;PhysXUpdateLoader.dll;cudart32_60.dll;';

var
  ExePage: TInputFileWizardPage;
  StatusLabel: TNewStaticText;
  Mexeu, Pronto, ExeIgnorado: Boolean;

function JogoEm(Dir: String): Boolean;
begin
  Result := FileExists(AddBackslash(Dir) + GAMEEXE) and
            FileExists(AddBackslash(Dir) + PASTA + MUNDO)@@JOGOEM@@;
end;

function SteamLibDir(Lib: String): String;
begin
  Result := AddBackslash(Lib) + 'steamapps\common\' + GAMEDIR;
end;

// procura nas bibliotecas da Steam e em caminhos comuns de todas as unidades
function BuscaJogo: String;
var
  Steam, Line, P: String;
  Lines: TArrayOfString;
  I, A, B: Integer;
  L: Char;
begin
  Result := '';
  if not RegQueryStringValue(HKCU, 'Software\Valve\Steam', 'SteamPath', Steam) then
    if not RegQueryStringValue(HKLM, 'SOFTWARE\WOW6432Node\Valve\Steam', 'InstallPath', Steam) then
      Steam := '';
  StringChangeEx(Steam, '/', '\', True);
  if (Steam <> '') and JogoEm(SteamLibDir(Steam)) then begin
    Result := SteamLibDir(Steam); exit;
  end;
  if (Steam <> '') and LoadStringsFromFile(AddBackslash(Steam) + 'steamapps\libraryfolders.vdf', Lines) then
    for I := 0 to GetArrayLength(Lines) - 1 do begin
      Line := Trim(Lines[I]);
      if Pos('"path"', Line) = 1 then begin
        P := Copy(Line, 7, Length(Line));
        A := Pos('"', P);
        if A > 0 then begin
          P := Copy(P, A + 1, Length(P));
          B := Pos('"', P);
          if B > 0 then begin
            P := Copy(P, 1, B - 1);
            StringChangeEx(P, '\\', '\', True);
            if JogoEm(SteamLibDir(P)) then begin
              Result := SteamLibDir(P); exit;
            end;
          end;
        end;
      end;
    end;
  for I := Ord('C') to Ord('Z') do begin
    L := Chr(I);
    if not DirExists(L + ':\') then continue;
    if JogoEm(SteamLibDir(L + ':\Program Files (x86)\Steam')) then Result := SteamLibDir(L + ':\Program Files (x86)\Steam')
    else if JogoEm(SteamLibDir(L + ':\Program Files\Steam')) then Result := SteamLibDir(L + ':\Program Files\Steam')
    else if JogoEm(SteamLibDir(L + ':\SteamLibrary')) then Result := SteamLibDir(L + ':\SteamLibrary')
    else if JogoEm(SteamLibDir(L + ':\Steam')) then Result := SteamLibDir(L + ':\Steam')
    else if JogoEm(SteamLibDir(L + ':\Games\SteamLibrary')) then Result := SteamLibDir(L + ':\Games\SteamLibrary')
    else if JogoEm(SteamLibDir(L + ':\Games\Steam')) then Result := SteamLibDir(L + ':\Games\Steam')
    else if JogoEm(SteamLibDir(L + ':\Jogos\SteamLibrary')) then Result := SteamLibDir(L + ':\Jogos\SteamLibrary')
    else if JogoEm(SteamLibDir(L + ':\Jogos\Steam')) then Result := SteamLibDir(L + ':\Jogos\Steam');
    if Result <> '' then exit;
  end;
end;

function GetGameDir(Param: String): String;
begin
  Result := BuscaJogo;
  if Result = '' then Result := ExpandConstant('{commonpf32}\Steam\steamapps\common\') + GAMEDIR;
end;

procedure AtualizaStatus(Achou: Boolean);
begin
  if Achou then
    StatusLabel.Caption := 'Jogo encontrado automaticamente. Confira o caminho acima e clique em Avançar.'
  else
    StatusLabel.Caption := 'Não encontrei o jogo automaticamente. Clique em Procurar e selecione o "' + GAMEEXE + '".';
end;

procedure BuscaClick(Sender: TObject);
var
  D: String;
begin
  StatusLabel.Caption := 'Procurando...';
  D := BuscaJogo;
  if D <> '' then ExePage.Values[0] := AddBackslash(D) + GAMEEXE;
  AtualizaStatus(D <> '');
end;

procedure FaixaCreditos(Pagina: TNewNotebookPage; Texto: TNewStaticText);
var
  Img: TBitmapImage;
begin
  Img := TBitmapImage.Create(WizardForm);
  Img.Parent := Pagina;
  Img.Stretch := True;
  Img.Left := Texto.Left;
  Img.Width := Texto.Width;
  Img.Height := Img.Width * 120 div 760;
  Img.Top := Pagina.Height - Img.Height - ScaleY(14);
  Img.Bitmap.LoadFromFile(ExpandConstant('{tmp}\creditos.bmp'));
  if Texto.Top + Texto.Height > Img.Top - ScaleY(6) then
    Texto.Height := Img.Top - ScaleY(6) - Texto.Top;
end;

procedure AbreApoio(Sender: TObject);
var
  Err: Integer;
begin
  ShellExecAsOriginalUser('open', 'https://livepix.gg/flash21', '', '', SW_SHOWNORMAL, ewNoWait, Err);
end;

procedure AbreRepo(Sender: TObject);
var
  Err: Integer;
begin
  ShellExecAsOriginalUser('open', 'https://github.com/Flash2021/{#Repo}', '', '', SW_SHOWNORMAL, ewNoWait, Err);
end;

function CriaLink(Y: Integer; Texto: String): TNewStaticText;
begin
  Result := TNewStaticText.Create(WizardForm);
  Result.Parent := WizardForm.FinishedPage;
  Result.Left := WizardForm.FinishedLabel.Left;
  Result.Top := Y;
  Result.Caption := Texto;
  Result.Font.Color := clBlue;
  Result.Font.Style := [fsUnderline];
  Result.Cursor := crHand;
end;

procedure LinksApoio;
var
  Y: Integer;
  L: TNewStaticText;
begin
  { logo acima da faixa de créditos (mesma conta de FaixaCreditos) }
  Y := WizardForm.FinishedPage.Height - (WizardForm.FinishedLabel.Width * 120 div 760) - ScaleY(14) - ScaleY(8) - ScaleY(34);
  L := CriaLink(Y, 'Apoie o tradutor (opcional): livepix.gg/flash21');
  L.OnClick := @AbreApoio;
  L := CriaLink(Y + ScaleY(17), 'Arquivos da tradução no GitHub');
  L.OnClick := @AbreRepo;
  if WizardForm.FinishedLabel.Top + WizardForm.FinishedLabel.Height > Y - ScaleY(6) then
    WizardForm.FinishedLabel.Height := Y - ScaleY(6) - WizardForm.FinishedLabel.Top;
end;

procedure InitializeWizard;
var
  D: String;
  Btn: TNewButton;
begin
  ExtractTemporaryFile('creditos.bmp');
  FaixaCreditos(WizardForm.WelcomePage, WizardForm.WelcomeLabel2);
  FaixaCreditos(WizardForm.FinishedPage, WizardForm.FinishedLabel);
  LinksApoio;
  WizardForm.BeveledLabel.Font.Color := $8C3A22;
  WizardForm.BeveledLabel.Font.Style := [fsBold];
  ExePage := CreateInputFilePage(wpWelcome, 'Localizar o jogo',
    'Selecione o executável de Faery: Legends of Avalon.',
    'Selecione o arquivo "' + GAMEEXE + '" que fica na pasta do jogo.' + #13#10 +
    'Na Steam: clique com o botão direito no jogo > Gerenciar > Ver arquivos locais.');
  ExePage.Add('Executável do jogo:', 'Faery|' + GAMEEXE + '|Executáveis (*.exe)|*.exe', '.exe');
  Btn := TNewButton.Create(ExePage);
  Btn.Parent := ExePage.Surface;
  Btn.Caption := 'Busca automática';
  Btn.Width := ScaleX(140);
  Btn.Height := WizardForm.NextButton.Height;
  Btn.Top := ExePage.Edits[0].Top + ExePage.Edits[0].Height + ScaleY(12);
  Btn.Left := 0;
  Btn.OnClick := @BuscaClick;
  StatusLabel := TNewStaticText.Create(ExePage);
  StatusLabel.Parent := ExePage.Surface;
  StatusLabel.Top := Btn.Top + Btn.Height + ScaleY(10);
  StatusLabel.Left := 0;
  StatusLabel.Width := ExePage.SurfaceWidth;
  StatusLabel.AutoSize := False;
  StatusLabel.WordWrap := True;
  StatusLabel.Height := ScaleY(40);
  D := WizardForm.DirEdit.Text;          // /DIR= da linha de comando, ou o padrão (busca automática)
  if not JogoEm(D) then D := BuscaJogo;
  if D <> '' then ExePage.Values[0] := AddBackslash(D) + GAMEEXE;
  AtualizaStatus(D <> '');
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  Exe: String;
begin
  Result := True;
  if CurPageID = ExePage.ID then begin
    Exe := Trim(ExePage.Values[0]);
    if (Exe = '') or not FileExists(Exe) then begin
      MsgBox('Selecione o arquivo "' + GAMEEXE + '".', mbError, MB_OK);
      Result := False;
    end else if CompareText(ExtractFileName(Exe), GAMEEXE) <> 0 then begin
      MsgBox('O arquivo escolhido não é o "' + GAMEEXE + '".' + #13#10 +
             'Selecione o executável que fica na pasta do jogo.', mbError, MB_OK);
      Result := False;
    end else if not JogoEm(ExtractFileDir(Exe)) then begin
      MsgBox('Não encontrei os arquivos de texto do jogo na pasta do executável escolhido.', mbError, MB_OK);
      Result := False;
    end else
      WizardForm.DirEdit.Text := ExtractFileDir(Exe);
  end;
end;

function Sha(F: String): String;
begin
  Result := '?';
  try
    if FileExists(F) then Result := Lowercase(GetSHA1OfFile(F));
  except
    Result := '?';
  end;
end;

function PodeGravar(F: String): Boolean;
var
  D: TFileStream;
begin
  Result := False;
  try
    D := TFileStream.Create(F, fmOpenReadWrite or fmShareExclusive);
    D.Free;
    Result := True;
  except
    Log('PodeGravar: ' + F + ': ' + GetExceptionMessage);
  end;
end;

function JogoFechado(G: String): Boolean;
begin
  Result := PodeGravar(G + GAMEEXE) and PodeGravar(G + PASTA + MUNDO)@@PODEGRAVAR@@;
end;

// guarda o original; aceita: arquivo original, ou tradução já instalada com o original guardado
function Guarda1(G, N, ShaOrig, ShaPT: String): Boolean;
var
  S: String;
begin
  S := Sha(G + PASTA + N);
  if S = ShaOrig then
    Result := (Sha(G + GUARDA + N) = ShaOrig) or
              (ForceDirectories(ExtractFileDir(G + GUARDA + N)) and CopyFile(G + PASTA + N, G + GUARDA + N, False) and (Sha(G + GUARDA + N) = ShaOrig))
  else
    Result := (Sha(G + GUARDA + N) = ShaOrig) and ((S = ShaPT) or (S = GetIniString('sha1', N, '-', G + MARCA)));
end;

// só devolve por cima de arquivo que é da tradução; um arquivo trocado por atualização da Steam fica como está
function Devolve1(G, N, ShaOrig, ShaPT: String; Sempre: Boolean): Boolean;
var
  S: String;
begin
  Result := True;
  S := Sha(G + PASTA + N);
  if S = ShaOrig then exit;
  if Sempre or (S = ShaPT) or (S = GetIniString('sha1', N, '-', G + MARCA)) then
    Result := (Sha(G + GUARDA + N) = ShaOrig) and CopyFile(G + GUARDA + N, G + PASTA + N, False) and (Sha(G + PASTA + N) = ShaOrig);
end;

// ---- patch do datapco.spk: "C,deslocamento,tamanho;" copia do arquivo atual, "D,tamanho;" lê do .dat em sequência
function ProximoCampo(var S: String; Sep: String): String;
var
  P: Integer;
begin
  P := Pos(Sep, S);
  Result := Copy(S, 1, P - 1);
  Delete(S, 1, P);
end;

function AplicaPatch(Orig, Dest, Dat, Ops: String): Boolean;
var
  FO, FD, FN: TFileStream;
  T: String;
  Off, Len: Int64;
begin
  Result := False;
  FO := nil; FD := nil; FN := nil;
  try
    try
      FO := TFileStream.Create(Orig, fmOpenRead or fmShareDenyWrite);
      FD := TFileStream.Create(Dat, fmOpenRead or fmShareDenyWrite);
      FN := TFileStream.Create(Dest, fmCreate);
      while Ops <> '' do begin
        T := ProximoCampo(Ops, ',');
        if T = 'C' then begin
          Off := StrToInt64(ProximoCampo(Ops, ','));
          Len := StrToInt64(ProximoCampo(Ops, ';'));
          FO.Seek(Off, soFromBeginning);
          FN.CopyFrom(FO, Len, 1048576);
        end else begin
          Len := StrToInt64(ProximoCampo(Ops, ';'));
          FN.CopyFrom(FD, Len, 1048576);
        end;
      end;
      Result := True;
    except
      Log('AplicaPatch: ' + GetExceptionMessage);
    end;
  finally
    if FN <> nil then FN.Free;
    if FD <> nil then FD.Free;
    if FO <> nil then FO.Free;
  end;
end;

// troca o datapco.spk pela versão do patch, conferindo o resultado antes; o original só sai depois da conferência
function TrocaMundo(G, Dat, Ops, ShaNovo: String): Boolean;
var
  Novo: String;
begin
  Novo := G + PASTA + MUNDO + '.ptbr';
  DeleteFile(Novo);
  Result := AplicaPatch(G + PASTA + MUNDO, Novo, Dat, Ops) and (Sha(Novo) = ShaNovo);
  if Result then
    Result := DeleteFile(G + PASTA + MUNDO) and RenameFile(Novo, G + PASTA + MUNDO);
  if not Result then DeleteFile(Novo);
end;

function DevolveMundo(G: String; Sempre: Boolean): Boolean;
var
  S: String;
begin
  Result := True;
  S := Sha(G + PASTA + MUNDO);
  if S = MUNDO_SHA then exit;
  if Sempre or (S = MUNDO_SHA_PT) then
    Result := (S = MUNDO_SHA_PT) and FileExists(G + VOLTA) and TrocaMundo(G, G + VOLTA, OPS_VOLTA, MUNDO_SHA);
end;

// o executável só volta se o original foi guardado (se ele já vinha corrigido, fica como está)
function DevolveExe(G: String; Sempre: Boolean): Boolean;
begin
  Result := True;
  if FileExists(G + GUARDA + ARQEXE) then Result := Devolve1(G, ARQEXE, ARQEXE_SHA, ARQEXE_SHA_PT, Sempre);
end;

// DLLs do PhysX que o instalador copiou (anotadas no instalado.ini)
procedure RemovePhysX(G: String);
var
  L, D: String;
begin
  L := PHYSX_DLLS;
  while L <> '' do begin
    D := ProximoCampo(L, ';');
    if GetIniString('physx', D, '', G + MARCA) = '1' then DeleteFile(G + D);
  end;
end;

procedure CopiaPhysX(G: String);
var
  L, D, Src: String;
begin
  Src := ExpandConstant('{commonpf32}\NVIDIA Corporation\PhysX\Common\');
  L := PHYSX_DLLS;
  while L <> '' do begin
    D := ProximoCampo(L, ';');
    if (not FileExists(G + D)) and FileExists(Src + D) then
      if CopyFile(Src + D, G + D, True) then SetIniString('physx', D, '1', G + MARCA);
  end;
end;

function DevolveTudo(G: String; Sempre: Boolean): Boolean;
begin
  Result := DevolveMundo(G, Sempre);
@@DEVOLVE@@  Result := DevolveExe(G, Sempre) and Result;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  G, Ruim, S: String;
begin
  Result := '';
  G := AddBackslash(WizardDirValue);
  if not JogoFechado(G) then begin
    Result := 'Não consegui abrir os arquivos do jogo para gravar. Feche o jogo e tente de novo. Nada foi alterado.';
    exit;
  end;
  Ruim := '';
  S := Sha(G + PASTA + MUNDO);
  if (S <> MUNDO_SHA) and (S <> MUNDO_SHA_PT) then Ruim := MUNDO
@@GUARDA@@  if Ruim <> '' then begin
    Result := 'O arquivo "' + ExtractFileName(Ruim) + '" não é da versão para a qual a tradução foi feita' +
              ' (o jogo pode ter sido atualizado ou ter outra modificação), ou falta espaço em disco.' + #13#10#13#10 +
              'Nada foi alterado. Na Steam, use "Verificar integridade dos arquivos" e execute o instalador de novo.' +
              ' Se o erro continuar, o jogo foi atualizado e a tradução precisa ser ajustada.';
    exit;
  end;
  // executável: corrige só o original conhecido; se já vier corrigido ou for outro, fica como está
  S := Sha(G + ARQEXE);
  ExeIgnorado := (S <> ARQEXE_SHA) and (S <> ARQEXE_SHA_PT);
  if S = ARQEXE_SHA then
    if not Guarda1(G, ARQEXE, ARQEXE_SHA, ARQEXE_SHA_PT) then begin
      Result := 'Não consegui guardar uma cópia do "' + ARQEXE + '" (falta espaço em disco?). Nada foi alterado.';
      exit;
    end;
  // patch inverso guardado antes de mexer, para a desinstalação (e para voltar se algo falhar)
  ExtractTemporaryFile('datapco_ida.dat');
  ExtractTemporaryFile('datapco_volta.dat');
  ExtractTemporaryFile('FaerySteam.exe');
  if not (ForceDirectories(ExtractFileDir(G + VOLTA)) and CopyFile(ExpandConstant('{tmp}\datapco_volta.dat'), G + VOLTA, False)) then begin
    Result := 'Não consegui gravar na pasta do jogo (falta espaço em disco?). Nada foi alterado.';
    exit;
  end;
  Mexeu := True;
  if Sha(G + PASTA + MUNDO) = MUNDO_SHA then
    if not TrocaMundo(G, ExpandConstant('{tmp}\datapco_ida.dat'), OPS_IDA, MUNDO_SHA_PT) then begin
      Result := 'Não consegui gravar o "datapco.spk" traduzido. É preciso ter cerca de 650 MB livres no disco do jogo.' + #13#10#13#10 +
                'O arquivo original continua no lugar. Libere espaço e execute o instalador de novo.';
      exit;
    end;
  if Sha(G + ARQEXE) = ARQEXE_SHA then
    if not (CopyFile(ExpandConstant('{tmp}\FaerySteam.exe'), G + ARQEXE, False) and (Sha(G + ARQEXE) = ARQEXE_SHA_PT)) then begin
      DevolveExe(G, True);
      Result := 'Não consegui gravar o "' + ARQEXE + '" corrigido. Feche o jogo e tente de novo.';
      exit;
    end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  G: String;
begin
  if CurStep <> ssPostInstall then exit;
  G := ExpandConstant('{app}\');
  if (Sha(G + PASTA + MUNDO) <> MUNDO_SHA_PT)@@CONFERE@@ then begin
    DevolveTudo(G, True);
    SuppressibleMsgBox('A tradução não foi gravada corretamente, e os arquivos do jogo voltaram ao original. Execute o instalador de novo.', mbError, MB_OK, IDOK);
    exit;
  end;
  SetIniString('sha1', MUNDO, MUNDO_SHA_PT, G + MARCA);
@@SETINI@@  if Sha(G + ARQEXE) = ARQEXE_SHA_PT then SetIniString('sha1', ARQEXE, ARQEXE_SHA_PT, G + MARCA);
  CopiaPhysX(G);
  Pronto := True;
  if ExeIgnorado then
    SuppressibleMsgBox('A tradução foi instalada, mas o "' + ARQEXE + '" não é o da versão Steam esperada, e a correção do travamento em processadores com 10 ou mais threads não foi aplicada.', mbInformation, MB_OK, IDOK);
end;

// a caixa do LEIAME cobria a faixa de créditos
procedure CurPageChanged(CurPageID: Integer);
begin
  if CurPageID = wpFinished then WizardForm.RunList.Height := ScaleY(24);
end;

// instalação cancelada ou interrompida no meio: volta ao original (se já havia tradução instalada, ela fica)
procedure DeinitializeSetup;
var
  G: String;
begin
  if not Mexeu or Pronto then exit;
  G := AddBackslash(WizardDirValue);
  if not FileExists(G + MARCA) then DevolveTudo(G, True);
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  G: String;
begin
  if CurUninstallStep <> usUninstall then exit;
  G := ExpandConstant('{app}\');
  while not (JogoFechado(G) and DevolveTudo(G, False)) do
    if SuppressibleMsgBox('Não foi possível restaurar os arquivos do jogo (talvez ele esteja aberto).' + #13#10#13#10 +
              'Feche o jogo e clique em OK para tentar de novo.', mbError, MB_OKCANCEL, IDCANCEL) <> IDOK then Abort;
  RemovePhysX(G);
end;
'''
rep = {
    '@@FILES@@': files, '@@CONSTS@@': consts,
    '@@EXE_SHA@@': h('backup/FaerySteam.exe'), '@@EXE_SHA_PT@@': h('build/FaerySteam.exe'),
    '@@MUNDO_SHA@@': MUNDO_SHA, '@@MUNDO_SHA_PT@@': MUNDO_SHA_PT,
    '@@OPS_IDA@@': OPS_IDA, '@@OPS_VOLTA@@': OPS_VOLTA,
    '@@JOGOEM@@': ''.join(f' and\n            FileExists(AddBackslash(Dir) + PASTA + {k})' for k in KS),
    '@@PODEGRAVAR@@': ''.join(f' and PodeGravar(G + PASTA + {k})' for k in KS),
    '@@DEVOLVE@@': ''.join(f'  Result := Devolve1(G, {k}, {k}_SHA, {k}_SHA_PT, Sempre) and Result;\n' for k in KS),
    '@@GUARDA@@': ''.join(f'  else if not Guarda1(G, {k}, {k}_SHA, {k}_SHA_PT) then Ruim := {k}' + (';' if i == len(KS) - 1 else '') + '\n' for i, k in enumerate(KS)),
    '@@CONFERE@@': ''.join(f' or (Sha(G + PASTA + {k}) <> {k}_SHA_PT)' for k in KS),
    '@@SETINI@@': ''.join(f"  SetIniString('sha1', {k}, {k}_SHA_PT, G + MARCA);\n" for k in KS),
}
for a, b in rep.items():
    assert a in iss, a
    iss = iss.replace(a, b)
assert '@@' not in iss
open('instalador/Faery_PTBR.iss', 'w', encoding='utf-8-sig').write(iss)

open('instalador/LEIAME.txt', 'w', encoding='utf-8-sig').write("""FAERY: LEGENDS OF AVALON - TRADUÇÃO PT-BR v1.0
==============================================

Tradução PT-BR: Flash21
Apoie o tradutor (opcional): https://livepix.gg/flash21
Arquivos da tradução: https://github.com/Flash2021/Faery-PTBR

Jogo original: Faery: Legends of Avalon, da Spiders / Focus Home
Interactive (versão Steam).

O QUE É INSTALADO
Textos em português: menus, opções, falas, escolhas das conversas,
missões, diário (Caderno), Minha História, habilidades, itens, mapas,
dicas das telas de carregamento e créditos. Quem joga com uma fada
(personagem feminina) vê as falas no feminino.
A tradução foi feita a partir do francês, o idioma original do jogo,
com o inglês só como apoio.
Imagens traduzidas: a tela "Carregando..." e as letras do cata-vento de
Avalon (L S O N), com as letras do próprio jogo.

O português entra no lugar do inglês: deixe o jogo em inglês na Steam
(botão direito no jogo > Propriedades > Idioma).

Continuam no original: o logotipo do jogo e os logotipos da abertura.

CORREÇÃO DO TRAVAMENTO AO ABRIR
O jogo original fecha sozinho ao abrir em processadores com 10 ou mais
threads (o erro aparece como sendo do steam.dll). O instalador corrige
isso trocando 1 byte do FaerySteam.exe, a mesma correção divulgada na
comunidade da Steam. Em processadores com menos threads ela não muda
nada. O executável original é guardado e volta na desinstalação.
Se o jogo reclamar que falta o PhysXLoader.dll, o instalador copia as
DLLs do PhysX da pasta da NVIDIA para a pasta do jogo (só se o PhysX
estiver instalado; a Steam instala na primeira vez que o jogo abre).

COMO INSTALAR
1. Feche o jogo.
2. Execute o instalador. Ele procura o jogo sozinho; confira o caminho
   do "FaerySteam.exe" (ou clique em Procurar e selecione o executável
   na pasta do jogo) e clique em Avançar.
3. Abra o jogo pela Steam.

O instalador confere se os arquivos do jogo são da versão esperada
antes de mexer em qualquer coisa. É preciso ter cerca de 650 MB livres
no disco do jogo durante a instalação. Os seus jogos salvos não são
tocados.

COMO DESINSTALAR
Painel de Controle > Programas > "Faery - Tradução PT-BR".
Os arquivos do jogo voltam a ser os originais.

SE A STEAM ATUALIZAR O JOGO
Se a Steam restaurar os arquivos ("Verificar integridade dos arquivos"),
a tradução e a correção do travamento saem: basta executar o instalador
de novo. Se ele disser que um arquivo não é da versão esperada, o jogo
recebeu uma atualização e a tradução precisa ser ajustada.
""")
print('ok', MUNDO_SHA, MUNDO_SHA_PT)
