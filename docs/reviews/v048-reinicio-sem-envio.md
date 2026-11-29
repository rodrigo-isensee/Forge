---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-reinicio-sem-envio
commit: 34679731842a9984e0fd7f505ecfd7cbbe981cff
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (O6 PR-1, reinício sem envio), revalidação da volta 3 (E14.419)

Escopo: só o delta `284bbd43..34679731`, lido por `forge-check parecer delta docs/reviews/v048-reinicio-sem-envio.md`: `scripts/jarvis-forge`, `tests/mutantes/v048-reinicio-sem-envio-4.json` e `tests/test_forge.py` (commit `34679731`). Delta lido: a linha do `status` da `recusar_se_nao_enviado` com `--ignore-submodules=all` e o comentário dela, o falso do `git` com o mesmo argumento, o teste `test_filter_do_submodulo_nao_roda_no_status` (sonda S9 da segurança) e o mutante M28.

## Parecer
Aprovado. O A5 da segurança (o `status` descia ao submódulo e rodava o `filter.<x>.clean` da `.git/modules/<s>/config`, que a recusa por `--show-scope` não lê) tem a correção proposta por ela na `scripts/jarvis-forge:267`, com teste de repositório real. O mérito de segurança é do parecer dela (`R-SEGURANCA`), citado sem refazer.

- Leitura: uma linha de código e um comentário com o porquê; um comportamento (H1). O falso do `git` em `tests/test_forge.py:2564` passou a exigir o argumento completo (`--ignore-submodules=all`), nome exato, igual ao script (checklist 12). O teste monta o submódulo com o gitdir absorvido em `.git/modules/s`, afirma que a config está lá, põe o filter só nela e muda o mtime para forçar o `clean`; confere a marca ausente, rc=0 e a abertura. O ambiente do subprocesso é o `self.env` dos testes vizinhos.
- Efeito colateral lido: com `=all`, a mudança de ponteiro de submódulo deixa de contar como sujeira; o commit fora continua pego pelo `rev-list`, e a cópia do Forge não tem submódulo. Sem achado.
- Mutantes: `bin/forge-mutante --processos 1 --ids M28` na spec `-4`: M28 morreu na `scripts/jarvis-forge:267`. Conferi o motivo à mão com o mutante aplicado: o teste falha pela marca criada ("o status desceu ao submódulo e rodou o filter dele fora do sandbox"), não por outro erro. `--conferir --base 284bbd43`: trechos no lugar. `--cobertura --base 284bbd43`: só o aviso fixo `não coberto: scripts/jarvis-forge` de shell; a guarda mudada (uma linha) tem o M28.
- Testes à mão: `python3 -m unittest tests.test_forge.JarvisForgeVigente`, 40 testes OK; `shellcheck scripts/jarvis-forge` sem aviso.
- Logs de pronto e de mutação com `head=` e `rc=` acrescentados à mão pelo autor: a conferência é do QA (brief), não deste parecer; a mutação acima é a minha.
- ci: 34679731842a9984e0fd7f505ecfd7cbbe981cff verde
