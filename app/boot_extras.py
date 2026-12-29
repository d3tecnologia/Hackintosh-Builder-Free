"""Dois ajustes do config.plist escolhidos na etapa Opções.

Discos internos: a quirk ExternalDiskIcons faz o macOS mostrar os discos SATA
(AHCI) como internos. Sem ela, em placas com hot-plug ligado nas portas SATA,
o SSD aparece com o ícone laranja de disco externo. O motor do OpCore-Simplify
já marca com "built-in" as controladoras que não têm caminho ACPI; esta quirk
cobre o resto.

Boot protegido: LauncherOption "Full" faz o OpenCore se registrar como a
primeira opção de boot do firmware toda vez que inicia. Assim uma atualização
do Windows não coloca o Windows Boot Manager na frente. Precisa do
RequestBootVarRouting ligado. A documentação do OpenCore avisa que alguns
firmwares têm falhas na NVRAM e podem não ligar com essa opção, por isso ela
vem desligada.
"""

from dataclasses import dataclass


@dataclass
class BootExtras:
    internal_disks: bool = True
    protect_boot: bool = False


def apply_to_config(config, extras):
    config["Kernel"]["Quirks"]["ExternalDiskIcons"] = bool(extras.internal_disks)
    boot = config["Misc"]["Boot"]
    if extras.protect_boot:
        boot["LauncherOption"] = "Full"
        boot["LauncherPath"] = "Default"
        config["UEFI"]["Quirks"]["RequestBootVarRouting"] = True
    else:
        boot["LauncherOption"] = "Disabled"
    return config
