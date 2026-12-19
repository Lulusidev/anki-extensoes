"""Painel do Ritmo (Ferramentas → Ritmo: configurações)."""
from aqt import mw
from aqt.qt import (QCheckBox, QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox, QFormLayout, QGridLayout,
                    QGroupBox, QLabel, QLineEdit, QSpinBox, QVBoxLayout)
from aqt.utils import tooltip

NENHUM = "(escolha um baralho)"


def sp(valor, maximo=999, sufixo=""):
    w = QSpinBox()
    w.setRange(0, maximo)
    w.setValue(int(valor))
    w.setSuffix(sufixo)
    return w


class Painel(QDialog):
    def __init__(self, nome, c, tem_speed_focus, aplicar):
        super().__init__(mw)
        self.nome, self.c, self.aplicar = nome, dict(c), aplicar
        self.setWindowTitle("Ritmo ⏱️")
        lay = QVBoxLayout(self)
        self.n = {}

        g = QGroupBox("Segundos até abrir a resposta (Speed Focus)")
        f = QFormLayout(g)
        if not tem_speed_focus:
            aviso = QLabel("⚠️ O <b>Speed Focus Mode</b> não está ativo. Instale pelo código <b>1046608507</b> "
                           "em Ferramentas → Complementos → Obter complementos.")
            aviso.setWordWrap(True)
            f.addRow(aviso)
        self.por_tipo = QCheckBox("Mudar o tempo pelo tipo de card e pelo tamanho do texto")
        self.por_tipo.setChecked(c.get("tempo_por_tipo", True))
        f.addRow(self.por_tipo)
        f.addRow(QLabel("<small>0 = usa o tempo do Speed Focus no preset do baralho.</small>"))
        self.linha(f, "segundos_novo", "Card novo", 120, " s")
        self.linha(f, "segundos_aprendendo", "Card em aprendizado", 120, " s")
        self.linha(f, "segundos_revisao", "Revisão", 120, " s")
        self.linha(f, "palavras_base", "Texto longo: a partir de", 200, " palavras")
        self.extra = QDoubleSpinBox()
        self.extra.setRange(0, 5)
        self.extra.setSingleStep(0.05)
        self.extra.setSuffix(" s por palavra a mais")
        self.extra.setValue(float(c.get("segundos_por_palavra_extra", 0.25)))
        f.addRow("Tempo extra", self.extra)
        self.linha(f, "segundos_max", "Tempo máximo", 300, " s")
        self.linha(f, "alerta_antes", "Alerta toca antes da resposta", 60, " s")
        lay.addWidget(g)

        g = QGroupBox("Freio")
        f = QFormLayout(g)
        self.freio = QCheckBox("Tirar do dia o card que eu erro demais (volta amanhã)")
        self.freio.setChecked(c.get("freio", True))
        f.addRow(self.freio)
        self.linha(f, "freio_again_no_dia", "Erros (Again) no mesmo dia", 20, "")
        self.tag = QLineEdit(c.get("freio_tag", "freio"))
        self.tag.setPlaceholderText("vazio = sem tag")
        f.addRow("Tag na nota", self.tag)
        lay.addWidget(g)

        g = QGroupBox("Cards novos de hoje")
        f = QFormLayout(g)
        self.auto = QCheckBox("Ajustar sozinho todo dia, pelo meu acerto")
        self.auto.setChecked(c.get("novos_auto", False))
        f.addRow(self.auto)
        self.deck = QComboBox()
        self.deck.addItem(NENHUM)
        nomes = sorted(d.name for d in mw.col.decks.all_names_and_ids(include_filtered=False))
        self.deck.addItems(nomes)
        if c.get("novos_deck") in nomes:
            self.deck.setCurrentText(c["novos_deck"])
        f.addRow("Baralho", self.deck)
        grade = QGridLayout()
        grade.addWidget(QLabel("<b>Acerto de 7 dias</b>"), 0, 0)
        grade.addWidget(QLabel("<b>Novos por dia</b>"), 0, 1)
        self.faixas = []
        for i, (a, n) in enumerate(sorted(c["novos_faixas"])):
            wa, wn = sp(a, 100, "% ou mais"), sp(n, 300)
            wa.setEnabled(i > 0)  # a primeira faixa começa sempre em 0
            grade.addWidget(wa, i + 1, 0)
            grade.addWidget(wn, i + 1, 1)
            self.faixas.append((wa, wn))
        f.addRow(grade)
        self.linha(f, "novos_dia_leve", "Dia leve: sobe uma faixa com menos de", 500, " revisões")
        self.linha(f, "novos_teto_dia", "Teto do dia (revisões + novos)", 999, " cards")
        hoje = mw.col.get_config("ritmo_novos") or {}
        if hoje.get("dia") == mw.col.sched.today:
            f.addRow(QLabel(f"<small>Hoje: <b>{hoje['n']} novos</b> ({hoje['motivo']})</small>"))
        lay.addWidget(g)

        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        bb.accepted.connect(self.salvar)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)

    def linha(self, f, chave, rotulo, maximo, sufixo):
        self.n[chave] = sp(self.c.get(chave, 0), maximo, sufixo)
        f.addRow(rotulo, self.n[chave])

    def salvar(self):
        deck = self.deck.currentText()
        if self.auto.isChecked() and deck == NENHUM:
            tooltip("Escolha o baralho dos cards novos.")
            return
        novo = dict(self.c, **{k: w.value() for k, w in self.n.items()})
        novo["freio_again_no_dia"] = max(1, novo["freio_again_no_dia"])
        novo.update(tempo_por_tipo=self.por_tipo.isChecked(), segundos_por_palavra_extra=round(self.extra.value(), 2),
                    freio=self.freio.isChecked(), freio_tag=self.tag.text().strip().replace(" ", "_"),
                    novos_auto=self.auto.isChecked(), novos_deck="" if deck == NENHUM else deck,
                    novos_faixas=sorted([a.value(), n.value()] for a, n in self.faixas))
        mw.addonManager.writeConfig(self.nome, novo)
        self.accept()
        self.aplicar()
        tooltip("Ritmo atualizado ⏱️")


def abrir(nome, c, tem_speed_focus, aplicar):
    if mw.col:
        Painel(nome, c, tem_speed_focus, aplicar).exec()
