import os

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtWidgets import (
    QFileDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QLayout, QPushButton,
    QScrollArea, QVBoxLayout, QWidget,
)

from app import efi_builder, engine_bridge, hardware_collect
from app.ui.widgets import Banner, Card, Page
from app.i18n import _


class CollectWorker(QThread):
    succeeded = Signal(str)
    failed = Signal(str, object)

    def __init__(self, report_dir, elevated):
        super().__init__()
        self.report_dir = report_dir
        self.elevated = elevated

    def cancel(self):
        """O Hardware Sniffer não pode ser interrompido no meio; só esperamos."""

    def run(self):
        try:
            path = hardware_collect.collect(self.report_dir, self.elevated)
        except hardware_collect.CollectError as e:
            self.failed.emit(str(e), e.code)
        except Exception as e:  # erro inesperado: mostra em vez de fechar o app
            self.failed.emit(_("Erro inesperado: {}").format(e), None)
        else:
            self.succeeded.emit(path)


class DropZone(QFrame):
    fileDropped = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("dropZone")
        self.setAcceptDrops(True)
        self.setMinimumHeight(150)

        lay = QVBoxLayout(self)
        lay.setAlignment(Qt.AlignCenter)
        icon = QLabel("⬇")
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("font-size: 30px; color: #86868b;")
        text = QLabel(_("Arraste o arquivo <b>Report.json</b> para cá"))
        text.setAlignment(Qt.AlignCenter)
        lay.addWidget(icon)
        lay.addWidget(text)

        buttons = QHBoxLayout()
        buttons.setAlignment(Qt.AlignCenter)
        self.open_btn = QPushButton(_("Escolher arquivo…"))
        self.collect_btn = QPushButton(_("Coletar hardware deste PC"))
        if hardware_collect.available():
            self.collect_btn.setObjectName("primary")
            self.collect_btn.setToolTip(_("Usa o Hardware Sniffer (baixado e conferido automaticamente)."))
        else:
            self.collect_btn.setEnabled(False)
            self.collect_btn.setToolTip(_("Disponível só no Windows, no PC que vai virar Hackintosh."))
        buttons.addWidget(self.collect_btn)
        buttons.addWidget(self.open_btn)
        lay.addSpacing(6)
        lay.addLayout(buttons)

    def _set_hover(self, on):
        self.setProperty("hover", "true" if on else "false")
        self.style().unpolish(self)
        self.style().polish(self)

    def dragEnterEvent(self, event):
        urls = event.mimeData().urls()
        if urls and urls[0].toLocalFile().lower().endswith(".json"):
            event.acceptProposedAction()
            self._set_hover(True)

    def dragLeaveEvent(self, event):
        self._set_hover(False)

    def dropEvent(self, event):
        self._set_hover(False)
        self.fileDropped.emit(event.mimeData().urls()[0].toLocalFile())


