---
tipo: revisao-devops
contrato: 1
pedido: v052
branch: melhoria/v052-ci-limite-do-nome-bateria
commit: e26361380c1e0d440bc59c2fea640fe48629bdfd
parecer: aprovado
revisor: forge:devops-engineer
data: 2027-01-01
---
# Review de devops: v052 E900.1648 (PR 2079)

## Achados

## Detalhes
Aprovado. Instância que não é a autora. Conferência do tamanho do diff, contra a base 7835ebbd6a145c1593ebcd3af8b795a42c6c515e.

- ci: e26361380c1e0d440bc59c2fea640fe48629bdfd verde
- afrouxamento real: não. Nenhum controle muda.
- Diff: 2 linhas de comentário em `.github/workflows/ci.yml` e o fragmento em `changelog.d/`. O YAML carregado do `ci.yml` da base e o do head são iguais: nenhuma linha executada muda, nem nome de job, `if:`, `needs` ou permissão.
- Validade do workflow: no run 53146443759 do head, os passos `actionlint` e `zizmor` do job `bateria (passos)` concluíram com success. As duas ferramentas não estão instaladas nesta estação; vale a execução no CI.
- Texto do comentário: confere com o arquivo. O agregador se chama `bateria (fora de PR)` fora de `pull_request`; o commit 55d2b07f9 criou esse prefixo e é ancestral da base; no pai dele o `ci.yml` já declara `workflow_dispatch` e monta o nome do agregador sem o prefixo.
- Repositório público: o comentário usa termos neutros. O limite que ele descreve já consta em `docs/security/v049-ci-bateria-dispatch-sem-parecer.md` (a proteção vale para o head que contém o commit); o comentário não acrescenta passo a passo.

## Custo e rollback
Nenhum minuto de CI nem recurso novo (`R-CUSTO`). Volta: `git revert` do commit e26361380, sem efeito no comportamento do CI.
