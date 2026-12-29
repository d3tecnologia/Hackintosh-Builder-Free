import os
import time

from PySide6.QtCore import QThread, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QComboBox, QFileDialog, QHBoxLayout, QLabel, QLineEdit, QProgressBar, QPushButton, QWidget,
)

from app import efi_builder, engine_bridge, recovery
from app.ui.widgets import Banner, Card, Page
from app.i18n import _, number

STAGE_TEXT = {
    "connect": _("Conectando aos servidores da Apple…"),
    "chunklist": _("Baixando a lista de verificação…"),
    "image": _("Baixando o Recovery"),
    "verify": _("Conferindo a assinatura da Apple"),
}

USB_STEPS = [
    _("O jeito fácil: continue para a etapa Gravar pendrive. Ela formata o pendrive e grava a EFI, o "
      "Recovery e, no modo PC antigo, o boot legacy, tudo sozinha."),
    _("Para fazer à mão: formate um pendrive de 4 GB ou mais em FAT32 e copie para a raiz dele as pastas "
      "EFI e com.apple.recovery.boot (e o arquivo boot da pasta Boot legacy, no modo PC antigo)."),
    _("Durante a instalação o macOS baixa o resto da Apple, então o PC precisa de internet: use cabo "
      "de rede ou Wi-Fi Intel com o itlwm já configurado."),
]


class DownloadWorker(QThread):
    progress = Signal(str, object, object)
    succeeded = Signal(object)
    failed = Signal(str)
    cancelled = Signal()

    def __init__(self, version, folder):
        super().__init__()
        self.version = version
        self.folder = folder
        self._cancel = False

    def cancel(self):
        self._cancel = True

    def run(self):
        try:
            result = recovery.download(
                self.version, self.folder,
                progress=lambda stage, done, total: self.progress.emit(stage, done, total),
                cancel=lambda: self._cancel)
        except recovery.Cancelled:
            self.cancelled.emit()
        except recovery.RecoveryError as err:
            self.failed.emit(str(err))
        except Exception as err:  # erro inesperado: mostra em vez de fechar o app
            self.failed.emit(_("Erro inesperado: {}").format(err))
        else:
            self.succeeded.emit(result)


def _mb(n):
    return number(n / 2 ** 20)


