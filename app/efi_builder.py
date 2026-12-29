"""Monta a pasta EFI do OpenCore.

Segue a mesma ordem do OpCore-Simplify (Customização → SMBIOS → ACPI →
kexts → config.plist), mas:
- tudo é baixado pelo nosso baixador, que confere cada arquivo;
- aplica as opções do app (kexts oficiais, Wi-Fi, menu de boot, VRAM);
- no fim, roda o ocvalidate oficial do OpenCore no config.plist.
"""

import copy
import datetime
import os
import re
import plistlib
import shutil
import stat
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field

from app import boot_extras, boot_picker, engine_bridge, igpu_vram, kext_download, kext_sources, usb_map, wifi_networks
from app.engine_bridge import EngineAbort, headless, strip_ansi

from Scripts import acpi_guru, hardware_customizer, kext_maestro, wifi_profile_extractor  # noqa: E402
from Scripts import config_prodigy  # noqa: E402
from Scripts import smbios as _smbios  # noqa: E402
from Scripts.datasets import acpi_patch_data, chipset_data  # noqa: E402
from app.i18n import _

OCBINARYDATA = ("acidanthera", "OcBinaryData")

NO_ACPI_WARNING = (_("O relatório veio sem a pasta ACPI. A EFI foi gerada sem os patches ACPI e provavelmente "
                   "não vai ligar o macOS. Gere o relatório de novo com o Hardware Sniffer, junto com a pasta ACPI."))


class BuildError(Exception):
    def __init__(self, message, log=""):
        super().__init__(message)
        self.log = log


class Cancelled(Exception):
    pass


@dataclass
class KextReport:
    name: str
    version: str
    tier: str
    verified: str
    url: str


@dataclass
class BuildResult:
    efi_dir: str
    smbios: dict
    kexts: list
    warnings: list = field(default_factory=list)
    bios_steps: list = field(default_factory=list)
    validation: str = ""
    valid: bool = False
    backup_dir: str = None
    log: str = ""
    extra_steps: list = field(default_factory=list)  # ajuste do som
    test_drivers: list = field(default_factory=list)  # [(peça, link)]
    legacy_dir: str = None  # arquivos do boot legacy (OpenDuet), só no modo PC antigo


# SIP parcial, igual em todos os PCs e versões do macOS: libera só kexts sem
# assinatura (0x1), arquivos do sistema (0x2) e a raiz modificada que o OCLP usa
# (0x800). O motor usava 030A0000, 430A0000 com NVIDIA e, até o Catalina,
# FF070000 ou FF030000, que desligam o SIP inteiro.
SIP_VALUE = bytes.fromhex("03080000")
NVRAM_GUID = "7C436110-AB2A-4BBB-A880-FE41995C9F82"


def _apply_sip(config):
    config["NVRAM"]["Add"][NVRAM_GUID]["csr-active-config"] = SIP_VALUE


def _extra_steps(report, config):
    """O que ainda depende do usuário depois de instalar o macOS."""
    steps = []
    nvram = config["NVRAM"]["Add"].get(NVRAM_GUID, {})
    used = re.search(r"\balcid=(\d+)", nvram.get("boot-args", ""))
    if used:
        others = [str(i) for i in engine_bridge.pick_codec_layout(report)[1]]
        if others:
            steps.append(_("Se o som não sair, troque o número em alcid={} no config.plist por um destes: {}.")
                         .format(used.group(1), ", ".join(others)))
    return steps


STEPS = [
    _("Baixando o OpenCore"),
    _("Baixando ícones e drivers (OcBinaryData)"),
    _("Lendo as tabelas ACPI"),
    _("Baixando e conferindo as kexts"),
    _("Gerando o config.plist"),
    _("Aplicando as suas opções"),
    _("Conferindo com o ocvalidate"),
]


APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _writable(folder):
    try:
        os.makedirs(folder, exist_ok=True)
        probe = os.path.join(folder, ".hbf-teste-escrita")
        with open(probe, "w") as f:
            f.write("ok")
        os.remove(probe)
        return True
    except OSError:
        return False


def default_output_parent():
    """Pasta do próprio app (onde fica o Iniciar...bat): a EFI sai em <pasta do app>/EFI.

    Se a pasta do app não aceitar gravação (ex.: dentro de Arquivos de Programas),
    usa Downloads/Hackintosh Builder Free.
    """
    if _writable(APP_DIR):
        return APP_DIR
    return os.path.join(os.path.expanduser("~"), "Downloads", "Hackintosh Builder Free")


