---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-f5-tamanho-hook
commit: d253cb46327ee7d9ea2f9f5e1c1a6cce85a4faa5
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 E14.680, PR #1035 (F5 tamanho pela ferramenta, hook), delta da volta 1 (8d2544a2 até d253cb46)

- ci: d253cb46327ee7d9ea2f9f5e1c1a6cce85a4faa5 sem run (o PR está em conflito com a develop; a lista de runs por head_sha devolve 0 para d253cb46 e para o descendente 305765d5): não há CI verde a gravar

Escopo: o delta da volta 1 (`hooks/parecer.py`, `bin/forge_tamanho.py`, `bin/forge-testes`, `tests/apoio_volta_unica.py`, 10 fixtures novas, specs de mutantes 1 a 5, `tests/test_hook_parecer_tamanho.py`). Obrigação: pedido de E14.531 (F5-TAMANHO-PELA-FERRAMENTA) e `R-REVIEW`. Ordem do dono de 29/11 20:51: local só a catraca, o teste de custo e os testes do arquivo mudado.

## Achados
- A1 (bloqueante) bin/forge-testes:166 · o PR #1035 está CONFLITANTE com a develop (merge-tree: conflito em bin/forge-testes; tests/apoio_volta_unica.py e a prova de custo mudaram na develop). Sem merge, o GitHub não roda o CI no head d253cb46: o CI verde não existe. Resolva e meça o corpus de novo sobre o resultado.
- A2 (recomendado) tests/apoio_volta_unica.py:244 · o comentário e tests/provas/v0479-corpus-custo.md ainda dizem "PENDE a autorização do dono"; grave a decisão do dono (pergunta de 29/11 23:59, resposta das 8h) com data e texto, que o pedido ainda não traz.

## Conferência dos achados da 1ª rodada
| Achado anterior | Verificação | Resultado |
|---|---|---|
| A1: mapa de testes (`FORGE_CHECK` sem `test_hook_parecer_tamanho`; `REAPROVEITAM_O_LOTE`) | `tests.test_testes_tocados` dentro do lote de 250 testes | resolvido |
| A1: teto do corpus (4723 contra 4631) | medi o teto posto em 1, na minha máquina: `{'execucoes': 557, 'subprocessos': 4675, 'sono': 0, 'interpretador': 6123587, 'ambiente': 256}`, igual ao teto novo (+68 e +29097 sobre 4607 e 6094490; interpretador +0,493%, total sobre 5897219: +53108 passos, 0,901%, aceito pela decisão do dono de 8h segundo o brief); `test_corpus_nos_dois_hooks` passa | resolvido local; CI do head pendente (A1) |
| M10 com `(erro)` | spec 1 reescrita: M10 `morreu` sem `(erro)` | resolvido |

Sobre o CI: o run a8f64b7e (46325628148) falhou em `test_corpus_nos_dois_hooks` (CI mediu 6124047, teto de então 6123367 mais o ajuste de profundidade) e em `test_forge_mutante.ConferirTodas` (spec G18). 6124047 é exatamente 6123587 + 460 (um nível de tmp), e o teto sabe ajustar a profundidade: o teto novo deve cobrir o CI. O `ConferirTodas` passa local no head (6 testes, OK). Falta só o run do CI no head sem conflito.

## Cenários e resultado real
- Arquivos mudados e custo (um comando, ordem do dono): `python3 -m unittest tests.test_hooks_volta_corpus tests.test_testes_tocados tests.test_hook_parecer_tamanho`: `Ran 250 tests in 442.093s · OK (skipped=1)`; o skip é de `bash` no corpus, já existente, fora do diff.
- Catraca local `python3 tests/catraca.py`: rc=1, R-CONFORMIDADE em `bin/forge_tamanho.py` e `hooks/parecer.py`: pede o rótulo `afrouxa-regra` do dono depois do último push (o título do commit já traz o destaque); decisão do dono, não defeito.
- Vermelho: `bin/forge-testes --vermelho 8d2544a22a28ccdb607b6430360b90e90212a1c9 --modulos test_hook_parecer_tamanho`: `contagem: não prova (passa na base)=6; prova (asserção)=7`; nenhum teste cai no HEAD (os 6 são da base).
- Cobertura: `bin/forge-mutante --cobertura --base 8d2544a2`: 23 linhas de guarda, todas `coberta`; sem linha sem mutante.
- Mutantes: `bin/forge-mutante --processos 3 tests/mutantes/v048-f5-tamanho-hook{,-2,-3,-4,-5}.json` rc=0, M1 a M32 `morreu`; `bin/forge-mutante tests/mutantes/gh-merge-admin-2.json --ids G18` rc=0, `G18 · morreu`.
- Suíte inteira e CI não rodados local (ordem do dono).
