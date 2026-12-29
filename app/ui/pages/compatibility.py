from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QFrame, QHBoxLayout, QLabel, QLayout, QPlainTextEdit,
    QPushButton, QScrollArea, QVBoxLayout, QWidget,
)

from app import engine_bridge, oclp_info
from app.ui.widgets import Banner, Page
from app.i18n import _

STATUS_ICON = {
    "ok": ("✓", "#1f8a3b"),
    "limited": ("!", "#b26a00"),
    "oclp": ("!", "#b26a00"),
    "unsupported": ("✕", "#c4271b"),
}

OUTCOME_CHIP = {
    "works": (_("Funciona"), "#e8f7ec", "#146c2e"),
    "oclp": (_("Só com OCLP"), "#fff6e0", "#7a5200"),
    "community": (_("Driver de teste"), "#fff6e0", "#7a5200"),
    "disabled": (_("Desativado"), "#f2f2f4", "#6e6e73"),
}


def option_is_tahoe(option):
    return engine_bridge.darwin_major(option.darwin) >= oclp_info.TAHOE_DARWIN


class DeviceRow(QFrame):
    def __init__(self, device, parent=None):
        super().__init__(parent)
        self.device = device
        self.setObjectName("card")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(14, 10, 14, 10)
        lay.setSpacing(12)

        symbol, color = STATUS_ICON[device.status]
        icon = QLabel(symbol)
        icon.setFixedSize(26, 26)
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("border-radius: 13px; background: {}; color: white; font-weight: 700;".format(color))
        lay.addWidget(icon, 0, Qt.AlignTop)

        text = QVBoxLayout()
        text.setSpacing(2)
        name = QLabel("<b>{}</b>  <span style='color:#86868b'>{}</span>".format(device.name, device.category))
        detail = QLabel(device.detail)
        detail.setWordWrap(True)
        detail.setStyleSheet("color: #515154;")
        text.addWidget(name)
        text.addWidget(detail)
        lay.addLayout(text, 1)

        self.chip = QLabel()
        self.chip.setAlignment(Qt.AlignCenter)
        self.chip.setMinimumWidth(110)
        lay.addWidget(self.chip, 0, Qt.AlignVCenter)

    def set_version(self, darwin):
        label, bg, fg = OUTCOME_CHIP[self.device.outcome(darwin)]
        self.chip.setText(label)
        self.chip.setStyleSheet(
            "background: {}; color: {}; border-radius: 10px; padding: 4px 10px; font-size: 12px;".format(bg, fg))