# ---------------------------------------------------------------- utilidades

def _platform_binary(folder, base):
    if sys.platform == "win32":
        name = base + ".exe"
    elif sys.platform.startswith("linux"):
        name = base + ".linux"
    else:
        name = base
    path = os.path.join(folder, name)
    if os.path.exists(path) and os.name != "nt":
        os.chmod(path, os.stat(path).st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)
    return path if os.path.exists(path) else None


def _fetch_ocbinarydata(work, cancel):
    """Baixa o OcBinaryData num commit fixo (anotado no relatório)."""
    commit = kext_download._get_json("{}/repos/{}/{}/commits/master".format(kext_download.API, *OCBINARYDATA))
    sha = commit["sha"]
    url = "https://github.com/{}/{}/archive/{}.zip".format(*OCBINARYDATA, sha)
    dest = os.path.join(str(kext_download.cache_dir()), "OcBinaryData-{}.zip".format(sha[:12]))
    if not os.path.exists(dest):
        kext_download._download(url, dest, cancel)
    out = os.path.join(work, "ocbd")
    shutil.unpack_archive(dest, out, "zip")
    root = os.path.join(out, os.listdir(out)[0])
    return root, sha


def _copy_tree(src, dst):
    shutil.copytree(src, dst, dirs_exist_ok=True)


def bios_requirements(original_report, customized):
    """Ajustes de BIOS (mesma regra do OpCore-Simplify, em português)."""
    steps = []
    org_fw = original_report.get("BIOS", {}).get("Firmware Type", "Unknown")
    fw = customized.get("BIOS", {}).get("Firmware Type", "Unknown")
    if org_fw in ("BIOS", "Legacy") and fw == "UEFI":
        steps.append(_("Ative o modo UEFI e desligue o Legacy/CSM."))
    if fw == "Legacy":
        steps.append(_("Deixe o boot em modo Legacy/CSM e coloque o pendrive em primeiro na ordem de boot "
                       "(ou escolha o pendrive no menu de boot da placa, geralmente F8, F11 ou F12)."))
    if customized.get("BIOS", {}).get("Secure Boot", "Unknown") != "Disabled":
        steps.append(_("Desligue o Secure Boot."))
    mb = customized.get("Motherboard", {})
    if mb.get("Platform") == "Desktop" and mb.get("Chipset") in chipset_data.IntelChipsets[112:]:
        rebar = any(g.get("Resizable BAR", "Disabled") == "Enabled" for g in customized.get("GPU", {}).values())
        if not rebar:
            steps.append(_("Ative o “Above 4G Decoding”."))
            steps.append(_("Desligue o “Resizable BAR” / “Smart Access Memory”."))
    return steps


# ---------------------------------------------------------------- montagem

