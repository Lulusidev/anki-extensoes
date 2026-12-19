# Extensões do Anki

Duas extensões para o [Anki](https://apps.ankiweb.net/), em português.

| Extensão | Código no AnkiWeb | Página |
|---|---|---|
| **Quadro da tela inicial** | `1567287736` | [ankiweb.net/shared/info/1567287736](https://ankiweb.net/shared/info/1567287736) |
| **Ritmo ⏱️** | `1371545838` | [ankiweb.net/shared/info/1371545838](https://ankiweb.net/shared/info/1371545838) |

**Instalar:** no Anki, *Ferramentas → Complementos → Obter complementos* e cole o código.
Outra forma: baixe o arquivo `.ankiaddon` da pasta [`dist/`](dist) e dê dois cliques nele.

---

## Quadro da tela inicial

Uma imagem, uma frase grande, uma linha pequena e um rodapé em cima da lista de baralhos.
A imagem se funde com o fundo do Anki, no tema claro e no escuro.

![Tela inicial no tema escuro](prints/tela-inicial.png)
![Tela inicial no tema claro](prints/tela-inicial-claro.png)

Tudo muda em *Ferramentas → Quadro da tela inicial…*: textos, fonte, tamanho, cores, imagem, lado da imagem e a parte que aparece.

![Painel do Quadro](prints/painel-quadro.png)

*Imagem do exemplo: A Noite Estrelada, Vincent van Gogh (1889), domínio público, via Wikimedia Commons. A extensão não vem com imagem: cada pessoa escolhe a sua.*

---

## Ritmo ⏱️

Três ajudas para o ritmo de estudo:

1. **Tempo por tipo de card.** Precisa do [Speed Focus Mode](https://ankiweb.net/shared/info/1046608507). Card novo, card em aprendizado e revisão têm tempos diferentes até a resposta abrir. Texto longo ganha segundos extras, até um teto.
2. **Freio.** No 3º *Again* do mesmo dia, o card sai da fila e volta amanhã. A nota ganha uma tag. *Ctrl+Z* desfaz os dois juntos.
3. **Cards novos do dia** (começa desligado). Uma vez por dia, define os novos de hoje pelo seu acerto dos últimos 7 dias. Usa o limite "Só hoje": o preset não muda.

![Painel do Ritmo](prints/painel-ritmo.png)

---

## Problemas e sugestões

Abra uma [issue](../../issues) neste repositório.

## Para quem quer mexer no código

- `src/`: o código de cada extensão.
- `./empacotar.sh`: gera os arquivos `.ankiaddon` em `dist/`.
