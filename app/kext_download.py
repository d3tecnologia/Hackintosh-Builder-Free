"""Baixa kexts das fontes do catálogo e confere cada arquivo.

Como cada arquivo é conferido:
- Releases do GitHub: SHA-256 que o próprio GitHub publica para o arquivo.
- Releases antigos sem esse hash: SHA-256 fixado neste arquivo (PINNED_SHA256).
- Payloads do OCLP: hash git do arquivo, informado pela API do GitHub.
- Links diretos: sem hash publicado; o app só anota o SHA-256 baixado.
"""

import hashlib
import json
import os
import re
import shutil
import ssl
import sys
import tempfile
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from app import APP_NAME, APP_VERSION
from app import kext_sources
from app.i18n import _

try:
    import certifi
    _SSL = ssl.create_default_context(cafile=certifi.where())
except ImportError:  # pragma: no cover
    _SSL = ssl.create_default_context()

API = "https://api.github.com"
TIMEOUT = 60

# Releases que o GitHub publicou antes de existir o hash automático.
# Calculados em 12/12/2026 a partir dos Releases oficiais.
# Links diretos sem release oficial: hash do arquivo conferido à mão.
PINNED_URL_SHA256 = {
    "https://github.com/lzhoang2801/lzhoang2801.github.io/raw/main/public/extra-files/RealtekRTL8100-v2.0.1.zip":
        "7fa6624e771ae08fd60db52338b2374226d983e43433c7ec4d8e48375f96aeb8",
}

PINNED_SHA256 = {
    # usbdump 0.2 (USBToolBox) não publica hash: conferido à mão.
    "USBToolBox/usbdump/0.2": {
        "usbdump-Release-x64.exe": "f2c6e6a6190c295ec048504e2ef1061d4ebaab548dfa6cbd75d1fdf54db93e72",
    },
    "OpenIntelWireless/itlwm/v2.3.0": {
        "AirportItlwm_v2.3.0_stable_BigSur.kext.zip": "0d89fe4f515023a81cea16bbc3540d2ceb2d0dc312cc6f1050038e47fea31fdc",
        "AirportItlwm_v2.3.0_stable_Catalina.kext.zip": "68ce60fa7c1f625ba3d07e8ad1b36798e6fffe076f7d0cd021db39b09367d7fb",
        "AirportItlwm_v2.3.0_stable_HighSierra.kext.zip": "2d30b4ae53a99716f532af81f5a5d54ad5259e9f11933607bb8e6379289cafcd",
        "AirportItlwm_v2.3.0_stable_Mojave.kext.zip": "7abdcfce6052665173635bc895d51eebebc21093c32c7d0099725c7c60497634",
        "AirportItlwm_v2.3.0_stable_Monterey.kext.zip": "da4a7468bb92fbe873513e0cd0d037d367f65051339d73b726d4c40b6167f923",
        "AirportItlwm_v2.3.0_stable_Sonoma14.0.kext.zip": "d795fc5844e9126f4327c4be5ceae9297ebf8a0977377a28c4a24346643609bb",
        "AirportItlwm_v2.3.0_stable_Sonoma14.4.kext.zip": "7ef12a8037eb9bc795828c348f4fa0728b8ade57aa0984b037816ef91c2d5119",
        "AirportItlwm_v2.3.0_stable_Ventura.kext.zip": "7ea19307ef9ae08991d911e6f1de59e682444e21dbcd6342b5e0a037f19c860e",
        "itlwm_v2.3.0_stable.kext.zip": "31ed2e5b4bca92645bfab0a397a1f50212c72a04ea15591c061fe74233e4f82b",
    },
    "OpenIntelWireless/IntelBluetoothFirmware/v2.4.0": {
        "IntelBluetooth-v2.4.0.zip": "78418daa11f620012fc53ba68cbd643c2642a45f2f96c594fd01aaf2bc68fe2b",
    },
    "Mieze/RTL8111_driver_for_OS_X/2.4.2": {
        "RealtekRTL8111-V2.4.2.zip": "fa2a6a8435b4f7211fb503e30a2966017cf050c09e839a13e79c4a8a9cd2a8ba",
    },
    "acidanthera/BrightnessKeys/1.0.3": {
        "BrightnessKeys-1.0.3-RELEASE.zip": "c9a80f6275e39c18886087a70ba0fe615ce45f83b7afa254b74335f7a92b8544",
    },
    "acidanthera/IntelMausi/1.0.8": {
        "IntelMausi-1.0.8-RELEASE.zip": "cc02ea7e972ead536a51e5f6725e79f121026dbf36a766e97044ef2483fd29bc",
    },
}

