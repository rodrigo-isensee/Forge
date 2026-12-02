---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-ci-pr3
commit: 0d5f9f371c2fe65768a8b559988290be7abbf2ac
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-02
---
# QA: v048 vigia do CI grava o batimento (PR 1132, O6 PR-3, E14.1332)

- ci: 0d5f9f371c2fe65768a8b559988290be7abbf2ac verde

Escopo: diff contra a develop (`bin/forge-vigiar-ci`, `tests/test_vigiar_ci.py`, `tests/mutantes/v048-vigia-ci-pr3.json`, fragmento de changelog). A suíte inteira ficou com o CI (`gh pr checks 1132`: todos verdes no head, fora os agregadores que esperam parecer).

## Critério → teste → resultado
| Obrigação (changelog e docstring) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| grava `vigia-ci.json` a cada leitura (versao, gravado_em, alvo, 0600) | Batimento.test_grava_o_batimento_a_cada_volta | modo 0600; tipo inteiro da hora | passou; vermelho na base (exceção) |
| fora de repositório nada é gravado | test_fora_de_repositorio_nao_grava | sem git toplevel | passou; mutantes M1 e M5 morrem |
| sem git no PATH segue sem batimento | test_sem_git_no_path_nao_grava | OSError no subprocess | passou; M2 morre |
| sem pasta de estado nada é gravado nem criado | test_sem_pasta_de_estado_nao_cria_nada, test_sem_diretorio_de_estado_o_caminho_e_none | pasta ausente | passou; M3 morre (por erro, ver nota) |
| erro de escrita não muda saída nem código | test_gravacao_que_falha_nao_muda_a_saida | destino é diretório | passou; M4 morre |
| saída anterior preservada (PR-2) | classe VigiarCi inteira, agora fora de repositório | n/a | passou no CI |

Nota M3: morreu com `(erro)`, o teste dá erro sob o mutante e passa sem ele; vale como morte pela regra do `forge-mutante`.

## Provas
- Mutantes (`bin/forge-mutante tests/mutantes/v048-vigia-ci-pr3.json`): M1 a M5 `morreu`, nenhum sobrevivente.
- Cobertura (`--cobertura --base 268766ea`): linhas 56, 63 e 117 cobertas por M1, M3 e M5; as demais condições têm M2 e M4. Nenhuma linha de guarda sem mutante.
- Vermelho (`bin/forge-testes --vermelho origin/develop --modulos test_vigiar_ci`): `vermelho: base=268766eab20b head=0d5f9f371c2f`; `prova (exceção)=1` (test_grava_o_batimento_a_cada_volta), `prova (API ausente)=1` (test_sem_diretorio_de_estado_o_caminho_e_none), nenhum teste cai no head. Os 4 testes de ausência de gravação passam na base por natureza (guardas negativas) e são provados pelos mutantes.
