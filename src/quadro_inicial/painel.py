"""Painel do Quadro (Ferramentas → Quadro da tela inicial)."""
import os
import shutil
import time

from aqt import mw
from aqt.qt import (QCheckBox, QColor, QColorDialog, QComboBox, QDialog, QDialogButtonBox, QFileDialog, QFont,
                    QFontComboBox, QFormLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QPushButton, QSlider,
                    QSpinBox, Qt, QVBoxLayout)
from aqt.utils import tooltip

EXTENSOES = (".jpg", ".jpeg", ".png", ".webp", ".gif")


class BotaoCor(QPushButton):
    """Botão que mostra a cor escolhida. Vazio = cor do tema."""

    def __init__(self, cor, permite_vazio):
        super().__init__()
        self.cor, self.permite_vazio = cor or "", permite_vazio
        self.clicked.connect(self.escolher)
        self.pintar()

    def pintar(self):
        if self.cor:
            self.setText(self.cor)
            self.setStyleSheet(f"background:{self.cor};color:{'#000' if QColor(self.cor).lightness() > 140 else '#fff'}")
        else:
            self.setText("cor do tema")
            self.setStyleSheet("")

    def escolher(self):
        cor = QColorDialog.getColor(QColor(self.cor or "#c9a25e"), self, "Escolha a cor")
        if cor.isValid():
            self.cor = cor.name()
            self.pintar()

    def limpar(self):
        self.cor = ""
        self.pintar()


class Painel(QDialog):
    def __init__(self, nome, c, pasta, aplicar):
        super().__init__(mw)
        self.nome, self.c, self.pasta, self.aplicar = nome, dict(c), pasta, aplicar
        self.imagem = c.get("imagem", "")
        self.setWindowTitle("Quadro da tela inicial")
        self.setMinimumWidth(460)
        lay = QVBoxLayout(self)

        self.ligado = QCheckBox("Mostrar o quadro na tela inicial")
        self.ligado.setChecked(c.get("ligado", True))
        lay.addWidget(self.ligado)

        g = QGroupBox("Textos")
        f = QFormLayout(g)
        self.frase = QLineEdit(c.get("frase", ""))
        self.linha = QLineEdit(c.get("linha", ""))
        self.rodape = QLineEdit(c.get("rodape", ""))
        self.rodape.setPlaceholderText("vazio = sem rodapé")
        f.addRow("Frase (grande)", self.frase)
        f.addRow("Linha (pequena)", self.linha)
        f.addRow("Rodapé", self.rodape)
        lay.addWidget(g)

        g = QGroupBox("Fonte e cores")
        f = QFormLayout(g)
        self.fonte = QFontComboBox()
        if c.get("fonte"):
            self.fonte.setCurrentFont(QFont(c["fonte"]))
        f.addRow("Fonte", self.fonte)
        self.tamanho = QSpinBox()
        self.tamanho.setRange(12, 60)
        self.tamanho.setSuffix(" px")
        self.tamanho.setValue(int(c.get("tamanho_frase", 28)))
        f.addRow("Tamanho da frase", self.tamanho)
        self.cor_frase = BotaoCor(c.get("cor_frase", ""), True)
        tema = QPushButton("limpar")
        tema.setToolTip("Volta para a cor do tema (claro ou escuro)")
        tema.clicked.connect(self.cor_frase.limpar)
        linha_cor = QHBoxLayout()
        linha_cor.addWidget(self.cor_frase, 1)
        linha_cor.addWidget(tema)
        f.addRow("Cor da frase", linha_cor)
        self.cor_destaque = BotaoCor(c.get("cor_destaque", "#c9a25e"), False)
        f.addRow("Cor da linha e do rodapé", self.cor_destaque)
        lay.addWidget(g)

        g = QGroupBox("Imagem")
        f = QFormLayout(g)
        self.rotulo_img = QLabel()
        escolher = QPushButton("Escolher imagem…")
        escolher.clicked.connect(self.escolher_imagem)
        tirar = QPushButton("Sem imagem")
        tirar.clicked.connect(lambda: self.mudar_imagem(""))
        linha_img = QHBoxLayout()
        linha_img.addWidget(self.rotulo_img, 1)
        linha_img.addWidget(escolher)
        linha_img.addWidget(tirar)
        f.addRow(linha_img)
        self.lado = QComboBox()
        self.lado.addItems(["direita", "esquerda"])
        self.lado.setCurrentText(c.get("lado_imagem", "direita"))
        f.addRow("Lado da imagem", self.lado)
        self.foco_x = self.slider(c.get("foco_x", 50))
        self.foco_y = self.slider(c.get("foco_y", 50))
        f.addRow("Parte visível (esquerda → direita)", self.foco_x)
        f.addRow("Parte visível (topo → base)", self.foco_y)
        lay.addWidget(g)
        self.mudar_imagem(self.imagem)

        bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        bb.accepted.connect(self.salvar)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)

    @staticmethod
    def slider(valor):
        s = QSlider(Qt.Orientation.Horizontal)
        s.setRange(0, 100)
        s.setValue(int(valor))
        return s

    def mudar_imagem(self, nome):
        self.imagem = nome
        self.rotulo_img.setText(nome or "<i>nenhuma</i>")
        for w in (self.lado, self.foco_x, self.foco_y):
            w.setEnabled(bool(nome))

    def escolher_imagem(self):
        arq, _ = QFileDialog.getOpenFileName(self, "Escolha a imagem", os.path.expanduser("~"),
                                             "Imagens (*.jpg *.jpeg *.png *.webp *.gif)")
        if not arq:
            return
        ext = os.path.splitext(arq)[1].lower()
        if ext not in EXTENSOES:
            tooltip("Use JPG, PNG, WEBP ou GIF.")
            return
        os.makedirs(self.pasta, exist_ok=True)
        nome = f"quadro-{int(time.time())}{ext}"
        shutil.copyfile(arq, os.path.join(self.pasta, nome))
        self.mudar_imagem(nome)

    def limpar_imagens_velhas(self):
        """Apaga as imagens copiadas antes que não estão mais em uso."""
        for arq in os.listdir(self.pasta) if os.path.isdir(self.pasta) else []:
            if arq.startswith("quadro-") and arq != self.imagem:
                try:
                    os.remove(os.path.join(self.pasta, arq))
                except OSError:
                    pass

    def salvar(self):
        novo = dict(self.c, ligado=self.ligado.isChecked(), frase=self.frase.text().strip(),
                    linha=self.linha.text().strip(), rodape=self.rodape.text().strip(),
                    fonte=self.fonte.currentFont().family(), tamanho_frase=self.tamanho.value(),
                    cor_frase=self.cor_frase.cor, cor_destaque=self.cor_destaque.cor or "#c9a25e",
                    imagem=self.imagem, lado_imagem=self.lado.currentText(),
                    foco_x=self.foco_x.value(), foco_y=self.foco_y.value())
        mw.addonManager.writeConfig(self.nome, novo)
        self.limpar_imagens_velhas()
        self.accept()
        self.aplicar()
        tooltip("Quadro atualizado")


def abrir(nome, c, pasta, aplicar):
    Painel(nome, c, pasta, aplicar).exec()
