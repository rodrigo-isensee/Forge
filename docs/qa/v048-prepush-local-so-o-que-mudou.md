---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-prepush-local-so-o-que-mudou
commit: 631b5ce5349b3ec56d4fb9882ed1e7c530dad785
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-01
---
# QA: v048 (E14.1108, PR 1106: o pronto rápido confere só os arquivos mudados)

- ci: 631b5ce5349b3ec56d4fb9882ed1e7c530dad785 verde

`gh pr checks 1106` no head: tudo verde (suíte python 3.12 partes 1 a 10, python 3.14, instalação, verificações longas, catraca, catraca (conferência), teto de pulados, árvore já provada); só `bateria (espera parecer)` pendente, que espera este parecer.

## Achados
- A1 (recomendado) stacks/node-react/pronto.md:7 · o comando do node-react mudou sem teste nem mutante (só o python tem M1 a M5). Rodei à mão com pnpm falso: arquivo apagado confere `.`, mudado só ele, mas nada protege uma regressão futura.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Teste restaurado `test_envio_que_apaga_codigo_roda_o_pronto_rapido` passa | `tests.test_forge.PreEnvioDoModelo` (18 testes) | envio só com arquivo apagado | passou (o teste não está no diff, igual à base) |
| Os 5 testes com valor esperado trocado seguem provando | `PreEnvioDoModelo` (3) e `PrePushLocalSemDependencias` (2) | lint vermelho barra; docs não roda; junção sem código novo não roda | passou; os 2 do k152 caem na base no vermelho (prova de asserção); o valor novo só difere do antigo pelo arquivo, a barra e a chamada seguem afirmadas |
| Só apagou arquivo confere o projeto inteiro | `PrePushLocalSoMudados.test_so_apagou_arquivo_confere_o_projeto_inteiro`, `PreEnvioDoModelo.test_envio_que_apaga_codigo_...` | lista vazia com apagado | passou; mortos M4 e M5 |
| Lista vazia sem apagado não roda ferramenta | `test_sem_arquivo_mudado_nenhuma_ferramenta_roda` | lista vazia | passou; morto M3 |
| Só os mudados, sem os apagados | `test_confere_so_os_arquivos_mudados_desde_o_merge_base` | apagado fora da lista, md fora | passou; morto M1 |
| Sem merge-base confere tudo | `test_sem_merge_base_confere_o_repositorio_inteiro` | sem origin/develop | passou; morto M2 |
| Ferramenta reprova, barra | `test_ferramenta_que_reprova_barra` | código de saída | passou |

## Cenários e resultado real
- `python3 -m unittest tests.test_prepush_k152`: 15 testes, OK. `python3 -m unittest tests.test_forge.PreEnvioDoModelo`: 18 testes, OK.
- Vermelho (`bin/forge-testes --vermelho df18e74d... --modulos tests.test_prepush_k152`): contagem `não prova (passa na base)=9; prova (asserção)=6`. `test_so_apagou_arquivo_confere_o_projeto_inteiro` passa na base porque a base sempre conferia `.`; quem o guarda é M4/M5, mortos.
- Mutantes (`bin/forge-mutante tests/mutantes/v048-prepush-local-so-o-que-mudou.json`), rev=631b5ce5349b: M1 morreu, M2 morreu, M3 morreu, M4 morreu, M5 morreu (todos em stacks/python/pronto.md:7).
- `bin/forge-mutante --cobertura --base df18e74d...`: sem condição Python mudada (o diff é só comando em markdown e testes).
- Node-react à mão (git real, pnpm falso): envio que só apaga `a.js` rodou `eslint .` e `prettier --check --ignore-unknown .`; envio com `b.ts` e `c.md` rodou `eslint b.ts` e prettier nos mudados; `tsc --noEmit` sempre; saída 0 nos dois.
- Limite já declarado no PR: nome de arquivo com espaço não é suportado.