class CompatibilityPage(Page):
    title = _("Compatibilidade")
    subtitle = (_("Veja o que funciona no macOS e escolha a versão para instalar. "
                "A versão recomendada já vem marcada."))

    def __init__(self, state, parent=None):
        super().__init__(state, parent)
        self._checked_report = None
        self.rows = []

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.viewport().setAutoFillBackground(False)
        holder = QWidget()
        holder.setObjectName("transparent")
        holder.setStyleSheet("#transparent { background: transparent; }")
        self.content = QVBoxLayout(holder)
        self.content.setSizeConstraint(QLayout.SetMinimumSize)
        self.content.setContentsMargins(0, 0, 6, 0)
        self.content.setSpacing(12)
        self.scroll.setWidget(holder)
        self.body.addWidget(self.scroll, 1)

        self.summary = Banner("", "ok")
        self.content.addWidget(self.summary)

        picker = QHBoxLayout()
        picker.addWidget(QLabel(_("<b>Versão do macOS:</b>")))
        self.version_box = QComboBox()
        self.version_box.setMinimumWidth(460)
        self.version_box.currentIndexChanged.connect(self._version_changed)
        picker.addWidget(self.version_box)
        picker.addStretch(1)
        self.picker_widget = QWidget()
        self.picker_widget.setLayout(picker)
        self.content.addWidget(self.picker_widget)

        self.oclp_banner = Banner(
            _("Esta versão só funciona com o OpenCore Legacy Patcher (OCLP), que precisa ser aplicado depois "
            "da instalação. Riscos: desliga proteções do macOS (SIP e AMFI), atualizações precisam do "
            "instalador completo, e o OCLP não tem suporte oficial para Hackintosh."), "warn")
        self.content.addWidget(self.oclp_banner)
        self.tahoe_banner = Banner(oclp_info.tahoe_html(), "warn")
        self.tahoe_banner.setTextFormat(Qt.RichText)
        self.tahoe_banner.setOpenExternalLinks(True)
        self.tahoe_banner.setTextInteractionFlags(Qt.TextBrowserInteraction)
        self.content.addWidget(self.tahoe_banner)
        self.oclp_ack = QCheckBox(_("Entendo os riscos e quero usar o OpenCore Legacy Patcher"))
        self.oclp_ack.toggled.connect(lambda _: self.completeChanged.emit())
        self.content.addWidget(self.oclp_ack)

        self.list_widget = QWidget()
        self.list_layout = QVBoxLayout(self.list_widget)
        self.list_layout.setContentsMargins(0, 4, 0, 0)
        self.list_layout.setSpacing(8)
        self.content.addWidget(self.list_widget)
        self.content.addStretch(1)

        self.log_btn = QPushButton(_("Mostrar detalhes técnicos"))
        self.log_btn.setCheckable(True)
        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setMaximumHeight(160)
        self.log_view.setVisible(False)
        self.log_btn.toggled.connect(self._toggle_log)
        self.body.addWidget(self.log_btn, 0, Qt.AlignLeft)
        self.body.addWidget(self.log_view)
        self.body.addStretch(0)

    # -- estado ---------------------------------------------------------------

    def selected(self):
        return self.version_box.currentData()

    def is_complete(self):
        option = self.selected()
        if not self.state.get("compat") or not option:
            return False
        return not option.needs_oclp or self.oclp_ack.isChecked()

    def on_enter(self):
        report = self.state.get("report")
        if report is not None and report is not self._checked_report:
            self._run(report)

    # -- ações ----------------------------------------------------------------

    def _toggle_log(self, on):
        self.log_view.setVisible(on)
        self.log_btn.setText(_("Esconder detalhes técnicos") if on else _("Mostrar detalhes técnicos"))

    def _clear_rows(self):
        while self.list_layout.count():
            item = self.list_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)
                widget.deleteLater()
        self.rows = []

    def _run(self, report):
        self._checked_report = report
        self.state.pop("compat", None)
        self.state.pop("macos", None)
        self._clear_rows()
        self.version_box.blockSignals(True)
        self.version_box.clear()
        self.version_box.blockSignals(False)
        self.oclp_ack.setChecked(False)

        try:
            result = engine_bridge.check_compatibility(report.data)
        except engine_bridge.CompatibilityError as err:
            self._set_summary(_("Não dá para instalar o macOS neste PC. ") + str(err), "error")
            self.picker_widget.setVisible(False)
            self.list_widget.setVisible(False)
            self.oclp_banner.setVisible(False)
            self.tahoe_banner.setVisible(False)
            self.oclp_ack.setVisible(False)
            self.log_view.setPlainText(engine_bridge.strip_ansi(err.log))
            self.completeChanged.emit()
            return

        self.state["compat"] = result
        self.log_view.setPlainText(result.log)
        self.picker_widget.setVisible(True)
        self.list_widget.setVisible(True)

        for device in result.devices:
            row = DeviceRow(device)
            self.rows.append(row)
            self.list_layout.addWidget(row)

        self.version_box.blockSignals(True)
        for option in result.versions:
            tags = []
            if option.suggested:
                tags.append(_("recomendado"))
            if option.needs_oclp:
                tags.append(_("precisa do OCLP da comunidade") if option_is_tahoe(option) else _("precisa do OCLP"))
            if option.beta:
                tags.append("beta")
            label = option.name + ("  —  " + ", ".join(tags) if tags else "")
            self.version_box.addItem(label, option)
        suggested = next((i for i, o in enumerate(result.versions) if o.suggested), 0)
        self.version_box.setCurrentIndex(suggested)
        self.version_box.blockSignals(False)
        self._version_changed()

    def _set_summary(self, text, kind):
        self.summary.setText(text)
        self.summary.setProperty("kind", kind)
        self.summary.style().unpolish(self.summary)
        self.summary.style().polish(self.summary)

    def _version_changed(self, *_args):
        option = self.selected()
        result = self.state.get("compat")
        if not option or not result:
            return
        self.state["macos"] = option
        for row in self.rows:
            row.set_version(option.darwin)

        tahoe_oclp = option.needs_oclp and option_is_tahoe(option)
        self.oclp_banner.setVisible(option.needs_oclp)
        self.tahoe_banner.setVisible(tahoe_oclp)
        self.oclp_ack.setVisible(option.needs_oclp)

        disabled = [r.device.name for r in self.rows if r.device.outcome(option.darwin) == "disabled"]
        community = [r.device.name for r in self.rows if r.device.outcome(option.darwin) == "community"]
        suggested = next((o for o in result.versions if o.suggested), None)
        if disabled:
            text = (_("Com o {}, esta peça fica desativada: {}.") if len(disabled) == 1
                    else _("Com o {}, estas peças ficam desativadas: {}.")).format(option.name, ", ".join(disabled))
            kind = "warn"
        elif not community:
            text = _("Tudo certo: todas as peças verificadas funcionam no {}.").format(option.name)
            kind = "ok"
        else:
            text, kind = "", "warn"
        if community:
            text = (text + " " + _("Atualmente compatível com drivers de teste: {}. O funcionamento completo "
                                   "depende do driver, que você instala depois do macOS.").format(", ".join(community))).strip()
            if any(r.device.community and r.device.community[0] == "Network" for r in self.rows):
                text += " " + _("Para instalar, use internet por cabo.")
        if suggested and option is not suggested:
            text += _(" A versão recomendada para o seu PC é o {}.").format(suggested.name)
        self._set_summary(text, kind)
        self.completeChanged.emit()
