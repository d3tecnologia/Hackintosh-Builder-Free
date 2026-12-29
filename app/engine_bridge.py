"""Ponte entre a interface gráfica e o motor do OpCore-Simplify (pasta engine/).

O motor original foi feito para o terminal: limpa a tela, imprime texto e
espera o usuário apertar Enter. Aqui ele roda "sem cabeça": a saída é
capturada como log, as pausas são puladas e as saídas forçadas do programa
viram uma exceção que a interface pode mostrar.
"""

import contextlib
import io
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from app.i18n import _

ENGINE_DIR = Path(__file__).resolve().parent.parent / "engine"
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from Scripts import utils as _engine_utils  # noqa: E402
from Scripts import report_validator  # noqa: E402

_ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def strip_ansi(text):
    return _ANSI.sub("", text)


class EngineAbort(Exception):
    """O motor pediu para encerrar (por exemplo: hardware não suportado)."""

    def __init__(self, log):
        super().__init__(log.strip().splitlines()[-1] if log.strip() else _("Operação cancelada pelo motor."))
        self.log = log


@contextlib.contextmanager
def headless(answer=None):
    """Roda código do motor sem terminal. Entrega um buffer com o log.

    `answer(prompt, log)` responde às perguntas do motor (padrão: Enter vazio).
    Se a mesma pergunta voltar muitas vezes, o motor estaria em loop: paramos.
    """
    buf = io.StringIO()
    asked = {}
    U = _engine_utils.Utils
    saved = {name: getattr(U, name) for name in ("head", "adjust_window_size", "request_input", "exit_program")}

    def head(self, text=None, width=68, resize=True):
        print("== {} ==".format(text or self.script_name))

    def exit_program(self):
        raise EngineAbort(strip_ansi(buf.getvalue()))

    U.head = head
    U.adjust_window_size = lambda self, content="": None
    def request_input(self, prompt=""):
        prompt = strip_ansi(prompt)
        asked[prompt] = asked.get(prompt, 0) + 1
        if asked[prompt] > 5:
            print(_("Pergunta sem resposta válida: ") + prompt)
            raise EngineAbort(strip_ansi(buf.getvalue()))
        reply = answer(prompt, strip_ansi(buf.getvalue())) if answer else ""
        return reply if reply is not None else ""

    U.request_input = request_input
    U.exit_program = exit_program
    try:
        with contextlib.redirect_stdout(buf):
            yield buf
    finally:
        for name, func in saved.items():
            setattr(U, name, func)


@dataclass
class ReportResult:
    path: str
    valid: bool
    errors: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    data: dict = None
    acpi_dir: str = None


def load_report(path):
    """Valida um Report.json do Hardware Sniffer com o validador do motor."""
    path = os.path.abspath(path)
    validator = report_validator.ReportValidator()
    with headless():
        is_valid, errors, warnings, data = validator.validate_report(path)
    acpi_dir = os.path.join(os.path.dirname(path), "ACPI")
    return ReportResult(
        path=path,
        valid=bool(is_valid and not errors),
        errors=list(errors),
        warnings=list(warnings),
        data=data,
        acpi_dir=acpi_dir if os.path.isdir(acpi_dir) else None,
    )


def summarize(data):
    """Resumo amigável do relatório: lista de (categoria, [linhas])."""
    if not data:
        return []
    out = []

    mb = data.get("Motherboard", {})
    bios = data.get("BIOS", {})
    out.append((_("Placa-mãe"), [
        _("{} — chipset {}").format(mb.get("Name", "?"), mb.get("Chipset", "?")),
        _("Tipo: {}").format(_("Notebook") if mb.get("Platform") == "Laptop" else "Desktop"),
        _("Firmware: {} · Secure Boot: {}").format(
            bios.get("Firmware Type", "?"),
            _("ligado") if bios.get("Secure Boot") == "Enabled" else _("desligado")),
    ]))

    cpu = data.get("CPU", {})
    out.append((_("Processador"), [
        cpu.get("Processor Name", "?"),
        _("{} · {} núcleos").format(cpu.get("Codename", "?"), cpu.get("Core Count", "?")),
    ]))

    def devices(key, title, describe):
        items = data.get(key) or {}
        if items:
            out.append((title, [describe(name, props) for name, props in items.items()]))

    devices("GPU", _("Vídeo"), lambda n, p: "{} ({}, {})".format(
        n, _("integrada") if p.get("Device Type") == "Integrated GPU" else _("dedicada"), p.get("Codename", "?")))
    devices("Network", _("Rede"), lambda n, p: "{} [{}]".format(n, p.get("Device ID", "?")))
    devices("Sound", _("Áudio"), lambda n, p: n)
    devices("Bluetooth", "Bluetooth", lambda n, p: n)
    devices("Storage Controllers", _("Armazenamento"), lambda n, p: ", ".join(p.get("Disk Drives") or []) or n)
    devices("Input", _("Entrada"), lambda n, p: n)
    return out


