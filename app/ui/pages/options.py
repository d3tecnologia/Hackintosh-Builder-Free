from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QFrame, QHBoxLayout, QLabel, QLayout, QLineEdit,
    QPushButton, QScrollArea,
    QVBoxLayout, QWidget,
)

from app import boot_extras, boot_picker, engine_bridge, igpu_vram, kext_sources, wifi_networks
from app.ui.widgets import Banner, Page, ScrollColumn, Switch
from app.i18n import _

TIER_CHIP = {
    kext_sources.OFICIAL: ("#e8f7ec", "#146c2e"),
    kext_sources.AUTOR: ("#eef5fe", "#0a4f9e"),
    kext_sources.COMUNIDADE: ("#fff6e0", "#7a5200"),
}

WIFI_CHOICES = [
    (engine_bridge.WIFI_AUTO, _("Automático: a opção oficial para esta versão do macOS")),
    (engine_bridge.WIFI_AIRPORT, _("AirportItlwm: usa o menu de Wi-Fi do próprio macOS (até o Sonoma)")),
    (engine_bridge.WIFI_ITLWM, _("itlwm: mais estável, escolhe a rede pelo app HeliPort")),
]


def _chip(text, tier):
    bg, fg = TIER_CHIP[tier]
    lbl = QLabel(text)
    lbl.setAlignment(Qt.AlignCenter)
    lbl.setMinimumWidth(104)
    lbl.setStyleSheet("background: {}; color: {}; border-radius: 10px; padding: 3px 10px; font-size: 12px;".format(bg, fg))
    return lbl


class OptionCard(QFrame):
    """Cartão com título, explicação e um interruptor."""

    def __init__(self, title, text, checked=True, soon=False, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 14, 18, 14)
        lay.setSpacing(8)
        head = QHBoxLayout()
        texts = QVBoxLayout()
        texts.setSpacing(2)
        name = QLabel("<b>{}</b>".format(title))
        name.setStyleSheet("font-size: 15px;")
        desc = QLabel(text)
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #515154;")
        texts.addWidget(name)
        texts.addWidget(desc)
        head.addLayout(texts, 1)
        if soon:
            chip = QLabel(_("Em breve"))
            chip.setStyleSheet("background: #f2f2f4; color: #6e6e73; border-radius: 10px; padding: 3px 10px; font-size: 12px;")
            head.addWidget(chip, 0, Qt.AlignVCenter)
        self.switch = Switch(checked and not soon)
        self.switch.setEnabled(not soon)
        head.addWidget(self.switch, 0, Qt.AlignVCenter)
        lay.addLayout(head)
        self.content = QVBoxLayout()
        self.content.setSpacing(6)
        lay.addLayout(self.content)


class KextRow(QWidget):
    def __init__(self, item, parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 4, 0, 4)
        lay.setSpacing(12)
        text = QVBoxLayout()
        text.setSpacing(1)
        title = "<b>{}</b>  <span style='color:#86868b'>{}</span>".format(item.name, item.category)
        name = QLabel(title)
        text.addWidget(name)
        lines = []
        if item.replaced_from:
            lines.append(_("No lugar de {}. {}").format(item.replaced_from, item.description))
        elif item.note:
            lines.append(item.note)
        if item.source and item.source.page:
            lines.append("<a href='{0}'>{1}</a>".format(
                item.source.page, item.source.page.replace("https://", "")))
        detail = QLabel("<br>".join(lines))
        detail.setWordWrap(True)
        detail.setOpenExternalLinks(True)
        detail.setStyleSheet("color: #6e6e73; font-size: 12px;")
        text.addWidget(detail)
        lay.addLayout(text, 1)
        chip = _chip(kext_sources.TIER_LABELS[item.tier], item.tier)
        chip.setToolTip(kext_sources.TIER_HELP[item.tier])
        lay.addWidget(chip, 0, Qt.AlignTop)


