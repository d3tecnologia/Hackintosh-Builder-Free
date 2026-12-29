from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QAbstractButton, QFrame, QLabel, QLayout, QSizePolicy, QVBoxLayout, QWidget
from app.i18n import _


class Page(QWidget):
    """Base de cada etapa do assistente."""

    completeChanged = Signal()

    title = ""
    subtitle = ""

    def __init__(self, state, parent=None):
        super().__init__(parent)
        self.state = state
        self.body = QVBoxLayout(self)
        self.body.setContentsMargins(40, 32, 40, 24)
        self.body.setSpacing(14)

        heading = QLabel(self.title)
        heading.setObjectName("pageTitle")
        sub = QLabel(self.subtitle)
        sub.setObjectName("pageSubtitle")
        sub.setWordWrap(True)
        self.body.addWidget(heading)
        self.body.addWidget(sub)
        self.body.addSpacing(8)

    def is_complete(self):
        return True

    def on_enter(self):
        """Chamado sempre que a etapa aparece na tela."""


class Banner(QLabel):
    def __init__(self, text, kind="warn", parent=None):
        super().__init__(text, parent)
        self.setObjectName("banner")
        self.setProperty("kind", kind)
        self.setWordWrap(True)
        self.setTextInteractionFlags(Qt.TextSelectableByMouse)


class Card(QFrame):
    def __init__(self, title, lines, parent=None, wrap=False):
        super().__init__(parent)
        self.setObjectName("card")
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        lay = QVBoxLayout(self)
        lay.setSizeConstraint(QLayout.SetMinimumSize)
        lay.setContentsMargins(16, 12, 16, 12)
        lay.setSpacing(4)
        head = QLabel(title.upper())
        head.setObjectName("cardTitle")
        lay.addWidget(head)
        for line in lines:
            lbl = QLabel(line)
            if wrap:
                lbl.setWordWrap(True)
            else:
                lbl.setToolTip(line)
            if "<a href" in line:
                lbl.setTextInteractionFlags(Qt.TextBrowserInteraction)
                lbl.setOpenExternalLinks(True)
            else:
                lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)
            lay.addWidget(lbl)
        lay.addStretch(1)


class ComingSoonPage(Page):
    """Etapa ainda não construída: mostra o que ela vai fazer."""

    planned = []

    def __init__(self, state, parent=None):
        super().__init__(state, parent)
        self.body.addWidget(Card(_("O que esta etapa vai fazer"), ["• " + p for p in self.planned]))
        self.body.addWidget(Banner(_("Esta etapa ainda está em construção."), "warn"))
        self.body.addStretch(1)


class Switch(QAbstractButton):
    """Interruptor liga/desliga no estilo do macOS."""

    def __init__(self, checked=False, parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setChecked(checked)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(42, 24)

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        on = self.isChecked()
        enabled = self.isEnabled()
        track = QColor("#0A72E8" if on else "#d2d2d7")
        if not enabled:
            track.setAlpha(90)
        p.setPen(Qt.NoPen)
        p.setBrush(track)
        p.drawRoundedRect(self.rect(), 12, 12)
        p.setBrush(QColor("#ffffff"))
        x = self.width() - 22 if on else 2
        p.drawEllipse(x, 2, 20, 20)
        p.end()

    def sizeHint(self):
        return self.size()


class ScrollColumn(QWidget):
    """Conteúdo de uma QScrollArea que mede a própria altura pela largura.

    Com textos que quebram linha, o Qt calculava uma altura menor que a real e
    espremia os itens uns sobre os outros. Aqui a altura mínima é recalculada
    sempre que a largura ou o conteúdo mudam.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("transparent")
        self._pending = False

    def _schedule(self):
        if not self._pending:
            self._pending = True
            QTimer.singleShot(0, self._run_fit)

    def _run_fit(self):
        self._pending = False
        self.fit()

    def fit(self):
        lay = self.layout()
        if lay is None:
            return
        lay.activate()
        width = self.width()
        need = lay.totalHeightForWidth(width) if lay.hasHeightForWidth() else lay.totalMinimumSize().height()
        need = max(need, lay.totalMinimumSize().height())
        if self.minimumHeight() != need:
            self.setMinimumHeight(need)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if event.size().width() != event.oldSize().width():
            self._schedule()

    def showEvent(self, event):
        super().showEvent(event)
        self._schedule()

    def event(self, event):
        result = super().event(event)
        if event.type() == event.Type.LayoutRequest:
            self._schedule()
        return result