def is_legacy_firmware(data):
    """O relatório diz que o PC ligou em modo BIOS legacy (sem UEFI)."""
    return (data or {}).get("BIOS", {}).get("Firmware Type") in ("BIOS", "Legacy")


def preflight_warnings(data):
    """Avisos que o usuário precisa resolver na BIOS antes de instalar."""
    if not data:
        return []
    notes = []
    bios = data.get("BIOS", {})
    if bios.get("Secure Boot") == "Enabled":
        notes.append(_("Desligue o Secure Boot na BIOS antes de iniciar o macOS."))
    if is_legacy_firmware(data):
        notes.append(_("O PC está em modo BIOS legacy (sem UEFI). Tudo bem: na etapa Opções a EFI já vem "
                       "no modo PC antigo, e a etapa Gravar pendrive prepara o pendrive para dar boot assim."))
    return notes


# ---------------------------------------------------------------------------
# Compatibilidade
# ---------------------------------------------------------------------------

import copy  # noqa: E402
import types  # noqa: E402

from Scripts import compatibility_checker  # noqa: E402
from Scripts.datasets import codec_layouts, os_data, pci_data  # noqa: E402

# A checagem original espera 0,25 s entre as peças só para o efeito no terminal.
compatibility_checker.time = types.SimpleNamespace(sleep=lambda seconds: None)

CATEGORY_NAMES = {
    "CPU": _("Processador"),
    "GPU": _("Vídeo"),
    "Sound": _("Áudio"),
    "Biometric": _("Biometria"),
    "Network": _("Rede"),
    "Storage Controllers": _("Armazenamento"),
    "Bluetooth": "Bluetooth",
    "SD Controller": _("Leitor de cartão SD"),
}

# Mensagens de bloqueio do motor, traduzidas.
_FATAL_MESSAGES = [
    ("Missing required SSE4", _("Seu processador não tem as instruções SSE4.x. "
     "Versões do macOS mais novas que a Sierra (10.12) não rodam nele.")),
    ("No GPU found", _("O relatório não tem nenhuma placa de vídeo. Gere o relatório de novo.")),
    ("without a supported GPU", _("Nenhuma placa de vídeo deste PC funciona no macOS. "
     "Sem vídeo compatível não é possível instalar.")),
    ("No storage controller found", _("O relatório não tem controladora de disco. Gere o relatório de novo.")),
    ("Intel VMD", _("A controladora Intel VMD não funciona no macOS. Desligue o VMD na BIOS "
     "e gere um relatório novo.")),
    ("No compatible storage controller", _("Nenhum SSD/disco deste PC funciona no macOS. "
     "Considere um SSD NVMe compatível (os Western Digital costumam funcionar bem).")),
]


class CompatibilityError(Exception):
    def __init__(self, message, log):
        super().__init__(message)
        self.log = log


def darwin_major(version):
    return int(str(version).split(".")[0])


def macos_name(darwin_version):
    return os_data.get_macos_name_by_darwin(str(darwin_version)) or "Darwin {}".format(darwin_version)


def short_macos_name(darwin_version):
    """'macOS Sequoia 15' -> 'Sequoia'."""
    for info in os_data.macos_versions:
        if info.darwin_version == darwin_major(darwin_version):
            return info.name
    return str(darwin_version)


