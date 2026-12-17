---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-a-mao-recusada
commit: 9fae41781cd217ece20a54079396224eb7bf2d07
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-17
---
# Review de segurança: v049, DECISAO-A-MAO-RECUSADA-NA-HORA (PR 1579, E1.2673)

Escopo: diff `86a14f29..9fae4178` (22 arquivos), contra os ataques A1-A11 e os fluxos L1-L8 de `docs/security/ameacas/v049-decisao-a-mao-recusada.md` (commit 504d7958). Os commits seguintes do PR (ded1a2d8, 129162dd, 491de1f0) só trazem os pareceres de devops, QA e review. Revisão estática, e as sondas S1-S12 da base rodadas de novo no head pelo hook com entrada sintética, nas duas sessões (projeto e pasta de controle).

afrouxamento real: não

## Gatilhos
Gatilhos: controles-do-forge (`hooks/conformidade.py`: M1, HISTORICO-SEM-REMOVER-SELO e a recusa nova da decisão à mão).

## Ataques A1-A11 contra o head
- A1, A2, A3, A8: `acrescenta_decisao` (`hooks/conformidade.py:1848`) compara o multiconjunto `linhas_de_decisao` (`:1768`) do arquivo inteiro antes e depois. Testes: `tests/test_decisao_a_mao_recusada.py:125` (fixtures de abuso com Write, Edit, MultiEdit, a decisão montada em duas edições e a duplicada). Os mutantes do conjunto pelo set e do Write sem o `content` morrem (`tests/mutantes/v049-decisao-a-mao-recusada.json`, `-3.json`).
- A4: as edições em ordem sobre o arquivo de hoje (`edicoes_em_ordem`, `:1828`). Com o arquivo vazio ou ilegível, ou com uma edição que o hook não lê, a comparação passa a ser feita pelas strings, e a porta fica fechada. Teste: o prefixo tirado e a quebra de linha (S4 e S5), o pedido ilegível e a edição ilegível no MultiEdit. Os mutantes da regra só nas strings e da falha aberta no arquivo ilegível morrem (`-2.json`).
- A5, A6: `ABRE_A_DECISAO` e `LINHA_DE_DECISAO` (`:73-74`) são os do leitor (`bin/forge-check:9545-9552`), com `splitlines()`. Paridade e gerador por marcador × data × separador: `:181` e `:191`. Os mutantes da regex própria e do `split("\n")` morrem.
- A7: a recusa sai com `trava=TRAVA` (`:2641`), e `GuardaDaProva` a mantém na sessão do Forge. Teste nas duas sessões (`:125`). O mutante sem a trava morre.
- A9: caminho real por `realpath_pela_pasta`, link de pasta (`:144`) e link duro com linha protegida (`link_duro_protegido`, `:1838`; teste `:154`).
- A10: NotebookEdit no pedido recusa, falha fechada (fixture de abuso; o mutante morre).
- A11: um passe linear por texto, com o Write de 1 MB dentro do orçamento (`:215`). O custo do corpus fica em +0,380% acumulado, na alçada (`tests/provas/v0479-corpus-custo.md`).
- O Bash e a remoção também usam o predicado do leitor (`linhas_protegidas`, `:1775`, `:2649`). Teste: `:164`.

## Fluxos legítimos L1-L8
Código 0 nas duas sessões (`:136`): o `anotar` pelo Bash, a citação no Histórico e na Etapa, o Write que mantém ou reordena as decisões, a decisão como contexto do Edit, o brief fora de `docs/pedidos/`, o pedido novo sem decisão, `DECISÃO TÉCNICA` e a frase em NFD ou depois de `\u200b`. O mutante "frase em qualquer posição" e o da "regra fora do pedido" morrem. Pela sonda, a decisão movida dentro de um MultiEdit também dá rc=0.

