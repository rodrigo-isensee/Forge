---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-fila-f5-tamanho-volta
commit: a5c51eb864dfbd6f2cd5854a9972f7e04f23b790
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v048 (E14.1557, PR 1158, revalidação do merge da base)

## Gatilhos
Gatilhos: controle do Forge (bin/forge-check, bin/forge-testes)

- ci: 0dca320c3a1a153724fcdf8f86beb512a15e026c verde (a5c51eb8 mais os dois commits de parecer, sem mudança de código; run 47257005023 success)

## Resumo
Revalidação por delta (R-REVIEW). A rodada anterior foi o parecer aprovado no head 7c0188c5 e fica no git. Li `forge-check parecer delta` de 7c0188c5 a 0dca320c. O domínio toca `bin/forge-check` e `bin/forge-testes`.

- `bin/forge-check`: o remerge-diff do merge a5c51eb8 não mexe nele. As 17 linhas de `629e298e..a5c51eb8` têm o mesmo conteúdo (md5 das linhas +/-) que as de `d0e9eb50..2bd1686b`, que já foram aprovadas. O que o delta mostra a mais (`reprovado_conferido_no_head`, `fora_do_brief`) veio da develop e foi revisado no PR dele.
- `bin/forge-testes:166`: o conflito foi resolvido pela união das duas tuplas. `test_forge_check_volta` (da develop) e `test_f5_tamanho_na_volta` (da branch) aparecem uma vez cada em `FORGE_CHECK`, e os dois arquivos existem em `tests/`. Nenhum módulo saiu da tupla. Por isso a seleção de afetados de `bin/forge-check` (bin/forge-testes:209) não perde teste de controle e não há enfraquecimento de guarda.

Rodado: só leitura do diff, o remerge-diff e a contagem dos nomes. Nenhum teste local: a carga estava em 8.62 e o delta é só uma lista de seleção. A suíte inteira rodou verde no CI. O mutante não rodou, porque o delta não tem ramo novo.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: git (diff, remerge-diff, merge-base) e gh. O delta não traz segredo nem dependência.
