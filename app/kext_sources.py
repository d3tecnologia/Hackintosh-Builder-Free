"""Catálogo de confiança das kexts.

O motor do OpCore-Simplify baixa kexts de vários lugares: Releases oficiais,
forks, espelhos pessoais e builds noturnas. Aqui cada kext ganha um selo:

- "oficial":    Acidanthera, Dortania ou OpenIntelWireless, direto da fonte deles.
- "autor":      Releases do próprio autor original do projeto.
- "comunidade": fork, espelho ou build noturna de terceiros.

Quando existe uma fonte oficial para uma kext que o motor pega de fork ou
espelho, a fonte oficial substitui a do motor (veja `source_for`).
"""

from dataclasses import dataclass
from app.i18n import _

OFICIAL = "oficial"
AUTOR = "autor"
COMUNIDADE = "comunidade"

TIER_LABELS = {
    OFICIAL: _("Oficial"),
    AUTOR: _("Autor original"),
    COMUNIDADE: _("Comunidade"),
}

TIER_HELP = {
    OFICIAL: _("Baixada dos Releases da Acidanthera, Dortania ou OpenIntelWireless."),
    AUTOR: _("Do próprio autor do projeto: dos Releases dele ou o build original conferido por hash."),
    COMUNIDADE: _("Vem de um fork, espelho ou build de teste. Não é a versão oficial."),
}

OCLP_REPO = ("dortania", "OpenCore-Legacy-Patcher")


@dataclass(frozen=True)
class Source:
    """De onde baixar uma kext.

    kind "release": GitHub Releases de owner/repo; `asset` é uma expressão
    regular para o nome do arquivo ("" = qualquer .zip); `tag` fixa uma
    versão (None = a mais recente).
    kind "repo_file": arquivo dentro do repositório (payloads do OCLP),
    conferido com o hash git que a API do GitHub informa.
    kind "url": endereço fixo, sem hash publicado.
    """
    tier: str
    kind: str
    owner: str = None
    repo: str = None
    asset: str = None
    tag: str = None
    path: str = None
    ref: str = "main"
    url: str = None
    bundle: str = None  # nome do .kext quando difere da kext
    note: str = ""

    @property
    def page(self):
        if self.owner and self.repo:
            if self.kind == "release":
                return "https://github.com/{}/{}/releases".format(self.owner, self.repo)
            return "https://github.com/{}/{}".format(self.owner, self.repo)
        return self.url


def _rel(owner, repo, asset="RELEASE", tier=OFICIAL, **kw):
    return Source(tier=tier, kind="release", owner=owner, repo=repo, asset=asset, **kw)


def _oclp(path, **kw):
    return Source(tier=OFICIAL, kind="repo_file", owner=OCLP_REPO[0], repo=OCLP_REPO[1],
                  path="payloads/Kexts/" + path, **kw)


def _community(owner, repo, asset="", note="", **kw):
    return Source(tier=COMUNIDADE, kind="release", owner=owner, repo=repo, asset=asset, note=note, **kw)


def _url(url, tier=COMUNIDADE, note="", **kw):
    return Source(tier=tier, kind="url", url=url, note=note, **kw)


# Bootloader: o motor apontava para um fork que não existe mais.
OPENCORE = _rel("acidanthera", "OpenCorePkg", "RELEASE")
OCBINARYDATA = Source(tier=OFICIAL, kind="url",
                      url="https://github.com/acidanthera/OcBinaryData/archive/refs/heads/master.zip",
                      owner="acidanthera", repo="OcBinaryData")

_ITLWM_NOTE = (_("Versão oficial da OpenIntelWireless. Use com o app HeliPort "
               "para escolher a rede, ou deixe as redes já gravadas na kext."))

