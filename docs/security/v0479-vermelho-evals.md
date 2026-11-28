---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v0479-vermelho-evals
commit: 7fd41020633bfa995c38bfa969f8c1dce5993d3c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048 E14.17 (delta da volta 1 do #970)

Volta por delta desde o parecer aprovado no `8b5d4a5f` (v0478 E48.1, no git) até o `7fd41020`: o merge da develop `9479650b` (`05ee6676`), os pareceres de review e QA (fora do domínio) e o `7fd41020` (só `tests/mutantes/forge-testes-modulos-nome.json`). Lido com `forge-check parecer delta` e `git diff 9479650b 7fd41020`.

## Gatilhos
Gatilhos: arquivo sensível da catraca (`bin/forge-testes`), entrada de linha de comando que vira nome de módulo importado.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Rodada anterior: nenhum achado aberto. O que o delta pedia:

- **O merge não mudou o que a branch faz em `bin/forge-testes`.** As linhas `+`/`-` de `git diff 9479650b 7fd41020 -- bin/forge-testes` são idênticas às de `git diff 004ce869 8b5d4a5f` (o diff já aprovado): `TESTE_DO_DIFF` (`:142`), `NOME_DE_MODULO` (`:144`), `testes_da_base` (`:872`), `da_base` (`:899`), `vermelho` (`:940`, `:942`) e a linha de `--modulos` (`:1287`). O resto que o `forge-check parecer delta` mostra veio da develop (`9479650b` é ancestral da `origin/develop`), revisado nos PRs dela.
- **Nome de módulo não vira caminho fora de `tests/` nem execução** (`bin/forge-testes:1287`, `:316`, `:473`, `:144`, `:945`, `:805`). `nome_do_modulo` só aceita `tests/(<seg>/)*test_<nome>.py` com segmentos `[a-z0-9_]+` (sem `.` nem `/` sobrando); o resultado, ou o nome cru menos um `tests.`, passa por `NOME_DE_MODULO` e depois precisa estar em `todos`, a lista dos arquivos reais de `tests/`; só então chega ao `loadTestsFromName(f"tests.{modulo}")`. Sonda local das expressões: `tests/../bin/test_x.py`, `tests/evals/../../test_x.py`, `/etc/test_x.py`, `..test_x`, `test_x;rm` e `tests.tests.test_x` recusados; `tests/evals/test_x.py`, `evals.test_x`, `tests.evals.test_x` e `tests/test_x.py` viram nome de pacote válido. `__import__.test_x` passa a expressão, mas não está em `todos` (recusado antes da importação). `arquivo_do_modulo` (`:468`) só recebe nome validado.
- **Mutantes M1 e M2** (`tests/mutantes/forge-testes-modulos-nome.json:9`, `:19`): o `de` casa uma vez só na fonte (`bin/forge-testes:1287`); o `para` mantém a troca de cada um (M1 sem o corte de `tests.`, M2 com `replace` no lugar de `removeprefix`), nenhum mutante retirado. São dados do executor já existente, sem código novo executado.
- Observação de estilo ao `tech-lead`, fora do delta e da segurança: o comentário de `bin/forge-testes:1285` diz que `tests/test_x.py` segue recusado, mas desde a linha `:1287` o caminho do arquivo é aceito (vira `test_x`); a validação continua fechada.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. CI do `7fd41020`: suíte 3.12 (5 partes), bateria 3.14, passos, verificações longas, instalação, catraca e conferência verdes; só `bateria (pareceres)` vermelha, à espera dos pareceres. Ferramentas: `forge-check parecer delta`, comparação das linhas do diff antes e depois do merge, sonda local das expressões (biblioteca padrão), check-runs do head. Faltaram no PATH o varredor de segredos e o SAST da lista da skill (lacuna; o delta não traz segredo nem dependência).
