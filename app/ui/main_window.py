import os
import sys

from PySide6.QtCore import QProcess, Qt
from PySide6.QtWidgets import (
    QApplication, QComboBox, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QMainWindow, QMessageBox,
    QPushButton, QStackedWidget, QVBoxLayout, QWidget,
)

from app import APP_AUTHOR, APP_NAME, APP_VERSION, i18n
from app.i18n import _
from app.ui.pages.hardware import HardwarePage
from app.ui.pages.compatibility import CompatibilityPage
from app.ui.pages.options import OptionsPage
from app.ui.pages.usb import UsbPage
from app.ui.pages.build import BuildPage
from app.ui.pages.recovery import RecoveryPage
from app.ui.pages.pendrive import PendrivePage

STEPS = [HardwarePage, CompatibilityPage, OptionsPage, UsbPage, BuildPage, RecoveryPage, PendrivePage]


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(1040, 700)
        self.setMinimumSize(880, 600)

        self.state = {}
        self.reached = 0

        root = QWidget()
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.setCentralWidget(root)

        # Barra lateral com as etapas
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(240)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(16, 20, 16, 16)
        title = QLabel(APP_NAME)
        title.setObjectName("appTitle")
        title.setWordWrap(True)
        version = QLabel(_("versão {} · por {}").format(APP_VERSION, APP_AUTHOR))
        version.setObjectName("appVersion")
        side.addWidget(title)
        side.addWidget(version)
        side.addSpacing(16)

        self.steps = QListWidget()
        self.steps.setObjectName("stepList")
        self.steps.setFocusPolicy(Qt.NoFocus)
        side.addWidget(self.steps, 1)

        lang_row = QHBoxLayout()
        lang_label = QLabel("🌐")
        lang_label.setToolTip("Idioma / Language")
        self.lang_box = QComboBox()
        self.lang_box.setToolTip("Idioma / Language")
        for code, name in i18n.LANGUAGES.items():
            self.lang_box.addItem(name, code)
        self.lang_box.setCurrentIndex(self.lang_box.findData(i18n.language()))
        self.lang_box.currentIndexChanged.connect(self._language_changed)
        lang_row.addWidget(lang_label)
        lang_row.addWidget(self.lang_box, 1)
        side.addLayout(lang_row)
        side.addSpacing(6)

        about = QPushButton(_("Sobre e créditos"))
        about.clicked.connect(self._about)
        side.addWidget(about)
        layout.addWidget(sidebar)

        # Conteúdo
        content = QWidget()
        content.setObjectName("content")
        col = QVBoxLayout(content)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(0)
        self.stack = QStackedWidget()
        col.addWidget(self.stack, 1)

        footer = QWidget()
        footer.setObjectName("footer")
        foot = QHBoxLayout(footer)
        foot.setContentsMargins(40, 14, 40, 14)
        self.back_btn = QPushButton(_("Voltar"))
        self.next_btn = QPushButton(_("Continuar"))
        self.next_btn.setObjectName("primary")
        foot.addStretch(1)
        foot.addWidget(self.back_btn)
        foot.addWidget(self.next_btn)
        col.addWidget(footer)
        layout.addWidget(content, 1)

        self.pages = []
        for i, cls in enumerate(STEPS):
            page = cls(self.state)
            page.completeChanged.connect(self._refresh)
            self.pages.append(page)
            self.stack.addWidget(page)
            self.steps.addItem(QListWidgetItem("{}   {}".format(i + 1, page.title)))

        self.steps.currentRowChanged.connect(self._go)
        self.back_btn.clicked.connect(lambda: self.steps.setCurrentRow(self.stack.currentIndex() - 1))
        self.next_btn.clicked.connect(self._next)
        self.steps.setCurrentRow(0)
        self._refresh()

    def _go(self, index):
        if index < 0:
            return
        self.stack.setCurrentIndex(index)
        self.pages[index].on_enter()
        self._refresh()

    def _next(self):
        i = self.stack.currentIndex()
        if i + 1 < len(self.pages):
            self.reached = max(self.reached, i + 1)
            self.steps.setCurrentRow(i + 1)

    def _refresh(self):
        i = self.stack.currentIndex()
        # Se uma etapa anterior deixou de estar completa, bloqueia as seguintes.
        for j in range(len(self.pages)):
            if j > 0 and not self.pages[j - 1].is_complete():
                self.reached = min(self.reached, j - 1)
                break
        for j in range(len(self.pages)):
            item = self.steps.item(j)
            done = j < self.reached and self.pages[j].is_complete()
            item.setText("{}   {}".format("✓" if done else j + 1, self.pages[j].title))
            # Etapas independentes (ex.: Recovery) ficam sempre liberadas.
            open_step = j <= self.reached or getattr(self.pages[j], "standalone", False)
            flags = Qt.ItemIsSelectable | Qt.ItemIsEnabled if open_step else Qt.NoItemFlags
            item.setFlags(flags)
        self.back_btn.setEnabled(i > 0)
        last = i == len(self.pages) - 1
        self.next_btn.setText(_("Concluir") if last else _("Continuar"))
        self.next_btn.setEnabled(self.pages[i].is_complete() and not last)

    def _busy(self):
        return any(getattr(page, "worker", None) is not None for page in self.pages)

    def _language_changed(self, _index):
        code = self.lang_box.currentData()
        if code == i18n.language():
            return
        keep = self.lang_box.blockSignals(True)
        self.lang_box.setCurrentIndex(self.lang_box.findData(i18n.language()))
        self.lang_box.blockSignals(keep)
        if self._busy():
            QMessageBox.information(self, APP_NAME, _(
                "Espere o download ou a geração terminar (ou cancele) para trocar o idioma."))
            return
        question = _("Para trocar o idioma, o app vai reabrir. O relatório de hardware continua carregado, "
                     "mas as escolhas das outras etapas recomeçam. Trocar agora?")
        if self.reached and QMessageBox.question(self, APP_NAME, question) != QMessageBox.Yes:
            return
        try:
            i18n.save_language(code)
        except OSError as e:
            QMessageBox.warning(self, APP_NAME, _("Não consegui salvar o idioma: {}").format(e))
            return
        args = [os.path.abspath(sys.argv[0])]
        report = self.state.get("report")
        if report is not None and report.valid:
            args.append("--report=" + report.path)
        if QProcess.startDetached(sys.executable, args, os.getcwd())[0]:
            QApplication.quit()
        else:
            QMessageBox.information(self, APP_NAME, _("Feche e abra o app de novo para usar o novo idioma."))

    def load_report(self, path):
        """Abre o app já com um relatório carregado (usado ao trocar de idioma)."""
        if os.path.isfile(path):
            self.pages[0].load(path)
            self._refresh()

    def closeEvent(self, event):
        # Interrompe downloads em andamento antes de fechar.
        for page in self.pages:
            worker = getattr(page, "worker", None)
            if worker is not None:
                worker.cancel()
                worker.wait(15000)
        super().closeEvent(event)

    def _about(self):
        QMessageBox.about(
            self, _("Sobre"),
            _("<b>{}</b> {}<br>"
            "Criado por <b>{}</b>.<br><br>"
            "Feito sobre o motor do <a href='https://github.com/lzhoang2801/OpCore-Simplify'>"
            "OpCore-Simplify</a>, © 2024 lzhoang2601, licença BSD 3-Clause.<br><br>"
            "Usa o <a href='https://github.com/acidanthera/OpenCorePkg'>OpenCore</a> e kexts da "
            "Acidanthera e de outros autores, cada um com sua própria licença. O mapa USB usa a lógica do "
            "<a href='https://github.com/USBToolBox/tool'>USBToolBox</a> (© Dhinak G, MIT) e o usbdump "
            "(MS-PL). A coleta do hardware usa "
            "o <a href='https://github.com/lzhoang2801/Hardware-Sniffer'>Hardware Sniffer</a> e o "
            "Recovery vem dos servidores da Apple pelo macrecovery da Acidanthera.").format(APP_NAME, APP_VERSION, APP_AUTHOR)
            + _("<br><br>Software livre sob a <a href='https://github.com/d3tecnologia/Hackintosh-Builder-Free'>"
                "GPL-3.0</a>, sem nenhuma garantia. Cópias modificadas precisam manter os créditos e usar outro nome."))
