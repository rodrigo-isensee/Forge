---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-brief-gerar-cache
commit: f2d326ee571f52fe741014d5511fc732cc9979e6
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049, PR 1491 (BRIEF-GERAR-LENTO, PR-B do desenho v049-brief-gerar-cache-lote)

Etapa E1.2198. Revisado o diff b5e825e7..f2d326ee: `bin/forge-check` (+28/-6, dentro do teto H1), os testes `CacheDoGerar` e `FrescorDoGerar` em `tests/test_trilha_forge_check.py`, a spec `tests/mutantes/v049-brief-gerar-cache.json`, o alinhamento da spec de `tests/mutantes/v0479-trilha-forge-check.json` (AR-12) e o fragmento de changelog.

## Achados
- A1 (bloqueante) bin/forge-check:11944 · guarda nova de erro do historico_do_pedido sem mutante declarado e sem teste do ramo de falha (R-REVIEW, classe C). Sem ela, pedido inexistente sai com traceback e rc=1 no lugar da recusa limpa rc=2 (S1). Pede teste do gerar com pedido ilegível e o mutante na spec.
- A2 (bloqueante) tests/catraca.py:48 · o K-166 do gerar passa a decidir em bin/forge_check_brief_cache.py (obter e conferidas_desde), fora de PROTEGIDOS (S2). A precondição do PR-B no desenho (§4, D7 do plano de divisão) não foi cumprida nem declarada; o PR 1403 já entrou. Pede bin/forge_check_ em PROTEGIDOS.
- A3 (recomendado) tests/test_trilha_forge_check.py:191 · o oráculo de equivalência byte a byte do desenho (§4, critério de parada) ficou só na medida manual do corpo do PR; a E1.1580 (test_brief_lote) segue sem entrega. Cartão para o oráculo automático.
- A4 (recomendado) bin/forge_check_brief_cache.py:37 · briefs_das_raizes segue sem chamador depois do PR-B; o desenho (§1) manda tirá-la se o R3 já estiver coberto. Cartão: usar no PR-C ou remover.

## Sondas
- S1 · brief gerar --pedido naoexiste (raiz vazia), com o except de bin/forge-check:11944 trocado por ZeroDivisionError · espera: teste vermelho e recusa rc=2 · obtido: 209 testes de brief OK; rc=1 com FileNotFoundError (com a guarda: rc=2)
- S2 · "bin/forge_check_brief_cache.py".startswith(PROTEGIDOS) de tests/catraca.py no head · espera: True, como "bin/forge-check" · obtido: False (o de bin/forge-check: True)

## Desvios do desenho julgados
Declarados pelo autor no corpo do PR:
1. Testes em `tests/test_trilha_forge_check.py`, não em `tests/test_brief_lote.py`: **aceito**. O módulo já está no mapa do `bin/forge-testes`, fora dos arquivos da etapa; os testes caíram na base (3 falhas e 1 erro no commit ffef6d1c, conforme o PR) e o CI rodou as duas specs de mutação do diff verdes. O oráculo de equivalência que ia nesse arquivo ficou de fora: A3.
2. Medida sem o enchimento até 5 mil linhas: **aceito**. O hook `conformidade` barra a escrita na cópia; a medida é relativa (mesma cópia, base e head), 3 rodadas, mediana, e o lote de 3 bate a meta (c) do desenho (0,026 min por brief, meta 0,1). O "antes" de 1 brief não melhora, como o autor diz; isso é o PR-C.
3. `briefs_das_raizes` sem chamador: **aceito neste PR** (um comportamento só); vira o A4.
4. A chave não cobre os briefs selados nem as refs: **aceito**, é a chave do N1 do desenho (§2: realpath e sha256). Não regride a base: ela também calculava as conferidas uma vez por montagem e não reconferia ao gravar. O lado de segurança é do parecer do `security-engineer`.

Não declarados, vistos na leitura:
5. Só o R3 (conferidas) passa pelo `Contexto`; R1, R2, R4, R5, R10 e R11 do §1 seguem sem cache, e o descarte depois do arquivamento (R12) foi trocado pela chave por conteúdo. **Aceito**: a chave por conteúdo cobre o R12 sem `descartar` (o pedido regravado muda a chave; teste `test_pedido_mudado_no_mesmo_contexto_recalcula`), é mais simples e cabe num comportamento. Os outros R ficam para o PR-C ou para cartão; o corpo do PR deve dizer isso no `## O que muda`.
6. Spec de mutantes com o nome da branch, não `v049-brief-cache-lote.json`: **aceito**, sem efeito.
7. Precondição do PR-B, módulo protegido: **não cumprida**, A2.

## Parecer
Reprovado, por A1 e A2. O resto do desenho está certo e simples:
- o `Contexto` nasce por chamada em `cmd_brief_gerar`, nunca no módulo (T5);
- a chave leva o conteúdo do pedido, e a guarda do K-166 em bin/forge-check:11773 lê o conjunto dela;
- a conferência de frescor antes de gravar recusa o lote inteiro sem gravar nada (T6, T7);
- o atalho "só a linha `entrega conferida` nova muda o frescor" bate com `etapas_conferidas` (bin/forge-check:9530): a linha `brief selado` só acrescenta pendentes, e o conjunto só cresce numa `entrega conferida`.

Os dois bloqueantes:
- **A1**, bin/forge-check:11944. A guarda `except (OSError, UnicodeDecodeError, PedidoFora): return []` é nova e tem efeito: sem ela, o gerar com pedido ilegível quebra antes do `montar_brief`, que dá a recusa limpa. Falta o teste do ramo de falha (rc=2 e a mensagem, sem traceback) e o mutante declarado da linha. Severidade: bloqueia.
- **A2**, tests/catraca.py:48. A decisão do K-166 no instante do montar (o conjunto devolvido pelo `Contexto.obter`) e no instante da gravação (`conferidas_desde`) passou a morar num arquivo que a catraca não protege. Um PR futuro que faça `conferidas_desde` devolver vazio passa sem o rótulo do dono. O desenho punha isso como espera do PR-B: o P3 do plano de divisão, ou a entrada no PR-B depois do PR 1403, que já foi mesclado. Correção de uma linha que endurece: `"bin/forge_check_"` em `PROTEGIDOS`. O PR já pede o rótulo por mudar `bin/forge-check`. Severidade: bloqueia.

Na volta, o delta esperado é a linha em `PROTEGIDOS`, o teste do pedido ilegível e o mutante da guarda da 11944.

Regras "ferramenta" citadas pela saída, sem refazer: mutação das duas specs do diff verde no CI (`mutação (specs do diff)`, as duas); catraca (conferência) verde; o rótulo `afrouxa-regra` está pendente com o dono. Rodei à mão só o mutante da S1, mais os testes novos, verdes nos módulos de brief.

- ci: f2d326ee571f52fe741014d5511fc732cc9979e6 verde
gh pr checks 1491: todos verdes no head, fora `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo.
