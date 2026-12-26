# teste do instalador em CÓPIA (teste/jogo), nunca no jogo real
cd "$(dirname "$0")/.." || exit 1
T=teste/jogo; D="$(cygpath -w "$PWD/$T")"
# caminho no jogo | original | traduzido
L="FaerySteam.exe|backup/FaerySteam.exe|build/FaerySteam.exe
packs/loc_eng.spk|backup/loc_eng.spk|build/loc_eng.spk
packs/datapco.spk|backup/datapco.spk|build/datapco.spk
boot/datapc/textures/splash_loading_text_eng.pssg.gz|backup/boot/splash_loading_text_eng.pssg.gz|build/boot/splash_loading_text_eng.pssg.gz
boot/datapc/textures/splash_loading_text_usa.pssg.gz|backup/boot/splash_loading_text_usa.pssg.gz|build/boot/splash_loading_text_usa.pssg.gz"
prep(){ rm -rf teste; echo "$L" | while IFS='|' read j o p; do mkdir -p "$T/$(dirname $j)"; cp "$o" "$T/$j"; done; }
est(){ echo "$L" | while IFS='|' read j o p; do if cmp -s "$T/$j" "$o"; then echo -n "orig "; elif cmp -s "$T/$j" "$p"; then echo -n "PT "; else echo -n "OUTRO "; fi; done; echo "| guardados: $(find $T/PTBR_Traducao/original -type f 2>/dev/null | wc -l) dll: $(ls $T/*.dll 2>/dev/null | wc -l) sobras: $(find $T -name '*.ptbr' | wc -l)"; }
ins(){ MSYS_NO_PATHCONV=1 instalador/saida/teste.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART "/DIR=$D" "/LOG=$(cygpath -w $PWD/teste/log_$2.txt)"; echo -n "$1 codigo $? -> "; est; }
des(){ MSYS_NO_PATHCONV=1 $T/PTBR_Traducao/unins000.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART; c=$?; sleep 6; echo -n "$1 codigo $c -> "; est; }
prep; echo -n "inicio "; est
time ins instala 1; ins reinstala 2; des desinstala
powershell -NoProfile -Command "\$f=[IO.File]::Open('$D\\packs\\loc_eng.spk','Open','Read','Read'); Start-Sleep 15; \$f.Close()" & sleep 2; ins "jogo aberto" 3; wait
printf x >> $T/packs/loc_eng.spk; ins "versao diferente" 4; cp backup/loc_eng.spk $T/packs/
ins "instala de novo" 5; cp backup/datapco.spk $T/packs/; ins "Steam restaurou datapco" 6
cp backup/FaerySteam.exe $T/; ins "Steam restaurou exe" 7
printf x >> $T/packs/loc_eng.spk; des "desinstala com 1 arquivo atualizado pela Steam"; cp backup/loc_eng.spk $T/packs/
echo -n "final "; est; find $T -type f
# exe já corrigido por outro meio
prep; cp build/FaerySteam.exe $T/; ins "exe ja corrigido" 8; des "desinstala"
