"""PC de exemplo para testar a tela de mapa USB fora do Windows.

Imita a saída do usbdump.exe de uma placa Intel com 6 portas traseiras USB 3,
2 frontais USB 3, 1 USB-C, 2 USB 2 e Bluetooth/câmera internos. Cada chamada
a `step()` "pluga" um aparelho numa porta, como a pessoa faria.
"""

HUB = r"\\?\USB#ROOT_HUB30#4&1234&0#{f18a0e88-c30c-11d0-8815-00a0c906bed8}"

# índice HS -> (índice SS companheiro, USB-C?, conectável?)
LAYOUT = {
    1: (17, False, True), 2: (18, False, True), 3: (19, False, True), 4: (20, False, True),
    5: (21, False, True), 6: (22, False, True), 7: (23, False, True), 8: (24, False, True),
    9: (25, True, True), 10: (0, False, True), 11: (0, False, True),
    12: (0, False, False), 13: (0, False, False), 14: (0, False, True),
}
INTERNAL_NOW = {12: ("Intel(R) Wireless Bluetooth(R)", 1), 13: ("Câmera HD", 2)}

SCRIPT = [
    (17, "Pendrive SanDisk Ultra", 3), (1, "Mouse Logitech", 1),
    (18, "Pendrive SanDisk Ultra", 3), (2, "Mouse Logitech", 1),
    (25, "Pendrive USB-C Kingston", 3), (10, "Teclado Dell", 1),
]


def _port(index, ss, companion, type_c, connectable, device=None):
    status = "DeviceConnected" if device else "NoDeviceConnected"
    port = {
        "ConnectionInfo": {"ConnectionIndex": index, "ConnectionStatus": status,
                           "Speed": device[1] if device else 0,
                           "DeviceDescriptor": {"iProduct": 0}},
        "ConnectionInfoV2": {"ConnectionIndex": index,
                             "SupportedUsbProtocols": {"Usb110": not ss, "Usb200": not ss, "Usb300": ss},
                             "Flags": {}},
        "PortConnectorProps": {"ConnectionIndex": index, "CompanionPortNumber": companion,
                               "CompanionHubSymbolicLinkName": HUB if companion else "",
                               "UsbPortProperties": {"PortIsUserConnectable": connectable,
                                                     "PortConnectorIsTypeC": type_c}},
        "DeviceInfoType": "DeviceInfo",
        "UsbDeviceProperties": {"DeviceDesc": device[0]} if device else None,
        "DeviceInfoNode": None, "StringDescs": None,
    }
    return port


class DemoPC:
    def __init__(self):
        self.plugged = {}
        self.pos = 0

    def step(self):
        """Pluga o próximo aparelho do roteiro (e tira o anterior)."""
        if self.pos < len(SCRIPT):
            index, name, speed = SCRIPT[self.pos]
            self.plugged = {index: (name, speed)}
            self.pos += 1
        else:
            self.plugged = {}
        return self.dump()

    def dump(self):
        ports = []
        for hs, (ss, type_c, conn) in LAYOUT.items():
            dev = self.plugged.get(hs) or INTERNAL_NOW.get(hs)
            ports.append(_port(hs, False, ss, type_c, conn, dev))
            if ss:
                ports.append(_port(ss, True, hs, type_c, conn, self.plugged.get(ss)))
        return [{
            "RootHub": {"HubName": HUB, "HubPorts": ports},
            "UsbDeviceProperties": {"DeviceDesc": "Intel(R) USB 3.1 eXtensible Host Controller",
                                    "DeviceId": r"PCI\VEN_8086&DEV_A36D&SUBSYS_86941043&REV_10\3&11583659&0&A0"},
            "VendorID": 0x8086, "DeviceID": 0xA36D, "SubSysID": 0x86941043,
            "BusDeviceFunctionValid": True, "BusNumber": 0, "BusDevice": 20, "BusFunction": 0,
        }]

    EXTRA = {r"PCI\VEN_8086&DEV_A36D&SUBSYS_86941043&REV_10\3&11583659&0&A0".upper():
             {"acpi_path": r"\_SB.PCI0.XHC", "prog_if": 0x30, "service": "USBXHCI",
              "name": "Intel(R) USB 3.1 eXtensible Host Controller"}}
