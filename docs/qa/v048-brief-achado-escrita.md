---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-brief-achado-escrita
commit: 0fad105f697e95bc8f21ea39cd7c8098ffdd9204
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048-brief-achado-escrita (E14.327, PR 1007, 1.ª rodada no head 0fad105f)

CI do head 0fad105f (run 46253464540, `gh pr checks 1007`): suíte 3.12 partes 1, 2, 3 e 5, bateria 3.14, verificações longas, instalação, passos e árvore já provada: pass. **Suíte 3.12 parte 4/5: fail** (`test_hooks_volta_corpus.CorpusDaVoltaUnica.test_corpus_nos_dois_hooks`: `6091584 interpretador, acima do teto de 6090571`). Sem a linha de CI verde, o parecer não aprova.

Reproduzido local no head: o teste falha (`interpretador: 6091124` contra o teto 6090571, ruído 0); a árvore da base `9d1f3bdd` passa (OK, 86 s). A contagem de passos do interpretador é exata, então o código novo de `bin/forge-check`, alcançado pelo corpus, soma passos acima de `MEDIDA_DO_CORPUS` (`tests/apoio_volta_unica.py:236`, CORPUS-CUSTO-CONTADOR).

## Achados
- A1 (bloqueante) tests/apoio_volta_unica.py:236 · o diff eleva o trabalho do corpus (interpretador 6091124 local, 6091584 no CI, teto 6090571); a parte 4/5 do CI cai no head e passa na base. Meça de novo e troque MEDIDA_DO_CORPUS e RUIDO_DO_CORPUS, ou tire passos do código novo.

## Critério → teste → resultado
Obrigação: BRIEF-ACHADO-ESCRITA-FALSA (a linha de achado copiada do parecer conferido sai da checagem de escrita; só com `--ref` e `Volta-de`, parecer do pedido sem problema, tipo, id e texto iguais; o resto segue barrado).

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| achado A3 do 988 não barra a escrita | test_volta_com_o_achado_do_parecer_nao_barra_a_escrita | caminho `.git/hooks` dentro do texto do achado | passou; cai na base |
| mesma escrita em linha comum segue barrada | test_linha_comum_com_o_caminho_do_achado_segue_barrada | linha fora do formato do achado | passou |
| texto alterado | test_achado_com_texto_alterado_segue_barrado | um termo trocado | passou |
| sem `--ref` ou sem `Volta-de` | test_sem_ref_ou_sem_volta_de_o_achado_segue_barrado | ausência de cada condição | passou |
| parecer de outro pedido | test_achado_de_parecer_de_outro_pedido_segue_barrado | pedido diferente | passou |
| parecer com problema | test_achado_de_parecer_com_problema_segue_barrado | parecer inválido | passou |

## Vermelho antes do verde
`bin/forge-testes --vermelho 9d1f3bdd37c53105937a8a3026416649e91fefe8 --modulos test_brief_sonda_escrita`:
`vermelho: base=9d1f3bdd37c5 head=0fad105f697e`; `prova (asserção)=1` (test_volta_com_o_achado_do_parecer_nao_barra_a_escrita, H=ok B=falha); `não prova (passa na base)=12`: os cinco de negação são guardas de regressão (a base já barra tudo; protegidos pelos mutantes M2, M5, M6) e os sete da sonda são herdados.

## Mutantes (`bin/forge-mutante tests/mutantes/v048-brief-achado-escrita.json`)
```
forge-mutante: pedido=v048-brief-achado-escrita rev=0fad105f697e spec=c65fd2b5f97fc93b7b043c77a9a0328ff47e090444fb5d039cd764d7448f0844
M1 · morreu · bin/forge-check:9299
M2 · morreu · bin/forge-check:9299
M3 · morreu · bin/forge-check:9306
M4 · morreu · bin/forge-check:5068
M5 · morreu · bin/forge-check:5076
M6 · morreu · bin/forge-check:5076
```
Todos morreram por asserção, sem `(erro)`. `--cobertura --base 9d1f3bdd`: as duas condições mudadas (`:5076`, `:9299`) saem cobertas por M1/M2 e M5/M6; nenhuma linha de guarda sem mutante.

## Escopo
Diff contra a base: `bin/forge-check` (regex `ACHADO_NO_ENTREGAR`, `achados_do_pedido`, `sem_texto_de_achado`, `caminhos_do_entregar`), teste, spec de mutantes e fragmento de changelog. Sem especificação de UX nem API. O rótulo do dono (toca `bin/forge-check`) fica com o dono.
