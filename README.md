<div align="center">

# Hackintosh Builder Free

**Gere sua EFI do OpenCore no Windows, com janela gráfica e em poucos cliques.**
Detecção de hardware, compatibilidade, kexts oficiais, mapa USB e Recovery da Apple, tudo num app só.

por **d3tecnologia** · 🇧🇷 Português · 🇺🇸 [English](README.en.md)

![Plataforma](https://img.shields.io/badge/plataforma-Windows-0A72E8)
![OpenCore](https://img.shields.io/badge/OpenCore-1.0.x-555)
![macOS](https://img.shields.io/badge/macOS-High%20Sierra%20→%20Tahoe-111)
![Licença](https://img.shields.io/badge/licen%C3%A7a-GPL--3.0-green)
![Idiomas](https://img.shields.io/badge/idiomas-PT%20%7C%20EN-orange)

<img src="docs/screenshots/pt_2_compatibility.png" width="820" alt="Tela de compatibilidade do Hackintosh Builder Free">

</div>

---

## O que é

O **Hackintosh Builder Free** é um assistente para quem quer testar um **Hackintosh** em casa sem
pagar consultoria e sem decorar o guia da Dortania. Você abre o app no PC com Windows, segue 7
etapas e sai com:

- a pasta **EFI do OpenCore** pronta para o pendrive, já validada pelo `ocvalidate` oficial;
- o **mapa das portas USB** feito no próprio Windows (`UTBMap.kext`);
- o **Recovery do macOS** baixado direto dos servidores da Apple;
- o **pendrive pronto para dar boot**, gravado pelo próprio app (até em PC antigo, sem UEFI);
- um **app de Mac para depois da instalação**, já no pendrive: copia a EFI para o SSD, cria serial, ajusta o som e desfaz mudanças.

Se funcionar, ótimo: você já tem um Hackintosh. Se quiser refinar, a EFI é limpa, organizada e
fácil de levar para um profissional ajustar.

> O motor que escolhe kexts, patches ACPI e o `config.plist` é o
> [OpCore-Simplify](https://github.com/lzhoang2801/OpCore-Simplify), de lzhoang2801.
> O Hackintosh Builder Free adiciona a interface gráfica, as etapas novas e a política de fontes
> oficiais. Créditos completos em [NOTICE.md](NOTICE.md).

## O que ele faz

| | Etapa | O que acontece |
|---|---|---|
| 1 | **Seu hardware** | Um clique coleta as peças do PC com o Hardware Sniffer (baixado e conferido por hash) e gera o relatório com as tabelas ACPI. |
| 2 | **Compatibilidade** | Mostra peça por peça o que funciona em cada macOS e já marca a versão recomendada. Vídeo dedicado de notebook (Optimus) é desativado sozinho. O **Tahoe** fica sempre liberado, com aviso claro quando precisa do OCLP da comunidade. |
| 3 | **Opções** | Modo **PC antigo sem UEFI** (BIOS legacy) · só kexts oficiais e de confiança · Wi-Fi Intel (AirportItlwm ou itlwm) com redes já salvas · tela de boot **branca no estilo Apple** · boot do OpenCore protegido contra o Windows · discos SATA como internos · mais VRAM na Intel integrada. |
| 4 | **Mapear USB** | Opcional. Plugue um pendrive em cada porta: a porta acende em verde, o app conta as vagas (limite de 15 do macOS) e reconhece Bluetooth e câmera sozinho. A EFI sai com o `UTBMap.kext`. |
| 5 | **Gerar EFI** | Baixa o OpenCore e as kexts das fontes oficiais, confere cada arquivo, monta a EFI, gera o SMBIOS e valida com o `ocvalidate`. Mostra também os ajustes de BIOS e os próximos passos. |
| 6 | **Recovery** | Baixa o Recovery (High Sierra ao Tahoe) direto da Apple, com barra de progresso e assinatura conferida. Funciona sozinha. |
| 7 | **Gravar pendrive** | Formata o pendrive (com aviso e confirmação) e grava a EFI, o Recovery e, em PC antigo, o boot legacy do OpenDuet. Você sai com o pendrive pronto para ligar. |

## Fotos

<table>
<tr>
<td><img src="docs/screenshots/pt_1_hardware.png" alt="Etapa Seu hardware"><br><sub>1. Seu hardware</sub></td>
<td><img src="docs/screenshots/pt_3_options.png" alt="Etapa Opções"><br><sub>3. Opções</sub></td>
</tr>
<tr>
<td><img src="docs/screenshots/pt_4_usb_map.png" alt="Etapa Mapear USB"><br><sub>4. Mapear USB</sub></td>
<td><img src="docs/screenshots/pt_5_build_efi.png" alt="Etapa Gerar EFI"><br><sub>5. Gerar EFI</sub></td>
</tr>
<tr>
<td><img src="docs/screenshots/pt_6_recovery.png" alt="Etapa Recovery"><br><sub>6. Recovery do macOS</sub></td>
<td><img src="docs/screenshots/pt_7_pendrive.png" alt="Etapa Gravar pendrive"><br><sub>7. Gravar pendrive</sub></td>
</tr>
<tr>
<td><img src="docs/screenshots/boot_picker_white.png" alt="Tela de boot branca do OpenCore"><br><sub>Tela de boot branca (OpenCanopy), numa máquina virtual UEFI sem discos</sub></td>
<td><img src="docs/screenshots/boot_legacy_core2.png" alt="Menu do OpenCore num PC legacy"><br><sub>O mesmo menu num PC sem UEFI: máquina virtual com BIOS antiga e CPU Core 2 (Penryn), pendrive gravado pelo app</sub></td>
</tr>
</table>

## Como usar

1. Instale o **Python 3.13** em [python.org](https://www.python.org/downloads/windows/) e marque
   **"Add python.exe to PATH"**.
2. Baixe este projeto (**Code → Download ZIP**) e descompacte.
3. Dê dois cliques em **`Iniciar Hackintosh Builder Free.bat`**. Na primeira vez ele prepara tudo
   sozinho (1 a 2 minutos, precisa de internet).
4. Siga as etapas. Na última, **Gravar pendrive**, escolha o pendrive e o app formata e grava tudo
   (o Windows pede permissão de administrador). Se preferir fazer à mão, a pasta `EFI` e a
   `com.apple.recovery.boot` ficam ao lado do `.bat`.

## Hackintosh em PC antigo (Core 2 Duo e cia.)

Tem um PC parado, sem dinheiro para peças novas, e quer entrar na comunidade? Dá para tentar.
Placas antigas que só ligam em **modo BIOS** (sem UEFI) usam o **OpenDuet**, o boot legacy oficial
do OpenCore. O app cuida disso:

1. Na etapa **Seu hardware**, o relatório mostra se o PC liga em BIOS legacy.
2. Na etapa **Opções**, o cartão **PC antigo sem UEFI** já vem ligado nesse caso.
3. Na etapa **Gravar pendrive**, o app apaga o pendrive, cria uma partição FAT32 em **MBR**, grava o
   código de boot (`boot0` no disco e `boot1f32` na partição, os mesmos do `BootInstall` do OpenCore)
   e copia o OpenDuet, a EFI e o Recovery.
4. No PC antigo, coloque o pendrive em primeiro na ordem de boot. Se aparecer só um cursor piscando,
   troque de porta USB (prefira USB 2.0, atrás do gabinete) ou de pendrive.

O que esperar, sem enrolação:
- **Processador:** o macOS precisa de **SSE4.1**. Core 2 da série Penryn (45 nm) tem; os Core 2 mais
  antigos (65 nm) não têm e não rodam macOS moderno. A etapa **Compatibilidade** confere sozinha.
- **Versão do macOS:** quanto mais antigo o PC, mais antiga a versão. A etapa Compatibilidade mostra
  até onde cada peça vai.
- **Vídeo:** placas antigas só têm aceleração em versões antigas do macOS. Sem aceleração, o sistema
  liga, mas fica lento.
- Em processadores sem a instrução RDRAND (Sandy Bridge e anteriores, Core 2 incluído), o app usa o
  `HfsPlusLegacy.efi` no lugar do `HfsPlus.efi`, que travaria o boot.

É projeto de curioso: serve para aprender, mexer e se divertir. Para uso no dia a dia, um PC mais
novo dá muito menos trabalho.

O app abre no idioma do Windows (português ou inglês) e dá para trocar no seletor 🌐 da barra lateral.
Se algo der errado, os detalhes ficam em `%LOCALAPPDATA%\Hackintosh Builder Free\erros.log`.

## Integridade e transparência

A ideia é uma EFI **limpa e vanilla por padrão**, sem nada escondido:

- **Fontes oficiais.** Cada kext vem dos Releases da Acidanthera, Dortania, OpenIntelWireless ou do
  autor original. Forks e espelhos ficam de fora, a não ser que você marque "Usar mesmo assim". A
  lista completa de fontes está em [`app/kext_sources.py`](app/kext_sources.py).
- **Tudo conferido por hash.** Cada arquivo baixado é comparado com o SHA-256 publicado pelo GitHub,
  com um hash fixado no app ou com o hash do repositório. Arquivo que não bate é apagado.
- **Ferramentas também.** O Hardware Sniffer e o usbdump só rodam depois de conferidos.
- **Recovery assinado pela Apple.** Cada pedaço da imagem é checado contra o chunklist assinado.
- **Nada da Apple é distribuído** com o app, e as redes Wi-Fi salvas do seu PC nunca são lidas.
- **Código aberto.** Qualquer pessoa pode ler, conferir e compilar.

"Vanilla por padrão" quer dizer seguindo o guia da Dortania com kexts oficiais. Kexts da comunidade
marcadas por você e o OCLP de comunidade para o Tahoe ficam por sua conta.

## Aviso

Projeto **experimental e educacional**, sem garantia de funcionamento. A licença do macOS só permite
o uso em hardware da Apple: a responsabilidade pelo uso é de quem instala. Teste num SSD separado e
faça backup dos seus dados. Alguns antivírus estranham um `.bat` que baixa ferramentas: o código de
tudo o que ele faz está aqui no repositório.

**App de Mac em teste:** a parte de pós-instalação é nova e foi testada em discos virtuais, ainda não em
muitos PCs. Guarde o pendrive de instalação: por ele você inicia o PC e desfaz qualquer mudança.

## Para desenvolvedores

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python run.py
```

- Teste sem Windows com os relatórios de exemplo em `samples/` (inventados).
- `HBF_LANG=en` ou `HBF_LANG=pt` força o idioma; `HBF_USB_DEMO=1` simula um PC na etapa Mapear USB.
- Textos traduzidos ficam em `app/i18n_en.py`; confira com `python tools/check_translations.py`.

## Créditos

Criado por **d3tecnologia**. Construído sobre o trabalho de:
[OpCore-Simplify](https://github.com/lzhoang2801/OpCore-Simplify) (lzhoang2801, BSD-3) ·
[OpenCorePkg, OcBinaryData e kexts](https://github.com/acidanthera) (Acidanthera) ·
[OpenIntelWireless](https://github.com/OpenIntelWireless) ·
[USBToolBox](https://github.com/USBToolBox/tool) (Dhinak G, MIT) ·
[Hardware Sniffer](https://github.com/lzhoang2801/Hardware-Sniffer) ·
[Dortania](https://dortania.github.io/OpenCore-Install-Guide/).
Detalhes e licenças em [NOTICE.md](NOTICE.md).

## Licença

Copyright (C) 2026 **d3tecnologia**, sob a licença [GPL-3.0](LICENSE). Você pode usar, estudar, modificar e
compartilhar. Em troca, a sua versão precisa **manter os créditos**, **continuar com o código aberto** sob a
mesma licença e **usar outro nome**. Os termos completos estão no [NOTICE.md](NOTICE.md). O motor
OpCore-Simplify continua sob a BSD-3 do autor original.

<sub>Palavras-chave: hackintosh, opencore, efi, opencore efi generator, hackintosh windows,
usb mapping, utbmap, usbtoolbox, macos recovery, opencanopy, kexts, dortania, macOS Tahoe, Sequoia,
Sonoma, Ventura, Monterey, gerar efi hackintosh, mapear usb hackintosh, instalar macOS em PC,
hackintosh core 2 duo, hackintosh pc antigo, opencore legacy bios, openduet, pendrive mbr, hackintosh sem uefi.</sub>
