"""Quadro da tela inicial: uma imagem, uma frase e uma linha em cima dos baralhos, e uma frase no rodapé.

Ocupa espaço próprio na tela dos baralhos: nunca fica atrás de nada.
Tudo é configurável em Ferramentas → Quadro da tela inicial.
"""
import html
import os
import re
from urllib.parse import quote

from aqt import gui_hooks, mw
from aqt.deckbrowser import DeckBrowser
from aqt.qt import QAction

PASTA = mw.addonManager.addonFromModule(__name__)
AQUI = os.path.dirname(__file__)
IMAGENS = os.path.join(AQUI, "user_files")
mw.addonManager.setWebExports(__name__, r"user_files/.*\.(jpg|jpeg|png|webp|gif)")


def cfg():
    return mw.addonManager.getConfig(__name__) or {}


def fonte_css(nome):
    """Nome de fonte seguro para o CSS, com alternativas."""
    nome = re.sub(r"[\"'<>;{}\\]", "", nome or "").strip()
    return (f'"{nome}",' if nome else "") + 'Georgia,"Times New Roman",serif'


def cor_css(valor, padrao):
    valor = (valor or "").strip()
    return valor if re.fullmatch(r"#[0-9a-fA-F]{3,8}", valor) else padrao


def montar_css(c):
    fonte = fonte_css(c.get("fonte", ""))
    destaque = cor_css(c.get("cor_destaque"), "#c9a25e")
    cor_frase = cor_css(c.get("cor_frase"), "inherit")
    t = max(12, min(60, int(c.get("tamanho_frase", 28) or 28)))
    esquerda = c.get("lado_imagem", "direita") == "esquerda"
    # A imagem dissolve no fundo do Anki pelos quatro lados (mask): serve para o tema claro e o escuro.
    lado_img = "left:0" if esquerda else "right:0"
    gradiente = "270deg" if esquerda else "90deg"
    return f"""<style>
.qd{{position:relative;width:min(94vw,638px);min-height:clamp(150px,25vh,290px);margin:0 auto 14px;display:flex;align-items:center;
 justify-content:{'flex-end' if esquerda else 'flex-start'};text-align:left}}
.qd.sem{{min-height:0;justify-content:center;text-align:center;padding:18px 0 6px}}
.qd i{{position:absolute;top:0;bottom:0;{lado_img};width:62%;background-size:cover;
 -webkit-mask-image:linear-gradient({gradiente},transparent 4%,#000 46%,#000 88%,transparent),linear-gradient(transparent,#000 14%,#000 80%,transparent);
 -webkit-mask-composite:source-in;mask-composite:intersect}}
.qd div{{position:relative;width:47%}}
.qd.sem div{{width:100%}}
.qd b{{display:block;font:500 {t}px/1.13 {fonte};color:{cor_frase};letter-spacing:-.005em;text-wrap:balance}}
.qd span{{display:block;margin-top:12px;font:italic 400 {round(t * 0.7)}px/1.25 {fonte};color:{destaque};text-wrap:balance}}
.qd-r{{display:flex;align-items:center;justify-content:center;gap:14px;width:min(94vw,638px);margin:26px auto 10px;
 font:500 18px/1.2 {fonte};letter-spacing:.02em;color:{destaque}}}
.qd-r::before,.qd-r::after{{content:"";flex:0 1 70px;height:1px;background:currentColor;opacity:.35}}
@media(max-width:560px){{.qd b{{font-size:{round(t * 0.72)}px}}.qd span{{font-size:{round(t * 0.54)}px;margin-top:8px}}}}
</style>"""


def url_imagem(nome):
    caminho = os.path.join(IMAGENS, nome or "")
    if not nome or not os.path.isfile(caminho):
        return ""
    versao = int(os.path.getmtime(caminho))  # imagem nova com o mesmo nome não fica presa no cache
    return f"/_addons/{PASTA}/user_files/{quote(nome)}?v={versao}"


def quadro(web_content, context):
    if not isinstance(context, DeckBrowser):
        return
    c = cfg()
    if not c.get("ligado", True):
        return
    img = url_imagem(c.get("imagem", ""))
    frase, linha = c.get("frase", ""), c.get("linha", "")
    web_content.head += montar_css(c)
    topo = ""
    if img or frase or linha:
        foco = f"{int(c.get('foco_x', 50))}% {int(c.get('foco_y', 50))}%"
        fundo = f'<i style="background-image:url(\'{img}\');background-position:{foco}"></i>' if img else ""
        textos = f"<div><b>{html.escape(frase)}</b>" + (f"<span>{html.escape(linha)}</span>" if linha else "") + "</div>"
        topo = f'<div class="qd{"" if img else " sem"}">{fundo}{textos}</div>'
    web_content.body = topo + web_content.body
    if c.get("rodape"):
        web_content.body += f'<div class="qd-r">{html.escape(c["rodape"])}</div>'


def atualizar_tela():
    if mw.state == "deckBrowser":
        mw.deckBrowser.refresh()


def abrir_painel():
    from . import painel
    painel.abrir(__name__, cfg(), IMAGENS, atualizar_tela)


_acao = QAction("Quadro da tela inicial…", mw)
_acao.triggered.connect(abrir_painel)
mw.form.menuTools.addAction(_acao)
mw.addonManager.setConfigAction(__name__, abrir_painel)
gui_hooks.webview_will_set_content.append(quadro)
