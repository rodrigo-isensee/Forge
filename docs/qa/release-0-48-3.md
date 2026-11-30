---
tipo: qa
contrato: 1
pedido: release-0.48.3
branch: melhoria/release-0-48-3-pareceres
commit: d2e949a4be52ff1719cafc328c68c3531e11f03a
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: release-0.48.3 (origin/main..d2e949a4, a marca da 0.48.3)

Parecer de QA independente da leva: 23 itens (PRs 1022 a 1041 e a marca 1046). Passada única no head `d2e949a4`, em cópia própria (`~/.forge-contrib/wt/qa-0483`), sem rodar a suíte inteira (ela é do CI do PR; não há PR da promoção ainda, então não afirmo CI verde).

## Achados
- A1 (bloqueante) tests/mutantes/v0480-fechar-limpar-clone.json:49 · o M5 tem `de`/`para` em lista (#846); a catraca da main (`tests/catraca.py` e `bin/forge-mutante` da main) contra o diff da leva cai com AttributeError em `por_que_nao_cobre` (`m["de"].encode`). Reproduzido; reescrever o M5 em troca única na develop antes de promover.
- A2 (recomendado) tests/mutantes/v048-espera-amarela-2.json:1 · o `forge-mutante` recusa as três specs da espera amarela numa só rodada: id `E9` repetido entre `-` e `-2` ("spec inválida; nada foi executado"). Renomeie o id; hoje só roda spec a spec.
- A3 (recomendado) bin/forge-mutante:615 · `por_que_nao_cobre` não trata o mutante de várias trocas (causa do A1); falta teste com spec de `de` em lista junto de Python de controle no diff.

## Escopo e leitura da leva
- `origin/main` está na 0.47.20; `origin/main..d2e949a4` traz também as marcas 0.48.0, 0.48.1 e 0.48.2 (cerca de 90 merges, 735 arquivos), e não só os 23 itens da 0.48.3. A promoção é, na prática, 0.47.20 para 0.48.3; os itens de 0.48.0 a 0.48.2 têm pareceres próprios nos PRs deles e não foram retestados aqui, salvo a bateria de módulos abaixo, que roda o código no head.
- Os 23 itens têm parecer de QA aprovado em `docs/qa/` (21 `v048-*.md`; o #1038 é só documentação; o #1011 é `v048-faixa-conformidade.md`). Nenhum parecer de QA de item ficou reprovado.

## Regras afrouxadas da leva (para o PR da main)
Com o rótulo `afrouxa-regra` no PR (lido do GitHub):
- #1011 · HOOK-PROPRIA-COPIA (aperta o controle: subagente grava só na própria cópia)
- #1015 · ci.yml: envio com a mesma árvore reaproveita a suíte verde (E14.373)
- #1020 · R-SEGURANCA: recomendado não explorável sem outra volta vira cartão (decisão do dono 28/11 11:47 C)
- #1031 · R-REVIEW: espera de revisão fica amarela (ordem do dono de 29/11)
- #1032 · escopo da entrega reconhece spec -N, fragmento da marca e caso do teste declarado (defeito)
- #1036 · R-CONFORMIDADE: leitura com variável libera, escrita segue recusada (ordem do dono 27/11)
- #1039 · pre-push do modelo: proposta de falha fechada (rótulo, sem texto no título)
- #1040 · R-TETO, parte pesado: o pesado espera a vez e segue, sem recusa (decisão do dono 29/11, opção 1b)
- #1041 · espera de parecer ou rótulo em andamento (amarela), rótulo sem texto no título

Sem rótulo e sem texto de afrouxar no título: #1022, #1019, #1021, #1003, #1025, #1030, #1027, #1033, #1024, #1037, #1038, #1042, #1045, #1046.

## Critério → teste → resultado
| Critério (item) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| #1022 corpo do PR da main cita os rótulos afrouxa-regra | `test_fechar_corte`, `v048-fechar-pr-main-rotulos` | "nenhum" sem item; "não li" | passou |
| #1037 merge-base 128 cai no "não li" | `test_fechar_corte`, `v048-fechar-rotulos-128` | código 128 | passou |
| #1019 módulos de controle em PROTEGIDOS | `test_catraca`, `v048-catraca-modulos-controle` | arquivo de controle sem rótulo | passou |
| #1011 subagente só na própria cópia | corpus `tests/hooks/conformidade/propria-copia-*`, `v048-faixa-conformidade` | raiz, cópia alheia, papel vazio, ligação | passou |
| #1036 leitura com variável libera | corpus `leitura-variavel-*`, `v048-conformidade-leitura-variavel` (2 specs) | `$_`, heredoc, escrita, opção com variável | passou |
| #1040 pesado espera a vez, sem recusa | `test_pesado_fila`, `test_pesado_v046`, `v048-remover-trava-pesado` | teto vencido | passou |
| #1041 e #1031 espera amarela | `test_espera_amarela`, `test_ci_workflow`, 3 specs `v048-espera-amarela*`, 2 de `pareceres-espera-amarela` | parecer ausente x reprovado do head | passou |
| #1015 reaproveita a suíte da mesma árvore | 2 specs `v048-ci-sem-repetir*` | caminho que não é parecer | passou |
| #1003 abrir-pr --brief | `test_forge_abrir_pr` | arquivo fora da linha `arquivos:` | passou |
| #1024 e #1042 vigia | `test_hook_vigia`, `test_vigia` | marca negada, palavra inteira | passou |
| #1032 escopo da entrega | `test_forge_check_entrega` | spec -N, fragmento da marca | passou |
| #1033 forge-testes nome pontuado | `test_forge_testes` | ponto final de frase | passou |
| #1027 ritmo tetos | `test_ritmo` | teto que sobe sem motivo | passou |
| #1025 e #1045 agentes e limpeza | `test_hook_agentes_git`, `test_agentes_clone`, `test_forge_fechar` | objeto ausente; wt sem dono | passou |
| #1039 pre-push do modelo | `test_pre_push_trava` | falta de dirname | passou |
| #1020, #1021, #1038 documentação | `test_achado_teto_doc` e conferência de docs | n/a | passou |
| Promoção contra a catraca da main | `python3 tests/catraca.py --base origin/main` com `bin/forge-mutante` e `tests/catraca.py` da main sobre o head | M5 com lista | falhou (A1) |

## Cenários e resultado real
- Mutantes (`bin/forge-mutante`, uma chamada por pedido, head `d2e949a4be52`): faixa-conformidade, leitura-variavel (+2), remover-trava-pesado, espera-amarela (-, -2, -3, uma a uma), ci-sem-repetir (+2), catraca-modulos-controle, pareceres-espera-amarela (+2): saída 0 em todas, nenhum sobrevivente (63 linhas `morreu` nas chamadas conjuntas; um `equivalente` declarado: `ci.yml:278` M5). A rodada conjunta das três specs de espera-amarela deu rc=2 (A2).
- Bateria de módulos dos itens (unittest local, head d2e949a4): grupo 1 (pesado, vigia, agentes) 81 testes OK (1 pulado); grupo 2 (fechar, abrir-pr, ritmo) 271 OK; grupo 3 (entrega, forge-testes, pre-push, teto doc, reval-delta, pareceres, volta) 272 OK (4 pulados). `test_espera_amarela` e `test_ci_workflow`: 28 OK; `test_catraca`: 466 OK (rodados à parte). O módulo `test_hooks` (corpus do hook de conformidade) não terminou no prazo local de 1700 s (sem falha vista até onde rodou); fica para a bateria do CI do PR.
- Vermelho antes do verde: não rerrodado aqui; os pareceres de cada item registram o `forge-testes --vermelho` do autor e do QA do PR. Não há teste novo meu.
- Acessibilidade e E2E: não se aplicam (fábrica, sem interface).
- Neutralidade e custo: nenhuma checagem nova minha; ficam para o CI.

## Reprovação
A1 é defeito provado: a promoção contra a catraca da main cai antes de qualquer veredito. Quem corrige: tech-lead, por PR na develop (reescrever o M5); depois a marca avança e este parecer é revalidado por delta.
