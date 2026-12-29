"""Download do macOS Recovery direto dos servidores da Apple.

Usa o macrecovery.py da Acidanthera (OpenCorePkg, em third_party/macrecovery) para
pedir a imagem à Apple e para conferir a assinatura. O download em si é feito aqui
para termos barra de progresso e botão de cancelar.

Segurança: a Apple entrega a imagem por HTTP, mas junto vem um "chunklist" assinado
com a chave RSA da Apple. Cada pedaço da imagem é conferido por SHA-256 contra esse
chunklist, então um arquivo alterado no caminho é rejeitado.
"""

import functools
import hashlib
import os
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from app.i18n import _

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from third_party.macrecovery import macrecovery as mr  # noqa: E402

TIMEOUT = 60
# As consultas do macrecovery não têm limite de tempo; colocamos um.
mr.urlopen = functools.partial(urlopen, timeout=TIMEOUT)

FOLDER_NAME = "com.apple.recovery.boot"
BASENAME = "BaseSystem"
MIN_FREE_BYTES = 3 * 1024 ** 3


@dataclass(frozen=True)
class RecoveryVersion:
    darwin: int
    name: str
    board_id: str
    mlb: str = mr.MLB_ZERO
    os_type: str = "default"


# Tirado de OpenCorePkg/Utilities/macrecovery/recovery_urls.txt
VERSIONS = [
    RecoveryVersion(25, "macOS Tahoe 26", "Mac-CFF7D910A743CAAF", os_type="latest"),
    RecoveryVersion(24, "macOS Sequoia 15", "Mac-7BA5B2D9E42DDD94"),
    RecoveryVersion(23, "macOS Sonoma 14", "Mac-827FAC58A8FDFA22"),
    RecoveryVersion(22, "macOS Ventura 13", "Mac-B4831CEBD52A0C4C"),
    RecoveryVersion(21, "macOS Monterey 12", "Mac-E43C1C25D4880AD6"),
    RecoveryVersion(20, "macOS Big Sur 11", "Mac-2BD1B31983FE1663"),
    RecoveryVersion(19, "macOS Catalina 10.15", "Mac-00BE6ED71E35EB86"),
    RecoveryVersion(18, "macOS Mojave 10.14", "Mac-7BA5B2DFE22DDD8C", "00000000000KXPG00"),
    RecoveryVersion(17, "macOS High Sierra 10.13", "Mac-7BA5B2D9E42DDD94", "00000000000J80300"),
]


def version_for_darwin(major):
    return next((v for v in VERSIONS if v.darwin == int(major)), None)


class RecoveryError(Exception):
    pass


class Cancelled(Exception):
    pass


@dataclass
class RecoveryResult:
    folder: str
    dmg: str
    chunklist: str
    product: str
    size: int


def _check_cancel(cancel):
    if cancel is not None and cancel():
        raise Cancelled()


def _download(url, token, dest, progress, stage, cancel):
    purl = urlparse(url)
    headers = {
        "Host": purl.hostname,
        "Connection": "close",
        "User-Agent": "InternetRecovery/1.0",
        "Cookie": "AssetToken=" + token,
    }
    part = dest + ".part"
    with urlopen(Request(url, headers=headers), timeout=TIMEOUT) as response, open(part, "wb") as fh:
        total = int(response.headers.get("Content-Length") or 0)
        done = 0
        while True:
            _check_cancel(cancel)
            chunk = response.read(1 << 20)
            if not chunk:
                break
            fh.write(chunk)
            done += len(chunk)
            progress(stage, done, total)
    os.replace(part, dest)
    return done


def _verify(dmg, chunklist, progress, cancel):
    chunks = list(mr.verify_chunklist(chunklist))  # confere a assinatura da Apple
    total = sum(size for size, _ in chunks)
    done = 0
    with open(dmg, "rb") as f:
        for index, (size, digest) in enumerate(chunks, 1):
            _check_cancel(cancel)
            data = f.read(size)
            if len(data) != size or hashlib.sha256(data).digest() != digest:
                raise RecoveryError(_("A imagem baixada está corrompida (pedaço {}). Baixe de novo.").format(index))
            done += size
            progress("verify", done, total)
        if f.read(1) != b"":
            raise RecoveryError(_("A imagem baixada tem dados a mais. Baixe de novo."))


def download(version, parent_dir, progress=lambda stage, done, total: None, cancel=None):
    """Baixa e verifica o Recovery em <parent_dir>/com.apple.recovery.boot.

    progress(stage, done, total) recebe stage = "connect" | "chunklist" | "image" | "verify".
    cancel() deve devolver True para interromper.
    """
    folder = os.path.join(parent_dir, FOLDER_NAME)
    os.makedirs(folder, exist_ok=True)
    if shutil.disk_usage(folder).free < MIN_FREE_BYTES:
        raise RecoveryError(_("Pouco espaço livre: são necessários pelo menos 3 GB na pasta escolhida."))

    dmg = os.path.join(folder, BASENAME + ".dmg")
    chunklist = os.path.join(folder, BASENAME + ".chunklist")
    try:
        progress("connect", 0, 0)
        session = mr.get_session(_Args())
        info = mr.get_image_info(session, bid=version.board_id, mlb=version.mlb, os_type=version.os_type)
        _check_cancel(cancel)
        _download(info[mr.INFO_SIGN_LINK], info[mr.INFO_SIGN_SESS], chunklist, progress, "chunklist", cancel)
        size = _download(info[mr.INFO_IMAGE_LINK], info[mr.INFO_IMAGE_SESS], dmg, progress, "image", cancel)
        _verify(dmg, chunklist, progress, cancel)
    except Cancelled:
        _cleanup(dmg, chunklist)
        raise
    except RecoveryError:
        _cleanup(dmg, chunklist)
        raise
    except SystemExit:
        _cleanup(dmg, chunklist)
        raise RecoveryError(_("Os servidores da Apple recusaram o pedido. Tente de novo mais tarde."))
    except (HTTPError, URLError, TimeoutError, ConnectionError) as err:
        _cleanup(dmg, chunklist)
        raise RecoveryError(_("Falha de conexão com a Apple ({}). Confira a internet e tente de novo.").format(err))
    except (AssertionError, RuntimeError) as err:
        _cleanup(dmg, chunklist)
        raise RecoveryError(_("A assinatura da Apple não confere ({}). O arquivo foi descartado.").format(err or _("chunklist inválido")))

    return RecoveryResult(folder, dmg, chunklist, info.get(mr.INFO_PRODUCT, ""), size)


def _cleanup(*paths):
    for path in paths:
        for p in (path, path + ".part"):
            try:
                os.remove(p)
            except OSError:
                pass


class _Args:
    verbose = False
