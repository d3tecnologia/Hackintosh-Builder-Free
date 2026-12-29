"""Memória de vídeo (VRAM) da placa integrada Intel.

Na iGPU Intel a "VRAM" é um pedaço da RAM do PC. Com 8 GB ou mais de RAM o
macOS já mostra 1536 MB. A propriedade `framebuffer-unifiedmem` da
WhateverGreen muda o valor que o macOS enxerga. A Acidanthera diz que esse
patch "não é recomendado" (Manual/FAQ.IntelHD.en.md), por isso ele vem
desligado e com aviso.

O ajuste que de fato evita tela piscando e travamentos é o DVMT
Pre-Allocated na BIOS. O motor já aplica framebuffer-stolenmem/fbmem quando
a BIOS não deixa mudar; aqui só explicamos como ajustar.
"""

from dataclasses import dataclass
from app.i18n import _

# Gerações com o campo de VRAM no framebuffer e suportadas pela WhateverGreen.
# Sandy Bridge usa outro driver; Xe (Tiger Lake em diante) usa outra kext.
ELIGIBLE_CODENAMES = (
    "Ivy Bridge", "Haswell", "Broadwell", "Skylake", "Kaby Lake", "Amber Lake",
    "Coffee Lake", "Whiskey Lake", "Comet Lake", "Ice Lake",
)

# ig-platform-id "sem conector": a iGPU só calcula, quem mostra a imagem é a
# placa dedicada. Nesses casos a VRAM da iGPU não importa.
CONNECTORLESS_IDS = {"07006201", "04001204", "01001219", "03001259", "0300913E", "0300C89B"}

DEFAULT_VRAM_MB = 1536


@dataclass(frozen=True)
class VramChoice:
    mb: int
    value: str        # little-endian, em hexadecimal
    min_ram_gb: int

    @property
    def label(self):
        return _("{} MB (PC com {} GB de RAM ou mais)").format(self.mb, self.min_ram_gb)


CHOICES = (
    VramChoice(2048, "00000080", 8),
    VramChoice(3072, "000000C0", 16),
)


def choice_for(mb):
    return next((c for c in CHOICES if c.mb == mb), None)


def find_igpu(report):
    for name, props in report.get("GPU", {}).items():
        if props.get("Manufacturer") == "Intel" and "Integrated" in props.get("Device Type", ""):
            return name, props
    return None


def eligibility(report):
    """(pode_usar, nome_da_igpu, motivo em português)."""
    found = find_igpu(report)
    if not found:
        return False, None, _("Este PC não tem placa de vídeo integrada Intel.")
    name, props = found
    codename = props.get("Codename", "")
    if codename not in ELIGIBLE_CODENAMES:
        return False, name, (_("A {} ({}) não aceita esse ajuste. Ele funciona da geração "
                             "Ivy Bridge até a Ice Lake.").format(name, codename or _("geração desconhecida")))
    return True, name, ""


def apply_to_device_properties(dp_add, pci_path, mb):
    """Grava a VRAM nas DeviceProperties da iGPU (config.plist)."""
    choice = choice_for(mb)
    if choice is None:
        raise ValueError(_("Valor de VRAM não suportado: {} MB").format(mb))
    props = dp_add.setdefault(pci_path, {})
    platform_id = props.get("AAPL,ig-platform-id")
    if isinstance(platform_id, (bytes, bytearray)):
        platform_id = platform_id.hex().upper()
    if platform_id and platform_id.upper() in CONNECTORLESS_IDS:
        return False  # iGPU sem tela: não faz diferença
    props["framebuffer-patch-enable"] = bytes.fromhex("01000000")
    props["framebuffer-unifiedmem"] = bytes.fromhex(choice.value)
    return True


def dvmt_guide(codename):
    """Passo a passo do DVMT na BIOS."""
    amount = "32 MB" if codename == "Ivy Bridge" else "64 MB"
    return [
        _("Na BIOS, procure “DVMT Pre-Allocated” (costuma ficar em Advanced › "
        "System Agent › Graphics Configuration) e escolha {} ou mais.").format(amount),
        _("Se existir “DVMT Total Gfx Mem”, escolha MAX."),
        _("Se a sua BIOS não tem essa opção, tudo bem: o app já aplica a correção "
        "automática (framebuffer-stolenmem e fbmem) na EFI."),
    ]