# Peças que só funcionam com um driver da comunidade, instalado pelo usuário
# depois do macOS. O app não põe esses drivers na EFI: só avisa e dá o link.
MODERN_NVIDIA = ("Turing", "Ampere", "Ada Lovelace", "Blackwell")
NVIDIA_DRIVER_URL = "https://github.com/HighDelay/nvidia-macos-driver-nvk"
# Intel BE200/BE202. A itlwm oficial (2.3.0) ainda não tem este ID.
INTEL_WIFI7_IDS = ("8086-272B",)
INTEL_WIFI7_URL = "https://github.com/Ersiter/Eric-AirportItlwm"
INTEL_WIFI7_DARWIN = (24, 25)  # Sequoia e Tahoe: versões com build publicada


def community_driver(category, props, darwin):
    """Link do driver da comunidade de que a peça precisa nesta versão, ou None."""
    major = darwin_major(darwin)
    if category == "GPU":
        compat = props.get("Compatibility") or (None, None)
        if (props.get("Codename") in MODERN_NVIDIA and compat[0]
                and _parse(compat[-1]) <= _parse(darwin) <= _parse(compat[0])):
            return NVIDIA_DRIVER_URL
    elif category == "Network":
        if (props.get("Device ID") in INTEL_WIFI7_IDS
                and INTEL_WIFI7_DARWIN[0] <= major <= INTEL_WIFI7_DARWIN[-1]):
            return INTEL_WIFI7_URL
    return None


def community_drivers(report, darwin):
    """[(peça, link)] das peças que precisam de um driver da comunidade."""
    return [(name, url) for key in ("GPU", "Network")
            for name, props in report.get(key, {}).items()
            if not props.get("Laptop dGPU")
            for url in [community_driver(key, props, darwin)] if url]


def keep_community_devices(disabled, darwin):
    """Tira da lista de desativadas as placas que têm driver da comunidade.

    Se a EFI desligasse a placa, o driver instalado depois não a encontraria.
    """
    for key, props in list(disabled.items()):
        if community_driver("Network", props, darwin):
            del disabled[key]


def unsupported_intel_wifi(report):
    """Nome do Wi-Fi Intel que a itlwm não atende, ou None."""
    for name, props in report.get("Network", {}).items():
        device_id = props.get("Device ID", "")
        if (device_id.startswith("8086-") and device_id not in pci_data.IntelWiFiIDs
                and any(w in name.lower() for w in ("wi-fi", "wifi", "wireless"))):
            return name
    return None


@dataclass
class DeviceStatus:
    category: str
    name: str
    status: str  # ok | limited | oclp | unsupported
    detail: str
    compat: tuple = None   # (máxima, mínima)
    oclp: tuple = None     # (máxima, mínima)
    laptop_dgpu: bool = False
    community: tuple = None  # (chave do relatório, dados), se há driver da comunidade

    def outcome(self, darwin):
        """O que acontece com a peça na versão escolhida (mesma regra do HardwareCustomizer)."""
        v = _parse(darwin)
        if self.community and community_driver(*self.community, darwin):
            return "community"
        if self.oclp and _parse(self.oclp[-1]) <= v <= _parse(self.oclp[0]):
            return "oclp"
        if self.compat and self.compat[0] and _parse(self.compat[-1]) <= v <= _parse(self.compat[0]):
            return "works"
        return "disabled"


def _parse(version):
    return tuple(int(x) for x in str(version).split("."))


@dataclass
class MacOSOption:
    darwin: str        # formato do motor, ex.: "24.99.99"
    name: str          # ex.: "macOS Sequoia 15"
    needs_oclp: bool
    suggested: bool
    beta: bool


@dataclass
class CompatResult:
    report: dict
    native: tuple       # (mínima, máxima)
    oclp: tuple         # (máxima, mínima) ou None
    suggested: str
    devices: list
    versions: list
    log: str


def _range_text(compat):
    max_v, min_v = compat
    lowest = darwin_major(os_data.get_lowest_darwin_version())
    latest = darwin_major(os_data.get_latest_darwin_version())
    if darwin_major(min_v) > lowest and darwin_major(max_v) < latest:
        return _("Do {} ao {}").format(short_macos_name(min_v), short_macos_name(max_v))
    if darwin_major(min_v) > lowest:
        return _("A partir do {}").format(short_macos_name(min_v))
    return _("Até o {}").format(short_macos_name(max_v))


