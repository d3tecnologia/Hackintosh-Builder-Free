"""Idiomas do app: português e inglês.

O texto em português é a própria chave da tradução: no código fica
`_("Voltar")` e, com o app em inglês, aparece "Back" (veja i18n_en.py).
Texto sem tradução aparece em português, e o teste de traduções aponta.

O idioma é escolhido quando o app abre (preferência salva, senão o idioma do
Windows). Trocar o idioma reabre o app, porque vários textos são montados
uma vez só, quando os módulos carregam.
"""

import json
import locale
import os
import sys
from pathlib import Path

PT, EN = "pt", "en"
LANGUAGES = {PT: "Português", EN: "English"}
APP_FOLDER = "Hackintosh Builder Free"


def settings_dir():
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Caches"
    else:
        base = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache"))
    return base / APP_FOLDER


def _settings_file():
    return settings_dir() / "settings.json"


def _load_settings():
    try:
        return json.loads(_settings_file().read_text("utf-8"))
    except (OSError, ValueError):
        return {}


def system_language():
    """Português se o sistema estiver em português; inglês nos outros casos."""
    if sys.platform == "win32":
        try:
            import ctypes
            langid = ctypes.windll.kernel32.GetUserDefaultUILanguage()
            return PT if langid & 0x3FF == 0x16 else EN  # 0x16 = LANG_PORTUGUESE
        except (AttributeError, OSError):
            pass
    names = [os.environ.get(k, "") for k in ("LC_ALL", "LC_MESSAGES", "LANG")]
    try:
        names.append(locale.getlocale()[0] or "")
    except ValueError:
        pass
    return PT if any(n.lower().startswith("pt") for n in names if n) else EN


def _initial_language():
    forced = os.environ.get("HBF_LANG", "").lower()[:2]
    if forced in LANGUAGES:
        return forced
    saved = _load_settings().get("language")
    if saved in LANGUAGES:
        return saved
    return system_language()


_current = _initial_language()


def language():
    return _current


def save_language(code):
    """Guarda a escolha para a próxima vez que o app abrir."""
    if code not in LANGUAGES:
        raise ValueError(code)
    data = _load_settings()
    data["language"] = code
    path = _settings_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), "utf-8")


def _(text):
    """Texto no idioma do app."""
    if _current == PT:
        return text
    from app.i18n_en import EN as table
    return table.get(text, text)


def plural(n, one, many):
    """Escolhe a forma certa e já traduz: plural(2, "{} vaga", "{} vagas")."""
    return _(one if n == 1 else many).format(n)


def number(value, decimals=0):
    """Número com a separação de milhar e de decimal do idioma (1.234,5 ou 1,234.5)."""
    text = "{:,.{}f}".format(value, decimals)
    if _current == PT:
        text = text.replace(",", "\0").replace(".", ",").replace("\0", ".")
    return text