# Nome do arquivo da AirportItlwm oficial para cada versão do macOS (Darwin).
AIRPORTITLWM_SUFFIX = {
    17: "HighSierra", 18: "Mojave", 19: "Catalina", 20: "BigSur",
    21: "Monterey", 22: "Ventura", 23: "Sonoma14.4",
}

# Como o arquivo foi conferido
VERIFIED_GITHUB = "github"     # hash publicado pelo GitHub
VERIFIED_PINNED = "fixado"     # hash fixado no app
VERIFIED_GIT = "git"           # hash git do repositório
NOT_VERIFIED = None


class KextDownloadError(Exception):
    pass


@dataclass
class Downloaded:
    name: str
    path: str        # .zip baixado
    sha256: str
    verified: str    # um dos VERIFIED_*, ou None
    version: str
    url: str


def cache_dir():
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Caches"
    else:
        base = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache"))
    path = base / APP_NAME / "kexts"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _request(url, accept=None):
    headers = {"User-Agent": "{}/{}".format(APP_NAME.replace(" ", "-"), APP_VERSION)}
    if accept:
        headers["Accept"] = accept
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith(API):
        headers["Authorization"] = "Bearer " + token
    return urllib.request.Request(url, headers=headers)


_JSON_TTL = 3600  # segundos: evita gastar o limite de 60 consultas por hora


def _get_json(url):
    cache = cache_dir() / "api" / (hashlib.sha256(url.encode()).hexdigest()[:24] + ".json")
    try:
        if time.time() - cache.stat().st_mtime < _JSON_TTL:
            return json.loads(cache.read_text("utf-8"))
    except (OSError, ValueError):
        pass
    data = _get_json_live(url)
    try:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(data), "utf-8")
    except OSError:
        pass
    return data


def _get_json_live(url):
    try:
        with urllib.request.urlopen(_request(url, "application/vnd.github+json"), timeout=TIMEOUT, context=_SSL) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 403 and e.headers.get("X-RateLimit-Remaining") == "0":
            raise KextDownloadError(
                _("O GitHub limitou as consultas deste computador (60 por hora). "
                "Espere alguns minutos e tente de novo.")) from e
        if e.code == 404:
            raise KextDownloadError(_("Não encontrei {} no GitHub.").format(url.replace(API + "/repos/", ""))) from e
        raise KextDownloadError(_("O GitHub respondeu com erro {}.").format(e.code)) from e
    except (urllib.error.URLError, OSError) as e:
        raise KextDownloadError(_("Sem conexão com o GitHub ({}).").format(getattr(e, "reason", e))) from e


def _download(url, dest, cancel=None):
    """Baixa para dest e devolve o SHA-256."""
    sha = hashlib.sha256()
    part = dest + ".part"
    try:
        with urllib.request.urlopen(_request(url), timeout=TIMEOUT, context=_SSL) as r, open(part, "wb") as f:
            while True:
                if cancel and cancel():
                    raise KextDownloadError(_("Download cancelado."))
                chunk = r.read(1 << 16)
                if not chunk:
                    break
                sha.update(chunk)
                f.write(chunk)
    except (urllib.error.URLError, OSError) as e:
        if os.path.exists(part):
            os.remove(part)
        if isinstance(e, urllib.error.HTTPError) and e.code in (404, 410):
            raise KextDownloadError(_("O arquivo não existe mais nesse endereço: ") + url) from e
        raise KextDownloadError(_("Falha ao baixar {} ({}).").format(url, getattr(e, "reason", e))) from e
    except BaseException:
        if os.path.exists(part):
            os.remove(part)
        raise
    os.replace(part, dest)
    return sha.hexdigest()


def _git_blob_sha1(path):
    size = os.path.getsize(path)
    h = hashlib.sha1("blob {}\0".format(size).encode())
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def pick_asset(assets, source, darwin=None, name=None):
    """Escolhe o arquivo certo dentro de um Release."""
    pattern = source.asset or ""
    candidates = [a for a in assets if (pattern or a["name"].lower().endswith(".zip"))
                  and "debug" not in a["name"].lower()
                  and "dsym" not in a["name"].lower()]
    if pattern:
        candidates = [a for a in candidates if re.search(pattern, a["name"], re.IGNORECASE)]
    if name == "AirportItlwm" and source.owner == "OpenIntelWireless":
        suffix = AIRPORTITLWM_SUFFIX.get(darwin)
        if not suffix:
            raise KextDownloadError(
                _("A AirportItlwm oficial não tem versão para este macOS. Use a itlwm."))
        candidates = [a for a in candidates if a["name"].endswith("_{}.kext.zip".format(suffix))]
    if not candidates:
        raise KextDownloadError(_("Não achei o arquivo de {} no Release de {}/{}.").format(
            name or pattern, source.owner, source.repo))
    release = [a for a in candidates if "release" in a["name"].lower()]
    return (release or candidates)[0]