def build(compat, option, options, acpi_dir=None, output_parent=None, progress=None, cancel=None):
    """Gera a EFI. `progress(indice_da_etapa, texto)` informa o andamento."""
    progress = progress or (lambda i, text: None)
    cancel = cancel or (lambda: False)
    output_parent = output_parent or default_output_parent()
    macos_version = option.darwin
    darwin = engine_bridge.darwin_major(macos_version)
    log_parts = []
    warnings = []

    def check():
        if cancel():
            raise Cancelled()

    work = tempfile.mkdtemp(prefix="hbf-efi-")
    try:
        # 1. OpenCore oficial
        progress(0, STEPS[0])
        oc_zip = kext_download.fetch("OpenCore", kext_sources.OPENCORE, cancel=cancel)
        oc_root = os.path.join(work, "opencore")
        shutil.unpack_archive(oc_zip.path, oc_root, "zip")
        result_root = os.path.join(work, "result")
        efi_dir = os.path.join(result_root, "EFI")
        _copy_tree(os.path.join(oc_root, "X64", "EFI"), efi_dir)
        oc_dir = os.path.join(efi_dir, "OC")
        config_path = os.path.join(oc_dir, "config.plist")
        shutil.copy2(os.path.join(oc_root, "Docs", "Sample.plist"), config_path)
        macserial = _platform_binary(os.path.join(oc_root, "Utilities", "macserial"), "macserial")
        ocvalidate = _platform_binary(os.path.join(oc_root, "Utilities", "ocvalidate"), "ocvalidate")
        if not macserial:
            raise BuildError(_("Não achei o macserial dentro do OpenCore baixado."))
        check()

        # 2. OcBinaryData (ícones, fontes e drivers HFS/APFS)
        progress(1, STEPS[1])
        ocbd_root, ocbd_sha = _fetch_ocbinarydata(work, cancel)
        _copy_tree(os.path.join(ocbd_root, "Resources"), os.path.join(oc_dir, "Resources"))
        _copy_tree(os.path.join(ocbd_root, "Drivers"), os.path.join(oc_dir, "Drivers"))
        log_parts.append("OcBinaryData: commit {}".format(ocbd_sha))
        check()

        # 3–5. Motor: customização, SMBIOS, ACPI, kexts e config.plist
        legacy = bool(options.get("legacy_boot"))
        answer = engine_bridge.engine_answers(options.get("wifi", engine_bridge.WIFI_AUTO), darwin, legacy,
                                              compat.report)
        report = copy.deepcopy(compat.report)
        customizer = hardware_customizer.HardwareCustomizer()
        maestro = kext_maestro.KextMaestro()
        smbios = _smbios.SMBIOS()
        smbios.check_macserial = lambda retry_count=0: macserial
        acpi_patches = copy.deepcopy(acpi_patch_data.patches)

        saved_profiles = wifi_profile_extractor.WifiProfileExtractor.get_profiles
        # Nunca lemos as redes salvas deste computador: só as que você digitou.
        wifi_profile_extractor.WifiProfileExtractor.get_profiles = lambda self: []
        try:
            with headless(answer) as log:
                customized, disabled, needs_oclp = customizer.hardware_customization(report, macos_version)
                engine_bridge.keep_community_devices(disabled, macos_version)
                smbios_model = smbios.select_smbios_model(customized, macos_version)

                guru = None
                progress(2, STEPS[2])
                if acpi_dir and os.path.isdir(acpi_dir):
                    guru = acpi_guru.ACPIGuru()
                    guru.patches = acpi_patches
                    guru.smbios = smbios
                    guru.read_acpi_tables(acpi_dir)
                    if guru._ensure_dsdt():
                        guru.select_acpi_patches(customized, disabled)
                    else:
                        guru = None
                        warnings.append(_("Não consegui ler o DSDT da pasta ACPI. A EFI foi gerada sem os patches ACPI."))
                else:
                    warnings.append(NO_ACPI_WARNING)
                check()

                needs_oclp = maestro.select_required_kexts(customized, macos_version, needs_oclp,
                                                           guru.patches if guru else acpi_patches)
                smbios.smbios_specific_options(customized, smbios_model, macos_version,
                                               guru.patches if guru else acpi_patches, maestro)

                # Política de kexts oficiais
                keep = set(options.get("keep_community", []))
                chosen = [k for k in maestro.kexts if k.checked]
                items, removed = engine_bridge.apply_official_policy(
                    chosen, options.get("official_only", True), keep)
                removed_names = {n for n, _ in removed} | {i.replaced_from for i in items if i.replaced_from}
                for k in maestro.kexts:
                    if k.name in removed_names:
                        k.checked = False
                for name, why in removed:
                    warnings.append(_("{} ficou de fora: {}").format(name, why))

                # 3. Kexts (precisa do resultado acima)
                progress(3, STEPS[3])
                kexts_dir = os.path.join(oc_dir, "Kexts")
                os.makedirs(kexts_dir, exist_ok=True)
                kext_reports = _install_kexts(items, darwin, kexts_dir, work, cancel)

                # 4. ACPI
                config = plistlib.load(open(config_path, "rb"))
                config["ACPI"]["Add"], config["ACPI"]["Delete"], config["ACPI"]["Patch"] = [], [], []
                if guru:
                    guru.hardware_report = customized
                    guru.disabled_devices = disabled
                    guru.acpi_directory = os.path.join(oc_dir, "ACPI")
                    guru.smbios_model = smbios_model
                    guru.lpc_bus_device = guru.get_lpc_name()
                    for patch in guru.patches:
                        if not patch.checked:
                            continue
                        if patch.name == "BATP":
                            patch.checked = getattr(guru, patch.function_name)()
                            continue
                        loaded = getattr(guru, patch.function_name)()
                        if isinstance(loaded, dict):
                            config["ACPI"]["Add"].extend(loaded.get("Add", []))
                            config["ACPI"]["Delete"].extend(loaded.get("Delete", []))
                            config["ACPI"]["Patch"].extend(loaded.get("Patch", []))
                    config["ACPI"]["Patch"] = guru.apply_acpi_patches(guru.dsdt_patches + config["ACPI"]["Patch"])

                # 5. config.plist
                progress(4, STEPS[4])
                config["Kernel"]["Add"] = maestro.load_kexts(customized, macos_version, kexts_dir)
                prodigy = config_prodigy.ConfigProdigy()
                prodigy.smbios = smbios
                prodigy.genarate(customized, disabled, smbios_model, macos_version, needs_oclp,
                                 maestro.kexts, config)
        finally:
            wifi_profile_extractor.WifiProfileExtractor.get_profiles = saved_profiles
        log_parts.append(strip_ansi(log.getvalue()))
        check()

        # 6. Nossas opções
        progress(5, STEPS[5])
        networks = options.get("wifi_networks") or []
        itlwm_path = os.path.join(kexts_dir, "itlwm.kext")
        if os.path.isdir(itlwm_path):
            wifi_networks.apply_to_kext(itlwm_path, networks)  # sempre tira as redes de teste
        elif networks:
            warnings.append(_("As redes Wi-Fi não foram gravadas porque a itlwm não está na EFI."))

        picker = options.get("boot_picker") or boot_picker.BootPickerOptions()
        boot_picker.apply_to_config(config, picker)
        problems = boot_picker.prepare_resources(oc_dir, picker)
        extras = options.get("boot_extras") or boot_extras.BootExtras()
        if legacy:
            # Sem UEFI não há entradas de boot na NVRAM para proteger.
            extras = boot_extras.BootExtras(internal_disks=extras.internal_disks, protect_boot=False)
        boot_extras.apply_to_config(config, extras)
        warnings.extend(problems)

        vram = options.get("igpu_vram_mb")
        if vram:
            found = igpu_vram.find_igpu(customized)
            path = found[1].get("PCI Path", "PciRoot(0x0)/Pci(0x2,0x0)") if found else None
            if path and not igpu_vram.apply_to_device_properties(config["DeviceProperties"]["Add"], path, vram):
                warnings.append(_("A VRAM não foi alterada porque a Intel integrada não está ligada a uma tela."))

        usb_map_result = _apply_usb_map(options.get("usb_map"), kexts_dir, config, kext_reports)
        if usb_map_result:
            warnings.append(usb_map_result)

        _use_hfsplus_legacy_if_needed(customized, config)
        _apply_sip(config)
        _cleanup(oc_dir, config)
        with open(config_path, "wb") as f:
            plistlib.dump(config, f)

        # 7. ocvalidate
        progress(6, STEPS[6])
        validation, valid = _validate(ocvalidate, config_path)
        validation = validation.replace(config_path, "EFI/OC/config.plist")

        info = config["PlatformInfo"]["Generic"]
        smbios_info = {
            "model": info.get("SystemProductName"),
            "serial": info.get("SystemSerialNumber"),
            "mlb": info.get("MLB"),
            "uuid": info.get("SystemUUID"),
        }

        # Entrega na pasta final (guarda a EFI anterior, se houver)
        os.makedirs(output_parent, exist_ok=True)
        final = os.path.join(output_parent, "EFI")
        backup = None
        if os.path.exists(final):
            stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
            backup = os.path.join(output_parent, _("EFI.anterior-") + stamp)
            n = 2
            while os.path.exists(backup):
                backup = os.path.join(output_parent, _("EFI.anterior-{}-{}").format(stamp, n))
                n += 1
            os.replace(final, backup)
        shutil.move(efi_dir, final)

        legacy_dir = None
        if legacy:
            legacy_dir = _copy_legacy_boot(oc_root, output_parent)
        # Não deixa arquivos de boot legacy de uma EFI antiga ao lado da nova.
        for name in LEGACY_DIR_NAMES:
            if legacy_dir is None or name != os.path.basename(legacy_dir):
                shutil.rmtree(os.path.join(output_parent, name), ignore_errors=True)

        return BuildResult(
            efi_dir=final, smbios=smbios_info, kexts=kext_reports, warnings=warnings,
            bios_steps=bios_requirements(compat.report, customized),
            extra_steps=_extra_steps(compat.report, config),
            test_drivers=engine_bridge.community_drivers(compat.report, macos_version),
            validation=validation, valid=valid, backup_dir=backup,
            log="\n".join(log_parts), legacy_dir=legacy_dir)
    except EngineAbort as abort:
        raise BuildError(_("O motor parou: {}").format(abort), abort.log) from abort
    except kext_download.KextDownloadError as e:
        raise BuildError(str(e), "\n".join(log_parts)) from e
    finally:
        shutil.rmtree(work, ignore_errors=True)


