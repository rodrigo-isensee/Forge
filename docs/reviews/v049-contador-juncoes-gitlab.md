---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-contador-juncoes-gitlab
commit: 3dfbf42bc73b2d8513243567f80e67f28cac9db9
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-13
---
# Review: v049 (E1.1874, revalidação no 3dfbf42b, cartão CONTADOR-JUNCOES-GITLAB, PR 1439)

Contagem por severidade: 0 bloqueante, 0 recomendado.

## Parecer
Aprovado no 3dfbf42b (rodada 2, E1.1874). Delta lido: `forge-check parecer delta docs/reviews/v049-contador-juncoes-gitlab.md`, intervalo `49e36085..3dfbf42b`; fora dos três pareceres, só o 3dfbf42b (E1.1835), igual ao `d73ae2f7..3dfbf42b` do brief. Arquivos no domínio: `bin/forge-contador`, `changelog.d/v049-contador-juncoes-gitlab.md`, `tests/test_contador_gitlab.py` e as duas specs de `tests/mutantes/`.

- Escopo: responde às sondas da segurança (separador no assunto, lixo depois do separador, commit comum com o assunto da junção); um comportamento só, +4 linhas de código, bem abaixo do teto H1.
- Regra: `git log -z --first-parent --format=%P%x09%s` separa commits por NUL, e a `partition` no primeiro tab separa pais e assunto (o hash não tem tab); `\r`, `\x1c` e U+2028 no assunto não partem um commit em dois. A junção do GitLab só conta com dois pais ou mais; o PR do GitHub segue sem exigir pais (squash tem um). O `"sem contagem"` segue pela verdade da lista, agora de pares.
- Testes: 3 novos em `tests/test_contador_gitlab.py`, no mesmo molde da rodada 1 (repositório real, ambiente limpo, Python com `-I`, linha inteira do stdout); o `--cleanup=verbatim` no merge do teste guarda o separador no assunto. `tests.test_contador_gitlab` 7 OK no 3dfbf42b.
- Guardas do delta: a partição por NUL (`bin/forge-contador:103`) e a condição da soma (`bin/forge-contador:105`). Em `tests/mutantes/v049-contador-juncoes-gitlab.json`, o mutante da soma realinhado e dois novos: sem a exigência de dois pais, e o split por NUL trocado por `splitlines`; o da soma em `tests/mutantes/v0480-contador-versao-4.json` realinhado. `forge-mutante --cobertura --base 49e36085`: a linha 105 coberta; `--conferir --base 49e36085`: trechos no lugar. O `forge-mutante` recusou rodar (máquina acima do teto de carga); apliquei os dois mutantes novos à mão, um de cada vez, e os testes declarados falharam nos dois (morreram); arquivo restaurado.
- Fragmento de `changelog.d/` e docstring dizem "com dois pais", em acordo com o código.
- O recomendado da rodada 1 (padrão fixo em 'develop') segue como cartão depois do merge; o delta não o toca.

- ci: 3dfbf42bc73b2d8513243567f80e67f28cac9db9 verde
