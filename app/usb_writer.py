"""Grava o pendrive de instalação: formata, põe o boot e copia EFI e Recovery.

Só roda no Windows. Para não deixar o app inteiro como administrador, a
gravação roda num processo à parte, aberto com "Executar como administrador"
(uma janela do UAC). Esse processo escreve o andamento num arquivo de status,
uma linha JSON por vez, que a tela lê.

Segurança:
- só aparecem discos USB de até MAX_DISK_GB, e nunca o disco do Windows;
- antes de apagar, o processo confere de novo o número, o nome e o tamanho do
  disco que você escolheu;
- o pendrive inteiro é apagado (diskpart clean), e a tela avisa isso.

Modo PC antigo (BIOS legacy): mesmo passo a passo do BootInstall do OpenCore
(Utilities/LegacyBoot): boot0 nos primeiros 446 bytes do disco (MBR),
boot1f32 no primeiro setor da partição FAT32 (guardando os dados do FAT32) e
o arquivo "boot" (OpenDuet) na raiz.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass

from app.i18n import _

SECTOR = 512
MAX_DISK_GB = 128
PARTITION_MB = 16384      # o FAT32 do Windows vai até 32 GB; 16 GB sobra para EFI + Recovery
VOLUME_LABEL = "OPENCORE"
RECOVERY_FOLDER = "com.apple.recovery.boot"
# App de Mac da pós-instalação: vai pronto na raiz do pendrive.
MAC_APP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mac", "Hackintosh Builder Free.app")
DEMO = os.environ.get("HBF_USB_DEMO") == "1"


class WriterError(Exception):
    pass


@dataclass
class UsbDisk:
    number: int
    name: str
    size: int          # bytes
    style: str = ""    # MBR, GPT ou RAW

    def label(self):
        from app.i18n import number
        return _("{} · {} GB (disco {})").format(self.name, number(self.size / 1e9, 1), self.number)


# ---------------------------------------------------------------------------
# Setores de boot (parte pura, testável em qualquer sistema)
# ---------------------------------------------------------------------------

def build_mbr(old_mbr, boot0):
    """MBR novo: código do boot0 (446 bytes) + a tabela de partições atual."""
    if len(old_mbr) != SECTOR or old_mbr[510:512] != b"\x55\xaa":
        raise WriterError(_("O primeiro setor do pendrive não tem uma tabela de partições MBR."))
    if len(boot0) < 446:
        raise WriterError(_("O arquivo boot0 está incompleto."))
    new = bytearray(old_mbr)
    new[0:446] = boot0[0:446]
    return bytes(new)


def set_active(mbr, index=0):
    """Marca só a partição `index` como ativa (a que a BIOS legacy usa para dar boot)."""
    new = bytearray(mbr)
    for i in range(4):
        new[0x1BE + 16 * i] = 0x80 if i == index else 0x00
    return bytes(new)


def first_partition_lba(mbr):
    return int.from_bytes(mbr[0x1BE + 8:0x1BE + 12], "little")


def build_pbr(old_pbr, boot1f32, random_bytes=None):
    """Setor de boot novo da partição: boot1f32 com os dados do FAT32 atual.

    Igual ao BootInstall: copia os bytes 3–89 (BPB do FAT32) do setor antigo e
    põe 14 bytes aleatórios em 496–509.
    """
    if len(old_pbr) != SECTOR or old_pbr[82:90] != b"FAT32   ":
        raise WriterError(_("A partição do pendrive não está em FAT32."))
    if len(boot1f32) < SECTOR:
        raise WriterError(_("O arquivo boot1f32 está incompleto."))
    new = bytearray(boot1f32[:SECTOR])
    new[3:90] = old_pbr[3:90]
    new[496:510] = random_bytes if random_bytes is not None else os.urandom(14)
    return bytes(new)


# ---------------------------------------------------------------------------
# Windows
# ---------------------------------------------------------------------------

def _powershell(command):
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    out = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", command],
                         capture_output=True, text=True, creationflags=flags, timeout=120)
    if out.returncode != 0:
        raise WriterError(out.stderr.strip() or out.stdout.strip())
    return out.stdout


def _disks_raw():
    text = _powershell(
        "Get-Disk | Select-Object Number,FriendlyName,Size,BusType,IsBoot,IsSystem,PartitionStyle,"
        "LogicalSectorSize | ConvertTo-Json -Compress")
    if not text.strip():
        return []
    data = json.loads(text)
    return data if isinstance(data, list) else [data]


def list_usb_disks():
    """Pendrives que podem ser gravados (USB, até MAX_DISK_GB, nunca o disco do sistema)."""
    if DEMO:
        return [UsbDisk(2, "SanDisk Ultra", 15_376_000_000, "MBR"), UsbDisk(3, "Kingston DataTraveler", 7_751_000_000, "GPT")]
    if sys.platform != "win32":
        return []
    disks = []
    for d in _disks_raw():
        if str(d.get("BusType")) not in ("USB", "7"):  # 7 = USB no enum do Storage
            continue
        if d.get("IsBoot") or d.get("IsSystem"):
            continue
        size = int(d.get("Size") or 0)
        if not size or size > MAX_DISK_GB * 1e9:
            continue
        style = {0: "RAW", 1: "MBR", 2: "GPT"}.get(d.get("PartitionStyle"), str(d.get("PartitionStyle") or ""))
        disks.append(UsbDisk(int(d["Number"]), (d.get("FriendlyName") or _("Pendrive")).strip(), size, style))
    return disks


def _check_same_disk(number, name, size):
    """Confere, logo antes de apagar, que o disco ainda é o pendrive escolhido."""
    for d in list_usb_disks():
        if d.number == number and d.name == name and d.size == size:
            return d
    raise WriterError(_("O pendrive escolhido não está mais no disco {}. Nada foi apagado. "
                        "Atualize a lista e escolha de novo.").format(number))


def _diskpart(number, size):
    lines = ["select disk {}".format(number), "clean", "convert mbr"]
    if size > (PARTITION_MB + 512) * 2 ** 20:
        lines.append("create partition primary size={}".format(PARTITION_MB))
    else:
        lines.append("create partition primary")
    lines += ['format fs=fat32 quick label="{}"'.format(VOLUME_LABEL), "active", "assign", "exit"]
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write("\n".join(lines) + "\n")
        script = f.name
    try:
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        out = subprocess.run(["diskpart", "/s", script], capture_output=True, text=True,
                             creationflags=flags, timeout=600)
    finally:
        os.remove(script)
    if out.returncode != 0:
        raise WriterError(_("O diskpart não conseguiu formatar o pendrive:\n{}").format(out.stdout[-800:]))


def _drive_letter(number):
    for _try in range(20):
        text = _powershell("Get-Partition -DiskNumber {} | ForEach-Object {{ [string]$_.DriveLetter }}".format(number))
        letter = next((c for c in text if c.isascii() and c.isalpha()), None)
        if letter:
            return letter.upper()
        time.sleep(1)
    raise WriterError(_("O pendrive foi formatado, mas o Windows não deu uma letra para ele."))


def _write_mbr(number, boot0):
    with open(r"\\.\PhysicalDrive{}".format(number), "r+b", buffering=0) as disk:
        old = disk.read(SECTOR)
        new = set_active(build_mbr(old, boot0))
        disk.seek(0)
        disk.write(new)
    return first_partition_lba(new)


def _write_pbr(letter, boot1f32):
    """Grava o setor de boot da partição com o volume travado e desmontado."""
    import ctypes
    from ctypes import wintypes

    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateFileW.restype = wintypes.HANDLE
    GENERIC_RW = 0x80000000 | 0x40000000
    SHARE_RW = 0x1 | 0x2
    OPEN_EXISTING = 3
    LOCK, UNLOCK, DISMOUNT = 0x00090018, 0x0009001C, 0x00090020
    invalid = wintypes.HANDLE(-1).value

    handle = k32.CreateFileW(r"\\.\{}:".format(letter), GENERIC_RW, SHARE_RW, None, OPEN_EXISTING, 0, None)
    if handle == invalid:
        raise WriterError(_("Não consegui abrir o pendrive {}: (erro {}).").format(letter, ctypes.get_last_error()))
    returned = wintypes.DWORD()

    def ioctl(code):
        return k32.DeviceIoControl(wintypes.HANDLE(handle), code, None, 0, None, 0, ctypes.byref(returned), None)

    try:
        locked = False
        for _try in range(10):
            if ioctl(LOCK):
                locked = True
                break
            time.sleep(0.5)
        if not locked:
            raise WriterError(_("O pendrive {}: está em uso. Feche as janelas abertas nele e tente de novo.").format(letter))
        ioctl(DISMOUNT)
        buf = ctypes.create_string_buffer(SECTOR)
        if not k32.ReadFile(wintypes.HANDLE(handle), buf, SECTOR, ctypes.byref(returned), None) or returned.value != SECTOR:
            raise WriterError(_("Não consegui ler o setor de boot do pendrive."))
        new = build_pbr(buf.raw, boot1f32)
        k32.SetFilePointerEx(wintypes.HANDLE(handle), ctypes.c_longlong(0), None, 0)
        if not k32.WriteFile(wintypes.HANDLE(handle), new, SECTOR, ctypes.byref(returned), None) or returned.value != SECTOR:
            raise WriterError(_("Não consegui gravar o setor de boot do pendrive (erro {}).").format(ctypes.get_last_error()))
        ioctl(UNLOCK)
    finally:
        k32.CloseHandle(wintypes.HANDLE(handle))


def _copy_payload(root, efi_dir, recovery_dir, legacy_dir):
    shutil.copytree(efi_dir, os.path.join(root, "EFI"))
    if recovery_dir:
        shutil.copytree(recovery_dir, os.path.join(root, RECOVERY_FOLDER))
    if legacy_dir:
        shutil.copy2(os.path.join(legacy_dir, "boot"), os.path.join(root, "boot"))
    if os.path.isdir(MAC_APP):
        shutil.copytree(MAC_APP, os.path.join(root, os.path.basename(MAC_APP)))


def write(disk_number, disk_name, disk_size, efi_dir, recovery_dir=None, legacy_dir=None, report=None):
    """Faz tudo. Roda como administrador. `report(stage, text)` informa o andamento."""
    report = report or (lambda stage, text: None)
    if legacy_dir:
        for name in ("boot", "boot0", "boot1f32"):
            if not os.path.isfile(os.path.join(legacy_dir, name)):
                raise WriterError(_("Falta o arquivo {} na pasta do boot legacy. Gere a EFI de novo.").format(name))
    if not os.path.isdir(os.path.join(efi_dir, "OC")):
        raise WriterError(_("A pasta EFI não tem a pasta OC. Gere a EFI de novo."))

    report("check", _("Conferindo o pendrive…"))
    _check_same_disk(disk_number, disk_name, disk_size)

    report("format", _("Apagando e formatando o pendrive em FAT32 (MBR)…"))
    _diskpart(disk_number, disk_size)
    letter = _drive_letter(disk_number)

    if legacy_dir:
        report("boot", _("Gravando o boot legacy (OpenDuet)…"))
        with open(os.path.join(legacy_dir, "boot0"), "rb") as f:
            boot0 = f.read()
        with open(os.path.join(legacy_dir, "boot1f32"), "rb") as f:
            boot1f32 = f.read()
        _write_pbr(letter, boot1f32)
        _write_mbr(disk_number, boot0)
        letter = _drive_letter(disk_number)

    report("copy", _("Copiando EFI e Recovery para o pendrive…"))
    _copy_payload(letter + ":\\", efi_dir, recovery_dir, legacy_dir)
    return letter


# ---------------------------------------------------------------------------
# Processo de administrador
# ---------------------------------------------------------------------------

def start_elevated(args, status_path):
    """Abre este módulo como administrador (janela do UAC). Devolve o handle do processo."""
    import ctypes
    from ctypes import wintypes

    class SHELLEXECUTEINFO(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.DWORD), ("fMask", wintypes.ULONG), ("hwnd", wintypes.HWND),
                    ("lpVerb", wintypes.LPCWSTR), ("lpFile", wintypes.LPCWSTR),
                    ("lpParameters", wintypes.LPCWSTR), ("lpDirectory", wintypes.LPCWSTR),
                    ("nShow", ctypes.c_int), ("hInstApp", wintypes.HINSTANCE), ("lpIDList", ctypes.c_void_p),
                    ("lpClass", wintypes.LPCWSTR), ("hkeyClass", wintypes.HKEY), ("dwHotKey", wintypes.DWORD),
                    ("hIcon", wintypes.HANDLE), ("hProcess", wintypes.HANDLE)]

    app_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    params = subprocess.list2cmdline(["-m", "app.usb_writer", "--status", status_path] + args)
    info = SHELLEXECUTEINFO()
    info.cbSize = ctypes.sizeof(info)
    info.fMask = 0x00000040  # SEE_MASK_NOCLOSEPROCESS
    info.lpVerb = "runas"
    info.lpFile = sys.executable
    info.lpParameters = params
    info.lpDirectory = app_dir
    info.nShow = 0  # escondido
    if not ctypes.windll.shell32.ShellExecuteExW(ctypes.byref(info)):
        error = ctypes.get_last_error() or ctypes.GetLastError()
        if error == 1223:  # o usuário clicou em "Não" no UAC
            raise WriterError(_("A gravação foi cancelada na janela de administrador. Nada foi apagado."))
        raise WriterError(_("Não consegui abrir a gravação como administrador (erro {}).").format(error))
    return info.hProcess


def wait_process(handle, timeout_ms=500):
    """True quando o processo terminou (e fecha o handle)."""
    import ctypes
    from ctypes import wintypes
    k32 = ctypes.windll.kernel32
    k32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    k32.WaitForSingleObject.restype = wintypes.DWORD
    if k32.WaitForSingleObject(handle, timeout_ms) != 0:
        return False
    k32.CloseHandle.argtypes = [wintypes.HANDLE]
    k32.CloseHandle(handle)
    return True


def read_status(path):
    """Linhas de status já escritas pelo processo de administrador."""
    try:
        with open(path, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]
    except (OSError, ValueError):
        return []


def _main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--status", required=True)
    parser.add_argument("--disk", type=int, required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--size", type=int, required=True)
    parser.add_argument("--efi", required=True)
    parser.add_argument("--recovery")
    parser.add_argument("--legacy")
    a = parser.parse_args(argv)

    def emit(**data):
        with open(a.status, "a", encoding="utf-8") as f:
            f.write(json.dumps(data, ensure_ascii=False) + "\n")

    try:
        letter = write(a.disk, a.name, a.size, a.efi, a.recovery or None, a.legacy or None,
                       report=lambda stage, text: emit(stage=stage, text=text))
    except WriterError as e:
        emit(error=str(e))
        return 1
    except Exception as e:  # erro inesperado: vai para a tela, não some
        emit(error=_("Erro inesperado: {}").format(e))
        return 1
    emit(done=True, letter=letter)
    return 0


if __name__ == "__main__":
    sys.exit(_main())