USB_MAP_VERIFIED = "mapa"

LEGACY_DIR = _("Boot legacy")
LEGACY_DIR_NAMES = ("Boot legacy", "Legacy boot")  # os dois idiomas: o usuário pode trocar entre gerar e gravar
LEGACY_FILES = {"boot": "bootX64", "boot0": "boot0", "boot1f32": "boot1f32"}
LEGACY_README = _("""Boot legacy (OpenDuet) para PCs sem UEFI

Estes arquivos vêm do OpenCore oficial (Utilities/LegacyBoot).
- boot: vai na raiz do pendrive, ao lado das pastas EFI e com.apple.recovery.boot.
- boot0: código de boot gravado no primeiro setor do pendrive (MBR).
- boot1f32: código de boot gravado no primeiro setor da partição FAT32.

O jeito fácil: use a etapa Gravar pendrive do Hackintosh Builder Free, que formata o
pendrive e grava tudo sozinha. Para fazer à mão, veja Utilities/LegacyBoot/README.md
dentro do zip do OpenCore.
""")


def _copy_legacy_boot(oc_root, output_parent):
    """Copia os arquivos do OpenDuet para a pasta "Boot legacy" ao lado da EFI."""
    src = os.path.join(oc_root, "Utilities", "LegacyBoot")
    dst = os.path.join(output_parent, LEGACY_DIR)
    shutil.rmtree(dst, ignore_errors=True)
    os.makedirs(dst)
    for name, original in LEGACY_FILES.items():
        path = os.path.join(src, original)
        if not os.path.isfile(path):
            raise BuildError(_("Não achei {} dentro do OpenCore baixado.").format(original))
        shutil.copy2(path, os.path.join(dst, name))
    with open(os.path.join(dst, _("LEIA-ME.txt")), "w", encoding="utf-8") as f:
        f.write(LEGACY_README)
    return dst


