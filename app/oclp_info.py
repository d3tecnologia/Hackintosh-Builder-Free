"""Informações sobre o OpenCore Legacy Patcher (OCLP) mostradas no app.

Atualize este arquivo quando a situação mudar (última revisão: dezembro de 2026).
"""
from app.i18n import _

TAHOE_DARWIN = 25

OFFICIAL_URL = "https://github.com/dortania/OpenCore-Legacy-Patcher/releases"
OFFICIAL_NOTE = _("da Dortania. A última versão é a 2.5.1 de setembro de 2026, ainda sem suporte ao Tahoe.")

OCLP_MOD_URL = "https://github.com/laobamac/OCLP-Mod/releases"
OCLP_MOD_NOTE = (_("feito por laobamac (chinês), é o fork mais popular, com cerca de 670 estrelas. Foi arquivado "
                 "em junho de 2026 e não recebe mais atualizações. Desligue o \"SimpleHacAPI\" nas "
                 "configurações dele, porque os servidores do projeto estão sendo desativados."))

# Busca no GitHub ordenada por estrelas: não fica desatualizada como um link fixo.
SEARCH_TAHOE_URL = "https://github.com/search?q=OCLP+Tahoe&type=repositories&s=stars&o=desc"
SEARCH_OCLP_URL = "https://github.com/search?q=OpenCore-Legacy-Patcher&type=repositories&s=stars&o=desc"


def tahoe_html():
    return (
        _("<b>O macOS Tahoe está liberado, mesmo precisando do OCLP.</b><br>"
        "O OCLP oficial ainda não aplica os patches no Tahoe, então você vai precisar de uma "
        "versão feita pela comunidade (as mais usadas são chinesas). Elas não são oficiais: use por sua conta e risco.<br><br>"
        "<b>Onde baixar:</b><br>"
        "• <a href='{search}'>Busca no GitHub por \"OCLP Tahoe\", das mais estreladas para as menos</a><br>"
        "• <a href='{mod}'>OCLP-Mod</a>: {mod_note}<br>"
        "• <a href='{official}'>OCLP oficial</a>: {official_note}<br><br>"
        "<b>Antes de baixar, confira:</b> o número de estrelas, a data do último commit e se o projeto "
        "publica releases com notas de versão. Baixe só da página de Releases do próprio projeto, "
        "nunca de links em vídeos ou grupos.")
    ).format(search=SEARCH_TAHOE_URL, mod=OCLP_MOD_URL, mod_note=OCLP_MOD_NOTE,
             official=OFFICIAL_URL, official_note=OFFICIAL_NOTE)
