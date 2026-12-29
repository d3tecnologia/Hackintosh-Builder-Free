"""Redes Wi-Fi gravadas na itlwm.kext.

A itlwm (OpenIntelWireless) lê a lista "WiFiConfig" do próprio Info.plist e
conecta sozinha a essas redes no boot, sem precisar do app HeliPort.
A AirportItlwm não usa essa lista: nela a rede é escolhida no menu do macOS.

Atenção: a senha fica em texto puro dentro da kext, na pasta EFI.
"""

import os
import plistlib
import re
from dataclasses import dataclass
from app.i18n import _

MAX_NETWORKS = 8
_HEX64 = re.compile(r"^[0-9a-fA-F]{64}$")


@dataclass(frozen=True)
class WifiNetwork:
    ssid: str
    password: str = ""

    @property
    def is_open(self):
        return not self.password


def validate(ssid, password, existing=()):
    """Devolve uma mensagem de erro em português, ou None se estiver tudo certo."""
    if not ssid.strip():
        return _("Digite o nome da rede.")
    if ssid != ssid.strip():
        return _("O nome da rede não pode começar nem terminar com espaço.")
    if len(ssid.encode("utf-8")) > 32:
        return _("O nome da rede tem mais de 32 caracteres.")
    if any(n.ssid == ssid for n in existing):
        return _("Essa rede já está na lista.")
    if len(existing) >= MAX_NETWORKS:
        return _("Dá para salvar até {} redes.").format(MAX_NETWORKS)
    if password:
        if _HEX64.match(password):
            return None
        if not all(32 <= ord(c) <= 126 for c in password):
            return _("A senha só pode ter letras sem acento, números e símbolos comuns.")
        if not 8 <= len(password) <= 63:
            return _("A senha do Wi-Fi (WPA/WPA2) precisa ter de 8 a 63 caracteres.")
    return None


def find_itlwm_personality(info):
    for name, personality in info.get("IOKitPersonalities", {}).items():
        if isinstance(personality, dict) and "WiFiConfig" in personality:
            return name
    return None


def apply_to_kext(kext_path, networks):
    """Troca as redes de exemplo da itlwm pelas redes do usuário.

    A itlwm oficial vem com redes de teste do desenvolvedor; elas sempre são
    removidas, mesmo quando a lista do usuário está vazia.
    """
    plist_path = os.path.join(kext_path, "Contents", "Info.plist")
    with open(plist_path, "rb") as f:
        info = plistlib.load(f)
    key = find_itlwm_personality(info)
    if key is None:
        raise ValueError(_("Esta kext não aceita redes salvas (só a itlwm aceita)."))
    info["IOKitPersonalities"][key]["WiFiConfig"] = {
        "WiFi_{}".format(i): {"ssid": n.ssid, "password": n.password}
        for i, n in enumerate(networks, start=1)
    }
    with open(plist_path, "wb") as f:
        plistlib.dump(info, f, fmt=plistlib.FMT_XML)
    return len(networks)
