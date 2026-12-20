---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-anexar-sem-worktree-remove
commit: 46775b105c2cdcc1d4fc9c9267a1ba4885374424
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 (E1.3118, PR 1624, forge-fechar sem git worktree), volta 1 por delta

Gatilhos: R-VERIFY (hook de envio na marca), envio ao origin fora do sandbox (bin/forge-fechar), limpeza por rm -rf.

Resultado: o A1 da rodada anterior (commit 4e2b6afd) está corrigido; não há afrouxamento real do R-VERIFY nas configurações que a fábrica prevê. Resta uma recomendação não explorável (A2), que vira cartão.

Delta lido (`forge-check parecer delta`, 4e2b6afd..46775b10): no domínio, `bin/forge-fechar` (copia_da_marca, `:2041-2063`) e `tests/test_fechar_marca_sem_worktree.py` (4 testes novos); fora, o fragmento do changelog e dois arquivos de `tests/mutantes/`. Os pontos 1 (rm -rf) e 2 (init que falha) não mudaram no delta e seguem sem achado.

## Achados

- A2 (recomendado) bin/forge-fechar:2055 · não explorável: só o ambiente de quem roda o liga. Com GIT_CONFIG_NOSYSTEM e core.hooksPath no arquivo do sistema, o --system ainda o lê e zera o hooks/ comum; o git ignora esse arquivo e o .git/hooks não roda na cópia. Pular o --system com NOSYSTEM.

## Sondas

## Detalhe dos achados

**A1 (anterior, bloqueante): corrigido.** `bin/forge-fechar:2060` lê `--local --includes` e, sem valor local, `:2061` grava na cópia `core.hooksPath` = `<diretório comum>/hooks` (`:2054`), salvo quando o global ou o do sistema já vale (`:2055-2057`). As duas sondas da rodada anterior, refeitas com a função extraída do head 46775b10 (com o `git` neutro do script) num repositório com origin nu local: S1 (pre-push em `.git/hooks`, sem `core.hooksPath`): HOOK-RODOU no push do repositório e no da cópia (a cópia ganha `<proj>/.git/hooks`). S2 (`core.hooksPath` por `include.path` da config local): HOOK-RODOU nos dois. Família varrida também: `includeIf gitdir:` (rodou), `core.hooksPath` global (a cópia fica sem chave local e herda o global; rodou), execução a partir de uma worktree ligada com o gancho no `hooks/` comum (rodou). Os testes novos `test_gancho_em_git_hooks_sem_hooks_path_roda_na_marca`, `test_hooks_path_por_include_roda_na_marca`, `test_hooks_path_global_vale_na_marca` e `test_hooks_path_do_diretorio_comum_que_falha_nao_envia` passam pelo `forge-fechar --corte` real (rodei o arquivo: 9 testes, OK).

**Sem afrouxamento no caso relativo.** `core.hooksPath` relativo vindo de include (ex.: `.git/gg`) não roda na cópia, mas também não rodava na worktree antiga, cujo `.git` é arquivo; `.githooks` versionado (o caso da fábrica) resolve na raiz da cópia como na worktree.

**A2.** Evidência: `bin/forge-fechar:2055-2056` faz `git config --system --includes --get core.hooksPath`, que lê o arquivo do sistema mesmo com `GIT_CONFIG_NOSYSTEM` ligado, enquanto o push o ignora. Sonda local: `GIT_CONFIG_NOSYSTEM=1`, arquivo do sistema com `core.hooksPath` e pre-push em `.git/hooks`: HOOK-RODOU no push do repositório e nenhum gancho no da cópia. Caminho de ataque: nenhum; exige o ambiente e o arquivo do sistema de quem roda, e o CI refaz a bateria. Severidade: baixa. Correção mínima (P): no laço, pular `--system` quando `GIT_CONFIG_NOSYSTEM` está ligado (ou ler o global e o do sistema pelo mesmo caminho que o push usa). Dono: autor do `bin/forge-fechar` (E1.3107), por cartão.

## Riscos aceitos e ferramentas

Nenhum risco aceito. Suíte: CI do PR 1624 no head 46775b10 com 26 checks verdes, 5 pulados (os de push na develop) e `bateria (espera parecer)` pendente por este parecer; rodei só o arquivo de teste novo e as sondas locais (`git` real, sem rede). Ferramentas: `gitleaks`, `zizmor` e `actionlint` não se aplicam ao delta (sem workflow nem segredo); revisão estática e sonda local.
