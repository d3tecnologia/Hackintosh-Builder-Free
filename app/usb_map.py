"""Mapa das portas USB feito no Windows, antes de instalar o macOS.

A lógica vem da ferramenta do USBToolBox (github.com/USBToolBox/tool, licença
MIT, © Dhinak G): o `usbdump.exe` (github.com/USBToolBox/usbdump, MS-PL) lista
as controladoras e portas USB do Windows em JSON. A pessoa pluga um aparelho
em cada porta, o app anota o que viu e, no fim, gera o UTBMap.kext que a kext
USBToolBox usa no macOS.
"""

import binascii
import json
import os
import plistlib
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field

from app import kext_download, kext_sources
from app.i18n import _

USBDUMP = kext_sources.Source(
    tier=kext_sources.AUTOR, kind="release", owner="USBToolBox", repo="usbdump",
    asset=r"^usbdump-Release-x64\.exe$", tag="0.2")

MAX_PORTS = 15  # limite do macOS por controladora

# Velocidades (mesmos números do USBToolBox)
LOW, FULL, HIGH, SUPER, SUPER_PLUS, UNKNOWN = 0, 1, 2, 3, 4, 9999
# Tipos de conector (UsbConnector)
TYPE_A, USB3_A, TYPE_C_SWITCH, TYPE_C_NO_SWITCH, TYPE_C_USB2, INTERNAL = 0, 3, 9, 10, 8, 255
XHCI, EHCI = 0x30, 0x20

CONNECTOR_NAMES = {
    TYPE_A: _("USB 2 (comum)"),
    USB3_A: _("USB 3 (azul)"),
    TYPE_C_SWITCH: _("USB-C (funciona dos dois lados)"),
    TYPE_C_NO_SWITCH: _("USB-C (lados diferentes)"),
    TYPE_C_USB2: _("USB-C só USB 2"),
    INTERNAL: _("Interna (Bluetooth, câmera…)"),
}
CONNECTOR_ORDER = [USB3_A, TYPE_A, TYPE_C_SWITCH, TYPE_C_NO_SWITCH, TYPE_C_USB2, INTERNAL]
SPEED_NAMES = {LOW: "USB 1.1", FULL: "USB 1.1", HIGH: "USB 2", SUPER: "USB 3", SUPER_PLUS: "USB 3.1+", UNKNOWN: "?"}

_SPEED_FROM_TEXT = {"LowSpeed": LOW, "FullSpeed": FULL, "HighSpeed": HIGH, "SuperSpeed": SUPER}


NO_PORTS_MESSAGE = _("Nenhuma porta marcada ainda. Plugue um aparelho nas portas que você usa.")


class UsbMapError(Exception):
    pass


def available():
    return sys.platform == "win32"


# ----------------------------------------------------------------------------
# Modelo
# ----------------------------------------------------------------------------

@dataclass
class Port:
    index: int
    speed: int                    # o que a porta suporta (HIGH = lado USB 2, SUPER = lado USB 3)
    type_c: bool = False
    user_connectable: bool = True
    companion_hub: str = ""
    companion_port: int = 0
    error: str = ""
    devices_now: list = field(default_factory=list)   # [(nome, velocidade)] conectados agora
    seen: dict = field(default_factory=dict)          # nome -> velocidade, tudo que já foi visto
    last_seen: float = 0.0                            # quando algo foi plugado pela última vez
    selected: bool = False
    connector: int = None                             # escolhido pela pessoa
    touched: bool = False                             # a pessoa mexeu na seleção

    @property
    def guessed(self):
        if self.type_c:
            return TYPE_C_SWITCH
        if not self.user_connectable:
            return INTERNAL
        if self.companion_port:
            return USB3_A
        if self.speed >= SUPER:
            return INTERNAL  # USB 3 sem par USB 2: normalmente é algo interno
        return TYPE_A

    @property
    def kind(self):
        return self.connector if self.connector is not None else self.guessed

    def to_json(self):
        return {"index": self.index, "speed": self.speed, "type_c": self.type_c,
                "user_connectable": self.user_connectable, "companion_hub": self.companion_hub,
                "companion_port": self.companion_port, "seen": self.seen, "selected": self.selected,
                "connector": self.connector, "touched": self.touched}

    @classmethod
    def from_json(cls, d):
        return cls(index=d["index"], speed=d["speed"], type_c=d.get("type_c", False),
                   user_connectable=d.get("user_connectable", True), companion_hub=d.get("companion_hub", ""),
                   companion_port=d.get("companion_port", 0), seen=dict(d.get("seen") or {}),
                   selected=d.get("selected", False), connector=d.get("connector"),
                   touched=d.get("touched", False))


