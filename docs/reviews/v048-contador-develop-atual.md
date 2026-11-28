---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-contador-develop-atual
commit: c82fac2c2cfc774255550f58ddfcc6af76e67b57
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-28
---
# Review: v048 contador pela develop do GitHub (#973, CONTADOR-DEVELOP-DESATUALIZADA, E14.3)

1.ª rodada completa no head c82fac2c (base 9479650b). Diff: bin/forge-contador, bin/forge_estado.py, tests/test_forge_contador.py, tests/test_forge_status_estado.py, specs novas tests/mutantes/v048-contador-develop-atual{,-2}.json (11 mutantes), três specs antigas realinhadas à fonte nova, fragmento em changelog.d/ e a linha do docs/indice-forge.md. Código: cerca de 45 linhas, um comportamento só (H1).

- ci: c82fac2c2cfc774255550f58ddfcc6af76e67b57 vermelho: run 46171831387, `suíte (python 3.12, parte 3/5)` falhou em `test_ambiente_git.LeituraEstatica.test_todo_repositorio_bare_recebe_a_configuracao_no_remoto` (modulo test_forge_contador.py); reproduzido neste clone.
- ferramenta: `bin/forge-mutante --processos 1` nas duas specs do item: os 11 morreram; nas antigas tocadas, os 3 realinhados de tests/mutantes/v0480-contador-versao{,-3}.json e o do teto em tests/mutantes/v0481-s1-status-2.json morreram. `--cobertura --base 9479650b`: toda guarda do diff com mutante declarado; `--conferir --base 9479650b`: trechos no lugar.
- testes do diff: `python3 -m unittest tests.test_forge_contador tests.test_forge_status_estado`: 58 OK.

## O que conferi
- Pedido (E14.1, ordem do dono das 14:01): sem `--ref`, `ref_padrao` lê o sha da develop no origin por `git ls-remote --exit-code`, busca só se o commit faltar (`fetch --no-tags --no-write-fetch-head`) e conta pelo sha; a linha diz `(develop do origin em <sha12>)`; sem origin, `(develop local, sem origin)`. Origin ilegível, develop ausente no origin e fetch que falha saem com 2, sem número, com o motivo e a saída por `--ref`. Com `--ref` a linha não muda (mutante em bin/forge-contador:154, `test_com_ref_nao_diz_a_fonte`).
- O número certo com origin/develop atrasada, sonda própria neste clone: com `refs/remotes/origin/develop` voltada a 9479650b, `--ref refs/remotes/origin/develop` dá `0.48.1: 11 de 20` e o padrão dá `0.48.1: 12 de 20 (develop do origin em 127904fe0b26)`, o mesmo da develop do GitHub agora (12 = os 11 da ordem do dono mais o #968, mesclado depois). O teste `DevelopDoOrigin.test_origin_develop_atrasada_conta_pela_do_origin` prova o mesmo caso com um remoto local.
- forge-fechar: `git diff 9479650b c82fac2c -- bin/forge-fechar` vazio; o passo V4 segue com `--ref refs/remotes/origin/develop` depois do fetch do V1, e a saída com `--ref` é byte a byte a de antes.
- forge_estado.py: TimeoutExpired agora diz o teto e que lia a develop do origin; o stderr do contador chega na frente, cortado em 160.
- Ambiente: `git` com stdin fechado e `GIT_TERMINAL_PROMPT=0` (sem prompt de credencial); os testes com subprocesso usam `-I`. Segurança é do `security-engineer` (R-SEGURANCA), citado e não refeito.
- Falsos e ausência (checklist 11 e 12): os testes usam git real e remoto bare local, sem falso de `git`; o fetch que falha vem do `uploadpack.packObjectsHook` global, que deixa o ls-remote passar.

## Achados
- A1 (bloqueante) tests/test_forge_contador.py:219 · o setUp de DevelopDoOrigin cria o remoto com `clone --bare` sem `remoto_sem_manutencao(self.remoto)` (tests/ambiente_git.py:50); a guarda de test_ambiente_git falha e o CI do c82fac2c fica vermelho (suíte 3/5). Chame-a logo após o clone.
- A2 (recomendado) bin/forge_estado.py:166 · o corte de 120 para 160 não tem teste: a mensagem do teste novo cabe em 120. A do fetch que falha tem 138 caracteres até o `(` e perde o `passe --ref` em 120; teste com ela (ou mutante `[:120]`) fixa o motivo.
- A3 (recomendado) bin/forge-contador:2 · "Só leitura" na docstring (e no docs/indice-forge.md:16) não vale mais: o fetch grava objetos e, pelo refspec do origin, atualiza refs/remotes/origin/develop. Diga "lê a rede e pode buscar a develop do origin".

## Parecer
Reprovado só pelo A1: a suíte do CI fica vermelha no head revisado. O `bin/forge-testes --listar --base 9479650b` pedia a suíte completa (tests/test_forge_contador.py sem mapa), e a guarda estática de test_ambiente_git pega o remoto bare novo. O código está certo: sem `--ref` o contador conta pela develop do GitHub e diz de onde leu, falha sem número quando não consegue, e o forge-fechar segue igual. Na volta, só o A1 (uma linha no teste) e o CI verde; A2 e A3 são recomendados e viram cartão depois do merge (R-REVIEW).
