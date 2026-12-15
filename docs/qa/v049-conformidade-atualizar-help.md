---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-conformidade-atualizar-help
commit: 2637561e06ea17f4f0a1692af5ac1c6b5489837d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 conformidade, ajuda do atualizar (PR 1534, E1.2390)

- ci: 2637561e06ea17f4f0a1692af5ac1c6b5489837d verde

Verde no `gh pr checks` do head fora `bateria (pareceres)`, `bateria` e `catraca` (espera do parecer e do rótulo); a rodada da suíte (10 partes), a mutação das specs do diff, a instalação e o teto de pulados passaram. O `catraca` que falhou na 1.ª rodada (5s) foi refeito e passou (`catraca (conferência)`). O head do PR avançou só com o parecer do review (docs).

## Escopo testado
Diff do `Base-sha` e2259c84 ao 2637561e: `hooks/conformidade.py` (+13: `so_ajuda_da_atualizacao` e o `continue` no ramo da recusa), `tests/test_conformidade_verde.py` (+61), spec de 6 mutantes e fragmento de changelog. Obrigação: só `--help` ou `-h` sozinho em `forge atualizar`, `forge voltar-versao` e nos binários passa; o resto segue recusado (`R-CONFORMIDADE`).

## Vermelho antes do verde
`bin/forge-testes --vermelho e2259c84 --modulos test_conformidade_verde` (rc=0, a saída acabou em):
`contagem: não prova (passa na base)=45; prova (API ausente)=3; prova (asserção)=1`
Os 3 testes de `SoAjudaPelaFuncao` caem na base por API ausente; a prova por asserção é do teste de que a ajuda passa. Os testes de recusa passam na base de propósito: são a guarda de que nada afrouxa além da ajuda.

## Mutantes (`bin/forge-mutante tests/mutantes/v049-conformidade-atualizar-help.json`, rc=0)
```
M1 · morreu · hooks/conformidade.py:4262
M2 · morreu · hooks/conformidade.py:1221
M3 · morreu · hooks/conformidade.py:1222
M4 · morreu · hooks/conformidade.py:1223
M5 · morreu · hooks/conformidade.py:1221
M6 · morreu · hooks/conformidade.py:1223
```
Cobertura (`--cobertura --base e2259c84`): linhas 1221, 1222, 1223 e 4262 cobertas, nenhuma sem mutante. O pesado avisou semáforo indisponível no sandbox; a máquina tinha folga (load 0.00, 13,2 GB livres) e a rodada seguiu.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Só a ajuda passa (forge e binários, `--help`/`-h`, caminho absoluto, pipe) | `AjudaDaAtualizacao.test_so_a_ajuda_passa` (7 casos) | ajuda sozinha | passou |
| Atualizar, voltar-versao, ajuda misturada (`--help --sim`, `--help=1`, `-h` antes, `;`/`&&` encadeado) seguem recusados | `test_atualizar_e_voltar_versao_seguem_recusados` (13 casos, mínimo afirmado) | ajuda mais outra opção ou comando | passou |
| `sugerir`, `ritmo`, `git`, `env`, `forge-sugerir` com ajuda não herdam a liberação | `SoAjudaPelaFuncao` (3 testes) | outro subcomando ou programa | passou |

## Observações sem bloqueio
`env forge atualizar --help` (com envolvedor) continua recusado, como o comentário do código declara; é o lado seguro.
