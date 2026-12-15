---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-diario-sobreviventes-3
commit: e89b93f5ece0faedcd39bdfa2a39e1a52ef43875
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1492, sobreviventes do CI diário, corte 3, E1.2210)

1ª rodada, head e89b93f5, um commit sobre a base 1ebf03c2. Diff inteiro lido: 32 linhas a mais e 3 a menos em 7 arquivos, só testes (`tests/test_volta_por_delta.py`, `tests/test_conferida_por_branch.py`, `tests/test_meta85_revalida.py`), três specs de mutação (`tests/mutantes/conferente-c1.json`, `tests/mutantes/v047-conferida-por-branch-2.json`, `tests/mutantes/v0479-meta85-forge-check-7.json`) e o fragmento do changelog. Nenhum código de produção, workflow ou hook muda. CI do head: suíte 1 a 10, instalação, bateria, catraca, as três specs do diff na mutação e teto de pulados verdes; só `bateria (espera parecer)` pendente, que espera os pareceres.

- ci: e89b93f5ece0faedcd39bdfa2a39e1a52ef43875 verde

## Gatilhos
Gatilhos: specs de mutantes de controles do forge-check (conferência de entrega, base do delta, desde da branch) mudam o teste declarado

## Achados

## Sondas

## Detalhe dos achados
**Nenhum controle perde teste.** Nas três specs, a mudança só acrescenta um nome à lista `testes`; o teste que já estava fica, e `de` e `para` não mudam. Os três mutantes guardam: o filtro por conteúdo só nas etapas de merge (`bin/forge-check:4350`), a branch achada pelo sha do head quando a ref vem em sha (`bin/forge-check:1835`) e o Base-sha aceito como `--desde` com a conferida de outro item na base (`bin/forge-check:3185`). Cada um sobrevivia ao teste antigo, e agora morre com o teste novo: `forge-mutante` deu "morreu" no head para os mutantes de `conferente-c1.json` (`:4350`) e de `v0479-meta85-forge-check-7.json` (`:1835`). O de `v047-conferida-por-branch-2.json` não rodou pela ferramenta porque a máquina estava acima do teto de carga, então apliquei a troca da spec à mão na cópia de revisão: o teste antigo passou (sobrevivente) e o novo (`tests/test_conferida_por_branch.py:63`) falhou, ou seja, matou o mutante. Depois reverti a troca. O job de mutação das três specs do diff está verde no CI do head.

**Os testes novos não afrouxam nada.** Os três (`tests/test_volta_por_delta.py:331`, `tests/test_conferida_por_branch.py:63`, `tests/test_meta85_revalida.py:107`) usam as fixtures que os arquivos já tinham, com repositório git temporário, sem rede e sem ler a casa da máquina. Afirmam os dois lados: o que sai na etapa de merge fica à vista fora dela; a forma antiga aceita o Base-sha sem a recusa de escopo; o sha da branch de trabalho acha a base, e o da `develop` não. Nenhum `skip` novo e nenhuma asserção removida. Rodei localmente os testes tocados das quatro classes (23 testes, OK).

Observado fora do delta, sem achado: `forge-mutante --conferir` aponta ids repetidos entre `tests/mutantes/v0479-meta85-forge-check-7.json` e `tests/mutantes/v0478-ae1-onde-5.json`. Os dois arquivos já têm esses ids na base 1ebf03c2, e cada spec roda por arquivo, então nenhum mutante deixa de rodar.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e das guardas no head; `forge-mutante` de dois mutantes; troca manual e reversão do terceiro; os testes tocados rodados localmente; conferência do CI do head. Faltam no PATH gitleaks, zizmor, semgrep e osv-scanner (lacuna). O delta não traz segredo, dependência nem workflow.
