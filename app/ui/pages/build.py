import html
import os

from PySide6.QtCore import Qt, QThread, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QFileDialog, QFrame, QHBoxLayout, QLabel, QLayout, QPlainTextEdit, QProgressBar,
    QPushButton, QScrollArea, QVBoxLayout, QWidget,
)

from app import efi_builder, engine_bridge, kext_download, kext_sources
from app.ui.widgets import Banner, Card, Page, ScrollColumn
from app.i18n import _

VERIFIED_TEXT = {
    kext_download.VERIFIED_GITHUB: _("✓ hash do GitHub"),
    kext_download.VERIFIED_PINNED: _("✓ hash fixado no app"),
    kext_download.VERIFIED_GIT: _("✓ hash do repositório"),
    efi_builder.USB_MAP_VERIFIED: _("✓ feito por você na etapa Mapear USB"),
    None: _("sem hash publicado"),
}

USB_MAPPED_STEPS = [
    _("As portas USB já estão mapeadas (UTBMap.kext). Se alguma porta não funcionar no macOS, volte à "
    "etapa Mapear USB, plugue um aparelho nela e gere a EFI de novo."),
]

USB_MAP_STEPS = [
    _("Depois de instalar, mapeie as portas USB: rode este app no Windows e use a etapa Mapear USB, "
    "ou use o USBToolBox (github.com/USBToolBox/tool)."),
    _("Coloque o UTBMap.kext gerado em EFI/OC/Kexts e apague o UTBDefault.kext."),
    _("Abra o config.plist no ProperTree e use OC Snapshot (Ctrl+R) para atualizar a lista de kexts."),
]


class BuildWorker(QThread):
    progress = Signal(int, str)
    succeeded = Signal(object)
    failed = Signal(str, str)
    cancelled = Signal()

    def __init__(self, compat, option, options, acpi_dir, output_parent):
        super().__init__()
        self.args = (compat, option, options, acpi_dir, output_parent)
        self._cancel = False

    def cancel(self):
        self._cancel = True

    def run(self):
        compat, option, options, acpi_dir, output_parent = self.args
        try:
            result = efi_builder.build(
                compat, option, options, acpi_dir, output_parent,
                progress=lambda i, text: self.progress.emit(i, text),
                cancel=lambda: self._cancel)
        except efi_builder.Cancelled:
            self.cancelled.emit()
        except efi_builder.BuildError as err:
            self.failed.emit(str(err), err.log)
        except Exception as err:  # erro inesperado: mostra em vez de fechar o app
            self.failed.emit(_("Erro inesperado: {}").format(err), "")
        else:
            self.succeeded.emit(result)


class StepRow(QWidget):
    def __init__(self, text, parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 1, 0, 1)
        self.icon = QLabel("○")
        self.icon.setFixedWidth(20)
        self.text = QLabel(text)
        lay.addWidget(self.icon)
        lay.addWidget(self.text, 1)
        self.set_state("pending")

    def set_state(self, state):
        symbol, color = {"pending": ("○", "#a1a1a6"), "running": ("●", "#0A72E8"),
                         "done": ("✓", "#1f8a3b")}[state]
        self.icon.setText(symbol)
        self.icon.setStyleSheet("color: {}; font-weight: 700;".format(color))
        self.text.setStyleSheet("color: {};".format("#1d1d1f" if state != "pending" else "#86868b"))


