"""Contas do Ritmo. Sem import do Anki (testável fora dele)."""
import html
import re


def tipo_do_card(ctype):
    """card.type: 0 novo, 1 aprendendo, 2 revisão, 3 reaprendendo."""
    return {0: "novo", 2: "revisao"}.get(ctype, "aprendendo")


def palavras(campo):
    """Palavras do 1º campo da nota (o texto do card, sem o resto do template)."""
    campo = re.sub(r"(?s)\{\{c\d+::(.*?)(::[^}]*)?\}\}", r"\1", campo)
    return len(html.unescape(re.sub(r"<[^>]+>", " ", campo)).split())


def tempos(c, ctype, n_palavras, preset):
    """(alerta, resposta) em segundos. Respeita o Speed Focus desligado no preset (autoAnswer 0)."""
    base_preset = preset.get("autoAnswer", 0)
    if not base_preset or not c.get("tempo_por_tipo", True):
        return preset.get("autoAlert", 0), base_preset
    base = float(c.get("segundos_" + tipo_do_card(ctype), 0) or 0) or base_preset
    extra = max(0, n_palavras - c.get("palavras_base", 12)) * c.get("segundos_por_palavra_extra", 0)
    resp = round(min(base + extra, max(c.get("segundos_max", 25), base)), 1)
    alerta = round(max(1, resp - c.get("alerta_antes", 2)), 1) if preset.get("autoAlert", 0) else 0
    return alerta, resp


def novos_do_dia(c, acerto, revisoes):
    """(novos, motivo). A faixa vem do acerto de 7 dias; dia leve sobe uma faixa; o teto do dia corta o resto."""
    faixas = sorted([int(a), int(n)] for a, n in c["novos_faixas"])
    k = 0 if acerto is None else max((i for i, (a, _) in enumerate(faixas) if acerto >= a), default=0)
    motivo = [f"acerto {acerto}%" if acerto is not None else "poucos dados de acerto"]
    if revisoes < c.get("novos_dia_leve", 30) and k + 1 < len(faixas):
        k += 1
        motivo.append("dia leve")
    n = faixas[k][1]
    vaga = max(0, c.get("novos_teto_dia", 100) - revisoes)
    if vaga < n:
        n = vaga
        motivo.append("teto do dia")
    return n, " · ".join(motivo)


def _ids(dids):
    return ",".join(str(int(d)) for d in dids)


def acerto(db, cutoff, dids, de, ate):
    """% de acerto na 1ª resposta do dia, só em cards já vistos antes. Dias atrás: de <= d < ate. None se n < 20."""
    ini, fim = (cutoff - ate * 86400) * 1000, (cutoff - de * 86400) * 1000
    rows = db.all(
        f"""select r.ease from revlog r join (
              select min(r.id) as id from revlog r join cards c on c.id = r.cid
              where (c.did in ({_ids(dids)}) or c.odid in ({_ids(dids)}))
                and r.ease > 0 and r.type in (0,1,2,3) and r.id > ? and r.id <= ?
              group by r.cid, (? - r.id/1000 - 1) / 86400) p on p.id = r.id
            where exists (select 1 from revlog a where a.cid = r.cid and a.id < r.id and a.ease > 0)""", ini, fim, cutoff)
    return round(100 * sum(e > 1 for (e,) in rows) / len(rows)) if len(rows) >= 20 else None
