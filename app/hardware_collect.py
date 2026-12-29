"""Coleta do hardware deste PC com o Hardware Sniffer (só no Windows).

Igual ao OpCore-Simplify oficial: na primeira vez o app baixa o
Hardware-Sniffer-CLI.exe dos Releases do autor (lzhoang2801), confere o
SHA-256 que o GitHub publica e roda `-e -o <pasta>`. O resultado é o
Report.json com a pasta ACPI ao lado.
"""

import os
import subprocess
import sys

from app import kext_download, kext_sources
from app.i18n import _

SNIFFER = kext_sources.Source(
    tier=kext_sources.AUTOR, kind="release", owner="lzhoang2801", repo="Hardware-Sniffer",
    asset=r"^Hardware-Sniffer-CLI\.exe$")

# Códigos de saída do Hardware Sniffer (mesmos do OpCore-Simplify).
EXIT_MESSAGES = {
    3: _("O Hardware Sniffer não conseguiu ler o hardware."),
    4: _("O Hardware Sniffer não conseguiu montar o relatório."),
    5: _("O Hardware Sniffer não conseguiu copiar as tabelas ACPI."),
}
ACPI_ERROR = 5


class CollectError(Exception):
    def __init__(self, message, code=None, output=""):
        super().__init__(message)
        self.code = code
        self.output = output


def available():
    return sys.platform == "win32"


def default_report_dir(output_parent):
    return os.path.join(output_parent, _("Relatório de hardware"))


def get_sniffer(cancel=None):
    """Baixa (ou reaproveita) o Hardware-Sniffer-CLI.exe conferido."""
    got = kext_download.fetch("Hardware Sniffer", SNIFFER, cancel=cancel)
    if got.verified is None:
        raise CollectError(_("O Hardware Sniffer baixado não tem hash publicado para conferir. "
                           "Por segurança ele não foi executado."))
    return got


def collect(report_dir, elevated=False, cancel=None):
    """Roda o Hardware Sniffer e devolve o caminho do Report.json."""
    if not available():
        raise CollectError(_("A coleta automática só funciona no Windows, no PC que vai virar Hackintosh."))
    exe = get_sniffer(cancel).path
    os.makedirs(report_dir, exist_ok=True)
    report = os.path.join(report_dir, "Report.json")
    if os.path.exists(report):
        os.remove(report)

    if elevated:
        # Pede permissão de administrador (janela do UAC) e espera terminar.
        ps = ("$p = Start-Process -FilePath '{}' -ArgumentList '-e','-o','\"{}\"' "
              "-Verb RunAs -Wait -PassThru -WindowStyle Hidden; exit $p.ExitCode").format(
                  exe.replace("'", "''"), report_dir.replace("'", "''"))
        args = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps]
    else:
        args = [exe, "-e", "-o", report_dir]

    try:
        flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
        out = subprocess.run(args, capture_output=True, text=True, timeout=600, creationflags=flags)
    except subprocess.TimeoutExpired as e:
        raise CollectError(_("O Hardware Sniffer demorou demais e foi interrompido.")) from e
    except OSError as e:
        if elevated:
            raise CollectError(_("A permissão de administrador foi negada.")) from e
        raise CollectError(_("Não consegui abrir o Hardware Sniffer: {}").format(e)) from e

    output = (out.stdout or "") + (out.stderr or "")
    if out.returncode != 0:
        message = EXIT_MESSAGES.get(out.returncode, _("O Hardware Sniffer terminou com erro {}.").format(out.returncode))
        if out.returncode == ACPI_ERROR and not elevated:
            message += _(" Tente de novo como administrador.")
        if elevated and out.returncode == 1 and "canceled" in output.lower():
            message = _("A permissão de administrador foi negada.")
        raise CollectError(message, out.returncode, output)
    if not os.path.exists(report):
        raise CollectError(_("O Hardware Sniffer terminou, mas não criou o Report.json."), 0, output)
    return report
