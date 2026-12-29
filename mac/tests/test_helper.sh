#!/bin/bash
# Testa o efi-helper.sh só em discos virtuais. Uso: test_helper.sh PASTA_EFI [a|b|c|d]
# Sem a letra, roda os quatro grupos ao mesmo tempo, cada um no seu disco virtual.
set -u
HERE=$(cd "$(dirname "$0")" && pwd); H="$HERE/../Resources/efi-helper.sh"; SRC_EFI="$1"; G="${2:-}"
if [ -z "$G" ]; then
  T=$(mktemp -d); BAD=0
  for g in a b c d; do ( bash "$0" "$1" $g >"$T/$g" 2>&1; echo $? >"$T/$g.rc" ) & done; wait
  for g in a b c d; do echo "== grupo $g"; cat "$T/$g"; [ "$(cat "$T/$g.rc")" = 0 ] || BAD=1; done
  rm -rf "$T"; exit $BAD
fi
W=$(mktemp -d); DEV=""; FAILS=0
finish() { [ -n "$DEV" ] && hdiutil detach "$DEV" -force >/dev/null 2>&1; rm -rf "$W"; }
trap finish EXIT
check() { if eval "$2"; then echo "  ok    $1"; else echo "  FALHA $1"; FAILS=$((FAILS+1)); fi; }
new_disk() { # tamanho_da_EFI: disco GPT com partição EFI de verdade + um volume qualquer
  [ -n "$DEV" ] && hdiutil detach "$DEV" -force >/dev/null 2>&1
  rm -f "$W/d.sparseimage"
  hdiutil create -size 6g -layout NONE -type SPARSE "$W/d" >/dev/null 2>&1   # menor que isso sai sem EFI
  DEV=$(hdiutil attach -nomount "$W/d.sparseimage" 2>/dev/null | awk 'NR==1{print $1}')
  [ -n "$DEV" ] || { echo "não consegui abrir o disco virtual"; exit 2; }
  case "$(diskutil info "$DEV" | awk -F: '/Virtual/{print $2}')" in *Yes*) ;; *) echo "não é disco virtual, parei"; exit 2;; esac
  diskutil partitionDisk "$DEV" GPT JHFS+ TESTE 0 >/dev/null 2>&1
  diskutil list "$DEV" | sed 's/^/    /'
}
part() { diskutil list -plist "$DEV" | plutil -convert json -o - - | python3 -c "
import json,sys
print([p['DeviceIdentifier'] for p in json.load(sys.stdin)['AllDisksAndPartitions'][0]['Partitions'] if p.get('Content')=='$1'][0])"; }
mnt() { diskutil mount "$1" >/dev/null 2>&1; diskutil info -plist "$1" | plutil -extract MountPoint raw -o - -; }
same() { diff -r -x '._*' -x .DS_Store "$1" "$2" >/dev/null; }

T0=$SECONDS; new_disk; echo "disco pronto em $((SECONDS-T0))s"; P=$(part EFI) && [ -n "$P" ] || { echo "disco virtual sem partição EFI, parei"; exit 2; }; echo "partição de teste: $P"
cp -R "$SRC_EFI" "$W/src2"; echo outro > "$W/src2/OC/marca.txt"
echo "1. instalar ao lado do Windows"
M=$(mnt $P); case "$M" in /Volumes/*) ;; *) echo "EFI não abriu, parei"; exit 2;; esac; mkdir -p "$M/EFI/Microsoft/Boot" "$M/EFI/BOOT"; echo win > "$M/EFI/Microsoft/Boot/bootmgfw.efi"; echo winboot > "$M/EFI/BOOT/BOOTx64.efi"
diskutil unmount $P >/dev/null
bash "$H" install "$SRC_EFI" $P "$W/b1" | tail -8
check "partição fechada no fim" '[ -z "$(diskutil info -plist $P | plutil -extract MountPoint raw -o - - 2>/dev/null)" ]'
M=$(mnt $P)
check "OC igual" 'same "$SRC_EFI/OC" "$M/EFI/OC"'; check "BOOT igual" 'same "$SRC_EFI/BOOT" "$M/EFI/BOOT"'
check "Windows intacto" '[ "$(cat "$M/EFI/Microsoft/Boot/bootmgfw.efi")" = win ]'
check "backup tem o boot do Windows" '[ "$(cat "$W/b1/EFI/BOOT/BOOTx64.efi")" = winboot ]'
check "sem sobras" '[ ! -e "$M/EFI/HBF-NEW" ] && [ ! -e "$M/EFI/HBF-OLD" ]'

if [ $G = a ]; then
echo "2. trocar config"
mkdir "$W/r"; bash "$H" read $P "$W/r" >/dev/null; check "vê o Windows" '[ -e "$W/r/windows" ]'
S=$(shasum -a 256 "$W/r/config.plist" | awk '{print $1}'); cp "$W/r/config.plist" "$W/new.plist"; plutil -replace TESTE -string oi "$W/new.plist"
bash "$H" config $P "$W/new.plist" 000 "$W/bx" >/dev/null; RC=$?; check "recusa config que mudou" '[ $RC != 0 ] && cmp -s "$W/r/config.plist" "$M/EFI/OC/config.plist"'
bash "$H" config $P "$W/new.plist" $S "$W/b2" >/dev/null; check "gravou" 'cmp -s "$W/new.plist" "$M/EFI/OC/config.plist"'
bash "$H" restore $P "$W/b2" "$W/b3" >/dev/null; check "desfez o config" 'cmp -s "$W/r/config.plist" "$M/EFI/OC/config.plist"'

fi
if [ $G = b ]; then
echo "3. falha no meio da troca"
HBF_TEST_FAIL=swap bash "$H" install "$W/src2" $P "$W/b4" | tail -1
check "voltou a anterior" 'same "$SRC_EFI/OC" "$M/EFI/OC" && [ ! -e "$M/EFI/HBF-OLD" ]'

echo "4. queda de energia no meio"
mkdir "$M/EFI/HBF-OLD"; mv "$M/EFI/OC" "$M/EFI/HBF-OLD/OC"; mkdir "$M/EFI/OC"
mkdir "$W/r2"; bash "$H" read $P "$W/r2" >/dev/null; check "recuperou" 'same "$SRC_EFI/OC" "$M/EFI/OC"'

fi
if [ $G = c ]; then
echo "5. sem espaço"
dd if=/dev/zero of="$M/cheio" bs=1m count=$(( ($(df -k "$M" | awk 'END{print $4}') - 5000) / 1024 )) 2>/dev/null
bash "$H" install "$W/src2" $P "$W/b5" >"$W/o5"; RC=$?; grep erro "$W/o5"; check "recusou" '[ $RC != 0 ] && grep -q "Falta espaço" "$W/o5"'
check "nada mudou" 'same "$SRC_EFI/OC" "$M/EFI/OC"'; rm -f "$M/cheio"

fi
if [ $G = d ]; then
echo "6. desfazer a instalação"
bash "$H" restore $P "$W/b1" "$W/b6" | tail -1
check "OC saiu, boot do Windows voltou" '[ ! -e "$M/EFI/OC" ] && [ "$(cat "$M/EFI/BOOT/BOOTx64.efi")" = winboot ] && [ -e "$M/EFI/Microsoft/Boot/bootmgfw.efi" ]'

echo "7. recusas"
O=$(part Apple_HFS); bash "$H" install "$SRC_EFI" $O "$W/b7"; check "recusa partição que não é EFI" '[ ! -e "$W/b7" ]'
bash "$H" install "$W" $P "$W/b8"; check "recusa origem incompleta" '[ ! -e "$W/b8" ]'
bash "$H" read "disk0; ls" "$W/r3"; check "recusa nome estranho" '[ ! -e "$W/r3" ]'
fi
echo "tempo $((SECONDS-T0))s"; [ $FAILS = 0 ] && echo "TUDO CERTO" || { echo "$FAILS FALHA(S)"; exit 1; }