class HardwarePage(Page):
    title = _("Seu hardware")
    subtitle = (_("Primeiro precisamos saber quais peças o seu PC tem. No PC que vai virar "
                "Hackintosh, clique em “Coletar hardware deste PC”. Ou carregue um Report.json "
                "do Hardware Sniffer feito antes (com a pasta ACPI ao lado)."))

    def __init__(self, state, parent=None):
        super().__init__(state, parent)
        self.drop = DropZone()
        self.drop.open_btn.clicked.connect(self._choose_file)
        self.drop.fileDropped.connect(self.load)
        self.drop.collect_btn.clicked.connect(lambda: self._collect(False))
        self.body.addWidget(self.drop)
        self.worker = None

        status_row = QHBoxLayout()
        self.status = QLabel()
        self.status.setWordWrap(True)
        self.status.hide()
        self.admin_btn = QPushButton(_("Tentar como administrador"))
        self.admin_btn.clicked.connect(lambda: self._collect(True))
        self.admin_btn.hide()
        status_row.addWidget(self.status, 1)
        status_row.addWidget(self.admin_btn)
        self.body.addLayout(status_row)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.viewport().setAutoFillBackground(False)
        self.result = QWidget()
        self.result.setObjectName("transparent")
        self.result.setStyleSheet("#transparent { background: transparent; }")
        self.result_layout = QVBoxLayout(self.result)
        self.result_layout.setSizeConstraint(QLayout.SetMinimumSize)
        self.result_layout.setContentsMargins(0, 0, 0, 0)
        self.result_layout.setSpacing(10)
        self.scroll.setWidget(self.result)
        self.body.addWidget(self.scroll, 1)

    def is_complete(self):
        report = self.state.get("report")
        return bool(report and report.valid)

    def _collect(self, elevated):
        if self.worker is not None:
            return
        parent = self.state.get("output_parent") or efi_builder.default_output_parent()
        self.drop.collect_btn.setEnabled(False)
        self.drop.open_btn.setEnabled(False)
        self.admin_btn.hide()
        self.status.setStyleSheet("color: #515154;")
        self.status.setText(_("Coletando o hardware com o Hardware Sniffer… Na primeira vez ele é baixado "
                            "(cerca de 13 MB) e conferido. Isso leva até 1 minuto."))
        self.status.show()
        self.worker = CollectWorker(hardware_collect.default_report_dir(parent), elevated)
        self.worker.succeeded.connect(self._collected)
        self.worker.failed.connect(self._collect_failed)
        self.worker.finished.connect(self._collect_finished)
        self.worker.start()

    def _collected(self, path):
        self.status.setStyleSheet("color: #146c2e;")
        self.status.setText(_("Relatório salvo em {}").format(os.path.dirname(path)))
        self.load(path)

    def _collect_failed(self, message, code):
        self.status.setStyleSheet("color: #c4271b;")
        self.status.setText(message)
        self.admin_btn.setVisible(code is not None and code != 0)

    def _collect_finished(self):
        self.worker = None
        self.drop.collect_btn.setEnabled(hardware_collect.available())
        self.drop.open_btn.setEnabled(True)

    def _choose_file(self):
        path, _filter = QFileDialog.getOpenFileName(
            self, _("Escolha o relatório de hardware"), os.path.expanduser("~"), _("Relatório (*.json)"))
        if path:
            self.load(path)

    def _clear(self):
        while self.result_layout.count():
            item = self.result_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)
                widget.deleteLater()
            elif item.layout():
                # Layout de grade com os cartões
                grid = item.layout()
                while grid.count():
                    w = grid.takeAt(0).widget()
                    if w:
                        w.setParent(None)
                        w.deleteLater()

    def load(self, path):
        report = engine_bridge.load_report(path)
        self.state["report"] = report
        self._clear()

        name = os.path.basename(os.path.dirname(report.path)) + os.sep + os.path.basename(report.path)
        if not report.valid:
            errors = "\n".join("• " + e for e in report.errors[:8])
            self.result_layout.addWidget(Banner(
                _("Não foi possível usar este relatório ({}).\n{}\n\nGere o relatório de novo com a "
                "versão mais recente do Hardware Sniffer.").format(name, errors), "error"))
        else:
            self.result_layout.addWidget(Banner(_("Relatório carregado: {}").format(name), "ok"))
            for note in engine_bridge.preflight_warnings(report.data):
                self.result_layout.addWidget(Banner(_("Atenção: ") + note, "warn"))
            if not report.acpi_dir:
                self.result_layout.addWidget(Banner(
                    _("A pasta ACPI não foi encontrada ao lado do relatório. Ela será pedida mais "
                    "tarde para gerar as correções ACPI."), "warn"))

            grid = QGridLayout()
            grid.setSpacing(10)
            for i, (title, lines) in enumerate(engine_bridge.summarize(report.data)):
                grid.addWidget(Card(title, lines), i // 2, i % 2)
            self.result_layout.addLayout(grid)

        self.result_layout.addStretch(1)
        self.completeChanged.emit()
