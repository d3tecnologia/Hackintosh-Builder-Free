"""English text for the app. Key = the Portuguese text exactly as it is in the code.

Keep the {} placeholders in the same order as the Portuguese text.
`python tools/check_translations.py` lists missing or unused entries.
"""

EN = {
    # ---------------------------------------------------------------- janela
    "Sobre e créditos": "About and credits",
    "Voltar": "Back",
    "Continuar": "Continue",
    "Concluir": "Finish",
    "Sobre": "About",
    "versão {} · por {}": "version {} · by {}",
    "Espere o download ou a geração terminar (ou cancele) para trocar o idioma.":
        "Wait for the download or build to finish (or cancel it) before changing the language.",
    "Para trocar o idioma, o app vai reabrir. O relatório de hardware continua carregado, "
    "mas as escolhas das outras etapas recomeçam. Trocar agora?":
        "The app will reopen to change the language. Your hardware report stays loaded, "
        "but the choices made in the other steps start over. Change now?",
    "Não consegui salvar o idioma: {}": "Couldn't save the language: {}",
    "Feche e abra o app de novo para usar o novo idioma.": "Close and reopen the app to use the new language.",
    "Aconteceu um erro inesperado:\n\n{}\n\nOs detalhes foram salvos em:\n{}":
        "An unexpected error happened:\n\n{}\n\nThe details were saved to:\n{}",
    "<b>{}</b> {}<br>"
    "Criado por <b>{}</b>.<br><br>"
    "Feito sobre o motor do <a href='https://github.com/lzhoang2801/OpCore-Simplify'>"
    "OpCore-Simplify</a>, © 2024 lzhoang2601, licença BSD 3-Clause.<br><br>"
    "Usa o <a href='https://github.com/acidanthera/OpenCorePkg'>OpenCore</a> e kexts da "
    "Acidanthera e de outros autores, cada um com sua própria licença. O mapa USB usa a lógica do "
    "<a href='https://github.com/USBToolBox/tool'>USBToolBox</a> (© Dhinak G, MIT) e o usbdump "
    "(MS-PL). A coleta do hardware usa "
    "o <a href='https://github.com/lzhoang2801/Hardware-Sniffer'>Hardware Sniffer</a> e o "
    "Recovery vem dos servidores da Apple pelo macrecovery da Acidanthera.":
        "<b>{}</b> {}<br>"
        "Created by <b>{}</b>.<br><br>"
        "Built on the <a href='https://github.com/lzhoang2801/OpCore-Simplify'>OpCore-Simplify</a> "
        "engine, © 2024 lzhoang2601, BSD 3-Clause license.<br><br>"
        "Uses <a href='https://github.com/acidanthera/OpenCorePkg'>OpenCore</a> and kexts from "
        "Acidanthera and other authors, each under its own license. USB mapping uses the logic of "
        "<a href='https://github.com/USBToolBox/tool'>USBToolBox</a> (© Dhinak G, MIT) and usbdump "
        "(MS-PL). Hardware detection uses "
        "<a href='https://github.com/lzhoang2801/Hardware-Sniffer'>Hardware Sniffer</a>, and the "
        "Recovery comes from Apple's servers through Acidanthera's macrecovery.",
    "O que esta etapa vai fazer": "What this step will do",
    "Esta etapa ainda está em construção.": "This step is still under construction.",
    "Erro inesperado: {}": "Unexpected error: {}",
    "Mostrar detalhes técnicos": "Show technical details",
    "Esconder detalhes técnicos": "Hide technical details",
    "Cancelar": "Cancel",
    "Cancelando…": "Cancelling…",

    # ---------------------------------------------------------------- hardware
    "Seu hardware": "Your hardware",
    "Primeiro precisamos saber quais peças o seu PC tem. No PC que vai virar "
    "Hackintosh, clique em “Coletar hardware deste PC”. Ou carregue um Report.json "
    "do Hardware Sniffer feito antes (com a pasta ACPI ao lado).":
        "First we need to know what parts your PC has. On the PC that will become a "
        "Hackintosh, click “Scan this PC's hardware”. Or load a Hardware Sniffer "
        "Report.json made earlier (with the ACPI folder next to it).",
    "Arraste o arquivo <b>Report.json</b> para cá": "Drag the <b>Report.json</b> file here",
    "Escolher arquivo…": "Choose file…",
    "Coletar hardware deste PC": "Scan this PC's hardware",
    "Usa o Hardware Sniffer (baixado e conferido automaticamente).":
        "Uses Hardware Sniffer (downloaded and verified automatically).",
    "Disponível só no Windows, no PC que vai virar Hackintosh.":
        "Only available on Windows, on the PC that will become a Hackintosh.",
    "Tentar como administrador": "Try as administrator",
    "Coletando o hardware com o Hardware Sniffer… Na primeira vez ele é baixado "
    "(cerca de 13 MB) e conferido. Isso leva até 1 minuto.":
        "Scanning the hardware with Hardware Sniffer… The first time, it is downloaded "
        "(about 13 MB) and verified. This takes up to 1 minute.",
    "Relatório salvo em {}": "Report saved to {}",
    "Escolha o relatório de hardware": "Choose the hardware report",
    "Relatório (*.json)": "Report (*.json)",
    "Não foi possível usar este relatório ({}).\n{}\n\nGere o relatório de novo com a "
    "versão mais recente do Hardware Sniffer.":
        "This report can't be used ({}).\n{}\n\nCreate the report again with the "
        "latest version of Hardware Sniffer.",
    "Relatório carregado: {}": "Report loaded: {}",
    "Atenção: ": "Heads up: ",
    "A pasta ACPI não foi encontrada ao lado do relatório. Ela será pedida mais "
    "tarde para gerar as correções ACPI.":
        "The ACPI folder wasn't found next to the report. It will be needed later "
        "to create the ACPI patches.",
    "Relatório de hardware": "Hardware Report",

    # resumo do relatório
    "Placa-mãe": "Motherboard",
    "{} — chipset {}": "{} — {} chipset",
    "Tipo: {}": "Type: {}",
    "Notebook": "Laptop",
    "Firmware: {} · Secure Boot: {}": "Firmware: {} · Secure Boot: {}",
    "ligado": "on",
    "desligado": "off",
    "Processador": "CPU",
    "{} · {} núcleos": "{} · {} cores",
    "Vídeo": "Graphics",
    "integrada": "integrated",
    "dedicada": "dedicated",
    "Rede": "Network",
    "Áudio": "Audio",
    "Armazenamento": "Storage",
    "Entrada": "Input",
    "Biometria": "Biometrics",
    "Leitor de cartão SD": "SD card reader",
    "Desligue o Secure Boot na BIOS antes de iniciar o macOS.": "Turn off Secure Boot in the BIOS before booting macOS.",

    # coleta (Hardware Sniffer)
    "O Hardware Sniffer não conseguiu ler o hardware.": "Hardware Sniffer couldn't read the hardware.",
    "O Hardware Sniffer não conseguiu montar o relatório.": "Hardware Sniffer couldn't build the report.",
    "O Hardware Sniffer não conseguiu copiar as tabelas ACPI.": "Hardware Sniffer couldn't dump the ACPI tables.",
    "O Hardware Sniffer baixado não tem hash publicado para conferir. "
    "Por segurança ele não foi executado.":
        "The downloaded Hardware Sniffer has no published hash to verify. "
        "For safety, it was not run.",
    "A coleta automática só funciona no Windows, no PC que vai virar Hackintosh.":
        "Automatic scanning only works on Windows, on the PC that will become a Hackintosh.",
    "O Hardware Sniffer demorou demais e foi interrompido.": "Hardware Sniffer took too long and was stopped.",
    "A permissão de administrador foi negada.": "Administrator permission was denied.",
    "Não consegui abrir o Hardware Sniffer: {}": "Couldn't open Hardware Sniffer: {}",
    "O Hardware Sniffer terminou com erro {}.": "Hardware Sniffer finished with error {}.",
    " Tente de novo como administrador.": " Try again as administrator.",
    "O Hardware Sniffer terminou, mas não criou o Report.json.":
        "Hardware Sniffer finished, but didn't create Report.json.",

    # ---------------------------------------------------------------- compatibilidade
    "Compatibilidade": "Compatibility",
    "Veja o que funciona no macOS e escolha a versão para instalar. "
    "A versão recomendada já vem marcada.":
        "See what works on macOS and choose the version to install. "
        "The recommended version is already selected.",
    "Funciona": "Works",
    "Só com OCLP": "OCLP only",
    "Desativado": "Disabled",
    "<b>Versão do macOS:</b>": "<b>macOS version:</b>",
    "Esta versão só funciona com o OpenCore Legacy Patcher (OCLP), que precisa ser aplicado depois "
    "da instalação. Riscos: desliga proteções do macOS (SIP e AMFI), atualizações precisam do "
    "instalador completo, e o OCLP não tem suporte oficial para Hackintosh.":
        "This version only works with OpenCore Legacy Patcher (OCLP), which must be applied after "
        "installing. Risks: it turns off macOS protections (SIP and AMFI), updates need the full "
        "installer, and OCLP has no official support for Hackintosh.",
    "Entendo os riscos e quero usar o OpenCore Legacy Patcher":
        "I understand the risks and want to use OpenCore Legacy Patcher",
    "Não dá para instalar o macOS neste PC. ": "macOS can't be installed on this PC. ",
    "recomendado": "recommended",
    "precisa do OCLP da comunidade": "needs community OCLP",
    "precisa do OCLP": "needs OCLP",
    "Com o {}, esta peça fica desativada: {}.": "On {}, this part will be disabled: {}.",
    "Com o {}, estas peças ficam desativadas: {}.": "On {}, these parts will be disabled: {}.",
    "Tudo certo: todas as peças verificadas funcionam no {}.": "All good: every part checked works on {}.",
    " A versão recomendada para o seu PC é o {}.": " The recommended version for your PC is {}.",
    "Do {} ao {}": "From {} to {}",
    "A partir do {}": "From {} onward",
    "Até o {}": "Up to {}",
    " · com OCLP: ": " · with OCLP: ",
    "Só com o OpenCore Legacy Patcher: ": "Only with OpenCore Legacy Patcher: ",
    "Vídeo dedicado de notebook (Optimus) não funciona no macOS. Será desativado "
    "e a imagem fica com o vídeo integrado.":
        "Laptop dedicated graphics (Optimus) don't work on macOS. They will be disabled "
        "and the display will use the integrated graphics.",
    "Não funciona no macOS. Será desativado.": "Doesn't work on macOS. It will be disabled.",
    "Operação cancelada pelo motor.": "The engine cancelled the operation.",
    "Pergunta sem resposta válida: ": "Question without a valid answer: ",
    "O motor parou: ": "The engine stopped: ",
    "O motor parou: {}": "The engine stopped: {}",
    "Seu processador não tem as instruções SSE4.x. "
    "Versões do macOS mais novas que a Sierra (10.12) não rodam nele.":
        "Your CPU doesn't have SSE4.x instructions. "
        "macOS versions newer than Sierra (10.12) won't run on it.",
    "O relatório não tem nenhuma placa de vídeo. Gere o relatório de novo.":
        "The report has no graphics card. Create the report again.",
    "Nenhuma placa de vídeo deste PC funciona no macOS. "
    "Sem vídeo compatível não é possível instalar.":
        "None of this PC's graphics cards work on macOS. "
        "Without supported graphics, macOS can't be installed.",
    "O relatório não tem controladora de disco. Gere o relatório de novo.":
        "The report has no storage controller. Create the report again.",
    "A controladora Intel VMD não funciona no macOS. Desligue o VMD na BIOS "
    "e gere um relatório novo.":
        "The Intel VMD controller doesn't work on macOS. Turn off VMD in the BIOS "
        "and create a new report.",
    "Nenhum SSD/disco deste PC funciona no macOS. "
    "Considere um SSD NVMe compatível (os Western Digital costumam funcionar bem).":
        "None of this PC's SSDs/drives work on macOS. "
        "Consider a compatible NVMe SSD (Western Digital drives usually work well).",
    "<b>O macOS Tahoe está liberado, mesmo precisando do OCLP.</b><br>"
    "O OCLP oficial ainda não aplica os patches no Tahoe, então você vai precisar de uma "
    "versão feita pela comunidade (as mais usadas são chinesas). Elas não são oficiais: use por sua conta e risco.<br><br>"
    "<b>Onde baixar:</b><br>"
    "• <a href='{search}'>Busca no GitHub por \"OCLP Tahoe\", das mais estreladas para as menos</a><br>"
    "• <a href='{mod}'>OCLP-Mod</a>: {mod_note}<br>"
    "• <a href='{official}'>OCLP oficial</a>: {official_note}<br><br>"
    "<b>Antes de baixar, confira:</b> o número de estrelas, a data do último commit e se o projeto "
    "publica releases com notas de versão. Baixe só da página de Releases do próprio projeto, "
    "nunca de links em vídeos ou grupos.":
        "<b>macOS Tahoe is allowed, even though it needs OCLP.</b><br>"
        "Official OCLP doesn't patch Tahoe yet, so you'll need a community build "
        "(the most used ones are Chinese). They are not official: use them at your own risk.<br><br>"
        "<b>Where to download:</b><br>"
        "• <a href='{search}'>GitHub search for \"OCLP Tahoe\", most starred first</a><br>"
        "• <a href='{mod}'>OCLP-Mod</a>: {mod_note}<br>"
        "• <a href='{official}'>Official OCLP</a>: {official_note}<br><br>"
        "<b>Before downloading, check:</b> the star count, the date of the last commit, and whether the "
        "project publishes releases with release notes. Only download from the project's own Releases "
        "page, never from links in videos or groups.",
    "da Dortania. A última versão é a 2.5.1 de setembro de 2026, ainda sem suporte ao Tahoe.":
        "by Dortania. The latest version is 2.5.1 from September 2026, still without Tahoe support.",
    "feito por laobamac (chinês), é o fork mais popular, com cerca de 670 estrelas. Foi arquivado "
    "em junho de 2026 e não recebe mais atualizações. Desligue o \"SimpleHacAPI\" nas "
    "configurações dele, porque os servidores do projeto estão sendo desativados.":
        "made by laobamac (Chinese), it's the most popular fork, with about 670 stars. It was archived "
        "in June 2026 and no longer gets updates. Turn off \"SimpleHacAPI\" in its settings, "
        "because the project's servers are being shut down.",

    # ---------------------------------------------------------------- opções
    "Opções": "Options",
    "Ajustes extras. Os valores recomendados já vêm marcados.":
        "Extra settings. The recommended values are already selected.",
    "Automático: a opção oficial para esta versão do macOS": "Automatic: the official option for this macOS version",
    "AirportItlwm: usa o menu de Wi-Fi do próprio macOS (até o Sonoma)":
        "AirportItlwm: uses macOS's own Wi-Fi menu (up to Sonoma)",
    "itlwm: mais estável, escolhe a rede pelo app HeliPort": "itlwm: more stable, pick networks in the HeliPort app",
    "Em breve": "Coming soon",
    "No lugar de {}. {}": "Replaces {}. {}",
    "Wi-Fi Intel com suas redes já salvas": "Intel Wi-Fi with your networks pre-saved",
    "Grava o nome e a senha das suas redes na itlwm. Assim o PC já entra conectado "
    "no primeiro boot, sem precisar do app HeliPort.":
        "Saves your networks' names and passwords in itlwm, so the PC is already connected "
        "on first boot, without the HeliPort app.",
    "Usar a itlwm": "Use itlwm",
    "A senha fica gravada sem criptografia dentro da pasta EFI. Quem tiver uma cópia "
    "da sua EFI consegue ler. Não compartilhe a pasta EFI com outras pessoas.":
        "The password is stored unencrypted inside the EFI folder. Anyone with a copy "
        "of your EFI can read it. Don't share your EFI folder with other people.",
    "Nome da rede": "Network name",
    "Senha (vazio se for aberta)": "Password (empty if open)",
    "Mostrar": "Show",
    "Adicionar": "Add",
    "Funciona com redes WPA/WPA2 com senha e redes abertas. "
    "Redes WPA3 e corporativas (login e senha) não são suportadas pela itlwm.":
        "Works with password-protected WPA/WPA2 networks and open networks. "
        "WPA3 and enterprise networks (username and password) aren't supported by itlwm.",
    "Seu PC não tem Wi-Fi Intel, então esta opção não se aplica.":
        "Your PC doesn't have Intel Wi-Fi, so this option doesn't apply.",
    "Só a itlwm aceita redes salvas. A AirportItlwm, escolhida acima, "
    "conecta pelo menu de Wi-Fi do macOS.":
        "Only itlwm accepts saved networks. AirportItlwm, selected above, "
        "connects through the macOS Wi-Fi menu.",
    "rede aberta": "open network",
    "senha: ": "password: ",
    "Remover": "Remove",
    "Mais memória de vídeo na Intel integrada": "More video memory for Intel integrated graphics",
    "Na Intel integrada, a memória de vídeo é um pedaço da RAM. Com 8 GB ou mais de RAM, "
    "o macOS já mostra {} MB. Aqui você pode fazer ele mostrar mais.":
        "On Intel integrated graphics, video memory is a slice of the RAM. With 8 GB of RAM or more, "
        "macOS already shows {} MB. Here you can make it show more.",
    "Memória de vídeo:": "Video memory:",
    "A Acidanthera, que faz a WhateverGreen, não recomenda este ajuste. O ganho costuma ser "
    "pequeno: ajuda mais programas e jogos que não abrem com pouca memória de vídeo. Se "
    "aparecerem falhas na imagem, desligue esta opção e gere a EFI de novo.":
        "Acidanthera, the team behind WhateverGreen, doesn't recommend this tweak. The gain is usually "
        "small: it mostly helps apps and games that refuse to open with little video memory. If you "
        "see graphical glitches, turn this option off and build the EFI again.",
    "Carregue o relatório de hardware primeiro.": "Load the hardware report first.",
    "<b>Mais importante que a VRAM: o DVMT na BIOS.</b> Se ele estiver baixo, "
    "a tela pode piscar ou travar.<br>":
        "<b>More important than VRAM: DVMT in the BIOS.</b> If it's too low, "
        "the screen may flicker or freeze.<br>",
    "Só kexts oficiais e de confiança": "Official and trusted kexts only",
    "Baixa cada kext direto da Acidanthera, da Dortania, da OpenIntelWireless ou do "
    "autor original, e confere o arquivo com o hash publicado. Kexts de forks e "
    "espelhos ficam de fora, a não ser que você marque “Usar mesmo assim”.":
        "Downloads each kext straight from Acidanthera, Dortania, OpenIntelWireless or the "
        "original author, and checks the file against the published hash. Kexts from forks and "
        "mirrors are left out unless you tick “Use anyway”.",
    "Wi-Fi Intel:": "Intel Wi-Fi:",
    "Tela de boot no estilo Apple": "Apple-style boot screen",
    "Menu de inicialização gráfico com fundo branco e os ícones do tema GoldenGate "
    "da Acidanthera, no estilo do macOS Big Sur. Os ícones originais da Apple não podem "
    "ser distribuídos, por isso usamos esse tema livre.":
        "Graphical boot picker with a white background and Acidanthera's GoldenGate theme "
        "icons, in the style of macOS Big Sur. Apple's original icons can't be "
        "redistributed, so we use this free theme.",
    "Esconder itens técnicos (Recovery e “Reset NVRAM” aparecem ao apertar Espaço)":
        "Hide technical entries (Recovery and “Reset NVRAM” show up when you press Space)",
    "O menu espera você escolher o sistema. Use as setas ou o mouse e aperte Enter.":
        "The picker waits for you to choose a system. Use the arrow keys or the mouse and press Enter.",
    "Escolha a versão do macOS na etapa Compatibilidade primeiro.":
        "Choose the macOS version in the Compatibility step first.",
    "Não consegui escolher as kexts: {}": "Couldn't choose the kexts: {}",
    "{} oficiais": "{} official",
    "{} do autor original": "{} from the original author",
    "{} da comunidade": "{} from the community",
    "<b>{} kexts para este PC:</b> {}.": "<b>{} kexts for this PC:</b> {}.",
    "Ficou de fora por não ter versão oficial: {}. Sem ela, o que depende dela pode "
    "não funcionar. Marque abaixo para usar mesmo assim.":
        "Left out because it has no official version: {}. Without it, whatever depends on it may "
        "not work. Tick the box below to use it anyway.",
    "Ficaram de fora por não terem versão oficial: {}. Sem elas, o que depende delas "
    "pode não funcionar. Marque abaixo para usar mesmo assim.":
        "Left out because they have no official version: {}. Without them, whatever depends on them "
        "may not work. Tick the boxes below to use them anyway.",
    "Usar {} mesmo assim": "Use {} anyway",
    "Proteger o boot do OpenCore": "Protect the OpenCore boot entry",
    "Faz o OpenCore se colocar em primeiro na ordem de boot toda vez que liga. Assim uma "
    "atualização do Windows não passa o Windows Boot Manager na frente e o PC continua "
    "abrindo o menu do OpenCore.":
        "Makes OpenCore put itself first in the boot order every time it starts. That way a "
        "Windows update can't push Windows Boot Manager to the front, and the PC keeps "
        "opening the OpenCore picker.",
    "Vem desligado porque alguns firmwares não lidam bem com essa opção e o PC pode "
    "não ligar. Se isso acontecer, entre na BIOS, escolha o pendrive ou o SSD no menu "
    "de boot e gere a EFI de novo com esta opção desligada.":
        "Off by default because some firmwares don't handle this option well and the PC may "
        "not boot. If that happens, open the BIOS boot menu, pick the USB drive or the SSD "
        "and build the EFI again with this option off.",
    "Mostrar os discos como internos": "Show drives as internal",
    "Em algumas placas, o SSD ou HD SATA aparece no macOS com o ícone laranja de disco externo. "
    "Esta opção faz eles aparecerem como discos internos, como num Mac.":
        "On some boards, SATA SSDs and hard drives show up in macOS with the orange external drive icon. "
        "This option makes them show up as internal drives, like on a Mac.",
    "Boot protegido: o OpenCore fica sempre em primeiro": "Protected boot: OpenCore always stays first",
    "Discos SATA aparecem como internos": "SATA drives show up as internal",
    "Não há versão oficial desta kext.": "There is no official version of this kext.",

    # Wi-Fi
    "Digite o nome da rede.": "Type the network name.",
    "O nome da rede não pode começar nem terminar com espaço.": "The network name can't start or end with a space.",
    "O nome da rede tem mais de 32 caracteres.": "The network name is longer than 32 characters.",
    "Essa rede já está na lista.": "That network is already on the list.",
    "Dá para salvar até {} redes.": "You can save up to {} networks.",
    "A senha só pode ter letras sem acento, números e símbolos comuns.":
        "The password can only have unaccented letters, numbers and common symbols.",
    "A senha do Wi-Fi (WPA/WPA2) precisa ter de 8 a 63 caracteres.":
        "The Wi-Fi password (WPA/WPA2) must be 8 to 63 characters long.",
    "Esta kext não aceita redes salvas (só a itlwm aceita).": "This kext doesn't accept saved networks (only itlwm does).",

    # VRAM
    "{} MB (PC com {} GB de RAM ou mais)": "{} MB (PC with {} GB of RAM or more)",
    "Este PC não tem placa de vídeo integrada Intel.": "This PC doesn't have Intel integrated graphics.",
    "A {} ({}) não aceita esse ajuste. Ele funciona da geração "
    "Ivy Bridge até a Ice Lake.":
        "The {} ({}) doesn't support this tweak. It works from the "
        "Ivy Bridge generation up to Ice Lake.",
    "geração desconhecida": "unknown generation",
    "Valor de VRAM não suportado: {} MB": "Unsupported VRAM value: {} MB",
    "Na BIOS, procure “DVMT Pre-Allocated” (costuma ficar em Advanced › "
    "System Agent › Graphics Configuration) e escolha {} ou mais.":
        "In the BIOS, look for “DVMT Pre-Allocated” (usually under Advanced › "
        "System Agent › Graphics Configuration) and choose {} or more.",
    "Se existir “DVMT Total Gfx Mem”, escolha MAX.": "If there is a “DVMT Total Gfx Mem” option, choose MAX.",
    "Se a sua BIOS não tem essa opção, tudo bem: o app já aplica a correção "
    "automática (framebuffer-stolenmem e fbmem) na EFI.":
        "If your BIOS doesn't have this option, that's fine: the app already applies the "
        "automatic fix (framebuffer-stolenmem and fbmem) in the EFI.",

    # categorias e selos das kexts
    "Essenciais": "Required",
    "Sensores (VirtualSMC)": "Sensors (VirtualSMC)",
    "Rede cabeada": "Ethernet",
    "Teclado e touchpad": "Keyboard and touchpad",
    "Específicas da marca": "Brand specific",
    "Leitor de cartão": "Card reader",
    "Sincronia do processador": "CPU sync (TSC)",
    "Oficial": "Official",
    "Autor original": "Original author",
    "Comunidade": "Community",
    "Baixada dos Releases da Acidanthera, Dortania ou OpenIntelWireless.":
        "Downloaded from the Acidanthera, Dortania or OpenIntelWireless Releases.",
    "Do próprio autor do projeto: dos Releases dele ou o build original conferido por hash.":
        "From the project's own author: from their Releases, or the original build verified by hash.",
    "Vem de um fork, espelho ou build de teste. Não é a versão oficial.":
        "Comes from a fork, mirror or test build. It's not the official version.",
    "Versão oficial da OpenIntelWireless. Use com o app HeliPort "
    "para escolher a rede, ou deixe as redes já gravadas na kext.":
        "Official OpenIntelWireless version. Use it with the HeliPort app "
        "to pick a network, or have your networks saved in the kext.",
    "Arquivo publicado pela Acidanthera no bugtracker oficial.": "File published by Acidanthera on the official bugtracker.",
    "Versão oficial: vai até o macOS Sonoma 14.4. "
    "Do Sequoia em diante, a oficial é a itlwm.":
        "Official version: goes up to macOS Sonoma 14.4. "
        "From Sequoia on, the official option is itlwm.",
    "Fork da AirportItlwm com AWDL.": "AirportItlwm fork with AWDL.",
    "Acompanha a ForbiddenItlwm.": "Comes with ForbiddenItlwm.",
    "Experimental, para iGPUs Intel Xe.": "Experimental, for Intel Xe iGPUs.",
    "Build noturna (sem versão estável publicada).": "Nightly build (no stable release published).",
    "Projeto da comunidade chinesa para áudio no Tahoe.": "Chinese community project for audio on Tahoe.",
    "Projeto da comunidade chinesa para Wi-Fi Broadcom.": "Chinese community project for Broadcom Wi-Fi.",
    "Wi-Fi Realtek experimental.": "Experimental Realtek Wi-Fi.",
    "Cópia guardada pelo autor do OpCore-Simplify.": "Copy kept by the OpCore-Simplify author.",
    "Fork da kext do Mieze.": "Fork of Mieze's kext.",
    "Fork para internet via cabo USB do celular.": "Fork for internet through a phone's USB cable.",
    "O link do autor original saiu do ar (Bitbucket).": "The original author's link is gone (Bitbucket).",
    "Build original da autora (Laura Müller, v2.0.1), conferido por hash. O "
    "repositório oficial (github.com/Mieze/RealtekRTL8100) só tem o código-fonte, "
    "então o arquivo vem da cópia guardada pelo autor do OpCore-Simplify.":
        "Original build by the author (Laura Müller, v2.0.1), verified by hash. The "
        "official repository (github.com/Mieze/RealtekRTL8100) only has the source code, "
        "so the file comes from the copy kept by the OpCore-Simplify author.",
    "Fork do USBInjectAll (o original do RehabMan saiu do ar). "
    "Alguns chipsets precisam dela para o USB funcionar.":
        "Fork of USBInjectAll (RehabMan's original is gone). "
        "Some chipsets need it for USB to work.",
    "Fork da kext do 0xFireWolf.": "Fork of 0xFireWolf's kext.",
    "Troca pela AirportItlwm oficial (perde o AWDL/AirDrop).": "Swapped for the official AirportItlwm (loses AWDL/AirDrop).",
    "Só é usada com a ForbiddenItlwm.": "Only used with ForbiddenItlwm.",
    "Troca pela IntelMausi oficial da Acidanthera (mesmas placas Intel).":
        "Swapped for Acidanthera's official IntelMausi (same Intel cards).",

    # ---------------------------------------------------------------- mapear USB
    "Mapear USB": "Map USB",
    "Opcional. Ensina ao macOS quais portas USB o seu PC tem, para todas funcionarem na "
    "velocidade certa. Leva uns 5 minutos: é só plugar um pendrive em cada porta.":
        "Optional. Teaches macOS which USB ports your PC has, so they all work at the "
        "right speed. Takes about 5 minutes: just plug a flash drive into each port.",
    "Mapear as portas USB agora": "Map the USB ports now",
    "Disponível só no Windows, no PC que vai virar Hackintosh. Sem o mapa, a EFI usa o "
    "mapa genérico (UTBDefault) e você pode mapear depois de instalar.":
        "Only available on Windows, on the PC that will become a Hackintosh. Without a map, the EFI "
        "uses the generic map (UTBDefault) and you can map the ports after installing.",
    "Desligado: a EFI usa o mapa genérico (UTBDefault), que funciona para instalar, mas "
    "algumas portas podem ficar lentas ou sem funcionar. Ligado: você mapeia agora e a EFI "
    "já sai pronta.":
        "Off: the EFI uses the generic map (UTBDefault), which works for installing, but "
        "some ports may be slow or not work. On: you map them now and the EFI comes out ready.",
    "<b>Como fazer</b>": "<b>How to do it</b>",
    "Plugue um <b>pendrive USB 3</b> em uma porta. Espere ela ficar <span style='color:#146c2e'>"
    "verde</span> na lista. Tire e passe para a próxima porta, até fazer todas.":
        "Plug a <b>USB 3 flash drive</b> into a port. Wait for it to turn <span style='color:#146c2e'>"
        "green</span> in the list. Unplug it and move on to the next port, until you've done them all.",
    "Agora faça o mesmo com um aparelho <b>USB 2</b>: mouse, teclado ou um pendrive antigo. "
    "Assim o macOS aprende os dois lados de cada porta.":
        "Now do the same with a <b>USB 2</b> device: a mouse, keyboard or an old flash drive. "
        "This way macOS learns both sides of each port.",
    "Nas portas <b>USB-C</b>, plugue de um jeito e depois vire o conector e plugue de novo.":
        "On <b>USB-C</b> ports, plug in one way, then flip the connector and plug in again.",
    "Confira a lista: porta marcada = porta que vai funcionar no macOS. Bluetooth e câmera "
    "aparecem sozinhos como <i>Internas</i>.":
        "Check the list: ticked port = port that will work on macOS. Bluetooth and the camera "
        "show up on their own as <i>Internal</i>.",
    "Dica: não precisa reiniciar nem instalar nada. Pode usar hubs e extensões normalmente "
    "durante o mapa, mas prefira plugar direto no PC.":
        "Tip: no need to restart or install anything. Hubs and extension cables work while "
        "mapping, but plugging straight into the PC is better.",
    "Começar do zero": "Start over",
    "Baixando o leitor de portas USB (usbdump, do USBToolBox)…": "Downloading the USB port reader (usbdump, from USBToolBox)…",
    "Não consegui baixar o leitor de portas: {}": "Couldn't download the port reader: {}",
    "lado USB 3": "USB 3 side",
    "lado USB 2": "USB 2 side",
    "Interna {}": "Internal {}",
    "Porta {}": "Port {}",
    "usa {} vaga": "uses {} slot",
    "usa {} vagas": "uses {} slots",
    "<span style='color:#146c2e'>● Conectado agora: {}</span>": "<span style='color:#146c2e'>● Connected now: {}</span>",
    "Já vimos aqui: ": "Seen here before: ",
    "Nada plugado aqui ainda.": "Nothing plugged in here yet.",
    "{} de {} vagas": "{} of {} slots",
    "Nenhuma porta usada ainda. Mostrar todas as portas ({})": "No ports used yet. Show all ports ({})",
    "Esconder as portas sem uso": "Hide unused ports",
    "Mostrar também as portas sem uso ({})": "Also show unused ports ({})",
    "Continuando o mapa salvo antes. Plugue nas portas que faltam ou "
    "clique em “Começar do zero”.":
        "Continuing the map saved earlier. Plug into the ports that are left or "
        "click “Start over”.",
    "Mapa apagado. Plugue um pendrive na primeira porta.": "Map cleared. Plug a flash drive into the first port.",
    "Lendo as portas USB…": "Reading the USB ports…",
    "<span style='color:#c4271b'>Não consegui ler as portas: {}</span>":
        "<span style='color:#c4271b'>Couldn't read the ports: {}</span>",
    "{} detectou: {} ({})": "{} detected: {} ({})",
    "Pode tirar e plugar na próxima.": "You can unplug it and move to the next one.",
    "Pronto! Plugue um pendrive na primeira porta.": "Ready! Plug a flash drive into the first port.",
    "USB 2 (comum)": "USB 2 (standard)",
    "USB 3 (azul)": "USB 3 (blue)",
    "USB-C (funciona dos dois lados)": "USB-C (same port both ways)",
    "USB-C (lados diferentes)": "USB-C (different port each way)",
    "USB-C só USB 2": "USB-C, USB 2 only",
    "Interna (Bluetooth, câmera…)": "Internal (Bluetooth, camera…)",
    "Nenhuma porta marcada ainda. Plugue um aparelho nas portas que você usa.":
        "No ports ticked yet. Plug a device into the ports you use.",
    "{}: {} portas marcadas. O macOS aceita no máximo {} por controladora. "
    "Desmarque o lado USB 2 de portas que você só usa com coisas USB 3, ou portas "
    "que não usa.":
        "{}: {} ports ticked. macOS allows at most {} per controller. "
        "Untick the USB 2 side of ports you only use with USB 3 devices, or ports "
        "you don't use.",
    "Não consegui identificar a controladora USB “{}” de um jeito que o macOS "
    "reconheça.":
        "Couldn't identify the USB controller “{}” in a way macOS "
        "will recognize.",
    "Aparelho USB": "USB device",
    "Controladora USB": "USB controller",
    "Um aparelho puxou energia demais desta porta.": "A device drew too much power from this port.",
    "Erro na porta ({}).": "Port error ({}).",
    "O usbdump baixado não pôde ser conferido. Por segurança ele não foi executado.":
        "The downloaded usbdump couldn't be verified. For safety, it was not run.",
    "O mapa de USB só pode ser feito no Windows, no PC que vai virar Hackintosh.":
        "The USB map can only be made on Windows, on the PC that will become a Hackintosh.",
    "Não consegui ler as portas USB: {}": "Couldn't read the USB ports: {}",
    "O usbdump devolveu uma resposta que não entendi.": "usbdump returned a response I couldn't understand.",
    "Mapa USB": "USB Map",

    # ---------------------------------------------------------------- gerar EFI
    "Gerar EFI": "Build EFI",
    "Baixa o OpenCore e as kexts das fontes oficiais, confere cada arquivo e monta a pasta "
    "EFI com as suas opções.":
        "Downloads OpenCore and the kexts from official sources, verifies each file and builds "
        "the EFI folder with your options.",
    "✓ hash do GitHub": "✓ GitHub hash",
    "✓ hash fixado no app": "✓ hash pinned in the app",
    "✓ hash do repositório": "✓ repository hash",
    "✓ feito por você na etapa Mapear USB": "✓ made by you in the Map USB step",
    "sem hash publicado": "no published hash",
    "seu mapa": "your map",
    "As portas USB já estão mapeadas (UTBMap.kext). Se alguma porta não funcionar no macOS, volte à "
    "etapa Mapear USB, plugue um aparelho nela e gere a EFI de novo.":
        "The USB ports are already mapped (UTBMap.kext). If a port doesn't work on macOS, go back to "
        "the Map USB step, plug a device into it and build the EFI again.",
    "Depois de instalar, mapeie as portas USB: rode este app no Windows e use a etapa Mapear USB, "
    "ou use o USBToolBox (github.com/USBToolBox/tool).":
        "After installing, map the USB ports: run this app on Windows and use the Map USB step, "
        "or use USBToolBox (github.com/USBToolBox/tool).",
    "Coloque o UTBMap.kext gerado em EFI/OC/Kexts e apague o UTBDefault.kext.":
        "Put the generated UTBMap.kext in EFI/OC/Kexts and delete UTBDefault.kext.",
    "Abra o config.plist no ProperTree e use OC Snapshot (Ctrl+R) para atualizar a lista de kexts.":
        "Open config.plist in ProperTree and use OC Snapshot (Ctrl+R) to update the kext list.",
    "Salvar em:": "Save to:",
    "Alterar…": "Change…",
    "Abrir pasta da EFI": "Open EFI folder",
    "Passe pelas etapas Compatibilidade e Opções antes de gerar a EFI.":
        "Go through the Compatibility and Options steps before building the EFI.",
    "O relatório não veio com a pasta ACPI. Sem ela, a EFI sai sem os patches ACPI e "
    "dificilmente liga o macOS. No Hardware Sniffer, exporte o relatório completo e deixe a "
    "pasta ACPI ao lado do Report.json.":
        "The report came without the ACPI folder. Without it, the EFI has no ACPI patches and "
        "will hardly boot macOS. In Hardware Sniffer, export the full report and keep the "
        "ACPI folder next to Report.json.",
    "macOS: {}{}": "macOS: {}{}",
    " (precisa do OCLP depois da instalação)": " (needs OCLP after installing)",
    "Modelo de Mac (SMBIOS): {}": "Mac model (SMBIOS): {}",
    "automático": "automatic",
    "Kexts: {} ({} oficiais)": "Kexts: {} ({} official)",
    "Portas USB: {}": "USB ports: {}",
    "mapa feito por você ({} vagas)": "map made by you ({} slots)",
    "mapa genérico (UTBDefault), mapear depois": "generic map (UTBDefault), map later",
    "Menu de boot: {}": "Boot picker: {}",
    "branco, estilo Apple": "white, Apple style",
    "texto": "text",
    "Wi-Fi salvo: {}": "Saved Wi-Fi: {}",
    "Memória de vídeo: {} MB": "Video memory: {} MB",
    "O que vai entrar na EFI": "What goes into the EFI",
    "Onde salvar a EFI": "Where to save the EFI",
    "Não deu para gerar a EFI: ": "Couldn't build the EFI: ",
    "Geração cancelada. Nenhuma pasta foi alterada.": "Build cancelled. No folder was changed.",
    "Gerar de novo": "Build again",
    "EFI pronta em {}. O ocvalidate oficial do OpenCore conferiu o config.plist e não "
    "achou problemas.":
        "EFI ready at {}. OpenCore's official ocvalidate checked config.plist and "
        "found no issues.",
    "A EFI foi gerada em {}, mas o ocvalidate apontou problemas. Veja os detalhes "
    "técnicos.":
        "The EFI was built at {}, but ocvalidate reported issues. See the technical "
        "details.",
    "A EFI anterior foi guardada em {}.": "The previous EFI was kept at {}.",
    "EFI.anterior-": "EFI.previous-",
    "EFI.anterior-{}-{}": "EFI.previous-{}-{}",
    "Identidade do Mac (SMBIOS)": "Mac identity (SMBIOS)",
    "Modelo: {}": "Model: {}",
    "Número de série: {}": "Serial number: {}",
    "Gerado agora pelo macserial da Acidanthera. Antes de entrar no iMessage ou FaceTime, "
    "confira o número em checkcoverage.apple.com: o ideal é o site dizer que ele não é válido "
    "(assim ele não pertence a um Mac de verdade).":
        "Generated just now by Acidanthera's macserial. Before signing in to iMessage or FaceTime, "
        "check the serial at checkcoverage.apple.com: ideally the site says it's not valid "
        "(that way it doesn't belong to a real Mac).",
    "Kexts na EFI": "Kexts in the EFI",
    "• Nenhum ajuste obrigatório encontrado no relatório.": "• No required changes found in the report.",
    "Ajustes na BIOS": "BIOS settings",
    "Próximos passos": "Next steps",
    "1. Copie a pasta EFI para a raiz do pendrive, ao lado da pasta com.apple.recovery.boot "
    "(etapa Recovery).":
        "1. Copy the EFI folder to the root of the USB drive, next to the com.apple.recovery.boot "
        "folder (Recovery step).",
    "2. Inicie o PC pelo pendrive e escolha o instalador no menu de boot.":
        "2. Boot the PC from the USB drive and choose the installer in the boot picker.",

    # passos da montagem e avisos
    "Baixando o OpenCore": "Downloading OpenCore",
    "Baixando ícones e drivers (OcBinaryData)": "Downloading icons and drivers (OcBinaryData)",
    "Lendo as tabelas ACPI": "Reading the ACPI tables",
    "Baixando e conferindo as kexts": "Downloading and verifying the kexts",
    "Gerando o config.plist": "Generating config.plist",
    "Aplicando as suas opções": "Applying your options",
    "Conferindo com o ocvalidate": "Checking with ocvalidate",
    "Ative o modo UEFI e desligue o Legacy/CSM.": "Enable UEFI mode and turn off Legacy/CSM.",
    "Desligue o Secure Boot.": "Turn off Secure Boot.",
    "Ative o “Above 4G Decoding”.": "Enable “Above 4G Decoding”.",
    "Desligue o “Resizable BAR” / “Smart Access Memory”.": "Turn off “Resizable BAR” / “Smart Access Memory”.",
    "Não achei o macserial dentro do OpenCore baixado.": "Couldn't find macserial in the downloaded OpenCore.",
    "Não consegui ler o DSDT da pasta ACPI. A EFI foi gerada sem os patches ACPI.":
        "Couldn't read the DSDT from the ACPI folder. The EFI was built without ACPI patches.",
    "O relatório veio sem a pasta ACPI. A EFI foi gerada sem os patches ACPI e provavelmente "
    "não vai ligar o macOS. Gere o relatório de novo com o Hardware Sniffer, junto com a pasta ACPI.":
        "The report came without the ACPI folder. The EFI was built without ACPI patches and probably "
        "won't boot macOS. Create the report again with Hardware Sniffer, together with the ACPI folder.",
    "{} ficou de fora: {}": "{} was left out: {}",
    "As redes Wi-Fi não foram gravadas porque a itlwm não está na EFI.":
        "The Wi-Fi networks weren't saved because itlwm isn't in the EFI.",
    "A VRAM não foi alterada porque a Intel integrada não está ligada a uma tela.":
        "VRAM wasn't changed because the Intel integrated graphics isn't driving a display.",
    "O mapa USB não foi usado porque a kext USBToolBox não está na EFI.":
        "The USB map wasn't used because the USBToolBox kext isn't in the EFI.",
    "O mapa USB não foi usado: {}": "The USB map wasn't used: {}",
    "Mapa USB feito no Windows": "USB map made on Windows",
    "{} não tem fonte cadastrada.": "{} has no download source listed.",
    "O arquivo de {} não tem {}.kext dentro.": "The {} file doesn't contain {}.kext.",
    "ocvalidate não disponível neste sistema.": "ocvalidate isn't available on this system.",
    "Não consegui rodar o ocvalidate: {}": "Couldn't run ocvalidate: {}",
    "Menu de boot gráfico": "Graphical boot picker",
    "Faltam os temas GoldenGate e Chardonnay do OcBinaryData.": "The GoldenGate and Chardonnay themes from OcBinaryData are missing.",
    "Falta o ícone {} no tema.": "The {} icon is missing from the theme.",
    "Falta a pasta de fontes (Resources/Font) do OcBinaryData.": "The fonts folder (Resources/Font) from OcBinaryData is missing.",
    "Falta o driver OpenCanopy.efi.": "The OpenCanopy.efi driver is missing.",

    # downloads
    "O GitHub limitou as consultas deste computador (60 por hora). "
    "Espere alguns minutos e tente de novo.":
        "GitHub rate-limited this computer (60 requests per hour). "
        "Wait a few minutes and try again.",
    "Não encontrei {} no GitHub.": "Couldn't find {} on GitHub.",
    "O GitHub respondeu com erro {}.": "GitHub replied with error {}.",
    "Sem conexão com o GitHub ({}).": "No connection to GitHub ({}).",
    "Download cancelado.": "Download cancelled.",
    "O arquivo não existe mais nesse endereço: ": "The file no longer exists at this address: ",
    "Falha ao baixar {} ({}).": "Failed to download {} ({}).",
    "A AirportItlwm oficial não tem versão para este macOS. Use a itlwm.":
        "The official AirportItlwm has no build for this macOS. Use itlwm.",
    "Não achei o arquivo de {} no Release de {}/{}.": "Couldn't find the {} file in the {}/{} Release.",
    "{} não está no catálogo de fontes.": "{} isn't in the source catalog.",
    "O arquivo de {} não bate com o hash oficial. Ele foi apagado por segurança.":
        "The {} file doesn't match the official hash. It was deleted for safety.",
    "O arquivo de {} não bate com o do repositório da Dortania. Ele foi apagado por segurança.":
        "The {} file doesn't match the one in Dortania's repository. It was deleted for safety.",
    "O arquivo da {} não bate com o hash conferido. Por segurança ele foi "
    "apagado.":
        "The {} file doesn't match the verified hash. For safety, it was "
        "deleted.",

    # ---------------------------------------------------------------- recovery
    "Recovery do macOS": "macOS Recovery",
    "Baixa o instalador de recuperação direto dos servidores da Apple, para uma instalação "
    "limpa. Esta etapa funciona sozinha: não precisa das anteriores.":
        "Downloads the recovery installer straight from Apple's servers, for a clean "
        "install. This step works on its own: it doesn't need the previous ones.",
    "Conectando aos servidores da Apple…": "Connecting to Apple's servers…",
    "Baixando a lista de verificação…": "Downloading the chunklist…",
    "Baixando o Recovery": "Downloading Recovery",
    "Conferindo a assinatura da Apple": "Checking Apple's signature",
    "Origem: osrecovery.apple.com, usando o macrecovery da Acidanthera (equipe do OpenCore). "
    "Cada pedaço do arquivo é conferido contra uma lista assinada pela Apple, então um arquivo "
    "alterado é descartado.":
        "Source: osrecovery.apple.com, using Acidanthera's macrecovery (the OpenCore team). "
        "Every chunk of the file is checked against a list signed by Apple, so a tampered "
        "file is thrown away.",
    "<b>Versão:</b>": "<b>Version:</b>",
    "<b>Salvar em:</b>": "<b>Save to:</b>",
    "Escolher pasta…": "Choose folder…",
    "Baixar Recovery": "Download Recovery",
    "Abrir pasta": "Open folder",
    "Depois do download: montando o pendrive": "After the download: setting up the USB drive",
    "escolhida na etapa Compatibilidade": "chosen in the Compatibility step",
    "Onde salvar o Recovery": "Where to save Recovery",
    "Download cancelado. Os arquivos parciais foram apagados.": "Download cancelled. The partial files were deleted.",
    "{} de {} MB ({}%)": "{} of {} MB ({}%)",
    "{} MB/s, faltam ~{} min": "{} MB/s, ~{} min left",
    "Pronto! Recovery baixado e conferido com a assinatura da Apple ({} MB, produto {}). "
    "Pasta: {}":
        "Done! Recovery downloaded and verified with Apple's signature ({} MB, product {}). "
        "Folder: {}",
    "Baixar de novo": "Download again",
    "Pouco espaço livre: são necessários pelo menos 3 GB na pasta escolhida.":
        "Not enough free space: at least 3 GB are needed in the chosen folder.",
    "A imagem baixada está corrompida (pedaço {}). Baixe de novo.":
        "The downloaded image is corrupted (chunk {}). Download it again.",
    "A imagem baixada tem dados a mais. Baixe de novo.": "The downloaded image has extra data. Download it again.",
    "Os servidores da Apple recusaram o pedido. Tente de novo mais tarde.":
        "Apple's servers refused the request. Try again later.",
    "Falha de conexão com a Apple ({}). Confira a internet e tente de novo.":
        "Connection to Apple failed ({}). Check your internet and try again.",
    "A assinatura da Apple não confere ({}). O arquivo foi descartado.":
        "Apple's signature doesn't match ({}). The file was thrown away.",
    "chunklist inválido": "invalid chunklist",
    # 0.4.0: modo PC antigo (BIOS legacy) e etapa Gravar pendrive
    'Boot legacy':
        'Legacy boot',
    'Boot legacy (OpenDuet) para PCs sem UEFI\n\nEstes arquivos vêm do OpenCore oficial (Utilities/LegacyBoot).\n- boot: vai na raiz do pendrive, ao lado das pastas EFI e com.apple.recovery.boot.\n- boot0: código de boot gravado no primeiro setor do pendrive (MBR).\n- boot1f32: código de boot gravado no primeiro setor da partição FAT32.\n\nO jeito fácil: use a etapa Gravar pendrive do Hackintosh Builder Free, que formata o\npendrive e grava tudo sozinha. Para fazer à mão, veja Utilities/LegacyBoot/README.md\ndentro do zip do OpenCore.\n':
        'Legacy boot (OpenDuet) for PCs without UEFI\n\nThese files come from the official OpenCore (Utilities/LegacyBoot).\n- boot: goes in the root of the USB drive, next to the EFI and com.apple.recovery.boot folders.\n- boot0: boot code written to the first sector of the USB drive (MBR).\n- boot1f32: boot code written to the first sector of the FAT32 partition.\n\nThe easy way: use the Write USB drive step of Hackintosh Builder Free, which formats the\ndrive and writes everything on its own. To do it by hand, see Utilities/LegacyBoot/README.md\ninside the OpenCore zip.\n',
    'Deixe o boot em modo Legacy/CSM e coloque o pendrive em primeiro na ordem de boot (ou escolha o pendrive no menu de boot da placa, geralmente F8, F11 ou F12).':
        "Keep boot in Legacy/CSM mode and put the USB drive first in the boot order (or pick the USB drive in the board's boot menu, usually F8, F11 or F12).",
    'LEIA-ME.txt':
        'README.txt',
    'Não achei {} dentro do OpenCore baixado.':
        "Couldn't find {} inside the downloaded OpenCore.",
    'O PC está em modo BIOS legacy (sem UEFI). Tudo bem: na etapa Opções a EFI já vem no modo PC antigo, e a etapa Gravar pendrive prepara o pendrive para dar boot assim.':
        "This PC is in legacy BIOS mode (no UEFI). That's fine: in the Options step the EFI already comes in old PC mode, and the Write USB drive step prepares the drive to boot this way.",
    'PC antigo sem UEFI (BIOS legacy)':
        'Old PC without UEFI (legacy BIOS)',
    'Para placas antigas que só ligam em modo BIOS, como as de Core 2 Duo e as primeiras Core i3/i5/i7. A EFI vem com o OpenDuet, o boot legacy oficial do OpenCore, e a etapa Gravar pendrive prepara um pendrive MBR que dá boot nessas placas.':
        "For old boards that only boot in BIOS mode, like Core 2 Duo and first-generation Core i3/i5/i7 boards. The EFI comes with OpenDuet, OpenCore's official legacy boot, and the Write USB drive step prepares an MBR drive that boots on these boards.",
    'O relatório diz que este PC liga em modo BIOS legacy, por isso esta opção veio ligada.':
        'The report says this PC boots in legacy BIOS mode, so this option is on.',
    'O relatório diz que este PC liga em UEFI. Ligue só se a placa não tiver a opção UEFI.':
        'The report says this PC boots in UEFI. Turn this on only if the board has no UEFI option.',
    '1. Tire o pendrive com segurança (ícone do pendrive perto do relógio).':
        '1. Safely remove the USB drive (drive icon next to the clock).',
    '2. No PC do Hackintosh, ligue e aperte a tecla do menu de boot (geralmente F8, F11 ou F12).':
        '2. On the Hackintosh PC, power on and press the boot menu key (usually F8, F11 or F12).',
    '3. Escolha o pendrive que começa com UEFI. O menu branco do OpenCore abre: escolha o Recovery e siga a instalação.':
        '3. Pick the USB entry that starts with UEFI. The white OpenCore menu opens: choose Recovery and follow the installer.',
    '2. No PC antigo, entre na BIOS e coloque o pendrive (USB-HDD) em primeiro na ordem de boot, ou use o menu de boot (geralmente F8, F11 ou F12).':
        '2. On the old PC, enter the BIOS and put the USB drive (USB-HDD) first in the boot order, or use the boot menu (usually F8, F11 or F12).',
    '3. O PC lê o boot do pendrive, carrega o OpenDuet e abre o menu branco do OpenCore. Escolha o Recovery e siga a instalação.':
        '3. The PC reads the boot code from the drive, loads OpenDuet and opens the white OpenCore menu. Choose Recovery and follow the installer.',
    '4. Se aparecer só um cursor piscando, a placa não aceitou o boot desse pendrive: tente outra porta USB (de preferência USB 2.0, atrás do gabinete) ou outro pendrive.':
        '4. If you only see a blinking cursor, the board did not accept booting from this drive: try another USB port (preferably USB 2.0, on the back of the case) or another drive.',
    'Gravar pendrive':
        'Write USB drive',
    'Formata um pendrive e grava tudo nele: boot, EFI e Recovery. Você sai daqui com o pendrive pronto para ligar o Hackintosh.':
        'Formats a USB drive and writes everything to it: boot code, EFI and Recovery. You leave with the drive ready to boot the Hackintosh.',
    'Conferindo o pendrive…':
        'Checking the USB drive…',
    'Apagando e formatando o pendrive em FAT32 (MBR)…':
        'Erasing and formatting the USB drive as FAT32 (MBR)…',
    'Gravando o boot legacy (OpenDuet)…':
        'Writing the legacy boot code (OpenDuet)…',
    'Copiando EFI e Recovery para o pendrive…':
        'Copying EFI and Recovery to the USB drive…',
    'Aguardando a permissão de administrador (janela do Windows)…':
        'Waiting for administrator permission (Windows prompt)…',
    'A gravação parou sem terminar. Tente de novo com outro pendrive.':
        'Writing stopped before finishing. Try again with another USB drive.',
    'Atualizar lista':
        'Refresh list',
    'Entendo que tudo neste pendrive vai ser apagado':
        'I understand everything on this USB drive will be erased',
    'Apagar e gravar o pendrive':
        'Erase and write the USB drive',
    'Depois de gravar':
        'After writing',
    'Apagar o pendrive?':
        'Erase the USB drive?',
    '<b>Pendrive:</b>':
        '<b>USB drive:</b>',
    'Nenhum pendrive encontrado. Plugue um e clique em Atualizar lista.':
        'No USB drive found. Plug one in and click Refresh list.',
    'Gravar o pendrive só funciona no Windows.':
        'Writing the USB drive only works on Windows.',
    '<b>O que vai para o pendrive</b> (da pasta {}):':
        '<b>What goes on the USB drive</b> (from folder {}):',
    'Pasta EFI':
        'EFI folder',
    'Pasta EFI: ainda não existe. Gere na etapa Gerar EFI.':
        "EFI folder: doesn't exist yet. Build it in the Build EFI step.",
    'Recovery: não baixado (etapa Recovery). O pendrive fica só com a EFI.':
        'Recovery: not downloaded (Recovery step). The drive will only have the EFI.',
    'Modo PC antigo (BIOS legacy): boot do OpenDuet num pendrive MBR':
        'Old PC mode (legacy BIOS): OpenDuet boot on an MBR drive',
    'Modo UEFI: pendrive FAT32 (MBR), que as placas UEFI também aceitam':
        'UEFI mode: FAT32 (MBR) drive, which UEFI boards also accept',
    'Tudo no pendrive abaixo vai ser apagado para sempre:\n\n{}\n\nContinuar?':
        'Everything on the USB drive below will be erased for good:\n\n{}\n\nContinue?',
    'Pronto! O pendrive {}: está gravado e pronto para dar boot. Siga os passos abaixo.':
        'Done! USB drive {}: is written and ready to boot. Follow the steps below.',
    'Atenção: o pendrive escolhido é apagado por inteiro. Copie antes o que tiver nele. Só aparecem pendrives USB de até {} GB, nunca o disco do Windows.':
        'Warning: the chosen USB drive is erased completely. Copy anything on it first. Only USB drives up to {} GB are listed, never the Windows disk.',
    'Não consegui listar os pendrives: {}':
        "Couldn't list the USB drives: {}",
    'O jeito fácil: continue para a etapa Gravar pendrive. Ela formata o pendrive e grava a EFI, o Recovery e, no modo PC antigo, o boot legacy, tudo sozinha.':
        'The easy way: continue to the Write USB drive step. It formats the drive and writes the EFI, the Recovery and, in old PC mode, the legacy boot code, all on its own.',
    'Para fazer à mão: formate um pendrive de 4 GB ou mais em FAT32 e copie para a raiz dele as pastas EFI e com.apple.recovery.boot (e o arquivo boot da pasta Boot legacy, no modo PC antigo).':
        'To do it by hand: format a 4 GB or larger USB drive as FAT32 and copy the EFI and com.apple.recovery.boot folders to its root (plus the boot file from the Legacy boot folder, in old PC mode).',
    'Durante a instalação o macOS baixa o resto da Apple, então o PC precisa de internet: use cabo de rede ou Wi-Fi Intel com o itlwm já configurado.':
        'During installation macOS downloads the rest from Apple, so the PC needs internet: use Ethernet or Intel Wi-Fi with itlwm already set up.',
    'O pendrive foi formatado, mas o Windows não deu uma letra para ele.':
        'The USB drive was formatted, but Windows did not give it a drive letter.',
    'O primeiro setor do pendrive não tem uma tabela de partições MBR.':
        "The USB drive's first sector has no MBR partition table.",
    'O arquivo boot0 está incompleto.':
        'The boot0 file is incomplete.',
    'A partição do pendrive não está em FAT32.':
        "The USB drive's partition is not FAT32.",
    'O arquivo boot1f32 está incompleto.':
        'The boot1f32 file is incomplete.',
    'A pasta EFI não tem a pasta OC. Gere a EFI de novo.':
        'The EFI folder has no OC folder. Build the EFI again.',
    '{} · {} GB (disco {})':
        '{} · {} GB (disk {})',
    'O pendrive escolhido não está mais no disco {}. Nada foi apagado. Atualize a lista e escolha de novo.':
        'The chosen USB drive is no longer disk {}. Nothing was erased. Refresh the list and choose again.',
    'Não consegui ler o setor de boot do pendrive.':
        "Couldn't read the USB drive's boot sector.",
    'A gravação foi cancelada na janela de administrador. Nada foi apagado.':
        'Writing was cancelled in the administrator prompt. Nothing was erased.',
    'O diskpart não conseguiu formatar o pendrive:\n{}':
        'diskpart could not format the USB drive:\n{}',
    'Não consegui abrir o pendrive {}: (erro {}).':
        "Couldn't open USB drive {}: (error {}).",
    'Não consegui abrir a gravação como administrador (erro {}).':
        "Couldn't start writing as administrator (error {}).",
    'O pendrive {}: está em uso. Feche as janelas abertas nele e tente de novo.':
        'USB drive {}: is in use. Close any windows open on it and try again.',
    'Não consegui gravar o setor de boot do pendrive (erro {}).':
        "Couldn't write the USB drive's boot sector (error {}).",
    'Pendrive':
        'USB drive',
    'Falta o arquivo {} na pasta do boot legacy. Gere a EFI de novo.':
        'The {} file is missing from the legacy boot folder. Build the EFI again.',
    'Para instalar, use internet por cabo.':
        'Use a wired connection for the installation.',
    'A itlwm ainda não funciona com o seu Wi-Fi ({}), então esta opção não se aplica.':
        "itlwm doesn't work with your Wi-Fi ({}) yet, so this option doesn't apply.",
    'Se o som não sair, troque o número em alcid={} no config.plist por um destes: {}.':
        'If there is no sound, change the number in alcid={} in config.plist to one of these: {}.',
    'Driver de teste':
        'Test driver',
    'Drivers de teste':
        'Test drivers',
    'Atualmente compatível com drivers de teste. {}. Você instala o driver depois do macOS, e ele ainda pode falhar.':
        'Currently compatible with test drivers. {}. You install the driver after macOS, and it may still fail.',
    'Atualmente compatível com drivers de teste. Só no Sequoia e no Tahoe. Você instala o driver depois do macOS, e ele ainda pode falhar.':
        'Currently compatible with test drivers. Sequoia and Tahoe only. You install the driver after macOS, and it may still fail.',
    'Atualmente compatível com drivers de teste: {}. O funcionamento completo depende do driver, que você instala depois do macOS.':
        'Currently compatible with test drivers: {}. Full support depends on the driver, which you install after macOS.',
    'Estas peças são atualmente compatíveis com drivers de teste. Eles são feitos por voluntários, não pela Apple nem pelo fabricante, e ainda podem falhar.':
        'These parts are currently compatible with test drivers. They are made by volunteers, not by Apple or the manufacturer, and may still fail.',
    "• {}: <a href='{}'>abrir a página do driver</a>":
        "• {}: <a href='{}'>open the driver page</a>",
    'Primeiro instale o macOS. Depois abra a página do driver e siga as instruções de lá. Guarde uma cópia da sua EFI antes.':
        'Install macOS first. Then open the driver page and follow its instructions. Keep a copy of your EFI before you start.',
    'Só se o driver da NVIDIA não carregar: abra o config.plist no ProperTree e troque csr-active-config de 03080000 para 430A0000. É o valor testado pelo autor do driver, e protege menos.':
        "Only if the NVIDIA driver doesn't load: open config.plist in ProperTree and change csr-active-config from 03080000 to 430A0000. It's the value the driver's author tested, and it protects less.",
    '4. Já no macOS, abra o pendrive e dê dois cliques em Hackintosh Builder Free. Ele copia a EFI para o SSD e ajuda com serial e som.':
        '4. Once in macOS, open the USB drive and double-click Hackintosh Builder Free. It copies the EFI to the SSD and helps with serial and sound.',
    '5. Já no macOS, abra o pendrive e dê dois cliques em Hackintosh Builder Free, para ajustar serial e som. No PC antigo, o boot continua pelo pendrive.':
        '5. Once in macOS, open the USB drive and double-click Hackintosh Builder Free to adjust serial and sound. On an old PC, you keep starting from the USB drive.',
    'Se o macOS bloquear o app: abra Ajustes, Privacidade e Segurança, desça até o fim e clique em Abrir Mesmo Assim.':
        'If macOS blocks the app: open Settings, Privacy & Security, scroll to the bottom and click Open Anyway.',
    'App de pós-instalação, para usar depois no macOS':
        'Post-install app, to use later in macOS',
    "<br><br>Software livre sob a <a href='https://github.com/d3tecnologia/Hackintosh-Builder-Free'>GPL-3.0</a>, sem nenhuma garantia. Cópias modificadas precisam manter os créditos e usar outro nome.":
        "<br><br>Free software under the <a href='https://github.com/d3tecnologia/Hackintosh-Builder-Free'>GPL-3.0</a>, with no warranty. Modified copies must keep the credits and use another name.",
}
