---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-escape-registrado
commit: fb4453db9fe2d0723110baba12857d0bf1ad8d46
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052, a rodada de mutação diz a variável que trocou a medida (E900.1519, PR 2059)

1.ª rodada, o diff inteiro: `c88adacf8cd3d972a990409d9a16cc3e162d7b34..fb4453db9fe2d0723110baba12857d0bf1ad8d46`.

## Parecer
**Aprovado**, sem achados. O PR faz o que a etapa pede e só isso: uma linha de aviso, sem mexer em quem roda nem em quem é recusado.

afrouxamento real: não. O diff só acrescenta uma linha de texto; nenhuma recusa, medida, teto, asserção ou guarda saiu ou mudou. A catraca pede o rótulo só porque `bin/forge-mutante` é arquivo de controle.

- ci: fb4453db9fe2d0723110baba12857d0bf1ad8d46 verde

Run 53036166429: as 10 partes da suíte, a instalação e a mutação da spec do diff verdes. Seguem pendentes só os status que esperam o parecer e o rótulo.

### O que a etapa pede

| Pergunta | Resposta | Como foi conferido |
|---|---|---|
| Com a variável, a saída e o log dizem o nome? | Sim, cada uma das três sozinha e as três juntas, numa linha só | Teste novo rodado aqui e sonda com `--log` |
| Sem elas, ou vazias, nada muda? | Sim: a linha só sai com a lista não vazia | Leitura e teste novo |
| Alguma passa a ser recusada? | Não: o aviso não altera o fluxo nem o código de saída | Leitura do `main`; as rodadas com as variáveis deram rc 0 |
| A linha na lista fixa de `tests/test_testes_tocados.py` é só o nome do módulo? | Sim: a comparação por palavra mostra só `"test_mutante_escape_registrado",` | `git diff --word-diff` |
| O aviso quebra quem lê a saída? | Não nos leitores conferidos, abaixo | Leitura e sondas |

### Quem lê a saída
- `forge-check entrega --mutantes`: a função que confere o log (`motivo_da_prova`) aceitou um log real com o aviso. O `head=` segue na 1.ª linha e o `rc=` na última.
- `scripts/placar-mutacao.py`: a contagem de uma saída com o aviso deu 1 morto e zero no resto. A causa da recusa ele lê do stderr, e o aviso sai no stdout.
- `scripts/anotar-motivo.py`: na falha com linha de motivo conhecida, o aviso não entra. Sem ela, ele pode aparecer entre as 8 últimas linhas da anotação, o que só informa; os workflows do repositório não definem essas variáveis.
- Um valor com quebra de linha que imitava `rc=0` e outra linha de pedido não chegou ao log: só o nome sai.

### Limites do aviso, sem ajuste a pedir
- A rodada recusada pelo teto mostra o aviso na saída, mas não grava log. Já era assim: a recusa vem antes de o log ser aberto.
- O aviso sai com a variável definida, mesmo que a vez seja concedida e a medida não chegue a ser usada. É o que a etapa pede, e o hook dos agentes também registra pela mera presença.

### O que foi conferido
- `tests.test_mutante_escape_registrado` e a classe `MapaCobreOQueOsTestesLeem`: 10 testes verdes aqui.
- `forge-mutante --cobertura`: as 2 condições novas têm mutante declarado; `--conferir`: os trechos da spec estão no lugar. A morte dos 5 mutantes é provada pelo check de mutação do CI no mesmo head, não refeita aqui.
- As sondas usaram repositório descartável, medida simulada e registro de máquina privado, pela fixture do teste novo.
- Tamanho: 12 linhas no arquivo de produção, um comportamento. O texto de ajuda e o fragmento do changelog acompanham a mudança.
- Neutralidade: nada de projeto específico no diff.
