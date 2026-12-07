---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selar-premissa-caixa
commit: 157eed309c1a962fd60cb1d1a73b3c31f0eb3221
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (E1.835 e revalidação E1.856, PR 1295, pergunta aberta casa a etapa sem caixa e só avisa com afrouxa-regra no literal)

## Revalidação por delta (volta 1, `157eed30`, E1.856)
Veredito sobre `157eed30`: **aprovado**. Os achados A1 e A2 da rodada 1 estão fechados.

- **Delta lido** (`forge-check parecer delta docs/reviews/v049-selar-premissa-caixa.md`, intervalo `ae5dba10..157eed30`): no domínio, `bin/forge-check`, `changelog.d/v049-selar-premissa-caixa.md`, `tests/mutantes/v049-selar-premissa-aberta.json` e `tests/test_selo_e_entrega.py`. Os pareceres de QA e de segurança ficam fora do domínio e não foram relidos.
- **A1, resolvido** (`bin/forge-check:10427`). O `so_avisa` agora exige `afrouxa-regra` como palavra, sem diferença de caixa e com as bordas `(?<![\w-])` e `(?![\w-])`. A busca é feita só no literal da pergunta: `p["pergunta"]`, o texto entre aspas depois da seta (`bin/forge_dono.py:591`). O prefixo `tipo=` não entra nessa busca. A pergunta sem literal (`pergunta == texto`) fica com o literal vazio e reprova (`:10426`). S1 e S2 da rodada 1 viraram testes de comportamento que reprovam (rc=1, premissa exata). O mesmo vale para S1 a S3 da segurança e para o caso sem literal.
- **A2, resolvido.** "aplica o afrouxa-regra?" sem a palavra rótulo só avisa (`test_afrouxa_regra_no_literal_sem_o_rotulo_so_avisa`). O teste da pergunta do rótulo cita `o rótulo afrouxa-regra`, como as perguntas reais do v049.
- **Padrão guardado como texto** (`AFROUXA_REGRA_NO_LITERAL`) e compilado no uso pelo cache do `re`. A escolha se justifica pelo custo de carga do módulo nos hooks. São 6 linhas de código, com um comportamento só (H1).
- **Mutantes** (`tests/mutantes/v049-selar-premissa-aberta.json`): o mutante de `bin/forge-check:10427` troca a guarda nova pela antiga (a do rótulo) e morre nos 7 testes; o de `:10426` cobre a guarda do literal. `bin/forge-mutante tests/mutantes/v049-selar-premissa-aberta.json --processos 1` no head: 10 mutantes, 10 morreram.
- **Testes:** `python3 -m unittest tests.test_selo_e_entrega.SelarPerguntaAberta`: `Ran 12 tests`, `OK`.
- O fragmento de changelog descreve o comportamento novo. Os commits seguem os Conventional Commits.
- ci: 157eed309c1a962fd60cb1d1a73b3c31f0eb3221 verde

## Rodada 1 (`ae5dba10`, reprovado), mantida como histórico
- Escopo: diff `399f3d81..ae5dba10`, com o `re.I` na casa da etapa e a exigência de `r[óo]tulo` no `so_avisa`, mais 2 testes e 4 mutantes.
- O A1 da segurança do PR 1293 (etapa sem caixa) estava fechado.
- O A3 estava fechado só em parte. A palavra rótulo solta, em qualquer sentido, devolvia a exceção (rc=0, só aviso), e virou o A1 bloqueante, com `critério mudou:`.
- A pergunta legítima "aplica o afrouxa-regra?" sem a palavra rótulo reprovava, e virou o A2, recomendado.

## Sondas
- S1 · tipo=afrouxa-regra → "E1.1: o rótulo do campo pode ficar opcional? 1a) sim 1b) não" com Cobre: E1.1 · espera: rc=1, premissa sem aviso · obtido: em ae5dba10 rc=0 com aviso; em 157eed30 rc=1 (teste `test_afrouxa_regra_rotulo_do_campo_opcional_reprova`)
- S2 · tipo=afrouxa-regra → "E1.1: libera a guarda antes do trabalho e o rótulo vem depois? 1a) sim 1b) não" com Cobre: E1.1 · espera: rc=1, premissa sem aviso · obtido: em ae5dba10 rc=0 com aviso; em 157eed30 rc=1 (teste `test_afrouxa_regra_guarda_antes_e_rotulo_depois_reprova`)

## Parecer
Aprovado no head 157eed30. O delta fecha os achados A1 e A2 da rodada 1, com teste de comportamento e mutante morto, e não traz bloqueante novo. O CI do head está verde, fora `bateria` e `catraca`, que esperam o parecer ou o rótulo. A solução de fundo continua sendo um cartão: dar à pergunta do rótulo um tipo próprio no `forge-dono`, em vez de ler o texto.