class WifiNetworksCard(OptionCard):
    """Redes Wi-Fi digitadas pelo usuário, gravadas na itlwm."""

    def __init__(self, on_change, use_itlwm, parent=None):
        super().__init__(
            _("Wi-Fi Intel com suas redes já salvas"),
            _("Grava o nome e a senha das suas redes na itlwm. Assim o PC já entra conectado "
            "no primeiro boot, sem precisar do app HeliPort."),
            checked=False)
        self.networks = []
        self._on_change = on_change
        self.switch.toggled.connect(self._toggled)

        self.hint = QLabel()
        self.hint.setWordWrap(True)
        self.hint.setStyleSheet("color: #6e6e73;")
        self.content.addWidget(self.hint)
        self.itlwm_btn = QPushButton(_("Usar a itlwm"))
        self.itlwm_btn.clicked.connect(use_itlwm)
        self.content.addWidget(self.itlwm_btn, 0, Qt.AlignLeft)

        self.form = QWidget()
        fl = QVBoxLayout(self.form)
        fl.setContentsMargins(0, 4, 0, 0)
        fl.setSpacing(8)
        fl.addWidget(Banner(
            _("A senha fica gravada sem criptografia dentro da pasta EFI. Quem tiver uma cópia "
            "da sua EFI consegue ler. Não compartilhe a pasta EFI com outras pessoas."), "warn"))
        self.list_box = QVBoxLayout()
        self.list_box.setSpacing(4)
        fl.addLayout(self.list_box)

        row = QHBoxLayout()
        self.ssid = QLineEdit()
        self.ssid.setPlaceholderText(_("Nome da rede"))
        self.password = QLineEdit()
        self.password.setPlaceholderText(_("Senha (vazio se for aberta)"))
        self.password.setEchoMode(QLineEdit.Password)
        self.show_pw = QCheckBox(_("Mostrar"))
        self.show_pw.toggled.connect(lambda on: self.password.setEchoMode(
            QLineEdit.Normal if on else QLineEdit.Password))
        add = QPushButton(_("Adicionar"))
        add.clicked.connect(self._add)
        self.ssid.returnPressed.connect(self._add)
        self.password.returnPressed.connect(self._add)
        row.addWidget(self.ssid, 1)
        row.addWidget(self.password, 1)
        row.addWidget(self.show_pw)
        row.addWidget(add)
        fl.addLayout(row)
        self.error = QLabel()
        self.error.setStyleSheet("color: #c4271b;")
        self.error.hide()
        fl.addWidget(self.error)
        tip = QLabel(_("Funciona com redes WPA/WPA2 com senha e redes abertas. "
                     "Redes WPA3 e corporativas (login e senha) não são suportadas pela itlwm."))
        tip.setWordWrap(True)
        tip.setStyleSheet("color: #6e6e73; font-size: 12px;")
        fl.addWidget(tip)
        self.content.addWidget(self.form)
        self.update_state(False, False)

    def update_state(self, has_intel, uses_itlwm, unsupported=None):
        self.unsupported = unsupported
        self.has_intel, self.uses_itlwm = has_intel, uses_itlwm
        self.switch.setEnabled(has_intel)
        if not has_intel and self.switch.isChecked():
            self.switch.setChecked(False)
        on = self.switch.isChecked()
        if not has_intel:
            self.hint.setText(
                _("A itlwm ainda não funciona com o seu Wi-Fi ({}), então esta opção não se aplica.").format(unsupported)
                if unsupported else _("Seu PC não tem Wi-Fi Intel, então esta opção não se aplica."))
        elif on and not uses_itlwm:
            self.hint.setText(_("Só a itlwm aceita redes salvas. A AirportItlwm, escolhida acima, "
                              "conecta pelo menu de Wi-Fi do macOS."))
        else:
            self.hint.setText("")
        self.hint.setVisible(bool(self.hint.text()))
        self.itlwm_btn.setVisible(has_intel and on and not uses_itlwm)
        self.form.setVisible(has_intel and on)

    def active_networks(self):
        if self.switch.isChecked() and self.has_intel and self.uses_itlwm:
            return list(self.networks)
        return []

    def _toggled(self, _on):
        self.update_state(self.has_intel, self.uses_itlwm, self.unsupported)
        self._on_change()

    def _add(self):
        ssid, pw = self.ssid.text(), self.password.text()
        error = wifi_networks.validate(ssid, pw, self.networks)
        self.error.setText(error or "")
        self.error.setVisible(bool(error))
        if error:
            return
        self.networks.append(wifi_networks.WifiNetwork(ssid, pw))
        self.ssid.clear()
        self.password.clear()
        self.ssid.setFocus()
        self._render()
        self._on_change()

    def _remove(self, net):
        self.networks.remove(net)
        self._render()
        self._on_change()

    def _render(self):
        while self.list_box.count():
            item = self.list_box.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)
                widget.deleteLater()
        for net in self.networks:
            row = QWidget()
            rl = QHBoxLayout(row)
            rl.setContentsMargins(0, 0, 0, 0)
            kind = _("rede aberta") if net.is_open else _("senha: ") + "•" * 8
            label = QLabel("<b>{}</b>  <span style='color:#86868b'>{}</span>".format(
                net.ssid.replace("&", "&amp;").replace("<", "&lt;"), kind))
            rl.addWidget(label, 1)
            rm = QPushButton(_("Remover"))
            rm.clicked.connect(lambda _=False, n=net: self._remove(n))
            rl.addWidget(rm)
            self.list_box.addWidget(row)