@dataclass
class Controller:
    name: str
    hub_name: str
    instance_id: str = ""
    kind: int = XHCI
    acpi_path: str = ""
    pci_id: list = field(default_factory=list)       # [vendor, device, (sub vendor, sub device)]
    bdf: list = field(default_factory=list)          # [bus, device, function]
    ports: list = field(default_factory=list)

    @property
    def key(self):
        if self.acpi_path:
            return "acpi:" + self.acpi_path
        if self.bdf:
            return "bdf:" + ":".join(str(i) for i in self.bdf)
        return "id:" + self.instance_id

    def port(self, index):
        return next((p for p in self.ports if p.index == index), None)

    def selected_count(self):
        return sum(1 for p in self.ports if p.selected)

    def to_json(self):
        return {"name": self.name, "hub_name": self.hub_name, "instance_id": self.instance_id,
                "kind": self.kind, "acpi_path": self.acpi_path, "pci_id": self.pci_id, "bdf": self.bdf,
                "ports": [p.to_json() for p in self.ports]}

    @classmethod
    def from_json(cls, d):
        return cls(name=d["name"], hub_name=d.get("hub_name", ""), instance_id=d.get("instance_id", ""),
                   kind=d.get("kind", XHCI), acpi_path=d.get("acpi_path", ""), pci_id=d.get("pci_id") or [],
                   bdf=d.get("bdf") or [], ports=[Port.from_json(p) for p in d.get("ports", [])])


@dataclass
class PhysicalPort:
    """Uma porta de verdade: junta o lado USB 2 e o lado USB 3 (portas "companheiras")."""
    controller: Controller
    parts: list  # [Port]

    @property
    def number(self):
        return min(p.index for p in self.parts)

    @property
    def kind(self):
        return self.parts[0].kind

    @property
    def selected(self):
        return any(p.selected for p in self.parts)

    @property
    def seen(self):
        out = {}
        for p in self.parts:
            out.update(p.seen)
        return out

    @property
    def devices_now(self):
        return [d for p in self.parts for d in p.devices_now]

    @property
    def last_seen(self):
        return max(p.last_seen for p in self.parts)

    @property
    def has_usb3(self):
        return any(p.speed >= SUPER for p in self.parts)

    @property
    def is_internal(self):
        return self.kind == INTERNAL

    def set_selected(self, on):
        for p in self.parts:
            p.selected = on
            p.touched = True

    def set_kind(self, kind):
        for p in self.parts:
            p.connector = kind


