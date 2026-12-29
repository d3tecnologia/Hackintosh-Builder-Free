"""Etapa opcional: mapear as portas USB no Windows."""

import os
import time

from PySide6.QtCore import QThread, QTimer, Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea, QVBoxLayout, QWidget,
)

from app import efi_builder, usb_map
from app.ui.widgets import Banner, Page, ScrollColumn, Switch
from app.i18n import _, plural

LIT_SECONDS = 5
POLL_SECONDS = 1.5
GREEN_BG = "#e8f7ec"


def demo_mode():
    return bool(os.environ.get("HBF_USB_DEMO"))


class UsbReader(QThread):
    """Lê as portas de tempos em tempos e manda o resultado para a tela."""
    status = Signal(str)
    data = Signal(object)
    failed = Signal(str)

    def __init__(self):
        super().__init__()
        self._stop = False

    def cancel(self):
        self._stop = True

    def _sleep(self, seconds):
        end = time.time() + seconds
        while not self._stop and time.time() < end:
            time.sleep(0.1)

    def run(self):
        if demo_mode():
            from app import usb_demo
            pc, ticks = usb_demo.DemoPC(), 0
            read = None
        else:
            try:
                self.status.emit(_("Baixando o leitor de portas USB (usbdump, do USBToolBox)…"))
                exe = usb_map.get_usbdump()
            except Exception as e:  # noqa: BLE001 - mostra qualquer erro na tela
                self.failed.emit(_("Não consegui baixar o leitor de portas: {}").format(e))
                return
            read = lambda: usb_map.read_windows(exe)  # noqa: E731
        errors = 0
        while not self._stop:
            try:
                if read is None:
                    ticks += 1
                    raw = pc.step() if ticks % 2 == 0 else pc.dump()
                    controllers = usb_map.parse_usbdump(raw, pc.EXTRA)
                else:
                    controllers = read()
                errors = 0
                self.data.emit(controllers)
            except Exception as e:  # noqa: BLE001
                errors += 1
                if errors >= 3:
                    self.failed.emit(str(e))
                    return
            self._sleep(POLL_SECONDS)


def side(port):
    """Qual lado da porta física é este (o que importa para a pessoa)."""
    if port.speed >= usb_map.SUPER:
        return _("lado USB 3")
    if port.speed in (usb_map.HIGH, usb_map.FULL, usb_map.LOW):
        return _("lado USB 2")
    return "USB"


def port_name(pp):
    return (_("Interna {}") if pp.is_internal else _("Porta {}")).format(pp.number)


class PortRow(QFrame):
    def __init__(self, pp, on_change):
        super().__init__()
        self.pp = pp
        self._on_change = on_change
        self.setObjectName("portRow")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(10, 6, 10, 6)
        lay.setSpacing(12)

        self.check = QCheckBox()
        self.check.toggled.connect(self._toggled)
        lay.addWidget(self.check, 0, Qt.AlignTop)

        text = QVBoxLayout()
        text.setSpacing(1)
        self.title = QLabel()
        self.detail = QLabel()
        self.detail.setWordWrap(True)
        self.detail.setStyleSheet("color: #6e6e73; font-size: 12px;")
        text.addWidget(self.title)
        text.addWidget(self.detail)
        lay.addLayout(text, 1)

        self.kind = QComboBox()
        for k in usb_map.CONNECTOR_ORDER:
            self.kind.addItem(usb_map.CONNECTOR_NAMES[k], k)
        self.kind.setMinimumWidth(230)
        self.kind.currentIndexChanged.connect(self._kind_changed)
        lay.addWidget(self.kind, 0, Qt.AlignTop)
        self.refresh()

    def refresh(self):
        pp = self.pp
        self.check.blockSignals(True)
        self.check.setChecked(pp.selected)
        self.check.blockSignals(False)
        self.kind.blockSignals(True)
        self.kind.setCurrentIndex(max(0, self.kind.findData(pp.kind)))
        self.kind.blockSignals(False)
        self.kind.setEnabled(pp.selected)

        sides = " + ".join(usb_map.SPEED_NAMES[p.speed] for p in pp.parts if p.speed != usb_map.UNKNOWN)
        slots = len(pp.parts)
        name = port_name(pp)
        self.title.setText("<b>{}</b>  <span style='color:#86868b'>{} · {}</span>".format(
            name, sides or "USB", plural(slots, "usa {} vaga", "usa {} vagas")))
        now = [(n, side(p)) for p in pp.parts for n, _s in p.devices_now]
        seen = [(n, side(p)) for p in pp.parts for n in p.seen]
        if now:
            line = _("<span style='color:#146c2e'>● Conectado agora: {}</span>").format(
                ", ".join("{} ({})".format(n, sd) for n, sd in now))
        elif seen:
            line = _("Já vimos aqui: ") + ", ".join("{} ({})".format(n, sd) for n, sd in seen)
        else:
            line = _("Nada plugado aqui ainda.")
        self.detail.setText(line)
        lit = pp.last_seen and time.time() - pp.last_seen < LIT_SECONDS
        bg = GREEN_BG if lit else "transparent"
        self.setStyleSheet("#portRow {{ background: {}; border-radius: 8px; }}".format(bg))

    def _toggled(self, on):
        self.pp.set_selected(on)
        self.refresh()
        self._on_change()

    def _kind_changed(self, _i):
        self.pp.set_kind(self.kind.currentData())
        self._on_change()