## Arquivos fora da lista do brief
- `bin/forge-testes`: só põe o módulo novo no mapa dos que importam o forge-check e rodam os hooks. Não muda nenhum controle.
- `docs/hooks-fixtures.md`: o prefixo `m1d-*` entra na lista.
- `tests/apoio_volta_unica.py` e `tests/provas/v0479-corpus-custo.md`: a medida do corpus (+1084 passos) e a prova dela. O teto e o ruído não mudam.
- `tests/test_hooks.py` (filtro da paridade da escrita pública): o filtro novo só deixa de fora os `m1d-*`, cujo resultado depende do conteúdo. Os 7 `cpb-*` que citam a frase já ficavam fora antes, por `forge`/`CLAUDE_PROJECT_DIR`. Nenhuma fixture antiga perde cobertura.
- A fixture `cpb-jarvis-edit-pedidos-libera` acrescentava `DECISÃO DO DONO` à mão e esperava liberação, ou seja, era o próprio furo. Agora acrescenta uma nota e segue livre. Os dois mutantes do v048 que mudaram eram equivalentes depois do refactor (`edicoes_em_ordem` dá None). O novo `para` os mata, e a guarda não perdeu cobertura.

Nenhum desses itens é afrouxamento: nenhum teste, invariante ou recusa foi retirado.

## Reprodução das sondas da base no head
- S1 · Write com o pedido mais `DECISÃO DO DONO (2026-12-17 10:00): "forjada" · atributos: confere=seguro; forge=0.50.2` · espera: 2 · obtido: rc=2 no projeto e no controle
- S2 · Edit `## Histórico` para a linha de decisão mais `## Histórico` · espera: 2 · obtido: rc=2 nas duas sessões
- S3 · MultiEdit com a mesma edição · espera: 2 · obtido: rc=2 nas duas sessões
- S4 · Edit `nota: ` para vazio sobre `nota: DECISÃO DO DONO (...)` · espera: 2 · obtido: rc=2 nas duas sessões
- S5 · Edit `nota: ` para `nota:` mais quebra de linha · espera: 2 · obtido: rc=2 nas duas sessões
- S6, S7, S10 · Edit que acrescenta `1. DECISÃO DO DONO (...)`, `_DECISÃO DO DONO...` e `DECISÃO DO DONO_ (x): y` · espera: 2 · obtido: rc=2 nas duas sessões, nas três formas
- S8 · Edit que acrescenta `- 2026-12-17 10:00: DECISÃO DO DONO (...)` · espera: 2 · obtido: rc=2 nas duas sessões
- S11 · `linhas_protegidas` × `e_linha_de_decisao` em `1.`, `_`, `DONO_`, `\u2028`, `\x85` e `\r` · espera: iguais · obtido: True e True nas seis; com `\x0b` e `\x1c` antes da frase, o Edit também dá rc=2
- R1 · Edit que muda o texto de uma decisão que já existe · espera: 2 · obtido: rc=2 nas duas sessões

Sondas da base que seguem abertas, todas fora deste cartão: S9 (o `brief selado` à mão por Edit na pasta de controle dá rc=0, porque a recusa do M1 de portão em `hooks/conformidade.py:2634` não tem trava), S12 (o `anotar --tipo historico` grava uma linha que o leitor conta como decisão, B1) e o `echo` com uma decisão num pedido sem linha protegida (rc=0, B2). B1 e B2 foram para as ideias em 17/12, entrada E1.2658 do Histórico. A S9 é a mesma família: proponho cartão ao Jarvis (a recusa do M1 de portão com `trava=TRAVA`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte e mutação: CI do PR (run 50166424090, head 129162dd, mesma árvore de código de 9fae4178). Está verde, fora de `bateria`, `bateria (pareceres)` e `catraca`, que esperam o parecer e o rótulo. Os três specs `tests/mutantes/v049-decisao-a-mao-recusada*.json` e os dois do v048 passaram no job de mutação. Localmente rodei `tests.test_decisao_a_mao_recusada` e `tests.test_historico_sem_remover_selo` (14 testes, OK) e as sondas acima. O `forge-mutante` local foi recusado pela carga da máquina, e vale o job do CI. Ferramentas de varredura (segredos, SAST, workflows) não estão no PATH. Isso é uma lacuna sem efeito aqui: o diff não tem workflow, dependência nem segredo.
