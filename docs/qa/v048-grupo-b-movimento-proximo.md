---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-grupo-b-movimento-proximo
commit: c43227bc18b6cae5921e8306346ca28f4c2307ca
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 1
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: grupo B, volta 1, só o delta af72ae81..c43227bc (E14.1436)

Sem a linha `ci:`: o run do head (46938413427) terminou vermelho, não por queda do GitHub Actions. Falharam `suíte (python 3.12, parte 3/10)` e, em consequência, `bateria`.

## Achados
- A1 (bloqueante) docs/regras/R-DECISAO.md:38 · a reescrita do complemento "Aguardando o dono" trocou "um comando, um efeito" por "Um comando, um efeito"; o invariante `test_forge.RegrasInviolaveis.test_trechos_obrigatorios` cai (bug em docs/qa/bugs/v048-r-decisao-invariante-um-comando.md). Restaurar a minúscula.

## Delta reteste
| Mudança do delta | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 anterior: classe `dono:` só na Obs | `test_classe_fora_da_obs_nao_vale`, mutante O4-M12 | título e célula fora da Obs | passou, mutante morreu |
| ID repetido: "N linhas", seções sem repetição | `test_id_repetido_na_mesma_secao_nomeia_a_secao_uma_vez`, mutante M2-A2 | 2 linhas na mesma seção | passou, mutante morreu |
| Docs (SKILL.md, movimento.md) | leitura do diff | n/a | coerentes com o código |
| Invariante da R-DECISAO | `RegrasInviolaveis` | trecho protegido | falhou (A1) |

## Provas do reteste
- `python3 -m unittest tests.test_proximo tests.test_sobreposicao_quadro`: 122 testes, OK.
- `bin/forge-testes --vermelho af72ae81... --modulos test_proximo,test_sobreposicao_quadro`: `contagem: não prova (passa na base)=117; prova (asserção)=5` (os testes novos do delta provam).
- `bin/forge-mutante` das 4 specs com `--base af72ae81...`: M6 a M12, M2-A2, O4-M5 a O4-M12 `morreu`; nenhum sobrevivente. A troca do O4-M11 (`cartao[-1]`) e o novo O4-M12 cobrem a linha de guarda mudada.