class ControllerCard(QFrame):
    def __init__(self, umap, controller, on_change):
        super().__init__()
        self.setObjectName("card")
        self.umap = umap
        self.controller = controller
        self._on_change = on_change
        self.show_all = False
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 12, 16, 12)
        lay.setSpacing(6)
        head = QHBoxLayout()
        self.title = QLabel()
        self.count = QLabel()
        head.addWidget(self.title, 1)
        head.addWidget(self.count)
        lay.addLayout(head)
        self.rows_box = QVBoxLayout()
        self.rows_box.setSpacing(2)
        lay.addLayout(self.rows_box)
        self.more = QPushButton()
        self.more.setStyleSheet("QPushButton { border: none; color: #0A72E8; padding: 4px 0; text-align: left; }")
        self.more.setCursor(Qt.PointingHandCursor)
        self.more.clicked.connect(self._toggle_more)
        lay.addWidget(self.more, 0, Qt.AlignLeft)
        self.rows = {}
        self._keys = None
        self.refresh()

    def _toggle_more(self):
        self.show_all = not self.show_all
        self._keys = None
        self.refresh()

    def _visible_ports(self):
        ports = self.umap.physical_ports(self.controller)
        used = [pp for pp in ports if pp.selected or pp.seen]
        return (ports if self.show_all else used), len(ports) - len(used)

    def refresh(self):
        c = self.controller
        n = c.selected_count()
        over = n > usb_map.MAX_PORTS
        self.title.setText("<b>{}</b>".format(c.name))
        self.count.setText(_("{} de {} vagas").format(n, usb_map.MAX_PORTS))
        self.count.setStyleSheet("background: {}; color: {}; border-radius: 10px; padding: 3px 10px; "
                                 "font-size: 12px; font-weight: 600;".format(
                                     "#fdecea" if over else "#eef5fe", "#a1150c" if over else "#0a4f9e"))
        visible, hidden = self._visible_ports()
        keys = [tuple(p.index for p in pp.parts) for pp in visible]
        if keys != self._keys:
            for row in self.rows.values():
                row.setParent(None)
                row.deleteLater()
            self.rows = {}
            for key, pp in zip(keys, visible):
                row = PortRow(pp, self._on_change)
                self.rows[key] = row
                self.rows_box.addWidget(row)
                row.show()
            self._keys = keys
        else:
            for key, pp in zip(keys, visible):
                self.rows[key].pp = pp
                self.rows[key].refresh()
        if not visible:
            self.more.setText(_("Nenhuma porta usada ainda. Mostrar todas as portas ({})").format(hidden))
        elif self.show_all:
            self.more.setText(_("Esconder as portas sem uso"))
        else:
            self.more.setText(_("Mostrar também as portas sem uso ({})").format(hidden) if hidden else "")
        self.more.setVisible(bool(hidden) or self.show_all)


