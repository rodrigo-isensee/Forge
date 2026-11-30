---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-espera-amarela
commit: c1d832145dc6742423fe70f1ae4c0c89baf6fd7c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048-espera-amarela (E14.665, voltas 1 a 3, de a8f90cb3 a c1d83214)

- ci: c1d832145dc6742423fe70f1ae4c0c89baf6fd7c verde

CI do PR #1041 no head c1d83214 (run 46336516568): suíte 1 a 5 de 5, teto de pulados, instalação, bateria (passos, pareceres, verificações longas, python 3.14), catraca (conferência) e "espera em andamento" (CI e Catraca), todos pass. Os dois status de espera (`bateria (espera parecer)`, `catraca (espera rótulo)`) estão `pending` (amarelo) no head, e os check runs de mesmo nome verdes ao lado (limite documentado). Os exatos `bateria` e `catraca` seguem ausentes e barrando: o comportamento ao vivo confere com a ordem do dono.

O parecer anterior (a8f90cb3) não está na branch (nunca foi commitado), então o escopo é completo sobre o delta: o `espera.yml` novo, a retirada das escritas do `ci.yml` e do `catraca.yml`, `tests/test_espera_amarela.py` e a spec de mutantes.

## Achados
- A1 (recomendado) bin/forge-mutante:890 · `--cobertura` marca todo arquivo não Python (YAML de workflow) como `não coberto`, mesmo com mutantes mortos; vira ruído para o autor. Cartão: reconhecer a spec que mira o arquivo ou avisar que o limite é do desenho.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Espera grava `pending` no contexto de espera, com run em andamento ou já verde | `EsperaRoda.test_espera_grava_pending_...` (2 fluxos x 3 estados x 2 runs) | contexto nunca o exato | passou |
| Fim da espera grava `success` só sobre `pending` antigo com o agregador exato verde | `test_fim_da_espera_so_vira_success_...` | sem pending antigo; exato ausente | passou |
| Run não verde ou fluxo desconhecido não mexe no sinal | `test_run_que_terminou_sem_ser_verde_...` | 5 conclusões | passou |
| Sem run ou run sem espera: polling, e no teto não grava | `test_run_ainda_sem_espera_...` | vazio; teto 0 e folgado | passou |
| API sem ler runs, jobs ou status: vermelho, sem gravar | `test_api_que_nao_le_...` | falha fechada | passou |
| Consulta pega o head e só jobs verdes do run | `test_a_consulta_pega_os_runs_...` | head exato | passou |
| Fixação 1 a 9 (permissões, sem checkout, entrada por env, contexto, estado, sha, só PR do repo, timeout, ci/catraca sem escrita) | `FixacaoDoWorkflowDeEspera.test_1` a `test_9` | fork e Dependabot; sem `workflow_run` | passou |

## Cenários e resultado real
- `python3 -m unittest tests.test_espera_amarela`: 15 testes, OK.
- Mutantes: `bin/forge-mutante tests/mutantes/v048-espera-amarela.json --processos 4`: E1 a E16 todos `morreu` (espera.yml 14, ci.yml 1, catraca.yml 1). Um mutante por guarda do `espera.yml` (if, case, laço, ramos pending e success, falha fechada, teto, timeout), conferido contra o arquivo.
- Vermelho: `bin/forge-testes --vermelho 09792e28... --modulos test_espera_amarela` devolveu `sem veredito` (o módulo novo não carrega na base, onde o `espera.yml` não existe). Não vale como vermelho; a prova de que os testes caem sem a implementação são os 16 mutantes mortos.
- `--cobertura --base 09792e28...` lista `não coberto: .github/workflows/espera.yml` com os 16 mutantes mortos. Causa: por desenho (`cobertura()` em `bin/forge-mutante`, ramo `eh_python`), só Python é analisado; todo arquivo não Python do diff sai `não coberto`, sem olhar as specs. Não é lacuna do pedido: a cobertura do YAML está provada pela rodada de mutantes.
- O diff contra a base de integração só adiciona o `espera.yml` em `.github/`; `ci.yml` e `catraca.yml` seguem sem `write` (teste 9, E14 e E15).