SOURCES = {
    # Essenciais e Acidanthera
    "Lilu": _rel("acidanthera", "Lilu"),
    "VirtualSMC": _rel("acidanthera", "VirtualSMC"),
    "SMCBatteryManager": _rel("acidanthera", "VirtualSMC"),
    "SMCDellSensors": _rel("acidanthera", "VirtualSMC"),
    "SMCLightSensor": _rel("acidanthera", "VirtualSMC"),
    "SMCProcessor": _rel("acidanthera", "VirtualSMC"),
    "SMCSuperIO": _rel("acidanthera", "VirtualSMC"),
    "WhateverGreen": _rel("acidanthera", "WhateverGreen"),
    "AppleALC": _rel("acidanthera", "AppleALC"),
    "AirportBrcmFixup": _rel("acidanthera", "AirportBrcmFixup"),
    "BlueToolFixup": _rel("acidanthera", "BrcmPatchRAM"),
    "BrcmBluetoothInjector": _rel("acidanthera", "BrcmPatchRAM"),
    "BrcmFirmwareData": _rel("acidanthera", "BrcmPatchRAM"),
    "BrcmPatchRAM2": _rel("acidanthera", "BrcmPatchRAM"),
    "BrcmPatchRAM3": _rel("acidanthera", "BrcmPatchRAM"),
    "VoodooInput": _rel("acidanthera", "VoodooInput"),
    "VoodooPS2Controller": _rel("acidanthera", "VoodooPS2"),
    "NVMeFix": _rel("acidanthera", "NVMeFix"),
    "IntelMausi": _rel("acidanthera", "IntelMausi", tag="1.0.8"),
    "CpuTscSync": _rel("acidanthera", "CpuTscSync"),
    "BrightnessKeys": _rel("acidanthera", "BrightnessKeys", tag="1.0.3"),
    "CPUFriend": _rel("acidanthera", "CPUFriend"),
    "CryptexFixup": _rel("acidanthera", "CryptexFixup"),
    "FeatureUnlock": _rel("acidanthera", "FeatureUnlock"),
    "HibernationFixup": _rel("acidanthera", "HibernationFixup"),
    "RestrictEvents": _rel("acidanthera", "RestrictEvents"),
    "RTCMemoryFixup": _rel("acidanthera", "RTCMemoryFixup"),
    "AppleMCEReporterDisabler": _url(
        "https://github.com/acidanthera/bugtracker/files/3703498/AppleMCEReporterDisabler.kext.zip",
        tier=OFICIAL, note=_("Arquivo publicado pela Acidanthera no bugtracker oficial.")),

    # Wi-Fi e Bluetooth Intel: trocados para a OpenIntelWireless
    "itlwm": _rel("OpenIntelWireless", "itlwm", r"^itlwm_", tag="v2.3.0", note=_ITLWM_NOTE),
    "AirportItlwm": _rel("OpenIntelWireless", "itlwm", r"^AirportItlwm_", tag="v2.3.0",
                         note=_("Versão oficial: vai até o macOS Sonoma 14.4. "
                              "Do Sequoia em diante, a oficial é a itlwm.")),
    "IntelBluetoothFirmware": _rel("OpenIntelWireless", "IntelBluetoothFirmware", r"^IntelBluetooth-", tag="v2.4.0"),
    "IntelBTPatcher": _rel("OpenIntelWireless", "IntelBluetoothFirmware", r"^IntelBluetooth-", tag="v2.4.0"),
    "IntelBluetoothInjector": _rel("OpenIntelWireless", "IntelBluetoothFirmware", r"^IntelBluetooth-", tag="v2.4.0"),
    "ForbiddenItlwm": _community("retropineaple", "ForbiddenItlwm", note=_("Fork da AirportItlwm com AWDL.")),
    "BTLEAdvFixup": _community("retropineaple", "ForbiddenItlwm", note=_("Acompanha a ForbiddenItlwm.")),

    # Payloads do OpenCore Legacy Patcher (Dortania)
    "AirPortAtheros40-Tahoe": _oclp("Wifi/AirPortAtheros40-Tahoe-v1.0.1.zip"),
    "AirPortBrcmNIC-Tahoe": _oclp("Wifi/AirPortBrcmNIC-Tahoe-v1.0.0.zip"),
    "corecaptureElCap": _oclp("Wifi/corecaptureElCap-v1.0.2.zip"),
    "IO80211ElCap": _oclp("Wifi/IO80211ElCap-v2.0.1.zip"),
    "IO80211FamilyLegacy": _oclp("Wifi/IO80211FamilyLegacy-v1.0.0.zip"),
    "IOSkywalkFamily": _oclp("Wifi/IOSkywalkFamily-v1.2.0.zip"),
    "CatalinaBCM5701Ethernet": _oclp("Ethernet/CatalinaBCM5701Ethernet-v1.0.2.zip"),
    "AMFIPass": _oclp("Acidanthera/AMFIPass-v1.4.1-RELEASE.zip"),
    "ASPP-Override": _oclp("Misc/ASPP-Override-v1.0.1.zip"),
    "AppleIntelCPUPowerManagement": _oclp("Misc/AppleIntelCPUPowerManagement-v1.0.0.zip"),
    "AppleIntelCPUPowerManagementClient": _oclp("Misc/AppleIntelCPUPowerManagementClient-v1.0.0.zip"),

    # Autores originais (Releases do próprio projeto)
    "AtherosE2200Ethernet": _rel("Mieze", "AtherosE2200Ethernet", "", tier=AUTOR),
    "IntelLucy": _rel("Mieze", "IntelLucy", "", tier=AUTOR),
    "LucyRTL8125Ethernet": _rel("Mieze", "LucyRTL8125Ethernet", "", tier=AUTOR),
    "RTL812xLucy": _rel("Mieze", "RTL812xLucy", "", tier=AUTOR),
    "RealtekRTL8111": _rel("Mieze", "RTL8111_driver_for_OS_X", "", tier=AUTOR, tag="2.4.2"),
    "USBToolBox": _rel("USBToolBox", "kext", "", tier=AUTOR),
    "UTBDefault": _rel("USBToolBox", "kext", "", tier=AUTOR),
    "VoodooI2C": _rel("VoodooI2C", "VoodooI2C", "", tier=AUTOR),
    "VoodooI2CAtmelMXT": _rel("VoodooI2C", "VoodooI2C", "", tier=AUTOR),
    "VoodooI2CELAN": _rel("VoodooI2C", "VoodooI2C", "", tier=AUTOR),
    "VoodooI2CFTE": _rel("VoodooI2C", "VoodooI2C", "", tier=AUTOR),
    "VoodooI2CHID": _rel("VoodooI2C", "VoodooI2C", "", tier=AUTOR),
    "VoodooI2CSynaptics": _rel("VoodooI2C", "VoodooI2C", "", tier=AUTOR),
    "VoodooRMI": _rel("VoodooSMBus", "VoodooRMI", "", tier=AUTOR),
    "VoodooSMBus": _rel("VoodooSMBus", "VoodooSMBus", "", tier=AUTOR),
    "NootedRed": _rel("ChefKissInc", "NootedRed", "", tier=AUTOR),
    "ForgedInvariant": _rel("ChefKissInc", "ForgedInvariant", "", tier=AUTOR),
    "Ath3kBT": _rel("zxystd", "AthBluetoothFirmware", "", tier=AUTOR),
    "Ath3kBTInjector": _rel("zxystd", "AthBluetoothFirmware", "", tier=AUTOR),
    "AsusSMC": _rel("hieplpvip", "AsusSMC", "", tier=AUTOR),
    "YogaSMC": _rel("zhen-zen", "YogaSMC", "", tier=AUTOR),
    "BigSurface": _rel("Xiashangning", "BigSurface", "", tier=AUTOR),
    "AlpsHID": _rel("blankmac", "AlpsHID", "", tier=AUTOR),
    "Sinetek-rtsx": _rel("cholonam", "Sinetek-rtsx", "", tier=AUTOR),
    "AmdTscSync": _rel("naveenkrdy", "AmdTscSync", "", tier=AUTOR),
    "ECEnabler": _rel("1Revenger1", "ECEnabler", "", tier=AUTOR),
    "NoTouchID": _rel("al3xtjames", "NoTouchID", "", tier=AUTOR),
    "CpuTopologyRebuild": _rel("b00t0x", "CpuTopologyRebuild", "", tier=AUTOR),
    "WhateverXe": _rel("b00t0x", "WhateverXe", "", tier=AUTOR,
                       note=_("Experimental, para iGPUs Intel Xe.")),
    "AppleIGC": _rel("SongXiaoXi", "AppleIGC", "", tier=AUTOR),

    # Comunidade: forks, espelhos e builds noturnas
    "SMCRadeonSensors": _url("https://nightly.link/ChefKissInc/SMCRadeonSensors/workflows/main/master/Artifacts.zip",
                             note=_("Build noturna (sem versão estável publicada).")),
    "NootRX": _url("https://git.chefkiss.dev/api/packages/AppleHax/generic/NootRX/nightly/Artifacts.zip",
                   note=_("Build noturna (sem versão estável publicada).")),
    "SimpleHDA": _community("laobamac", "SimpleHDA", note=_("Projeto da comunidade chinesa para áudio no Tahoe.")),
    "SimpleBCM": _community("laobamac", "SimpleBCM", note=_("Projeto da comunidade chinesa para Wi-Fi Broadcom.")),
    "AirPort_RTW89": _community("FranciumOS-org", "AirPort_RTW89", note=_("Wi-Fi Realtek experimental.")),
    "Feixiao": _community("JoMei9019-real", "Feixiao", bundle="rtw88", note=_("Wi-Fi Realtek experimental.")),
    "RealtekBluetoothFirmware": _community("thegwchr", "RealtekBluetoothFirmware"),
    "AppleIGB": _url("https://github.com/lzhoang2801/lzhoang2801.github.io/raw/main/public/extra-files/AppleIGB-v5.11.4.zip",
                     note=_("Cópia guardada pelo autor do OpCore-Simplify.")),
    "IntelMausiEthernet": _community("CloverHackyColor", "IntelMausiEthernet", note=_("Fork da kext do Mieze.")),
    "HoRNDIS": _url("https://github.com/TomHeaven/HoRNDIS/releases/download/rel9.3_2/Release.zip",
                    note=_("Fork para internet via cabo USB do celular.")),
    "NullEthernet": _url("https://bitbucket.org/RehabMan/os-x-null-ethernet/downloads/RehabMan-NullEthernet-2016-1220.zip",
                         note=_("O link do autor original saiu do ar (Bitbucket).")),
    "RealtekRTL8100": _url("https://github.com/lzhoang2801/lzhoang2801.github.io/raw/main/public/extra-files/RealtekRTL8100-v2.0.1.zip",
                           tier=AUTOR,
                           note=_("Build original da autora (Laura Müller, v2.0.1), conferido por hash. O "
                                "repositório oficial (github.com/Mieze/RealtekRTL8100) só tem o código-fonte, "
                                "então o arquivo vem da cópia guardada pelo autor do OpCore-Simplify.")),
    "GenericUSBXHCI": _community("RattletraPM", "GUX-RyzenXHCIFix"),
    "XHCI-unsupported": _url("https://github.com/daliansky/OS-X-USB-Inject-All/releases/download/v0.8.1/XHCI-unsupported.zip",
                             note=_("Fork do USBInjectAll (o original do RehabMan saiu do ar). "
                                  "Alguns chipsets precisam dela para o USB funcionar.")),
    "CtlnaAHCIPort": _url("https://raw.githubusercontent.com/lzhoang2801/lzhoang2801.github.io/refs/heads/main/public/extra-files/CtlnaAHCIPort-v3.4.1.zip",
                          note=_("Cópia guardada pelo autor do OpCore-Simplify.")),
    "SATA-unsupported": _url("https://raw.githubusercontent.com/lzhoang2801/lzhoang2801.github.io/refs/heads/main/public/extra-files/SATA-unsupported-v0.9.2.zip",
                             note=_("Cópia guardada pelo autor do OpCore-Simplify.")),
    "PC711Probe": _community("hrx114514x", "PC711Probe"),
    "PC711ProbeForce": _community("hrx114514x", "PC711Probe"),
    "RealtekCardReader": _community("Baio1977", "RealtekCardReader", note=_("Fork da kext do 0xFireWolf.")),
    "RealtekCardReaderFriend": _community("Baio1977", "RealtekCardReaderFriend", note=_("Fork da kext do 0xFireWolf.")),
    "VoodooTSCSync": _url("https://github.com/lzhoang2801/lzhoang2801.github.io/raw/refs/heads/main/public/extra-files/VoodooTSCSync-v1.1.zip",
                          note=_("Cópia guardada pelo autor do OpCore-Simplify.")),
    "NativeTouchID": _community("lzhoang2801", "NativeTouchID"),
}

# Kexts da comunidade que têm uma alternativa oficial.
# nome -> (alternativa, explicação)
OFFICIAL_ALTERNATIVES = {
    "ForbiddenItlwm": ("AirportItlwm", _("Troca pela AirportItlwm oficial (perde o AWDL/AirDrop).")),
    "BTLEAdvFixup": (None, _("Só é usada com a ForbiddenItlwm.")),
    "IntelMausiEthernet": ("IntelMausi", _("Troca pela IntelMausi oficial da Acidanthera (mesmas placas Intel).")),
}


def source_for(name):
    """Fonte que o app usa para a kext (None se não estiver no catálogo)."""
    return SOURCES.get(name)


def tier_of(name):
    source = SOURCES.get(name)
    return source.tier if source else COMUNIDADE


def is_official(name):
    return tier_of(name) in (OFICIAL, AUTOR)