class VramCard(OptionCard):
    """VRAM da iGPU Intel: opcional, desligado, com aviso e guia do DVMT."""

    def __init__(self, on_change, parent=None):
        super().__init__(
            _("Mais memória de vídeo na Intel integrada"),
            _("Na Intel integrada, a memória de vídeo é um pedaço da RAM. Com 8 GB ou mais de RAM, "
            "o macOS já mostra {} MB. Aqui você pode fazer ele mostrar mais.").format(igpu_vram.DEFAULT_VRAM_MB),
            checked=False)
        self._on_change = on_change
        self.switch.toggled.connect(self._toggled)

        self.reason = QLabel()
        self.reason.setWordWrap(True)
        self.reason.setStyleSheet("color: #6e6e73;")
        self.content.addWidget(self.reason)

        self.form = QWidget()
        fl = QVBoxLayout(self.form)
        fl.setContentsMargins(0, 4, 0, 0)
        fl.setSpacing(8)
        row = QHBoxLayout()
        row.addWidget(QLabel(_("Memória de vídeo:")))
        self.amount = QComboBox()
        for choice in igpu_vram.CHOICES:
            self.amount.addItem(choice.label, choice.mb)
        self.amount.currentIndexChanged.connect(lambda _i: self._on_change())
        row.addWidget(self.amount, 1)
        fl.addLayout(row)
        fl.addWidget(Banner(
            _("A Acidanthera, que faz a WhateverGreen, não recomenda este ajuste. O ganho costuma ser "
            "pequeno: ajuda mais programas e jogos que não abrem com pouca memória de vídeo. Se "
            "aparecerem falhas na imagem, desligue esta opção e gere a EFI de novo."), "warn"))
        self.content.addWidget(self.form)

        self.guide = QLabel()
        self.guide.setWordWrap(True)
        self.guide.setStyleSheet("color: #515154; font-size: 12px;")
        self.content.addWidget(self.guide)
        self.eligible = False
        self.update_state(None)

    def update_state(self, report):
        if report is None:
            ok, _name, why = False, None, _("Carregue o relatório de hardware primeiro.")
            codename = ""
        else:
            ok, _name, why = igpu_vram.eligibility(report)
            found = igpu_vram.find_igpu(report)
            codename = found[1].get("Codename", "") if found else ""
        self.eligible = ok
        self.switch.setEnabled(ok)
        if not ok and self.switch.isChecked():
            self.switch.setChecked(False)
        self.reason.setText(why)
        self.reason.setVisible(bool(why))
        self.form.setVisible(ok and self.switch.isChecked())
        if ok:
            steps = igpu_vram.dvmt_guide(codename)
            self.guide.setText(_("<b>Mais importante que a VRAM: o DVMT na BIOS.</b> Se ele estiver baixo, "
                               "a tela pode piscar ou travar.<br>") + "<br>".join("• " + t for t in steps))
        self.guide.setVisible(ok)

    def selected_mb(self):
        if self.eligible and self.switch.isChecked():
            return self.amount.currentData()
        return None

    def _toggled(self, on):
        self.form.setVisible(self.eligible and on)
        self._on_change()


