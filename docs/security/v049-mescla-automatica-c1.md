---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mescla-automatica-c1
commit: fd05f7e231dc98524fc3a26de9e38974d0454bcf
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049-mescla-automatica-c1 (E1.2714, PR 1584, volta 1)

Gatilhos: controle do Forge (portão do merge em `bin/forge-fechar`), regra com ID (`R-FLUXO`, a ordem FECHAR-SEM-AUTO-MERGE, decisão D2 do dono).

Afrouxamento real: não. O delta só endurece o 3c do `--disparo`: a citação no título passa a ser testada no título inteiro, e a leitura do diff que falha tem teste. Sem a opção, nada muda.

## Delta lido (revalidação, `R-REVIEW`)
`forge-check parecer delta`, intervalo `8e777c55..fd05f7e2`. No domínio: `bin/forge-fechar`, `tests/test_fechar.py` e `tests/test_fechar_automatico.py`. Fora do domínio: as duas specs de `tests/mutantes/v049-mescla-automatica-c1*.json`. A rodada anterior fica no git.

- **A1 anterior (recomendado): corrigido.**
  - O `--jq` agora devolve o booleano `(.title | ascii_downcase | contains("afrouxa-regra"))` antes do título cru (`bin/forge-fechar:2608`). O `read` o pega como 5º campo (`:2610`), e qualquer valor diferente de `false` para (`:2616`).
  - O título vem depois do booleano, então não consegue mexer nele. Login vazio desloca os campos, e o 5º campo vira uma palavra do título, que não é `false`: para (falha fechada). Autor nulo dá `null` no `is_bot` e também para.
  - Testes: `test_citacao_na_2a_linha_do_titulo_tambem_para` (`tests/test_fechar_automatico.py:136`) passa um JSON de várias linhas pelo `jq` de verdade (`tests/test_fechar.py`, arquivo `automatico_json`). O controle de várias linhas sem a citação segue elegível (`:141`). O CI do head mostra os mutantes da spec `tests/mutantes/v049-mescla-automatica-c1-3.json` mortos, entre eles o que troca o teste do título.
- **Falha da leitura do diff no 3c (achado do review):** a saída diferente de zero do `git diff` para sem merge (`bin/forge-fechar:2629`). O teste `test_diff_que_nao_le_para_sem_merge` (`:148`) a força com uma `diff.renames` inválida.
- **Recusa da base fora da develop (achado do QA):** a frase "base fora do fluxo: origin/homolog" agora é afirmada (`:155`), e não só o código de saída.
- Nada novo fora do que o delta toca. Os requisitos RB1, RB4 e RB8 seguem como no parecer anterior. Os itens adiados para o 2º corte continuam listados no corpo do PR.

## Riscos aceitos e ferramentas
- Riscos aceitos: nenhum.
- Suíte: CI do PR no head fd05f7e2, todo verde (suíte 10/10, mutação, instalação, catraca), menos `bateria (espera parecer)`, que depende deste parecer (`gh pr checks 1584`). Rodei localmente `tests.test_fechar_automatico`: 17 testes, OK.
- Ferramentas: só leitura de código, `git` e `grep`. Não rodei `gitleaks`, `zizmor` nem `actionlint`: o delta não toca workflow nem segredo.
- O PR segue em rascunho (`isDraft: true`, lido em 2026-12-18).