class UsbMap:
    def __init__(self, controllers=None):
        self.controllers = controllers or []

    # -- descoberta -------------------------------------------------------
    def merge(self, fresh):
        """Junta uma leitura nova do Windows ao que já foi visto. Devolve as portas que ganharam aparelho."""
        now = time.time()
        lit = []
        for new in fresh:
            old = next((c for c in self.controllers if c.key == new.key or
                        (c.hub_name and c.hub_name == new.hub_name)), None)
            if old is None:
                self.controllers.append(new)
                old = new
                for p in new.ports:
                    p.seen = {}
                    devices, p.devices_now = p.devices_now, []
                    self._update_port(p, devices, now, lit, first=True)
                continue
            old.name, old.hub_name = new.name or old.name, new.hub_name or old.hub_name
            old.acpi_path = old.acpi_path or new.acpi_path
            for p in new.ports:
                base = old.port(p.index)
                if base is None:
                    old.ports.append(p)
                    old.ports.sort(key=lambda x: x.index)
                    base, devices, p.devices_now, p.seen = p, p.devices_now, [], {}
                else:
                    base.speed = p.speed if p.speed != UNKNOWN else base.speed
                    base.type_c = base.type_c or p.type_c
                    base.user_connectable = p.user_connectable
                    base.companion_hub = p.companion_hub or base.companion_hub
                    base.companion_port = p.companion_port or base.companion_port
                    base.error = p.error
                    devices = p.devices_now
                self._update_port(base, devices, now, lit)
        self._bind_companions()
        return lit

    def _bind_companions(self):
        """Porta usada de um lado (USB 2 ou USB 3) fica marcada dos dois lados."""
        for c in self.controllers:
            for pp in self.physical_ports(c):
                if any(p.selected for p in pp.parts):
                    for p in pp.parts:
                        if not p.touched:
                            p.selected = True

    @staticmethod
    def _update_port(port, devices, now, lit, first=False):
        before = {n for n, _ in port.devices_now}
        port.devices_now = devices
        for name, speed in devices:
            port.seen[name] = speed
        if devices and not port.touched:
            port.selected = True
        if devices and ({n for n, _ in devices} - before) and not first:
            port.last_seen = now
            lit.append(port)
        elif devices and first:
            port.last_seen = 0.0

    def companion_of(self, port):
        if not port.companion_port:
            return None
        for c in self.controllers:
            if port.companion_hub and _same_hub(c.hub_name, port.companion_hub):
                return c.port(port.companion_port)
        # Nas controladoras xHCI o par fica na mesma controladora; o nome do hub
        # que o Windows informa às vezes vem em outro formato.
        for c in self.controllers:
            if port in c.ports:
                mate = c.port(port.companion_port)
                if mate is not None and mate.companion_port in (0, port.index):
                    return mate
        return None

    def physical_ports(self, controller):
        """Agrupa o lado USB 2 e o lado USB 3 de cada porta."""
        done, out = set(), []
        for p in controller.ports:
            if id(p) in done or p.error:
                continue
            parts = [p]
            mate = self.companion_of(p)
            if mate is not None and mate in controller.ports and id(mate) not in done:
                parts.append(mate)
            parts.sort(key=lambda x: -x.speed)  # lado USB 3 primeiro
            for x in parts:
                done.add(id(x))
            out.append(PhysicalPort(controller, parts))
        out.sort(key=lambda pp: (pp.is_internal, pp.number))
        return out

    def mappable_controllers(self):
        return [c for c in self.controllers if c.ports]

    def selected_total(self):
        return sum(c.selected_count() for c in self.controllers)

    def problems(self):
        """Avisos que impedem gerar o mapa (em português)."""
        out = []
        for c in self.controllers:
            n = c.selected_count()
            if n > MAX_PORTS:
                out.append(_("{}: {} portas marcadas. O macOS aceita no máximo {} por controladora. "
                           "Desmarque o lado USB 2 de portas que você só usa com coisas USB 3, ou portas "
                           "que não usa.").format(c.name, n, MAX_PORTS))
        if not self.selected_total():
            out.append(NO_PORTS_MESSAGE)
        return out

    # -- salvar / abrir ---------------------------------------------------
    def to_json(self):
        return {"version": 1, "controllers": [c.to_json() for c in self.controllers]}

    @classmethod
    def from_json(cls, data):
        return cls([Controller.from_json(c) for c in data.get("controllers", [])])

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.to_json(), f, indent=1, ensure_ascii=False)

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as f:
            return cls.from_json(json.load(f))

    # -- kext ---------------------------------------------------------------
    def build_kext(self, dest_dir):
        """Grava UTBMap.kext em dest_dir e devolve o caminho."""
        problems = [p for p in self.problems()]
        if problems:
            raise UsbMapError(problems[0])
        personalities = {}
        used = [c for c in self.controllers if c.selected_count()]
        for c in used:
            name, match = _matching(c, used)
            ports, prefixes, highest = {}, {}, 0
            for p in sorted(c.ports, key=lambda x: x.index):
                if not p.selected:
                    continue
                highest = max(highest, p.index)
                if c.kind == XHCI and p.speed >= SUPER:
                    prefix = "SS"
                elif c.kind == XHCI and p.speed == HIGH:
                    prefix = "HS"
                else:
                    prefix = "PRT"
                n = prefixes.get(prefix, 1)
                prefixes[prefix] = n + 1
                entry = {"port": _le32(p.index), "UsbConnector": p.kind}
                if p.seen:
                    entry["#comment"] = ", ".join(sorted(p.seen))[:120]
                ports[prefix + str(n).zfill(4 - len(prefix))] = entry
            personality = {
                "CFBundleIdentifier": "com.dhinakg.USBToolBox.kext",
                "IOClass": "USBToolBox",
                "IOProviderClass": "IOPCIDevice",
                "IOMatchCategory": "USBToolBox",
                "IOProviderMergeProperties": {"ports": ports, "port-count": _le32(highest)},
            }
            personality.update(match)
            personalities[name] = personality

        info = {
            "CFBundleDevelopmentRegion": "English",
            "CFBundleGetInfoString": "v1.1",
            "CFBundleIdentifier": "com.dhinakg.USBToolBox.map",
            "CFBundleInfoDictionaryVersion": "6.0",
            "CFBundleName": "UTBMap",
            "CFBundlePackageType": "KEXT",
            "CFBundleShortVersionString": "1.1",
            "CFBundleSignature": "????",
            "CFBundleVersion": "1.1",
            "IOKitPersonalities": personalities,
            "OSBundleLibraries": {"com.dhinakg.USBToolBox.kext": "1.0.0"},
            "OSBundleRequired": "Root",
        }
        kext = os.path.join(dest_dir, "UTBMap.kext")
        if os.path.exists(kext):
            shutil.rmtree(kext)
        os.makedirs(os.path.join(kext, "Contents"))
        with open(os.path.join(kext, "Contents", "Info.plist"), "wb") as f:
            plistlib.dump(info, f, sort_keys=True)
        return kext


