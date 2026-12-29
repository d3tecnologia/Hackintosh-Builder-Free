#!/bin/bash
# Hackintosh Builder Free: a única parte do app de Mac que mexe na partição EFI.
# The only part of the Mac app that touches the EFI partition.
#
#   read    PARTICAO SAIDA                      só lê: copia o config.plist para SAIDA
#   install ORIGEM_EFI PARTICAO BACKUP          copia EFI/OC e EFI/BOOT, com backup
#   config  PARTICAO NOVO_CONFIG SHA_ATUAL BACKUP   troca só o config.plist, com backup
#   restore PARTICAO BACKUP BACKUP_DO_ATUAL     volta EFI/OC e EFI/BOOT ou o config.plist
#
# Regras: nunca formata nada, só aceita partição EFI ou FAT, nunca toca em
# EFI/Microsoft nem em outras pastas, e confere o backup antes de mudar algo.
set -u
export COPYFILE_DISABLE=1 LC_ALL=en_US.UTF-8 PATH=/usr/bin:/bin:/usr/sbin:/sbin
umask 022
OWNER="${HBF_OWNER:-}"        # uid do usuário, para ele ser dono dos backups
PT=1; [ "${HBF_LANG:-pt}" = "en" ] && PT=0

t()    { if [ $PT = 1 ]; then echo "$1"; else echo "$2"; fi; }
ok()   { echo "[ok] $(t "$1" "$2")"; }
step() { echo "@step $1"; }                      # a tela usa isto para a lista de etapas
fail() { echo "[erro] $(t "$1" "$2")"; exit 1; }

PART=""; MNT=""; MOUNTED_HERE=0; SWAP=0; NEW_CONFIG=""

info() { diskutil info -plist "$1" 2>/dev/null | plutil -extract "$2" raw -o - - 2>/dev/null; }

cleanup() {
  local code=$?
  trap - EXIT
  if [ -n "$MNT" ]; then
    if [ $SWAP = 1 ]; then                       # parou no meio da troca: volta tudo
      echo "[!] $(t "Algo falhou. Voltando a EFI anterior." "Something failed. Putting the previous EFI back.")"
      for d in OC BOOT; do
        if [ -d "$MNT/EFI/HBF-OLD/$d" ]; then
          rm -rf "$MNT/EFI/$d"; mv "$MNT/EFI/HBF-OLD/$d" "$MNT/EFI/$d"
        elif [ -e "$MNT/EFI/HBF-OLD/$d.none" ]; then
          rm -rf "$MNT/EFI/$d"
        fi
      done
    fi
    [ -d "$MNT/EFI/HBF-NEW" ] && rm -rf "$MNT/EFI/HBF-NEW"
    [ -d "$MNT/EFI/HBF-OLD" ] && rm -rf "$MNT/EFI/HBF-OLD"
    [ -n "$NEW_CONFIG" ] && rm -f "$NEW_CONFIG"
    sync
    if [ $MOUNTED_HERE = 1 ]; then               # o Spotlight pode segurar o disco por uns segundos
      local i
      for i in 1 2 3 4 5 6; do
        diskutil unmount "$PART" >/dev/null 2>&1 && break
        [ $i = 6 ] && echo "$(t "A partição EFI ficou aberta no Finder. Isso não atrapalha." "The EFI partition stayed open in Finder. That is harmless.")"
        sleep 1
      done
    fi
  fi
  exit $code
}
trap cleanup EXIT
trap 'exit 1' INT TERM HUP

mount_part() {
  PART="$1"
  [[ "$PART" =~ ^disk[0-9]+s[0-9]+$ ]] || fail "Partição inválida." "Invalid partition."
  local kind; kind=$(info "$PART" Content)
  case "$kind" in
    EFI|DOS_FAT_32|Windows_FAT_32|DOS_FAT_16|C12A7328-F81F-11D2-BA4B-00A0C93EC93B) ;;
    "Microsoft Basic Data") [ "$(info "$PART" FilesystemType)" = msdos ] || fail "$PART não é FAT. Nada foi mudado." "$PART is not FAT. Nothing was changed." ;;
    *) fail "$PART não é uma partição EFI. Nada foi mudado." "$PART is not an EFI partition. Nothing was changed." ;;
  esac
  MNT=$(info "$PART" MountPoint)
  if [ -z "$MNT" ]; then
    echo "\$ diskutil mount $PART"
    diskutil mount "$PART" >/dev/null 2>&1 || fail "Não consegui abrir a partição $PART." "Could not open partition $PART."
    MOUNTED_HERE=1
    MNT=$(info "$PART" MountPoint)
  fi
  [ -n "$MNT" ] && [ "$MNT" != "/" ] && [ -d "$MNT" ] || { MNT=""; fail "Não achei onde $PART abriu." "Could not find where $PART was opened."; }
  ok "partição EFI aberta em $MNT" "EFI partition opened at $MNT"
}