def fetch(name, source, darwin=None, cancel=None):
    """Baixa uma kext (ou o OpenCore) da fonte do catálogo para o cache."""
    if source is None:
        raise KextDownloadError(_("{} não está no catálogo de fontes.").format(name))
    folder = cache_dir()

    if source.kind == "release":
        path = "releases/tags/" + source.tag if source.tag else "releases/latest"
        release = _get_json("{}/repos/{}/{}/{}".format(API, source.owner, source.repo, path))
        asset = pick_asset(release.get("assets", []), source, darwin, name)
        expected = (asset.get("digest") or "").removeprefix("sha256:") or None
        verified = VERIFIED_GITHUB if expected else NOT_VERIFIED
        if not expected:
            key = "{}/{}/{}".format(source.owner, source.repo, release.get("tag_name"))
            expected = PINNED_SHA256.get(key, {}).get(asset["name"])
            verified = VERIFIED_PINNED if expected else NOT_VERIFIED
        dest = os.path.join(folder, asset["name"])
        if expected and os.path.exists(dest) and _sha256_file(dest) == expected:
            return Downloaded(name, dest, expected, verified, release.get("tag_name"), asset["browser_download_url"])
        got = _download(asset["browser_download_url"], dest, cancel)
        if expected and got != expected:
            os.remove(dest)
            raise KextDownloadError(
                _("O arquivo de {} não bate com o hash oficial. Ele foi apagado por segurança.").format(name))
        return Downloaded(name, dest, got, verified, release.get("tag_name"), asset["browser_download_url"])

    if source.kind == "repo_file":
        meta = _get_json("{}/repos/{}/{}/contents/{}?ref={}".format(
            API, source.owner, source.repo, source.path, source.ref))
        dest = os.path.join(folder, os.path.basename(source.path))
        got = _download(meta["download_url"], dest, cancel)
        if _git_blob_sha1(dest) != meta.get("sha"):
            os.remove(dest)
            raise KextDownloadError(
                _("O arquivo de {} não bate com o do repositório da Dortania. Ele foi apagado por segurança.").format(name))
        version = re.search(r"-v(\d+(?:\.\d+)*)", source.path)
        return Downloaded(name, dest, got, VERIFIED_GIT, version.group(1) if version else source.ref,
                          meta["download_url"])

    # Link direto: só é conferido quando temos o hash fixado.
    dest = os.path.join(folder, "{}-{}".format(name, os.path.basename(source.url.split("?")[0])))
    expected = PINNED_URL_SHA256.get(source.url)
    if expected and os.path.exists(dest) and _sha256_file(dest) == expected:
        return Downloaded(name, dest, expected, VERIFIED_PINNED, "", source.url)
    got = _download(source.url, dest, cancel)
    if expected and got != expected:
        os.remove(dest)
        raise KextDownloadError(_("O arquivo da {} não bate com o hash conferido. Por segurança ele foi "
                            "apagado.").format(name))
    return Downloaded(name, dest, got, VERIFIED_PINNED if expected else NOT_VERIFIED, "", source.url)


def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def extract(downloaded, dest_dir):
    """Descompacta e devolve {nome_do_kext: caminho} encontrados no zip."""
    tmp = tempfile.mkdtemp(prefix="kext-", dir=dest_dir)
    shutil.unpack_archive(downloaded.path, tmp, "zip")
    for root, _dirs, files in os.walk(tmp):  # zips dentro do zip
        for f in files:
            if f.lower().endswith(".zip"):
                inner = os.path.join(root, f)
                shutil.unpack_archive(inner, os.path.splitext(inner)[0], "zip")
                os.remove(inner)
    found = {}
    for root, dirs, _files in os.walk(tmp):
        for d in list(dirs):
            if d.endswith(".kext"):
                found.setdefault(d[:-5], os.path.join(root, d))
                dirs.remove(d)  # não entra em plugins internos
    return found
