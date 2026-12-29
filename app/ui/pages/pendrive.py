import os
import sys
import tempfile
import time

from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QHBoxLayout, QLabel, QMessageBox, QProgressBar, QPushButton,
)

from app import efi_builder, usb_writer
from app.ui.widgets import Banner, Card, Page
from app.i18n import _

BLOCKED_HELP = _("Se o macOS bloquear o app: abra Ajustes, Privacidade e Segurança, desça até o fim e clique em "
                 "Abrir Mesmo Assim.")

AFTER_STEPS_UEFI = [
    _("1. Tire o pendrive com segurança (ícone do pendrive perto do relógio)."),
    _("2. No PC do Hackintosh, ligue e aperte a tecla do menu de boot (geralmente F8, F11 ou F12)."),
    _("3. Escolha o pendrive que começa com UEFI. O menu branco do OpenCore abre: escolha o Recovery "
      "e siga a instalação."),
    _("4. Já no macOS, abra o pendrive e dê dois cliques em Hackintosh Builder Free. Ele copia a EFI para o "
      "SSD e ajuda com serial e som."),
    BLOCKED_HELP,
]
AFTER_STEPS_LEGACY = [
    _("1. Tire o pendrive com segurança (ícone do pendrive perto do relógio)."),
    _("2. No PC antigo, entre na BIOS e coloque o pendrive (USB-HDD) em primeiro na ordem de boot, "
      "ou use o menu de boot (geralmente F8, F11 ou F12)."),
    _("3. O PC lê o boot do pendrive, carrega o OpenDuet e abre o menu branco do OpenCore. "
      "Escolha o Recovery e siga a instalação."),
    _("4. Se aparecer só um cursor piscando, a placa não aceitou o boot desse pendrive: tente outra "
      "porta USB (de preferência USB 2.0, atrás do gabinete) ou outro pendrive."),
    _("5. Já no macOS, abra o pendrive e dê dois cliques em Hackintosh Builder Free, para ajustar serial e som. "
      "No PC antigo, o boot continua pelo pendrive."),
    BLOCKED_HELP,
]

STAGES = ["check", "format", "boot", "copy"]


class WriteWorker(QThread):
    progress = Signal(str)
    succeeded = Signal(str)
    failed = Signal(str)

    def __init__(self, disk, efi_dir, recovery_dir, legacy_dir):
        super().__init__()
        self.disk = disk
        self.efi_dir = efi_dir
        self.recovery_dir = recovery_dir
        self.legacy_dir = legacy_dir

    def run(self):
        try:
            if usb_writer.DEMO and sys.platform != "win32":
                self._demo()
                return
            if sys.platform != "win32":
                raise usb_writer.WriterError(_("Gravar o pendrive só funciona no Windows."))
            self._run_elevated()
        except usb_writer.WriterError as e:
            self.failed.emit(str(e))
        except Exception as e:  # erro inesperado: mostra em vez de fechar o app
            self.failed.emit(_("Erro inesperado: {}").format(e))

    def _demo(self):
        for text in (_("Conferindo o pendrive…"), _("Apagando e formatando o pendrive em FAT32 (MBR)…"),
                     _("Gravando o boot legacy (OpenDuet)…"), _("Copiando EFI e Recovery para o pendrive…")):
            self.progress.emit(text)
            time.sleep(0.4)
        self.succeeded.emit("E")

    def _run_elevated(self):
        status = os.path.join(tempfile.mkdtemp(prefix="hbf-usb-"), "status.jsonl")
        args = ["--disk", str(self.disk.number), "--name", self.disk.name, "--size", str(self.disk.size),
                "--efi", self.efi_dir]
        if self.recovery_dir:
            args += ["--recovery", self.recovery_dir]
        if self.legacy_dir:
            args += ["--legacy", self.legacy_dir]
        self.progress.emit(_("Aguardando a permissão de administrador (janela do Windows)…"))
        handle = usb_writer.start_elevated(args, status)
        seen = 0
        while True:
            finished = usb_writer.wait_process(handle)
            lines = usb_writer.read_status(status)
            for line in lines[seen:]:
                if "text" in line:
                    self.progress.emit(line["text"])
                if "error" in line:
                    raise usb_writer.WriterError(line["error"])
                if line.get("done"):
                    self.succeeded.emit(line.get("letter", "?"))
                    return
            seen = len(lines)
            if finished:
                break
        raise usb_writer.WriterError(_("A gravação parou sem terminar. Tente de novo com outro pendrive."))