# Sobra de uma queda de energia no meio de uma troca anterior: volta o que estava lá.
recover_leftover() {
  [ -d "$MNT/EFI/HBF-OLD" ] || { rm -rf "$MNT/EFI/HBF-NEW"; return 0; }
  echo "[!] $(t "Uma troca anterior parou no meio. Recuperando." "An earlier change stopped halfway. Recovering.")"
  local d
  for d in OC BOOT; do
    [ -d "$MNT/EFI/HBF-OLD/$d" ] || continue
    rm -rf "$MNT/EFI/$d"
    mv "$MNT/EFI/HBF-OLD/$d" "$MNT/EFI/$d" || fail "Não consegui recuperar. Nada mais foi mudado." "Could not recover. Nothing else was changed."
  done
  rm -rf "$MNT/EFI/HBF-OLD" "$MNT/EFI/HBF-NEW"
}

same()  { diff -r -x '._*' -x .DS_Store "$1" "$2" >/dev/null 2>&1; }
kb()    { du -sk "$1" 2>/dev/null | awk '{print $1}'; }
sha()   { shasum -a 256 "$1" | awk '{print $1}'; }
own()   { [ -n "$OWNER" ] && [ "$(id -u)" = 0 ] && chown -R "$OWNER" "$1"; return 0; }
copy()  { cp -RX "$1" "$2" && find "$2" \( -name '._*' -o -name .DS_Store \) -delete; }

backup_efi() {
  local out="$1"
  step backup
  mkdir -p "$out" || fail "Não consegui criar o backup. Nada foi mudado." "Could not create the backup. Nothing was changed."
  if [ -d "$MNT/EFI" ]; then
    cp -RX "$MNT/EFI" "$out/EFI" && same "$MNT/EFI" "$out/EFI" \
      || fail "O backup não ficou igual ao original. Nada foi mudado." "The backup does not match the original. Nothing was changed."
  else
    mkdir -p "$out/EFI"
  fi
  own "$out"
  ok "backup conferido: $(basename "$out")" "backup checked: $(basename "$out")"
}