def _device_status(category, name, props, laptop_dgpu=False):
    compat = props.get("Compatibility")
    if not compat:
        return None
    oclp = props.get("OCLP Compatibility")
    if laptop_dgpu:
        return DeviceStatus(category, name, "unsupported",
                            _("Vídeo dedicado de notebook (Optimus) não funciona no macOS. Será desativado "
                            "e a imagem fica com o vídeo integrado."), compat, None, True)
    if compat == (None, None) or not compat[0]:
        if oclp:
            return DeviceStatus(category, name, "oclp",
                                _("Só com o OpenCore Legacy Patcher: ") + _range_text(oclp), compat, oclp)
        return DeviceStatus(category, name, "unsupported", _("Não funciona no macOS. Será desativado."), compat)
    detail = _range_text(compat)
    latest = darwin_major(os_data.get_latest_darwin_version())
    if oclp:
        rng = _range_text(oclp)
        detail += _(" · com OCLP: ") + rng[0].lower() + rng[1:]
    status = "limited" if darwin_major(compat[0]) < latest else "ok"
    return DeviceStatus(category, name, status, detail, compat, oclp)


def _mark_community(status, key, props):
    """Troca o texto das peças que dependem de um driver da comunidade."""
    if key == "GPU" and props.get("Codename") in MODERN_NVIDIA and status.compat[0]:
        status.detail = _("Atualmente compatível com drivers de teste. {}. "
                          "Você instala o driver depois do macOS, e ele ainda pode falhar."
                          ).format(_range_text(status.compat))
    elif key == "Network" and props.get("Device ID") in INTEL_WIFI7_IDS:
        status.detail = _("Atualmente compatível com drivers de teste. Só no Sequoia e no Tahoe. "
                          "Você instala o driver depois do macOS, e ele ainda pode falhar.")
    else:
        return
    status.status = "limited"
    status.community = (key, props)


def _is_laptop_dgpu(report, props):
    """Placa dedicada em notebook com vídeo integrado compatível (Optimus/híbrido)."""
    if props.get("Laptop dGPU"):
        return True
    if report.get("Motherboard", {}).get("Platform") != "Laptop":
        return False
    if props.get("Device Type") != "Discrete GPU":
        return False
    return any(
        p.get("Device Type") == "Integrated GPU" and p.get("Compatibility", (None, None))[0]
        for p in report.get("GPU", {}).values()
    )


def check_compatibility(report_data):
    """Roda o CompatibilityChecker do motor numa cópia do relatório."""
    report = copy.deepcopy(report_data)
    checker = compatibility_checker.CompatibilityChecker()
    try:
        with headless() as log:
            report, native, oclp, suggested = checker.check_compatibility(report)
    except EngineAbort as abort:
        message = next((pt for key, pt in _FATAL_MESSAGES if key in abort.log),
                       _("O motor parou: ") + str(abort))
        raise CompatibilityError(message, abort.log)

    # Melhoria nossa: em notebook, a placa dedicada (Optimus) nunca funciona no macOS.
    # Marcamos como incompatível no relatório (assim as próximas etapas a desativam)
    # e recalculamos a sugestão e a faixa do OCLP sem ela.
    laptop_dgpus = [p for p in report.get("GPU", {}).values() if _is_laptop_dgpu(report, p)]
    if laptop_dgpus:
        for props in laptop_dgpus:
            props["Laptop dGPU"] = True
            props["Compatibility"] = (None, None)
            props.pop("OCLP Compatibility", None)
        checker.hardware_report = report
        suggested = checker.get_suggested_macos_version()
        ranges = [p["OCLP Compatibility"] for k in ("GPU", "Network")
                  for p in report.get(k, {}).values() if p.get("OCLP Compatibility")]
        oclp = (max((r[0] for r in ranges), key=_parse), min((r[-1] for r in ranges), key=_parse)) if ranges else None

    devices = []
    for key, title in CATEGORY_NAMES.items():
        section = report.get(key)
        if not section:
            continue
        if key == "CPU":
            st = _device_status(title, section.get("Processor Name", "CPU"), section)
            if st:
                devices.append(st)
            continue
        for name, props in section.items():
            laptop_dgpu = key == "GPU" and _is_laptop_dgpu(report, props)
            st = _device_status(title, name, props, laptop_dgpu)
            if st and not laptop_dgpu:
                _mark_community(st, key, props)
            if st:
                devices.append(st)

    # Mesma regra de faixa da tela "Select macOS Version" do motor.
    oclp_min = darwin_major(oclp[-1]) if oclp else 99
    oclp_max = darwin_major(oclp[0]) if oclp else 0
    low = min(darwin_major(native[0]), oclp_min)
    high = max(darwin_major(native[-1]), oclp_max)
    versions = []
    for major in range(high, low - 1, -1):
        name = os_data.get_macos_name_by_darwin(str(major))
        if not name:
            continue
        versions.append(MacOSOption(
            darwin="{}.99.99".format(major),
            name=name.replace(" (Beta)", ""),
            # Correção: só precisa do OCLP fora da faixa nativa.
            needs_oclp=oclp_min <= major <= oclp_max and not (
                darwin_major(native[0]) <= major <= darwin_major(native[-1])),
            suggested=major == darwin_major(suggested),
            beta="(Beta)" in name,
        ))

    return CompatResult(report, native, oclp, suggested, devices, versions, strip_ansi(log.getvalue()))


