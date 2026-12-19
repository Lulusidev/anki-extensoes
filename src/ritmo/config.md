**Ritmo ⏱️**: o jeito mais fácil de mudar tudo é **Ferramentas → Ritmo: configurações ⏱️**

**Tempo (precisa do Speed Focus Mode, código 1046608507)**
- `tempo_por_tipo`: liga o tempo por tipo de card.
- `segundos_novo`, `segundos_aprendendo`, `segundos_revisao`: segundos até abrir a resposta. `0` = usa o tempo do Speed Focus no preset do baralho.
- `palavras_base` e `segundos_por_palavra_extra`: card com mais palavras que a base ganha tempo extra. `0` segundos desliga.
- `segundos_max`: teto do tempo.
- `alerta_antes`: o alerta do Speed Focus toca N segundos antes de abrir a resposta.
- O Speed Focus precisa estar ligado no preset do baralho. Se o tempo do preset for 0, o Ritmo não muda nada.

**Freio**
- `freio`: no N-ésimo Again do dia (`freio_again_no_dia`), o card sai da fila até amanhã.
- `freio_tag`: tag que a nota ganha. Vazio = sem tag. Ctrl+Z desfaz a resposta e o freio juntos.

**Cards novos do dia** (desligado no começo)
- `novos_auto`: uma vez por dia, define os cards novos de hoje do baralho `novos_deck`. Usa o limite "Só hoje": o preset não muda.
- `novos_faixas`: `[acerto mínimo %, novos]`. O acerto é o dos últimos 7 dias. Com menos de 20 respostas, vale a 1ª faixa.
- `novos_dia_leve`: com menos revisões que isso, sobe uma faixa.
- `novos_teto_dia`: revisões + novos não passam disso.