class RecoveryPage(Page):
    title = _("Recovery do macOS")
    subtitle = (_("Baixa o instalador de recuperação direto dos servidores da Apple, para uma instalação "
                "limpa. Esta etapa funciona sozinha: não precisa das anteriores."))
    standalone = True

    def __init__(self, state, parent=None):
        super().__init__(state, parent)
        self.worker = None
        self.result = None
        self._speed_mark = None

        self.body.addWidget(Banner(
            _("Origem: osrecovery.apple.com, usando o macrecovery da Acidanthera (equipe do OpenCore). "
            "Cada pedaço do arquivo é conferido contra uma lista assinada pela Apple, então um arquivo "
            "alterado é descartado."), "ok"))

        row = QHBoxLayout()
        row.addWidget(QLabel(_("<b>Versão:</b>")))
        self.version_box = QComboBox()
        self.version_box.setMinimumWidth(300)
        for v in recovery.VERSIONS:
            self.version_box.addItem(v.name, v)
        row.addWidget(self.version_box)
        self.version_hint = QLabel()
        self.version_hint.setObjectName("pageSubtitle")
        row.addWidget(self.version_hint)
        row.addStretch(1)
        self.body.addLayout(row)

        row = QHBoxLayout()
        row.addWidget(QLabel(_("<b>Salvar em:</b>")))
        self.folder_edit = QLineEdit(efi_builder.default_output_parent())
        # Mesma pasta da EFI (etapa Gerar EFI), para copiar as duas juntas para o pendrive.
        self.folder_edit.textChanged.connect(lambda text: self.state.__setitem__("output_parent", text.strip()))
        row.addWidget(self.folder_edit, 1)
        browse = QPushButton(_("Escolher pasta…"))
        browse.clicked.connect(self._choose_folder)
        row.addWidget(browse)
        self.body.addLayout(row)

        row = QHBoxLayout()
        self.start_btn = QPushButton(_("Baixar Recovery"))
        self.start_btn.setObjectName("primary")
        self.start_btn.clicked.connect(self._start_or_cancel)
        self.open_btn = QPushButton(_("Abrir pasta"))
        self.open_btn.clicked.connect(self._open_folder)
        self.open_btn.setVisible(False)
        row.addWidget(self.start_btn)
        row.addWidget(self.open_btn)
        row.addStretch(1)
        self.body.addLayout(row)

        self.bar = QProgressBar()
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(8)
        self.bar.setVisible(False)
        self.status = QLabel()
        self.status.setObjectName("pageSubtitle")
        self.body.addWidget(self.bar)
        self.body.addWidget(self.status)

        self.message = Banner("", "ok")
        self.message.setVisible(False)
        self.body.addWidget(self.message)

        self.body.addWidget(Card(_("Depois do download: montando o pendrive"), USB_STEPS, wrap=True))
        self.body.addStretch(1)

    # -- estado ---------------------------------------------------------------

    def is_complete(self):
        return self.result is not None

    def on_enter(self):
        if self.state.get("output_parent") and self.worker is None:
            self.folder_edit.setText(self.state["output_parent"])
        option = self.state.get("macos")
        if option and self.worker is None:
            version = recovery.version_for_darwin(engine_bridge.darwin_major(option.darwin))
            if version:
                self.version_box.setCurrentIndex(recovery.VERSIONS.index(version))
                self.version_hint.setText(_("escolhida na etapa Compatibilidade"))
                return
        self.version_hint.setText("")

    # -- ações ----------------------------------------------------------------

    def _choose_folder(self):
        path = QFileDialog.getExistingDirectory(self, _("Onde salvar o Recovery"), self.folder_edit.text())
        if path:
            self.folder_edit.setText(path)

    def _open_folder(self):
        if self.result:
            QDesktopServices.openUrl(QUrl.fromLocalFile(self.result.folder))

    def _start_or_cancel(self):
        if self.worker is not None:
            self.worker.cancel()
            self.start_btn.setEnabled(False)
            self.status.setText(_("Cancelando…"))
            return

        folder = self.folder_edit.text().strip()
        if not folder:
            return
        self.result = None
        self.completeChanged.emit()
        self.message.setVisible(False)
        self.open_btn.setVisible(False)
        self.bar.setVisible(True)
        self.bar.setRange(0, 0)
        self.version_box.setEnabled(False)
        self.folder_edit.setEnabled(False)
        self.start_btn.setText(_("Cancelar"))
        self.start_btn.setObjectName("")
        self._restyle(self.start_btn)
        self._speed_mark = None

        self.worker = DownloadWorker(self.version_box.currentData(), folder)
        self.worker.progress.connect(self._on_progress)
        self.worker.succeeded.connect(self._on_success)
        self.worker.failed.connect(lambda msg: self._finish(msg, "error"))
        self.worker.cancelled.connect(lambda: self._finish(_("Download cancelado. Os arquivos parciais foram apagados."), "warn"))
        self.worker.start()

    def _on_progress(self, stage, done, total):
        text = STAGE_TEXT.get(stage, stage)
        if total:
            self.bar.setRange(0, 1000)
            self.bar.setValue(int(done * 1000 / total))
            text += "  " + _("{} de {} MB ({}%)").format(_mb(done), _mb(total), int(done * 100 / total))
            if stage == "image":
                now = time.monotonic()
                if self._speed_mark is None:
                    self._speed_mark = (now, done)
                elif now - self._speed_mark[0] > 1:
                    speed = (done - self._speed_mark[1]) / (now - self._speed_mark[0])
                    remaining = (total - done) / speed if speed > 0 else 0
                    self._speed_text = "  ·  " + _("{} MB/s, faltam ~{} min").format(
                        number(speed / 2 ** 20, 1), int(remaining / 60 + 0.5))
                    self._speed_mark = (now, done)
                text += getattr(self, "_speed_text", "")
        else:
            self.bar.setRange(0, 0)
        self.status.setText(text)

    def _on_success(self, result):
        self.result = result
        self.open_btn.setVisible(True)
        self._finish(_("Pronto! Recovery baixado e conferido com a assinatura da Apple ({} MB, produto {}). "
                     "Pasta: {}").format(_mb(result.size), result.product, result.folder), "ok")
        self.completeChanged.emit()

    def _finish(self, text, kind):
        self.worker = None
        self.bar.setVisible(False)
        self.status.setText("")
        self.version_box.setEnabled(True)
        self.folder_edit.setEnabled(True)
        self.start_btn.setEnabled(True)
        self.start_btn.setText(_("Baixar de novo") if self.result else _("Baixar Recovery"))
        self.start_btn.setObjectName("primary")
        self._restyle(self.start_btn)
        self.message.setText(text)
        self.message.setProperty("kind", kind)
        self._restyle(self.message)
        self.message.setVisible(True)

    @staticmethod
    def _restyle(widget):
        widget.style().unpolish(widget)
        widget.style().polish(widget)