# ---------------------------------------------------------------- Kexts

from Scripts import hardware_customizer  # noqa: E402
from Scripts import kext_maestro  # noqa: E402
from Scripts.datasets import acpi_patch_data  # noqa: E402
from Scripts import smbios as _smbios  # noqa: E402

from app import kext_sources  # noqa: E402

KEXT_CATEGORY_NAMES = {
    "Required": _("Essenciais"),
    "VirtualSMC Plugins": _("Sensores (VirtualSMC)"),
    "Graphics": _("Vídeo"),
    "Audio": _("Áudio"),
    "Wi-Fi": "Wi-Fi",
    "Bluetooth": "Bluetooth",
    "Ethernet": _("Rede cabeada"),
    "USB": "USB",
    "Input": _("Teclado e touchpad"),
    "Brand Specific": _("Específicas da marca"),
    "Storage": _("Armazenamento"),
    "Card Reader": _("Leitor de cartão"),
    "TSC Synchronization": _("Sincronia do processador"),
    "Extras": "Extras",
}

# Wi-Fi Intel: "auto" escolhe a opção oficial para a versão do macOS.
WIFI_AUTO, WIFI_AIRPORT, WIFI_ITLWM = "auto", "AirportItlwm", "itlwm"
AIRPORTITLWM_MAX_DARWIN = 23  # última versão oficial da OpenIntelWireless: Sonoma


@dataclass
class KextItem:
    name: str
    category: str
    description: str
    tier: str
    source: object
    replaced_from: str = None   # kext da comunidade que esta substituiu
    note: str = ""


@dataclass
class KextPlan:
    kexts: list
    removed: list           # (nome, motivo) tiradas pelo modo "somente oficiais"
    needs_oclp: bool
    customized: dict
    disabled_devices: dict
    log: str = ""
    smbios_model: str = None

    def by_tier(self, tier):
        return [k for k in self.kexts if k.tier == tier]


def _intel_wifi_answer(choice, darwin):
    """Responde à pergunta de Wi-Fi Intel do motor com o número da opção."""
    if choice == WIFI_AUTO:
        choice = WIFI_AIRPORT if darwin <= AIRPORTITLWM_MAX_DARWIN else WIFI_ITLWM

    def answer(prompt, log):
        tail = log[log.rfind("Intel WiFi device"):]
        options = ["AirportItlwm", "itlwm"]
        if "ForbiddenItlwm" in tail:
            options.insert(0, "ForbiddenItlwm")
        return str(options.index(choice) + 1)
    return answer