def _apply_usb_map(usbmap, kexts_dir, config, kext_reports):
    """Troca a UTBDefault pelo UTBMap.kext feito na etapa Mapear USB. Devolve um aviso ou None."""
    if usbmap is None:
        return None
    if not os.path.isdir(os.path.join(kexts_dir, "USBToolBox.kext")):
        return _("O mapa USB não foi usado porque a kext USBToolBox não está na EFI.")
    try:
        usbmap.build_kext(kexts_dir)
    except usb_map.UsbMapError as e:
        return _("O mapa USB não foi usado: {}").format(e)
    entry = next((k for k in config["Kernel"]["Add"] if k.get("BundlePath") == "UTBDefault.kext"), None)
    if entry is None:
        index = next((i + 1 for i, k in enumerate(config["Kernel"]["Add"])
                      if k.get("BundlePath") == "USBToolBox.kext"), len(config["Kernel"]["Add"]))
        entry = {"Arch": "Any", "Enabled": True, "MaxKernel": "", "MinKernel": ""}
        config["Kernel"]["Add"].insert(index, entry)
    entry.update({"BundlePath": "UTBMap.kext", "Comment": _("Mapa USB feito no Windows"),
                  "ExecutablePath": "", "PlistPath": "Contents/Info.plist"})
    shutil.rmtree(os.path.join(kexts_dir, "UTBDefault.kext"), ignore_errors=True)
    kext_reports[:] = [k for k in kext_reports if k.name != "UTBDefault"]
    kext_reports.append(KextReport("UTBMap", _("seu mapa"), kext_sources.AUTOR, USB_MAP_VERIFIED, ""))
    return None