class BuildPage(Page):
    title = _("Gerar EFI")
    subtitle = (_("Baixa o OpenCore e as kexts das fontes oficiais, confere cada arquivo e monta a pasta "
                "EFI com as suas opções."))

    def __init__(self, state, parent=None):
        super().__init__(state, parent)
        self.worker = None
        self.result = None

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.viewport().setAutoFillBackground(False)
        holder = ScrollColumn()
        self.col = QVBoxLayout(holder)
        self.col.setContentsMargins(0, 0, 8, 0)
        self.col.setSpacing(12)
        self.scroll.setWidget(holder)
        self.body.addWidget(self.scroll, 1)

        self.notice = Banner("", "warn")
        self.col.addWidget(self.notice)
        self.summary_box = QVBoxLayout()
        self.col.addLayout(self.summary_box)

        row = QHBoxLayout()
        row.addWidget(QLabel(_("Salvar em:")))
        self.folder_label = QLabel()
        self.folder_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.folder_label.setStyleSheet("color: #515154;")
        row.addWidget(self.folder_label, 1)
        change = QPushButton(_("Alterar…"))
        change.clicked.connect(self._choose_folder)
        row.addWidget(change)
        self.col.addLayout(row)

        buttons = QHBoxLayout()
        self.go_btn = QPushButton(_("Gerar EFI"))
        self.go_btn.setObjectName("primary")
        self.go_btn.clicked.connect(self._start_or_cancel)
        self.open_btn = QPushButton(_("Abrir pasta da EFI"))
        self.open_btn.clicked.connect(self._open_folder)
        self.open_btn.hide()
        buttons.addWidget(self.go_btn)
        buttons.addWidget(self.open_btn)
        buttons.addStretch(1)
        self.col.addLayout(buttons)

        self.steps_frame = QFrame()
        self.steps_frame.setObjectName("card")
        sl = QVBoxLayout(self.steps_frame)
        sl.setContentsMargins(16, 12, 16, 12)
        self.step_rows = [StepRow(t) for t in efi_builder.STEPS]
        for r in self.step_rows:
            sl.addWidget(r)
        self.bar = QProgressBar()
        self.bar.setRange(0, len(efi_builder.STEPS))
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(6)
        sl.addWidget(self.bar)
        self.steps_frame.hide()
        self.col.addWidget(self.steps_frame)

        self.result_box = QVBoxLayout()
        self.result_box.setSpacing(12)
        self.col.addLayout(self.result_box)

        self.log_btn = QPushButton(_("Mostrar detalhes técnicos"))
        self.log_btn.setCheckable(True)
        self.log_btn.toggled.connect(self._toggle_log)
        self.log_btn.hide()
        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setMinimumHeight(220)
        self.log_view.hide()
        self.col.addWidget(self.log_btn, 0, Qt.AlignLeft)
        self.col.addWidget(self.log_view)
        self.col.addStretch(1)

    # -- ciclo da etapa -------------------------------------------------------

    def output_parent(self):
        return self.state.get("output_parent") or efi_builder.default_output_parent()

    def is_complete(self):
        return self.result is not None

    def on_enter(self):
        self.folder_label.setText(os.path.join(self.output_parent(), "EFI"))
        ready = all(self.state.get(k) is not None for k in ("compat", "macos", "kext_plan"))
        busy = self.worker is not None
        self.go_btn.setEnabled(ready or busy)
        report = self.state.get("report")
        self._clear(self.summary_box)
        if not ready:
            self._set_notice(_("Passe pelas etapas Compatibilidade e Opções antes de gerar a EFI."), "warn")
            return
        if report is not None and not report.acpi_dir:
            self._set_notice(
                _("O relatório não veio com a pasta ACPI. Sem ela, a EFI sai sem os patches ACPI e "
                "dificilmente liga o macOS. No Hardware Sniffer, exporte o relatório completo e deixe a "
                "pasta ACPI ao lado do Report.json."), "warn")
        else:
            self.notice.hide()
        self.summary_box.addWidget(self._summary_card())

    def _summary_card(self):
        option = self.state["macos"]
        plan = self.state["kext_plan"]
        opts = self.state.get("options", {})
        lines = [
            _("macOS: {}{}").format(option.name, _(" (precisa do OCLP depois da instalação)") if plan.needs_oclp else ""),
            _("Modelo de Mac (SMBIOS): {}").format(plan.smbios_model or _("automático")),
            _("Kexts: {} ({} oficiais)").format(
                len(plan.kexts) + len(opts.get("keep_community", [])),
                len(plan.by_tier(kext_sources.OFICIAL))),
        ]
        umap = self.state.get("usb_map")
        lines.append(_("Portas USB: {}").format(
            _("mapa feito por você ({} vagas)").format(umap.selected_total()) if umap
            else _("mapa genérico (UTBDefault), mapear depois")))
        picker = opts.get("boot_picker")
        lines.append(_("Menu de boot: {}").format(_("branco, estilo Apple") if picker and picker.enabled else _("texto")))
        extras = opts.get("boot_extras")
        if extras and extras.protect_boot:
            lines.append(_("Boot protegido: o OpenCore fica sempre em primeiro"))
        if extras is None or extras.internal_disks:
            lines.append(_("Discos SATA aparecem como internos"))
        nets = opts.get("wifi_networks") or []
        if nets:
            lines.append(_("Wi-Fi salvo: {}").format(", ".join(n.ssid for n in nets)))
        if opts.get("igpu_vram_mb"):
            lines.append(_("Memória de vídeo: {} MB").format(opts["igpu_vram_mb"]))
        return Card(_("O que vai entrar na EFI"), lines, wrap=True)

    # -- ações ----------------------------------------------------------------

    def _choose_folder(self):
        path = QFileDialog.getExistingDirectory(self, _("Onde salvar a EFI"), self.output_parent())
        if path:
            self.state["output_parent"] = path
            self.folder_label.setText(os.path.join(path, "EFI"))

    def _open_folder(self):
        if self.result:
            QDesktopServices.openUrl(QUrl.fromLocalFile(self.result.efi_dir))

    def _start_or_cancel(self):
        if self.worker is not None:
            self.worker.cancel()
            self.go_btn.setEnabled(False)
            self.go_btn.setText(_("Cancelando…"))
            return
        self.result = None
        self.completeChanged.emit()
        self._clear(self.result_box)
        self.open_btn.hide()
        for r in self.step_rows:
            r.set_state("pending")
        self.bar.setValue(0)
        self.steps_frame.show()
        report = self.state.get("report")
        options = dict(self.state.get("options", {}))
        options["usb_map"] = self.state.get("usb_map")
        self.worker = BuildWorker(self.state["compat"], self.state["macos"], options,
                                  report.acpi_dir if report else None, self.output_parent())
        self.worker.progress.connect(self._on_progress)
        self.worker.succeeded.connect(self._on_success)
        self.worker.failed.connect(self._on_failed)
        self.worker.cancelled.connect(self._on_cancelled)
        self.worker.finished.connect(self._on_finished)
        self.go_btn.setText(_("Cancelar"))
        self.worker.start()

    def _on_progress(self, index, _text):
        for i, r in enumerate(self.step_rows):
            r.set_state("done" if i < index else "running" if i == index else "pending")
        self.bar.setValue(index)

    def _on_success(self, result):
        self.result = result
        for r in self.step_rows:
            r.set_state("done")
        self.bar.setValue(len(self.step_rows))
        self.open_btn.show()
        self._show_result(result)
        self.completeChanged.emit()

    def _on_failed(self, message, log):
        self.result_box.addWidget(Banner(_("Não deu para gerar a EFI: ") + message, "error"))
        self._set_log(log)

    def _on_cancelled(self):
        self.result_box.addWidget(Banner(_("Geração cancelada. Nenhuma pasta foi alterada."), "warn"))
        self.steps_frame.hide()

    def _on_finished(self):
        self.worker = None
        self.go_btn.setEnabled(True)
        self.go_btn.setText(_("Gerar de novo") if self.result else _("Gerar EFI"))

    # -- resultado ------------------------------------------------------------

    def _show_result(self, res):
        if res.valid:
            self.result_box.addWidget(Banner(
                _("EFI pronta em {}. O ocvalidate oficial do OpenCore conferiu o config.plist e não "
                "achou problemas.").format(res.efi_dir), "ok"))
        else:
            self.result_box.addWidget(Banner(
                _("A EFI foi gerada em {}, mas o ocvalidate apontou problemas. Veja os detalhes "
                "técnicos.").format(res.efi_dir), "warn"))
        if res.backup_dir:
            self.result_box.addWidget(Banner(
                _("A EFI anterior foi guardada em {}.").format(res.backup_dir), "ok"))
        for w in res.warnings:
            if self.notice.isVisible() and w == efi_builder.NO_ACPI_WARNING:
                continue  # o mesmo aviso já está no topo
            self.result_box.addWidget(Banner(w, "warn"))

        s = res.smbios
        smbios = Card(_("Identidade do Mac (SMBIOS)"), [
            _("Modelo: {}").format(s.get("model")),
            _("Número de série: {}").format(s.get("serial")),
            "MLB: {}".format(s.get("mlb")),
            "UUID: {}".format(s.get("uuid")),
            _("Gerado agora pelo macserial da Acidanthera. Antes de entrar no iMessage ou FaceTime, "
            "confira o número em checkcoverage.apple.com: o ideal é o site dizer que ele não é válido "
            "(assim ele não pertence a um Mac de verdade)."),
        ], wrap=True)
        self.result_box.addWidget(smbios)

        kext_lines = ["{}  {}  ·  {}  ·  {}".format(
            k.name, k.version, kext_sources.TIER_LABELS[k.tier], VERIFIED_TEXT.get(k.verified, k.verified))
            for k in res.kexts]
        self.result_box.addWidget(Card(_("Kexts na EFI"), kext_lines, wrap=True))

        steps = ["• " + s for s in res.bios_steps] or [_("• Nenhum ajuste obrigatório encontrado no relatório.")]
        self.result_box.addWidget(Card(_("Ajustes na BIOS"), steps, wrap=True))
        self.result_box.addWidget(Card(_("Próximos passos"), [
            _("1. Copie a pasta EFI para a raiz do pendrive, ao lado da pasta com.apple.recovery.boot "
            "(etapa Recovery)."),
            _("2. Inicie o PC pelo pendrive e escolha o instalador no menu de boot."),
        ] + ["{}. {}".format(i + 3, t) for i, t in enumerate(
            list(USB_MAPPED_STEPS if any(k.name == "UTBMap" for k in res.kexts) else USB_MAP_STEPS)
            + res.extra_steps)], wrap=True))
        if res.test_drivers:
            self.result_box.addWidget(Card(_("Drivers de teste"), self._test_driver_lines(res.test_drivers), wrap=True))
        self._set_log(res.validation + "\n\n" + res.log)

    @staticmethod
    def _test_driver_lines(drivers):
        lines = [_("Estas peças são atualmente compatíveis com drivers de teste. Eles são feitos por "
                   "voluntários, não pela Apple nem pelo fabricante, e ainda podem falhar.")]
        lines += [_("• {}: <a href='{}'>abrir a página do driver</a>").format(html.escape(name), url)
                  for name, url in drivers]
        lines.append(_("Primeiro instale o macOS. Depois abra a página do driver e siga as instruções de lá. "
                       "Guarde uma cópia da sua EFI antes."))
        if any(url == engine_bridge.NVIDIA_DRIVER_URL for _name, url in drivers):
            lines.append(_("Só se o driver da NVIDIA não carregar: abra o config.plist no ProperTree e troque "
                           "csr-active-config de 03080000 para 430A0000. É o valor testado pelo autor do driver, "
                           "e protege menos."))
        return lines

    def _set_log(self, text):
        self.log_view.setPlainText(text or "")
        self.log_btn.setVisible(bool(text))

    def _toggle_log(self, on):
        self.log_view.setVisible(on)
        self.log_btn.setText(_("Esconder detalhes técnicos") if on else _("Mostrar detalhes técnicos"))

    def _set_notice(self, text, kind):
        self.notice.setText(text)
        self.notice.setProperty("kind", kind)
        self.notice.style().unpolish(self.notice)
        self.notice.style().polish(self.notice)
        self.notice.show()

    @staticmethod
    def _clear(layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)
                widget.deleteLater()
