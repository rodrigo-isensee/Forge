---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-mutante-m5-troca-unica
commit: 45fd575ddfd90a0bb418c73337eafe5c8e5520fd
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA · mutante M5 em troca única (E14.730, PR 1056)

Head 45fd575d, base develop f8e02d1d. Diff: só a spec `tests/mutantes/v0480-fechar-limpar-clone.json` e o fragmento de changelog; nenhum código de produção.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| M5 antigo (`de`/`para` em lista) deixa de quebrar o forge-mutante da main | `bin/forge-mutante` (idêntico ao de origin/main) lê a spec: 8 mutantes, rc=0 | `de`/`para` só texto, sem lista | passou |
| M5 (guarda `lida` em `limpar_clones`) morre | `LimparCloneNaoListado.test_head_mesclado_que_esta_copia_nao_le_e_buscado_e_o_clone_ancestral_sai` | troca única, linha 768 | passou |
| M5-2 (guarda `lida` em `preso_na_copia`) morre | `LimparAntigos.test_commit_enviado_por_outra_copia_sai` | troca única, linha 737 | passou |
| Os dois cobrem o comportamento do M5 antigo (uma guarda cada) | 27 testes das duas classes verdes no head | duas ocorrências do trecho | passou |
| Ids únicos entre as duas specs do pedido | 14 ids, 14 distintos; rodada conjunta rc=0 | id duplicado | passou |

## Prova de mutação
```
forge-mutante: pedido=v0480-fechar-limpar-clone rev=45fd575ddfd9 spec=20351ad1... spec=7bbf6ee4...
M1 M2 M3 M4 morreram; M5 morreu (768); M5-2 morreu (737); M6 M13 M7 M8 M9 M10 M11 M12 morreram
rc=0
```
Nenhum sobrevivente. Cada guarda `lida` tem mutante próprio com o teste que o mata. Vermelho-antes-do-verde: não se aplica (sem teste novo; a prova é a morte dos mutantes).

## CI
Na leitura, `gh pr checks 1056`: 8 pass, 6 pending (suíte 1 a 5 e espera), 2 fail (catraca, catraca (conferência)). Não consegui ler o log (cache do gh somente leitura no sandbox); o parecer não rerrodou o SHA. A catraca deve ser relida pelo portão antes do merge.