class UsbPage(Page):
    title = _("Mapear USB")
    subtitle = (_("Opcional. Ensina ao macOS quais portas USB o seu PC tem, para todas funcionarem na "
                "velocidade certa. Leva uns 5 minutos: é só plugar um pendrive em cada porta."))

    def __init__(self, state, parent=None):
        super().__init__(state, parent)
        self.umap = usb_map.UsbMap()
        self.worker = None
        self.cards = {}

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.viewport().setAutoFillBackground(False)
        holder = ScrollColumn()
        col = QVBoxLayout(holder)
        col.setContentsMargins(0, 0, 8, 0)
        col.setSpacing(12)
        self.scroll.setWidget(holder)
        self.body.addWidget(self.scroll, 1)

        # Liga/desliga
        top = QFrame()
        top.setObjectName("card")
        tl = QHBoxLayout(top)
        tl.setContentsMargins(18, 14, 18, 14)
        texts = QVBoxLayout()
        texts.setSpacing(2)
        texts.addWidget(QLabel("<b style='font-size:15px'>{}</b>".format(_("Mapear as portas USB agora"))))
        self.top_text = QLabel()
        self.top_text.setWordWrap(True)
        self.top_text.setStyleSheet("color: #515154;")
        texts.addWidget(self.top_text)
        tl.addLayout(texts, 1)
        self.switch = Switch(False)
        self.switch.toggled.connect(self._switched)
        tl.addWidget(self.switch, 0, Qt.AlignVCenter)
        col.addWidget(top)
        if not (usb_map.available() or demo_mode()):
            self.switch.setEnabled(False)
            self.top_text.setText(
                _("Disponível só no Windows, no PC que vai virar Hackintosh. Sem o mapa, a EFI usa o "
                "mapa genérico (UTBDefault) e você pode mapear depois de instalar."))
        else:
            self.top_text.setText(
                _("Desligado: a EFI usa o mapa genérico (UTBDefault), que funciona para instalar, mas "
                "algumas portas podem ficar lentas ou sem funcionar. Ligado: você mapeia agora e a EFI "
                "já sai pronta."))

        # Passo a passo
        self.guide = QFrame()
        self.guide.setObjectName("card")
        gl = QVBoxLayout(self.guide)
        gl.setContentsMargins(18, 14, 18, 14)
        gl.setSpacing(6)
        gl.addWidget(QLabel(_("<b>Como fazer</b>")))
        for i, t in enumerate([
            _("Plugue um <b>pendrive USB 3</b> em uma porta. Espere ela ficar <span style='color:#146c2e'>"
            "verde</span> na lista. Tire e passe para a próxima porta, até fazer todas."),
            _("Agora faça o mesmo com um aparelho <b>USB 2</b>: mouse, teclado ou um pendrive antigo. "
            "Assim o macOS aprende os dois lados de cada porta."),
            _("Nas portas <b>USB-C</b>, plugue de um jeito e depois vire o conector e plugue de novo."),
            _("Confira a lista: porta marcada = porta que vai funcionar no macOS. Bluetooth e câmera "
            "aparecem sozinhos como <i>Internas</i>."),
        ], 1):
            lbl = QLabel("{}. {}".format(i, t))
            lbl.setWordWrap(True)
            gl.addWidget(lbl)
        tip = QLabel(_("Dica: não precisa reiniciar nem instalar nada. Pode usar hubs e extensões normalmente "
                     "durante o mapa, mas prefira plugar direto no PC."))
        tip.setWordWrap(True)
        tip.setStyleSheet("color: #6e6e73; font-size: 12px;")
        gl.addWidget(tip)
        col.addWidget(self.guide)

        # Situação ao vivo
        status_row = QHBoxLayout()
        self.status = QLabel()
        self.status.setWordWrap(True)
        self.status.setStyleSheet("color: #515154;")
        self.restart_btn = QPushButton(_("Começar do zero"))
        self.restart_btn.clicked.connect(self._restart)
        status_row.addWidget(self.status, 1)
        status_row.addWidget(self.restart_btn)
        self.status_box = QWidget()
        self.status_box.setLayout(status_row)
        col.addWidget(self.status_box)

        self.problem = Banner("", "error")
        self.problem.hide()
        col.addWidget(self.problem)

        self.cards_box = QVBoxLayout()
        self.cards_box.setSpacing(12)
        col.addLayout(self.cards_box)
        col.addStretch(1)

        self.fade = QTimer(self)
        self.fade.setInterval(1000)
        self.fade.timeout.connect(self._refresh_rows)

        self._update_visibility()

    # -- estado ---------------------------------------------------------------
    def _output_parent(self):
        return self.state.get("output_parent") or efi_builder.default_output_parent()

    def _map_path(self):
        return usb_map.default_path(self._output_parent())

    def is_complete(self):
        if not self.switch.isChecked():
            return True
        return bool(self.umap.selected_total()) and not self.umap.problems()

    def _publish(self):
        ok = self.switch.isChecked() and self.is_complete()
        self.state["usb_map"] = self.umap if ok else None
        self.completeChanged.emit()

    def _save(self):
        if self.umap.controllers:
            try:
                self.umap.save(self._map_path())
            except OSError:
                pass

    # -- liga / desliga ------------------------------------------------------
    def _switched(self, on):
        if on and not self.umap.controllers and os.path.exists(self._map_path()):
            try:
                self.umap = usb_map.UsbMap.load(self._map_path())
                self.status.setText(_("Continuando o mapa salvo antes. Plugue nas portas que faltam ou "
                                    "clique em “Começar do zero”."))
            except (OSError, ValueError, KeyError):
                self.umap = usb_map.UsbMap()
        self._update_visibility()
        self._rebuild_cards()
        if on:
            self._start()
        else:
            self._stop()
        self._publish()

    def _update_visibility(self):
        on = self.switch.isChecked()
        for w in (self.guide, self.status_box):
            w.setVisible(on)
        for card in self.cards.values():
            card.setVisible(on)
        if not on:
            self.problem.hide()

    def _restart(self):
        self.umap = usb_map.UsbMap()
        self._rebuild_cards()
        try:
            os.remove(self._map_path())
        except OSError:
            pass
        self.status.setText(_("Mapa apagado. Plugue um pendrive na primeira porta."))
        self._publish()

    # -- leitura ao vivo -----------------------------------------------------
    def _start(self):
        if self.worker is not None or not self.isVisible():
            return
        if not self.status.text():
            self.status.setText(_("Lendo as portas USB…"))
        self.worker = UsbReader()
        self.worker.status.connect(self.status.setText)
        self.worker.data.connect(self._on_data)
        self.worker.failed.connect(self._on_failed)
        self.worker.finished.connect(self._on_finished)
        self.worker.start()
        self.fade.start()

    def _stop(self):
        if self.worker is not None:
            self.worker.cancel()
        self.fade.stop()

    def _on_finished(self):
        self.worker = None

    def _on_failed(self, message):
        self.status.setText(_("<span style='color:#c4271b'>Não consegui ler as portas: {}</span>").format(message))

    def _on_data(self, controllers):
        first = not self.umap.controllers
        lit = self.umap.merge(controllers)
        if first or set(self.cards) != {c.key for c in self.umap.mappable_controllers()}:
            self._rebuild_cards()
        else:
            self._refresh_rows()
        if lit:
            port = lit[-1]
            c = next(c for c in self.umap.controllers if port in c.ports)
            pp = next(pp for pp in self.umap.physical_ports(c) if port in pp.parts)
            name, _speed = port.devices_now[-1]
            self.status.setText("<span style='color:#146c2e'>✓ {}</span>. {}".format(
                _("{} detectou: {} ({})").format(port_name(pp), name, side(port)),
                _("Pode tirar e plugar na próxima.")))
            self._save()
        elif first:
            self.status.setText(_("Pronto! Plugue um pendrive na primeira porta."))
        self._publish()

    def _changed(self):
        self._refresh_rows()
        self._save()
        self._publish()

    def _rebuild_cards(self):
        for card in self.cards.values():
            card.setParent(None)
            card.deleteLater()
        self.cards = {}
        for c in self.umap.mappable_controllers():
            card = ControllerCard(self.umap, c, self._changed)
            card.setVisible(self.switch.isChecked())
            self.cards[c.key] = card
            self.cards_box.addWidget(card)
        self._show_problems()

    def _refresh_rows(self):
        for card in self.cards.values():
            card.refresh()
        self._show_problems()

    def _show_problems(self):
        problems = ([p for p in self.umap.problems() if p != usb_map.NO_PORTS_MESSAGE]
                    if self.umap.controllers else [])
        self.problem.setText("\n".join(problems))
        self.problem.setVisible(bool(problems) and self.switch.isChecked())

    # -- ciclo da página -----------------------------------------------------
    def showEvent(self, event):
        super().showEvent(event)
        if self.switch.isChecked():
            self._start()

    def hideEvent(self, event):
        super().hideEvent(event)
        self._stop()
