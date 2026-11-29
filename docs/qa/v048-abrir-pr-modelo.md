---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-abrir-pr-modelo
commit: 6c04758e87038e120c249202c12fa4f2d47ab21b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 abrir-pr-modelo (E14.263, PR 998, 1ª rodada)

- ci: 6c04758e87038e120c249202c12fa4f2d47ab21b verde

Código testado: `6c04758e` (cópia própria do head remoto). Obrigação: sem `--corpo`, `bin/forge-abrir-pr` monta a descrição pelo `.github/pull_request_template.md` e recusa (rc 1, sem gh) com a lista das seções que faltam (`R-CONTRIB`).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Corpo montado pelo modelo (comentários fora, seção dada, `O que muda` com pedido, etapa e arquivos, `Sem teste` apagada) | `test_sem_corpo_o_rascunho_sai_com_o_modelo_preenchido` | texto antes do 1º cabeçalho ignorado; `--secao` vale sobre o arquivo | passou |
| Sem `--etapa` | `test_sem_etapa_o_que_muda_traz_so_o_pedido_e_os_arquivos` | etapa ausente | passou |
| Só `--secao`, sem arquivo | `test_so_a_opcao_sem_arquivo_de_secoes_basta` | sem `--secoes` | passou |
| Recusa com a lista das que faltam, sem gh | `test_secao_que_falta_sai_1_com_a_lista_sem_gh` | vazia, sem `=`, nenhuma dada | passou |
| `--corpo` junto de `--secoes`/`--secao` | `test_corpo_junto_de_secoes_sai_2_sem_gh` | exclusão mútua | passou |
| Modelo ou arquivo de seções ilegível | `test_sem_modelo_ou_sem_arquivo_de_secoes_sai_2_sem_gh` | arquivo ausente | passou |
| Caminho `--corpo` inalterado | 11 testes de `AbrirPr` | regressão | passou |

## Vermelho antes do verde
```
vermelho: base=62d6f42f1c5d head=6c04758e8703 módulos=test_forge_abrir_pr (restrito por --modulos)
revertidos à base: bin/forge-abrir-pr, changelog.d/v048-abrir-pr-modelo.md, docs/indice-forge.md
CorpoPeloModelo (6 testes) · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=11; prova (asserção)=6
```
Os 11 "passa na base" são os preexistentes de `AbrirPr`; os 6 novos provam.

## Mutantes
`bin/forge-mutante tests/mutantes/v048-abrir-pr-modelo.json tests/mutantes/v048-abrir-pr-modelo-2.json --processos 3`: M1 a M14 `morreu` (por asserção), nenhum sobrevivente. `--cobertura --base 62d6f42f`: todas as linhas de guarda mudadas `coberta`.

## CI
`gh pr checks` no head `6c04758e`: todos os checks concluídos e verdes (suíte 1 a 5/5, bateria passos, pareceres e verificações longas, python 3.14, instalação, teto de pulados, catraca e conferência); os `skipping` são jobs de push na develop.
