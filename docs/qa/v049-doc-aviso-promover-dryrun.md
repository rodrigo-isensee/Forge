---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-doc-aviso-promover-dryrun
commit: 5c41df41c6bb17102365cc5ff7d0d8740834af4f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049-doc-aviso-promover-dryrun (E1.2056, PR 1466)

- ci: 5c41df41c6bb17102365cc5ff7d0d8740834af4f verde

Check-runs do sha 5c41df41 (API de commits): suíte 1/10 a 10/10, catraca, catraca (conferência), instalação, bateria (passos, python 3.14, verificações longas), teto de pulados e árvore já provada em `success`; os de push na develop em `skipped`. O head remoto 2c34296d só soma o parecer de review (`docs/reviews/`), fora do domínio do QA (`R-REVIEW`).

## Escopo (1.ª rodada: o diff inteiro contra a base c61cbc5a)
Quatro arquivos: `docs/fechamento-integrador.md` (uma linha, item "Promoção pela marca"), `tests/test_docs_metodo_merge.py` (um teste), `tests/mutantes/v049-doc-aviso-promover-dryrun.json` (um mutante) e o fragmento de changelog (`Alterado`, tipo aceito). Script `bin/forge-fechar` sem mudança. Sem especificação de UX nem contrato de API: a obrigação é a frase do guia ser verdadeira contra o código.

## Frase contra o código (`avisar_controle`, `bin/forge-fechar:2149`)
| Afirmação do guia | Onde o código a sustenta | Confere |
|---|---|---|
| só o `--dry-run` avisa, "no fim" | chamada em `bin/forge-fechar:2199`, depois do P6 impresso e antes do `exit 0` | sim |
| leva develop→homolog desde o merge-base com a `origin/homolog` local | `avisar_controle "$homolog_dry" "$promover_sha"`, com `c.base_efetiva(raiz, base, ref)`, só git local, sem busca | sim |
| toca caminho de controle que a catraca protege | filtro por `c.PROTEGIDOS` de `tests/catraca.py` (carregada conferida pelo blob) | sim |
| o rótulo `afrouxa-regra` do dono vai ser pedido no PR de promoção | texto do aviso (`R-CONFORMIDADE`) | sim |
| salvo o já posto no PR mesclado que mudou o arquivo, de mesmo blob | ressalva passada na chamada (S-16) | sim |
| o aviso não muda o código de saída | a função só imprime e o ramo segue para `exit 0`; erro de leitura vira aviso | sim |
| I-175 e I-281 | citados no comentário da função e da chamada | sim |

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O item "Promoção pela marca" diz que o `--dry-run` avisa do controle da catraca e cita `avisar_controle`, que existe no script | `MetodoDeMergeNosGuias.test_promocao_pela_marca_diz_o_aviso_de_controle_do_dry_run` | frase removida; nome da função renomeado no script | passou; cai na base (prova por asserção) |
| Os três testes vizinhos do mesmo módulo seguem verdes | `test_hooks_md_diz_que_o_parecer_recusa_o_squash`, `test_o_script_mescla_a_develop_por_merge_commit`, `test_passo_6_do_fechamento_usa_o_metodo_do_script` | n/a | passaram (já passavam na base, como esperado) |

## Cenários e resultado real
- `python3 -m unittest tests.test_docs_metodo_merge` no head 5c41df41: `Ran 4 tests`, `OK`.
- Vermelho (`bin/forge-testes --vermelho c61cbc5a90b03c3867e05667c1ef8ba3a927eb22 --modulos test_docs_metodo_merge`, rc 0), saída:
  - `vermelho: base=c61cbc5a90b0 head=5c41df41c6bb módulos=test_docs_metodo_merge (restrito por --modulos)`
  - `revertidos à base: changelog.d/v049-doc-aviso-promover-dryrun.md, docs/fechamento-integrador.md`
  - `...test_promocao_pela_marca_diz_o_aviso_de_controle_do_dry_run · H=ok · B=falha · prova (asserção)`
  - `contagem: não prova (passa na base)=3; prova (asserção)=1`
- Mutação: o `bin/forge-mutante tests/mutantes/v049-doc-aviso-promover-dryrun.json` recusou pela carga, sem executar nada: `o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`. À mão, numa chamada literal sobre a cópia limpa: apliquei a troca da spec (a frase "No fim, o `--dry-run` avisa ..." removida de `docs/fechamento-integrador.md`, ocorrência única, conferida por contagem), rodei o teste e restaurei com `git checkout -- docs/fechamento-integrador.md`. Resultado: o teste falhou (`AssertionError: 'catraca' not found in '- **Promoção pela marca ...`, `FAILED (failures=1)`): o mutante morreu. Árvore restaurada (`git status --short` vazio) e módulo de novo `OK` (4 testes). O mutante único cobre a única linha mudada do diff; sem sobrevivente.
- Neutralidade e duplicação: o parecer cita regras só pelo ID.

## Janela de carga
Sem `cpu.pressure` no cgroup (PSI desligado). `cpu.stat` no início: `usage_usec 395071384516`; no fim: `usage_usec 395101438591`, `nr_throttled 705850` e `throttled_usec 35400617208`, iguais às de antes do vermelho (nenhum estrangulamento na rodada). A rodada é de segundos (módulo 0,1 s por cópia), sem E2E nem navegador.

## Achados
- A1 (recomendado) docs/fechamento-integrador.md:108 · O parêntese "(`tests/catraca.py`)" depois de "que a catraca protege" lê-se como se só esse arquivo fosse protegido; o código filtra pela lista inteira PROTEGIDOS dessa catraca (hooks, `.githooks/`, workflows, `bin/forge-check` etc.). Dizer "a lista PROTEGIDOS de `tests/catraca.py`".
