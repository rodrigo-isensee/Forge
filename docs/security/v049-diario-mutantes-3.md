---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-diario-mutantes-3
commit: 61bb91060940298e478ba910a4658c7d8d06361b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (PR 1719, conferência diária de mutantes, terceiro conserto, E1.3879)

1ª rodada, head 61bb9106. Diff inteiro lido: 13 linhas a mais e 4 a menos em 3 arquivos (`tests/test_ci_workflow.py`, `tests/test_catraca.py` e o fragmento do changelog). Nenhum código de produto, workflow, hook, regra ou spec de mutação muda. No CI do head, as 10 partes da suíte, o teto de pulados, a instalação, a catraca e a mutação do diff estão verdes.

- ci: 61bb91060940298e478ba910a4658c7d8d06361b verde

afrouxamento real: não. Só testes mudam, e a prova de cada guarda conferida ficou igual ou mais forte.

## Gatilhos
Gatilhos: nenhum arquivo de gatilho muda; os testes tocados provam controles de CI/CD (`scripts/ci-reaproveita.py`, `.github/workflows/ci.yml`) e da catraca (`tests/catraca.py`)

## Achados

## Sondas

## Detalhe dos achados
**Nenhuma guarda do reaproveitamento do CI ficou com prova mais fraca.** O reaproveitamento exige exatamente 11 jobs verdes (`.github/workflows/ci.yml:305`), e a lista de teste já tem os 11. Os casos trocados ainda supunham 6 jobs e ficavam longe do limiar, com ou sem a guarda. Em `tests/test_ci_workflow.py:158-162`:

- lista incompleta: passou de 5 para 10 jobs bons, um abaixo do limiar; o caso sem a primeira parte continua;
- job com falha, job repetido e teto de pulados da outra versão: agora vêm sobre 10 jobs bons, então a contagem só chega a 11 se a guarda falhar;
- os dois casos de partes da outra versão e os de run, artefato e base não mudaram.

Apliquei as trocas numa cópia descartável, uma por vez, com o teste citado pela spec. Ele passa sem a troca e falha com cada uma:

- as 9 trocas de `tests/mutantes/v048-ci-sem-repetir-2.json` que citam `test_o_run_anterior_precisa_servir`: run concluído, workflow, repositório, artefato expirado, base, conclusão do job, job repetido, versão das partes e versão do teto;
- as 3 de `tests/mutantes/v048-ci-sem-repetir.json` que citam o mesmo teste: run numérico, base gravada e limiar;
- duas sondas minhas em `.github/workflows/ci.yml:305`: aceitar 10 jobs e tirar o limiar.

**A espera do rótulo ganhou prova.** Em `tests/test_catraca.py:5471`, o caso antigo (troca de dono sem marca no título) segue no teste. Ele era barrado antes, na regra não declarada (`tests/catraca.py:2794`), e não chegava à decisão da espera (`tests/catraca.py:2814`). O caso novo sobe um limite de linhas sem marca, chega a essa decisão e exige código 1, a mensagem da subida e nenhuma linha de espera. A troca de `tests/mutantes/v0481-espera-amarela.json` que dispensa o título faz esse teste falhar.

Nenhum `skip` novo. As duas classes tocadas passam localmente (61 testes).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e das guardas, trocas aplicadas por script próprio em cópia descartável (não pelo `forge-mutante`), testes das duas classes e consulta ao CI do head. A rodada diária oficial não foi executada: quem a confirma é o CI. Não rodei varredura de segredo nem de dependência; o diff, lido inteiro, não traz nenhum dos dois.
