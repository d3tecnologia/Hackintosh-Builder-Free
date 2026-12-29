# Teste no Windows

Obrigado por testar! Anote o resultado de cada item (deu certo / deu errado + print).

1. Abrir: dois cliques em `Iniciar Hackintosh Builder Free.bat`. A janela abriu?
2. Seu hardware: clique em **Coletar hardware deste PC**.
   - Apareceu o relatório com as peças certas do seu PC?
   - Apareceu algum aviso sobre a pasta ACPI? Se sim, clique em **Tentar como administrador**.
3. Compatibilidade: a versão sugerida e a lista de peças fazem sentido?
4. Opções: as kexts listadas, o Wi-Fi e a VRAM aparecem certos para o seu PC?
   - Os cartões **Proteger o boot do OpenCore** (desligado) e **Mostrar os discos como internos** (ligado) aparecem?
5. Mapear USB: ligue **Mapear as portas USB agora**.
   - As portas acendem em verde quando você pluga um pendrive? O nome do pendrive aparece certo?
   - Teste pelo menos 2 portas USB 3 (pendrive USB 3 e depois um mouse), 1 USB-C (se tiver) e 1 USB 2.
   - Bluetooth e câmera (notebook) apareceram como **Interna**?
   - Quantas vagas o contador mostrou? Passou de 15 em alguma controladora?
6. Gerar EFI: clique em **Gerar EFI**.
   - Terminou com a faixa verde do ocvalidate?
   - Na lista de kexts aparece **UTBMap** (se você mapeou)?
   - A pasta `EFI` apareceu ao lado do `Iniciar Hackintosh Builder Free.bat`?
   - Houve algum aviso amarelo? Copie o texto.
7. Recovery: baixe uma versão (opcional, ~600 MB a 1 GB). Terminou com "Pronto"?
8. Gravar pendrive (use um pendrive sem nada importante: ele é apagado).
   - O pendrive apareceu na lista com o nome e o tamanho certos? O HD/SSD do PC **não** apareceu?
   - Marque "Entendo que tudo…" e clique em **Apagar e gravar o pendrive**. A janela de administrador
     do Windows apareceu? Terminou com "Pronto"?
   - Abra o pendrive no Explorador: tem as pastas `EFI` e `com.apple.recovery.boot` (se baixou)?
     Tem também o **Hackintosh Builder Free** (o app do Mac)?
   - Dê boot com ele no PC: o menu branco do OpenCore abriu?
9. PC antigo (se tiver um sem UEFI, ou uma placa com modo Legacy/CSM):
   - Em Opções, ligue **PC antigo sem UEFI**, gere a EFI e grave o pendrive.
   - No pendrive aparece também o arquivo `boot`?
   - Com a placa em modo Legacy/CSM, o menu branco do OpenCore abriu? Se ficou só um cursor
     piscando, anote a placa-mãe e a porta USB usada.
10. Idioma: no seletor 🌐 da barra lateral, escolha **English**.
   - O app reabriu em inglês, já com o relatório de hardware carregado?
   - Passe pelas etapas: sobrou algum texto em português? Algum texto cortado ou estranho?
   - Volte para **Português** no seletor: o app reabriu em português?
   - Se o seu Windows estiver em inglês (ou se tiver outro PC assim), o app já abriu em inglês sozinho?
11. Driver de teste (novo): na etapa 1, escolha `samples/exemplo_core_ultra9_rtx5090/Report.json`.
   - Em Compatibilidade, a RTX 5090 e o Wi-Fi 7 BE200 aparecem como **Driver de teste**, em amarelo?
   - Gere a EFI: o quadro **Drivers de teste** aparece com os dois links, e eles abrem no navegador?
   - Essa EFI é só demonstração. Não use no seu PC: gere a sua de novo a partir do seu relatório.

Se algo der erro, traga também:
- o arquivo `%LOCALAPPDATA%\Hackintosh Builder Free\erros.log` (se existir);
- a pasta `Relatório de hardware` (ou `Hardware Report`, com o app em inglês), ao lado do `Iniciar Hackintosh Builder Free.bat` (com o Report.json e a pasta ACPI);
- o texto de “Mostrar detalhes técnicos” na etapa Gerar EFI;
- se algo no mapa USB parecer errado: a pasta `Mapa USB` (ou `USB Map`) e o arquivo
  `%LOCALAPPDATA%\Hackintosh Builder Free\usbdump_ultimo.json`.

## App do Mac (novo): pós-instalação

O app do Windows grava **Hackintosh Builder Free** na raiz do pendrive. Teste no Hackintosh, nesta ordem, e
guarde o pendrive sem mudar nada até o fim.

1. No macOS, abra o pendrive e dê dois cliques no app. **Ele abriu direto ou o macOS bloqueou?**
2. **Diagnóstico:** as peças aparecem certas?
3. **Copiar EFI para o SSD:** o disco mostrado é o do macOS? Digite a senha e espere o "Pronto!".
4. Desligue, tire o pendrive, ponha o SSD em primeiro na BIOS e ligue. **O macOS iniciou?** Se houver Windows,
   ele ainda inicia?
5. **Inicialização limpa:** tire o texto, reinicie e confira.
6. **Desfazer mudanças:** volte a última e confira.

Se o PC não ligar pelo SSD, inicie pelo pendrive e use **Desfazer mudanças**. Mande foto do painel "Ao vivo" se
algo falhar (cubra o serial, se ele aparecer na foto).