def _same_hub(a, b):
    def norm(x):
        x = (x or "").upper().replace("\\\\?\\", "").replace("\\??\\", "")
        return x.strip("\\")
    return bool(a) and norm(a) == norm(b)


def _le32(value):
    return int(value).to_bytes(4, "little")


def _acpi_name(path):
    return path.rpartition(".")[2]


def _matching(controller, all_controllers):
    """Nome da personalidade e chave de busca (mesma ordem de preferência do USBToolBox)."""
    def unique(getter, has):
        values = [getter(c) for c in all_controllers if has(c)]
        return has(controller) and values.count(getter(controller)) == 1

    if controller.acpi_path:
        acpi_unique = unique(lambda c: _acpi_name(c.acpi_path), lambda c: bool(c.acpi_path))
        name = _acpi_name(controller.acpi_path) if acpi_unique else controller.acpi_path.lstrip("\\")
    elif controller.bdf:
        acpi_unique = False
        name = ":".join(str(i) for i in controller.bdf)
    else:
        acpi_unique = False
        name = controller.name

    if acpi_unique:
        return name, {"IONameMatch": _acpi_name(controller.acpi_path)}
    if controller.bdf:
        return name, {"IOPropertyMatch": {"pcidebug": ":".join(str(i) for i in controller.bdf)}}
    if controller.pci_id and unique(lambda c: tuple(c.pci_id), lambda c: bool(c.pci_id)):
        pid = controller.pci_id
        match = {"IOPCIPrimaryMatch": "0x{}{}".format(pid[1], pid[0])}
        if len(pid) > 2:
            match["IOPCISecondaryMatch"] = "0x{}{}".format(pid[3], pid[2])
        return name, match
    raise UsbMapError(_("Não consegui identificar a controladora USB “{}” de um jeito que o macOS "
                      "reconheça.").format(controller.name))


# ----------------------------------------------------------------------------
# Leitura no Windows (usbdump.exe + propriedades das controladoras)
# ----------------------------------------------------------------------------

def _port_speed(port):
    info = port.get("ConnectionInfoV2")
    if not info:
        return UNKNOWN
    protocols = info.get("SupportedUsbProtocols") or {}
    if protocols.get("Usb300"):
        return SUPER
    if protocols.get("Usb200") and protocols.get("Usb110"):
        return HIGH
    if protocols.get("Usb110"):
        return FULL
    return UNKNOWN