def _install_kexts(items, darwin, kexts_dir, work, cancel):
    """Baixa, confere e copia cada kext. Uma fonte com várias kexts baixa uma vez só."""
    reports = []
    downloads = {}
    extract_root = os.path.join(work, "kexts")
    os.makedirs(extract_root, exist_ok=True)
    for item in items:
        if cancel():
            raise Cancelled()
        source = item.source
        if source is None:
            raise BuildError(_("{} não tem fonte cadastrada.").format(item.name))
        key = (source.kind, source.owner, source.repo, source.asset, source.tag, source.path, source.url,
               item.name if item.name == "AirportItlwm" else None)
        if key not in downloads:
            got = kext_download.fetch(item.name, source, darwin, cancel)
            downloads[key] = (got, kext_download.extract(got, extract_root))
        got, bundles = downloads[key]
        bundle = source.bundle or item.name
        path = bundles.get(bundle)
        if path is None:
            raise BuildError(_("O arquivo de {} não tem {}.kext dentro.").format(item.name, bundle))
        shutil.copytree(path, os.path.join(kexts_dir, bundle + ".kext"), dirs_exist_ok=True)
        reports.append(KextReport(item.name, got.version, item.tier, got.verified, got.url))
    return reports


def needs_hfsplus_legacy(report):
    """Processador sem a instrução RDRAND (Intel Sandy Bridge ou mais antigo, Core 2 incluído).

    O HfsPlus.efi da Apple usa RDRAND e trava esses processadores logo no boot
    (testado numa máquina virtual com CPU Penryn). O motor só troca pelo
    HfsPlusLegacy.efi nas gerações que conhece (até Nehalem); Core 2 fica de fora
    da lista dele, então decidimos aqui: Intel que não está entre Ivy Bridge e as
    mais novas usa o HfsPlusLegacy.
    """
    from Scripts.datasets import cpu_data
    cpu = report.get("CPU", {})
    if "Intel" not in (cpu.get("Manufacturer") or ""):
        return False
    codename = (cpu.get("Codename") or "").strip()
    newer = cpu_data.IntelCPUGenerations[:64]  # Arrow Lake ... Ivy Bridge-E (todos têm RDRAND)
    # Compara pelo começo do nome: o relatório pode dizer "Haswell" e a lista "Haswell-E".
    known_new = codename and any(g.startswith(codename) or codename.startswith(g) for g in newer)
    return not known_new


def _use_hfsplus_legacy_if_needed(report, config):
    if not needs_hfsplus_legacy(report):
        return
    for driver in config["UEFI"]["Drivers"]:
        if driver.get("Path") == "HfsPlus.efi":
            driver["Path"] = "HfsPlusLegacy.efi"


def _cleanup(oc_dir, config):
    """Tira drivers, ferramentas, sons e temas que o config.plist não usa."""
    used_drivers = {d.get("Path") for d in config["UEFI"]["Drivers"]}
    drivers_dir = os.path.join(oc_dir, "Drivers")
    for f in os.listdir(drivers_dir):
        if f.endswith(".efi") and f not in used_drivers:
            os.remove(os.path.join(drivers_dir, f))
    used_tools = {t.get("Path") for t in config["Misc"]["Tools"]}
    tools_dir = os.path.join(oc_dir, "Tools")
    if os.path.isdir(tools_dir):
        for f in os.listdir(tools_dir):
            if f.endswith(".efi") and f not in used_tools:
                os.remove(os.path.join(tools_dir, f))
    audio = os.path.join(oc_dir, "Resources", "Audio")
    if os.path.isdir(audio):
        shutil.rmtree(audio)
    variant = config["Misc"]["Boot"].get("PickerVariant", "Auto")
    image_dir = os.path.join(oc_dir, "Resources", "Image")
    keep_top = variant.split("\\")[0] if variant not in ("Auto", "Default") else "Acidanthera"
    for top in os.listdir(image_dir):
        full = os.path.join(image_dir, top)
        if os.path.isdir(full) and top != keep_top:
            shutil.rmtree(full)


def _validate(ocvalidate, config_path):
    if not ocvalidate:
        return _("ocvalidate não disponível neste sistema."), False
    try:
        out = subprocess.run([ocvalidate, config_path], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as e:
        return _("Não consegui rodar o ocvalidate: {}").format(e), False
    text = (out.stdout + out.stderr).strip()
    return text, out.returncode == 0 and "No issues found" in text
