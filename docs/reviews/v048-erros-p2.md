---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-erros-p2
commit: a9e9a98c21b8caa900430eb78698f69e8374f66f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (erros-p2, P2 de erros-pela-ferramenta, PR 1102, revalidação da volta 1, E14.1103)

Revalidação (H3): li só `forge-check parecer delta docs/reviews/v048-erros-p2.md`, intervalo `6832664e..a9e9a98c`, domínio código e testes: `bin/forge_erros.py`, `tests/test_forge_erros.py` e as specs `tests/mutantes/v048-erros-p2.json`, `-3.json` e `-4.json`. O `forge-check proximo v048 --etapa E14.1103` recusou a etapa de 4 dígitos (defeito conhecido); segui o brief.

## Verificação
- ci: a9e9a98c21b8caa900430eb78698f69e8374f66f verde
- `gh pr checks 1102` no head a9e9a98c (runs 46672968024 e 46673159321, `headSha` a9e9a98c, `success`): suíte 1/10 a 10/10, instalação, bateria (passos, verificações longas, python 3.14, pareceres), catraca e catraca (conferência), teto de pulados e árvore já provada em `pass`; só `bateria (espera parecer)` pendente, à espera do parecer.
- `python3 -m unittest tests.test_forge_erros`: 48 testes, OK.
- `bin/forge-mutante --processos 1` nas 3 specs editadas: 24 de 24 `morreu` (M42 a M46 novos, M5, M18 e M20 com o trecho novo).
- `bin/forge-mutante --cobertura --base 6832664e`: toda condição do delta coberta.
- Tamanho (H1): `git diff --numstat df18e74d..a9e9a98c -- bin/`: 147 linhas a mais e 2 a menos em `bin/forge_erros.py`, 149 no total, dentro do teto (era 150).

## Delta dos achados da 1ª rodada
- A1 (bloqueante): resolvido. A :218 conta os IDs usados sobre `fc.chave_do_cartao(...).upper()`, a mesma normalização (casefold) do `linha_movida`; todo nome que o `linha_movida` casaria com `ERRO-<CLASSE>-<n>` aparece nessa contagem, e o cartão novo não reaproveita mais a linha fechada, então o `next` da :229 sempre acha a linha. O teste `test_id_em_minusculas_ou_com_ligadura_conta_como_usado` reproduz a minha sonda S1 (`erro-estado-1`) e a ligadura (`ERRO-EﬆADO-2`), e devolve `ERRO-ESTADO-3`; o mutante M42 morre.
- A2 (recomendado): resolvido. `LIMIAR_DO_CARTAO` sumiu; a :207 usa o `LIMIAR_DO_REPETIDO`, a constante que a regra 4 também usa; M5 e M18 seguem os trechos novos.
- A3 (recomendado): resolvido. A troca do KANBAN.md vem antes do historico.md (:234), e se o histórico falha o aviso diz `<cartão> no quadro, fora do historico.md`; o próximo `ao_anotar` encontra o cartão aberto e não abre outro. Testes: troca que falha deixa o histórico vazio, histórico que falha deixa o cartão no quadro com o aviso certo (M46).
- Fora dos meus achados, o delta traz o conserto do A1 da segurança (`--text` no `git grep` e `--text --no-textconv` no `git diff`), com testes de NUL, `-diff` e textconv e os mutantes M43 a M45; no meu domínio, sem defeito.

## Parecer
Aprovado. Os três achados da 1ª rodada estão resolvidos com teste de comportamento e mutante declarado, sem achado novo no delta, e o código continua dentro do teto de 150 linhas.