class OptionsPage(Page):
    title = _("Opções")
    subtitle = _("Ajustes extras. Os valores recomendados já vêm marcados.")

    def __init__(self, state, parent=None):
        super().__init__(state, parent)
        self._key = None
        self.plan = None
        self.keep = set()
        self.wifi = engine_bridge.WIFI_AUTO

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.viewport().setAutoFillBackground(False)
        holder = ScrollColumn()
        col = QVBoxLayout(holder)
        col.setContentsMargins(0, 0, 8, 0)
        col.setSpacing(12)
        self.scroll.setWidget(holder)
        self.body.addWidget(self.scroll, 1)

        self.banner = Banner("", "warn")
        self.banner.hide()
        col.addWidget(self.banner)

        self.legacy_card = OptionCard(
            _("PC antigo sem UEFI (BIOS legacy)"),
            _("Para placas antigas que só ligam em modo BIOS, como as de Core 2 Duo e as primeiras "
              "Core i3/i5/i7. A EFI vem com o OpenDuet, o boot legacy oficial do OpenCore, e a etapa "
              "Gravar pendrive prepara um pendrive MBR que dá boot nessas placas."),
            checked=False)
        self.legacy_card.switch.toggled.connect(self._legacy_changed)
        self.legacy_tip = QLabel()
        self.legacy_tip.setWordWrap(True)
        self.legacy_tip.setStyleSheet("color: #6e6e73; font-size: 12px;")
        self.legacy_card.content.addWidget(self.legacy_tip)
        col.addWidget(self.legacy_card)
        self._legacy_for = None

        self.kext_card = OptionCard(
            _("Só kexts oficiais e de confiança"),
            _("Baixa cada kext direto da Acidanthera, da Dortania, da OpenIntelWireless ou do "
            "autor original, e confere o arquivo com o hash publicado. Kexts de forks e "
            "espelhos ficam de fora, a não ser que você marque “Usar mesmo assim”."))
        self.kext_card.switch.toggled.connect(lambda _on: self.refresh())
        col.addWidget(self.kext_card)

        self.wifi_row = QWidget()
        wl = QHBoxLayout(self.wifi_row)
        wl.setContentsMargins(0, 6, 0, 2)
        wl.addWidget(QLabel(_("Wi-Fi Intel:")))
        self.wifi_combo = QComboBox()
        for value, label in WIFI_CHOICES:
            self.wifi_combo.addItem(label, value)
        self.wifi_combo.currentIndexChanged.connect(self._wifi_changed)
        wl.addWidget(self.wifi_combo, 1)
        self.kext_card.content.addWidget(self.wifi_row)

        self.kext_summary = QLabel()
        self.kext_summary.setWordWrap(True)
        self.kext_card.content.addWidget(self.kext_summary)
        self.kext_list = QVBoxLayout()
        self.kext_list.setSpacing(0)
        self.kext_card.content.addLayout(self.kext_list)
        self.removed_box = QVBoxLayout()
        self.removed_box.setSpacing(4)
        self.kext_card.content.addLayout(self.removed_box)

        self.wifi_card = WifiNetworksCard(self._save, self._use_itlwm)
        col.addWidget(self.wifi_card)
        self.boot_card = OptionCard(
            _("Tela de boot no estilo Apple"),
            _("Menu de inicialização gráfico com fundo branco e os ícones do tema GoldenGate "
            "da Acidanthera, no estilo do macOS Big Sur. Os ícones originais da Apple não podem "
            "ser distribuídos, por isso usamos esse tema livre."))
        self.boot_card.switch.toggled.connect(self._boot_changed)
        self.hide_aux = QCheckBox(_("Esconder itens técnicos (Recovery e “Reset NVRAM” aparecem ao apertar Espaço)"))
        self.hide_aux.setChecked(True)
        self.hide_aux.toggled.connect(lambda _on: self._save())
        self.boot_card.content.addWidget(self.hide_aux)
        boot_tip = QLabel(_("O menu espera você escolher o sistema. Use as setas ou o mouse e aperte Enter."))
        boot_tip.setWordWrap(True)
        boot_tip.setStyleSheet("color: #6e6e73; font-size: 12px;")
        self.boot_card.content.addWidget(boot_tip)
        col.addWidget(self.boot_card)

        self.protect_card = OptionCard(
            _("Proteger o boot do OpenCore"),
            _("Faz o OpenCore se colocar em primeiro na ordem de boot toda vez que liga. Assim uma "
              "atualização do Windows não passa o Windows Boot Manager na frente e o PC continua "
              "abrindo o menu do OpenCore."),
            checked=False)
        self.protect_card.switch.toggled.connect(lambda _on: self._save())
        protect_tip = QLabel(_("Vem desligado porque alguns firmwares não lidam bem com essa opção e o PC pode "
                               "não ligar. Se isso acontecer, entre na BIOS, escolha o pendrive ou o SSD no menu "
                               "de boot e gere a EFI de novo com esta opção desligada."))
        protect_tip.setWordWrap(True)
        protect_tip.setStyleSheet("color: #6e6e73; font-size: 12px;")
        self.protect_card.content.addWidget(protect_tip)
        col.addWidget(self.protect_card)

        self.disks_card = OptionCard(
            _("Mostrar os discos como internos"),
            _("Em algumas placas, o SSD ou HD SATA aparece no macOS com o ícone laranja de disco externo. "
              "Esta opção faz eles aparecerem como discos internos, como num Mac."))
        self.disks_card.switch.toggled.connect(lambda _on: self._save())
        col.addWidget(self.disks_card)

        self.vram_card = VramCard(self._save)
        col.addWidget(self.vram_card)
        col.addStretch(1)

    # -- ciclo da etapa -------------------------------------------------------

    def on_enter(self):
        self.refresh()

    def is_complete(self):
        return self.plan is not None

    def refresh(self):
        compat = self.state.get("compat")
        option = self.state.get("macos")
        official = self.kext_card.switch.isChecked()
        if compat is not None and self._legacy_for != id(compat):
            # Novo relatório: o modo PC antigo já vem ligado se o PC ligou em BIOS legacy.
            self._legacy_for = id(compat)
            detected = engine_bridge.is_legacy_firmware(compat.report)
            self.legacy_tip.setText(
                _("O relatório diz que este PC liga em modo BIOS legacy, por isso esta opção veio ligada.")
                if detected else
                _("O relatório diz que este PC liga em UEFI. Ligue só se a placa não tiver a opção UEFI."))
            self.legacy_card.switch.setChecked(detected)
        if compat is None or option is None:
            self._show_banner(_("Escolha a versão do macOS na etapa Compatibilidade primeiro."), "warn")
            self.plan = None
            self.completeChanged.emit()
            return
        key = (id(compat), option.darwin, official, self.wifi)
        if key == self._key:
            return
        self._key = key
        try:
            self.plan = engine_bridge.plan_kexts(compat, option.darwin, official, self.wifi)
        except engine_bridge.EngineAbort as abort:
            self.plan = None
            self._show_banner(_("Não consegui escolher as kexts: {}").format(abort), "error")
            self.completeChanged.emit()
            return
        self.banner.hide()
        self.keep &= {name for name, _ in self.plan.removed}
        self._render()
        self._save()
        self.completeChanged.emit()

    # -- desenho --------------------------------------------------------------

    def _show_banner(self, text, kind):
        self.banner.setText(text)
        self.banner.setProperty("kind", kind)
        self.banner.style().unpolish(self.banner)
        self.banner.style().polish(self.banner)
        self.banner.show()

    @staticmethod
    def _clear(layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)
                widget.deleteLater()

    def _render(self):
        plan = self.plan
        has_intel = "Intel WiFi device" in plan.log
        self.wifi_row.setVisible(has_intel)
        self.wifi_card.update_state(has_intel, any(k.name == "itlwm" for k in plan.kexts),
                                    engine_bridge.unsupported_intel_wifi(self.state["compat"].report))
        self.vram_card.update_state(self.state["compat"].report)

        counts = {t: len(plan.by_tier(t)) for t in kext_sources.TIER_LABELS}
        parts = [_("{} oficiais").format(counts[kext_sources.OFICIAL])]
        if counts[kext_sources.AUTOR]:
            parts.append(_("{} do autor original").format(counts[kext_sources.AUTOR]))
        if counts[kext_sources.COMUNIDADE]:
            parts.append(_("{} da comunidade").format(counts[kext_sources.COMUNIDADE]))
        self.kext_summary.setText(_("<b>{} kexts para este PC:</b> {}.").format(len(plan.kexts), ", ".join(parts)))

        self._clear(self.kext_list)
        for i, item in enumerate(plan.kexts):
            if i:
                line = QFrame()
                line.setFrameShape(QFrame.HLine)
                line.setStyleSheet("color: #ececf0;")
                self.kext_list.addWidget(line)
            self.kext_list.addWidget(KextRow(item))

        self._clear(self.removed_box)
        if plan.removed:
            names = ", ".join(n for n, _ in plan.removed)
            if len(plan.removed) == 1:
                text = _("Ficou de fora por não ter versão oficial: {}. Sem ela, o que depende dela pode "
                         "não funcionar. Marque abaixo para usar mesmo assim.")
            else:
                text = _("Ficaram de fora por não terem versão oficial: {}. Sem elas, o que depende delas "
                         "pode não funcionar. Marque abaixo para usar mesmo assim.")
            self.removed_box.addWidget(Banner(text.format(names), "warn"))
            for name, why in plan.removed:
                source = kext_sources.source_for(name)
                where = " · " + source.page.replace("https://", "") if source and source.page else ""
                row = QWidget()
                rl = QVBoxLayout(row)
                rl.setContentsMargins(0, 2, 0, 2)
                rl.setSpacing(0)
                box = QCheckBox(_("Usar {} mesmo assim").format(name))
                box.setChecked(name in self.keep)
                box.toggled.connect(lambda on, n=name: self._keep_changed(n, on))
                info = QLabel(why + where)
                info.setWordWrap(True)
                info.setStyleSheet("color: #6e6e73; font-size: 12px; margin-left: 24px;")
                rl.addWidget(box)
                rl.addWidget(info)
                self.removed_box.addWidget(row)

    # -- ações ----------------------------------------------------------------

    def _wifi_changed(self, _index):
        self.wifi = self.wifi_combo.currentData()
        self.refresh()

    def _keep_changed(self, name, on):
        (self.keep.add if on else self.keep.discard)(name)
        self._save()

    def _save(self):
        self.state["kext_plan"] = self.plan
        self.state["options"] = {
            "official_only": self.kext_card.switch.isChecked(),
            "wifi": self.wifi,
            "keep_community": sorted(self.keep),
            "wifi_networks": self.wifi_card.active_networks(),
            "boot_picker": boot_picker.BootPickerOptions(
                enabled=self.boot_card.switch.isChecked(),
                hide_auxiliary=self.hide_aux.isChecked()),
            "igpu_vram_mb": self.vram_card.selected_mb(),
            "legacy_boot": self.legacy_card.switch.isChecked(),
            "boot_extras": boot_extras.BootExtras(
                internal_disks=self.disks_card.switch.isChecked(),
                protect_boot=self.protect_card.switch.isChecked()),
        }

    def _legacy_changed(self, on):
        # Sem UEFI não há entrada de boot na NVRAM para proteger.
        self.protect_card.setEnabled(not on)
        self._save()

    def _boot_changed(self, on):
        self.hide_aux.setEnabled(on)
        self._save()

    def _use_itlwm(self):
        index = self.wifi_combo.findData(engine_bridge.WIFI_ITLWM)
        self.wifi_combo.setCurrentIndex(index)