def _device_speed(port):
    speed = (port.get("ConnectionInfo") or {}).get("Speed")
    if isinstance(speed, str):
        speed = _SPEED_FROM_TEXT.get(speed, UNKNOWN)
    v2 = port.get("ConnectionInfoV2") or {}
    if speed == SUPER and (v2.get("Flags") or {}).get("DeviceIsOperatingAtSuperSpeedPlusOrHigher"):
        return SUPER_PLUS
    return speed if speed in (LOW, FULL, HIGH, SUPER) else UNKNOWN


def _device_name(port):
    props = port.get("UsbDeviceProperties") or {}
    node = port.get("DeviceInfoNode") or {}
    desc = (port.get("ConnectionInfo") or {}).get("DeviceDescriptor") or {}
    product = desc.get("iProduct")
    if product:
        for sd in port.get("StringDescs") or []:
            if sd.get("DescriptorIndex") == product:
                try:
                    return sd["StringDescriptor"][0]["bString"]
                except (KeyError, IndexError, TypeError):
                    break
    return props.get("DeviceDesc") or node.get("DeviceDescName") or _("Aparelho USB")


def _hub_devices(hub):
    """Aparelhos ligados atrás de um hub externo (contam para a porta onde o hub está)."""
    out = []
    for port in hub.get("HubPorts") or []:
        if not port:
            continue
        status = (port.get("ConnectionInfo") or {}).get("ConnectionStatus", "")
        if status == "DeviceConnected":
            if port.get("DeviceInfoType") == "ExternalHubInfo":
                out.extend(_hub_devices(port))
            else:
                out.append((_device_name(port), _device_speed(port)))
    return out


def parse_hub_ports(hub):
    ports = []
    for i, raw in enumerate(hub.get("HubPorts") or []):
        if not raw:
            continue
        conn = raw.get("ConnectionInfo") or {}
        cprops = raw.get("PortConnectorProps") or {}
        usbprops = cprops.get("UsbPortProperties") or {}
        index = (cprops.get("ConnectionIndex") or conn.get("ConnectionIndex")
                 or (raw.get("ConnectionInfoV2") or {}).get("ConnectionIndex") or i + 1)
        status = conn.get("ConnectionStatus", "")
        port = Port(index=index, speed=UNKNOWN)
        if not status.endswith("DeviceConnected"):
            port.error = (_("Um aparelho puxou energia demais desta porta.")
                          if status == "DeviceCausedOvercurrent" else _("Erro na porta ({}).").format(status))
            ports.append(port)
            continue
        port.speed = _port_speed(raw)
        port.companion_port = cprops.get("CompanionPortNumber") or 0
        port.companion_hub = cprops.get("CompanionHubSymbolicLinkName") or ""
        port.type_c = bool(usbprops.get("PortConnectorIsTypeC", False))
        port.user_connectable = bool(usbprops.get("PortIsUserConnectable", True))
        if status == "DeviceConnected":
            if raw.get("DeviceInfoType") == "ExternalHubInfo":
                devices = _hub_devices(raw) or [(_device_name(raw) + " (hub)", _device_speed(raw))]
                port.devices_now = devices
            else:
                port.devices_now = [(_device_name(raw), _device_speed(raw))]
        ports.append(port)
    ports.sort(key=lambda p: p.index)
    return ports


def parse_usbdump(info, extra=None):
    """Converte a saída JSON do usbdump.exe em controladoras. `extra` traz o caminho ACPI e o tipo."""
    extra = extra or {}
    controllers = []
    for raw in info:
        root = raw.get("RootHub")
        if not root:
            continue
        props = raw.get("UsbDeviceProperties") or {}
        instance = props.get("DeviceId") or ""
        more = extra.get(instance.upper(), {})
        c = Controller(name=more.get("name") or props.get("DeviceDesc") or _("Controladora USB"),
                       hub_name=root.get("HubName", ""), instance_id=instance)
        vid, did = raw.get("VendorID", 0), raw.get("DeviceID", 0)
        if vid not in (0, 0xFFFF) and did not in (0, 0xFFFF):
            c.pci_id = ["{:x}".format(vid), "{:x}".format(did)]
            sub = raw.get("SubSysID", 0)
            if sub not in (0, 0xFFFFFFFF):
                s = "{:08x}".format(sub)
                c.pci_id += [s[:4], s[4:]]
        if raw.get("BusDeviceFunctionValid"):
            c.bdf = [raw.get("BusNumber", 0), raw.get("BusDevice", 0), raw.get("BusFunction", 0)]
        c.acpi_path = more.get("acpi_path", "")
        prog_if = more.get("prog_if")
        service = (more.get("service") or "").lower()
        if prog_if in (XHCI, EHCI, 0x10, 0x00):
            c.kind = prog_if
        elif service == "usbehci":
            c.kind = EHCI
        elif service in ("usbohci", "usbuhci"):
            c.kind = 0x10
        else:
            c.kind = XHCI
        c.ports = parse_hub_ports(root)
        controllers.append(c)
    return controllers


