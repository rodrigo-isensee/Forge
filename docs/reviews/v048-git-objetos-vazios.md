---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-git-objetos-vazios
commit: 87283f6ad9fbd2d304aa1f65267b76e37408edb2
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (PR 1108, E14.1117, 1ª rodada)

Diff revisado: `df18e74d...87283f6a` (4 commits da E14.1072: `bin/forge-doutor`, `hooks/conformidade.py`, `bin/forge-testes`, `tests/test_testes_tocados.py`, `tests/mutantes/v0434-integracao-2.json`, os dois specs `v048-git-objetos-vazios*.json`, o teste novo e o fragmento do changelog).

- ci: 87283f6ad9fbd2d304aa1f65267b76e37408edb2 verde

CI do `Revisar-sha` lido por `gh api .../commits/87283f6a/check-runs`: suíte 1-10/10, bateria (passos, python 3.14, verificações longas, espera parecer, pareceres), instalação, teto de pulados e árvore já provada em `success`; `catraca` em `failure` (espera o rótulo, fora da conta pelo G3). Não rerrodei a suíte.

À mão: `python3 -m unittest tests.test_doutor_objetos_vazios tests.test_testes_tocados` (223 testes, OK, 1 pulado); `bin/forge-mutante --processos 1` nos dois specs do pedido: OV-M1 a OV-M9 mortos; Q32 de `v0434-integracao-2.json` rodado à parte: sobreviveu (bin/forge-doutor:594), e sobrevive igual na base df18e74d (bin/forge-doutor:532), ver A3.

## Achados
- A1 (bloqueante) hooks/conformidade.py:1915 · a recusa de .git/objects/ deixou de ser igual à `generico` (2182, 2227); `ln "$(git rev-parse --git-dir)"/objects/<obj> h`, livre na develop (volta 3 da E20.29), agora é barrado com o texto do doutor. Compare pela regra `.git/`, não pelo texto, e teste o caso (S1).
- A2 (recomendado) tests/mutantes/v0434-integracao-2.json:157 · o `guarda` do Q32 segue com o texto antigo da pergunta e a linha 516; o `de`/`para` foram atualizados, o rótulo não.
- A3 (recomendado) tests/mutantes/v0434-integracao-2.json:156 · o Q32 sobrevive com `tests.test_doutor` aqui e já na base df18e74d (não vem deste PR); a mesma linha é morta pelo OV-M9. Ponha `tests.test_doutor_objetos_vazios` nos testes do Q32 ou aposente-o como duplicado do OV-M9.

## Sondas
- S1 · repositório de teste com objeto ab/ccc…; hook conformidade (papel forge:tech-lead) com `ln "$(git rev-parse --git-dir)"/objects/ab/cccccccccccccccccccccccccccccccccccccc h` · espera: rc=0, como na base df18e74d (rc=0 lá) · obtido: rc=2, "link com caminho protegido (objeto do .git: … forge doutor …)"

## Parecer
Reprovado por A1.

O desenho está certo e simples: o conserto reaproveita o caminho `sem_volta` do cache (pergunta própria, só em terminal, só fora do Claude por `forge_versoes.dentro_do_claude`), a lista é só de objeto solto (nome hexadecimal de 38/62, pasta de 2 dígitos, arquivo regular sem link, 0 byte) e o apagar relê com `lstat` antes do `unlink`. O hook segue barrando o agente para toda escrita no `.git/`; só muda o texto da recusa. Tamanho: cerca de 75 linhas de código, dentro do H1, um comportamento.

A1 · `hooks/conformidade.py:1915` · o texto novo da recusa entra no mesmo retorno que `link_em_protegido` (2182) e `origem_so_generica` (2227) comparam com `generico` para liberar a leitura de link a partir do `git rev-parse` só da regra genérica `.git/`. Com o texto trocado só para `.git/objects/`, essa comparação falha e o caminho antes livre passa a ser barrado, com uma mensagem que fala de reparo do doutor num `ln` de leitura. Falha fechada (não é furo de segurança), mas é regressão provada de uma decisão anterior (volta 3, A1 da E20.29). Sugestão: decidir a liberação pela regra (por exemplo, `x[1] in (generico, OBJETO_DO_GIT)` ou devolver a regra junto) e um teste com o `ln` da S1 no `tests/test_doutor_objetos_vazios.py`. Severidade: bloqueia.

A2 · rótulo do Q32 desatualizado; não muda o mutante. Severidade: recomendado.

A3 · Q32 sobrevivente, preexistente (mesmo resultado na base); o OV-M9 deste item cobre a linha. Severidade: recomendado.

Arquivos fora da lista do brief do autor (Q32): todos necessários. `bin/forge-testes` põe o teste novo no mapa do `bin/forge-doutor` e em `RODAM_OS_HOOKS` (o diff toca `hooks/conformidade.py`), sem o que os afetados não o rodam; `tests/test_testes_tocados.py` fixa a lista exata desse mapa e teria de mudar junto; `tests/mutantes/v0434-integracao-2.json` precisa do `de`/`para` novos porque a linha guardada pelo Q32 mudou (`{p.aviso}`), e o mutante antigo não se aplicaria.
