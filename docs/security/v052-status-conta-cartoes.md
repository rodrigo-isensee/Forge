---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-status-conta-cartoes
commit: 71429d0dbf31ff59dfea6ead1f538cc4942e8bba
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: a linha da versão no status conta cartões (v052 E900.1191, PR 2019)

**Aprovado, com uma recomendação não explorável.** Lido o diff inteiro da base 6cfa03ff01fefebadf907e0fa4762364c83f52ce até o `commit:`: `bin/forge_estado.py`, a nota, os mutantes declarados e o teste novo. Lidos também, sem mudança no PR, o `bin/forge-contador`, a escolha da raiz dos pedidos e o hook de estado.

- ci: 71429d0dbf31ff59dfea6ead1f538cc4942e8bba verde

afrouxamento real: não. A linha do status só informa: o corte da versão chama o contador por conta própria e não lê o status. Nenhuma recusa, teto ou conferência muda; a unidade passa de PR para cartão por ordem do dono de 30/12.

## Gatilhos
Gatilhos: nenhum da lista fixa; revisto a pedido do brief, porque a saída chega ao hook de estado.

## Achados
- A1 (recomendado) bin/forge_estado.py:208 · não explorável: o quadro que é atalho para fora da raiz é lido, e sem teto de tamanho; a linha das decisões recusa os dois no mesmo arquivo. Só sai um número (reproduzido). Correção: tratar o atalho como quadro ausente.

## Sondas

## O que foi conferido
- **Caminho do quadro:** o nome é fixo (`KANBAN.md`) e vai ao contador como argumento de lista, sem interpretador de comandos. A raiz dada à mão é resolvida e só vale dentro da área de controle ou do repositório (`bin/forge-check:14565`). A exceção é o atalho no próprio arquivo, do A1.
- **Texto do quadro na saída:** não chega. O status usa só a primeira linha do contador, feita da versão, de dois números e da fonte. Sonda com sequência de terminal, inversão de direção e linha que imita `status:` no quadro: a linha saiu normal, sem nada do texto.
- **Falha:** o motivo traz o caminho do quadro e um texto fixo, nunca o conteúdo, cortado em 160 caracteres. Depois passa pela limpeza de controle do `forge-check` e de novo pela do hook (`hooks/estado.py:61`), que ainda corta a linha.
- **O que não é arquivo comum:** pasta, canal nomeado, dispositivo e atalho quebrado caem na conta sem quadro, sem travar.
- **Tamanho:** linha de 4 MB, 1,1 s; quadro de cerca de 28 MB, 4,0 s. O contador tem prazo de 20 s e o hook, de 8 s; passado o prazo, sai a linha de aviso.

## Detalhe dos achados
**A1, severidade informativa, esforço P, dono: `tech-lead`.** Três sondas com atalho para um arquivo de mentira fora da raiz: quadro válido contou os cartões dele, texto qualquer deu 0 e binário deu "não é UTF-8". Em nenhuma saiu conteúdo do arquivo. Quem põe o atalho já escreve na raiz dos pedidos, e o ganho é errar um número informativo, o que ele já consegue ao editar o quadro. O pedido de não seguir atalho para fora, portanto, não está atendido ao pé da letra, mas não há caminho de ataque. A leitura de referência é `bin/forge_dono.py:645`, que recusa o atalho e lê com teto.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodado aqui: `tests/test_forge_status_estado.py` (26 testes, verdes) e dez sondas com quadro de mentira. A suíte e a mutação são as do CI; no head, só o check que espera o parecer está pendente.
