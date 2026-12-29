# Créditos e licenças

**Hackintosh Builder Free** foi criado por **d3tecnologia**.

Copyright (C) 2026 d3tecnologia

Este programa é software livre: você pode redistribuí-lo e modificá-lo sob os termos da **GNU General Public
License, versão 3**, publicada pela Free Software Foundation (texto completo em `LICENSE`). Ele é distribuído
na esperança de ser útil, mas **sem nenhuma garantia**.

### Se você copiar ou modificar

- Mantenha este arquivo, o `LICENSE` e os avisos de copyright.
- Publique o código-fonte completo da sua versão, também sob a GPL-3.0.
- Diga claramente que a sua versão foi modificada, e quando.

### Termos adicionais (seção 7 da GPL-3.0)

- **7(b), atribuição:** mantenha o crédito "Hackintosh Builder Free, por d3tecnologia", com o link
  <https://github.com/d3tecnologia/Hackintosh-Builder-Free>, neste arquivo e na tela "Sobre e créditos".
- **7(c), origem:** não apresente uma versão modificada como se fosse a original.
- **7(e), nomes e marcas:** a licença não dá direito de usar os nomes "Hackintosh Builder Free" e
  "d3tecnologia" para identificar ou divulgar versões modificadas. Use outro nome.

A GPL-3.0 vale para o código da d3tecnologia. As partes abaixo continuam sob a licença de seus autores.

## OpCore-Simplify (pasta `engine/`)

