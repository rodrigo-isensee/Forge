---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-limpar-worktree
commit: 122b4b26fd8d13752cb42ef0e165437911abead2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (E1.2993, PR 1603, WORKTREE-REMOVE-LIMPAR-E-FECHAR corte 2)

## Achados
- A1 (recomendado) bin/forge-fechar:1091 · worktree fora da pasta das cópias fica pendente com `forge-copia limpar <arvore>`, que sempre recusa ali ("a cópia fica fora de"); a pendência não tem comando que a resolva. Sugestão: nesse caso, imprimir leitura e o motivo, não o comando; cartão depois do merge.

## Sondas

## Parecer
Aprovado no 122b4b26 (1.ª rodada; diff edd14bfe..122b4b26, 4 commits, 17 arquivos).

Faz o que o cartão pede, sem mais: o passo 7 tira a worktree só pelo `forge-copia limpar` conferido (`bin/forge-fechar:1067`, pelo blob e pelo `RODAR_CONFERIDO`, como o limpar dos clones em `:1214`), a decisão vem do registro relido, e `git worktree remove` e `prune` saem do script (a `podar_orfaos` foi apagada; o único `git worktree prune` que resta é texto da pendência do órfão, para o dono). Pendência, `--sem-limpar`, `--dry-run`, cabeçalho e `docs/fechamento-integrador.md` dizem o mesmo; fragmento em `changelog.d/`. O `|| true` depois do `forge-copia` não engole erro: o motivo sai no stderr dele e o registro relido decide `pendente`. Tamanho dentro do teto (código: `bin/forge-fechar` 48 linhas tocadas, `bin/forge-testes` 1).

Afrouxamento (título `[afrouxa-regra: R-CONFORMIDADE ...]`): real no comportamento, não na proteção. O que sai é a poda automática dos registros órfãos (WORKTREE-ORFAS, WORKTREE-PRUNE-SANDBOX): o órfão da própria branch passa a terminar com código 3 e os de outras sessões ficam. Os 7 testes apagados que a catraca lista protegiam só essa poda; cada cenário tem o par que fixa o contrato novo, com `marcas("git worktree prune") == []`: diretório já apagado (`test_fechar_orfao`, órfão com código 3 e `forge-copia` nem chamado), órfão de outra sessão (`test_fechar_orfao` e `test_fechar_prune_sandbox`, o registro fica), diretório de pé que fica (worktree travada, em `test_fechar`, `test_fechar_orfao`, `test_fechar_r1_worktree`, `test_forge_fechar`). O falso `wt_busy` virou `git worktree lock` real, que o `forge-copia` recusa: mais estrito que o falso. Os mutantes apagados (`tests/mutantes/worktree-orfas.json` e 4 de `v046-fechar-lote-2.json`) eram de linhas que não existem mais. Os 3 testes com valor esperado trocado só trocam o comando impresso. Sem buraco de regra: a propriedade de segurança (nada apaga pelo caminho) ficou mais estrita.

Guardas novas com mutante e teste do ramo de falha em `tests/mutantes/v049-fechar-limpar-worktree.json`: `bin/forge-fechar:1067` (com o diretório de pé, passa ao `forge-copia`) e `:2991` (`--sem-limpar` imprime o comando). Teste novo do link trocado: o alvo segue intacto e a worktree fica pendente.

Verificações:
- ci: 122b4b26fd8d13752cb42ef0e165437911abead2 verde
- leitura do CI: `gh pr checks 1603`, run 50531140846 (headSha 122b4b26): 23 `pass`; `catraca` e `catraca (conferência)` vermelhas só pelos 7 testes apagados do afrouxa-regra ("espera ... falta o rótulo do dono") e 3 "confira no parecer" (valor esperado trocado, conferidos acima); `bateria (espera parecer)` pendente.
- `python3 -m unittest tests.test_fechar_limpar_worktree tests.test_fechar_orfao tests.test_fechar_prune_sandbox`: 23 testes, OK.
- `shellcheck bin/forge-fechar`: sem saída.
- `bin/forge-mutante --processos 1 tests/mutantes/v049-fechar-limpar-worktree.json`: não rodou (semáforo: load1/nproc acima do teto 0.75, 2 tentativas); vale a prova do autor (os 2 morreram) e o QA (E1.2994) os confere.
- sonda do A1: `python3 -I bin/forge-copia limpar /workspaces/qualquer-wt --seco` sai 2 com "a cópia fica fora de".
