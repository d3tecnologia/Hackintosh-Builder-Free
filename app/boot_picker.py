"""Menu de boot gráfico e claro, no estilo da Apple.

Usa o OpenCanopy (interface gráfica do OpenCore) com os ícones do tema
GoldenGate da Acidanthera (pacote OcBinaryData). Não usamos ícones da
Apple, porque eles não podem ser redistribuídos.

Fundo branco: o OpenCanopy pinta o fundo com a cor da variável NVRAM
4D1FDA02-...:background-color (OC_BACKGROUND_COLOR_VARIABLE_NAME em
Include/Acidanthera/Guid/OcVariable.h). Atenção: DefaultBackgroundColor é o
nome da variável na GUID da Apple; na GUID do OpenCore ela não é lida e o
fundo fica preto. Com uma cor clara, o OpenCanopy troca sozinho o texto para
escuro (veja Platform/OpenCanopy/GuiApp.c, "LightBackground").

Mas os botões do GoldenGate (seletor, setas, desligar, senha...) são brancos
e sumiriam no fundo branco. Por isso montamos o tema "GoldenGateClaro":
ícones de disco do GoldenGate + botões do tema Chardonnay, que a própria
Acidanthera fez para fundo claro. Os dois temas vêm do OcBinaryData.
"""

import os
import shutil
from dataclasses import dataclass
from app.i18n import _

OC_GUID = "4D1FDA02-38C7-4A6A-9CC6-4BCCA8B30102"
THEME = "HackintoshBuilder\\GoldenGateClaro"
BASE_THEME = ("Acidanthera", "GoldenGate")
LIGHT_THEME = ("Acidanthera", "Chardonnay")
# Botões e elementos da interface que vêm do tema claro.
LIGHT_CHROME = ("Selector", "SetDefault", "Selected", "Left", "Right", "ShutDown",
                "Restart", "BtnFocus", "Password", "Lock", "Enter", "Dot", "Cursor")
WHITE = bytes.fromhex("FFFFFF00")  # azul, verde, vermelho, reservado
BG_VAR = "background-color"          # lida pelo OpenCore (GUID do OpenCore)
OLD_BG_VAR = "DefaultBackgroundColor"  # nome errado usado até a versão 0.3.1

# PickerAttributes: 1 = ícone personalizado do volume, 16 = mouse/trackpad.
PICKER_ATTRIBUTES = 1 | 16


@dataclass
class BootPickerOptions:
    enabled: bool = True
    hide_auxiliary: bool = True   # Recovery e Reset NVRAM só com Espaço
    timeout: int = 0              # 0 = espera a escolha
    allow_set_default: bool = False  # Ctrl+Enter


def apply_to_config(config, options):
    """Ajusta o config.plist (já carregado como dict)."""
    boot = config["Misc"]["Boot"]
    security = config["Misc"]["Security"]
    boot["HideAuxiliary"] = options.hide_auxiliary
    boot["ShowPicker"] = True
    boot["Timeout"] = options.timeout
    security["AllowSetDefault"] = options.allow_set_default

    nvram_add = config["NVRAM"]["Add"].setdefault(OC_GUID, {})
    nvram_del = config["NVRAM"]["Delete"].setdefault(OC_GUID, [])
    drivers = config["UEFI"]["Drivers"]

    if not options.enabled:
        boot["PickerMode"] = "Builtin"
        nvram_add.pop(BG_VAR, None)
        nvram_add.pop(OLD_BG_VAR, None)
        for d in drivers:
            if d.get("Path") == "OpenCanopy.efi":
                d["Enabled"] = False
        return config

    boot["PickerMode"] = "External"
    boot["PickerVariant"] = THEME
    boot["PickerAttributes"] = PICKER_ATTRIBUTES
    nvram_add.pop(OLD_BG_VAR, None)
    nvram_add[BG_VAR] = WHITE
    for name in (BG_VAR, OLD_BG_VAR):  # apaga também o nome errado gravado por versões antigas
        if name not in nvram_del:
            nvram_del.append(name)

    canopy = next((d for d in drivers if d.get("Path") == "OpenCanopy.efi"), None)
    if canopy is None:
        drivers.append({
            "Arguments": "", "Comment": _("Menu de boot gráfico"), "Enabled": True,
            "LoadEarly": False, "Path": "OpenCanopy.efi",
        })
    else:
        canopy["Enabled"] = True
    return config


def prepare_resources(oc_dir, options):
    """Monta o tema claro em Resources/Image e tira fundos com imagem.

    O motor do OpCore-Simplify copia uma imagem de montanhas como
    Background.icns; com ela, o fundo branco não aparece.
    Devolve a lista de problemas (vazia se estiver tudo certo).
    """
    if not options.enabled:
        return []
    image_dir = os.path.join(oc_dir, "Resources", "Image")
    for root, _dirs, files in os.walk(image_dir):
        if "Background.icns" in files:
            os.remove(os.path.join(root, "Background.icns"))

    problems = []
    base = os.path.join(image_dir, *BASE_THEME)
    light = os.path.join(image_dir, *LIGHT_THEME)
    target = os.path.join(image_dir, *THEME.split("\\"))
    if not os.path.isdir(base) or not os.path.isdir(light):
        return [_("Faltam os temas GoldenGate e Chardonnay do OcBinaryData.")]
    shutil.rmtree(target, ignore_errors=True)
    shutil.copytree(base, target)
    for name in LIGHT_CHROME:
        src = os.path.join(light, name + ".icns")
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(target, name + ".icns"))

    for icon in ("Selector.icns", "HardDrive.icns", "ExtHardDrive.icns", "AppleRecv.icns"):
        if not os.path.exists(os.path.join(target, icon)):
            problems.append(_("Falta o ícone {} no tema.").format(icon))
    if not os.path.isdir(os.path.join(oc_dir, "Resources", "Font")):
        problems.append(_("Falta a pasta de fontes (Resources/Font) do OcBinaryData."))
    if not os.path.exists(os.path.join(oc_dir, "Drivers", "OpenCanopy.efi")):
        problems.append(_("Falta o driver OpenCanopy.efi."))
    return problems