_EXTRA_CACHE = {}


def _controller_properties(instance_ids):
    """Caminho ACPI, tipo e nome de cada controladora, lidos pelo PowerShell (uma vez só)."""
    missing = [i for i in instance_ids if i.upper() not in _EXTRA_CACHE]
    if missing and available():
        ids = ",".join("'{}'".format(i.replace("'", "''")) for i in missing)
        script = (
            "$ErrorActionPreference='SilentlyContinue';"
            "$out=@{{}};foreach($id in @({ids})){{"
            "$p=Get-PnpDeviceProperty -InstanceId $id -KeyName "
            "DEVPKEY_Device_BiosDeviceName,DEVPKEY_PciDevice_ProgIf,DEVPKEY_Device_Service,DEVPKEY_Device_FriendlyName;"
            "$h=@{{}};foreach($x in $p){{$h[$x.KeyName]=$x.Data}};$out[$id.ToUpper()]=$h}};"
            "$out|ConvertTo-Json -Depth 4 -Compress").format(ids=ids)
        try:
            res = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
                                 capture_output=True, text=True, timeout=60,
                                 creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            data = json.loads(res.stdout or "{}") or {}
        except (OSError, ValueError, subprocess.TimeoutExpired):
            data = {}
        for key in missing:
            d = data.get(key.upper()) or {}
            _EXTRA_CACHE[key.upper()] = {
                "acpi_path": d.get("DEVPKEY_Device_BiosDeviceName") or "",
                "prog_if": d.get("DEVPKEY_PciDevice_ProgIf"),
                "service": d.get("DEVPKEY_Device_Service") or "",
                "name": d.get("DEVPKEY_Device_FriendlyName") or "",
            }
    return _EXTRA_CACHE


def get_usbdump(cancel=None):
    got = kext_download.fetch("usbdump", USBDUMP, cancel=cancel)
    if got.verified is None:
        raise UsbMapError(_("O usbdump baixado não pôde ser conferido. Por segurança ele não foi executado."))
    return got.path


def read_windows(exe=None):
    """Lê as portas agora. Só no Windows."""
    if not available():
        raise UsbMapError(_("O mapa de USB só pode ser feito no Windows, no PC que vai virar Hackintosh."))
    exe = exe or get_usbdump()
    try:
        res = subprocess.run([exe], capture_output=True, timeout=60,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.TimeoutExpired) as e:
        raise UsbMapError(_("Não consegui ler as portas USB: {}").format(e)) from e
    text = res.stdout.decode("utf-8", "replace")
    try:
        with open(last_dump_path(), "w", encoding="utf-8") as f:
            f.write(text)  # guardado para diagnóstico
    except OSError:
        pass
    try:
        info = json.loads(text)
    except ValueError as e:
        raise UsbMapError(_("O usbdump devolveu uma resposta que não entendi.")) from e
    ids = [((c.get("UsbDeviceProperties") or {}).get("DeviceId") or "") for c in info if c.get("RootHub")]
    extra = _controller_properties([i for i in ids if i])
    return parse_usbdump(info, extra)


def last_dump_path():
    return os.path.join(os.path.dirname(str(kext_download.cache_dir())), "usbdump_ultimo.json")


def default_path(output_parent):
    return os.path.join(output_parent, _("Mapa USB"), "mapa_usb.json")