O motor que gera a EFI vem do [OpCore-Simplify](https://github.com/lzhoang2801/OpCore-Simplify),
© 2024 lzhoang2601, sob a licença BSD 3-Clause (texto completo em `engine/LICENSE`).

Versão de origem: commit `5bf600f64177bd9ec73a571eacc561a5519a37b6`.
Mudanças que fizermos dentro de `engine/` ficam registradas no histórico do git.

## macrecovery (pasta `third_party/macrecovery/`)

`macrecovery.py` vem do [OpenCorePkg](https://github.com/acidanthera/OpenCorePkg) (Acidanthera),
licença BSD 3-Clause (texto em `third_party/macrecovery/LICENSE.txt`). Versão de origem: commit
`88e19d976c6a62375116193f93d164026388ae77`, sem alterações.

## Outros componentes

- [OpenCorePkg](https://github.com/acidanthera/OpenCorePkg) e os kexts da Acidanthera: baixados das releases oficiais.
- [OcBinaryData](https://github.com/acidanthera/OcBinaryData) (Acidanthera): ícones dos temas GoldenGate e
  Chardonnay, usados no menu de boot. O tema "GoldenGateClaro" é só a junção dos dois, feita na hora de
  gerar a EFI; nenhum arquivo deles é distribuído junto com este app.
- [OpenIntelWireless](https://github.com/OpenIntelWireless) (itlwm, IntelBluetoothFirmware) e os demais kexts:
  baixados das releases de cada autor, listados em `app/kext_sources.py`.
- [Hardware Sniffer](https://github.com/lzhoang2801/Hardware-Sniffer): coleta do hardware no Windows.
- [USBToolBox tool](https://github.com/USBToolBox/tool), © 2021-2022 Dhinak G, licença MIT (texto em
  `third_party/licenses/USBToolBox-MIT.txt`): a lógica do mapa USB
  (`app/usb_map.py`: leitura das portas, palpite do tipo de conector e formato do UTBMap.kext) foi adaptada dela.
- [usbdump](https://github.com/USBToolBox/usbdump) (USBToolBox), licença MS-PL: lê as portas USB no Windows.
  É baixado da release oficial 0.2 e conferido por hash; não é distribuído junto com este app.
- [macserial](https://github.com/acidanthera/OpenCorePkg) (Acidanthera), licença BSD 3-Clause: vai dentro do app de Mac
  (pasta `mac/`), sem alterações, tirado da release oficial do OpenCore 1.0.8. Só a assinatura local do arquivo muda.
- [GateKeeper-Tools](https://github.com/chris1111/GateKeeper-Tools), de chris1111: inspirou a tela "Liberar app
  bloqueado" do app de Mac. Nenhum código dele foi usado.
- [AppleALC](https://github.com/acidanthera/AppleALC) (vit9696, Acidanthera), licença BSD 3-Clause (texto em
  `third_party/licenses/AppleALC-BSD-3-Clause.txt`): origem da lista de layouts de som usada pelo motor e pelo app de Mac.
- [PySide6 / Qt](https://www.qt.io/qt-for-python): interface gráfica (LGPLv3).

---

# Credits and licenses (English)

**Hackintosh Builder Free** was created by **d3tecnologia**.

Copyright (C) 2026 d3tecnologia

This program is free software: you can redistribute it and/or modify it under the terms of the **GNU General
Public License, version 3**, as published by the Free Software Foundation (full text in `LICENSE`). It is
distributed in the hope that it will be useful, but **without any warranty**.

If you copy or modify it: keep this file, `LICENSE` and the copyright notices; publish the complete source code of
your version, also under GPL-3.0; and state clearly that you changed it, and when.

**Additional terms (GPL-3.0 section 7):**

- **7(b), attribution:** keep the credit "Hackintosh Builder Free, by d3tecnologia", with the link
  <https://github.com/d3tecnologia/Hackintosh-Builder-Free>, in this file and in the "About and credits" screen.
- **7(c), origin:** do not present a modified version as the original.
- **7(e), names and marks:** the license does not grant the right to use the names "Hackintosh Builder Free" and
  "d3tecnologia" to identify or promote modified versions. Use another name.

GPL-3.0 covers d3tecnologia's code. The parts below remain under their authors' licenses.

- **OpCore-Simplify** (`engine/` folder): [github.com/lzhoang2801/OpCore-Simplify](https://github.com/lzhoang2801/OpCore-Simplify),
  © 2024 lzhoang2601, BSD 3-Clause license (full text in `engine/LICENSE`). Source version: commit
  `5bf600f64177bd9ec73a571eacc561a5519a37b6`. Changes we make inside `engine/` are recorded in the git history.
- **macrecovery** (`third_party/macrecovery/`): from [OpenCorePkg](https://github.com/acidanthera/OpenCorePkg)
  (Acidanthera), BSD 3-Clause (text in `third_party/macrecovery/LICENSE.txt`). Source version: commit
  `88e19d976c6a62375116193f93d164026388ae77`, unchanged.
- **OpenCorePkg** and Acidanthera's kexts: downloaded from the official releases.
- **OcBinaryData** (Acidanthera): GoldenGate and Chardonnay theme icons for the boot picker. The
  "GoldenGateClaro" theme is just the two combined while building the EFI; none of their files ship with this app.
- **OpenIntelWireless** (itlwm, IntelBluetoothFirmware) and the other kexts: downloaded from each author's
  releases, listed in `app/kext_sources.py`.
- **Hardware Sniffer**: hardware detection on Windows.
- **USBToolBox tool**, © 2021-2022 Dhinak G, MIT license (`third_party/licenses/USBToolBox-MIT.txt`): the USB mapping logic (`app/usb_map.py`: reading the
  ports, guessing the connector type and the UTBMap.kext format) was adapted from it.
- **usbdump** (USBToolBox), MS-PL license: reads the USB ports on Windows. Downloaded from the official 0.2
  release and verified by hash; it doesn't ship with this app.
- **macserial** (Acidanthera), BSD 3-Clause: ships inside the Mac app (`mac/` folder), unchanged, from the official
  OpenCore 1.0.8 release. Only the file's local signature differs.
- **GateKeeper-Tools** by chris1111: inspired the Mac app's "Unblock an app" screen. None of its code was used.
- **AppleALC** (vit9696, Acidanthera), BSD 3-Clause (`third_party/licenses/AppleALC-BSD-3-Clause.txt`): source of the
  sound layout list used by the engine and the Mac app.
- **PySide6 / Qt**: graphical interface (LGPLv3).
