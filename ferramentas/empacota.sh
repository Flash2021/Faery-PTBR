#!/bin/bash
# Refaz build/loc_eng.spk a partir de build/loc_eng (depois do monta.py): 7z sem compressão, sem entradas de pasta, em ordem.
cd "$(dirname "$0")/../build" || exit 1
Z="${SEVENZIP:-/c/Program Files/7-Zip/7z.exe}"
rm -f loc_eng.spk
(cd loc_eng && find . -type f | sed 's#^\./##; s#/#\\#g' | sort > ../loc_list.txt && "$Z" a -t7z -mx0 ../loc_eng.spk @../loc_list.txt > /dev/null) || exit 1
"$Z" t loc_eng.spk | grep -E "^Files|Everything"
