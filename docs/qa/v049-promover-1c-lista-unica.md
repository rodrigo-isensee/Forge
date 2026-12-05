---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-promover-1c-lista-unica
commit: bb3383acd8b4aa9c42e5881e88b6d70c3efb24ad
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049 promover 1c lista única (E1.407)

PR 1213, head bb3383ac, base 9329ef08. Obrigação: FECHAR-1C-LISTA-UNICA (E1.401), `conferir_ref` de `scripts/promover-homolog.py`.

- ci: bb3383acd8b4aa9c42e5881e88b6d70c3efb24ad verde
`gh pr checks 1213` no head: suíte 1/10 a 10/10, pareceres, passos, verificações longas, instalação, teto de pulados e catraca (conferência) verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Cada conferência isolada; a parada de uma conta 1 falha e a seguinte roda | A1 (parecer reprovado + versão sem entrada: duas linhas) | duas falhas em conferências vizinhas | passou |
| Release com retro ausente e parecer desatualizado contra a main: as duas causas | A2 | as duas últimas conferências, só com versão nova | passou |
| Só a última conferência falha: `1 problema(s)` e rc 1 | A3 | contagem mínima (1) | passou |
| CHANGELOG quebrado com versão nova ainda mostra a retro | A4 | release decidida por `versao_de(sha)` contra `versao_de(base)` | passou |
| Nenhuma falha: rc 0 e a linha `promovível para a homolog` de hoje | testes `ConferirRef` existentes | sem falha | passou |
| Exceção fora do `parar` ainda para | `ConferirRefSaida` existente; o código só captura `SystemExit` | exceção não vira falha contada | passou |
| Passo 1c documentado | leitura de `docs/fechamento-integrador.md` | n/a | conferido |
| Spec A-M1..A-M4, z075 M4/M5 e v048-erros-p4 M3 realinhados | conferência da spec contra o diff | uma linha de guarda mudada, um mutante | conferido; rodada nos mutantes fica para o CI diário |

## Cenários e resultado real
- Vermelho antes do verde: `bin/forge-testes --vermelho 9329ef08 --modulos tests.test_promover_homolog`
  `vermelho: base=9329ef083765 head=bb3383acd8b4 módulos=test_promover_homolog (restrito por --modulos)`
  A1, A2, A3 e A4: `H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=60; prova (asserção)=4`; nenhum teste cai no head.
- Afetados no head, `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_promover_homolog tests.test_fechar`: `Ran 180 tests ... OK`.
- Mutantes: não rodados nesta máquina por ordem do brief; os da spec `v049-fechar-1c-lista-unica.json` (A-M1..A-M4, um por linha de guarda) rodam no CI diário. Conferi a lista contra o diff: `falhas += 1`, o laço de passos, `versao = versao_de(sha)` e `if falhas:` têm mutante.
- Suíte inteira: no CI do PR, check-run `bateria` do mesmo sha (não rerrodada aqui).
