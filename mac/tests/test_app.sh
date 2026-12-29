#!/bin/bash
# Abre o app de teste (build.sh ... debug) num disco virtual e tira fotos das telas.
# Uso: test_app.sh PASTA_EFI PASTA_DAS_FOTOS [pt|en]
set -u
HERE=$(cd "$(dirname "$0")/.." && pwd); W=$(mktemp -d); DEV=""; mkdir -p "$2"
trap '[ -n "$DEV" ] && hdiutil detach "$DEV" -force >/dev/null 2>&1; rm -rf "$W"' EXIT
hdiutil create -size 6g -layout NONE -type SPARSE "$W/d" >/dev/null 2>&1
DEV=$(hdiutil attach -nomount "$W/d.sparseimage" 2>/dev/null | awk 'NR==1{print $1}')
[ -n "$DEV" ] || { echo "não consegui abrir o disco virtual"; exit 2; }
case "$(diskutil info "$DEV" | awk -F: '/Virtual/{print $2}')" in *Yes*) ;; *) echo "não é disco virtual, parei"; exit 2;; esac
diskutil partitionDisk "$DEV" GPT JHFS+ TESTE 0 >/dev/null 2>&1
HBF_TEST_DISK=${DEV#/dev/} HBF_TEST_BACKUPS="$W/b" HBF_TEST_EFI="$1" HBF_TEST_LANG="${3:-pt}" HBF_TEST_CODEC=10EC-0897 \
  "$HERE/build/debug/Hackintosh Builder Free.app/Contents/MacOS/HackintoshBuilderFree" "$2"
