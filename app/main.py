import datetime
import os
import sys
import traceback

from PySide6.QtCore import QLibraryInfo, QLocale, Qt, QTranslator
from PySide6.QtGui import QColor, QFont, QPalette
from PySide6.QtWidgets import QApplication, QMessageBox

from app import APP_NAME, APP_VERSION, i18n
from app.kext_download import cache_dir
from app.ui.main_window import MainWindow
from app.ui.style import STYLESHEET
from app.i18n import _


def log_path():
    return os.path.join(os.path.dirname(str(cache_dir())), "erros.log")


def _install_error_handler():
    """Erros inesperados vão para um arquivo (útil para relatar problemas) e aparecem na tela."""
    def hook(kind, value, tb):
        text = "".join(traceback.format_exception(kind, value, tb))
        try:
            with open(log_path(), "a", encoding="utf-8") as f:
                f.write("\n=== {} · {} {} · {}\n{}".format(
                    datetime.datetime.now().isoformat(timespec="seconds"), APP_NAME, APP_VERSION,
                    sys.platform, text))
        except OSError:
            pass
        sys.__stderr__ and sys.__stderr__.write(text)
        if QApplication.instance():
            QMessageBox.critical(None, APP_NAME,
                                 _("Aconteceu um erro inesperado:\n\n{}\n\nOs detalhes foram salvos em:\n{}").format(
                                     value, log_path()))
    sys.excepthook = hook


def light_palette():
    """Paleta clara fixa: o app não segue o modo escuro do Windows (ficava preto e ilegível)."""
    pal = QPalette()
    colors = {
        QPalette.Window: "#ffffff", QPalette.WindowText: "#1d1d1f",
        QPalette.Base: "#ffffff", QPalette.AlternateBase: "#f5f5f7",
        QPalette.Text: "#1d1d1f", QPalette.Button: "#ffffff", QPalette.ButtonText: "#1d1d1f",
        QPalette.ToolTipBase: "#ffffff", QPalette.ToolTipText: "#1d1d1f",
        QPalette.PlaceholderText: "#86868b", QPalette.BrightText: "#ffffff",
        QPalette.Highlight: "#0A72E8", QPalette.HighlightedText: "#ffffff",
        QPalette.Link: "#0A72E8", QPalette.Light: "#ffffff", QPalette.Midlight: "#f0f0f2",
        QPalette.Mid: "#c7c7cc", QPalette.Dark: "#a1a1a6", QPalette.Shadow: "#6e6e73",
    }
    for role, color in colors.items():
        pal.setColor(role, QColor(color))
    for role in (QPalette.WindowText, QPalette.Text, QPalette.ButtonText):
        pal.setColor(QPalette.Disabled, role, QColor("#a1a1a6"))
    return pal


def _install_qt_translation(app):
    """Botões padrão do Qt (Sim/Não, Cancelar, Abrir...) no idioma do app."""
    if i18n.language() != i18n.PT:
        QLocale.setDefault(QLocale(QLocale.English, QLocale.UnitedStates))
        return
    QLocale.setDefault(QLocale(QLocale.Portuguese, QLocale.Brazil))
    translator = QTranslator(app)
    if translator.load(QLocale(QLocale.Portuguese, QLocale.Brazil), "qtbase", "_",
                       QLibraryInfo.path(QLibraryInfo.TranslationsPath)):
        app.installTranslator(translator)
        app._qt_translator = translator  # mantém vivo


def main():
    _install_error_handler()
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    try:
        app.styleHints().setColorScheme(Qt.ColorScheme.Light)
    except AttributeError:  # Qt mais antigo que 6.8
        pass
    app.setStyle("Fusion")
    app.setPalette(light_palette())
    if sys.platform == "win32":
        app.setFont(QFont("Segoe UI", 10))
    app.setStyleSheet(STYLESHEET)
    _install_qt_translation(app)
    window = MainWindow()
    window.show()
    for arg in sys.argv[1:]:
        if arg.startswith("--report="):
            window.load_report(arg.split("=", 1)[1])
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
