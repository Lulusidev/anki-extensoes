"""Ritmo: tempo do Speed Focus por tipo de card, freio para card repetido e cards novos do dia.

Precisa do Speed Focus Mode (AnkiWeb 1046608507) para a parte do tempo.
Não altera os arquivos do Speed Focus: só troca os segundos que ele lê, card a card.
O freio e os cards novos do dia funcionam sem ele.
"""
import sys

from aqt import gui_hooks, mw
from aqt.qt import QAction, QTimer
from aqt.utils import tooltip

from . import nucleo

SPEED_FOCUS = "1046608507"
_aviso_dado = False


def cfg():
    return mw.addonManager.getConfig(__name__) or {}


def speed_focus_ativo():
    return sys.modules.get(SPEED_FOCUS + ".reviewer") is not None


def ligar_speed_focus():
    global _aviso_dado
    sf = sys.modules.get(SPEED_FOCUS + ".reviewer")
    if sf is None:
        if cfg().get("tempo_por_tipo", True) and not _aviso_dado:
            _aviso_dado = True
            tooltip("Ritmo ⏱️: o Speed Focus Mode não está instalado ou ativo.<br>"
                    "O tempo por tipo de card fica desligado. O freio e os novos do dia funcionam.", period=6000)
        return
    if getattr(sf, "_ritmo", False) or not hasattr(sf, "get_config_dict_for_deck_id"):
        return
    original = sf.get_config_dict_for_deck_id

    def por_card(deck_manager, deck_id):
        preset = original(deck_manager, deck_id)
        try:
            card = mw.reviewer.card
            if not card:
                return preset
            alerta, resp = nucleo.tempos(cfg(), card.type, nucleo.palavras(card.note().fields[0]), preset)
            return dict(preset, autoAlert=alerta, autoAnswer=resp)
        except Exception as e:  # na dúvida, o Speed Focus normal
            print("ritmo:", e)
            return preset

    sf.get_config_dict_for_deck_id = por_card
    sf._ritmo = True


def freio(reviewer, card, ease):
    c = cfg()
    if ease != 1 or not c.get("freio", True):
        return
    n = mw.col.db.scalar("select count() from revlog where cid = ? and ease = 1 and type <= 3 and id > ?",
                         card.id, (mw.col.sched.day_cutoff - 86400) * 1000) or 0
    if n < max(1, int(c.get("freio_again_no_dia", 3))):
        return
    passo = mw.col.undo_status().last_step
    mw.col.sched.bury_cards([card.id], manual=True)
    tag = (c.get("freio_tag") or "").strip()
    if tag:
        mw.col.tags.bulk_add([card.nid], tag)
    mw.col.merge_undo_entries(passo)  # Ctrl+Z desfaz a resposta e o freio juntos
    tooltip(f"🛑 {n} erros hoje. Este card volta amanhã.", period=2500)


def ajustar_novos(forcar=False):
    """Uma vez por dia: define os novos de HOJE do baralho (opção "Só hoje"). O preset não muda."""
    c = cfg()
    if not mw.col or not c.get("novos_auto", False) or not c.get("novos_deck"):
        return
    d = mw.col.decks.by_name(c["novos_deck"])
    hoje = mw.col.sched.today
    feito = mw.col.get_config("ritmo_novos") or {}
    if not d or (feito.get("dia") == hoje and not forcar):
        return
    try:
        ids = mw.col.decks.deck_and_child_ids(d["id"])
        lista = ",".join(str(i) for i in ids)
        corte = mw.col.sched.day_cutoff
        falta = mw.col.db.scalar(f"select count() from cards where did in ({lista}) and queue in (1,2,3) "
                                 "and (queue = 1 or due <= ?)", hoje) or 0
        feitas = mw.col.db.scalar(
            f"select count(distinct r.cid) from revlog r join cards c on c.id = r.cid where c.did in ({lista}) "
            "and r.id > ? and r.type = 1 and (c.queue < 0 or c.due > ?)", (corte - 86400) * 1000, hoje) or 0
        n, motivo = nucleo.novos_do_dia(c, nucleo.acerto(mw.col.db, corte, ids, 0, 7), falta + feitas)
        d["newLimitToday"] = {"limit": n, "today": hoje}
        mw.col.decks.save(d)
        mw.col.set_config("ritmo_novos", {"dia": hoje, "n": n, "motivo": motivo})
    except Exception as e:
        print("ritmo novos:", e)
        return
    if mw.state == "deckBrowser":
        mw.deckBrowser.refresh()


_timer = None


def ao_abrir():
    global _timer
    ligar_speed_focus()
    ajustar_novos()
    if _timer is None:  # o Anki pode ficar aberto de um dia para o outro
        _timer = QTimer(mw)
        _timer.timeout.connect(lambda: mw.state in ("deckBrowser", "overview") and ajustar_novos())
    _timer.start(5 * 60 * 1000)


def abrir_painel():
    from . import painel
    painel.abrir(__name__, cfg(), speed_focus_ativo(), lambda: ajustar_novos(forcar=True))


_acao = QAction("Ritmo: configurações ⏱️", mw)
_acao.triggered.connect(abrir_painel)
mw.form.menuTools.addAction(_acao)
mw.addonManager.setConfigAction(__name__, abrir_painel)
gui_hooks.profile_did_open.append(ao_abrir)
gui_hooks.profile_will_close.append(lambda: _timer and _timer.stop())
gui_hooks.reviewer_did_answer_card.append(freio)