def pick_codec_layout(report):
    """(layout, outros) do áudio, ou (None, []).

    O motor sorteia um layout a cada EFI. Aqui a escolha é sempre a mesma: o
    layout feito para a sua placa (marca e chipset iguais) ou, se não houver,
    o primeiro da lista dos autores recomendados.
    """
    codec = next((p.get("Device ID") for p in report.get("Sound", {}).values()
                  if p.get("Device ID") in codec_layouts.data), None)
    if not codec:
        return None, []
    layouts = codec_layouts.data[codec]
    board = report.get("Motherboard", {})

    def words(text):
        return set(re.findall(r"[a-z0-9]+", text.lower()))

    name = words(board.get("Name", ""))
    brand = "asus" if "asustek" in name else next(
        (b for b in ("asus", "msi", "gigabyte", "asrock") if b in name), "msi" if "micro" in name else None)
    chipset = words(board.get("Chipset", "")) - {"intel", "amd"}
    exact = [l for l in layouts if brand and brand in words(l.comment) and chipset & words(l.comment)]
    exact.sort(key=lambda l: -len(name & words(l.comment)))
    authors = ("mirone", "insanelydeepak", "toleda", "daliansky")
    known = [l for l in layouts if any(a in l.comment.lower() for a in authors)]
    chosen = (exact or known or layouts)[0].id
    return chosen, [l.id for l in layouts if l.id != chosen]


def engine_answers(wifi, darwin, legacy=False, report=None):
    """Respostas padrão para as perguntas que o motor faz no terminal.

    `legacy`: o PC não tem UEFI (ou o usuário escolheu o modo BIOS legacy).
    Aí respondemos "no" à pergunta "Build EFI for UEFI?" e o motor ajusta os
    quirks do Booter e põe o OpenUsbKbDxe para o teclado no menu de boot.
    """
    wifi_answer = _intel_wifi_answer(wifi, darwin)

    def answer(prompt, log):
        low = prompt.lower()
        if "wi-fi kext" in low:
            return wifi_answer(prompt, log)
        if "codec layout" in low and report:
            return str(pick_codec_layout(report)[0] or "")
        if "uefi" in low:
            return "no" if legacy else "yes"
        if "force load" in low:
            return "no"
        if "select a" in low and "(1-" in low:
            return "1"
        return ""
    return answer


def apply_official_policy(kexts, official_only, keep=()):
    """Separa as kexts escolhidas pelo motor conforme a nossa política.

    Devolve (itens, removidas). Itens trocados por alternativa oficial
    aparecem com `replaced_from`.
    """
    names = {k.name for k in kexts}
    items, removed = [], []
    for kext in kexts:
        source = kext_sources.source_for(kext.name)
        tier = source.tier if source else kext_sources.COMUNIDADE
        item = KextItem(kext.name, KEXT_CATEGORY_NAMES.get(kext.category, kext.category),
                        kext.description, tier, source, note=source.note if source else "")
        if official_only and tier == kext_sources.COMUNIDADE and kext.name not in keep:
            alt, why = kext_sources.OFFICIAL_ALTERNATIVES.get(kext.name, (None, None))
            if alt and alt not in names:
                alt_source = kext_sources.source_for(alt)
                items.append(KextItem(alt, item.category, why, alt_source.tier, alt_source,
                                      replaced_from=kext.name, note=alt_source.note))
                names.add(alt)
            elif not alt:
                removed.append((kext.name, why or (source.note if source and source.note else "")
                                or _("Não há versão oficial desta kext.")))
            continue
        items.append(item)
    return items, removed


def plan_kexts(compat, macos_version, official_only=True, wifi=WIFI_AUTO):
    """Usa o KextMaestro do motor para escolher as kexts deste hardware.

    Depois aplica a nossa política: fontes oficiais e, com `official_only`,
    troca ou tira as kexts da comunidade.
    """
    answer = engine_answers(wifi, darwin_major(macos_version))
    report = copy.deepcopy(compat.report)
    customizer = hardware_customizer.HardwareCustomizer()
    maestro = kext_maestro.KextMaestro()
    # O ACPIGuru precisa do iasl; para escolher kexts basta a lista de patches.
    acpi_patches = copy.deepcopy(acpi_patch_data.patches)
    smbios = _smbios.SMBIOS()
    with headless(answer) as log:
        customized, disabled, needs_oclp = customizer.hardware_customization(report, macos_version)
        keep_community_devices(disabled, macos_version)
        model = smbios.select_smbios_model(customized, macos_version)
        needs_oclp = maestro.select_required_kexts(customized, macos_version, needs_oclp, acpi_patches)
        smbios.smbios_specific_options(customized, model, macos_version, acpi_patches, maestro)

    chosen = [k for k in maestro.kexts if k.checked]
    items, removed = apply_official_policy(chosen, official_only)

    return KextPlan(items, removed, needs_oclp, customized, disabled, strip_ansi(log.getvalue()), model)