class PendrivePage(Page):
    title = _("Gravar pendrive")
    subtitle = _("Formata um pendrive e grava tudo nele: boot, EFI e Recovery. Você sai daqui com o "
                 "pendrive pronto para ligar o Hackintosh.")
    standalone = True

    def __init__(self, state, parent=None):
        super().__init__(state, parent)
        self.worker = None
        self.done = False

        self.body.addWidget(Banner(
            _("Atenção: o pendrive escolhido é apagado por inteiro. Copie antes o que tiver nele. Só "
              "aparecem pendrives USB de até {} GB, nunca o disco do Windows.").format(usb_writer.MAX_DISK_GB),
            "warn"))

        self.payload = QLabel()
        self.payload.setWordWrap(True)
        self.body.addWidget(self.payload)

        row = QHBoxLayout()
        row.addWidget(QLabel(_("<b>Pendrive:</b>")))
        self.disk_box = QComboBox()
        self.disk_box.setMinimumWidth(360)
        self.disk_box.currentIndexChanged.connect(lambda _i: self._update_button())
        row.addWidget(self.disk_box, 1)
        self.refresh_btn = QPushButton(_("Atualizar lista"))
        self.refresh_btn.clicked.connect(self._refresh_disks)
        row.addWidget(self.refresh_btn)
        self.body.addLayout(row)

        self.agree = QCheckBox(_("Entendo que tudo neste pendrive vai ser apagado"))
        self.agree.toggled.connect(lambda _on: self._update_button())
        self.body.addWidget(self.agree)

        row = QHBoxLayout()
        self.go_btn = QPushButton(_("Apagar e gravar o pendrive"))
        self.go_btn.setObjectName("primary")
        self.go_btn.clicked.connect(self._start)
        row.addWidget(self.go_btn)
        row.addStretch(1)
        self.body.addLayout(row)

        self.bar = QProgressBar()
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(8)
        self.bar.setRange(0, 0)
        self.bar.setVisible(False)
        self.status = QLabel()
        self.status.setObjectName("pageSubtitle")
        self.body.addWidget(self.bar)
        self.body.addWidget(self.status)

        self.message = Banner("", "ok")
        self.message.setVisible(False)
        self.body.addWidget(self.message)

        self.after_card = None
        self.body.addStretch(1)

    # -- arquivos -------------------------------------------------------------

    def _paths(self):
        parent = self.state.get("output_parent") or efi_builder.default_output_parent()
        efi = os.path.join(parent, "EFI")
        recovery = os.path.join(parent, usb_writer.RECOVERY_FOLDER)
        legacy = next((os.path.join(parent, n) for n in efi_builder.LEGACY_DIR_NAMES
                       if os.path.isfile(os.path.join(parent, n, "boot"))), None)
        return (efi if os.path.isdir(os.path.join(efi, "OC")) else None,
                recovery if os.path.isdir(recovery) else None,
                legacy,
                parent)

    def _show_payload(self):
        efi, recovery, legacy, parent = self._paths()
        ok, no = "✓", "✗"
        lines = [
            _("<b>O que vai para o pendrive</b> (da pasta {}):").format(parent),
            "{} {}".format(ok if efi else no, _("Pasta EFI") if efi else _("Pasta EFI: ainda não existe. Gere na etapa Gerar EFI.")),
            "{} {}".format(ok if recovery else "–", _("Recovery do macOS") if recovery else
                           _("Recovery: não baixado (etapa Recovery). O pendrive fica só com a EFI.")),
            "{} {}".format(ok, _("Modo PC antigo (BIOS legacy): boot do OpenDuet num pendrive MBR") if legacy
                           else _("Modo UEFI: pendrive FAT32 (MBR), que as placas UEFI também aceitam")),
        ]
        if os.path.isdir(usb_writer.MAC_APP):
            lines.append("{} {}".format(ok, _("App de pós-instalação, para usar depois no macOS")))
        self.payload.setText("<br>".join(lines))
        self._set_after(AFTER_STEPS_LEGACY if legacy else AFTER_STEPS_UEFI)

    def _set_after(self, steps):
        if self.after_card is not None:
            self.body.removeWidget(self.after_card)
            self.after_card.deleteLater()
        self.after_card = Card(_("Depois de gravar"), steps, wrap=True)
        self.body.insertWidget(self.body.count() - 1, self.after_card)

    # -- estado ---------------------------------------------------------------

    def is_complete(self):
        return self.done

    def on_enter(self):
        if self.worker is None:
            self._show_payload()
            self._refresh_disks()

    def _refresh_disks(self):
        self.disk_box.clear()
        try:
            disks = usb_writer.list_usb_disks()
        except usb_writer.WriterError as e:
            disks = []
            self.status.setText(_("Não consegui listar os pendrives: {}").format(e))
        for d in disks:
            self.disk_box.addItem(d.label(), d)
        if not disks:
            self.disk_box.addItem(_("Nenhum pendrive encontrado. Plugue um e clique em Atualizar lista."), None)
            if sys.platform != "win32" and not usb_writer.DEMO:
                self.disk_box.setItemText(0, _("Gravar o pendrive só funciona no Windows."))
        self._update_button()

    def _update_button(self):
        efi = self._paths()[0]
        self.go_btn.setEnabled(self.worker is None and self.agree.isChecked() and efi is not None
                               and self.disk_box.currentData() is not None)

    # -- ações ----------------------------------------------------------------

    def _start(self):
        disk = self.disk_box.currentData()
        efi, recovery, legacy, _parent = self._paths()
        if disk is None or efi is None:
            return
        answer = QMessageBox.warning(
            self, _("Apagar o pendrive?"),
            _("Tudo no pendrive abaixo vai ser apagado para sempre:\n\n{}\n\nContinuar?").format(disk.label()),
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if answer != QMessageBox.Yes:
            return
        self.done = False
        self.completeChanged.emit()
        self.message.setVisible(False)
        self.bar.setVisible(True)
        self.disk_box.setEnabled(False)
        self.refresh_btn.setEnabled(False)
        self.agree.setEnabled(False)
        self.worker = WriteWorker(disk, efi, recovery, legacy)
        self._update_button()
        self.worker.progress.connect(self.status.setText)
        self.worker.succeeded.connect(self._on_success)
        self.worker.failed.connect(lambda msg: self._finish(msg, "error"))
        self.worker.start()

    def _on_success(self, letter):
        self.done = True
        self._finish(_("Pronto! O pendrive {}: está gravado e pronto para dar boot. Siga os passos abaixo.")
                     .format(letter), "ok")
        self.agree.setChecked(False)
        self.completeChanged.emit()

    def _finish(self, text, kind):
        self.worker = None
        self.bar.setVisible(False)
        self.status.setText("")
        self.disk_box.setEnabled(True)
        self.refresh_btn.setEnabled(True)
        self.agree.setEnabled(True)
        self._update_button()
        self.message.setText(text)
        self.message.setProperty("kind", kind)
        self.message.style().unpolish(self.message)
        self.message.style().polish(self.message)
        self.message.setVisible(True)