# Troca EFI/OC e EFI/BOOT pelas de $1. O que não existir em $1 sai do disco.
swap_in() {
  local src="$1" d need free
  step copy
  mkdir -p "$MNT/EFI" || fail "A partição não aceita gravação." "The partition is read-only."
  need=0
  for d in OC BOOT; do [ -d "$src/$d" ] && need=$((need + $(kb "$src/$d"))); done
  free=$(df -k "$MNT" | awk 'END{print $4}')
  [ "$free" -gt $((need + need / 10 + 1024)) ] \
    || fail "Falta espaço: precisa de $((need / 1024 + 2)) MB e há $((free / 1024)) MB livres. Nada foi mudado." \
            "Not enough space: needs $((need / 1024 + 2)) MB and $((free / 1024)) MB are free. Nothing was changed."
  mkdir "$MNT/EFI/HBF-NEW" || fail "A partição não aceita gravação." "The partition is read-only."
  for d in OC BOOT; do
    [ -d "$src/$d" ] || continue
    echo "\$ cp -R EFI/$d"
    copy "$src/$d" "$MNT/EFI/HBF-NEW/$d" || fail "A cópia falhou. A EFI anterior continua no lugar." "The copy failed. The previous EFI is still in place."
  done
  if [ -d "$MNT/EFI/HBF-NEW/OC/Kexts" ]; then
    for d in "$MNT/EFI/HBF-NEW/OC/Kexts"/*.kext; do [ -d "$d" ] && echo "     $(basename "$d")"; done
  fi
  sync
  step verify
  for d in OC BOOT; do
    [ -d "$src/$d" ] || continue
    same "$src/$d" "$MNT/EFI/HBF-NEW/$d" || fail "Um arquivo copiado ficou diferente. A EFI anterior continua no lugar." "A copied file came out different. The previous EFI is still in place."
  done
  ok "todos os arquivos conferidos" "every file checked"

  mkdir "$MNT/EFI/HBF-OLD" || fail "A partição não aceita gravação." "The partition is read-only."
  for d in OC BOOT; do [ -d "$MNT/EFI/$d" ] || : > "$MNT/EFI/HBF-OLD/$d.none"; done
  SWAP=1
  for d in OC BOOT; do
    if [ -d "$MNT/EFI/$d" ]; then mv "$MNT/EFI/$d" "$MNT/EFI/HBF-OLD/$d" || exit 1; fi
    if [ -d "$MNT/EFI/HBF-NEW/$d" ]; then mv "$MNT/EFI/HBF-NEW/$d" "$MNT/EFI/$d" || exit 1; fi
  done
  for d in OC BOOT; do
    [ -d "$src/$d" ] || continue
    same "$src/$d" "$MNT/EFI/$d" || exit 1
  done
  [ "${HBF_TEST_FAIL:-}" = swap ] && [ "$(id -u)" != 0 ] && exit 1   # só nos testes, sem administrador
  SWAP=0
  sync
}

put_config() {
  local new="$1"
  NEW_CONFIG="$MNT/EFI/OC/config.new"
  cp -X "$new" "$NEW_CONFIG" && cmp -s "$new" "$NEW_CONFIG" \
    || fail "Não consegui gravar. O config.plist anterior continua no lugar." "Could not write. The previous config.plist is still in place."
  sync
  mv -f "$NEW_CONFIG" "$MNT/EFI/OC/config.plist" || fail "Não consegui trocar o config.plist." "Could not replace config.plist."
  NEW_CONFIG=""
  sync
  cmp -s "$new" "$MNT/EFI/OC/config.plist" || fail "O config.plist gravado ficou diferente. Use Desfazer mudanças." "The written config.plist is different. Use Undo changes."
}

case "${1:-}" in
  read)
    step mount; mount_part "$2"
    [ -d "$MNT/EFI/HBF-OLD" ] && recover_leftover
    mkdir -p "$3"
    if [ -f "$MNT/EFI/OC/config.plist" ]; then
      cp -X "$MNT/EFI/OC/config.plist" "$3/config.plist" || fail "Não consegui ler o config.plist." "Could not read config.plist."
      ok "config.plist lido" "config.plist read"
    else
      ok "esta partição ainda não tem o OpenCore" "this partition does not have OpenCore yet"
    fi
    [ -d "$MNT/EFI/Microsoft" ] && : > "$3/windows"
    own "$3"
    ;;
  install)
    SRC="$2"
    step mount
    [ -f "$SRC/OC/OpenCore.efi" ] && [ -f "$SRC/OC/config.plist" ] && [ -f "$SRC/BOOT/BOOTx64.efi" ] \
      || fail "A pasta EFI de origem está incompleta. Nada foi mudado." "The source EFI folder is incomplete. Nothing was changed."
    plutil -lint -s "$SRC/OC/config.plist" >/dev/null 2>&1 || fail "O config.plist de origem está com erro. Nada foi mudado." "The source config.plist has an error. Nothing was changed."
    mount_part "$3"
    [ "$(cd "$SRC" && pwd -P)" != "$MNT/EFI" ] || fail "A origem e o destino são o mesmo disco." "Source and destination are the same disk."
    recover_leftover
    backup_efi "$4"
    swap_in "$SRC"
    [ -d "$MNT/EFI/Microsoft" ] && ok "EFI/Microsoft continua no lugar" "EFI/Microsoft is still in place"
    ok "OpenCore instalado no disco" "OpenCore installed on the disk"
    ;;
  config)
    step mount
    plutil -lint -s "$3" >/dev/null 2>&1 || fail "O novo config.plist está com erro. Nada foi mudado." "The new config.plist has an error. Nothing was changed."
    mount_part "$2"
    recover_leftover
    CUR="$MNT/EFI/OC/config.plist"
    [ -f "$CUR" ] || fail "Não achei EFI/OC/config.plist nesta partição." "EFI/OC/config.plist not found on this partition."
    [ "$(sha "$CUR")" = "$4" ] || fail "O config.plist mudou depois que o app leu. Leia a EFI de novo. Nada foi mudado." "config.plist changed after the app read it. Read the EFI again. Nothing was changed."
    step backup
    mkdir -p "$5" && cp -X "$CUR" "$5/config.plist" && cmp -s "$CUR" "$5/config.plist" \
      || fail "O backup falhou. Nada foi mudado." "The backup failed. Nothing was changed."
    own "$5"
    ok "backup conferido: $(basename "$5")" "backup checked: $(basename "$5")"
    step copy
    put_config "$3"
    step verify
    ok "config.plist gravado e conferido" "config.plist written and checked"
    ;;
  restore)
    step mount; mount_part "$2"
    recover_leftover
    if [ -d "$3/EFI" ]; then
      backup_efi "$4"
      swap_in "$3/EFI"
    elif [ -f "$3/config.plist" ]; then
      plutil -lint -s "$3/config.plist" >/dev/null 2>&1 || fail "O backup está com erro. Nada foi mudado." "The backup has an error. Nothing was changed."
      [ -f "$MNT/EFI/OC/config.plist" ] || fail "Não achei EFI/OC/config.plist nesta partição." "EFI/OC/config.plist not found on this partition."
      step backup
      mkdir -p "$4" && cp -X "$MNT/EFI/OC/config.plist" "$4/config.plist" && cmp -s "$MNT/EFI/OC/config.plist" "$4/config.plist" \
        || fail "O backup falhou. Nada foi mudado." "The backup failed. Nothing was changed."
      own "$4"
      step copy; put_config "$3/config.plist"; step verify
    else
      fail "Este backup está vazio." "This backup is empty."
    fi
    ok "versão anterior de volta" "previous version is back"
    ;;
  *) fail "Comando desconhecido." "Unknown command." ;;
esac
step done
exit 0
